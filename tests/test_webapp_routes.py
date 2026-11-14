"""Tests for unified webapp routes, docs viewer, pipeline pages, and firm review API."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient


@pytest.mark.unit
def test_spa_and_pipeline_routes():
    from webapp.server import app

    client = TestClient(app)

    for route in ("/", "/research", "/firm", "/firm/"):
        resp = client.get(route)
        assert resp.status_code == 200, route
        assert "TradingAgents" in resp.text
        assert 'href="/pipeline"' in resp.text
        assert 'href="/docs/MODELS.md"' in resp.text

    overview = client.get("/pipeline")
    assert overview.status_code == 200
    assert "Autonomous Trade Pipeline" in overview.text
    assert 'href="/firm"' in overview.text

    stages = (
        "discovery",
        "analysis",
        "fusion",
        "execution",
        "monitoring",
        "reflection",
        "planning",
    )
    for stage in stages:
        clean = client.get(f"/pipeline/{stage}")
        assert clean.status_code == 200, stage
        assert f"const moduleId = '{stage}';" in clean.text
        assert "{{" not in clean.text
        non_json = "\n".join(
            line for line in clean.text.splitlines() if "const defaultSettings =" not in line
        )
        assert "}}" not in non_json

        dot_html = client.get(f"/pipeline/{stage}.html")
        assert dot_html.status_code == 200, f"{stage}.html"

    missing = client.get("/pipeline/nonexistent")
    assert missing.status_code == 404


@pytest.mark.unit
def test_docs_viewer_html_and_raw():
    from webapp.server import app

    client = TestClient(app)

    html_resp = client.get("/docs/MODELS.md", headers={"Accept": "text/html"})
    assert html_resp.status_code == 200
    assert "text/html" in html_resp.headers["content-type"]
    assert "Model Routing &amp; Provider Guide" in html_resp.text
    assert 'href="/docs/MODELS.md?raw=1"' in html_resp.text

    idx_resp = client.get("/docs", headers={"Accept": "text/html"})
    assert idx_resp.status_code == 200
    assert "text/html" in idx_resp.headers["content-type"]

    raw_resp = client.get("/docs/MODELS.md?raw=1")
    assert raw_resp.status_code == 200
    assert "text/markdown" in raw_resp.headers["content-type"]
    assert "# LLM model guide" in raw_resp.text

    bad_doc = client.get("/docs/DOES_NOT_EXIST.md")
    assert bad_doc.status_code == 404


@pytest.mark.unit
def test_firm_config_and_review_endpoints(tmp_path, monkeypatch):
    from firm.config import reload_firm_config
    from firm.universe.regime import RegimeState
    from webapp.server import app

    with monkeypatch.context() as m:
        m.setenv("FIRM_DATA_DIR", str(tmp_path))
        reload_firm_config()

        m.setattr(
            "firm.learning.reviewer.detect_regime",
            lambda: RegimeState(
                label="choppy",
                multiplier=0.5,
                spy_close=500.0,
                sma20=501.0,
                detail="SPY near 20-SMA",
            ),
        )
        m.setattr("firm.learning.reviewer.scan_all_positions", lambda: [])

        client = TestClient(app)
        cfg = client.get("/api/firm/config")
        assert cfg.status_code == 200
        cfg_body = cfg.json()
        for key in (
            "trading_mode",
            "min_paper_days",
            "paper_trading_days",
            "require_positive_ablation",
            "ablation_positive",
            "can_execute",
        ):
            assert key in cfg_body

        rev = client.post("/api/firm/review")
        assert rev.status_code == 200
        rev_body = rev.json()
        assert rev_body["regime"] == "choppy"
        assert rev_body["lessons_injected"] >= 1
        assert isinstance(rev_body["lessons"], list) and len(rev_body["lessons"]) >= 1

        lessons = client.get("/api/firm/lessons")
        assert lessons.status_code == 200
        assert any("SPY is near 20-SMA" in row["content"] for row in lessons.json()["lessons"])
    reload_firm_config()


@pytest.mark.unit
def test_security_headers_aeo_routes_and_llm_budget_gate(tmp_path, monkeypatch):
    from datetime import date

    from firm.config import reload_firm_config
    from firm.storage.db import FirmDB
    from webapp.server import app

    with monkeypatch.context() as m:
        m.setenv("FIRM_DATA_DIR", str(tmp_path))
        m.setenv("FIRM_LLM_COST_CAP_DAILY", "1.00")
        reload_firm_config()

        client = TestClient(app)
        health_resp = client.get("/api/health")
        assert health_resp.status_code == 200
        assert health_resp.headers.get("x-content-type-options") == "nosniff"
        assert health_resp.headers.get("x-frame-options") == "SAMEORIGIN"

        robots = client.get("/robots.txt")
        assert robots.status_code == 200
        assert "Disallow: /api/" in robots.text

        llms = client.get("/llms.txt")
        assert llms.status_code == 200
        assert "TradingAgents" in llms.text

        db = FirmDB(db_path=tmp_path / "firm.db")
        db.save_llm_call(
            {
                "date": date.today().isoformat(),
                "model": "qwen/qwen3.8-27b",
                "tokens_in": 6000,
                "tokens_out": 1200,
                "cost_usd": 1.25,
                "run_id": "cap-test",
            }
        )

        cost_resp = client.get("/api/firm/llm-cost")
        assert cost_resp.status_code == 200
        cost_body = cost_resp.json()
        assert cost_body["cap_daily"] == 1.0
        assert cost_body["under_cap"] is False
        assert cost_body["total_calls"] == 1

        blocked_analyze = client.post(
            "/api/analyze",
            json={
                "ticker": "AAPL",
                "trade_date": "2026-11-12",
                "analysts": ["market"],
                "market_date_override": True,
            },
        )
        assert blocked_analyze.status_code == 429
        assert "LLM daily cost cap reached" in blocked_analyze.json()["detail"]
    reload_firm_config()


@pytest.mark.unit
def test_provider_picker_and_save_api(monkeypatch, tmp_path):
    from unittest import mock

    from webapp.server import app, manager

    # Keep the test away from the developer's real .env: both save endpoints
    # resolve their target through TRADINGAGENTS_ENV_FILE.
    env_file = tmp_path / ".env"
    monkeypatch.setenv("TRADINGAGENTS_ENV_FILE", str(env_file))

    client = TestClient(app)

    # 1. Test GET /api/providers
    resp = client.get("/api/providers")
    assert resp.status_code == 200
    providers = resp.json().get("providers", [])
    provider_ids = [p["id"] for p in providers]
    assert "groq" in provider_ids
    assert "openrouter" in provider_ids
    assert "openai" in provider_ids

    # 2. Test POST /api/llm-provider/save-key
    save_resp = client.post(
        "/api/llm-provider/save-key",
        json={"provider": "groq", "api_key": "gsk_test12345"},
    )
    assert save_resp.status_code == 200
    import os
    assert os.environ.get("GROQ_API_KEY") == "gsk_test12345"
    assert env_file.exists()
    assert "gsk_test12345" in env_file.read_text(encoding="utf-8")

    # 3. Test POST /api/llm-provider/save-defaults
    defaults_resp = client.post(
        "/api/llm-provider/save-defaults",
        json={
            "provider": "groq",
            "deep_model": "llama-3.3-70b-versatile",
            "quick_model": "llama-3.1-8b-instant",
            "backend_url": "https://api.groq.com/openai/v1",
        },
    )
    assert defaults_resp.status_code == 200
    assert os.environ.get("TRADINGAGENTS_LLM_PROVIDER") == "groq"
    assert os.environ.get("TRADINGAGENTS_DEEP_THINK_LLM") == "llama-3.3-70b-versatile"

    # 4. Test analyze with skip_verify=True
    with mock.patch.object(manager, "start_run", return_value={"id": "run-skip-123", "status": "queued"}):
        analyze_resp = client.post(
            "/api/analyze",
            json={
                "ticker": "NVDA",
                "trade_date": "2026-11-12",
                "analysts": ["market"],
                "provider": "groq",
                "deep_model": "custom/my-new-model",
                "quick_model": "custom/my-new-model",
                "skip_verify": True,
                "market_date_override": True,
            },
        )
        assert analyze_resp.status_code == 200
        assert analyze_resp.json()["run_id"] == "run-skip-123"
