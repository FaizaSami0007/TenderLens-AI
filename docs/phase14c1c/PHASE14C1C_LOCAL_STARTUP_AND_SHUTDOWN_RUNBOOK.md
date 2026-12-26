# Phase 14C.1C — Local Startup and Shutdown Runbook

## 1. Prerequisites (One-Time Manual Owner Setup)
1. Install `cloudflared` on Windows (`winget install Cloudflare.cloudflared` or official installer).
2. Ensure local `backend/.env` has `APP_ENV=production`, `DEBUG=false`, a strong `JWT_SECRET_KEY`, `FRONTEND_ORIGIN=https://<your-vercel-domain>.vercel.app`, and local `DATABASE_URL` (`tenderlens_app` on `127.0.0.1:5432`).

## 2. Demo Startup Sequence
1. Start local FastAPI using `scripts/start_local_pilot.ps1` (verifies `postgresql-x64-17` is running and binds `uvicorn` to `127.0.0.1:8000`).
2. In a second terminal, start Cloudflare Quick Tunnel:
   `cloudflared tunnel --url http://127.0.0.1:8000`
3. Copy the generated `https://<random>.trycloudflare.com` URL.
4. Set `VITE_API_BASE_URL=https://<random>.trycloudflare.com/api/v1` in Vercel Project Settings (Root Directory = `frontend`) and redeploy frontend.

## 3. Demo Shutdown Sequence
1. Press `Ctrl+C` in the `cloudflared` terminal (immediately closes public tunnel access).
2. Press `Ctrl+C` in the `uvicorn` terminal.
3. PostgreSQL 17 remains safely bound to `127.0.0.1:5432`.
