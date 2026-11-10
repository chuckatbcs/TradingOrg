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
