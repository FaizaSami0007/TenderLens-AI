# Phase 14B.1 — Build Failure Root Cause

**Date:** 2026-12-26

## Root Cause
`frontend/vite.config.ts` calls `resolveApiBaseUrl({ rawUrl: ..., isProd: true })` during `vite build` (`mode === "production"`). Previously (from Phase 12G's split-hosting model), `frontend/src/lib/api/env.ts` threw:
```text
Error: VITE_API_BASE_URL is required for production builds (expected https://<owner-controlled-api-domain>/api/v1). Refusing to fall back to localhost.
```
when `VITE_API_BASE_URL` was unset. Under Vercel Services (`vercel.json` routing `/api/(.*)` -> `backend`), the frontend calls `/api/v1` on the same origin without needing an external backend domain.

## Fix Applied
- Added `SAME_ORIGIN_PROD_API_BASE_URL = "/api/v1"` in `frontend/src/lib/api/env.ts`.
- When `isProd === true` and `VITE_API_BASE_URL` is unset/blank, `resolveApiBaseUrl` returns `"/api/v1"` instead of throwing or falling back to `localhost`.
- All explicit URL security checks (`https://` required, no `localhost`/`127.0.0.1`, no embedded credentials, `/api/v1` suffix) remain enforced.
