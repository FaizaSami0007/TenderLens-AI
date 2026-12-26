# Phase 13E — Root Vercel Configuration Audit

**Date:** 2026-12-26  
**Recommendation:** **REMOVE root `vercel.json`** (pending explicit owner approval; not deleted in Phase 13E)

## 1. Evidence
- **Status:** Tracked and committed at repository root (`vercel.json`, `41` lines) in commit `c3b897b` (`2026-12-26 14:31:39 +0500`), originally created during the Vercel Services multi-service request.
- **Contents:** Defines Vercel Services mode (`backend` FastAPI + `frontend` Vite) with top-level rewrites `/api/(.*) -> backend` and `/(.*) -> frontend`.
- **References:** Zero references in `.github/workflows/ci.yml` or `scripts/`.
- **Conflict with `D-009`:** Deploying root `vercel.json` would deploy FastAPI to Vercel serverless, which cannot access the owner's local `127.0.0.1:5432` PostgreSQL 17 or persistent host `UPLOAD_DIR` (`D-008`, `D-009`).

## 2. Approved Frontend Contract (`frontend/vercel.json`)
`frontend/vercel.json` already provides the approved frontend-only contract:
- **Vercel Root Directory:** `frontend`
- **Install Command:** `npm ci`
- **Build Command:** `npm run build` (`tsc -b && vite build`)
- **Output Directory:** `dist`
- **SPA Rewrite:** `/(.*) -> /index.html`
- **Security Headers:** `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`
- **Env Var:** `VITE_API_BASE_URL=https://api.<owner-domain>/api/v1`

No replacement root file is needed; removing root `vercel.json` restores clean alignment with `D-009`.
