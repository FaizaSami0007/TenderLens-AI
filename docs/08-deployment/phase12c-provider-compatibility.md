# Phase 12C Provider Compatibility Assessment (Verified 2026-12-26)

## 1. Render Web Service & Persistent Disk (`render.com` docs)
- **Single-Instance & Zero-Downtime Constraint:** Render persistent disks can only be attached to a **single instance**; horizontal multi-instance scaling is unsupported and zero-downtime deploys are disabled (brief swap downtime during redeploy). *(Verified from Render public docs, 2026-12-26)*
- **Mount Path:** Must be an absolute path (e.g., `/var/data/uploads`, mapped to `UPLOAD_DIR=/var/data/uploads`). Persistent disks are **not** mounted during build or pre-deploy commands (`alembic upgrade head` uses PostgreSQL only).
- **Port & Healthcheck:** Render injects dynamic `PORT` (default `10000`). `backend/Dockerfile` binds `0.0.0.0:${PORT:-8000}` and configures `/api/v1/health` (`200` healthy, `503` degraded).

## 2. Vercel Frontend Hosting (`vercel.com` docs)
- **SPA Routing:** `frontend/vercel.json` rewrites `/(.*) -> /index.html` to prevent 404s on client routes. *(Verified from Vercel public docs, 2026-12-26)*
- **Environment Variables:** Vite exposes only `VITE_`-prefixed variables (`VITE_API_BASE_URL`) at build time; no secrets are placed in `VITE_*`.

## 3. Managed PostgreSQL 17 (`render.com` docs)
- **TLS & Encryption:** External connections require `sslmode=require` (`sslmode=disable` is rejected); data and backups are encrypted at rest (AES-256). *(Verified from Render public docs, 2026-12-26)*
- **Backup Retention Gap for `D-010`:** Render Free Postgres has no automated backups; Hobby retains 3 days PITR; Pro retains 7 days PITR; manual exports are kept 7 days. **To meet `D-010` (30-day retention)**, scheduled encrypted `pg_dump` archives must be stored off-host (or a managed PostgreSQL plan/provider supporting 30-day retention must be selected).
