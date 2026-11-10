# Intent & Remediation — TradingOrg Agent Trading Firm (v2.1.0 skill)

## Core purpose
A fully functioning **agent trading firm** — a daily paper-trading experiment that runs a closed-loop: discover tickers → test (backtest/smoke) → trade (hybrid fusion gate → Alpaca paper execution) → reflect (regime review + lessons injection) → plan (strategy/model-tier adjustment) → implement (build/improve the app itself), repeating every trading day.

## Target personas
- Solo operator (the user): reviews daily signals, approves model tiers, monitors kill-switch events.
- The agent trading system itself: autonomous discovery, testing, trading, reflection, planning, implementation.
- Auditor/reviewer: verifies audit trail in `firm.db`, HTML reports, Discord alerts.

## Value proposition
- Zero real-money risk (paper-only, kill-switch gated).
- Hybrid quant+LLM decision engine (TradingAgents v0.7.1 + firm/ fusion).
- Closed-loop self-improvement: lessons from each day feed the next run.

## Non-goals
- Live auto-execution (hard-blocked until 60+ trading days paper + positive ablation).
- FRED macro integration (inert in firm/; regime uses yfinance SPY).
- Multi-user / multi-account.

## Explicit intent (documented / promised)
| Capability | Source | State |
|---|---|---|
| TradingAgents multi-agent pipeline (4 analysts → debate → trader → risk) | README, tradingagents/graph | VERIFIED_WORKING |
| Unattended `--ticker/--date` CLI runs + checkpoint resume | README, CLI | VERIFIED_WORKING |
| Hybrid quant+LLM fusion gate | firm/signals/ | VERIFIED_WORKING (smoke test PASS) |
| ATR risk sizing + regime multiplier | firm/service.py, firm/signals/fusion.py | VERIFIED_WORKING |
| Alpaca paper execution | firm/execution/alpaca.py, orders.py | UNVERIFIED (keys present, no live order sent) |
| Kill-switch: new-buy block + daily-loss auto-trigger | firm/ops/killswitch.py | UNVERIFIED |
| Scheduler: premarket/midday/close jobs | firm/ops/scheduler.py | PARTIAL_OR_BROKEN (scheduler_enabled=false, no persistent process) |
| Lessons injection → TradingMemoryLog + firm.db | firm/learning/reviewer.py | UNVERIFIED |
| Discord alerts | firm/ops/notifications.py | UNVERIFIED |
| Backtest sweep harness | firm/backtest/hybrid_backtest.py | UNVERIFIED |

## Implicit intent (implied by structure, stubs, half-wired paths)
| Capability | Evidence | State |
|---|---|---|
| Discovery loop (automated ticker screening → top-5) | `premarket_screen_top_n=5`, `universe_mode=watchlist`, Alpaca screening tools mentioned in Q5 decision | PARTIAL_OR_BROKEN (watchlist only; no market screener automation) |
| Testing loop (backtest → validate → smoke) | `firm/backtest/hybrid_backtest.py`, `scripts/smoke_firm_fusion.py` | PARTIAL_OR_BROKEN (smoke test exists; backtest not wired into daily loop) |
| Trading loop (daily cycle per ticker) | `firm/service.py` execute_fused_run | IMPLEMENTED_UNVERIFIED |
| Reflection loop (end-of-day review → lessons) | `firm/learning/reviewer.py` run_regime_review | IMPLEMENTED_UNVERIFIED |
| Planning loop (model tier / strategy adjustment) | `.env` model tiers, Q1–Q7 config answers | MISSING (no ablation vs SPY, no tier switcher) |
| Implementation loop (app self-improvement) | None present | MISSING |

## Intent-vs-Reality Matrix (6-state)
| Capability | State | Evidence | Gap |
|---|---|---|---|
| TradingAgents pipeline | VERIFIED_WORKING | imports verified, CLI present | none |
| Hybrid fusion gate | VERIFIED_WORKING | smoke test PASS, row_id=1 in firm.db | none |
| Alpaca paper execution | UNVERIFIED | keys in .env, client present | no live order ever sent |
| Kill switch | UNVERIFIED | code present, defaults set | never triggered/tested |
| Scheduler | PARTIAL_OR_BROKEN | jobs defined, scheduler_enabled=false | no persistent process |
| Lessons injection | IMPLEMENTED_UNVERIFIED | reviewer.py complete, never run | no end-of-day execution |
| Discovery loop | PARTIAL_OR_BROKEN | watchlist mode, top_n=5 config | no automated screening |
| Testing loop | PARTIAL_OR_BROKEN | smoke test written, backtest exists | not wired into daily cycle |
| Trading loop | IMPLEMENTED_UNVERIFIED | service.py execute_fused_run | no daily cron trigger |
| Reflection loop | IMPLEMENTED_UNVERIFIED | reviewer.py run_regime_review | not scheduled |
| Planning loop | MISSING | model tiers in .env | no ablation vs SPY, no tier switcher |
| Implementation loop | MISSING | none | no app self-improvement |

## Assumptions (non-blocking, logged per skill)
1. FRED API key is inert — regime detection uses yfinance SPY; no alternative needed.
2. OpenRouter free tier is the LLM provider; quick model `thinkingmachines/inkling-2-small:free`, deep model `google/gemma-4-31b-it:free`.
3. User will run trades only on market days (Mon–Fri, 9:30–16:00 ET).
4. Paper mode is a hard guardrail — live auto-execute requires explicit user approval + 60+ trading days paper record + positive ablation vs SPY.

## Remediation target
Build out the four missing loops (discovery, testing, reflection scheduled, planning/ablation, implementation) and verify the unverified ones (Alpaca order, kill switch, scheduler persistent process, lessons injection). All under `firm/` without touching upstream `tradingagents/` core.
