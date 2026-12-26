# TenderLens AI — Troubleshooting Guide

| Issue | Symptoms | Likely Cause | Diagnostic Command / Check | Safe Recovery |
|---|---|---|---|---|
| **PostgreSQL not running** | `/health/ready` returns `503` (`DATABASE_UNAVAILABLE`) | `postgresql-x64-17` stopped | `Get-Service postgresql-x64-17` | Start service (`Start-Service postgresql-x64-17`); verify `127.0.0.1:5432` |
| **FastAPI not starting** | `start_local_pilot.ps1` exits with `ValidationError` | Invalid `APP_ENV`, `JWT_SECRET_KEY`, or `http://` `FRONTEND_ORIGIN` | Run `start_local_pilot.ps1 -Production` | Fix `backend/.env` values (HTTPS origin, strong secret) |
| **Tunnel unavailable** | Vercel UI shows `BACKEND_UNAVAILABLE` | `cloudflared` stopped or laptop offline | Check `cloudflared` terminal & `curl https://<tunnel>/api/v1/health/live` | Restart `cloudflared tunnel --url http://127.0.0.1:8000` |
| **Quick Tunnel URL changed** | Old `trycloudflare.com` URL fails after restart | Ephemeral URL regenerated | Compare `cloudflared` output vs Vercel `VITE_API_BASE_URL` | Update `VITE_API_BASE_URL` in Vercel & redeploy (never weaken CORS) |
| **CORS rejection** | Browser console shows `Access-Control-Allow-Origin` error | `FRONTEND_ORIGIN` mismatch | Check `FRONTEND_ORIGIN` in `backend/.env` | Set exact `https://tenderlens-ai-eight.vercel.app` & restart FastAPI |
| **Login / Refresh failure** | `401` on `/auth/refresh` | Expired/rotated cookie or cross-origin `Origin` mismatch | Inspect `/auth/login` & `/auth/refresh` status in DevTools | Re-login; ensure HTTPS origin matches `FRONTEND_ORIGIN` |
| **PDF upload / extraction fails** | `413` / `422` on upload | File > `20 MB` or non-PDF bytes | Check file size and `%PDF-` header | Upload valid PDF `<= 20 MB` |
| **Old frontend bundle cached** | UI shows outdated text/URL | Browser or Vercel build cache | Check `<script src="/assets/index-*.js">` in page source | Hard-refresh (`Ctrl+Shift+R`) or Vercel uncached Redeploy |
