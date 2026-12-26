# Phase 14C.1A — Database Health and Failure Handling
- **Liveness (`/api/v1/health/live`):** Returns `200 {"status": "alive", "environment": ...}` without querying PostgreSQL.
- **Readiness (`/api/v1/health/ready` and `/api/v1/health`):** Runs `SELECT 1` via `check_db_readiness()`, returning `200` when connected and `503 Service Unavailable` (`{"status": "degraded", "database": "unavailable"}`) when down.
- **Global Exception Handling (`backend/app/core/exceptions.py`):** `OperationalError` returns `503 DATABASE_UNAVAILABLE` and `SQLAlchemyError` returns `500 DATABASE_ERROR` in the standard error envelope without exposing connection strings or credentials.
