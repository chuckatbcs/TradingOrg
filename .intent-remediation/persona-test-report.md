# Phase 4 Multi-Persona Live Visual & Runtime QA Report (Before Remediation)

**Target Server:** `http://127.0.0.1:8050` (FastAPI / Uvicorn, isolated browser session `tradingorg-p4-before`)  
**Evidence Directory:** `.intent-remediation/screenshots/` & `.intent-remediation/traces/`  
**Contact Sheet:** `.intent-remediation/screenshots/REVIEW-SCREENSHOTS.html`

---

## Persona & Journey Matrix (Baseline / Before Fixes)

| Persona | Viewport / Surface | Journeys Executed | Verdict | Key Evidence & Surfaced Defects |
|---|---|---|---|---|
| **P1: Discretionary Research Analyst** | Desktop `1280×860` (`/`) | Load Research form → inspect presets → click failed `JPM` (`2026-11-13`) run → check error banner, Resume controls, Agent Progress, date input | ❌ **FAIL** (`FND-003`, `FND-008`, `FND-010`) | `before-jpm-429-desktop.png`: Groq `429` (`8.88s` ITPM) permanently marked `failed` (`resume_hidden: true`), prints OpenRouter credits advice, leaks raw `org_...` ID, leaves `Market Analyst` stuck on amber `in progress`, and renders dark-on-dark `<input type="date">` icon |
| **P2: Autonomous Firm Operator** | Desktop `1280×860` (`/firm`) | Navigate to `/firm` → verify Regime banner (`choppy ×0.5`) → check Screener & Auto-Queue (`JPM`/`DIS`/`PG`/`HD`/`ABT`) → inspect Kill-Switch & LLM Cost | ❌ **FAIL** (`FND-003`, `FND-005`, `FND-006`, `FND-010`) | `before-firm-desktop.png` + `browser-before.json`: 4/5 auto-queued runs failed (`JPM`, `DIS`, `PG`, `ABT`); sequential waterfall in `refreshFirmDashboard()` left `#firm-killswitch-status` and `#firm-llm-cost` at `Loading…` at 1.5s; `/api/firm/llm-cost` reports `0 calls / $0.0000` |
| **P3: Pipeline & Risk Architect** | Desktop `1280×860` (`/pipeline`, `/pipeline/execution`) | Load 7-stage Pipeline overview → inspect stage metrics → open Execution detail → verify `.env`/readonly safety locks | ⚠️ **PARTIAL** (`FND-006`) | `before-pipeline-desktop.png`, `before-pipeline-execution-desktop.png`: 7 stages & `Paper Ready` badge render cleanly; Monitoring kill-switch binding checks `ks.triggered || ks.blocked` instead of `ks.new_buy_blocked` |
| **P4: Mobile Operator** | Mobile `375×812` (`/`, `/firm`, `/pipeline`, `/docs/MODELS.md`) | Visit all 4 primary routes at `375×812` (`deviceScaleFactor=2`) → verify `scrollWidth <= innerWidth` | ✅ **PASS** | `before-{research,firm,pipeline,docs}-mobile.png`: `scrollWidth == 375 == innerWidth` across all 4 surfaces (`overflow: false`) |
| **P5: Keyboard / Accessibility User** | Desktop (`/` + `/pipeline` + `/docs/*`) | Check `.skip-link`, `<meta description>`, `:focus-visible` outlines, landmark roles | ⚠️ **PARTIAL** (`FND-008`, `FND-009`, `FND-010`) | Landmarks (`banner`, `navigation`, `main`) present; `.skip-link` absent (`skip_link: false`); `<input type="date">` picker icon lacks `color-scheme: dark` |
| **P6: Adversarial / Security Tester** | HTTP API + Python Runtime | Probe `/docs/..%2F.env`, `/pipeline/..%2Fserver.py`, `<script>` ticker, `PATCH /api/firm/settings` (`trading_mode=live`, inverted RSI), security headers, `evaluate_execution()` guardrail | ❌ **FAIL** (`FND-001`, `FND-004`) | Path traversal (`404`), `<script>` ticker (`422`), `trading_mode=live` (`400`), inverted RSI (`400`) all blocked; **CRITICAL FAIL**: `evaluate_execution('AAPL', 'sell')` returned `allowed=True` when `can_auto_execute()['allowed'] == False` (`traces/adversarial-before.json#fnd001_repro_before`), response headers lack `X-Content-Type-Options`/`X-Frame-Options`, and `app.js` has unescaped `innerHTML` sinks |

---

## Post-Remediation Re-Run (After Waves 0–2 + Critic Loop)

| Persona | Viewport / Surface | Verdict | Post-Remediation Evidence (`after-*` screenshots & traces) |
|---|---|---|---|
| **P1: Discretionary Research Analyst** | Desktop `1280×860` (`/`) | ✅ **PASS** | `after-jpm-429-desktop.png` (`vision_analyze` verified): `JPM` status is `paused`, red-bordered Groq ITPM alert masks `org_[redacted]` with zero OpenRouter credit confusion, `Resume with selected models` + `Resume local-only` visible, `Market Analyst` chip shows `paused`, `groq_free_budget` preset first in list, and white calendar icon crisp via `color-scheme: dark` |
| **P2: Autonomous Firm Operator** | Desktop `1280×960` (`/firm`) | ✅ **PASS** | `after-firm-desktop.png` + `after-firm-lower-desktop.png` (`vision_analyze` verified): `Auto-Queue Runs` spans full width (`scrollWidth 1136 == clientWidth 1136`, `clipped: false`) with unclipped `Resume/View` buttons; Kill-Switch, LLM Cost, and DB Stats render immediately via `Promise.allSettled()` |
| **P3: Pipeline & Risk Architect** | Desktop `1280×860` (`/pipeline`, `/pipeline/execution`) | ✅ **PASS** | `after-pipeline-desktop.png`, `after-pipeline-execution-desktop.png`: all 4 execution safety locks verified `disabled: true`, `.skip-link` present, Monitoring checks `ks.new_buy_blocked` |
| **P4: Mobile Operator** | Mobile `375×812` (`/`, `/firm`, `/pipeline`, `/docs/MODELS.md`) | ✅ **PASS** | `after-{research,firm,pipeline,docs}-mobile.png`: `scrollWidth == 375 == innerWidth` (`overflow: false`) across all 4 surfaces |
| **P5: Keyboard / Accessibility User** | Desktop (`/` + `/pipeline` + `/docs/*`) | ✅ **PASS** | `.skip-link: true` across `/`, `/pipeline`, `/pipeline/*`, and `/docs/*`; `<meta description>` present; `:focus-visible` and `color-scheme: dark` active |
| **P6: Adversarial / Security Tester** | HTTP API + Python Runtime | ✅ **PASS** | `traces/adversarial-after.json`: `evaluate_execution('AAPL', 'sell')` returns `allowed=False` (`insufficient_paper_days: 0 < 60`); `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `Referrer-Policy` present; `sanitizeHTML()` verified stripping `<script>`, `onclick`, and `javascript:` URLs; `/robots.txt` & `/llms.txt` return `200` |
