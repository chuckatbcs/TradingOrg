"""Regression tests for fail-closed execution gates, paper order submission, and scheduler candidate handling."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from firm.config import FirmConfig
from firm.execution import alpaca as alpaca_client
from firm.execution.orders import evaluate_execution
from firm.ops.scheduler import job_premarket_scan


@pytest.mark.unit
def test_evaluate_execution_fails_closed_when_can_auto_execute_disallowed():
    cfg = FirmConfig(
        trading_mode="paper",
        alpaca_api_key="",
        alpaca_secret_key="",
        min_paper_days=60,
    )
    with (
        patch("firm.execution.orders.FIRM_CONFIG", cfg),
        patch("firm.execution.orders._regular_market_open", return_value=(True, "market_open")),
    ):
        decision = evaluate_execution(symbol="AAPL", side="sell")

    assert decision.allowed is False
    assert "insufficient_paper_days" in decision.reason


@pytest.mark.unit
def test_submit_paper_order_posts_to_paper_orders_endpoint():
    with patch.object(alpaca_client, "_request", return_value={"id": "ord-1", "status": "accepted"}) as mock_req:
        res = alpaca_client.submit_paper_order(symbol="msft", qty=3, side="BUY")

    assert res["id"] == "ord-1"
    mock_req.assert_called_once_with(
        "POST",
        "https://paper-api.alpaca.markets/v2/orders",
        json={
            "symbol": "MSFT",
            "qty": "3",
            "side": "buy",
            "type": "market",
            "time_in_force": "day",
        },
    )


@pytest.mark.unit
def test_job_premarket_scan_handles_candidate_dicts_when_none_queued():
    fake_result = {
        "candidates": [{"ticker": "JPM", "score": 82.5}, {"ticker": "DIS", "score": 78.0}],
        "queued": [],
    }
    mock_ks = MagicMock(triggered=False)
    with (
        patch("firm.ops.scheduler.evaluate_kill_switch", return_value=mock_ks),
        patch("firm.ops.screen_queue.queue_screener_finalists", return_value=fake_result),
        patch("firm.ops.scheduler.notify") as mock_notify,
    ):
        out = job_premarket_scan()

    assert out == fake_result
    mock_notify.assert_called_once()
    assert "JPM, DIS" in mock_notify.call_args.args[1]
