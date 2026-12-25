"""Shared Pydantic schemas for health and error responses."""

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Structured liveness and database readiness response."""

    status: str
    database: str
    environment: str
