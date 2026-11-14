# Master Remediation Plan (v2 — Post Red-Team Gate) — TradingOrg (`firm-on-upstream`)

Incorporates all 4 must-fix revisions from `plan-review.md`:
1. **`REM-W0-RUNS` Unit-Test Non-Blocking Backoff:** Caps in-place rate-limit auto-sleep at `<= 30s` and activates it via `auto_retry_rate_limit` (enabled by `start_run` and `resume_run`) so existing direct `_execute` unit tests with 60s retry-after complete instantaneously while real web & `Screen & Queue` runs automatically wait out sub-minute Groq ITPM windows.
2. **Strict Cross-Wave Ownership:** Moves `RunManager._record_llm_usage()` into `REM-W0-RUNS` (`webapp/runs.py`) so `webapp/runs.py` has a single wave owner.
3. **Verified `TradingAgentsGraph` Config Keys:** Uses `tool_output_max_chars=950`, `fundamentals_max_tool_calls=3`, and `analyst_tool_call_limits` in `webapp/runs.py` for Groq routes without touching protected `tradingagents/`.
4. **Deduplicated Execution Audit Rows:** `firm/service.py` logs `exec_record` only when `execute_market_order()` returned `status == "blocked"`, preserving single-row `paper_mode=paper` messages on placed/rejected orders.

See `remediation-plan.v2.json` and `dispatch-manifest.json` for machine-validated package definitions.
