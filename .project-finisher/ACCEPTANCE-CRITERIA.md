# Acceptance Criteria — TradingOrg Project

## Canonical Requirements (from Production-Status.md)

### Wave 0 (Complete)
- [x] PKG-SEC-001: Live-execute guardrail; paper days, ablation gates
- [x] PKG-EXEC-001: Paper-order routing; fused_pass short-circuit
- [x] PKG-SVC-001: Scheduler with pre_market, post_market, weekly_rebalance jobs
- [x] PKG-TEST-001: 7/7 analyst tests fixed
- [x] PKG-TEST-002: Integration test propagation→fuse→DB row

### Wave 1 (Complete)
- [x] PKG-DISC-001: Automated ticker discovery screener → top-5 queue
- [x] PKG-KS-001: Kill-switch trigger paths unit-tested
- [x] PKG-COST-001: LLM call counter + daily cost cap circuit breaker
- [x] PKG-REFLECT-001: End-of-day regime review wired into scheduler
- [x] PKG-PLAN-001: Ablation tracker + hybrid_backtest wiring
- [x] PKG-IMPL-001: Self-improvement queue from ablation deltas

### Wave 2+ (Pending)
- [ ] PKG-OBS-001: Metrics exporter (Prometheus) for orders/day, fusion scores, kill switches
- [ ] PKG-DEPLOY-001: Dockerfile firm target + CI branch coverage
- [ ] PKG-DOCS-001: DEPLOYMENT.md, OPERATIONS.md runbook

## Frontend Acceptance Criteria

| ID | Criterion | Status | Evidence |
|----|-----------|--------|----------|
| AC-001 | Health dot shows green when backend reachable | PASS | `/api/health` returns ok, `dot ok` class |
| AC-002 | Model dropdown populates from `/api/models` | PASS | 11 models listed, selectable |
| AC-003 | Preset selection changes deep/quick models | PASS | Preset change triggers UI update |
| AC-004 | Queue button disabled until verify/health passes | PASS | Relaxed gating (`lastVerify?.ok \|\| healthOk`) verified in `app.js:526` |
| AC-005 | Run analysis creates job in queue | PASS | Historical + OpenRouter runs verified (`2026-11-13T06-28-00Z-run007`) |
| AC-006 | Firm tools exposed in navigation | PASS | Unified header (`Research`, `Firm Dashboard`, `Pipeline`, `Docs`) + `Run Regime Review` wired |
| FE-001 | All 8 pipeline pages (`/pipeline` + 7 `/pipeline/<stage>`) serve 200 | PASS | `tests/test_webapp_routes.py` + headless browser on `:8050` |
| FE-002 | Valid JS/CSS across all 8 pipeline pages + `app.js` | PASS | `node --check` on all 9 script bundles; zero leaked template `{{` |
| FE-003 | Pipeline settings persist to `/api/firm/settings` & respect `.env` locks | PASS | Browser roundtrip `screener_adx_min` 20→24→reload→reset→20; `.env` keys disabled with badge |
| FE-004 | Execution safety flags (`trading_mode`, `allow_live_auto_execute`, `min_paper_days`, `require_positive_ablation`) locked read-only in UI | PASS | Verified `disabled=true` in browser on `/pipeline/execution` |
| FE-005 | Pipeline overview & detail status match live `/api/firm/config` without contradiction | PASS | `hydrateLivePipeline()` & `hydrateDetailOutputs()` synchronize `can_execute` & `paper_trading_days` |
| FE-006 | Integrated `/docs/<name>` viewer renders themed Markdown + `?raw=1` with zero horizontal overflow | PASS | `test_docs_viewer_html_and_raw` + browser `scrollWidth <= innerWidth` (`756 <= 764`) |
| RL-001 | Cloud/Groq `429` fractional `retry_after` auto-backoff, first-analyst pause/resume, and provider-accurate diagnostics | PASS | `test_web_run_resume.py` + live `JPM` (`after-jpm-429-desktop.png`) verified `paused` + `Resume` visible |
| SEC-001 | `evaluate_execution()` fail-closed `dict` check, `submit_paper_order()` POST `/v2/orders`, DOM `sanitizeHTML`/`escapeHTML`, HTTP security headers | PASS | `test_firm_exec_guards.py` + `test_webapp_routes.py` + `traces/adversarial-after.json` |
| COST-001 | `FirmDB.list_llm_calls()` + `check_llm_budget()` enforced (`429` when daily spend >= cap) | PASS | `test_firm_config.py` + `test_security_headers_aeo_routes_and_llm_budget_gate` |

## Blockers

### BLK-001: Verify button shows "launch skipped" for non-local providers
- **Impact**: User cannot confirm model readiness via UI
- **Root cause**: Verification logic only launches local LM Studio; skips cloud providers
- **Current behavior**: Queue/screen buttons enabled anyway if health check passes
- **Tested**: Health endpoint returns ok, smoke tests pass in run history
