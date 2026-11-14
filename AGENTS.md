# AGENTS.md — TradingOrg (`firm-on-upstream`)

## Source of Truth (Read Order)
1. `SOUL.md` — Brand identity, paper-only mandate, and package ownership.
2. `01_Docs/Production-Status.md` — Wave milestones and open issues.
3. `01_Docs/OPERATIONS.md` & `DEPLOYMENT.md` — Runtime and service operations.
4. `.project-finisher/STATE.json` & `.project-finisher/ACCEPTANCE-CRITERIA.md` — Active verification state.

## Protected Files & Boundaries
- Never inspect, print, stage, or commit `.env`, `.env.*` (except `.env.example` / `.env.firm.example`), API keys, or broker credentials.
- Never modify `tradingagents/` directly unless explicitly authorized by the user; implement extensions and fixes in `firm/`, `webapp/`, and `tests/`.
- Paper-only execution (`FIRM_TRADING_MODE=paper`) is mandatory unless explicit human authorization and all `FIRM_CONFIG` gates (`allow_live_auto_execute`, `min_paper_days >= 60`, positive ablation) are satisfied.

## Validation & Workflow
- Do not work on `main`; use `firm-on-upstream` or an authorized feature branch.
- Run `.venv/Scripts/python.exe -m pytest tests/test_firm_*.py tests/test_webapp_routes.py tests/test_web_*.py -q` and `ruff check` on touched Python files before committing.
- Never run `git add -A`, force-push, or merge without explicit user approval.
