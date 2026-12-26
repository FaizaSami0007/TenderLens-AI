# Phase 12H — Final Vercel Production Configuration

**Phase:** 12H — Deployment Decision Gate & Final Readiness Runbook  
**Status:** Prepared locally; no Vercel project created and no deployment performed.

## 1. Build & Project Settings (`frontend/`)
- **Framework Preset:** `Vite`
- **Root Directory:** `frontend`
- **Install Command:** `npm ci`
- **Build Command:** `npm run build` (`tsc -b && vite build`)
- **Output Directory:** `dist`

## 2. Environment Variable & Build Validation
- **Required Variable (Production & Preview):**
  ```env
  VITE_API_BASE_URL=https://<owner-controlled-api-domain>/api/v1
  ```
- **Build-Time Enforcement:** `frontend/vite.config.ts` and `frontend/src/lib/api/env.ts` reject missing, non-HTTPS, `localhost`/`127.0.0.1`/`::1`, malformed, credential-bearing, or non-`/api/v1` URLs during `npm run build` (`mode === "production"`).
- **Preview vs. Production Separation:** Configure distinct `VITE_API_BASE_URL` values in Vercel Preview vs. Production if separate staging/production backend hostnames are used, and ensure backend `FRONTEND_ORIGIN` lists the exact authorized origin(s).

## 3. `frontend/vercel.json` Rewrites, Headers & Pending CSP
- **SPA Rewrite:** `/(.*) -> /index.html`
- **Active Security Headers:** `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`.
- **Pending Production CSP (add once `<owner-controlled-api-domain>` is finalized):**
  ```text
  default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self' data:; connect-src 'self' https://<owner-controlled-api-domain>; object-src 'none'; base-uri 'self'; frame-ancestors 'none'
  ```
