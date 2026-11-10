# Architecture — TradingOrg Agent Trading Firm

## Two-layer stack

### Layer 1: TradingAgents upstream v0.7.1 (`tradingagents/`)
- **Decision engine**: LangGraph multi-agent pipeline — 4 analysts (fundamentals, sentiment/social, technicals, news) → bull/bear debate → research manager → price-grounded trader → risk team → BUY/HOLD/SELL.
- **Portfolio-aware** since v0.5.0; runs with `--ticker/--date` unattended CLI, checkpoint resume, HTML reports.
- **Point-in-time integrity** since v0.5.0: SEC EDGAR data served as-filed; backtests only see data published by the analysis date.
- Data vendors: yfinance (prices, free), Alpha Vantage (fundamentals/news, free 25 req/day), SEC EDGAR, FRED (macro, optional).
- LLM: per-tier providers since v0.6.0; OpenAI-compatible relays (OmniRoute, LM Studio, OpenRouter); structured-output (JSON schema) agent bindings.
- Web frontend: FastAPI + uvicorn (`webapp/server:app`, port 8000).

### Layer 2: Firm execution & ops scaffold (`firm/`) — user's PR #3
- `firm/config.py` — `FirmConfig` loaded from `.env`: paper mode (hard default), risk limits (1.2%/trade, 5% cap, 3% daily loss, 15 max positions, 2xATR stop / 3xATR target), fusion thresholds (quant ≥60, entry threshold 0.5), scheduler (off), universe mode (watchlist).
- `firm/signals/` — hybrid fusion:
  - `quant_gate.py` — `evaluate_quant(ticker)` → score + pass/fail + blockers.
  - `llm_gate.py` — `evaluate_llm(run, side)` → parse rating from decision text → score + pass/fail.
  - `fusion.py` — `fuse_signal(run, side)` → quant_norm × llm_norm × regime_multiplier; all gates must pass.
  - `models.py` — `FusedSignal` dataclass + `to_dict()`.
- `firm/universe/regime.py` — `detect_regime()` via yfinance SPY vs 20-SMA (bull=1.0x, choppy=0.5x, bear=0.0x).
- `firm/execution/` — `alpaca.py` (REST client, paper default), `orders.py` (market-hours/spread/buying-power gates), `audit.py` (log_fused_signal, log_execution).
- `firm/ops/` — `killswitch.py` (new-buy block + daily-loss auto-trigger), `notifications.py` (Discord), `scheduler.py` (APScheduler jobs: premarket_scan, midday_check, close_review), `monitor.py` (position drawdown/SMA20 alerts).
- `firm/learning/reviewer.py` — end-of-day regime review → lessons → `firm.db` + `TradingMemoryLog` injection for next run.
- `firm/storage/db.py` — `FirmDB` (SQLite at `~/.tradingagents/firm/firm.db`): tables `fused_signals`, `executions`, `positions`, `kill_switch_events`, `lessons`.
- `firm/service.py` — `evaluate_and_store_fusion()` and `execute_fused_run()`: full cycle fusion → killswitch → sector cap → ATR sizing → regime multiplier → Alpaca paper market order.
- `firm/backtest/hybrid_backtest.py` — backtest sweep harness.

## Data flow (single ticker)
1. TradingAgents `propagate(ticker, date)` → run dict with analyst reports + final decision.
2. `fuse_signal(run)` → quant gate (real price data) + LLM gate (decision text parse) + regime (SPY vs 20-SMA).
3. If `fused_pass`: kill-switch check → sector cap check → ATR position sizing → regime multiplier → Alpaca paper market order → audit log → `firm.db`.
4. End of day: regime reviewer → lessons injected into `TradingMemoryLog` + `firm.db` lessons table → next run reads them.

## Secrets & config
- `.env` (gitignored): Alpaca keys, Alpha Vantage, FRED (inert in firm/), OpenRouter, Discord webhook.
- `FIRM_TRADING_MODE=paper`, `FIRM_ALLOW_LIVE_AUTO_EXECUTE=false` — live auto-execution requires 60+ trading days paper record + positive ablation.
