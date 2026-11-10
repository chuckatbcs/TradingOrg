"""1-ticker end-to-end smoke test for the firm fusion pipeline.

Creates a synthetic completed TradingAgents run for one ticker and runs it
through fuse_signal -> log_fused_signal -> FirmDB.save_fused_signal, then
verifies a fused_signals row landed in firm.db.

Uses real yfinance price data (free) and real regime detection (SPY vs 20-SMA).
The LLM leg is fed a synthetic "Buy" decision text — parse_rating() is pure
text parsing, so no LLM call is made (keeps this cheap on free tiers).
"""
from __future__ import annotations

import sys
from datetime import date

from firm.config import FIRM_CONFIG
from firm.signals.fusion import fuse_signal
from firm.storage.db import FirmDB

TICKER = "AAPL"


def main() -> int:
    # Count rows before
    db = FirmDB()
    before = len(db.list_fused_signals())

    run = {
        "id": f"smoke-{TICKER}-{date.today().isoformat()}",
        "ticker": TICKER,
        "trade_date": date.today().isoformat(),
        "reports": {
            # Synthetic decision text — parse_rating() extracts "Buy" from it.
            "final_trade_decision": (
                f"DECISION: Buy {TICKER}. "
                "Fundamentals look solid, technicals are bullish, "
                "sentiment is positive, and news flow is supportive. "
                "Risk-adjusted entry is favorable at current levels."
            ),
        },
    }

    signal = fuse_signal(run, side="buy")
    record = signal.to_dict()
    row_id = FirmDB().save_fused_signal(record)

    after = len(db.list_fused_signals())
    print(f"fused_pass={signal.fused_pass}")
    print(f"quant_pass={signal.quant_pass} quant_score={signal.quant_score}")
    print(f"llm_pass={signal.llm_pass} llm_rating={signal.llm_rating} llm_score={signal.llm_score}")
    print(f"regime={signal.regime} regime_multiplier={signal.regime_multiplier}")
    print(f"fused_score={signal.fused_score} threshold={FIRM_CONFIG.fusion_entry_threshold}")
    print(f"rows_before={before} rows_after={after} row_id={row_id}")

    ok = after > before
    print("SMOKE TEST:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
