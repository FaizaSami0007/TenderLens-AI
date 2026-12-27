# TenderLens AI — Vercel Deployment Guide

1. **Clear Root Directory in Vercel Dashboard:** In `tenderlens-ai` → Settings → General → **Root Directory**, set to repository root (empty) so Vercel uses root `vercel.json` Services (`frontend` + `backend`).
2. **Set Environment Variables:** Add all variables from `VERCEL_ENVIRONMENT_VARIABLES.md` in Vercel Project Settings (Production / Preview). Never place server secrets in `VITE_*` variables.
3. **Run Database Migrations:** Before opening traffic, run `alembic upgrade head` using `DIRECT_DATABASE_URL`.
4. **Deploy & Verify:** Trigger deployment, confirm `/api/v1/health/live` and `/api/v1/health/ready` return `200`, and run the Laptop-Independence Acceptance Checklist.
