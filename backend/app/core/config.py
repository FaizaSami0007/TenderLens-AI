"""Centralized Pydantic Settings configuration with production secret validation."""

from functools import lru_cache
from typing import Literal
from urllib.parse import urlparse

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_DEV_SECRET_DEFAULT = "dev-only-insecure-secret-replace-in-production-min-32-chars"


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

    DATABASE_URL: str = "postgresql+psycopg://postgres:postgres@localhost:5432/tenderlens"
    TEST_DATABASE_URL: str = (
        "postgresql+psycopg://postgres:postgres@localhost:5432/tenderlens_test"
    )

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

    @property
    def cors_origins(self) -> list[str]:
        """Return parsed list of allowed CORS origins."""
        return [origin.strip() for origin in self.FRONTEND_ORIGIN.split(",") if origin.strip()]

    @model_validator(mode="after")
    def validate_production_settings(self) -> "Settings":
        """Fail fast when production runs with missing or insecure secrets."""
        if self.APP_ENV == "production":
            secret = self.JWT_SECRET_KEY.get_secret_value()
            if not secret or secret == _DEV_SECRET_DEFAULT or len(secret) < 32:
                raise ValueError(
                    "JWT_SECRET_KEY must be set to a strong secret (>= 32 chars) in production."
                )
            if self.DEBUG:
                raise ValueError("DEBUG must be false in production.")
            if not self.DATABASE_URL:
                raise ValueError("DATABASE_URL must be configured in production.")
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
        return self


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()
