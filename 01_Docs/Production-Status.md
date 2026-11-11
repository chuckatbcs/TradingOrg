# Production Status — Trading Firm (firm-on-upstream)

Last updated: 2026-11-10

## Current State
- **Branch:** `firm-on-upstream` (13 commits ahead of upstream/main)
- **Wave 0:** ✅ Complete — SEC/EXEC/SVC/TEST guards enforced
- **Wave 1:** 🔄 In Progress — PKG-PLAN-001 done, PKG-IMPL-001 done
- **Tests:** 69/69 firm tests passing; 23 upstream tests blocked on missing modules

## Milestones

### Wave 0 (Complete)
| Package | Status | Notes |
|---------|--------|-------|
| PKG-SEC-001 | ✅ | Live-execute guardrail; paper days, ablation gates |
| PKG-EXEC-001 | ✅ | Paper-order routing; fused_pass short-circuit |
| PKG-SVC-001 | ✅ | Scheduler with pre_market, post_market, weekly_rebalance jobs |
| PKG-TEST-001 | ⚠️ Partial | 7/7 analyst tests fixed; 41 upstream collection errors out of scope |
| PKG-TEST-002 | ✅ | Integration test: propagate→fuse→DB row (mocked Alpaca) |

### Wave 1 (In Progress)
| Package | Status | Notes |
|---------|--------|-------|
| PKG-DISC-001 | ✅ | Automated ticker discovery screener → top-5 queue |
| PKG-KS-001 | ✅ | Kill-switch trigger paths unit-tested |
| PKG-COST-001 | ✅ | LLM call counter + daily cost cap circuit breaker |
| PKG-REFLECT-001 | ✅ | End-of-day regime review wired into scheduler |
| PKG-PLAN-001 | ✅ | Ablation tracker + hybrid_backtest wiring |
| PKG-IMPL-001 | ✅ | Self-improvement queue from ablation deltas |

### Pending (Wave 2+)
| Package | Description |
|---------|-------------|
| PKG-OBS-001 | Metrics exporter (Prometheus) for orders/day, fusion scores, kill switches |
| PKG-DEPLOY-001 | Dockerfile firm target + CI branch coverage |
| PKG-DOCS-001 | DEPLOYMENT.md, OPERATIONS.md runbook |

## Open Issues
1. 23 upstream tests fail collection due to missing vendor modules (out of scope)
2. No pytest-cov configured yet
3. CI only runs on `main`, not `firm-on-upstream`
4. Dockerfile entrypoint targets CLI, not firm service
5. No structured error hierarchy in `firm/`

## Next Actions
1. Add pytest-cov and measure firm test coverage
2. Update CI workflow for firm branch
3. Create DEPLOYMENT.md and OPERATIONS.md
4. Fix remaining 23 upstream test collection errors (restore vendor stubs)
