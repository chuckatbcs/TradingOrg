# LLM Route Benchmark & Throttle Design — 2026-11-14

Scope: every provider/model the webapp can reach, measured live from this host.
Method: forced tool-call smoke test (`tool_choice: "required"`, `max_tokens: 512`),
a sustained analyst-style generation (`max_tokens: 1024`), and a 3× reliability
re-run. Raw data: `bench_results.json`, `bench_sustain.json`, `bench_reliability.json`.

## 1. Provider / credential validity

| Provider | Key env | State | Evidence |
|---|---|---|---|
| **OmniRoute** (`openai_compatible`) | `OPENAI_COMPATIBLE_API_KEY` | ✅ working | 9,768 models listed, chat + tools OK |
| Groq | `GROQ_API_KEY` | ✅ working | 3/3 models, 0.31–0.59 s |
| OpenRouter | `OPENROUTER_API_KEY` | ❌ placeholder (13 chars) | HTTP 401 Missing Authentication |
| OpenAI | `OPENAI_API_KEY` | ❌ placeholder (13 chars) | HTTP 401 Incorrect API key |
| NVIDIA | `NVIDIA_API_KEY` | ⚠️ key present, route 404 | model id / endpoint mismatch |
| Anthropic, Google, Mistral, DeepSeek, xAI, DashScope, Zhipu, Minimax, Moonshot, Perplexity, Cohere, Fireworks | various | ❌ placeholders | not usable |

**Only OmniRoute and Groq are real.** Everything else in the picker is decoration
until a key is supplied.

## 2. OmniRoute route matrix

### 2a. Tool smoke (single forced tool call)

| Route | Result | Latency | Tokens | Resolved to |
|---|---|---|---|---|
| `pool/decision-free` | ✅ | 2.47 s | 185 | openai/gpt-oss-20b |
| `pool/fast-free` | ✅ | 2.47 s | 233 | openai/gpt-oss-20b |
| `free/gpt-oss:free` | ✅ | 2.70 s | 168 | openai/gpt-oss-20b |
| `free/gemma:free` | ✅ | 3.87 s | 127 | tinfoil/gemma4-31b |
| `free/beam:free` | ✅ | 3.73 s | 139 | reflection/beam-free |
| `free/code:free` | ✅ | 4.14 s | 146 | cohere/north-mini-code:free |
| `free/coding:free` | ✅ | 4.71 s | 314 | nemotron-3-ultra-550b-a55b:free |
| `free/moa:free` | ✅ | 3.19 s | 599 | agnes-2.5-flash |
| `free/reason:free` | ✅ | 6.06 s | 472 | nemotron-3-nano-omni-30b-a3b-reasoning:free |
| `free/gemini:free` | ✅ | 8.35 s | 169 | gemini-3.1-flash-lite |
| `free/nemotron:free` | ✅ | 8.78 s | 481 | nemotron-3-nano-omni-30b-a3b-reasoning:free |
| `pool/reasoning-free` | ✅ | 8.94 s | 328 | nemotron-3-ultra-550b-a55b:free |
| `pool/coding-free` | ✅ | 9.67 s | 313 | nemotron-3-ultra-550b-a55b:free |
| `auto/best-fast` | ✅ | 3.00 s | 192 | openai/gpt-oss-20b |
| `auto/best-reasoning` | ❌ | 12.37 s | — | **HTTP 400 → `firecrawl/news`** (search provider) |
| `auto/best-chat` | ❌ | 11.29 s | — | **HTTP 400 → `firecrawl/web`** (search provider) |
| `free/qwen-3.8:free` | ❌ | 77.06 s | — | timeout |
| `free/deepseek:free` | ❌ | 2.68 s | — | HTTP 403 auth |
| `free/glm:free` | ❌ | 2.10 s | — | HTTP 503 all targets skipped |
| `judge/free` | ❌ | 2.62 s | — | HTTP 429 all targets skipped |

### 2b. Sustained generation (analyst prompt, `max_tokens: 1024`)

| Route | Latency | Completion tokens | Throughput | Resolved to |
|---|---|---|---|---|
| `free/gpt-oss:free` | **1.02 s** | 335 | **328.6 tok/s** | openai/gpt-oss-20b |
| `free/moa:free` | 4.26 s | 483 | 113.4 tok/s | agnes-2.5-flash |
| `pool/fast-free` | 3.74 s | 250 | 66.9 tok/s | gpt-5.4-mini |
| `free/gemini:free` | 6.20 s | 348 | 56.2 tok/s | gemini-3.1-flash-lite |
| `pool/reasoning-free` | 9.99 s | 487 | 48.7 tok/s | nemotron-3-ultra-550b-a55b:free |
| Groq `openai/gpt-oss-120b` | 0.62 s | 152 | 243.9 tok/s | — |
| Groq `openai/gpt-oss-20b` | 0.63 s | 188 | 296.5 tok/s | — |

### 2c. Reliability (3 consecutive runs)

| Route | Success | Latencies |
|---|---|---|
| `free/gpt-oss:free` | **3/3** | 0.47 / 1.09 / 0.82 s |
| `pool/fast-free` | **3/3** | 1.25 / 0.95 / 1.14 s |
| `pool/decision-free` | **3/3** | 0.95 / 0.93 / 1.10 s |
| `free/moa:free` | **3/3** | 1.78 / 1.83 / 2.23 s |
| `free/gemini:free` | 3/3 | 2.67 / 10.08 / 12.78 s |
| `pool/reasoning-free` | **0/3** | HTTP 429 ×3 (pool exhausted) |

## 3. Why the "custom models" looked broken

1. **The UI overwrote the endpoint.** `PROVIDER_DEFAULTS.openai_compatible.backend_url`
   was the hardcoded LM Studio URL (`localhost:1234`), so selecting the custom
   provider probed LM Studio instead of OmniRoute. The server's configured
   `backend_url` now wins. *(fixed in `webapp/static/app.js`)*
2. **`auto/best-reasoning` / `auto/best-chat` are misrouted inside OmniRoute** —
   they resolve to `firecrawl/news` and `firecrawl/web`, which are search
   providers and reject chat completions with HTTP 400.
3. **`pool/reasoning-free` was exhausted** (429/503) during the test window and
   took 63 s on one earlier call. It is not a safe default.

## 4. Active configuration

```
TRADINGAGENTS_LLM_PROVIDER=openai_compatible
TRADINGAGENTS_LLM_BACKEND_URL=http://127.0.0.1:20128/v1
TRADINGAGENTS_CUSTOM_PROVIDER_NAME=OmniRoute
TRADINGAGENTS_DEEP_THINK_LLM=pool/decision-free     # 3/3, ~1 s
TRADINGAGENTS_QUICK_THINK_LLM=free/gpt-oss:free     # 3/3, ~0.8 s, 328 tok/s
```

Fallbacks if a route degrades: `pool/fast-free`, `free/moa:free`,
`free/gemini:free`. Use `pool/reasoning-free` only when its pool has recovered —
it is the strongest model but currently unreliable.

## 5. Client-side throttle (`webapp/llm_throttle.py`)

OmniRoute already routes and retries upstream, but one run fires many model
calls in a short window, which is what trips per-provider RPM/TPM ceilings
(Groq free tier = 1,000 output tokens/min). The throttle puts a local guard on
every outbound LLM HTTP request:

- **max 2 concurrent** requests per provider host
- **min 1.0 s** between request starts per host
- per-host overrides, e.g. `..._INFLIGHT_LOCALHOST=3`, `..._INTERVAL_LOCALHOST=0.5`
  (OmniRoute gets more headroom; `api.groq.com` is pinned to 1 × 2 s)
- fails **open** after 180 s so a stuck limiter can never hang a run

Implementation: `install()` wraps the client factory and injects a throttling
`httpx` transport, so every LangChain path (`invoke`, `stream`, `bind_tools`,
`with_structured_output`) is covered. Nothing under `tradingagents/` is edited.

Verified: 4 concurrent Groq calls with a 1 s interval completed in 3.20 s
(baseline without the guard: ~0.6 s and 2 of 4 rejected with 429).

Expose status: `GET /api/llm-throttle`.

## 6. Verification

- `POST /api/llm-verify` → `ok: true` for both routes via OmniRoute.
- Live `POST /api/analyze` AAPL / market → **completed in ~140 s**, decision
  `Hold`, all 7 agents completed.
- 93 tests pass (`tests/test_firm*.py`, `test_webapp_routes.py`,
  `test_llm_verify*.py`, `test_analyze_model_verify.py`, `test_model_resolution.py`).
