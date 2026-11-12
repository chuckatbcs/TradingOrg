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
| AC-004 | Queue button disabled until verify passes | BLOCKED | Button enabled but verify shows "launch skipped" for non-local |
| AC-005 | Run analysis creates job in queue | PASS | Previous run JPM exists |
| AC-006 | Firm tools exposed in navigation | IN_PROGRESS | Buttons visible, may need verification |

## Blockers

### BLK-001: Verify button shows "launch skipped" for non-local providers
- **Impact**: User cannot confirm model readiness via UI
- **Root cause**: Verification logic only launches local LM Studio; skips cloud providers
- **Current behavior**: Queue/screen buttons enabled anyway if health check passes
- **Tested**: Health endpoint returns ok, smoke tests pass in run history
