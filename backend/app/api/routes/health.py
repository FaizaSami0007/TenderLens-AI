"""Health liveness and database readiness endpoints."""

from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.db.session import check_db_readiness
from app.schemas.common import HealthResponse

router = APIRouter()


@router.get("/health/live")
def liveness_check() -> dict[str, str]:
    """Confirm FastAPI process liveness without querying PostgreSQL."""
    settings = get_settings()
    return {"status": "alive", "environment": settings.APP_ENV}


@router.get("/health/ready", response_model=HealthResponse)
@router.get("/health", response_model=HealthResponse)
def health_check() -> JSONResponse | HealthResponse:
    """Return application liveness and PostgreSQL readiness without leaking internals."""
    settings = get_settings()
    db_ok = check_db_readiness()
    payload = HealthResponse(
        status="ok" if db_ok else "degraded",
        database="connected" if db_ok else "unavailable",
        environment=settings.APP_ENV,
    )
    if not db_ok:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content=payload.model_dump(),
        )
    return payload
