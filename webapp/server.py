"""FastAPI backend for the TradingAgents web frontend.

Run with:  uvicorn webapp.server:app --host 0.0.0.0 --port 8000
"""

try:
    from dotenv import find_dotenv, load_dotenv

    load_dotenv(find_dotenv(usecwd=True), override=True)
    load_dotenv(find_dotenv(".env.enterprise", usecwd=True), override=True)
except ImportError:
    pass

# STARTUP DEBUG
print("SERVER.PY MODULE LOADED - STARTUP DEBUG")

import html
import json
import logging
import os
import re
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path

from fastapi import Body, FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from webapp.llm_endpoint import probe_llm_endpoint
from webapp.llm_launch import cleanup_local_models
from webapp.llm_route_prep import (
    LOCAL_PROVIDERS,
    LlmVerifyError,
    prepare_verify_routes as _prepare_verify_routes,
    request_llm_routes as _request_llm_routes,
    resolution_payload as _resolution_payload,
    resolve_role_backend_url as _resolve_role_backend_url,
    resolve_role_provider as _resolve_role_provider,
    verify_and_apply_models as _verify_and_apply_models_core,
)
from webapp.llm_verify import verify_routes
from webapp.market_dates import latest_sensible_date, validate_market_date
from webapp.model_presets import MODEL_PRESETS
from webapp.model_resolution import route_signature
from webapp.runs import ANALYST_AGENTS, RunManager, _format_route_summary

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

_HOME = Path(os.path.expanduser("~")) / ".tradingagents"
_STATIC = Path(__file__).parent / "static"
_DOCS = Path(__file__).resolve().parent.parent / "docs"


def _env_file_path() -> Path:
    """Resolve the .env file to read/write settings.

    ``TRADINGAGENTS_ENV_FILE`` overrides the location so tests and alternate
    deployments can point at a scratch file instead of the real project .env.
    """
    override = os.environ.get("TRADINGAGENTS_ENV_FILE")
    if override:
        return Path(override)
    from dotenv import find_dotenv

    return Path(find_dotenv(usecwd=True) or (Path.cwd() / ".env"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    # DEBUG: Print env var at startup
    import os
    print(f"LIFESPAN STARTUP: GROQ_API_KEY = {repr(os.environ.get('GROQ_API_KEY', 'NOT SET'))}")
    try:
        from webapp.llm_throttle import install as install_llm_throttle

        install_llm_throttle()
    except Exception:
        logger.exception("LLM throttle failed to install")
    try:
        from firm.ops.scheduler import start_scheduler

        start_scheduler()
    except Exception:
        logger.exception("firm scheduler failed to start")
    yield
    try:
        from firm.ops.scheduler import stop_scheduler

        stop_scheduler()
    except Exception:
        pass


app = FastAPI(title="TradingAgents Web", version="0.2.0", lifespan=lifespan)
manager = RunManager(state_dir=_HOME / "webapp")


@app.middleware("http")
async def _security_headers_middleware(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    return response

from firm.ops.screen_queue import bind_run_manager  # noqa: E402

bind_run_manager(manager)

# DEBUG: Test endpoint to verify env vars
@app.get("/debug/env")
async def debug_env():
    import os
    return {"GROQ_API_KEY": os.environ.get("GROQ_API_KEY", "NOT SET")}

_TICKER_RE = re.compile(r"^[A-Za-z0-9.\-^=]{1,15}$")

_CRYPTO_SUFFIXES = ("-USD", "-USDT", "-USDC", "-BTC", "-ETH")


class AnalyzeRequest(BaseModel):
    ticker: str = Field(..., min_length=1, max_length=15)
    trade_date: str
    analysts: list[str] = ["market", "social", "news", "fundamentals"]
    provider: str | None = None
    backend_url: str | None = None
    quick_provider: str | None = None
    quick_backend_url: str | None = None
    deep_provider: str | None = None
    deep_backend_url: str | None = None
    deep_model: str | None = None
    quick_model: str | None = None
    model_preset: str | None = None
    max_debate_rounds: int | None = Field(None, ge=1, le=5)
    max_risk_rounds: int | None = Field(None, ge=1, le=5)
    max_recur_limit: int | None = Field(None, ge=50, le=1000)
    max_context_tokens: int | None = Field(None, ge=4096, le=262144)
    openrouter_free_override: bool = False
    market_date_override: bool = False
    skip_verify: bool = False
    api_key: str | None = None


class ResumeRunRequest(BaseModel):
    provider: str | None = None
    backend_url: str | None = None
    quick_provider: str | None = None
    quick_backend_url: str | None = None
    deep_provider: str | None = None
    deep_backend_url: str | None = None
    deep_model: str | None = None
    quick_model: str | None = None
    max_context_tokens: int | None = Field(None, ge=4096, le=262144)
    local_only: bool = False


class LlmVerifyRequest(BaseModel):
    provider: str | None = None
    backend_url: str | None = None
    quick_provider: str | None = None
    quick_backend_url: str | None = None
    deep_provider: str | None = None
    deep_backend_url: str | None = None
    deep_model: str | None = None
    quick_model: str | None = None
    model_preset: str | None = None
    api_key: str | None = None


class QueueScreenRequest(BaseModel):
    top_n: int | None = Field(None, ge=1, le=100)
    analysts: list[str] | None = None
    provider: str | None = None
    backend_url: str | None = None
    quick_provider: str | None = None
    quick_backend_url: str | None = None
    deep_provider: str | None = None
    deep_backend_url: str | None = None
    deep_model: str | None = None
    quick_model: str | None = None
    model_preset: str | None = None
    max_debate_rounds: int | None = Field(None, ge=1, le=5)
    max_risk_rounds: int | None = Field(None, ge=1, le=5)
    max_recur_limit: int | None = Field(None, ge=50, le=1000)
    max_context_tokens: int | None = Field(None, ge=4096, le=262144)
    openrouter_free_override: bool = False
    skip_verify: bool = False
    api_key: str | None = None


class SaveApiKeyRequest(BaseModel):
    provider: str
    api_key: str


class SaveProviderDefaultsRequest(BaseModel):
    provider: str
    deep_model: str | None = None
    quick_model: str | None = None
    backend_url: str | None = None
    api_key: str | None = None
    custom_provider_name: str | None = None


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/robots.txt", response_class=PlainTextResponse)
def robots_txt():
    return "User-agent: *\nDisallow: /api/\nAllow: /\n"


@app.get("/llms.txt", response_class=PlainTextResponse)
def llms_txt():
    return (
        "# TradingAgents — Autonomous Trading Firm (CBV-FIRM)\n\n"
        "> Multi-agent LLM equity/crypto analysis and paper-only autonomous trading firm console.\n\n"
        "## Primary Surfaces\n"
        "- [Research Console](/): Configure and run multi-agent ticker analyses with resumable checkpoints.\n"
        "- [Firm Dashboard](/firm): Positions, universe screener, hybrid fusion, kill-switch, backtests, and regime review.\n"
        "- [7-Stage Pipeline](/pipeline): Interactive stage controls synced to `/api/firm/settings`.\n\n"
        "## Documentation\n"
        "- [Model Routing & Presets](/docs/MODELS.md?raw=1)\n"
        "- [Operations Runbook](/docs/OPERATIONS.md?raw=1)\n"
        "- [Human Verification Guide](/docs/HUMAN_TEST_GUIDE.md?raw=1)\n"
        "- [Deployment Guide](/docs/DEPLOYMENT.md?raw=1)\n"
    )


@app.get("/api/config")
def get_config():
    """Current effective defaults so the UI can pre-fill the form."""
    from tradingagents.default_config import DEFAULT_CONFIG

    return {
        "llm_provider": DEFAULT_CONFIG["llm_provider"],
        "backend_url": DEFAULT_CONFIG.get("backend_url"),
        "quick_provider": DEFAULT_CONFIG.get("quick_provider"),
        "quick_backend_url": DEFAULT_CONFIG.get("quick_backend_url"),
        "deep_provider": DEFAULT_CONFIG.get("deep_provider"),
        "deep_backend_url": DEFAULT_CONFIG.get("deep_backend_url"),
        "deep_think_llm": DEFAULT_CONFIG["deep_think_llm"],
        "quick_think_llm": DEFAULT_CONFIG["quick_think_llm"],
        "temperature": DEFAULT_CONFIG.get("temperature"),
        "max_debate_rounds": DEFAULT_CONFIG["max_debate_rounds"],
        "max_risk_rounds": DEFAULT_CONFIG["max_risk_discuss_rounds"],
        "max_context_tokens": DEFAULT_CONFIG.get("max_context_tokens", 8192),
        "analysts": [{"key": k, "label": v} for k, v in ANALYST_AGENTS.items()],
        "model_presets": MODEL_PRESETS,
        "models_doc": "/docs/MODELS.md",
        "today": datetime.now().strftime("%Y-%m-%d"),
        "latest_sensible_date": latest_sensible_date(),
    }


@app.get("/api/market-date/validate")
def market_date_validate(ticker: str, date: str):
    symbol = ticker.strip().upper()
    if not _TICKER_RE.match(symbol):
        raise HTTPException(400, "invalid ticker symbol")
    return validate_market_date(symbol, date)


@app.get("/api/models")
def list_models(
    backend_url: str | None = None,
    provider: str | None = None,
    quick_provider: str | None = None,
    quick_backend_url: str | None = None,
    deep_provider: str | None = None,
    deep_backend_url: str | None = None,
    quick_model: str | None = None,
    deep_model: str | None = None,
):
    """Proxy the OpenAI-compatible /models endpoint (LM Studio, OpenRouter, ...)."""
    from tradingagents.default_config import DEFAULT_CONFIG

    if _is_hybrid_probe(provider, quick_provider, deep_provider, DEFAULT_CONFIG):
        payload = _hybrid_probe_payload(
            probe_llm_endpoint,
            DEFAULT_CONFIG,
            provider=provider,
            backend_url=backend_url,
            quick_provider=quick_provider,
            quick_backend_url=quick_backend_url,
            deep_provider=deep_provider,
            deep_backend_url=deep_backend_url,
            timeout=5,
        )
    else:
        resolved_provider = provider or DEFAULT_CONFIG.get("llm_provider")
        url = _resolve_health_backend_url(backend_url, provider, DEFAULT_CONFIG)
        result = probe_llm_endpoint(resolved_provider, url, timeout=5)
        if not result["reachable"]:
            return {
                "models": [],
                "backend_url": result.get("backend_url"),
                "error": result.get("error") or result.get("hint"),
            }
        payload = {
            "models": result.get("models") or [],
            "backend_url": result.get("backend_url"),
            "error": result.get("error"),
        }
        if result.get("models_meta"):
            payload["models_meta"] = result["models_meta"]

    _enrich_model_resolutions(
        payload,
        quick_model=quick_model,
        deep_model=deep_model,
        provider=provider,
        quick_provider=quick_provider,
        deep_provider=deep_provider,
        config=DEFAULT_CONFIG,
    )
    return payload


@app.get("/api/llm-health")
def llm_health(
    backend_url: str | None = None,
    provider: str | None = None,
    quick_provider: str | None = None,
    quick_backend_url: str | None = None,
    deep_provider: str | None = None,
    deep_backend_url: str | None = None,
):
    """Probe whether the configured LLM endpoint is reachable from this process."""
    from tradingagents.default_config import DEFAULT_CONFIG
    from webapp.llm_endpoint import probe_llm_endpoint

    if _is_hybrid_probe(provider, quick_provider, deep_provider, DEFAULT_CONFIG):
        return _hybrid_probe_payload(
            probe_llm_endpoint,
            DEFAULT_CONFIG,
            provider=provider,
            backend_url=backend_url,
            quick_provider=quick_provider,
            quick_backend_url=quick_backend_url,
            deep_provider=deep_provider,
            deep_backend_url=deep_backend_url,
            timeout=5,
        )

    resolved_provider = provider or DEFAULT_CONFIG.get("llm_provider")
    url = _resolve_health_backend_url(backend_url, provider, DEFAULT_CONFIG)
    return probe_llm_endpoint(resolved_provider, url, timeout=5)


def _resolve_health_backend_url(
    backend_url: str | None,
    provider: str | None,
    config: dict,
) -> str | None:
    """Pick backend URL for health/model probes.

    When the caller explicitly passes ``provider`` (e.g. UI preset for
    OpenRouter), do not inherit a local ``backend_url`` from config — cloud
    providers resolve their own default endpoint.
    """
    if backend_url is not None:
        return backend_url or None
    if provider:
        return None
    return config.get("backend_url")


def _is_hybrid_probe(
    provider: str | None,
    quick_provider: str | None,
    deep_provider: str | None,
    config: dict,
) -> bool:
    return (
        (provider or "").lower() == "hybrid"
        or bool(quick_provider or deep_provider)
        or (config.get("llm_provider") == "hybrid")
    )


def _hybrid_probe_payload(
    probe,
    config: dict,
    *,
    provider: str | None,
    backend_url: str | None,
    quick_provider: str | None,
    quick_backend_url: str | None,
    deep_provider: str | None,
    deep_backend_url: str | None,
    timeout: float,
) -> dict:
    quick = probe(
        _resolve_role_provider("quick", provider, quick_provider, config),
        _resolve_role_backend_url(
            "quick",
            backend_url=backend_url,
            provider=provider,
            role_provider=quick_provider,
            role_backend_url=quick_backend_url,
            config=config,
        ),
        timeout=timeout,
    )
    deep = probe(
        _resolve_role_provider("deep", provider, deep_provider, config),
        _resolve_role_backend_url(
            "deep",
            backend_url=backend_url,
            provider=provider,
            role_provider=deep_provider,
            role_backend_url=deep_backend_url,
            config=config,
        ),
        timeout=timeout,
    )
    return {
        "mode": "hybrid",
        "reachable": bool(quick.get("reachable") and deep.get("reachable")),
        "quick": quick,
        "deep": deep,
        "error": None if quick.get("reachable") and deep.get("reachable") else "one or more LLM routes are unreachable",
    }


def _is_openrouter_free_model(model_id: str | None) -> bool:
    """OpenRouter free routes are quota-constrained even when tool-capable."""
    if not model_id:
        return False
    return model_id == "openrouter/free" or model_id.endswith(":free")


def _openrouter_free_warning(analysts: list[str], model_ids: tuple[str | None, str | None]) -> str | None:
    if not any(_is_openrouter_free_model(model_id) for model_id in model_ids):
        return None
    if "fundamentals" in analysts:
        return (
            "OpenRouter free warning: Fundamentals is tool-heavy and can loop or hit "
            "the free-tier rate/quota limits. Use Hybrid/local routing for Fundamentals, "
            "uncheck Fundamentals, or send openrouter_free_override=true to run anyway."
        )
    if len(analysts) <= 2:
        return None
    return (
        "OpenRouter free models are tightly quota-limited (about 50 requests/day "
        "without credits and 20 RPM). A 3+ analyst TradingAgents run can burn "
        "through that quota or fail with 429 rate limits. Start with Market analyst only, "
        "keep debate/risk rounds at 1, or use local LM Studio for all-analyst runs. "
        "Send openrouter_free_override=true to run anyway."
    )


def _enrich_model_resolutions(
    payload: dict,
    *,
    quick_model: str | None,
    deep_model: str | None,
    provider: str | None,
    quick_provider: str | None,
    deep_provider: str | None,
    config: dict,
) -> None:
    if not quick_model and not deep_model:
        return
    resolved: dict[str, dict] = {}
    if payload.get("mode") == "hybrid":
        if quick_model:
            quick_catalog = list((payload.get("quick") or {}).get("models") or [])
            if quick_catalog:
                role_provider = _resolve_role_provider(
                    "quick", provider, quick_provider, config
                )
                resolved["quick"] = _resolution_payload(
                    quick_model, quick_catalog, provider=role_provider
                )
        if deep_model:
            deep_catalog = list((payload.get("deep") or {}).get("models") or [])
            if deep_catalog:
                role_provider = _resolve_role_provider(
                    "deep", provider, deep_provider, config
                )
                resolved["deep"] = _resolution_payload(
                    deep_model, deep_catalog, provider=role_provider
                )
    else:
        catalog = list(payload.get("models") or [])
        if catalog:
            role_provider = provider or config.get("llm_provider")
            if quick_model:
                resolved["quick"] = _resolution_payload(
                    quick_model, catalog, provider=role_provider
                )
            if deep_model:
                resolved["deep"] = _resolution_payload(
                    deep_model, catalog, provider=role_provider
                )
    if resolved:
        payload["resolved"] = resolved


def _verify_and_apply_models(
    req: LlmVerifyRequest | AnalyzeRequest | QueueScreenRequest,
    config: dict,
) -> tuple[dict[str, dict[str, str | None]], dict[str, dict], list[str]]:
    api_key_val = getattr(req, "api_key", None)
    if api_key_val and isinstance(api_key_val, str) and api_key_val.strip():
        from tradingagents.llm_clients.api_key_env import get_api_key_env
        prov = (getattr(req, "provider", None) or config.get("llm_provider") or "").lower()
        env_var = get_api_key_env(prov) or f"{prov.upper()}_API_KEY"
        os.environ[env_var] = api_key_val.strip()

    if getattr(req, "skip_verify", False):
        routes = _request_llm_routes(req, config)
        q_model = routes["quick"].get("model") or getattr(req, "quick_model", None)
        d_model = routes["deep"].get("model") or getattr(req, "deep_model", None)
        model_resolution = {
            "quick": {"requested": q_model, "resolved": q_model, "remapped": False, "reason": "user specified (direct execution)", "smoke_ok": True},
            "deep": {"requested": d_model, "resolved": d_model, "remapped": False, "reason": "user specified (direct execution)", "smoke_ok": True},
        }
        return routes, model_resolution, ["verification skipped by user setting"]

    try:
        return _verify_and_apply_models_core(req, config)
    except LlmVerifyError as exc:
        raise HTTPException(400, str(exc)) from exc


def _validate_openai_compatible_backend_urls(
    routes: dict[str, dict[str, str | None]],
) -> None:
    """Fail before enqueueing if any local OpenAI-compatible route has no URL."""
    missing = [
        role
        for role, route in routes.items()
        if (route.get("provider") or "").lower() == "openai_compatible"
        and not route.get("backend_url")
    ]
    if not missing:
        return
    roles = ", ".join(missing)
    raise HTTPException(
        400,
        (
            f"openai_compatible route(s) missing backend_url: {roles}. "
            "For LM Studio in Docker, use http://host.docker.internal:1234/v1 "
            "or choose an OpenRouter preset/provider for cloud models."
        ),
    )


def _openrouter_free_guardrail(
    analysts: list[str],
    routes: dict[str, dict[str, str | None]],
) -> tuple[str | None, bool]:
    """Return (warning, requires_override) for OpenRouter free-model routes."""
    quick_free = (
        (routes["quick"].get("provider") or "").lower() == "openrouter"
        and _is_openrouter_free_model(routes["quick"].get("model"))
    )
    deep_free = (
        (routes["deep"].get("provider") or "").lower() == "openrouter"
        and _is_openrouter_free_model(routes["deep"].get("model"))
    )
    if quick_free:
        warning = _openrouter_free_warning(
            analysts,
            (routes["deep"].get("model"), routes["quick"].get("model")),
        )
        if warning:
            return warning, True
    if deep_free:
        return (
            "Hybrid OpenRouter free warning: final synthesis uses the deep OpenRouter "
            "model and consumes free quota, but high-call analyst/tool-loop work is "
            "routed to the quick local model.",
            False,
        )
    return None, False


@app.get("/api/providers")
def list_available_providers():
    """List supported LLM providers, their default URLs, and suggested models."""
    providers_info = [
        {
            "id": "groq",
            "name": "Groq (Fast / On-Demand Free Tier)",
            "default_url": "https://api.groq.com/openai/v1",
            "api_key_env": "GROQ_API_KEY",
            "key_configured": bool(os.environ.get("GROQ_API_KEY")),
            "recommended_models": ["llama-3.3-70b-versatile", "llama-3.1-8b-instant", "qwen/qwen3.8-27b", "mixtral-8x7b-32768", "gemma2-9b-it"],
            "default_deep": "llama-3.3-70b-versatile",
            "default_quick": "llama-3.1-8b-instant",
        },
        {
            "id": "openrouter",
            "name": "OpenRouter (Unified Cloud API)",
            "default_url": "https://openrouter.ai/api/v1",
            "api_key_env": "OPENROUTER_API_KEY",
            "key_configured": bool(os.environ.get("OPENROUTER_API_KEY")),
            "recommended_models": ["google/gemma-4-26b-a4b-it:free", "meta-llama/llama-3.3-70b-instruct:free", "qwen/qwen-2.5-72b-instruct", "anthropic/claude-3.5-sonnet", "openai/gpt-4o-mini"],
            "default_deep": "google/gemma-4-26b-a4b-it:free",
            "default_quick": "google/gemma-4-26b-a4b-it:free",
        },
        {
            "id": "openai",
            "name": "OpenAI (GPT-4o, o3, GPT-5)",
            "default_url": "https://api.openai.com/v1",
            "api_key_env": "OPENAI_API_KEY",
            "key_configured": bool(os.environ.get("OPENAI_API_KEY")),
            "recommended_models": ["gpt-4o-mini", "gpt-4o", "gpt-4.1", "o3-mini", "gpt-5.5"],
            "default_deep": "gpt-4o-mini",
            "default_quick": "gpt-4o-mini",
        },
        {
            "id": "anthropic",
            "name": "Anthropic (Claude 3.5 Sonnet / Haiku)",
            "default_url": "",
            "api_key_env": "ANTHROPIC_API_KEY",
            "key_configured": bool(os.environ.get("ANTHROPIC_API_KEY")),
            "recommended_models": ["claude-3-5-haiku-20241022", "claude-3-5-sonnet-20241022", "claude-sonnet-4-6", "claude-opus-4-8"],
            "default_deep": "claude-3-5-sonnet-20241022",
            "default_quick": "claude-3-5-haiku-20241022",
        },
        {
            "id": "google",
            "name": "Google Gemini (Gemini 2.5 Flash / Pro)",
            "default_url": "",
            "api_key_env": "GOOGLE_API_KEY",
            "key_configured": bool(os.environ.get("GOOGLE_API_KEY")),
            "recommended_models": ["gemini-2.5-flash", "gemini-2.5-pro", "gemini-1.5-flash", "gemini-1.5-pro"],
            "default_deep": "gemini-2.5-flash",
            "default_quick": "gemini-2.5-flash",
        },
        {
            "id": "deepseek",
            "name": "DeepSeek (Chat / Reasoner)",
            "default_url": "https://api.deepseek.com",
            "api_key_env": "DEEPSEEK_API_KEY",
            "key_configured": bool(os.environ.get("DEEPSEEK_API_KEY")),
            "recommended_models": ["deepseek-chat", "deepseek-reasoner", "deepseek-v4-flash", "deepseek-v4-pro"],
            "default_deep": "deepseek-chat",
            "default_quick": "deepseek-chat",
        },
        {
            "id": "xai",
            "name": "xAI (Grok 2 / Grok 4)",
            "default_url": "https://api.x.ai/v1",
            "api_key_env": "XAI_API_KEY",
            "key_configured": bool(os.environ.get("XAI_API_KEY")),
            "recommended_models": ["grok-2", "grok-4.3", "grok-beta"],
            "default_deep": "grok-2",
            "default_quick": "grok-2",
        },
        {
            "id": "ollama",
            "name": "Ollama (Local / Self-hosted)",
            "default_url": "http://localhost:11434/v1",
            "api_key_env": None,
            "key_configured": True,
            "recommended_models": ["llama3.3", "qwen2.5:32b", "qwen3:latest", "mistral"],
            "default_deep": "llama3.3",
            "default_quick": "llama3.3",
        },
        {
            "id": "openai_compatible",
            "name": os.environ.get("TRADINGAGENTS_CUSTOM_PROVIDER_NAME")
            or "Custom OpenAI-Compatible (LM Studio / vLLM / Relay)",
            "default_url": os.environ.get("TRADINGAGENTS_LLM_BACKEND_URL")
            or "http://localhost:1234/v1",
            "api_key_env": "OPENAI_COMPATIBLE_API_KEY",
            "key_configured": bool(os.environ.get("OPENAI_COMPATIBLE_API_KEY")),
            "recommended_models": ["qwen/qwen3-4b-2507", "google/gemma-4-e4b", "local-model"],
            "default_deep": "qwen/qwen3-4b-2507",
            "default_quick": "qwen/qwen3-4b-2507",
            "custom_provider_name": os.environ.get("TRADINGAGENTS_CUSTOM_PROVIDER_NAME") or "",
        },
    ]
    return {"providers": providers_info}


@app.get("/api/llm-throttle")
def llm_throttle_status():
    """Report the client-side LLM throttle state and limits."""
    from webapp.llm_throttle import status

    return status()


@app.post("/api/llm-provider/save-key")
def save_provider_key(req: SaveApiKeyRequest):
    provider = req.provider.strip().lower()
    from tradingagents.llm_clients.api_key_env import get_api_key_env
    env_var = get_api_key_env(provider) or f"{provider.upper()}_API_KEY"

    key = req.api_key.strip()
    if not key:
        raise HTTPException(400, "API key cannot be empty")

    os.environ[env_var] = key

    try:
        from dotenv import set_key
        env_path = _env_file_path()
        Path(env_path).touch(exist_ok=True)
        set_key(env_path, env_var, key)
    except Exception as exc:
        logger.warning("Could not persist key to .env: %s", exc)
        return {"status": "active_in_memory", "env_var": env_var, "warning": str(exc)}

    return {"status": "saved", "env_var": env_var}


@app.post("/api/llm-provider/save-defaults")
def save_provider_defaults(req: SaveProviderDefaultsRequest):
    provider = req.provider.strip().lower()
    from dotenv import set_key
    env_path = _env_file_path()
    Path(env_path).touch(exist_ok=True)

    os.environ["TRADINGAGENTS_LLM_PROVIDER"] = provider
    try:
        set_key(env_path, "TRADINGAGENTS_LLM_PROVIDER", provider)
        if req.deep_model:
            m = req.deep_model.strip()
            os.environ["TRADINGAGENTS_DEEP_THINK_LLM"] = m
            set_key(env_path, "TRADINGAGENTS_DEEP_THINK_LLM", m)
        if req.quick_model:
            m = req.quick_model.strip()
            os.environ["TRADINGAGENTS_QUICK_THINK_LLM"] = m
            set_key(env_path, "TRADINGAGENTS_QUICK_THINK_LLM", m)
        if req.backend_url is not None:
            u = req.backend_url.strip()
            os.environ["TRADINGAGENTS_LLM_BACKEND_URL"] = u
            set_key(env_path, "TRADINGAGENTS_LLM_BACKEND_URL", u)
        if req.api_key:
            from tradingagents.llm_clients.api_key_env import get_api_key_env
            env_var = get_api_key_env(provider) or f"{provider.upper()}_API_KEY"
            k = req.api_key.strip()
            os.environ[env_var] = k
            set_key(env_path, env_var, k)
        if req.custom_provider_name:
            n = req.custom_provider_name.strip()
            os.environ["TRADINGAGENTS_CUSTOM_PROVIDER_NAME"] = n
            set_key(env_path, "TRADINGAGENTS_CUSTOM_PROVIDER_NAME", n)
    except Exception as exc:
        logger.warning("Could not persist defaults to .env: %s", exc)

    # Apply to the live process too, so the new defaults are used immediately
    # instead of only after a server restart.
    _apply_defaults_to_runtime(
        provider=provider,
        deep_model=req.deep_model,
        quick_model=req.quick_model,
        backend_url=req.backend_url,
        custom_provider_name=req.custom_provider_name,
    )
    return {
        "status": "saved",
        "provider": provider,
        "deep_model": (req.deep_model or "").strip() or None,
        "quick_model": (req.quick_model or "").strip() or None,
        "backend_url": (req.backend_url or "").strip() or None,
        "custom_provider_name": (req.custom_provider_name or "").strip() or None,
    }


def _apply_defaults_to_runtime(
    *,
    provider: str,
    deep_model: str | None,
    quick_model: str | None,
    backend_url: str | None,
    custom_provider_name: str | None,
) -> None:
    """Mirror saved defaults into DEFAULT_CONFIG for the current process."""
    from tradingagents.default_config import DEFAULT_CONFIG

    DEFAULT_CONFIG["llm_provider"] = provider
    if deep_model:
        DEFAULT_CONFIG["deep_think_llm"] = deep_model.strip()
    if quick_model:
        DEFAULT_CONFIG["quick_think_llm"] = quick_model.strip()
    if backend_url is not None:
        DEFAULT_CONFIG["backend_url"] = backend_url.strip() or None
    if custom_provider_name:
        os.environ["TRADINGAGENTS_CUSTOM_PROVIDER_NAME"] = custom_provider_name.strip()


@app.post("/api/llm-verify")
def llm_verify(req: LlmVerifyRequest):
    routes, launch_notes, launch_attempted = _prepare_verify_routes(req)
    result = verify_routes(routes)
    notes = launch_notes + list(result.get("notes") or [])
    # Smoke remaps may auto-load extra local models; keep only the winner.
    if result.get("ok"):
        for route in result.get("routes") or []:
            provider = (route.get("provider") or "").lower()
            resolved = route.get("resolved")
            if resolved and provider in LOCAL_PROVIDERS:
                cleanup_note = cleanup_local_models(keep_model=resolved)
                if cleanup_note:
                    notes.append(f"{route.get('role')}: {cleanup_note}")
    result["launch_attempted"] = launch_attempted
    result["notes"] = notes
    result["route_signature"] = route_signature(
        req.provider,
        req.backend_url,
        None,
        quick_provider=req.quick_provider,
        quick_backend_url=req.quick_backend_url,
        deep_provider=req.deep_provider,
        deep_backend_url=req.deep_backend_url,
        quick_model=req.quick_model,
        deep_model=req.deep_model,
    )
    return result


@app.post("/api/analyze")
def start_analysis(req: AnalyzeRequest):
    ticker = req.ticker.strip().upper()
    if not _TICKER_RE.match(ticker):
        raise HTTPException(400, "invalid ticker symbol")
    try:
        datetime.strptime(req.trade_date, "%Y-%m-%d")
    except ValueError as exc:
        raise HTTPException(400, "trade_date must be YYYY-MM-DD") from exc
    invalid = [a for a in req.analysts if a not in ANALYST_AGENTS]
    if invalid:
        raise HTTPException(400, f"unknown analysts: {invalid}")
    if not req.analysts:
        raise HTTPException(400, "select at least one analyst")

    from firm.config import check_llm_budget

    budget = check_llm_budget()
    if not budget.get("allowed", True):
        raise HTTPException(429, f"LLM daily cost cap reached ({budget.get('reason')})")

    market_date_warning: str | None = None
    market_date_validation: dict | None = None
    if req.market_date_override:
        market_date_warning = (
            "Market-date override: run started without yfinance daily-bar validation. "
            "Results may be stale or incomplete."
        )
    else:
        market_date_validation = validate_market_date(ticker, req.trade_date)
        if not market_date_validation["valid"]:
            raise HTTPException(400, market_date_validation["message"])

    from tradingagents.default_config import DEFAULT_CONFIG
    from tradingagents.llm_clients.api_key_env import get_api_key_env
    from tradingagents.llm_clients.openrouter_tools import validate_openrouter_model_for_agents

    _validate_openai_compatible_backend_urls(_request_llm_routes(req, DEFAULT_CONFIG))
    routes, model_resolution, verify_notes = _verify_and_apply_models(req, DEFAULT_CONFIG)
    warnings: list[str] = list(verify_notes)
    quick_model = routes["quick"].get("model") or req.quick_model
    deep_model = routes["deep"].get("model") or req.deep_model
    quick_openrouter_free = (
        (routes["quick"].get("provider") or "").lower() == "openrouter"
        and _is_openrouter_free_model(quick_model)
    )
    for route in routes.values():
        if (route.get("provider") or "").lower() != "openrouter":
            continue
        import os

        api_key = os.environ.get(get_api_key_env("openrouter") or "OPENROUTER_API_KEY")
        err = validate_openrouter_model_for_agents(route.get("model"), api_key=api_key)
        if err and not getattr(req, "skip_verify", False):
            raise HTTPException(400, err)
        elif err:
            warnings.append(f"warning: {err}")
    warning, requires_override = _openrouter_free_guardrail(req.analysts, routes)
    if warning:
        warnings.append(warning)
    if warning and requires_override and not req.openrouter_free_override and not getattr(req, "skip_verify", False):
        raise HTTPException(400, warning)
    if market_date_warning:
        warnings.insert(0, market_date_warning)

    asset_type = "crypto" if ticker.endswith(_CRYPTO_SUFFIXES) else "stock"
    analysts = req.analysts
    # The crypto pipeline has no fundamentals stage.
    if asset_type == "crypto":
        analysts = [a for a in analysts if a != "fundamentals"] or ["market"]

    record = manager.start_run(
        {
            "ticker": ticker,
            "trade_date": req.trade_date,
            "asset_type": asset_type,
            "analysts": analysts,
            "provider": req.provider,
            "backend_url": req.backend_url,
            "quick_provider": req.quick_provider,
            "quick_backend_url": req.quick_backend_url,
            "deep_provider": req.deep_provider,
            "deep_backend_url": req.deep_backend_url,
            "deep_model": deep_model,
            "quick_model": quick_model,
            "model_preset": req.model_preset,
            "model_resolution": model_resolution,
            "llm_routes": routes,
            "route_summary": _format_route_summary(routes),
            "max_debate_rounds": req.max_debate_rounds,
            "max_risk_rounds": req.max_risk_rounds,
            "max_recur_limit": req.max_recur_limit,
            "max_context_tokens": req.max_context_tokens,
            "openrouter_free_quick": quick_openrouter_free,
            "openrouter_free_warning": warning,
            "market_date_warning": market_date_warning,
            "market_date_validation": market_date_validation,
        }
    )
    response = {"run_id": record["id"], "status": record["status"]}
    if warnings:
        response["warning"] = "\n".join(warnings)
    return response


@app.get("/api/runs")
def list_runs():
    return {"runs": manager.list_runs()}


@app.get("/api/runs/{run_id}")
def get_run(run_id: str):
    run = manager.get_run(run_id)
    if run is None:
        raise HTTPException(404, "run not found")
    return run


@app.get("/api/runs/{run_id}/comparison")
def get_run_comparison(run_id: str):
    comparison = manager.get_run_comparison(run_id)
    if comparison is None:
        raise HTTPException(404, "run not found")
    return comparison


@app.post("/api/runs/{run_id}/resume")
def resume_run(run_id: str, req: ResumeRunRequest):
    overrides = (
        req.model_dump(exclude_none=True)
        if hasattr(req, "model_dump")
        else req.dict(exclude_none=True)
    )
    try:
        record = manager.resume_run(run_id, overrides)
    except KeyError as exc:
        raise HTTPException(404, "run not found") from exc
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    return {"run_id": record["id"], "status": record["status"]}


@app.get("/api/memory")
def get_memory():
    """The persistent cross-run decision log, if any."""
    from tradingagents.default_config import DEFAULT_CONFIG

    path = Path(DEFAULT_CONFIG["memory_log_path"])
    if not path.exists():
        return {"content": "", "path": str(path)}
    return {"content": path.read_text(encoding="utf-8"), "path": str(path)}


# ---------- Firm API ----------


@app.get("/api/firm/config")
def firm_config():
    from firm.config import FIRM_CONFIG

    return {
        "trading_mode": FIRM_CONFIG.trading_mode,
        "allow_live_auto_execute": FIRM_CONFIG.allow_live_auto_execute,
        "min_paper_days": FIRM_CONFIG.min_paper_days,
        "paper_trading_days": FIRM_CONFIG.paper_trading_days,
        "require_positive_ablation": FIRM_CONFIG.require_positive_ablation,
        "ablation_positive": FIRM_CONFIG.ablation_positive_flag,
        "can_execute": FIRM_CONFIG.can_auto_execute(),
        "max_positions": FIRM_CONFIG.max_positions,
        "quant_min_score": FIRM_CONFIG.quant_min_score,
        "fusion_entry_threshold": FIRM_CONFIG.fusion_entry_threshold,
        "scheduler_enabled": FIRM_CONFIG.scheduler_enabled,
        "premarket_screen_top_n": FIRM_CONFIG.premarket_screen_top_n,
        "universe_mode": FIRM_CONFIG.universe_mode,
        "market_screener_max": FIRM_CONFIG.market_screener_max,
        "screener": {
            "mode": FIRM_CONFIG.screener_mode,
            "quant_min_score": FIRM_CONFIG.quant_min_score,
            "adx_min": FIRM_CONFIG.screener_adx_min,
            "rsi_low": FIRM_CONFIG.screener_rsi_low,
            "rsi_high": FIRM_CONFIG.screener_rsi_high,
            "volume_ratio_min": FIRM_CONFIG.screener_volume_ratio_min,
        },
    }


class FirmSettingsPatch(BaseModel):
    reset: bool = False
    settings: dict[str, float | int | str | bool] = Field(default_factory=dict)
    watchlist_extra: list[str] | str | None = None


@app.get("/api/firm/settings")
def firm_settings_get():
    from firm.config import FIRM_CONFIG
    from firm.user_settings import build_settings_view

    return build_settings_view(FIRM_CONFIG)


@app.patch("/api/firm/settings")
def firm_settings_patch(body: FirmSettingsPatch):
    from firm.config import FIRM_CONFIG, reload_firm_config
    from firm.user_settings import (
        TUNABLE_KEYS,
        build_settings_view,
        load_user_settings,
        reset_user_settings,
        save_user_settings,
        validate_patch,
    )

    if body.reset:
        reset_user_settings(FIRM_CONFIG.data_dir)
        reload_firm_config()
        return build_settings_view(FIRM_CONFIG)

    merged = load_user_settings(FIRM_CONFIG.data_dir)
    if body.settings:
        try:
            current_effective = {k: getattr(FIRM_CONFIG, k) for k in TUNABLE_KEYS}
            validated = validate_patch(body.settings, current_effective)
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
        merged = {**merged, **validated}

    if body.watchlist_extra is not None:
        from firm.universe.watchlist import parse_ticker_symbols

        try:
            merged["watchlist_extra"] = parse_ticker_symbols(body.watchlist_extra)
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc

    if body.settings or body.watchlist_extra is not None:
        save_user_settings(FIRM_CONFIG.data_dir, merged)
        reload_firm_config()
    return build_settings_view(FIRM_CONFIG)


@app.get("/api/firm/watchlist")
def firm_watchlist():
    from firm.config import FIRM_CONFIG
    from firm.universe.watchlist import watchlist_metadata

    return watchlist_metadata(FIRM_CONFIG.data_dir)


@app.get("/api/firm/regime")
def firm_regime():
    from firm.universe.regime import detect_regime

    r = detect_regime()
    return {
        "label": r.label,
        "multiplier": r.multiplier,
        "spy_close": r.spy_close,
        "sma20": r.sma20,
        "detail": r.detail,
    }


@app.get("/api/firm/screen")
def firm_screen(top_n: int = 10, pass_only: bool = False):
    from firm.config import FIRM_CONFIG
    from firm.universe.market_screener import resolve_screening_universe
    from firm.universe.screener import screen_universe
    from firm.universe.watchlist import watchlist_metadata

    meta = watchlist_metadata(FIRM_CONFIG.data_dir)
    symbols, universe_meta = resolve_screening_universe(FIRM_CONFIG.data_dir)
    all_results = screen_universe(symbols, pass_only=False)
    passing_count = sum(1 for r in all_results if r.passed)
    display = [r for r in all_results if r.passed] if pass_only else all_results
    if top_n:
        display = display[:top_n]

    def _row(r):
        return {
            "ticker": r.ticker,
            "score": r.score,
            "passed": r.passed,
            "filters": r.filters,
            "metrics": r.metrics,
            "blockers": r.blockers,
            "advisory": r.advisory,
        }

    return {
        "total_screened": len(symbols),
        "passing_count": passing_count,
        "pass_only": pass_only,
        "screener_mode": FIRM_CONFIG.screener_mode,
        "universe": universe_meta,
        "watchlist": {
            "count": meta["count"],
            "static_seed_count": meta["static_seed_count"],
            "user_extra_count": meta["sources"]["user_extra"]["count"],
            "expansion": meta["expansion"],
        },
        "candidates": [_row(r) for r in display],
    }


@app.post("/api/firm/queue-screen")
def firm_queue_screen(
    req: QueueScreenRequest | None = Body(default=None),  # type: ignore[call-arg]
    top_n: int | None = None,
):
    """Screen watchlist and queue top finalists for TradingAgents analysis."""
    from firm.ops.screen_queue import DEFAULT_ANALYSTS, queue_screener_finalists
    from tradingagents.default_config import DEFAULT_CONFIG

    body = req or QueueScreenRequest()
    analysts = body.analysts
    if analysts is not None and not analysts:
        raise HTTPException(400, "select at least one analyst")
    invalid = [a for a in (analysts or []) if a not in ANALYST_AGENTS]
    if invalid:
        raise HTTPException(400, f"unknown analysts: {invalid}")

    from firm.config import check_llm_budget

    budget = check_llm_budget()
    if not budget.get("allowed", True):
        raise HTTPException(429, f"LLM daily cost cap reached ({budget.get('reason')})")

    _validate_openai_compatible_backend_urls(_request_llm_routes(body, DEFAULT_CONFIG))
    try:
        routes, model_resolution, verify_notes = _verify_and_apply_models(body, DEFAULT_CONFIG)
    except Exception as exc:
        # LLM verify is best-effort; proceed with requested routes on failure
        logger.warning("LLM verify failed, proceeding with defaults: %s", exc)
        from webapp.llm_route_prep import request_llm_routes
        routes = request_llm_routes(body, DEFAULT_CONFIG)
        model_resolution = {}
        verify_notes = [f"verify skipped: {exc}"]
    warning, requires_override = _openrouter_free_guardrail(
        analysts or DEFAULT_ANALYSTS,
        routes,
    )
    if warning and requires_override and not body.openrouter_free_override:
        raise HTTPException(400, warning)
    quick_model = routes["quick"].get("model") or body.quick_model
    deep_model = routes["deep"].get("model") or body.deep_model
    quick_openrouter_free = (
        (routes["quick"].get("provider") or "").lower() == "openrouter"
        and _is_openrouter_free_model(quick_model)
    )
    run_params = {
        "provider": body.provider,
        "backend_url": body.backend_url,
        "quick_provider": body.quick_provider,
        "quick_backend_url": body.quick_backend_url,
        "deep_provider": body.deep_provider,
        "deep_backend_url": body.deep_backend_url,
        "deep_model": deep_model,
        "quick_model": quick_model,
        "model_resolution": model_resolution,
        "llm_routes": routes,
        "route_summary": _format_route_summary(routes),
        "model_preset": body.model_preset,
        "max_debate_rounds": body.max_debate_rounds,
        "max_risk_rounds": body.max_risk_rounds,
        "max_recur_limit": body.max_recur_limit,
        "max_context_tokens": body.max_context_tokens,
        "openrouter_free_quick": quick_openrouter_free,
        "openrouter_free_warning": warning,
    }

    try:
        result = queue_screener_finalists(
            manager,
            top_n=body.top_n if body.top_n is not None else top_n,
            analysts=analysts,
            notify_discord=True,
            source="manual_screen",
            run_params=run_params,
        )
    except RuntimeError as exc:
        raise HTTPException(503, str(exc)) from exc
    if warning:
        result["warning"] = warning
    if verify_notes:
        result["verify_notes"] = verify_notes
    return result


@app.get("/api/firm/positions")
def firm_positions():
    from firm.portfolio.sync import sync_positions

    return {"positions": sync_positions()}


@app.get("/api/firm/signals")
def firm_signals(limit: int = 50):
    from firm.storage.db import FirmDB

    return {"signals": FirmDB().list_fused_signals(limit=limit)}


@app.get("/api/firm/killswitch")
def firm_killswitch():
    from firm.ops.killswitch import KillSwitch

    return KillSwitch().status()


@app.get("/api/firm/scheduler")
def firm_scheduler_state():
    from firm.service import scheduler_state

    return scheduler_state()


@app.post("/api/firm/scheduler/start")
def firm_scheduler_start():
    from firm.service import start_scheduler_service

    started = start_scheduler_service()
    return {"started": started}


@app.post("/api/firm/scheduler/stop")
def firm_scheduler_stop():
    from firm.service import stop_scheduler_service

    stopped = stop_scheduler_service()
    return {"stopped": stopped}


@app.get("/api/firm/lessons")
def firm_lessons():
    from firm.storage.db import FirmDB

    db = FirmDB()
    return {"lessons": db.list_lessons(limit=50)}


@app.get("/api/firm/ablation")
def firm_ablation():
    from firm.storage.db import FirmDB

    db = FirmDB()
    snapshots = db.list_ablation_snapshots(days=30)
    return {"snapshots": snapshots[:20], "count": len(snapshots)}


@app.get("/api/firm/executions")
def firm_executions(limit: int = 50):
    from firm.storage.db import FirmDB

    return {"executions": FirmDB().list_executions(limit=limit)}


@app.get("/api/firm/killswitch/events")
def firm_killswitch_events(limit: int = 50):
    from firm.storage.db import FirmDB

    with FirmDB()._conn() as conn:
        rows = conn.execute(
            "SELECT * FROM kill_switch_events ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return {"events": [dict(r) for r in rows]}


@app.get("/api/firm/llm-cost")
def firm_llm_cost(day: str | None = None):
    from datetime import date

    from firm.config import FIRM_CONFIG
    from firm.storage.db import FirmDB

    db = FirmDB()
    target_day = day or date.today().isoformat()
    calls = db.list_llm_calls(day=target_day, limit=500)
    today_total = sum(float(c.get("cost_usd", 0) or 0) for c in calls)
    cap_daily = float(FIRM_CONFIG.llm_cost_cap_daily)
    return {
        "calls": calls[:50],
        "total_calls": len(calls),
        "total_cost_usd": round(today_total, 4),
        "cap_daily": cap_daily,
        "under_cap": today_total < cap_daily,
    }


@app.get("/api/firm/db-stats")
def firm_db_stats():
    from firm.storage.db import FirmDB

    db = FirmDB()
    with db._conn() as conn:
        tables = ["fused_signals", "executions", "positions", "kill_switch_events", "lessons", "llm_call_log", "ablation_snapshots"]
        stats = {}
        for t in tables:
            try:
                row = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()
                stats[t] = int(row[0]) if row is not None else 0
            except Exception:
                stats[t] = 0
    return {"tables": stats}


@app.post("/api/firm/execute/{run_id}")
def firm_execute(run_id: str):
    run = manager.get_run(run_id)
    if run is None:
        raise HTTPException(404, "run not found")
    if run.get("status") != "completed":
        raise HTTPException(400, "run must be completed before execution")
    from firm.service import execute_fused_run

    return execute_fused_run(run)


@app.post("/api/firm/sync")
def firm_sync():
    from firm.portfolio.sync import sync_positions

    return {"positions": sync_positions()}


class FirmBacktestRequest(BaseModel):
    start_date: str
    end_date: str
    tickers: list[str] | None = None
    mode: str = "compare"
    llm_proxy: str = "momentum"
    frequency: str = "weekly"
    screener_mode: str | None = None


@app.post("/api/firm/backtest")
def firm_backtest(body: FirmBacktestRequest):
    from firm.backtest.hybrid_backtest import run_hybrid_backtest

    try:
        return run_hybrid_backtest(
            body.start_date,
            body.end_date,
            tickers=body.tickers,
            mode=body.mode,  # type: ignore[arg-type]
            llm_proxy=body.llm_proxy,  # type: ignore[arg-type]
            frequency=body.frequency,
            screener_mode=body.screener_mode,
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    except Exception as exc:
        logger.exception("backtest failed")
        raise HTTPException(500, f"backtest failed: {exc}") from exc


@app.post("/api/firm/review")
def firm_review():
    from firm.learning.reviewer import run_regime_review

    return run_regime_review(notify=False)


_ROOT = Path(__file__).resolve().parent.parent
_PIPELINE_STAGES = frozenset({
    "discovery",
    "analysis",
    "fusion",
    "execution",
    "monitoring",
    "reflection",
    "planning",
})
_DOC_FILES: dict[str, tuple[Path, str]] = {
    "MODELS.md": (_DOCS / "MODELS.md", "Model Routing & Provider Guide"),
    "DOCKER.md": (_DOCS / "DOCKER.md", "Docker & Local Container Guide"),
    "OPERATIONS.md": (_ROOT / "01_Docs" / "OPERATIONS.md", "Firm Operations Runbook"),
    "PRODUCTION-READINESS.md": (_ROOT / "01_Docs" / "PRODUCTION-READINESS.md", "Production Readiness Report"),
    "Production-Status.md": (_ROOT / "01_Docs" / "Production-Status.md", "Production Milestones & Status"),
    "HUMAN_TEST_GUIDE.md": (_ROOT / "HUMAN_TEST_GUIDE.md", "Human Verification & Test Guide"),
    "DEPLOYMENT.md": (_ROOT / "DEPLOYMENT.md", "Deployment Architecture"),
    "ASSUMPTIONS.md": (_ROOT / "firm" / "backtest" / "ASSUMPTIONS.md", "Hybrid Backtest Assumptions"),
}


def _render_doc_html(doc_name: str, title: str, md_text: str) -> str:
    escaped_md = html.escape(md_text)
    md_json = json.dumps(md_text)
    doc_tabs = "".join(
        f'<a href="/docs/{name}" class="doc-pill{" active" if name == doc_name else ""}">{html.escape(label)}</a>'
        for name, (p, label) in _DOC_FILES.items()
        if p.is_file()
    )
    return f"""<!DOCTYPE html>
<html lang="en" style="background:#06090e">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(title)} — TradingAgents</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&display=swap">
  <link rel="stylesheet" href="/static/style.css">
  <script src="https://cdn.jsdelivr.net/npm/marked@12/marked.min.js"></script>
</head>
<body>
  <a href="#doc-content" class="skip-link">Skip to document</a>
  <header class="site-header" role="banner">
    <div class="header-inner">
      <a href="/" class="brand" aria-label="TradingAgents Home">
        <span class="brand-mark logo">TA</span>
        <div class="brand-text">
          <span class="brand-title">TradingAgents</span>
          <span class="brand-subtitle subtitle">Autonomous Trading Firm</span>
        </div>
      </a>
      <nav class="nav top-nav" aria-label="Main navigation">
        <a href="/" class="nav-link">Research</a>
        <a href="/firm" class="nav-link">Firm Dashboard</a>
        <a href="/pipeline" class="nav-link">Pipeline</a>
        <a href="/docs/MODELS.md" class="nav-link active" aria-current="page">Docs</a>
      </nav>
      <div class="header-actions header-right">
        <a href="/docs/{html.escape(doc_name)}?raw=1" class="badge" title="Download or view raw Markdown">Raw .md</a>
        <span class="status-indicator"><span class="status-dot ok"></span><span>Docs</span></span>
      </div>
    </div>
  </header>

  <div class="doc-shell">
    <div class="doc-header-bar">
      <div>
        <h1 class="page-heading">{html.escape(title)}</h1>
        <p class="page-sub">Reference documentation &middot; <code>{html.escape(doc_name)}</code></p>
      </div>
      <div class="doc-actions">
        <a href="/" class="inline-btn">Open Research</a>
        <a href="/pipeline" class="inline-btn primary">Open Pipeline</a>
      </div>
    </div>
    <nav class="doc-pills" aria-label="Documentation pages">{doc_tabs}</nav>
    <article id="doc-content" class="panel doc-article report"><pre>{escaped_md}</pre></article>
  </div>

  <script>
    (function () {{
      const raw = {md_json};
      const el = document.getElementById("doc-content");
      if (window.marked && el) {{
        const parsed = new DOMParser().parseFromString(window.marked.parse(raw), "text/html");
        parsed.querySelectorAll("script, style, iframe, object, embed, form").forEach((n) => n.remove());
        parsed.querySelectorAll("*").forEach((n) => {{
          for (const attr of Array.from(n.attributes)) {{
            const k = attr.name.toLowerCase();
            const v = attr.value.trim().toLowerCase();
            if (k.startsWith("on") || k === "srcdoc" || ((k === "href" || k === "src") && v.startsWith("javascript:"))) {{
              n.removeAttribute(attr.name);
            }}
          }}
        }});
        el.innerHTML = parsed.body.innerHTML;
        el.querySelectorAll("a[href]").forEach((a) => {{
          const h = a.getAttribute("href") || "";
          const base = h.split("/").pop();
          if (base && base.endsWith(".md") && !h.startsWith("http") && !h.startsWith("/docs/")) {{
            a.setAttribute("href", "/docs/" + base);
          }}
        }});
      }}
    }})();
  </script>
</body>
</html>"""


# Static frontend & clean SPA/pipeline routes (mounted last so /api keeps priority)
@app.get("/docs")
def serve_docs_index(request: Request, raw: bool = False):
    return serve_doc("MODELS.md", request=request, raw=raw)


@app.get("/docs/{doc_name}")
def serve_doc(doc_name: str, request: Request, raw: bool = False):
    """Serve documentation as themed HTML in browsers, or raw markdown with ?raw=1."""
    entry = _DOC_FILES.get(doc_name)
    if entry is None:
        raise HTTPException(404, "document not found")
    path, title = entry
    if not path.is_file():
        raise HTTPException(404, "document not found")
    accept = (request.headers.get("accept") or "").lower()
    wants_raw = raw or ("text/markdown" in accept and "text/html" not in accept)
    if wants_raw:
        return FileResponse(path, media_type="text/markdown; charset=utf-8")
    md_text = path.read_text(encoding="utf-8", errors="replace")
    return HTMLResponse(_render_doc_html(doc_name, title, md_text))


@app.get("/")
@app.get("/research")
@app.get("/firm")
@app.get("/firm/")
def index():
    return FileResponse(_STATIC / "index.html")


@app.get("/pipeline")
@app.get("/pipeline/")
@app.get("/pipeline.html")
def serve_pipeline_overview():
    path = _STATIC / "pipeline.html"
    if not path.is_file():
        raise HTTPException(404, "pipeline overview not found")
    return FileResponse(path)


@app.get("/pipeline/{stage_name}")
def serve_pipeline_stage(stage_name: str):
    slug = stage_name[:-5] if stage_name.endswith(".html") else stage_name
    if slug not in _PIPELINE_STAGES:
        raise HTTPException(404, "pipeline stage not found")
    path = _STATIC / "pipeline" / f"{slug}.html"
    if not path.is_file():
        raise HTTPException(404, "pipeline stage not found")
    return FileResponse(path)


app.mount("/static", StaticFiles(directory=_STATIC), name="static")
