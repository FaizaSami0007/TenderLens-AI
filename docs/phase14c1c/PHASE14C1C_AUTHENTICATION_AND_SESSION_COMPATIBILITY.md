# Phase 14C.1C — Authentication and Session Compatibility

- **JWT Bearer Auth:** `Authorization: Bearer <access_token>` is stored in memory (`client.ts`) and sent with every API request; compatible with both Vercel same-origin rewrites and direct `trycloudflare.com` tunnel URLs.
- **HttpOnly Refresh Cookie (`tl_refresh_token`):**
  - `backend/app/api/routes/auth.py` sets `httponly=True`, `secure=is_prod`, `samesite="none" if is_prod else "lax"`, `path="/api/v1/auth"`.
  - Under `APP_ENV=production` over HTTPS (`https://*.vercel.app` -> `https://*.trycloudflare.com`), `SameSite=None; Secure` + `Access-Control-Allow-Credentials: true` (`FRONTEND_ORIGIN=https://<app>.vercel.app`) preserves cookie transport.
- **CORS:** `backend/app/core/config.py` validates explicit HTTPS origins in production and rejects `*` and `localhost`.
- **Proxy Cache Protection:** `Cache-Control: no-store` is set on all `/api/v1/*` responses in `backend/app/main.py`.
