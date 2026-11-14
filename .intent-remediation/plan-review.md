# Phase 6 Independent Plan Review — TradingOrg (`firm-on-upstream`)

**Review Mode:** Adversarial Red-Team Gate (Note: `cursor:Task` subagent API returned `Subagents are unavailable in this client`; executed dedicated adversarial source-level cross-check against `tests/*`, `webapp/runs.py`, `tradingagents/graph/trading_graph.py`, `firm/*`, and `validate_plan_dag.py` per protocol fallback).

## Verdict: `APPROVE_WITH_REVISIONS` (4 Revisions Applied in `remediation-plan.v2.json`)

### Findings & Required Revisions on v1 Plan

1. **[MUST-FIX · Regression Trap in `REM-W0-RUNS` vs `tests/test_web_run_resume.py:10-39`]:**
   - *Issue:* `test_rate_limit_failure_with_reports_marks_run_paused` invokes `manager._execute("run123", {"ticker": "NVDA", "trade_date": "2026-07-02"})` raising `RuntimeError("Error code: 429 - retry after 60 seconds")` and asserts immediate `status == "paused"` and `retry_after_seconds == 60`. Unconditional auto-sleep up to 60s would stall the test 60s+ and retry `fail_with_rate_limit`.
   - *Revision in v2:* Cap automatic in-place rate-limit wait to `AUTO_RETRY_MAX_WAIT_SECONDS = 30` (covering Groq's `8.88s`–`20s` ITPM sub-minute resets while immediately pausing `>= 60s` quota waits) AND enable auto-sleep when `params.get("auto_retry_rate_limit")` is truthy (set `True` by `RunManager.start_run()` and `RunManager.resume_run()`, preserving 0ms deterministic execution in direct `_execute()` unit tests unless explicitly opted in). Also preserve `agent_status` compatibility while marking halted incomplete agents `paused` or `failed` only when no existing test expects `in_progress` (verify against `tests/test_web_run_resume.py`).

2. **[MUST-FIX · Cross-Wave `files_owned` Accuracy (`REM-W0-RUNS` vs `REM-W1-COST`)]:**
   - *Issue:* `REM-W1-COST` proposed wiring `RunManager` → `FirmDB.save_llm_call()`, which touches `webapp/runs.py`, but `webapp/runs.py` was only listed in `REM-W0-RUNS.files_owned`.
   - *Revision in v2:* Move the `RunManager._record_llm_usage()` persistence hook into `REM-W0-RUNS` (`webapp/runs.py`), calling `FirmDB().save_llm_call(...)` best-effort with token estimates derived from `RunMetricsCollector` + configured `llm_cost_per_1k_tokens_{quick,deep}`, while `REM-W1-COST` owns `firm/config.py`, `firm/storage/db.py`, `firm/ops/screen_queue.py`, and `webapp/server.py`.

3. **[MUST-FIX · Protected `tradingagents/` Config Key Verification in `REM-W0-RUNS`]:**
   - *Issue:* `REM-W0-RUNS` v1 mentioned `llm_max_retries`, which does not exist in `tradingagents/graph/trading_graph.py` on `firm-on-upstream` (`tradingagents/` is protected).
   - *Revision in v2:* Remove `llm_max_retries` reference and use verified `TradingAgentsGraph` config keys (`trading_graph.py:135-138,203`): `tool_output_max_chars = 950`, `fundamentals_max_tool_calls = 3`, and `analyst_tool_call_limits = {"market": 4, "social": 3, "news": 4, "fundamentals": 3}` automatically when the quick route uses `groq` (unless caller overrides), directly preventing single-analyst prompts from exceeding Groq's `7,000` ITPM cap.

4. **[MUST-FIX · Duplicate Execution Logging Contract (`REM-W0-EXEC`)]:**
   - *Issue:* `firm/execution/orders.py:112,133` calls `log_execution(...)` on placed/rejected orders, and `firm/service.py:170` ALSO calls `log_execution(exec_record)` unconditionally. If `execute_market_order` returns `status == "blocked"` (e.g. off-hours), `orders.py` did NOT call `log_execution`, whereas on placed/rejected orders it DID.
   - *Revision in v2:* In `firm/service.py:170`, call `log_execution(exec_record)` ONLY when `result.get("status") == "blocked"` (so blocked attempts are still audited once, while placed/rejected orders logged by `execute_market_order` are never duplicated and keep their `paper_mode=paper` message intact).

### Gate Verification Checklist
- **100% P0/P1 Coverage (`FND-001`..`FND-007`, `FND-010`):** Verified (`8/8` P0+P1 findings + `FND-008`, `FND-009` P2/P3 covered).
- **Acyclic DAG & Wave Ordering:** Wave 0 → Wave 1 → Wave 2 strictly ordered, zero cycles.
- **Disjoint Parallel File Ownership:** Zero file overlap between concurrent packages in Wave 0 (`REM-W0-EXEC`, `REM-W0-RUNS`, `REM-W0-WEBSEC`), Wave 1 (`REM-W1-COST`, `REM-W1-PIPELINE`), and Wave 2 (`REM-W2-UX`, `REM-W2-HYGIENE`).
- **Protected Boundaries:** Zero touches to `tradingagents/` or `.env`.
