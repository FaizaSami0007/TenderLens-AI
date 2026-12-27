"""Centralized Pydantic Settings configuration with production secret and DB URL validation."""

import os
from functools import lru_cache
from typing import Literal
from urllib.parse import urlparse, urlunparse

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_DEV_SECRET_DEFAULT = "dev-only-insecure-secret-replace-in-production-min-32-chars"
_LOCAL_DEV_DB_DEFAULT = "postgresql+psycopg://postgres:postgres@localhost:5432/tenderlens"
_ALLOWED_DB_SCHEMES = {"postgresql", "postgresql+psycopg", "postgresql+psycopg2"}


def redact_database_url(url: str) -> str:
    """Return a sanitized database URL with credentials masked for safe logging."""
    if not url:
        return "<unset>"
    try:
        parsed = urlparse(url)
        if not parsed.scheme or not parsed.netloc:
            return "<redacted-invalid-url>"
        host = parsed.hostname or ""
        port = f":{parsed.port}" if parsed.port else ""
        if parsed.username:
            netloc = f"{parsed.username}:***@{host}{port}"
        else:
            netloc = f"{host}{port}"
        return urlunparse((parsed.scheme, netloc, parsed.path, "", "", ""))
    except Exception:
        return "<redacted-url>"


def validate_postgres_url(url: str, *, field_name: str) -> None:
    """Validate that a PostgreSQL connection string uses a supported scheme and host."""
    if not url or not url.strip():
        raise ValueError(f"{field_name} must not be empty.")
    parsed = urlparse(url.strip())
    if parsed.scheme not in _ALLOWED_DB_SCHEMES:
        raise ValueError(
            f"{field_name} must use a PostgreSQL scheme ({', '.join(sorted(_ALLOWED_DB_SCHEMES))})."
        )
    if not parsed.hostname or not parsed.path or parsed.path == "/":
        raise ValueError(f"{field_name} must include a valid host and database name.")


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    APP_NAME: str = "TenderLens AI"
    APP_ENV: Literal["development", "test", "production"] = "development"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"
    LOG_LEVEL: str = "INFO"

    DATABASE_URL: str = _LOCAL_DEV_DB_DEFAULT
    DIRECT_DATABASE_URL: str = _LOCAL_DEV_DB_DEFAULT
    TEST_DATABASE_URL: str = (
        "postgresql+psycopg://postgres:postgres@localhost:5432/tenderlens_test"
    )
    DB_POOL_MODE: Literal["auto", "pooled", "nullpool"] = "auto"
    DB_CONNECT_TIMEOUT_SECONDS: int = Field(default=5, ge=1, le=30)
    DB_STATEMENT_TIMEOUT_MS: int = Field(default=15000, ge=1000, le=120000)

    JWT_SECRET_KEY: SecretStr = Field(default=SecretStr(_DEV_SECRET_DEFAULT))
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=60, ge=5, le=1440)
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7, ge=1, le=30)

    FRONTEND_ORIGIN: str = "http://localhost:5173"

    # Future-ready placeholders (not activated in Phase 4)
    GEMINI_API_KEY: SecretStr = Field(default=SecretStr(""))
    GEMINI_MODEL: str = "gemini-2.5-flash"
    UPLOAD_DIR: str = "./storage/uploads"
    MAX_UPLOAD_MB: int = 20
    MAX_TOTAL_STORAGE_MB: int = Field(default=9000, ge=1, le=10240)

    STORAGE_BACKEND: Literal["local", "s3"] = "local"
    ALLOW_LOCAL_STORAGE_IN_PROD: bool = False
    S3_ENDPOINT_URL: str = ""
    S3_REGION: str = "us-east-1"
    S3_BUCKET_NAME: str = ""
    S3_ACCESS_KEY_ID: SecretStr = Field(default=SecretStr(""))
    S3_SECRET_ACCESS_KEY: SecretStr = Field(default=SecretStr(""))
    S3_PRESIGN_EXPIRY_SECONDS: int = Field(default=300, ge=30, le=3600)

    @property
    def cors_origins(self) -> list[str]:
        """Return parsed list of allowed CORS origins."""
        return [origin.strip() for origin in self.FRONTEND_ORIGIN.split(",") if origin.strip()]

    @property
    def effective_db_pool_mode(self) -> Literal["pooled", "nullpool"]:
        """Resolve whether SQLAlchemy should use NullPool (serverless) or QueuePool."""
        if self.DB_POOL_MODE in ("pooled", "nullpool"):
            return self.DB_POOL_MODE
        if os.environ.get("VERCEL") == "1" or os.environ.get("AWS_LAMBDA_FUNCTION_NAME"):
            return "nullpool"
        return "pooled"

    @model_validator(mode="after")
    def validate_database_and_production_settings(self) -> "Settings":
        """Validate PostgreSQL URLs and fail fast when production has insecure settings."""
        validate_postgres_url(self.DATABASE_URL, field_name="DATABASE_URL")
        if self.DIRECT_DATABASE_URL:
            validate_postgres_url(
                self.DIRECT_DATABASE_URL, field_name="DIRECT_DATABASE_URL"
            )

        if self.APP_ENV == "production":
            secret = self.JWT_SECRET_KEY.get_secret_value()
            if not secret or secret == _DEV_SECRET_DEFAULT or len(secret) < 32:
                raise ValueError(
                    "JWT_SECRET_KEY must be set to a strong secret (>= 32 chars) in production."
                )
            if self.DEBUG:
                raise ValueError("DEBUG must be false in production.")
            if not self.DIRECT_DATABASE_URL:
                raise ValueError(
                    "DIRECT_DATABASE_URL must be explicitly configured in production."
                )
            direct_host = (urlparse(self.DIRECT_DATABASE_URL).hostname or "").lower()
            if "-pooler" in direct_host:
                raise ValueError(
                    "DIRECT_DATABASE_URL must point to a direct endpoint, not a -pooler host."
                )
            if not self.cors_origins:
                raise ValueError("FRONTEND_ORIGIN must be configured in production.")
            for origin in self.cors_origins:
                if origin == "*":
                    raise ValueError(
                        "Wildcard FRONTEND_ORIGIN '*' is not permitted with credentialed CORS."
                    )
                parsed = urlparse(origin)
                if parsed.scheme != "https" or not parsed.netloc:
                    raise ValueError(
                        f"Production FRONTEND_ORIGIN must use HTTPS: {origin}"
                    )
                host = (parsed.hostname or "").lower()
                if host in {"localhost", "127.0.0.1", "::1"} or host.endswith(".localhost"):
                    raise ValueError(
                        f"Localhost FRONTEND_ORIGIN is not permitted in production: {origin}"
                    )

        if self.STORAGE_BACKEND == "s3":
            if not self.S3_BUCKET_NAME.strip():
                raise ValueError("S3_BUCKET_NAME is required when STORAGE_BACKEND='s3'.")
            endpoint = self.S3_ENDPOINT_URL.strip()
            parsed_ep = urlparse(endpoint)
            if parsed_ep.scheme != "https" or not parsed_ep.netloc:
                raise ValueError(
                    "S3_ENDPOINT_URL must be a valid HTTPS URL when STORAGE_BACKEND='s3'."
                )
            if not self.S3_ACCESS_KEY_ID.get_secret_value().strip():
                raise ValueError("S3_ACCESS_KEY_ID is required when STORAGE_BACKEND='s3'.")
            if not self.S3_SECRET_ACCESS_KEY.get_secret_value().strip():
                raise ValueError("S3_SECRET_ACCESS_KEY is required when STORAGE_BACKEND='s3'.")
        return self


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()
