"""Client-side LLM request throttling.

OmniRoute already routes, retries and load-balances upstream providers, but a
single multi-agent run fires many model calls in a short window.  That is what
trips per-provider RPM/TPM ceilings (Groq's free tier is 1,000 output
tokens/min, for example) and turns into the 429s that pause runs.

This module puts a *local* guard in front of every outbound LLM HTTP request:

* at most ``max_in_flight`` concurrent requests per provider host
* at least ``min_interval`` seconds between request starts per provider host

It is deliberately conservative — it slows a run down rather than letting it
fail.  Both limits are configurable per host through environment variables so
a tight free tier can be dialled in without touching code.

Installation is non-invasive: ``install()`` wraps the client factory and
injects a throttling ``httpx`` transport, so every LangChain call (including
``bind_tools`` / ``with_structured_output`` paths) is covered.  Nothing under
``tradingagents/`` is modified.
"""

from __future__ import annotations

import os
import threading
import time
from dataclasses import dataclass, field
from typing import Any
from urllib.parse import urlparse

DEFAULT_MAX_IN_FLIGHT = 2
DEFAULT_MIN_INTERVAL_SEC = 1.0
_WAIT_STEP_SEC = 0.25
_WAIT_TIMEOUT_SEC = 180.0


def _env_float(name: str, default: float) -> float:
    raw = os.environ.get(name)
    if not raw:
        return default
    try:
        return float(raw)
    except ValueError:
        return default


def _env_int(name: str, default: int) -> int:
    raw = os.environ.get(name)
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError:
        return default


def _overrides_for(host: str) -> tuple[int, float]:
    """Per-host limits: TRADINGAGENTS_LLM_THROTTLE_RPM_<HOST> / _MIN_INTERVAL_<HOST>."""
    suffix = host.upper().replace(".", "_").replace("-", "_")
    return (
        _env_int(f"TRADINGAGENTS_LLM_THROTTLE_INFLIGHT_{suffix}", 0) or None,
        _env_float(f"TRADINGAGENTS_LLM_THROTTLE_INTERVAL_{suffix}", 0.0) or None,
    )


@dataclass
class _Bucket:
    lock: threading.Lock = field(default_factory=threading.Lock)
    in_flight: int = 0
    last_start: float = 0.0


class LlmThrottle:
    """Per-host concurrency + start-interval limiter (sync and async)."""

    def __init__(self) -> None:
        self._buckets: dict[str, _Bucket] = {}
        self._lock = threading.Lock()
        self._async: dict[str, Any] = {}

    # -- configuration ---------------------------------------------------
    def _limits_for(self, url: str) -> tuple:
        host = urlparse(url).hostname or "default"
        inflight_override, interval_override = _overrides_for(host)
        return (
            inflight_override or _env_int("TRADINGAGENTS_LLM_THROTTLE_MAX_IN_FLIGHT", DEFAULT_MAX_IN_FLIGHT),
            interval_override or _env_float("TRADINGAGENTS_LLM_THROTTLE_MIN_INTERVAL_SEC", DEFAULT_MIN_INTERVAL_SEC),
        )

    def _bucket(self, host: str) -> _Bucket:
        with self._lock:
            bucket = self._buckets.get(host)
            if bucket is None:
                bucket = _Bucket()
                self._buckets[host] = bucket
            return bucket

    # -- sync ------------------------------------------------------------
    def acquire(self, url: str) -> None:
        host = urlparse(url).hostname or "default"
        max_in_flight, min_interval = self._limits_for(url)
        bucket = self._bucket(host)
        deadline = time.monotonic() + _WAIT_TIMEOUT_SEC
        while True:
            with bucket.lock:
                now = time.monotonic()
                wait = bucket.last_start + min_interval - now
                if bucket.in_flight < max_in_flight and wait <= 0:
                    bucket.in_flight += 1
                    bucket.last_start = now
                    return
                pause = max(0.0, min(wait, _WAIT_STEP_SEC))
            if time.monotonic() > deadline:
                # Fail open: a stuck limiter must never hang a run.
                return
            time.sleep(pause if pause > 0 else _WAIT_STEP_SEC)

    def release(self, url: str) -> None:
        host = urlparse(url).hostname or "default"
        bucket = self._bucket(host)
        with bucket.lock:
            bucket.in_flight = max(0, bucket.in_flight - 1)

    # -- async -----------------------------------------------------------
    async def acquire_async(self, url: str) -> None:
        import asyncio

        host = urlparse(url).hostname or "default"
        max_in_flight, min_interval = self._limits_for(url)
        with self._lock:
            sem = self._async.get(host)
            if sem is None:
                sem = asyncio.Semaphore(max_in_flight)
                self._async[host] = sem
        await sem.acquire()
        try:
            while True:
                bucket = self._bucket(host)
                with bucket.lock:
                    now = time.monotonic()
                    wait = bucket.last_start + min_interval - now
                    if wait <= 0:
                        bucket.last_start = now
                        return
                await asyncio.sleep(min(wait, _WAIT_STEP_SEC))
        except Exception:
            sem.release()
            raise

    async def release_async(self, url: str) -> None:
        import asyncio

        host = urlparse(url).hostname or "default"
        with self._lock:
            sem = self._async.get(host)
        if sem is not None:
            sem.release()


THROTTLE = LlmThrottle()


class ThrottledHTTPTransport:
    """Factory for httpx transports that pass through :data:`THROTTLE`."""

    @staticmethod
    def sync() -> Any:
        import httpx

        class _Transport(httpx.HTTPTransport):
            def handle_request(self, request):
                THROTTLE.acquire(str(request.url))
                try:
                    return super().handle_request(request)
                finally:
                    THROTTLE.release(str(request.url))

        return _Transport()

    @staticmethod
    def async_() -> Any:
        import httpx

        class _Transport(httpx.AsyncHTTPTransport):
            async def handle_async_request(self, request):
                await THROTTLE.acquire_async(str(request.url))
                try:
                    return await super().handle_async_request(request)
                finally:
                    await THROTTLE.release_async(str(request.url))

        return _Transport()


_CLIENTS: dict[str, Any] = {}


def _sync_client() -> Any:
    import httpx

    key = "sync"
    if key not in _CLIENTS:
        _CLIENTS[key] = httpx.Client(transport=ThrottledHTTPTransport.sync(), timeout=120.0)
    return _CLIENTS[key]


def _async_client() -> Any:
    import httpx

    key = "async"
    if key not in _CLIENTS:
        _CLIENTS[key] = httpx.AsyncClient(transport=ThrottledHTTPTransport.async_(), timeout=120.0)
    return _CLIENTS[key]


_THROTTLE_INSTALLED = False


def install() -> None:
    """Route every LLM client created by the app through the throttle.

    Patches the factory and the already-imported reference in the graph
    module; safe to call more than once.
    """
    global _THROTTLE_INSTALLED
    if _THROTTLE_INSTALLED:
        return

    try:
        import httpx  # noqa: F401
    except ImportError:
        return

    from tradingagents.llm_clients import factory as _factory

    original = _factory.create_llm_client

    def create_llm_client_throttled(provider, model, base_url=None, **kwargs):
        kwargs.setdefault("http_client", _sync_client())
        kwargs.setdefault("http_async_client", _async_client())
        return original(provider, model, base_url, **kwargs)

    _factory.create_llm_client = create_llm_client_throttled

    # trading_graph imported the symbol directly, so rebind it there too.
    try:
        from tradingagents.graph import trading_graph as _graph

        _graph.create_llm_client = create_llm_client_throttled
    except Exception:
        pass

    _THROTTLE_INSTALLED = True


def status() -> dict[str, Any]:
    """Snapshot for diagnostics."""
    return {
        "installed": _THROTTLE_INSTALLED,
        "hosts": sorted(THROTTLE._buckets.keys()),
        "max_in_flight": _env_int("TRADINGAGENTS_LLM_THROTTLE_MAX_IN_FLIGHT", DEFAULT_MAX_IN_FLIGHT),
        "min_interval_sec": _env_float("TRADINGAGENTS_LLM_THROTTLE_MIN_INTERVAL_SEC", DEFAULT_MIN_INTERVAL_SEC),
    }
