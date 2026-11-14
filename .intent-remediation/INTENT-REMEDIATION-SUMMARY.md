# Intent Remediation Summary — TradingOrg (`firm-on-upstream`)

**Completed:** 2026-11-13  
**Baseline HEAD SHA:** `dfc18f0297b16536112abcadd0ad533393fd8b13`  
**Execution Mode:** `full-remediate` (Phases 0–7 + `autonomous-project-finisher` Run 8)  
**Final Verdict:** **READY-FOR-HUMAN-REVIEW** (Paper-Trading Scope)

---

## 1. Before vs. After Intent Fulfillment

| Capability | Before (`run007` + JPM 429 Incident) | After (`run008` / Phase 7 Complete) |
|---|---|---|
| **Groq / Cloud `429` Resilience (`CAP-03`, `FND-003`)** | `JPM`/`DIS`/`PG`/`ABT` permanently marked `failed` (`resume_available=False`) on 8.88s Groq 7K ITPM window; floor regex truncated `8.88s→8`; OpenRouter credit copy shown on Groq; `org_...` leaked | Fractional `ceil` retry-after (`8.88s→9`), bounded auto-wait + retry (`<=30s`), inter-run queue cooldown, first-analyst `paused` (`resume_available=True`), legacy runs upgraded on load, Groq-specific banner + `org_[redacted]`, Groq `tool_output_max_chars=950` |
| **Fail-Closed Execution Gate (`CAP-06`, `FND-001`, `FND-002`)** | `if not FIRM_CONFIG.can_auto_execute():` checked truthiness of `dict` (always `True`, bypassing gate); `submit_paper_order()` crashed with wrong `_request` args; `paper_trading_days_count()` ignored `paper_mode=paper`; `service.py` double-logged orders | `evaluate_execution()` fails closed (`allowed=False`) when `can_auto_execute()['allowed']==False`; `submit_paper_order()` POSTs `/v2/orders`; `paper_trading_days_count()` counts `paper_mode=paper` fills; execution rows deduplicated |
| **Web Security & Bootstrap (`CAP-11`, `CAP-12`, `FND-004`, `FND-007`)** | Unescaped `innerHTML` in Firm tables, unsanitized `marked.parse()`, missing security headers, `0.0.0.0` bind & uninitialized fresh-DB seed in `start-firm.ps1`, hardcoded `C:/Users/cblac/...` in `generate_pipeline.py` | `sanitizeHTML()` + `escapeHTML()` across `app.js` & `/docs/*`, `X-Content-Type-Options`/`X-Frame-Options`/`Referrer-Policy` headers, `127.0.0.1` default bind & `FirmDB()` init in `start-firm.ps1`, repo-relative `Path(__file__).resolve().parent` in `generate_pipeline.py` |
| **LLM Cost Circuit Breaker (`CAP-08`, `FND-005`)** | `FirmDB.list_llm_calls()` missing (`AttributeError` swallowed → fail-open); `save_llm_call()` had 0 callers; hardcoded `$10.0` in `/api/firm/llm-cost` | `FirmDB.list_llm_calls()` implemented, `RunManager._record_llm_usage()` logs token/cost rows (isolated per `state_dir`), `/api/analyze` & `/api/firm/queue-screen` enforce HTTP `429` on daily cap |
| **Kill-Switch, Scheduler & UX Polish (`CAP-07`, `CAP-10`, `FND-006`, `FND-008`, `FND-009`, `FND-010`)** | `KillSwitch.status()` lacked `triggered`/`daily_loss_pct`; `scheduler.py` crashed joining `list[dict]`; `service.py` hijacked `SIGINT` on import; `Market Analyst` stuck `in progress` on halted runs; dark date icon invisible; `Auto-Queue Runs` clipped | `KillSwitch.status()` enriched & bound in Pipeline Monitoring; `scheduler.py` extracts ticker strings; `service.py` registers signals inside `serve()`; halted chips show `paused`/`failed`; `groq_free_budget` preset, `color-scheme: dark`, `.skip-link`, `/robots.txt` + `/llms.txt`, and full-width unclipped `Auto-Queue Runs` card |

---

## 2. Verification & QA Evidence
- **Unit & Integration Pytest (18 modules):** **117 passed** (`0 failed`).
- **Python Linter (`ruff check`):** **0 errors** (`All checks passed!`) across `firm/`, `webapp/`, `generate_pipeline.py`, and all 18 test suites.
- **JavaScript Syntax & Template Hygiene:** **9/9 PASS** (`node --check` on `app.js` + 8 generated pipeline pages; zero leaked `{{`).
- **Phase 4 / Phase 7 Visual & Multi-Persona QA (`vision_analyze` + CDP):**
  - Before/After screenshots stored in `.intent-remediation/screenshots/` (`REVIEW-SCREENSHOTS.html`).
  - Runtime & adversarial traces stored in `.intent-remediation/traces/{browser-before,browser-after,adversarial-before,adversarial-after}.json`.

## 3. Deferred / Out-of-Scope Backlog
- **Protected `tradingagents/` Upstream Tests (27 files):** Preserved untouched per `AGENTS.md` / `SOUL.md` rule prohibiting direct edits to `tradingagents/`.
- **Wave 2 Roadmap Features (`01_Docs/Production-Status.md`):** Optional Prometheus `/metrics` exporter (`PKG-OBS-001`) and dedicated Docker firm scheduler target (`PKG-DEPLOY-001`).
