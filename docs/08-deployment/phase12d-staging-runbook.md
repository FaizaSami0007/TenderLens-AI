# Phase 12D Execution-Ready Staging Runbook

**Status:** **NOT EXECUTED** (Awaiting explicit owner authorization & cloud credentials).

## 1. Staging Environment Variables
- **Vercel (Frontend):** `VITE_API_BASE_URL=https://<render-backend>/api/v1` (no secrets).
- **Render (Backend):** `APP_ENV=production`, `DEBUG=false`, `DATABASE_URL=postgresql+psycopg://<USER>:<PASS>@<HOST>:5432/<DB>?sslmode=require`, `JWT_SECRET_KEY=<32+ char secret>`, `FRONTEND_ORIGIN=https://<vercel-app>`, `UPLOAD_DIR=/var/data/uploads`, `MAX_UPLOAD_MB=20`, `LOG_LEVEL=INFO`. (`GEMINI_API_KEY` omitted per `D-007`).

## 2. Deployment Sequence (Owner-Executed)
1. Provision Managed PostgreSQL 17, Render single-instance Docker service + Persistent Disk (`/var/data/uploads`), and Vercel project.
2. Take pre-migration PostgreSQL backup.
3. Run controlled migration: `alembic upgrade head`.
4. Deploy backend & frontend; verify `GET /api/v1/health` returns `200`.
5. Run `TENDERLENS_API_BASE=https://<render-backend>/api/v1 TENDERLENS_FRONTEND_URL=https://<vercel-app> python scripts/smoke_test.py`.
6. Verify auth, tenant isolation (`403`/`404`), PDF upload/extraction, compliance review, deterministic Tender Assistant (`provider_unavailable`), proposal DOCX export, and `python scripts/check_storage_integrity.py`.
7. **Rollback:** Redeploy prior known-good container/build; restore pre-migration PostgreSQL snapshot if needed (never auto-downgrade).
