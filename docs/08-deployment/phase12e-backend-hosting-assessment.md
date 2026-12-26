# Phase 12E Owner-Managed FastAPI Server Assessment

## Windows Dev Laptop vs Dedicated Always-On Server
- **Personal Windows Laptop (Current Local Env):** Suitable for local development and owner-only testing, **not** suitable for reliable public production hosting (sleep/hibernate, residential ISP outages, Windows Update reboots, manual terminal process).
- **Dedicated Always-On Host (Recommended Linux VPS/Server or Dedicated Windows Server):**
  - **Linux (Preferred):** `systemd` service running `uvicorn` (or `gunicorn -k uvicorn.workers.UvicornWorker`, 1 worker to respect `D-008` single-instance disk/lock assumptions), `journald`/logrotate, `ufw` (allow 443 only), Caddy/Nginx TLS.
  - **Windows Server (If Retained):** NSSM / Windows Task Scheduler service running `.venv\Scripts\uvicorn.exe`, log rotation, Windows Firewall (allow reverse-proxy 443 only), UPS/always-on power policy.
- **Native Python vs Docker:** For an owner-managed single host, native Python 3.12 `.venv` + process supervisor is simpler and avoids Docker Desktop licensing/overhead on Windows, while `backend/Dockerfile` remains verified in CI (`ubuntu-latest`) for portability.
