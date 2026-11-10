# Preflight Inventory — TradingOrg

Total files: 303

## Files by extension
- .py: 258
- .png: 10
- .md: 7
- .yml: 7
- .txt: 7
- noext: 6
- .example: 3
- .ps1: 3
- .toml: 1
- .svg: 1

## Instruction / governance files
- .env.example
- .env.firm.example
- .venv\Lib\site-packages\anthropic\lib\google_cloud\README.md
- .venv\Lib\site-packages\langchain_experimental\cpal\README.md
- .venv\Lib\site-packages\langsmith\cli\README.md
- .venv\Lib\site-packages\langsmith\sandbox\README.md
- .venv\Lib\site-packages\openai\_vendor\httpx_aiohttp\README.md
- .venv\Lib\site-packages\openai\lib\live\README.md
- .venv\Lib\site-packages\openai\lib\responses_websocket\README.md
- .venv\Lib\site-packages\playhouse\README.md
- CHANGELOG.md
- README.md

## Manifests
- .venv\Lib\site-packages\pandas\pyproject.toml
- Dockerfile
- docker-compose.yml
- pyproject.toml

## Detected archetypes
- [AGENTIC_AI]
- [TRANSACTIONAL_FINTECH]
- [CLI_SDK_LIB]
- [WEB_SAAS]
- [DATA_MEDIA_PIPELINE]

## Anti-stub / anti-slop hotspots
- cli\announcements.py:1 — empty pass block — import getpass
- cli\updates.py:103 — empty pass block — pass
- cli\updates.py:109 — empty pass block — pass
- cli\updates.py:114 — empty pass block — pass
- firm\config.py:29 — empty pass block — pass
- tests\test_alpha_vantage_hardening.py:16 — empty pass block — pass
- tests\test_cache_writes.py:113 — empty pass block — pass
- tests\test_cache_writes.py:128 — empty pass block — pass
- tests\test_checkpoint_lifecycle.py:100 — empty pass block — pass
- tests\test_checkpoint_lifecycle.py:131 — empty pass block — pass
- tests\test_cli_memory_log.py:76 — empty pass block — pass
- tests\test_cli_memory_log.py:85 — empty pass block — pass
- tests\test_cli_memory_log.py:113 — empty pass block — pass
- tests\test_cli_no_console.py:31 — empty pass block — pass
- tests\test_date_boundaries.py:21 — empty pass block — pass
- tests\test_graph_end_to_end.py:68 — NotImplementedError — raise NotImplementedError
- tests\test_llm_verify.py:13 — empty pass block — pass
- tests\test_memory_log.py:736 — NotImplementedError — llm.with_structured_output.side_effect = NotImplementedError("provider unsupported")
- tests\test_portfolio_context.py:178 — NotImplementedError — raise NotImplementedError  # force the free-text path
- tests\test_post_screen.py:276 — NotImplementedError — raise NotImplementedError
- tests\test_prompt_integrity.py:69 — NotImplementedError — raise NotImplementedError
- tests\test_rating_integrity.py:196 — NotImplementedError — raise NotImplementedError  # force the free-text path
- tests\test_rating_integrity.py:129 — empty pass block — pass
- tests\test_rating_integrity.py:141 — empty pass block — pass
- tests\test_rating_integrity.py:144 — empty pass block — pass
- tests\test_structured_agents.py:209 — NotImplementedError — llm.with_structured_output.side_effect = NotImplementedError("provider unsupported")
- tests\test_structured_agents.py:281 — NotImplementedError — llm.with_structured_output.side_effect = NotImplementedError("provider unsupported")
- tests\test_structured_agents.py:397 — NotImplementedError — llm.with_structured_output.side_effect = NotImplementedError("provider unsupported")
- tests\test_yahoo_rate_limit.py:149 — empty pass block — pass
- tests\test_yahoo_snapshot.py:112 — empty pass block — pass
- tests\test_yfinance_stale_ohlcv_guard.py:74 — empty pass block — pass
- tradingagents\backtest.py:179 — TODO placeholder — todo = [cell for cell in cells if cell not in done]
- tradingagents\backtest.py:180 — TODO placeholder — result.skipped = len(cells) - len(todo)
- tradingagents\backtest.py:181 — TODO placeholder — for index, (ticker, date) in enumerate(todo, 1):
- tradingagents\backtest.py:183 — TODO placeholder — progress(index, len(todo), ticker, date)
- tradingagents\agents\post_screen.py:116 — empty pass block — pass
- tradingagents\agents\structured.py:50 — NotImplementedError — except (NotImplementedError, AttributeError) as exc:
- tradingagents\graph\checkpointer.py:97 — empty pass block — pass
- tradingagents\llm_clients\base_client.py:57 — empty pass block — pass
- tradingagents\llm_clients\base_client.py:62 — empty pass block — pass
- tradingagents\llm_clients\chatgpt_auth.py:302 — empty pass block — pass
- tradingagents\llm_clients\openai_client.py:45 — NotImplementedError — raise NotImplementedError(
- tradingagents\dataflows\vendors\polymarket.py:65 — empty pass block — pass
- tradingagents\dataflows\vendors\alpha_vantage\common.py:25 — empty pass block — pass
- tradingagents\dataflows\vendors\alpha_vantage\common.py:67 — empty pass block — pass
- firm\backtest\hybrid_backtest.py:237 — empty pass block — and llm_pass
- firm\backtest\hybrid_backtest.py:252 — empty pass block — return quant_pass
- firm\backtest\hybrid_backtest.py:254 — empty pass block — return llm_pass
- firm\backtest\hybrid_backtest.py:255 — empty pass block — return fused_pass
- firm\ops\screen_queue.py:15 — empty pass block — pass
- firm\universe\watchlist.py:141 — empty pass block — pass
- docs\superpowers\plans\2026-07-24-dynamic-model-picker.md:1009 — TODO placeholder — - No TBD/TODO left in task steps.
- docs\superpowers\plans\2026-07-24-dynamic-model-picker.md:477 — empty pass block — def raise_for_status(self): pass