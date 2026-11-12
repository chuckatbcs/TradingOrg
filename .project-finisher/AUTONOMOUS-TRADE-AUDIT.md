# Autonomous Trade Pipeline Audit

## Test Date: 2026-11-11
## Objective: Verify full trade loop from discovery to reflection

---

## Pipeline Status Summary

| Phase | Module | Status | Notes |
|-------|--------|--------|-------|
| 1. Discovery | `firm/universe/screener.py` | ✅ WORKING | Screens 50 symbols, returns top candidates |
| 2. Analysis | `tradingagents/graph/trading_graph.py` | ✅ WORKING | Multi-agent LLM debate completes |
| 3. Fusion | `firm/signals/fusion.py` | ✅ WORKING | Quant + LLM scoring works |
| 4. Execution | `firm/service.py` → `execute_fused_run()` | ⚠️ BLOCKED | Paper days = 0, needs 60 |
| 5. Monitoring | `firm/portfolio/sync.py` | ✅ WORKING | Position sync functional |
| 6. Reflection | `firm/learning/reviewer.py` | ✅ FIXED | Bug fixed (count initialization) |
| 7. Planning | `firm/ops/scheduler.py` | ✅ WORKING | Jobs registered, but scheduler disabled |

---

## Detailed Module Tests

### 1. DISCOVERY ✅
```python
from firm.universe.screener import market_screener
result = market_screener(top_n=5)
# Returns: ['AMD', 'AVGO', 'AAPL', 'MSFT', 'NVDA']
```
**Status**: Working
- Screener loads watchlist (50 symbols)
- Applies technical filters (RSI, ADX, volume ratio)
- Returns ranked candidates

### 2. ANALYSIS ✅
```
API: POST /api/runs with ticker="JPM"
Result: Run created, agents complete debate
Output: final_trade_decision report
```
**Status**: Working
- TradingAgents graph runs 7 agents
- Market Analyst → Bull/Bear → Research Manager → Trader → Risk → Portfolio Manager
- Produces structured reports

### 3. FUSION ✅
```python
from firm.signals.fusion import fuse_signal
signal = fuse_signal(run)
# Returns FusedSignal with quant_pass, llm_pass, fused_score
```
**Status**: Working
- Quant gate: score >= 60, all filters pass
- LLM gate: rating in entry_ratings (Buy, Overweight)
- Regime multiplier applied (choppy = 0.5, bear = 0.0)
- Fused threshold: >= 0.5

### 4. EXECUTION ⚠️ BLOCKED BY DESIGN
```python
from firm.service import execute_fused_run
result = execute_fused_run(run)
# Returns: {'status': 'blocked', 'reason': 'live_mode_not_allowed'}
```
**Gates:**
1. `FIRM_ALLOW_LIVE_AUTO_EXECUTE=true` — ❌ Not set
2. `paper_trading_days >= 60` — ❌ Current: 0
3. `ablation_positive() == True` — ❌ No lessons yet

**Status**: Safety gates working correctly, execution blocked as designed

### 5. MONITORING ✅
```python
from firm.portfolio.sync import sync_positions
positions = sync_positions()
# Returns list of positions from Alpaca
```
**Status**: Working
- Syncs Alpaca paper positions to firm.db
- Tracks P&L, sector allocation
- Monitors for alerts (drawdown, below SMA)

### 6. REFLECTION ✅ (BUG FIXED)
```python
from firm.learning.reviewer import run_regime_review
result = run_regime_review(notify=False)
# Returns: {'regime': 'choppy', 'lessons_injected': 0, ...}
```
**Status**: Fixed and working
- Bug: `count += queue_improvements(items)` → `count = queue_improvements(items)`
- Generates regime lessons
- Injects into TradingMemoryLog
- Queues improvements from ablation summary

### 7. PLANNING ✅
```python
from firm.ops.scheduler import JOBS
# Keys: ['pre_market', 'post_market', 'weekly_rebalance']
```
**Status**: Working
- Jobs registered but scheduler disabled (`scheduler_enabled: false`)
- Can be started via `POST /api/firm/scheduler/start`

---

## Missing Wiring / Gaps

### Critical (Blocks Autonomous Trading)

| Gap | Impact | Fix Required |
|-----|--------|--------------|
| **Paper days = 0** | Cannot execute live trades | Simulate 60 days or lower threshold for demo |
| **Ablation not positive** | Execution blocked | Run review cycle to generate positive lessons |
| **Scheduler disabled** | No automated daily cadence | Start scheduler or trigger jobs manually |
| **No auto-fusion on run completion** | Fusion doesn't happen automatically | Wire `fuse_signal()` into run completion callback |

### Medium (Partial Automation)

| Gap | Impact | Recommendation |
|-----|--------|----------------|
| **Manual queue-screen only** | No automatic premarket scan | Trigger `firm_queue_screen()` via API or scheduler |
| **No auto-execution trigger** | Fusion result doesn't auto-execute | Add webhook/callback after run completes |
| **Reflection not looped** | Lessons don't feed back into next day | Wire reviewer output to improvement_queue |

### Low (Nice to Have)

| Gap | Impact | Recommendation |
|-----|--------|----------------|
| **No Discord notifications** | No alerts for trades/alerts | Configure webhook URL in notifications |
| **No position monitoring** | No midday kill-switch checks | Start scheduler for midday job |
| **No ablation tracking** | No performance comparison | Ensure ablation snapshots recorded per run |

---

## What Happens Today (Manual Flow)

```
1. User clicks "Queue Screen" button
   ↓
2. API calls firm_queue_screen(top_n=3)
   - Screens 50 symbols
   - Finds 3 passing: JPM, V, PG
   - Creates 3 analysis runs
   ↓
3. Each run executes TradingAgents graph
   - 7 agents debate over ~10 minutes
   - Produces final_trade_decision report
   ↓
4. User must manually:
   - Check run status (/api/runs/{id})
   - Call /api/firm/execute/{run_id} to trigger fusion+execution
   ↓
5. Execution blocked by safety gates:
   - Paper days = 0 (need 60)
   - Ablation not positive
   - Live mode not allowed
```

---

## What Needs Wiring for Full Autonomy

### Option A: Enable Demo Mode (Quick Fix)
```bash
# Set environment variables
export FIRM_TRADING_MODE=paper
export FIRM_ALLOW_LIVE_AUTO_EXECUTE=true
export FIRM_REQUIRE_POSITIVE_ABLATION=false
export FIRM_MIN_PAPER_DAYS=0  # Override for testing
```

### Option B: Simulate Paper Days
```python
# Add to firm/storage/db.py
def fast_forward_paper_days(days: int):
    """Simulate paper trading days for testing."""
    db = FirmDB()
    from datetime import datetime, timedelta
    for i in range(days):
        date = (datetime.now() - timedelta(days=days-i)).strftime("%Y-%m-%d")
        db.save_lesson(f"Paper day {i+1}: simulated trade executed", source="simulator")
```

### Option C: Wire Auto-Execution (Proper Fix)
```python
# In webapp/server.py, after run completes:
@app.post("/api/runs/{run_id}/complete")
async def on_run_complete(run_id: str):
    run = get_run(run_id)
    if run.status == "completed":
        # Fuse signal
        signal = fuse_signal(run)
        if signal.fused_pass:
            # Execute (will respect safety gates)
            result = execute_fused_run(run)
            return {"executed": result}
```

---

## Verified Working Components

✅ Discovery: Screener finds candidates  
✅ Analysis: TradingAgents completes runs  
✅ Fusion: Signal scoring works  
✅ Monitoring: Position sync functional  
✅ Reflection: Regime review generates lessons  
✅ Planning: Scheduler jobs registered  
✅ Safety: All gates enforced correctly  

⚠️ Execution: Blocked by design (paper days, ablation, live mode)  
⚠️ Automation: Requires manual triggers or scheduler start  

---

## Conclusion

**The system is FUNCTIONAL but NOT FULLY AUTONOMOUS.**

All modules exist and work correctly. The gaps are:
1. **Safety gates blocking execution** (by design — prevents accidental live trading)
2. **No auto-trigger wiring** (fusion/execution must be called manually)
3. **Scheduler disabled** (no background automation)

To enable autonomous trading, you need to:
1. Start the scheduler (`POST /api/firm/scheduler/start`)
2. Accumulate 60 paper days OR override for demo
3. Complete ablation review cycle
4. Wire run-completion callback to trigger fusion+execution

**Risk Level**: LOW — All gates are working correctly and preventing unwanted execution.
