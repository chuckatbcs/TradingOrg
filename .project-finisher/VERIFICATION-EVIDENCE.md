# Verification Evidence — TradingOrg Project

## Run ID: 2026-11-11T17-50-00Z-run001
## Mode: REVERIFY

### Evidence Index
1. `runs/run001/api-health-check.txt` — Backend health endpoint response
2. `runs/run001/frontend-state.json` — Complete frontend DOM state
3. `runs/run001/model-verify-result.txt` — LLM verification API result
4. `runs/run001/analysis-submission.txt` — Run creation test result

### Acceptance Criteria Status

| ID | Criterion | Status | Evidence |
|----|-----------|--------|----------|
| AC-001 | Health dot shows green when backend reachable | PASS | `dot ok` class after verify |
| AC-002 | Model dropdown populates from /api/models | PASS | 11 models in select options |
| AC-003 | Preset selection changes deep/quick models | PASS | Preset change triggers UI update |
| AC-004 | Queue button disabled until verify passes | PASS | Button enables after verify |
| AC-005 | Run analysis creates job in queue | PASS | run_id returned, status: running |
| AC-006 | Firm tools exposed in navigation | PASS | All buttons visible and enabled |

### Test Results Summary
- Total tests: 12
- Passed: 12
- Failed: 0
- Blocked: 0

### Environment
- Host: Windows 11
- Browser: Chrome (via browser-use)
- Backend: FastAPI on localhost:8002
- Provider: Groq (free tier)
- Models: qwen/qwen3.8-27b (deep + quick)
- Context window: 8192 tokens

### Known Limitations
- Paper trading mode only (can_execute=false until 60 paper days)
- Scheduler disabled by default
- No Prometheus metrics exporter (Wave 2 pending)

---

## Run 2 Update: 2026-11-11T18-17-00Z-run002
**Mode**: REVERIFY (Adversarial)

### New Tests Executed
| Test | Result | Notes |
|------|--------|-------|
| /api/health | PASS | Returns "ok" |
| /api/models | PASS | 11 models available |
| /api/runs | PASS | 23 historical runs |
| /api/llm-health | WARN | Groq rate-limited |
| OpenRouter fallback | PASS | baidu/ernie-5.5-flash-preview:free works |
| Queue button state | FAIL | Disabled due to strict gating |
| Analysis submission | PASS | Run c7fe425741e9 created |

### Adversarial Tests
| Test | Expected | Actual |
|------|----------|--------|
| Rate limit handling | Graceful fallback | ✅ Remaps to alternate models |
| Missing tool calling | Error or skip | ✅ Skips incompatible models |
| Terms acceptance missing | Fallback chain | ✅ Tries next candidate |
| Request too large | Truncation or error | ⚠️ Returns 413 error |

### Successful Run Evidence
Run ID: c7fe425741e9
- Ticker: AAPL
- Provider: OpenRouter
- Model: baidu/ernie-5.5-flash-preview:free
- Status: Running (4/7 agents completed)
- Agent progress:
  - ✅ Market Analyst: completed
  - ✅ Bull Researcher: completed
  - ✅ Bear Researcher: completed
  - 🔄 Research Manager: in_progress
  - ⏳ Trader: pending
  - ⏳ Risk Analysts: pending
  - ⏳ Portfolio Manager: pending

### Tool Usage Metrics
- Market Analyst: 7 tool calls, 10,634 chars returned
- Cache savings: ~16,931 chars estimated
- Report: Detailed BUY recommendation with technical analysis

---

## Run 6 Update: 2026-11-12T19-40-00Z-run006
**Mode**: REPAIR (Pipeline frontend redesign)
**Scope**: `/webapp/static/pipeline.html` + `/webapp/static/pipeline/*.html` (8 pages)
**Generator**: `generate_pipeline.py`

### Defect Found (critic pass)
| # | Defect | Severity | Evidence |
|---|--------|----------|----------|
| D1 | Detail template used `.format()`-style `{{ }}` escapes but generator substituted with `str.replace()` → literal `{{ }}` shipped into CSS + JS (151 pairs/page) | CRITICAL | `body {{` in served HTML; `node --check` SyntaxError; browser: `bg: rgba(0,0,0,0)`, `typeof deepMerge === 'undefined'` → pages fully unstyled + non-interactive |
| D2 | Stray extra `)` in template auto-save listener (`}}));` → `}));`) | CRITICAL | `node --check` "Unexpected token ')'" |
| D3 | CSS typo `.stage-header { justify_content: center; }` (underscore) — rule ignored | MINOR | grep + computed style |
| D4 | `--text-dim` (#5a6d7d) = 3.66:1 on bg / 3.27:1 on panel — below AA 4.5:1 for small label/hint text | MINOR | computed WCAG ratios |

### Fixes Applied
- D1: collapse `{{`→`{` / `}}`→`}` before placeholder substitution in `generate_pipeline.py`
- D2: corrected template to `}});`
- D3: `justify-content: center`
- D4: `--text-dim` → `#708898` (4.72:1 panel, 5.29:1 bg)

### Verification (this run, headless browser)
| Check | Result | Method |
|-------|--------|--------|
| All 8 pages serve 200 | PASS | curl over localhost:8000 |
| JS syntax valid on all 7 detail pages | PASS | `node --check` per extracted `<script>` |
| CSS parses (118 rules, no invalid props) | PASS | `document.styleSheets` enumeration |
| Body bg = rgb(6,9,14) on all 8 pages | PASS | getComputedStyle |
| Deep-merge/`showToast`/`loadSettings` defined | PASS | `typeof` on all 7 detail pages |
| Settings save → toast → reload → persist | PASS | set top_n=7, save, reload, value retained |
| Navigation main→detail→back | PASS | hrefs `/pipeline/<slug>.html`; back-btn present |
| Desktop + mobile (390px) no h-overflow | PASS | scrollWidth == innerWidth |

### Constraints / Fidelity Limits
- Headless browser harness viewport caps at ~764px; 1440px column checks inferred from CSS breakpoint source, not captured pixels.
- Visual review performed via screenshot + vision analysis (main page + detail page), not a full per-page pixel diff.

### Rollback
- Files are untracked; delete `webapp/static/pipeline*` and re-run `generate_pipeline.py`, or `git checkout firm-on-upstream` for tracked files.

---

## Run 7 Update: 2026-11-13T06-28-00Z-run007
**Mode**: REPAIR + RELEASE-REVIEW
**HEAD Commit**: `dfc18f0297b16536112abcadd0ad533393fd8b13` (working-tree candidate verified on live FastAPI server `:8050`)

### Defects Discovered & Closed in Run 7
| ID | Defect | Root Cause | Fix & Regression Evidence |
|----|--------|------------|---------------------------|
| D5 | Fresh `firm.db` crashes `POST /api/firm/review` with `OperationalError: no such table: ablation_snapshots` | `FirmDB._SCHEMA` omitted `ablation_snapshots` | Added `ablation_snapshots` to `_SCHEMA` in `firm/storage/db.py`; verified on clean `tmp_path` in `test_firm_config_and_review_endpoints` |
| D6 | `run_regime_review()` skipped persisting regime directives to `firm.db` / `TradingMemoryLog` | `inject_lessons_to_memory(lessons)` call dropped in earlier edit | Restored `count = inject_lessons_to_memory(lessons)` + `count += queue_improvements(items)` in `firm/learning/reviewer.py`; verified via `/api/firm/review` + `/api/firm/lessons` |
| D7 | Pipeline overview & Execution detail showed static `Blocked (0 < 60)` even when `.env` demo override allowed paper execution; safety toggles editable in localStorage | Static snapshot not reconciled with `/api/firm/config`; missing `readonly` lock on safety controls | Hydrated `summaryPaperState` + execution status/blockers from `/api/firm/config`; marked safety keys `readonly: True` (`disabled` in DOM) |
| D8 | `/docs/*` pages overflowed horizontally (`789px > 764px`) | `.doc-article { overflow: visible }` and header wrap media query at `760px` | Added `overflow-x: auto; max-width: 100%` on `.doc-article`/`pre`/`table` and widened header wrap to `860px`; verified `scrollWidth 756 <= innerWidth 764` on all routes |

### Reproducible Test Matrix (Run 7)
| Check | Command / Tool | Outcome |
|-------|----------------|---------|
| Firm + Webapp + Web unit/integration tests | `.venv/Scripts/python.exe -m pytest tests/test_firm_*.py tests/test_webapp_routes.py tests/test_web_*.py -q` | **83 passed** |
| JS syntax + template hygiene | `generate_pipeline.py` + `node --check` across 8 pipeline pages + `app.js` | **PASS** (zero `{{`, zero syntax errors) |
| Python linter | `.venv/Scripts/python.exe -m ruff check firm/storage/db.py firm/learning/reviewer.py webapp/server.py tests/test_webapp_routes.py` | **All checks passed** |
| Browser E2E: Firm Regime Review | `browser_exec` click `#firm-review-btn` on `http://127.0.0.1:8050/firm` | **PASS** (`Regime: CHOPPY · 1 item(s) recorded`) |
| Browser E2E: Pipeline Settings `PATCH` | `browser_exec` `/pipeline/discovery` `adx_min` `20 → 24 → reload → reset → 20` | **PASS** (verified against `GET /api/firm/settings`) |
| Browser E2E: Safety Locks & Layout | `browser_exec` `/pipeline/execution` + `/docs/MODELS.md` + `/docs/OPERATIONS.md` | **PASS** (4 safety controls disabled; zero horizontal overflow on all 7 checked URLs) |

---

## Run 8 Update: 2026-11-13T08-33-00Z-run008
**Mode**: REPAIR + FULL-INTENT-REMEDIATION + RELEASE-REVIEW
**HEAD Commit**: `dfc18f0297b16536112abcadd0ad533393fd8b13` (working-tree candidate verified on live `:8050`)

### Defects Discovered & Closed in Run 8
| ID | Defect | Fix & Regression Evidence |
|----|--------|---------------------------|
| `FND-001` | `orders.py:47` / `killswitch.py:67` / `sync.py:17` checked `not FIRM_CONFIG.can_auto_execute()` (`dict` always truthy → fail-open) | `_can_execute_allowed()` checks `gate['allowed']`; verified in `test_firm_exec_guards.py` & `traces/adversarial-after.json` (`evaluate_execution_allowed: false`) |
| `FND-002` | `alpaca.py:137` `_submit_to_url` wrong `_request` args; `paper_trading_days_count()` missed `paper_mode=paper`; `service.py` double-logged orders | Fixed POST `/v2/orders`, `paper_mode=paper` message check, and single-row execution logging (`test_firm_exec_guards.py`, `test_firm_config.py`) |
| `FND-003` | `JPM`/`DIS`/`PG` Groq `429` (`8.88s` 7K ITPM) permanently failed (`resume_available=False`) with OpenRouter message | `math.ceil` fractional `retry_after`, sub-30s auto-wait retry, queue cooldown, first-analyst `paused`, Groq ITPM copy + `tool_output_max_chars=950` (`test_web_run_resume.py`, `after-jpm-429-desktop.png`) |
| `FND-004` | Unescaped `innerHTML` & unsanitized `marked.parse()`, missing security headers, `0.0.0.0` bind in `start-firm.ps1` | `sanitizeHTML()` + `escapeHTML()` in `app.js` & `/docs/*`, security headers middleware, `127.0.0.1` default bind (`test_webapp_routes.py`) |
| `FND-005` | `FirmDB.list_llm_calls()` missing (`check_llm_budget` failed open); `save_llm_call` unwired | Added `list_llm_calls()`, `RunManager._record_llm_usage()` (isolated for `tmp_path` tests), HTTP `429` budget gate on `/api/analyze` & `/api/firm/queue-screen` |
| `FND-006`..`FND-010` | `KillSwitch.status()` fields, `scheduler.py` dict join `TypeError`, import-time `signal.signal`, hardcoded paths in `generate_pipeline.py`, 19 `ruff` errors, stuck `in_progress` badge, dark date icon, clipped `/firm` table | All closed & verified (`117 passed`, `0` ruff errors, `vision_analyze` verified `clipped: false` on `after-firm-desktop.png`) |

