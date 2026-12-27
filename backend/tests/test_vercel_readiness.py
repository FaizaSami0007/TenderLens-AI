"""Phase 2 Vercel Services configuration, runtime, routing, and NullPool tests."""

import json
from pathlib import Path

import pytest
from sqlalchemy.pool import NullPool

from app.core.config import Settings, get_settings
from app.db.session import build_engine
from app.main import app


def test_vercel_services_root_config_is_valid() -> None:
    """Verify root vercel.json defines frontend + backend services with correct rewrite order."""
    repo_root = Path(__file__).resolve().parents[2]
    vercel_path = repo_root / "vercel.json"
    assert vercel_path.is_file()

    cfg = json.loads(vercel_path.read_text(encoding="utf-8"))
    services = cfg["services"]
    assert services["backend"]["root"] == "backend"
    assert services["backend"]["framework"] == "fastapi"
    assert services["backend"]["entrypoint"] == "app/main.py"
    assert services["frontend"]["root"] == "frontend"
    assert services["frontend"]["framework"] == "vite"
    assert services["frontend"]["outputDirectory"] == "dist"
    assert services["frontend"]["rewrites"] == [
        {"source": "/(.*)", "destination": "/index.html"}
    ]

    rewrites = cfg["rewrites"]
    assert len(rewrites) == 2
    assert rewrites[0]["source"] == "/api/(.*)"
    assert rewrites[0]["destination"] == {"service": "backend"}
    assert rewrites[1]["source"] == "/(.*)"
    assert rewrites[1]["destination"] == {"service": "frontend"}


def test_backend_vercelignore_excludes_non_runtime_files() -> None:
    """Verify backend/.vercelignore excludes .venv, tests, storage, and local env files."""
    backend_root = Path(__file__).resolve().parents[1]
    ignore_text = (backend_root / ".vercelignore").read_text(encoding="utf-8")
    for pattern in (".venv/", "tests/", "storage/", ".env"):
        assert pattern in ignore_text


def test_fastapi_preserves_api_v1_routes_for_vercel_services() -> None:
    """Verify all expected /api/v1 endpoints are registered on app.main:app."""
    paths = set(app.openapi()["paths"].keys())
    for expected in (
        "/api/v1/health",
        "/api/v1/health/live",
        "/api/v1/health/ready",
        "/api/v1/auth/login",
        "/api/v1/auth/register",
        "/api/v1/auth/refresh",
        "/api/v1/auth/logout",
        "/api/v1/tenders",
        "/api/v1/company/documents",
    ):
        assert expected in paths


def test_vercel_env_selects_nullpool(monkeypatch: pytest.MonkeyPatch) -> None:
    """Verify VERCEL=1 with DB_POOL_MODE=auto uses SQLAlchemy NullPool."""
    monkeypatch.setenv("VERCEL", "1")
    settings = Settings(_env_file=None, DB_POOL_MODE="auto")
    assert settings.effective_db_pool_mode == "nullpool"
    engine = build_engine(settings)
    try:
        assert isinstance(engine.pool, NullPool)
    finally:
        engine.dispose()


def test_no_quick_tunnel_url_in_frontend_source() -> None:
    """Ensure no historical trycloudflare.com URL remains in frontend/src."""
    repo_root = Path(__file__).resolve().parents[2]
    for path in (repo_root / "frontend" / "src").rglob("*"):
        if path.is_file() and path.suffix in {".ts", ".tsx"}:
            assert "trycloudflare.com" not in path.read_text(encoding="utf-8")


def test_neon_pooler_omits_startup_options_and_uses_nullpool(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Neon -pooler URLs must omit startup options rejected by PgBouncer."""
    monkeypatch.setenv("VERCEL", "1")
    captured: dict[str, object] = {}

    def fake_create_engine(url: str, **kwargs: object) -> object:
        captured["url"] = url
        captured["kwargs"] = kwargs
        return object()

    monkeypatch.setattr("app.db.session.create_engine", fake_create_engine)
    pooled_url = (
        "postgresql+psycopg://user:pass@ep-demo-123-pooler.ap-southeast-1.aws.neon.tech/"
        "neondb?sslmode=require&channel_binding=require"
    )
    settings = Settings(
        _env_file=None,
        DATABASE_URL=pooled_url,
        DB_POOL_MODE="auto",
        DB_CONNECT_TIMEOUT_SECONDS=12,
        DB_STATEMENT_TIMEOUT_MS=15000,
    )
    build_engine(settings)

    kwargs = captured["kwargs"]
    assert isinstance(kwargs, dict)
    assert kwargs["poolclass"] is NullPool
    assert kwargs["connect_args"] == {"connect_timeout": 12}


def test_neon_direct_url_retains_statement_timeout(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Direct Neon URLs without -pooler retain startup statement_timeout."""
    captured: dict[str, object] = {}

    def fake_create_engine(url: str, **kwargs: object) -> object:
        captured["kwargs"] = kwargs
        return object()

    monkeypatch.setattr("app.db.session.create_engine", fake_create_engine)
    direct_url = (
        "postgresql+psycopg://user:pass@ep-demo-123.ap-southeast-1.aws.neon.tech/"
        "neondb?sslmode=require"
    )
    settings = Settings(
        _env_file=None,
        DATABASE_URL=direct_url,
        DB_CONNECT_TIMEOUT_SECONDS=10,
        DB_STATEMENT_TIMEOUT_MS=15000,
    )
    build_engine(settings)

    kwargs = captured["kwargs"]
    assert isinstance(kwargs, dict)
    assert kwargs["connect_args"] == {
        "connect_timeout": 10,
        "options": "-c statement_timeout=15000",
    }


def test_local_postgres_url_retains_statement_timeout(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Local PostgreSQL URLs retain startup statement_timeout."""
    captured: dict[str, object] = {}

    def fake_create_engine(url: str, **kwargs: object) -> object:
        captured["kwargs"] = kwargs
        return object()

    monkeypatch.setattr("app.db.session.create_engine", fake_create_engine)
    settings = Settings(
        _env_file=None,
        DATABASE_URL="postgresql+psycopg://postgres:postgres@127.0.0.1:5432/tenderlens",
        DB_CONNECT_TIMEOUT_SECONDS=8,
        DB_STATEMENT_TIMEOUT_MS=15000,
    )
    build_engine(settings)

    kwargs = captured["kwargs"]
    assert isinstance(kwargs, dict)
    assert kwargs["connect_args"] == {
        "connect_timeout": 8,
        "options": "-c statement_timeout=15000",
    }


def test_alembic_get_url_prefers_direct_database_url(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify Alembic migration URL resolution uses DIRECT_DATABASE_URL (never pooled URL)."""
    env_path = Path(__file__).resolve().parents[1] / "migrations" / "env.py"
    source = env_path.read_text(encoding="utf-8")
    assert "DIRECT_DATABASE_URL" in source
    assert "DATABASE_URL" in source  # only as part of DIRECT_DATABASE_URL
    assert "get_settings().DATABASE_URL" not in source

    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://u:p@ep-x-pooler.neon.tech/db")
    monkeypatch.setenv("DIRECT_DATABASE_URL", "postgresql+psycopg://u:p@ep-x.neon.tech/db")
    get_settings.cache_clear()
    try:
        cfg = get_settings()
        assert cfg.DIRECT_DATABASE_URL == "postgresql+psycopg://u:p@ep-x.neon.tech/db"
    finally:
        get_settings.cache_clear()
