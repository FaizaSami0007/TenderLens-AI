# Phase 14C.1C.1 — Local Backend Preflight

| Check | Result | Evidence |
|---|---|---|
| `postgresql-x64-17` service | **Running** | `Get-Service postgresql-x64-17` |
| PostgreSQL listener | **Localhost only** | `127.0.0.1:5432` (not `0.0.0.0`) |
| FastAPI listener | **Localhost only** | `127.0.0.1:8000` (PID `23252`, not `0.0.0.0`) |
| `GET /api/v1/health` | **200 OK** | `{"status":"ok","database":"connected","environment":"development"}` |
| `GET /api/v1/health/live` & `/health/ready` | **404 on running process** | Running `uvicorn` (`task-1415`) predates Phase 14C.1A; restart required before tunnel |
| `backend/.env` keys | **Present (12 keys)** | `DATABASE_URL`, `JWT_SECRET_KEY`, `FRONTEND_ORIGIN`, etc. (values never printed) |
| Storage (`LocalStorageAdapter`) | **Intact** | `./storage/uploads` |
