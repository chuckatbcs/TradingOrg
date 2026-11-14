## .env.example

```
# LLM Providers (set the one you use)
OPENAI_API_KEY=
GOOGLE_API_KEY=
ANTHROPIC_API_KEY=
XAI_API_KEY=
DEEPSEEK_API_KEY=
DASHSCOPE_API_KEY=
DASHSCOPE_CN_API_KEY=
ZHIPU_API_KEY=
ZHIPU_CN_API_KEY=
MINIMAX_API_KEY=
MINIMAX_CN_API_KEY=
OPENROUTER_API_KEY=
MISTRAL_API_KEY=
MOONSHOT_API_KEY=
GROQ_API_KEY=
NVIDIA_API_KEY=

# FRED (Federal Reserve macro data: rates, inflation, labor, growth). Free key: https://fred.stlouisfed.org/docs/api/api_key.html
#FRED_API_KEY=

# Optional: a custom OpenAI-compatible endpoint (vLLM, LM Studio, llama.cpp,
# relay). Select provider "openai_compatible" and set the base URL; the key is
# optional (local servers need none).
#OPENAI_COMPATIBLE_API_KEY=

# AWS Bedrock (provider "bedrock", install with: pip install ".[bedrock]").
# Auth uses the standard AWS credential chain; set the region (and optionally a
# named profile). No single API key.
#AWS_DEFAULT_REGION=us-west-2
#AWS_PROFILE=

# Optional: point at a remote Ollama server. When unset, defaults to
# the local instance at http://localhost:11434/v1. Convention follows
# the broader Ollama ecosystem; both the CLI dropdown and programmatic
# client pick this up.
#OLLAMA_BASE_URL=http://your-ollama-host:11434/v1

# Optional: override DEFAULT_CONFIG without editing code.
# Any TRADINGAGENTS_* variable below, when set, replaces the matching key
# in tradingagents/default_config.py. Values are coerced to the type of
# the existing default (bool / int / str), so "true"/"3" work as expected.
# In the CLI, setting the LLM provider / models / backend URL / language
# also skips the matching interactive selection step (useful for
# OpenAI-compatible endpoints like opencode or LM Studio, and unattended runs).
#TRADINGAGENTS_LLM_PROVIDER=openai
#TRADINGAGENTS_DEEP_THINK_LLM=gpt-5.4
#TRADINGAGENTS_QUICK_THINK_LLM=gpt-5.4-mini
#TRADINGAGENTS_LLM_BACKEND_URL=
# Auto-start local LLM when the web service finds the backend down.
# Docker web calls the Windows host agent (started by scripts/docker-start.ps1):
#TRADINGAGENTS_LOCAL_LLM_HOST_AGENT_URL=http://host.docker.internal:18787
# Optional direct CLI fallback when the web process runs on the host:
#TRADINGAGENTS_LOCAL_LLM_LAUNCH_CMD=lms server start
#TRADINGAGENTS_LOCAL_LLM_LOAD_CMD=lms load {model}
#TRADINGAGENTS_LOCAL_LLM_LAUNCH_TIMEOUT_SEC=90
#TRADINGAGENTS_OUTPUT_LANGUAGE=English
#TRADINGAGENTS_MAX_DEBATE_ROUNDS=1
#TRADINGAGENTS_MAX_RISK_ROUNDS=1
#TRADINGAGENTS_CHECKPOINT_ENABLED=false
# Sampling temperature (lower = less run-to-run variation on models that
# honor it). Unset leaves each provider at its default. See the README
# "Reproducibility" note — no setting makes LLM output fully deterministic.
#TRADINGAGENTS_TEMPERATURE=0.0
# Provider-specific reasoning/thinking depth (optional; unset = provider
# default). Setting one also skips the matching interactive prompt.
#TRADINGAGENTS_OPENAI_REASONING_EFFORT=medium
#TRADINGAGENTS_GOOGLE_THINKING_LEVEL=high
#TRADINGAGENTS_ANTHROPIC_EFFORT=high

```

## .env.firm.example

```
# Autonomous Trading Firm configuration
# Copy to .env or source alongside your TradingAgents .env

# Trading mode: paper (default) or live
FIRM_TRADING_MODE=paper
# Live auto-execute is blocked unless explicitly enabled
FIRM_ALLOW_LIVE_AUTO_EXECUTE=false

# Alpaca paper keys (https://alpaca.markets)
ALPACA_API_KEY=
ALPACA_SECRET_KEY=
ALPACA_BASE_URL=https://paper-api.alpaca.markets
ALPACA_DATA_URL=https://data.alpaca.markets

# Risk limits (moderate defaults)
FIRM_MAX_POSITIONS=15
FIRM_MAX_POSITION_PCT=0.05
FIRM_DAILY_LOSS_LIMIT_PCT=0.03
FIRM_RISK_PER_TRADE=0.012

# Hybrid fusion
FIRM_QUANT_MIN_SCORE=60
FIRM_FUSION_ENTRY_THRESHOLD=0.5

# Screener filter thresholds (tune when no candidates pass)
# FIRM_SCREENER_ADX_MIN=20
# FIRM_SCREENER_RSI_LOW=30
# FIRM_SCREENER_RSI_HIGH=70
# FIRM_SCREENER_VOLUME_RATIO_MIN=1.2
# FIRM_SCREENER_MODE=scoring

# Universe mode: watchlist (default, ~50 tickers) or market (multi-scan union stage 1)
# FIRM_UNIVERSE_MODE=watchlist
# FIRM_MARKET_SCREENER_MAX=200
# FIRM_MARKET_SCREENER_MIN_PRICE=5.0
# FIRM_MARKET_SCREENER_ACTIVES_TOP=100
# FIRM_MARKET_SCREENER_INCLUDE_ACTIVES=true
# FIRM_MARKET_SCREENER_INCLUDE_ACTIVES_BY_TRADES=true
# FIRM_MARKET_SCREENER_INCLUDE_MOVERS=true
# FIRM_MARKET_SCREENER_MOVERS_MIN_PCT=2.0
# FIRM_MARKET_SCREENER_INCLUDE_WATCHLIST=true
# FIRM_MARKET_SCREENER_INCLUDE_SPY_HOLDINGS=false
# FIRM_MARKET_SCREENER_SPY_HOLDINGS_TOP=15

# Scheduler (America/New_York) — requires pip install ".[firm]"
FIRM_SCHEDULER_ENABLED=false
FIRM_PREMARKET_SCREEN_TOP_N=5

# Optional Discord alerts
DISCORD_WEBHOOK_URL=

# Storage (default: ~/.tradingagents/firm/)
# FIRM_DATA_DIR=

# UI-tunable settings are also saved to ~/.tradingagents/firm/user_settings.json
# when changed in the Firm tab (web UI). Environment variables override file values
# for the same keys. Secrets (Alpaca keys, live mode) are never written from the UI.

```

## AGENTS.md

```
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

```

## SOUL.md

```
# SOUL.md — Trading Firm (firm-on-upstream)

**Project Code:** CBV-FIRM  
**Architecture Model:** Git Software Repo on upstream/main  
**Brand Identity:** C.B. Ventures Autonomous Portfolio — Firm Module  

## 1. Persona & Operating Role
This project extends TradingAgents with a paper-only autonomous trading firm backbone. Operates under strict v2.1.0-PRODUCTION guidelines: zero live orders, deterministic change logging, and full audit trails.

## 2. Editorial & Output Style
- Dense, structured, highly technical, and concise.
- Verify every deliverable before marking complete.
- Never modify `tradingagents/` directly; extend via `firm/`.
- All executions are paper-only unless `FIRM_ALLOW_LIVE_AUTO_EXECUTE=true` AND `min_paper_days >= 60` AND ablation is positive.

## 3. Visual / Audio Constraints
- Logs: JSON structured, correlation IDs per trade lifecycle event.
- Discord alerts: short, action-oriented, color-coded (green=ok, yellow=watch, red=circuit-break).
- Frontend: match existing TradingAgents webapp theme (`webapp/static/`).

## 4. Key Operating Rules
- **Paper-hard default**: `FIRM_TRADING_MODE=paper` in `.env.firm.example`.
- **Kill-switch**: Daily loss > 3% blocks new buys immediately.
- **LLM cost cap**: $10/day default; track in `llm_call_log`.
- **Regime-aware**: Bear regime → no new longs; choppy → size reduction.
- **Ablation gate**: `require_positive_ablation=true` by default.
- **Scheduler off by default**: `scheduler_enabled=false` until explicitly started.

## 5. File Ownership Map
| Package | Owner Files |
|---------|-------------|
| PKG-SEC-001 | `firm/config.py`, `firm/signals/fusion.py`, `firm/service.py`, `firm/risk/sizing.py` |
| PKG-EXEC-001 | `firm/service.py`, `firm/execution/alpaca.py`, `firm/execution/orders.py` |
| PKG-SVC-001 | `firm/ops/scheduler.py`, `firm/service.py` |
| PKG-COST-001 | `firm/config.py`, `firm/storage/db.py` |
| PKG-REFLECT-001 | `firm/ops/scheduler.py`, `firm/learning/reviewer.py` |
| PKG-DISC-001 | `firm/universe/screener.py`, `firm/service.py` |
| PKG-KS-001 | `tests/test_killswitch.py` |
| PKG-TEST-002 | `tests/test_firm_integration.py` |
| PKG-PLAN-001 | `firm/backtest/ablation_tracker.py`, `firm/storage/db.py` |
| PKG-IMPL-001 | `firm/learning/improvement_queue.py`, `firm/learning/reviewer.py` |

```
