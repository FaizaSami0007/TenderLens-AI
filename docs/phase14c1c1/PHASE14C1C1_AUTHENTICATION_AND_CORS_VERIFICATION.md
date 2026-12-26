# Phase 14C.1C.1 — Authentication and CORS Verification

- **Frontend (`frontend/src/lib/api/client.ts`):** Sends `credentials: "include"` on all `fetch` calls and `Authorization: Bearer <inMemoryAccessToken>` when authenticated.
- **Backend Cookies (`backend/app/api/routes/auth.py`):** Sets `tl_refresh_token` with `httponly=True`, `secure=is_prod`, `samesite="none" if is_prod else "lax"`, `path="/api/v1/auth"`, and **no hardcoded `domain`** (compatible with `*.trycloudflare.com`).
- **CORS (`backend/app/core/config.py` & `main.py`):** `FRONTEND_ORIGIN` must be set to `https://<your-vercel-app>.vercel.app` when `APP_ENV=production`; `allow_credentials=True` is enabled for explicit HTTPS origins only.
- **Swagger / Redoc:** Automatically disabled (`404`) when `APP_ENV=production` (verified in `test_tunnel_proxy_readiness.py`).
- **Refresh Endpoint Note:** `auth.py` does not expose `/api/v1/auth/refresh`; sessions rely on the `60`-minute in-memory access token (users re-authenticate on page reload or expiry).
- **Auth & Tenant Tests:** `test_auth.py`, `test_tenant_isolation.py`, `test_health.py`, `test_tunnel_proxy_readiness.py`, and `test_neon_db_readiness.py` all passed (`18 passed`).
