# TenderLens AI — Cloud Deployment Guide

**Status:** Ready for execution after owner provider approval.

## 1. Backend Deployment (Render)
1. Connect GitHub repo `FaizaSami0007/TenderLens-AI` in Render Dashboard using root `render.yaml` (`rootDir: backend`, `dockerfilePath: ./Dockerfile`).
2. Configure all `sync: false` secrets in Render Environment Variables (see `backend/.env.production.example`):
   - `DATABASE_URL` (Neon pooled `-pooler` URL with `?sslmode=require`)
   - `DIRECT_DATABASE_URL` (Neon direct non-pooler URL with `?sslmode=require`)
   - `JWT_SECRET_KEY` (`python -c "import secrets; print(secrets.token_urlsafe(48))"`)
   - `FRONTEND_ORIGIN=https://tenderlens-ai-eight.vercel.app`
   - `STORAGE_BACKEND=s3`
   - `S3_ENDPOINT_URL`, `S3_REGION`, `S3_BUCKET_NAME`, `S3_ACCESS_KEY_ID`, `S3_SECRET_ACCESS_KEY`
3. Run Alembic migrations once as a controlled release job (never on multi-worker boot):
   `alembic upgrade head`
4. Verify `/api/v1/health/live` (200) and `/api/v1/health/ready` (200).

## 2. Frontend Deployment (Vercel)
1. In Vercel Project `tenderlens-ai` → Settings → Environment Variables (Production):
   - Update `VITE_API_BASE_URL=https://<your-render-service>.onrender.com/api/v1`
2. Trigger a Production redeployment (no code change required).
