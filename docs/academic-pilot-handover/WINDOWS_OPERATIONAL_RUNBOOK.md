# TenderLens AI — Windows Operational Runbook

## A. Prerequisites
- Windows 10/11 host with local repository cloned (`TenderLens-AI`).
- Python 3.12+ virtual environment at `backend\.venv` (`uvicorn`, `fastapi`, `sqlalchemy`, `pymupdf`, `python-docx`).
- Node.js 20+ (only needed for local frontend dev/tests; production frontend is hosted on Vercel).
- PostgreSQL 17 Windows service (`postgresql-x64-17`) with `tenderlens` database and `tenderlens_app` role.
- `cloudflared` (`winget install --id Cloudflare.cloudflared -e`, verified `2026.12.2`).

## B. Start & Verify PostgreSQL 17 (Localhost Only)
```powershell
Get-Service -Name "postgresql-x64-17"
netstat -ano | Select-String "127\.0\.0\.1:5432|0\.0\.0\.0:5432"
```
- Confirm `Status` is `Running` and listener is strictly `127.0.0.1:5432` (never `0.0.0.0:5432`).

## C. Start Production FastAPI (`127.0.0.1:8000`)
Ensure `backend/.env` has `APP_ENV=production`, `DEBUG=false`, strong `JWT_SECRET_KEY`, `DATABASE_URL` (`tenderlens_app`), `DIRECT_DATABASE_URL`, and `FRONTEND_ORIGIN=https://tenderlens-ai-eight.vercel.app`, then run:
```powershell
.\scripts\start_local_pilot.ps1 -Production
```
Verify locally:
```powershell
Invoke-WebRequest http://127.0.0.1:8000/api/v1/health/ready -UseBasicParsing
```

## D. Start Cloudflare Quick Tunnel
In a second PowerShell window:
```powershell
cloudflared tunnel --url http://127.0.0.1:8000
```
- Copy the printed `https://<random>.trycloudflare.com` URL and verify `https://<random>.trycloudflare.com/api/v1/health/ready` returns `200`.
- **Important:** Every tunnel restart generates a **new** random URL; when the tunnel stops (`Ctrl+C`), the Vercel frontend loses backend connectivity until restarted and updated.

## E. Open the Vercel Frontend
- Open `https://tenderlens-ai-eight.vercel.app` in Chrome/Edge. Browser requests go directly to the active Quick Tunnel URL configured in `VITE_API_BASE_URL`.
- **Shutdown:** Press `Ctrl+C` in `cloudflared`, then `Ctrl+C` in `uvicorn`.
