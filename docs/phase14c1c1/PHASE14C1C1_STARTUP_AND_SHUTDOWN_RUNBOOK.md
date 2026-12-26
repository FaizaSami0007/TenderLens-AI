# Phase 14C.1C.1 — Startup and Shutdown Runbook

## Startup (After Owner Approves `cloudflared` Install & Tunnel)
1. Stop any older local `uvicorn` process and start fresh via `.\scripts\start_local_pilot.ps1` (with `APP_ENV=production` in `backend/.env`).
2. Verify `http://127.0.0.1:8000/api/v1/health/live` and `/api/v1/health/ready` both return `200 OK`.
3. Start Quick Tunnel: `cloudflared tunnel --url http://127.0.0.1:8000`.
4. Copy the `https://<random>.trycloudflare.com` URL and verify `https://<random>.trycloudflare.com/api/v1/health/live`.
5. Update `VITE_API_BASE_URL` on Vercel and redeploy `frontend/`.

## Shutdown
1. Press `Ctrl+C` in the `cloudflared` window (immediately closes public tunnel).
2. Press `Ctrl+C` in the `uvicorn` window.
