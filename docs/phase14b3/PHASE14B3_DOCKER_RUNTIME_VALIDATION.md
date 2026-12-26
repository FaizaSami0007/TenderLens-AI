# Phase 14B.3 — Docker Runtime Validation

**Date:** 2026-12-26

- **Health Endpoint Contract (`backend/app/api/routes/health.py`):** `/api/v1/health` intentionally returns HTTP `200` when PostgreSQL is reachable and HTTP `503` (`{"status": "degraded", "database": "unavailable"}`) when PostgreSQL is unreachable. Accepting `200` or `503` in `docker-verify` proves Uvicorn started, imported `app.main` (including `app.services.storage`), bound dynamic `PORT=10000`, and served HTTP responses without crashing.
- **Updated `.github/workflows/ci.yml` (`docker-verify`):** Added container assertions checking `/app/app/services/storage/__init__.py` and `from app.services.storage import LocalStorageAdapter, StorageAdapter` inside `tenderlens-backend:ci`, alongside the 20-second `/api/v1/health` polling loop and `docker logs tl-ci-check` on failure.
- **Local Limitation:** Docker Engine is not installed locally (`DOCKER_INSTALLED: False`), so remote GitHub Actions rerun is required to confirm `docker-verify` passes on `ubuntu-latest`.
