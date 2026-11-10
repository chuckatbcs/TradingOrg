# Remediation Plan — TradingOrg Agent Trading Firm

## Wave ordering (dependency order)

| Wave | Packages | Focus |
|---|---|---|
| **Wave 0 (P0)** | PKG-SEC-001, PKG-TEST-001, PKG-EXEC-001, PKG-SVC-001 | Security guardrail, test suite fix, Alpaca credential validation, persistent scheduler |
| **Wave 1 (P1)** | PKG-DISC-001, PKG-TEST-002, PKG-KS-001, PKG-REFLECT-001, PKG-COST-001 | Discovery screener, integration test, kill-switch tests, regime review wiring, LLM cost circuit breaker |
| **Wave 2 (P2)** | PKG-PLAN-001, PKG-IMPL-001 | Ablation vs SPY tracker, improvement task queue |
| **Wave 3 (P3)** | PKG-ABLATION-001 | Ablation docs + decision log |

## Dependency chain
- PKG-SEC-001: none (Tier 1, security)
- PKG-TEST-001: none (Tier 2, unblocks Phase 4 re-run)
- PKG-EXEC-001: none (Tier 1, credential validation)
- PKG-SVC-001: none (Tier 2, enables scheduler-dependent packages)
- PKG-DISC-001: PKG-EXEC-001 (needs Alpaca client)
- PKG-TEST-002: PKG-TEST-001 (needs green suite)
- PKG-KS-001: PKG-TEST-001 (needs green suite)
- PKG-REFLECT-001: PKG-SVC-001 (needs scheduler)
- PKG-COST-001: none
- PKG-PLAN-001: PKG-TEST-001, PKG-SVC-001
- PKG-IMPL-001: PKG-SVC-001
- PKG-ABLATION-001: PKG-PLAN-001

## Parallel execution within waves
- Wave 0: PKG-SEC-001, PKG-TEST-001, PKG-EXEC-001, PKG-SVC-001 — disjoint files_owned, safe to parallelize
- Wave 1: PKG-DISC-001, PKG-TEST-002, PKG-KS-001, PKG-REFLECT-001, PKG-COST-001 — disjoint files_owned
- Wave 2: PKG-PLAN-001, PKG-IMPL-001 — disjoint files_owned
- Wave 3: PKG-ABLATION-001 — single package

## Gates after each wave
- Run automated gates: pytest (offline), ruff, smoke_firm_fusion.py
- Re-run Phase 4 journeys affected by the wave
- Advance only when all gates pass

## Cross-wave `firm/config.py` sequencing (read before executing waves 0–2)
Three packages touch `firm/config.py` across waves and must be applied in wave order — each extends, never duplicates:

1. **Wave 0 — PKG-SEC-001** adds `FIRM_MIN_PAPER_DAYS=60`, `FIRM_REQUIRE_POSITIVE_ABLATION`, `paper_trading_days_count()`, `ablation_positive()`, and the live-mode guard in `can_auto_execute()`.
2. **Wave 1 — PKG-COST-001** adds `llm_cost_cap_daily` and `check_llm_budget()`.
3. **Wave 2 — PKG-PLAN-001** reads `ablation_positive()` from PKG-SEC-001 (must NOT redefine it) and adds model-tier switcher logic.

Do not merge these packages out of order; later packages assume earlier fields exist.

## Revision notes (post red-team review)
- PKG-EXEC-001 verification now uses `fused_pass=False` short-circuit — **no Alpaca order is ever placed**.
- PKG-SVC-001 verification now uses `start_scheduler()`/`stop_scheduler()` import-based check — no `--dry-run` CLI needed.
- P1-001 testing-loop daily-cycle wiring added to PKG-PLAN-001 (backtest → validate → smoke in the daily cycle).
- Tier 1 (frontier architect/security): PKG-SEC-001, PKG-EXEC-001 — deep reasoning, financial logic
- Tier 2 (full-stack builder): PKG-TEST-001, PKG-DISC-001, PKG-TEST-002, PKG-KS-001, PKG-REFLECT-001, PKG-SVC-001, PKG-COST-001
- Tier 3 (multimodal QA): Phase 4 re-run after each wave
- Tier 4 (fast recon): PKG-PLAN-001, PKG-IMPL-001, PKG-ABLATION-001
