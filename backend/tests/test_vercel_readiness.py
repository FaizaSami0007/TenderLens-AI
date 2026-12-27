"""Phase 2 Vercel Services configuration, runtime, routing, and NullPool tests."""

import json
from pathlib import Path

import pytest
from sqlalchemy.pool import NullPool

from app.core.config import Settings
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

    rewrites = cfg["rewrites"]
    assert rewrites[0]["source"] == "/api/(.*)"
    assert rewrites[0]["destination"] == {"service": "backend"}
    assert rewrites[1]["source"] == "/((?!api/|assets/|.*\\..*).*)"
    assert rewrites[1]["destination"] == {"service": "frontend", "path": "/index.html"}
    assert rewrites[2]["source"] == "/(.*)"
    assert rewrites[2]["destination"] == {"service": "frontend"}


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
