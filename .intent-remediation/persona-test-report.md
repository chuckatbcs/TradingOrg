# Phase 4 Persona & Visual Test Report — TradingOrg Agent Trading Firm

## Method
Project does not build/run cleanly (45/45 test collection errors, P0-001). Per skill rules, journeys are documented as BLOCKED (build) with blocking finding IDs; screenshots/visual re-run reserved for post-remediation. Raw command output saved under traces/.

## Personas (6)
1. Solo operator (daily reviewer)
2. Agent trading system (autonomous discovery/test/trade/reflect/plan/implement)
3. Auditor (verifies firm.db audit trail, HTML reports, Discord alerts)
4. New contributor (runs tests, smoke test)
5. Risk reviewer (kill-switch, position sizing, regime)
6. Skeptical evaluator (paper-only guardrails, no real money)

## Critical journeys & status
| # | Journey | Persona | Status | Blocking finding |
|---|---|---|---|---|
| 1 | Run smoke test → fused_signals row in firm.db | New contributor | PASS (smoke_firm_fusion.py row_id=1) | none |
| 2 | Validate Alpaca paper credentials (GET /v2/account) | Solo operator | BLOCKED (build) | P0-002 |
| 3 | Trigger kill-switch (simulate daily-loss breach) | Risk reviewer | BLOCKED (build) | P0-003 |
| 4 | End-of-day regime review → lessons injected | Agent system | BLOCKED (build) | P1-005 |
| 5 | Daily discovery screener → top-5 queue | Agent system | NOT IMPLEMENTED | P1-006 |
| 6 | Weekly ablation vs SPY → model tier decision | Skeptical evaluator | NOT IMPLEMENTED | P1-001 |
| 7 | Run full pytest suite → green | New contributor | BLOCKED (build) | P0-001 |

## Traces saved
- `.intent-remediation/traces/` — pytest collection output (45 errors), ruff output (7 errors).
- `.intent-remediation/screenshots/` — reserved for post-remediation re-run.

## Re-run plan
After P0 (test suite fix), P0-002 (Alpaca credential validation), P0-003 (scheduler persistent process) waves ship, re-run all journeys live with screenshots.
