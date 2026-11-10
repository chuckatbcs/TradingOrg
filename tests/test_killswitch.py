"""Unit tests for the kill-switch trigger paths and session (market-hours) gate."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from firm.execution.orders import _regular_market_open, evaluate_execution
from firm.ops.killswitch import (
    KillSwitch,
    KillSwitchResult,
    evaluate_kill_switch,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _seed_state(data_dir: Path, baseline_equity: float) -> None:
    (data_dir / "kill_state.json").write_text(
        json.dumps({"baseline_equity": baseline_equity}), encoding="utf-8"
    )


def _make_killswitch_config(data_dir: Path) -> MagicMock:
    cfg = MagicMock()
    cfg.data_dir = data_dir
    cfg.daily_loss_limit_pct = 0.03
    cfg.alpaca_api_key = "k"
    cfg.alpaca_secret_key = "s"
    cfg.max_entry_spread_pct = 0.003
    cfg.can_auto_execute.return_value = {"allowed": True, "reason": None, "required": []}
    return cfg


# ---------------------------------------------------------------------------
# Daily-loss breach (acceptance criterion #1)
# ---------------------------------------------------------------------------

@pytest.mark.unit
def test_daily_loss_breaches_block(tmp_path):
    """Simulate -4% daily loss -> new_buy_blocked() returns blocked."""
    baseline = 100_000.0
    equity = 96_000.0  # -4% drawdown
    _seed_state(tmp_path, baseline)

    mock_alpaca = MagicMock()
    mock_alpaca.get_account.return_value = {"equity": equity}
    mock_alpaca.get_positions.return_value = []

    mock_config = _make_killswitch_config(tmp_path)
    mock_db = MagicMock()

    with (
        patch("firm.ops.killswitch.alpaca", mock_alpaca),
        patch("firm.ops.killswitch.FIRM_CONFIG", mock_config),
        patch("firm.ops.killswitch.FirmDB", return_value=mock_db),
    ):
        result = evaluate_kill_switch()

        assert isinstance(result, KillSwitchResult)
        assert result.triggered is True
        assert result.loss_pct == pytest.approx(-0.04)
        assert result.equity == pytest.approx(equity)

        state_after = json.loads((tmp_path / "kill_state.json").read_text(encoding="utf-8"))
        assert "new_buy_block_until" in state_after

        ks = KillSwitch()
        blocked, reason = ks.new_buy_blocked()
        assert blocked is True
        assert reason == "loss_protection_new_buy_block"

        mock_db.save_kill_event.assert_called_once()


# ---------------------------------------------------------------------------
# Within limits — no false block (acceptance criterion #2)
# ---------------------------------------------------------------------------

@pytest.mark.unit
def test_within_limits_allows(tmp_path):
    """Simulate -1% daily loss -> trade is allowed (not blocked)."""
    baseline = 100_000.0
    equity = 99_000.0  # -1% drawdown, inside 3% limit
    _seed_state(tmp_path, baseline)

    mock_alpaca = MagicMock()
    mock_alpaca.get_account.return_value = {"equity": equity}
    mock_alpaca.get_positions.return_value = []

    mock_config = _make_killswitch_config(tmp_path)

    with (
        patch("firm.ops.killswitch.alpaca", mock_alpaca),
        patch("firm.ops.killswitch.FIRM_CONFIG", mock_config),
    ):
        result = evaluate_kill_switch()

        assert isinstance(result, KillSwitchResult)
        assert result.triggered is False
        assert result.message == "within_limit"

        state_after = json.loads((tmp_path / "kill_state.json").read_text(encoding="utf-8"))
        assert "new_buy_block_until" not in state_after

        ks = KillSwitch()
        blocked, reason = ks.new_buy_blocked()
        assert blocked is False
        assert reason == ""


# ---------------------------------------------------------------------------
# Market-hours gate (acceptance criterion #3)
# ---------------------------------------------------------------------------

@pytest.mark.unit
def test_market_hours_gate_off_hours():
    """Outside regular market hours -> gate rejects (before open and after close)."""
    from zoneinfo import ZoneInfo

    ET = ZoneInfo("America/New_York")
    pre_open = datetime(2026, 11, 10, 8, 15, tzinfo=ET)
    after_close = datetime(2026, 11, 10, 16, 30, tzinfo=ET)

    is_open_pre, reason_pre = _regular_market_open(now=pre_open)
    is_open_post, reason_post = _regular_market_open(now=after_close)

    assert is_open_pre is False
    assert "before_entry_window" in reason_pre

    assert is_open_post is False
    assert "after_entry_window" in reason_post

    # evaluate_execution must also reject during off-hours (hours gate runs first).
    mock_config = MagicMock()
    mock_config.can_auto_execute.return_value = {"allowed": True, "reason": None, "required": []}
    mock_config.trading_mode = "paper"
    mock_config.max_entry_spread_pct = 0.003

    with (
        patch("firm.execution.orders.FIRM_CONFIG", mock_config),
        patch(
            "firm.execution.orders._regular_market_open",
            return_value=(False, "market_closed:before_entry_window"),
        ),
    ):
        decision = evaluate_execution(symbol="AAPL", side="sell")
    assert decision.allowed is False
    assert "market_closed" in decision.reason


@pytest.mark.unit
def test_market_hours_gate_during_hours():
    """During regular market hours -> gate allows (hours gate clears)."""
    from zoneinfo import ZoneInfo

    ET = ZoneInfo("America/New_York")
    midday = datetime(2026, 11, 10, 12, 0, tzinfo=ET)

    is_open, reason = _regular_market_open(now=midday)
    assert is_open is True, f"expected midday to be open; got {reason}"

    mock_config = MagicMock()
    mock_config.can_auto_execute.return_value = {"allowed": True, "reason": None, "required": []}
    mock_config.trading_mode = "paper"
    mock_config.max_entry_spread_pct = 0.003

    mock_alpaca = MagicMock()
    mock_alpaca.get_latest_quote.return_value = {"ap": 150.02, "bp": 150.00}

    with (
        patch("firm.execution.orders.FIRM_CONFIG", mock_config),
        patch("firm.execution.orders.alpaca_client", mock_alpaca),
        patch(
            "firm.execution.orders._regular_market_open",
            return_value=(True, "market_open"),
        ),
    ):
        decision = evaluate_execution(symbol="AAPL", side="buy")

    assert decision.allowed is True
    assert decision.reason == "allowed"
