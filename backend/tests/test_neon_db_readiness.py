"""Offline tests for Phase 14C.1A Neon DB readiness, serverless pooling, health, and Alembic."""

from pathlib import Path

import pytest
from fastapi import APIRouter
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy.exc import OperationalError
from sqlalchemy.pool import NullPool, QueuePool

from app.core.config import Settings, redact_database_url
from app.db.session import build_engine
from app.main import create_app


def test_database_url_validation_and_redaction() -> None:
    """Invalid DB URLs fail fast and redact_database_url masks passwords."""
    with pytest.raises(ValidationError):
        Settings(_env_file=None, DATABASE_URL="mysql://user:pass@localhost/db")

    with pytest.raises(ValidationError):
        Settings(_env_file=None, DIRECT_DATABASE_URL="not-a-url")

    masked = redact_database_url(
        "postgresql+psycopg://appuser:SuperSecretPass@ep-cool-123-pooler.ap-south-1.aws.neon.tech/tenderlens?sslmode=require"
    )
    assert "SuperSecretPass" not in masked
    assert "appuser:***@" in masked
    assert "ep-cool-123-pooler.ap-south-1.aws.neon.tech" in masked


def test_production_rejects_pooler_in_direct_database_url() -> None:
    """Production validation must reject a -pooler host on DIRECT_DATABASE_URL."""
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            APP_ENV="production",
            JWT_SECRET_KEY="a" * 40,
            FRONTEND_ORIGIN="https://tenderlens.vercel.app",
            DATABASE_URL="postgresql+psycopg://u:p@ep-abc-pooler.ap-south-1.aws.neon.tech/db",
            DIRECT_DATABASE_URL="postgresql+psycopg://u:p@ep-abc-pooler.ap-south-1.aws.neon.tech/db",
        )


def test_production_accepts_separate_pooled_and_direct_urls() -> None:
    """Production accepts distinct pooled runtime and direct migration URLs."""
    settings = Settings(
        _env_file=None,
        APP_ENV="production",
        JWT_SECRET_KEY="a" * 40,
        FRONTEND_ORIGIN="https://tenderlens.vercel.app",
        DATABASE_URL="postgresql+psycopg://u:p@ep-abc-pooler.ap-south-1.aws.neon.tech/db?sslmode=require",
        DIRECT_DATABASE_URL="postgresql+psycopg://u:p@ep-abc.ap-south-1.aws.neon.tech/db?sslmode=require",
    )
    assert "-pooler" in settings.DATABASE_URL
    assert "-pooler" not in settings.DIRECT_DATABASE_URL


def test_serverless_engine_uses_nullpool_on_vercel(monkeypatch: pytest.MonkeyPatch) -> None:
    """VERCEL=1 with DB_POOL_MODE=auto selects NullPool; local selects QueuePool."""
    monkeypatch.delenv("VERCEL", raising=False)
    local_settings = Settings(_env_file=None, DB_POOL_MODE="auto")
    assert local_settings.effective_db_pool_mode == "pooled"
    local_engine = build_engine(local_settings)
    assert isinstance(local_engine.pool, QueuePool)
    local_engine.dispose()

    monkeypatch.setenv("VERCEL", "1")
    serverless_settings = Settings(_env_file=None, DB_POOL_MODE="auto")
    assert serverless_settings.effective_db_pool_mode == "nullpool"
    serverless_engine = build_engine(serverless_settings)
    assert isinstance(serverless_engine.pool, NullPool)
    serverless_engine.dispose()


def test_liveness_and_readiness_endpoints(monkeypatch: pytest.MonkeyPatch) -> None:
    """Liveness succeeds without DB; readiness returns 200 or 503 safely."""
    def _boom() -> bool:
        raise AssertionError("Liveness must not query DB")

    monkeypatch.setattr("app.api.routes.health.check_db_readiness", _boom)
    app = create_app()
    with TestClient(app) as client:
        live = client.get("/api/v1/health/live")
        assert live.status_code == 200
        assert live.json()["status"] == "alive"

    monkeypatch.setattr("app.api.routes.health.check_db_readiness", lambda: False)
    with TestClient(app) as client:
        ready_down = client.get("/api/v1/health/ready")
        assert ready_down.status_code == 503
        assert ready_down.json()["database"] == "unavailable"


def test_operational_error_returns_503_without_leaking_credentials() -> None:
    """Unhandled SQLAlchemy OperationalError returns 503 DATABASE_UNAVAILABLE safely."""
    app = create_app()
    probe = APIRouter()

    @probe.get("/_test/db-down")
    def _db_down() -> None:
        raise OperationalError(
            "SELECT 1",
            {},
            Exception("postgresql+psycopg://user:SecretPass123@db.neon.tech/app"),
        )

    app.include_router(probe)
    with TestClient(app, raise_server_exceptions=False) as client:
        res = client.get("/_test/db-down")
    assert res.status_code == 503
    body = res.json()
    assert body["error"]["code"] == "DATABASE_UNAVAILABLE"
    assert "SecretPass123" not in res.text


def test_alembic_env_uses_direct_database_url_without_runtime_fallback() -> None:
    """migrations/env.py resolves DIRECT_DATABASE_URL and never falls back to DATABASE_URL."""
    env_py = (
        Path(__file__).resolve().parents[1] / "migrations" / "env.py"
    ).read_text(encoding="utf-8")
    assert "DIRECT_DATABASE_URL" in env_py
    assert "get_settings().DATABASE_URL" not in env_py
