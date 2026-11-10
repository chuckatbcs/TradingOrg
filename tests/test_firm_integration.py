"""Integration tests: propagate() -> fuse_signal() -> DB row (mocked Alpaca)."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest

from firm.signals.fusion import fuse_signal
from firm.storage.db import FirmDB


def _mock_quant(passed=True, score=80.0):
    from firm.signals.quant_gate import QuantGateResult

    return QuantGateResult(
        passed=passed,
        score=score,
        filters={"trend": passed},
        metrics={"close": 100.0},
        blockers=[] if passed else ["trend"],
    )


def _mock_llm(passed=True, rating="Buy", score=1.0, high_confidence=True):
    from firm.signals.llm_gate import LLMGateResult

    return LLMGateResult(
        passed=passed,
        rating=rating,
        score=score,
        llm_high_confidence=high_confidence,
        blockers=[] if passed else [f"rating {rating}"],
    )


def _mock_regime(label="bull", multiplier=1.0):
    from firm.universe.regime import RegimeState

    return RegimeState(label, multiplier, 500.0, 490.0, "test")


def _propagated_run():
    return {
        "id": "int-test-001",
        "ticker": "AAPL",
        "trade_date": "2026-01-09",
        "reports": {"final_trade_decision": "Rating: Buy"},
    }


@pytest.mark.unit
def test_fuse_creates_db_row(tmp_path):
    run = _propagated_run()
    db_path = tmp_path / "firm.db"

    with (
        patch("firm.signals.fusion.evaluate_quant", return_value=_mock_quant(True, 80.0)),
        patch("firm.signals.fusion.evaluate_llm", return_value=_mock_llm(True, "Buy", 1.0)),
        patch("firm.signals.fusion.detect_regime", return_value=_mock_regime("bull", 1.0)),
    ):
        signal = fuse_signal(run)
        record = signal.to_dict()
        db = FirmDB(db_path=db_path)
        row_id = db.save_fused_signal(record)

    rows = FirmDB(db_path=db_path).list_fused_signals()
    assert len(rows) == 1, f"Expected exactly 1 fused_signals row, got {len(rows)}"
    assert rows[0]["ticker"] == "AAPL"
    assert rows[0]["fused_pass"] is True
    assert row_id == 1


@pytest.mark.unit
def test_bear_regime_blocks_fuse(tmp_path):
    run = _propagated_run()

    with (
        patch("firm.signals.fusion.evaluate_quant", return_value=_mock_quant(True, 90.0)),
        patch("firm.signals.fusion.evaluate_llm", return_value=_mock_llm(True, "Buy", 1.0)),
        patch(
            "firm.signals.fusion.detect_regime",
            return_value=_mock_regime("bear", 0.0),
        ),
    ):
        signal = fuse_signal(run)

    assert signal.fused_pass is False, "regime=bear must block fusion"
    assert signal.fused_score == 0.0
    assert any("bear" in b.lower() for b in signal.blockers), "blocker list must mention bear"

    from firm.service import execute_fused_run

    bad_run = {**run, "fused_signal": signal.to_dict()}
    with (
        patch("firm.service.live_mode", return_value=True),
        patch("firm.service.paper_trading_days_count", return_value=60),
        patch("firm.service.ablation_positive", return_value=True),
    ):
        result = execute_fused_run(bad_run)

    assert result["status"] == "blocked"
    assert result["reason"] == "fused_signal_failed"


@pytest.mark.unit
def test_no_network_calls(tmp_path):
    run = _propagated_run()
    db_path = tmp_path / "firm.db"

    def _blocking(*args, **kwargs):
        raise RuntimeError("network call detected - expected to be mocked")

    patches = [
        patch("requests.request", side_effect=_blocking),
        patch("requests.Session.send", side_effect=_blocking),
        patch("httpx.request", side_effect=_blocking),
        patch(
            "firm.universe.regime.yf.Ticker",
            side_effect=RuntimeError("network call detected - expected to be mocked"),
        ),
        patch(
            "tradingagents.llm_clients.factory.create_llm_client",
            side_effect=RuntimeError("network call detected - expected to be mocked"),
        ),
        patch("firm.signals.fusion.evaluate_quant", return_value=_mock_quant(True, 80.0)),
        patch("firm.signals.fusion.evaluate_llm", return_value=_mock_llm(True, "Buy", 1.0)),
        patch("firm.signals.fusion.detect_regime", return_value=_mock_regime("bull", 1.0)),
    ]

    for p in patches:
        p.start()
    try:
        signal = fuse_signal(run)
        assert signal.fused_pass is True
        record = signal.to_dict()
        FirmDB(db_path=db_path).save_fused_signal(record)
        rows = FirmDB(db_path=db_path).list_fused_signals()
        assert len(rows) == 1
    finally:
        for p in patches:
            p.stop()
