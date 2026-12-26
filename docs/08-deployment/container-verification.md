# Container Verification (`backend/Dockerfile`)

## Docker Availability
`docker` is **not installed** in the local Windows environment (`Get-Command docker` returned none).

## Static Inspection Results
- Base image: `python:3.12-slim`, non-root user `tenderlens`.
- `.dockerignore` excludes `.git`, `.venv`, `node_modules`, `dist`, `storage`, `uploads`, `.env*`, `tests`, `*.zip`.
- `HEALTHCHECK` targets `http://127.0.0.1:${PORT:-8000}/api/v1/health`.
- `CMD` binds `0.0.0.0:${PORT:-8000}` without auto-running `alembic upgrade head`.

## Unexecuted Checks (Requires Docker Engine)
- `docker build -t tenderlens-backend:phase12a ./backend`
- Layer secret inspection and live container startup smoke test.
