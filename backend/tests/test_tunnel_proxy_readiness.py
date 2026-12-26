"""Tests for Phase 14C.1C tunnel/proxy readiness, no-store headers, and prod docs lockdown."""

import pytest
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import create_app


def test_api_responses_include_cache_control_no_store() -> None:
    """API responses must default to Cache-Control: no-store to prevent proxy caching."""
    app = create_app()
    with TestClient(app) as client:
        res = client.get("/api/v1/health/live")
    assert res.status_code == 200
    assert res.headers.get("Cache-Control") == "no-store"


def test_production_disables_swagger_and_allows_vercel_cors(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Production mode disables /docs and /redoc and permits explicit Vercel HTTPS origin."""
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("DEBUG", "false")
    monkeypatch.setenv("JWT_SECRET_KEY", "x" * 40)
    monkeypatch.setenv("FRONTEND_ORIGIN", "https://tenderlens-ai.vercel.app")
    monkeypatch.setenv(
        "DATABASE_URL", "postgresql+psycopg://tenderlens_app:pass@127.0.0.1:5432/tenderlens"
    )
    monkeypatch.setenv(
        "DIRECT_DATABASE_URL", "postgresql+psycopg://postgres:pass@127.0.0.1:5432/tenderlens"
    )
    get_settings.cache_clear()
    try:
        app = create_app()
        with TestClient(app) as client:
            docs = client.get("/docs")
            redoc = client.get("/redoc")
            cors = client.options(
                "/api/v1/health/live",
                headers={
                    "Origin": "https://tenderlens-ai.vercel.app",
                    "Access-Control-Request-Method": "GET",
                },
            )
        assert docs.status_code == 404
        assert redoc.status_code == 404
        assert (
            cors.headers.get("access-control-allow-origin")
            == "https://tenderlens-ai.vercel.app"
        )
        assert cors.headers.get("access-control-allow-credentials") == "true"
    finally:
        get_settings.cache_clear()
