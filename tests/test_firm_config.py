"""Tests for firm.config."""

import pytest

from firm.config import FirmConfig


@pytest.mark.unit
def test_firm_config_defaults():
    cfg = FirmConfig()
    assert cfg.trading_mode == "paper"
    assert cfg.allow_live_auto_execute is False
    assert cfg.max_positions == 15
    assert cfg.fusion_entry_threshold == 0.5


@pytest.mark.unit
def test_firm_config_from_env(monkeypatch):
    monkeypatch.setenv("FIRM_TRADING_MODE", "paper")
    monkeypatch.setenv("FIRM_ALLOW_LIVE_AUTO_EXECUTE", "false")
    monkeypatch.setenv("FIRM_FUSION_ENTRY_THRESHOLD", "0.6")
    monkeypatch.setenv("FIRM_SCREENER_VOLUME_RATIO_MIN", "1.0")
    cfg = FirmConfig.from_env()
    assert cfg.trading_mode == "paper"
    assert cfg.allow_live_auto_execute is False
    assert cfg.fusion_entry_threshold == 0.6
    assert cfg.screener_volume_ratio_min == 1.0


@pytest.mark.unit
def test_can_auto_execute_requires_keys(monkeypatch):
    cfg = FirmConfig(trading_mode="paper", alpaca_api_key="", alpaca_secret_key="")
    result = cfg.can_auto_execute()
    assert result["allowed"] is False

    cfg2 = FirmConfig(
        trading_mode="paper",
        alpaca_api_key="key",
        alpaca_secret_key="secret",
        allow_live_auto_execute=True,
    )
    # Paper days guard applies even without live mode enabled; supply enough days
    # so we reach the credentials check below.
    with monkeypatch.context() as m:
        m.setattr("firm.config.paper_trading_days_count", lambda: 60)
        m.setenv("FIRM_MIN_PAPER_DAYS", "0")
        m.setattr("firm.config.ablation_positive", lambda: True)
        result2 = cfg2.can_auto_execute()
    assert result2["allowed"] is True


@pytest.mark.unit
def test_paper_days_guard_blocks_auto_execute(monkeypatch):
    cfg = FirmConfig(
        trading_mode="live",
        allow_live_auto_execute=True,
        alpaca_api_key="key",
        alpaca_secret_key="secret",
        min_paper_days=60,
    )
    with monkeypatch.context() as m:
        m.setattr("firm.config.paper_trading_days_count", lambda: 0)
        m.setattr("firm.config.ablation_positive", lambda: True)
        result = cfg.can_auto_execute()
    assert result["allowed"] is False
    assert result["reason"] == "insufficient_paper_days: 0 < 60"


@pytest.mark.unit
def test_ablation_negative_blocks_auto_execute(monkeypatch):
    cfg = FirmConfig(
        trading_mode="live",
        allow_live_auto_execute=True,
        alpaca_api_key="key",
        alpaca_secret_key="secret",
        require_positive_ablation=True,
    )
    with monkeypatch.context() as m:
        m.setattr("firm.config.paper_trading_days_count", lambda: 100)
        m.setattr("firm.config.ablation_positive", lambda: False)
        result = cfg.can_auto_execute()
    assert result["allowed"] is False
    assert result["reason"] == "negative_ablation"


@pytest.mark.unit
def test_live_blocked_without_flag(monkeypatch):
    cfg = FirmConfig(
        trading_mode="live",
        allow_live_auto_execute=False,
        alpaca_api_key="key",
        alpaca_secret_key="secret",
    )
    with monkeypatch.context() as m:
        m.setattr("firm.config.paper_trading_days_count", lambda: 100)
        m.setattr("firm.config.ablation_positive", lambda: True)
        result = cfg.can_auto_execute()
    assert result["allowed"] is False
    assert result["reason"] == "live_mode_disabled"

    cfg.allow_live_auto_execute = True
    with monkeypatch.context() as m:
        m.setattr("firm.config.paper_trading_days_count", lambda: 100)
        m.setattr("firm.config.ablation_positive", lambda: True)
        result2 = cfg.can_auto_execute()
    assert result2["allowed"] is True


@pytest.mark.unit
def test_paper_trading_days_counts_paper_mode_audit_message(tmp_path, monkeypatch):
    from firm.config import paper_trading_days_count, reload_firm_config
    from firm.storage.db import FirmDB

    with monkeypatch.context() as m:
        m.setenv("FIRM_DATA_DIR", str(tmp_path))
        reload_firm_config()
        db = FirmDB(db_path=tmp_path / "firm.db")
        db.save_execution(
            {
                "run_id": "r1",
                "ticker": "AAPL",
                "side": "buy",
                "qty": 5,
                "notional": 1000.0,
                "order_id": "ord-1",
                "status": "filled",
                "message": "paper_mode=paper",
            }
        )
        db.save_execution(
            {
                "run_id": "r2",
                "ticker": "MSFT",
                "side": "buy",
                "qty": 2,
                "notional": 600.0,
                "order_id": None,
                "status": "rejected",
                "message": "paper_mode=paper",
            }
        )
        assert paper_trading_days_count() == 1
    reload_firm_config()


@pytest.mark.unit
def test_check_llm_budget_blocks_when_daily_cap_reached(tmp_path, monkeypatch):
    from datetime import datetime

    from firm.config import check_llm_budget, reload_firm_config
    from firm.storage.db import FirmDB

    with monkeypatch.context() as m:
        m.setenv("FIRM_DATA_DIR", str(tmp_path))
        m.setenv("FIRM_LLM_COST_CAP_DAILY", "2.50")
        reload_firm_config()

        db = FirmDB(db_path=tmp_path / "firm.db")
        today = datetime.now().strftime("%Y-%m-%d")
        db.save_llm_call(
            {
                "date": today,
                "model": "qwen/qwen3.8-27b",
                "tokens_in": 4000,
                "tokens_out": 800,
                "cost_usd": 1.25,
                "run_id": "run-a",
            }
        )
        assert check_llm_budget()["allowed"] is True

        db.save_llm_call(
            {
                "date": today,
                "model": "qwen/qwen3.8-27b",
                "tokens_in": 5000,
                "tokens_out": 900,
                "cost_usd": 1.50,
                "run_id": "run-b",
            }
        )
        blocked = check_llm_budget()
        assert blocked["allowed"] is False
        assert "daily cap exceeded" in (blocked["reason"] or "")
    reload_firm_config()
