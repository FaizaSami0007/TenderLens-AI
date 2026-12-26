# Phase 14C.1C — Rollback and Recovery

- **Immediate Tunnel Disconnect:** Stop `cloudflared` (`Ctrl+C`) to terminate all external access to the laptop instantly.
- **Local-Only Fallback:** Run `uvicorn` on `127.0.0.1:8000` and Vite on `http://localhost:5173` with `APP_ENV=development` and `FRONTEND_ORIGIN=http://localhost:5173`.
- **Database & Document Preservation:** Local PostgreSQL 17 (`tenderlens`) and `./storage/uploads` are never modified by tunnel restarts; restore from local `pg_dump -Fc` backups on `D:` if needed.
