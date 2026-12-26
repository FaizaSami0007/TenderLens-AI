# Phase 14C.1C.1 — Tunnel Security Checklist

- [x] PostgreSQL 17 bound to `127.0.0.1:5432` only (never exposed).
- [x] FastAPI bound to `127.0.0.1:8000` only (never `0.0.0.0`).
- [x] `Cache-Control: no-store` enforced on `/api/v1/*` responses.
- [x] `/docs` and `/redoc` disabled when `APP_ENV=production`.
- [x] No permissive CORS (`*` rejected in production).
- [ ] **Owner Action Before Tunnel Launch:** Set `APP_ENV=production`, `DEBUG=false`, strong `JWT_SECRET_KEY`, `DIRECT_DATABASE_URL`, and `FRONTEND_ORIGIN=https://<your-vercel-domain>.vercel.app` in local `backend/.env`, and restart `uvicorn` via `scripts/start_local_pilot.ps1`.
- [ ] **Owner Action:** Explicitly approve `cloudflared` installation and Quick Tunnel launch.
