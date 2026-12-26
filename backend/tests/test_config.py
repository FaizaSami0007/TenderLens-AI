"""Configuration and secret-protection tests."""

import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_default_dev_settings_load(monkeypatch: pytest.MonkeyPatch) -> None:
    """Development settings load with safe defaults and /api/v1 prefix."""
    for key in ("APP_NAME", "API_V1_PREFIX", "APP_ENV"):
        monkeypatch.delenv(key, raising=False)
    settings = Settings(_env_file=None)
    assert settings.APP_NAME == "TenderLens AI"
    assert settings.API_V1_PREFIX == "/api/v1"
    assert settings.APP_ENV == "development"


def test_explicit_test_env_loads(monkeypatch: pytest.MonkeyPatch) -> None:
    """Explicit APP_ENV=test is respected when configured."""
    monkeypatch.setenv("APP_ENV", "test")
    settings = Settings(_env_file=None)
    assert settings.APP_ENV == "test"


def test_production_rejects_default_secret(monkeypatch: pytest.MonkeyPatch) -> None:
    """Production environment must fail fast when JWT_SECRET_KEY is insecure."""
    monkeypatch.delenv("JWT_SECRET_KEY", raising=False)
    with pytest.raises(ValidationError):
        Settings(_env_file=None, APP_ENV="production")


def test_production_rejects_debug_true() -> None:
    """Production environment must fail fast when DEBUG is enabled."""
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            APP_ENV="production",
            DEBUG=True,
            JWT_SECRET_KEY="a" * 40,
        )


def test_secrets_masked_in_serialization() -> None:
    """JWT_SECRET_KEY and GEMINI_API_KEY must never appear in str/repr output."""
    raw_secret = "super-secret-jwt-value-for-testing-only-12345"
    settings = Settings(
        _env_file=None,
        JWT_SECRET_KEY=raw_secret,
        GEMINI_API_KEY="AIzaFakeKey12345",
    )
    assert raw_secret not in repr(settings)
    assert raw_secret not in str(settings.model_dump())
    assert "AIzaFakeKey12345" not in repr(settings)


def test_production_rejects_wildcard_cors_origin() -> None:
    """Production environment must reject wildcard CORS origin with credentials."""
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            APP_ENV="production",
            JWT_SECRET_KEY="a" * 40,
            FRONTEND_ORIGIN="*",
        )


def test_production_rejects_localhost_or_http_cors_origin() -> None:
    """Production environment must reject http:// or localhost CORS origins."""
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            APP_ENV="production",
            JWT_SECRET_KEY="a" * 40,
            FRONTEND_ORIGIN="http://localhost:5173",
        )
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            APP_ENV="production",
            JWT_SECRET_KEY="a" * 40,
            FRONTEND_ORIGIN="http://app.example.com",
        )


def test_production_accepts_valid_https_cors_origin() -> None:
    """Production environment accepts explicit HTTPS frontend origin(s)."""
    settings = Settings(
        _env_file=None,
        APP_ENV="production",
        JWT_SECRET_KEY="a" * 40,
        FRONTEND_ORIGIN="https://tenderlens.vercel.app",
    )
    assert settings.cors_origins == ["https://tenderlens.vercel.app"]
