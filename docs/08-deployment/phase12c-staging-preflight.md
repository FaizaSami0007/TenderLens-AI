# Phase 12C Staging Preflight Checklist

**Status:** **UNPROVISIONED & UNAUTHORIZED** (Target architecture `D-009` approved; no accounts, services, DBs, or disks created).

## Required Owner-Supplied Inputs Before Staging
- [ ] Vercel project connected to `TenderLens-AI` (`frontend/` root), `VITE_API_BASE_URL=https://<render-backend>/api/v1`.
- [ ] Render Web Service (single instance, Docker) with Persistent Disk mounted at `/var/data/uploads`.
- [ ] Managed PostgreSQL 17 instance (`?sslmode=require`).
- [ ] Render env vars: `APP_ENV=production`, `DEBUG=false`, `DATABASE_URL`, `JWT_SECRET_KEY` (>= 32 chars), `FRONTEND_ORIGIN=https://<vercel-app>`, `UPLOAD_DIR=/var/data/uploads`, `MAX_UPLOAD_MB=20` (leave `GEMINI_API_KEY` unset per `D-007`).
- [ ] Release step: run `alembic upgrade head` against staging DB, then `python scripts/smoke_test.py`.
- [ ] Post-deploy integrity: run `python scripts/check_storage_integrity.py` (see `phase12d-staging-runbook.md`).
