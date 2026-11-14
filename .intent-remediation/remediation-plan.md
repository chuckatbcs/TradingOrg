# Master Remediation Plan (v1) — TradingOrg (`firm-on-upstream`)

## Wave Architecture & Disjoint File Ownership

### Wave 0 — P0 Safety Guardrails, Groq 429 Resilience & Web XSS Hardening
1. **`REM-W0-EXEC`** (`security` · Tier 1) — Covers `FND-001`, `FND-002`, `FND-006`
   - Fixes `evaluate_execution()` dict-truthiness bypass, `submit_paper_order()` broken HTTP call, duplicate `log_execution()` row, `KillSwitch.status()` fields, `scheduler.py` candidate join `TypeError`, and import-time signal hijacking in `firm/service.py`.
2. **`REM-W0-RUNS`** (`backend` · Tier 1) — Covers `FND-003`, `FND-010`
   - Fixes fractional `retry_after` parsing (`8.88s → 9`), bounded sub-minute 429 auto-wait + retry, inter-run queue cooldown, first-analyst (`reports == {}`) `paused` + `resume_available=True`, legacy failed-429 run upgrade on load, halted `agent_status` (`paused`/`failed` instead of `in_progress`), Groq-aware `_format_run_error()`, and Groq ITPM `tool_output_max_chars` cap.
3. **`REM-W0-WEBSEC`** (`frontend` · Tier 2) — Covers `FND-004`, `FND-010`
   - Adds `sanitizeHTML()` + `escapeHTML()` across all `app.js` `innerHTML` and `marked.parse()` sinks, parallelizes `refreshFirmDashboard()` via `Promise.allSettled()`, and hardens `scripts/start-firm.ps1` (`FirmDB()` init + `127.0.0.1` loopback bind).

### Wave 1 — P1 LLM Cost Circuit Breaker, Server Security/AEO & Pipeline Portability
4. **`REM-W1-COST`** (`backend` · Tier 1) — Covers `FND-002`, `FND-004`, `FND-005`, `FND-009`
   - Fixes `paper_trading_days_count()` for `paper_mode=paper` rows, implements `FirmDB.list_llm_calls()`, wires `RunManager` → `save_llm_call()` and enforces `check_llm_budget()` on `/api/analyze` & `/api/firm/queue-screen`, adds HTTP security headers + `/docs/*` sanitizer + `/robots.txt` + `/llms.txt`.
5. **`REM-W1-PIPELINE`** (`frontend` · Tier 2) — Covers `FND-006`, `FND-007`, `FND-008`
   - Replaces hardcoded `C:/Users/cblac/TradingOrg` paths in `generate_pipeline.py`, aligns Monitoring kill-switch state (`ks.new_buy_blocked`), adds `.skip-link`, and regenerates all 8 pipeline HTML pages.

### Wave 2 — P1/P2/P3 Presets, Dark-UI/WCAG Polish & Strict Lint/CI Hygiene
6. **`REM-W2-UX`** (`ux_a11y` · Tier 2) — Covers `FND-008`, `FND-009`, `FND-010`
   - Adds `groq_free_budget` preset to `webapp/model_presets.py`, `<meta description>` + `.skip-link` to `index.html`, and `color-scheme: dark` + `.error` alert box + `.firm-table` layout polish in `style.css`.
7. **`REM-W2-HYGIENE`** (`infra_cost` · Tier 4) — Covers `FND-007`
   - Fixes all `ruff` errors across `firm/`, `webapp/`, `generate_pipeline.py`, and owned `tests/`, modernizes `datetime.now(timezone.utc)`, updates `pyproject.toml` `extend-exclude` & `.github/workflows/ci.yml` extras, and updates `HUMAN_TEST_GUIDE.md`.
