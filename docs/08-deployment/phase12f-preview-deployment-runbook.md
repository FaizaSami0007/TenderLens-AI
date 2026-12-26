# Phase 12F — Vercel Preview & Production Deployment Runbook

**Phase:** 12F — Vercel Frontend Deployment Preparation & Production Configuration Audit  
**Execution Status:** Runbook prepared only. **No Vercel project was created and no deployment was executed.**

## 1. Prerequisites (Owner-Controlled)

Before executing any Vercel deployment:
1. Owner-managed FastAPI backend and PostgreSQL 17 are running with `APP_ENV=production`, `DEBUG=false`, `JWT_SECRET_KEY` (>= 32 chars), and Alembic head `0007_phase10_proposal_workspace` applied.
2. Backend is reachable over HTTPS at `https://<owner-controlled-api-domain>/api/v1` (verify `GET /api/v1/health` returns `200 OK`).
3. Backend `FRONTEND_ORIGIN` is configured to include the exact Vercel Preview/Production URL(s) (without wildcard `*`).
4. Local verification gates pass (`npm ci`, `npm run lint`, `npm test`, `npm run build`).

## 2. Vercel Project Setup Steps (Manual / Owner Action)

1. In Vercel Dashboard, import the `FaizaSami0007/TenderLens-AI` GitHub repository (or deploy from `frontend/` via Vercel CLI).
2. Configure **Project Settings -> Build & Deployment**:
   - **Framework Preset:** `Vite`
   - **Root Directory:** `frontend`
   - **Install Command:** `npm ci`
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`
3. Configure **Project Settings -> Environment Variables**:
   - Key: `VITE_API_BASE_URL`
   - Value: `https://<owner-controlled-api-domain>/api/v1`
   - Environments: **Production** and **Preview**
4. Trigger a **Preview Deployment** first.

## 3. Post-Deployment Verification Checklist

After Vercel builds and publishes the Preview URL:
1. **CORS Alignment:** Confirm the exact Vercel Preview URL is listed in backend `FRONTEND_ORIGIN` and restart/reload the backend if updated.
2. **SPA Routing:** Open `/`, `/login`, `/register`, `/dashboard`, and `/tenders` directly (hard refresh `F5`) and verify `200 OK` without `404` (served via `frontend/vercel.json` rewrite).
3. **Security Headers:** Inspect response headers in browser DevTools -> Network and verify:
   - `X-Content-Type-Options: nosniff`
   - `X-Frame-Options: DENY`
   - `Referrer-Policy: strict-origin-when-cross-origin`
4. **Auth & Cookie Flow:**
   - Sign in on `/login`; verify `POST /api/v1/auth/login` returns `200` and sets `tl_refresh_token` cookie (`HttpOnly`, `Secure`, `SameSite=None`).
   - Refresh the page or trigger session check; verify `GET /api/v1/auth/me` succeeds.
   - Sign out; verify session clears and `/dashboard` redirects to `/login`.
5. **Offline Backend Handling:** Temporarily stop/disconnect backend and verify UI displays `"Unable to reach the TenderLens AI server. Please check your connection."` (`BACKEND_UNAVAILABLE`) with no false success states.
6. **Deterministic-Only Mode (`D-007`):** Verify generative AI assistant features clearly report unavailable provider status rather than fabricated AI output.

## 4. Rollback Procedure

- **Vercel Frontend:** Use Vercel Dashboard -> Deployments -> select previous known-good deployment -> **Promote to Production** (instant atomic alias switch).
- **Environment Variable Change:** If `VITE_API_BASE_URL` changes, update the variable in Vercel and **Redeploy** (required because Vite bakes `VITE_*` variables at build time).
