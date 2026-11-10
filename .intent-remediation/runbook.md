# Runbook — TradingOrg Agent Trading Firm

## Environment setup
```powershell
cd C:\Users\cblac\TradingOrg
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev,firm]"
copy .env.example .env   # fill: ALPACA_API_KEY, ALPACA_SECRET_KEY, ALPHA_VANTAGE_API_KEY, OPENROUTER_API_KEY, DISCORD_WEBHOOK_URL
# FRED_API_KEY is present but inert (firm/ does not use FRED)
```

## Required `.env` keys
| Key | Source | Notes |
|-----|--------|-------|
| `ALPACA_API_KEY` | Alpaca paper dashboard | required |
| `ALPACA_SECRET_KEY` | Alpaca paper dashboard | required |
| `ALPHA_VANTAGE_API_KEY` | alphavantage.co | free, 25 req/day |
| `FRED_API_KEY` | fred.stlouisfed.org | optional, inert in firm/ |
| `OPENROUTER_API_KEY` | openrouter.ai | free tier |
| `DISCORD_WEBHOOK_URL` | Discord channel webhook | alerts |

## Firm config defaults (`firm/config.py`)
- `trading_mode=paper`, `allow_live_auto_execute=false`
- `max_positions=15`, `max_position_pct=0.05`, `daily_loss_limit_pct=0.03`, `risk_per_trade=0.012`
- `quant_min_score=60.0`, `fusion_entry_threshold=0.5`, `entry_ratings=("Buy","Overweight")`
- `scheduler_enabled=false`, `premarket_screen_top_n=5`, `universe_mode=watchlist`

## Smoke test (1-ticker, cheap — no LLM call)
```powershell
.venv\Scripts\python.exe scripts/smoke_firm_fusion.py
# Expect: fused_signals row count 0→1, all fields queryable
```

## Full TradingAgents run (1 ticker)
```powershell
.venv\Scripts\python.exe -m cli.main   # interactive: pick ticker, date, provider
# unattended:
.venv\Scripts\python.exe -c "
from tradingagents.graph.trading_graph import TradingAgentsGraph
g = TradingAgentsGraph()
g.propagate('AAPL', '2026-11-09')
"
```

## Firm full cycle (fusion → paper order)
```powershell
.venv\Scripts\python.exe -c "
from firm.service import evaluate_and_store_fusion, execute_fused_run
run = {'id': 'manual-AAPL-2026-11-09', 'ticker': 'AAPL', 'trade_date': '2026-11-09', 'reports': {...}}
record = evaluate_and_store_fusion(run)   # writes firm.db fused_signals
execute_fused_run({'fused_signal': record})  # killswitch → sector cap → ATR size → Alpaca paper order
"
```

## Scheduler (currently OFF)
APScheduler jobs exist: `job_premarket_scan`, `job_midday_check`, `job_close_review`.
Enable by setting `scheduler_enabled=true` in `.env` and running as a persistent process (machine-service policy: register as documented service, not fire-and-forget).

## Kill switch / guardrails
- Bear regime → `regime_multiplier=0.0` → all entries blocked.
- Daily loss >3% → `kill_switch.check_daily_loss(auto_trigger=True)` → blocks all new buys.
- `allow_live_auto_execute=false` → paper-only; no real money ever flows without explicit user approval + 60+ trading days paper record + positive ablation.

## Observability
- `firm.db` at `~/.tradingagents/firm/firm.db` — tables: `fused_signals`, `executions`, `positions`, `kill_switch_events`, `lessons`.
- HTML reports per TradingAgents run in run output folder.
- Discord alerts via `firm.ops.notifications`.

## One-line daily flow
Premarket screen (top-5 watchlist) → TradingAgents per ticker → hybrid fusion gate → ATR-sized Alpaca paper order → midday kill-switch/monitor → close-of-day regime review → lessons injected → next run.
