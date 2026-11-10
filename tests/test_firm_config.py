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
        paper_trading_days_count=60,
        allow_live_auto_execute=True,
    )
    # Paper days guard applies even without live mode enabled; supply enough days
    # so we reach the credentials check below.
    with monkeypatch.context() as m:
        from firm.config import paper_trading_days_count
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
