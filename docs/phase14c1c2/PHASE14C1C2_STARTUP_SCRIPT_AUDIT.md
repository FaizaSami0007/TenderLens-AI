# Phase 14C.1C.2 — Startup Script Audit (`scripts/start_local_pilot.ps1`)

- Checks `postgresql-x64-17` service is `Running`.
- Verifies `backend\.venv\Scripts\python.exe`, `uvicorn.exe`, and `backend/.env` exist.
- Supports `-Production` switch (`APP_ENV=production`, `DEBUG=false`).
- Runs `get_settings()` validation before starting `uvicorn`, printing only `APP_ENV` and `effective_db_pool_mode` (never secrets).
- Binds FastAPI strictly to `127.0.0.1:8000` (never `0.0.0.0`).
- Does not alter database contents or launch any public tunnel.
