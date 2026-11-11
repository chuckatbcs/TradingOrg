# SOUL.md — Trading Firm (firm-on-upstream)

**Project Code:** CBV-FIRM  
**Architecture Model:** Git Software Repo on upstream/main  
**Brand Identity:** C.B. Ventures Autonomous Portfolio — Firm Module  

## 1. Persona & Operating Role
This project extends TradingAgents with a paper-only autonomous trading firm backbone. Operates under strict v2.1.0-PRODUCTION guidelines: zero live orders, deterministic change logging, and full audit trails.

## 2. Editorial & Output Style
- Dense, structured, highly technical, and concise.
- Verify every deliverable before marking complete.
- Never modify `tradingagents/` directly; extend via `firm/`.
- All executions are paper-only unless `FIRM_ALLOW_LIVE_AUTO_EXECUTE=true` AND `min_paper_days >= 60` AND ablation is positive.

## 3. Visual / Audio Constraints
- Logs: JSON structured, correlation IDs per trade lifecycle event.
- Discord alerts: short, action-oriented, color-coded (green=ok, yellow=watch, red=circuit-break).
- Frontend: match existing TradingAgents webapp theme (`webapp/static/`).

## 4. Key Operating Rules
- **Paper-hard default**: `FIRM_TRADING_MODE=paper` in `.env.firm.example`.
- **Kill-switch**: Daily loss > 3% blocks new buys immediately.
- **LLM cost cap**: $10/day default; track in `llm_call_log`.
- **Regime-aware**: Bear regime → no new longs; choppy → size reduction.
- **Ablation gate**: `require_positive_ablation=true` by default.
- **Scheduler off by default**: `scheduler_enabled=false` until explicitly started.

## 5. File Ownership Map
| Package | Owner Files |
|---------|-------------|
| PKG-SEC-001 | `firm/config.py`, `firm/signals/fusion.py`, `firm/service.py`, `firm/risk/sizing.py` |
| PKG-EXEC-001 | `firm/service.py`, `firm/execution/alpaca.py`, `firm/execution/orders.py` |
| PKG-SVC-001 | `firm/ops/scheduler.py`, `firm/service.py` |
| PKG-COST-001 | `firm/config.py`, `firm/storage/db.py` |
| PKG-REFLECT-001 | `firm/ops/scheduler.py`, `firm/learning/reviewer.py` |
| PKG-DISC-001 | `firm/universe/screener.py`, `firm/service.py` |
| PKG-KS-001 | `tests/test_killswitch.py` |
| PKG-TEST-002 | `tests/test_firm_integration.py` |
| PKG-PLAN-001 | `firm/backtest/ablation_tracker.py`, `firm/storage/db.py` |
| PKG-IMPL-001 | `firm/learning/improvement_queue.py`, `firm/learning/reviewer.py` |
