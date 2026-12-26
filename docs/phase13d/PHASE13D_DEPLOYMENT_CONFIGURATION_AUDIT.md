# Phase 13D — Deployment Configuration Audit

**Date:** 2026-12-26

## 1. Verified Configuration Controls
- **Frontend Production URL Guard (`frontend/src/lib/api/env.ts`, `frontend/vite.config.ts`):** Rejects unset `VITE_API_BASE_URL`, `http://`, `localhost`/`127.0.0.1`, embedded credentials, and non-`/api/v1` paths during `npm run build`. Accepts `https://<domain>/api/v1` or same-origin `/api/v1`.
- **Backend CORS & Secrets (`backend/app/core/config.py`):** `APP_ENV=production` enforces strong `JWT_SECRET_KEY`, `DEBUG=false`, and non-wildcard HTTPS `FRONTEND_ORIGIN`.
- **Auth & Refresh Cookie (`backend/app/api/routes/auth.py`):** `tl_refresh_token` uses `HttpOnly`, `Secure=True`, `SameSite=None` in production (`path="/api/v1/auth"`). **Known limitation:** No `/api/v1/auth/refresh` endpoint exists; refreshing the page clears the in-memory access token and requires signing in again.

## 2. Unresolved / Divergent Items
- **Uncommitted Root `vercel.json`:** A Vercel Services draft (`backend` + `frontend` on Vercel) exists in the working tree (`?? vercel.json`), which conflicts with `D-009` (owner-managed FastAPI + PG17 + Cloudflare Tunnel). Owner should remove `vercel.json` at the repo root before deploying only `frontend/` to Vercel unless intentionally switching architectures.
- **Pending Owner Domain:** Final `VITE_API_BASE_URL`, `FRONTEND_ORIGIN`, and `Content-Security-Policy` `connect-src` await the owner's actual domain.
