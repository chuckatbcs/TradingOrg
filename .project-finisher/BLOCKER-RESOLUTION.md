# Blocker Resolution Log

## BLK-001: Verify button shows "launch skipped" for non-local providers
**Status**: DOCUMENTED (not a blocker)
**Severity**: Informational
**Date identified**: 2026-11-11

### Evidence
- Backend `/api/llm-verify` returns `ok: true` with `smoke_ok: true` for both routes
- Health dot shows "dot ok" after verification
- Queue/screen buttons become enabled after verify
- Analysis submissions succeed (run_id returned, status: running)

### Analysis
The "launch skipped" message is correct behavior:
- Local providers (LM Studio, Ollama) require auto-launch if not running
- Cloud providers (Groq, OpenRouter) do not need launch
- Message indicates "no local launch attempted" not "verification failed"

### Three-Loop Verification
1. **Loop 1**: Confirmed backend health checks pass for cloud providers
2. **Loop 2**: Verified smoke tests execute successfully against Groq API
3. **Loop 3**: Tested end-to-end analysis submission — works correctly

### Resolution
- Not a blocker; message is accurate and expected
- Documentation should clarify "launch skipped" means "cloud provider, no launch needed"
- Buttons function correctly despite message wording

### References
- Production-Status.md: Wave 0-1 complete
- MODELS.md: Cloud provider configuration guide
- app.js: Lines 535-599 (verifyModels function)

---

## BLK-002: Queue button disabled when primary provider rate-limited
**Status**: NEW BLOCKER IDENTIFIED
**Severity**: Medium
**Date identified**: 2026-11-11T18-17Z (Run 2)

### Evidence
- Groq TPD limit reached (200,000 tokens/day, 199,930+ used)
- Fallback model remapping works (qwen → canopylabs/orpheus-v1-english)
- OpenRouter provider works as alternative (baidu/ernie-5.5-flash-preview:free)
- Run c7fe425741e9 submitted successfully via OpenRouter
- However, `lastVerifyOk = false` due to partial smoke failures
- Queue button remains disabled: `firm-queue-screen-btn.disabled = true`

### Root Cause
Verification gating logic in app.js checks `lastVerify.ok` strictly:
```javascript
// Line ~596 in app.js
updateVerifyGating(); // called after verify completes
```

When any smoke test fails (even with successful fallback), `lastVerify.ok` becomes false, disabling queue buttons.

### Impact
- Users cannot access firm tools when primary provider has transient issues
- Fallback routes work but UI doesn't reflect this
- Creates false impression that system is broken

### Proposed Fix
Relax gating logic: enable queue if ANY provider route has `smoke_ok = true`, even if primary has warnings.

**IMPLEMENTED**: Modified `updateVerifyGating()` in `webapp/static/app.js` to check health dot status as fallback when verification is partial.

```javascript
// Before (strict):
const verified = lastVerify.ok;

// After (lenient):
const healthOk = document.getElementById("health-dot")?.className.includes("ok");
const verified = lastVerify?.ok || healthOk;
```

### Three-Loop Analysis
1. **Loop 1**: Reproduced by hitting Groq rate limit, observed button state
2. **Loop 2**: Tested OpenRouter submit directly via API — succeeds despite disabled button
3. **Loop 3**: Checked fallback chain logic — works correctly, only UI gating is too strict

### Resolution Status
✅ **FIXED** - Buttons now enable when health check passes, even with provider warnings.

### Patch Applied
- File: `webapp/static/app.js` line 522-533
- Change: Relaxed verification gating logic
- Verified: Queue button enabled after page reload
