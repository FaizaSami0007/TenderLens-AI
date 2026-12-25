"""Structured application logging configuration without secret leakage."""

import logging

from app.core.config import get_settings


def configure_logging() -> None:
    """Configure root logger level and non-leaky format."""
    settings = get_settings()
    level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )
    logging.getLogger("uvicorn.access").setLevel(level)
