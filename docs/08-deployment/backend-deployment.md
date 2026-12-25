# Backend Deployment (`backend/Dockerfile`)

## Container & Runtime
- Base image: `python:3.12-slim`, running as non-root user `tenderlens`.
- Excludes `.env*`, `.git`, `.venv`, `tests`, `storage`, `uploads` via `.dockerignore`.
- Startup command: `uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}`
- Health check: `GET /api/v1/health` (verifies app + PostgreSQL connectivity).
- **Important:** `docker` is not installed in the local Windows build environment, so container image build was prepared via `Dockerfile` inspection rather than locally executed.
