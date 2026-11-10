"""High-level firm operations for the web API."""

from __future__ import annotations

import logging
import signal
import sys

import yfinance as yf

from firm.config import FIRM_CONFIG
from firm.ops import scheduler as firm_scheduler
from firm.config import live_mode, paper_trading_days_count, ablation_positive
from firm.execution.audit import log_execution, log_fused_signal
from firm.execution.orders import execute_market_order
from firm.ops.killswitch import KillSwitch
from firm.portfolio.sync import sync_positions
from firm.risk.manager import PositionInfo, check_sector_limit
from firm.risk.sizing import apply_regime_size_multiplier, compute_order_qty
from firm.signals.fusion import fuse_run
from firm.universe.watchlist import sector_for

logger = logging.getLogger(__name__)


def evaluate_and_store_fusion(run: dict) -> dict:
    signal = fuse_run(run)
    record = signal.to_dict()
    log_fused_signal(record)
    return record


def execute_fused_run(run: dict) -> dict:
    """Paper-execute a completed run when fused signal passes all gates."""
    # Safety: verify live mode is allowed before any execution
    if not live_mode():
        return {
            "status": "blocked",
            "reason": "live_mode_not_allowed",
            "fused": run.get("fused_signal")
            or evaluate_and_store_fusion(run),
            "action_needed": [
                "Set FIRM_ALLOW_LIVE_AUTO_EXECUTE=true",
                f"Ensure paper_trading_days >= {FIRM_CONFIG.min_paper_days}",
                "Set FIRM_REQUIRE_POSITIVE_ABLATION=false or confirm ablation_positive",
            ],
        }

    # Safety: verify paper days threshold
    paper_days = paper_trading_days_count()
    if paper_days < FIRM_CONFIG.min_paper_days:
        return {
            "status": "blocked",
            "reason": "insufficient_paper_days",
            "fused": run.get("fused_signal")
            or evaluate_and_store_fusion(run),
            "action_needed": [
                f"Need paper_trading_days >= {FIRM_CONFIG.min_paper_days}, "
                f"current: {paper_days}",
            ],
        }

    # Safety: verify ablation flag is positive
    if FIRM_CONFIG.require_positive_ablation and not ablation_positive():
        return {
            "status": "blocked",
            "reason": "ablation_not_positive",
            "fused": run.get("fused_signal")
            or evaluate_and_store_fusion(run),
            "action_needed": [
                "Run ablation review and confirm positive result",
            ],
        }

    record = run.get("fused_signal") or evaluate_and_store_fusion(run)

    if not record.get("fused_pass"):
        return {"status": "blocked", "reason": "fused_signal_failed", "fused": record}

    ks = KillSwitch()
    blocked, block_reason = ks.new_buy_blocked()
    if blocked:
        return {"status": "blocked", "reason": block_reason, "fused": record}

    loss_check = ks.check_daily_loss(auto_trigger=True)
    if loss_check.get("triggered"):
        return {"status": "blocked", "reason": "kill_switch_triggered", "fused": record}

    ticker = record.get("ticker") or run.get("ticker", "")
    positions = sync_positions()

    if len(positions) >= FIRM_CONFIG.max_positions:
        return {
            "status": "blocked",
            "reason": f"max_positions ({FIRM_CONFIG.max_positions})",
            "fused": record,
        }

    sector = sector_for(ticker)
    pos_infos = [
        PositionInfo(symbol=p["ticker"], sector=p.get("sector", "Other"))
        for p in positions
    ]
    if not check_sector_limit(sector, pos_infos):
        return {"status": "blocked", "reason": f"sector_cap:{sector}", "fused": record}

    try:
        hist = yf.Ticker(ticker).history(period="3mo", interval="1d")
        if hist.empty:
            return {"status": "blocked", "reason": "no_price_data", "fused": record}
        entry_price = float(hist["Close"].iloc[-1])
        high = hist["High"]
        low = hist["Low"]
        close = hist["Close"]
        tr = (high - low).combine((high - close.shift()).abs(), max).combine(
            (low - close.shift()).abs(), max
        )
        atr = float(tr.rolling(14).mean().iloc[-1])
    except Exception as exc:
        return {"status": "blocked", "reason": f"pricing_error:{exc}", "fused": record}

    try:
        from firm.execution import alpaca as alpaca_client
    except ImportError as exc:
        return {"status": "blocked", "reason": f"alpaca_import_error:{exc}", "fused": record}

    # Safety gate: block if credentials are missing before any network call
    if not alpaca_client.validate_credentials():
        return {"status": "blocked", "reason": "missing_alpaca_credentials", "fused": record}

    try:
        account = alpaca_client.get_account()
        equity = float(account.get("equity", 0))
    except Exception as exc:
        return {"status": "blocked", "reason": f"account_error:{exc}", "fused": record}

    shares, position_pct, stop, target = compute_order_qty(
        equity=equity,
        entry_price=entry_price,
        atr=atr,
    )
    regime_mult = float(record.get("regime_multiplier") or 1.0)
    shares = apply_regime_size_multiplier(shares, regime_mult)
    if shares <= 0:
        return {"status": "blocked", "reason": "zero_shares_after_sizing", "fused": record}

    result = execute_market_order(
        run_id=run.get("id"),
        symbol=ticker,
        side="buy",
        qty=shares,
    )
    exec_record = {
        "run_id": run.get("id"),
        "ticker": ticker,
        "side": "buy",
        "qty": shares,
        "notional": round(shares * entry_price, 2),
        "order_id": result.get("order_id"),
        "status": result.get("status", "unknown"),
        "message": result.get("reason"),
    }
    log_execution(exec_record)
    sync_positions()

    return {
        "status": result.get("status"),
        "order_id": result.get("order_id"),
        "qty": shares,
        "entry_price": entry_price,
        "stop_loss": stop,
        "take_profit": target,
        "position_pct": position_pct,
        "fused": record,
        "execution": exec_record,
        }


def scheduler_state() -> dict:
    """Return the current scheduler state."""
    enabled = FIRM_CONFIG.scheduler_enabled
    if not enabled:
        return {
            "enabled": False,
            "running": False,
            "message": "scheduler disabled (scheduler_enabled=False)",
        }
    running = firm_scheduler._scheduler is not None
    return {
        "enabled": True,
        "running": running,
        "message": "scheduler enabled",
    }


def start_scheduler_service() -> bool:
    """Start the scheduler via the firm/service.py API layer.

    Returns True if the scheduler was started; False if disabled or already running.
    """
    if not FIRM_CONFIG.scheduler_enabled:
        logger.info("scheduler not starting — scheduler_enabled=False")
        return False
    firm_scheduler.start_scheduler()
    return True


def stop_scheduler_service() -> bool:
    """Stop the scheduler via the firm/service.py API layer.

    Returns True if the scheduler was stopped; False if it was not running.
    """
    if firm_scheduler._scheduler is None:
        logger.info("scheduler not running — nothing to stop")
        return False
    firm_scheduler.stop_scheduler()
    return True


def serve(force_stop: bool = False) -> None:
    """CLI entry point: start or stop the persistent daily scheduler.

    Toggle semantics:
    - If force_stop=True, always stop.
    - Otherwise, toggle based on current state.
    """
    state = scheduler_state()
    if force_stop or state["running"]:
        stop_scheduler_service()
        print("Scheduler stopped.")
    else:
        start_scheduler_service()
        print("Scheduler started.")


def _handle_shutdown(signum: int, frame) -> None:
    """Graceful shutdown handler for SIGINT / SIGTERM."""
    logger.info("received signal %s — shutting down scheduler gracefully", signum)
    stop_scheduler_service()
    sys.exit(0)


# Register graceful shutdown on SIGINT / SIGTERM for Windows services
try:
    import signal
    import sys

    signal.signal(signal.SIGINT, _handle_shutdown)
    signal.signal(signal.SIGTERM, _handle_shutdown)
except (ValueError, OSError):
    # Signal handling may fail in non-main threads
    pass