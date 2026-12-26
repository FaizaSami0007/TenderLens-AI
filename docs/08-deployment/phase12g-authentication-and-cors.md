# Phase 12G — Authentication, Cookies & CORS Security

**Phase:** 12G — Secure Backend Connectivity & Production API Readiness

## 1. Verified Authentication & Cookie Controls

Inspected `frontend/src/lib/auth/auth-context.tsx`, `frontend/src/lib/api/client.ts`, and `backend/app/api/routes/auth.py`:
- **Access Token:** Held strictly in React memory (`setAccessToken`), never in `localStorage` or `sessionStorage`.
- **Refresh Cookie (`tl_refresh_token`):** Set by `_set_refresh_cookie` with:
  - `httponly=True` (inaccessible to JavaScript)
  - `secure=is_prod` (`True` when `APP_ENV=production`)
  - `samesite="none" if is_prod else "lax"`
  - `path="/api/v1/auth"` (scoped strictly to auth endpoints)
- **Logout & 401 Handling:** Logout calls `/api/v1/auth/logout` with `credentials: "include"` and clears in-memory state. HTTP `401` invokes `onUnauthorizedCallback` (`handleSessionExpired`). No unimplemented refresh endpoint is assumed.

## 2. Cross-Site vs. Same-Site Subdomain Analysis

- **Default Vercel + Custom API Hostname (`*.vercel.app` -> `api.<owner-domain>`):** These are **cross-site** (different eTLD+1). Browsers require `SameSite=None; Secure; HttpOnly` (already implemented when `APP_ENV=production`), plus **HTTPS on both** origins and exact `FRONTEND_ORIGIN` CORS matching. Some privacy-focused browsers (e.g., Safari ITP) may still restrict third-party cookies across distinct eTLD+1 domains.
- **Recommended Improvement — Same-Site Subdomains:** Hosting the frontend on `app.<owner-domain>` (custom domain on Vercel) and the API on `api.<owner-domain>` makes both **same-site**, improving cookie reliability across all browsers without weakening `HttpOnly` or `Secure`.

## 3. Enforced CORS Production Rules (`backend/app/core/config.py`)

`Settings.validate_production_settings` now rejects `APP_ENV=production` startup if:
- `FRONTEND_ORIGIN` is empty.
- Any origin is `"*"` (wildcard is forbidden with `allow_credentials=True`).
- Any origin uses `http://` instead of `https://`.
- Any origin targets `localhost`, `127.0.0.1`, `::1`, or `*.localhost`.
