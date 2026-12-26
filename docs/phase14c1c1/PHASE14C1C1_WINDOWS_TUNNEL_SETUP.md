# Phase 14C.1C.1 — Windows Tunnel Setup

## 1. Current Status
- `cloudflared`: **Not installed**.
- `winget`: **Available** (`C:\Users\LENOVO\AppData\Local\Microsoft\WindowsApps\winget.exe`).

## 2. Owner-Approved Installation & Verification Commands
Run in PowerShell (when approved by the owner):
```powershell
winget install --id Cloudflare.cloudflared -e
cloudflared --version
```
- **No Cloudflare account** or **payment method** is required for Quick Tunnels.
- **No named tunnel** or paid service is configured.

## 3. Safe Tunnel Launch Command (Awaiting Explicit Owner Approval)
```powershell
cloudflared tunnel --url http://127.0.0.1:8000
```
- Exposes **only** `127.0.0.1:8000` (FastAPI) via a temporary `https://<random>.trycloudflare.com` URL.
- **Shutdown:** Press `Ctrl+C` in the `cloudflared` terminal to terminate public access immediately.
