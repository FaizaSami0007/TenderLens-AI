# Phase 12E Network & Browser-to-API Security Assessment

## Mandatory Controls
1. **PostgreSQL Isolation:** Port `5432` must bind to `127.0.0.1` (or private host-only network) and **never** be exposed to the public internet.
2. **Strict CORS:** `FRONTEND_ORIGIN` must list exact Vercel origin(s) (`https://<your-app>.vercel.app`), never `*` with `allow_credentials=True`.
3. **Cookie Security (`auth.py`):** Verified `_set_refresh_cookie` sets `httponly=True`, `secure=True`, and `samesite="none"` when `APP_ENV=production` (supporting cross-origin Vercel -> owner-managed HTTPS API), and `samesite="lax"` in development.
4. **Secrets & Bundles:** `JWT_SECRET_KEY` and `DATABASE_URL` stay strictly in server `.env`/OS env; `VITE_API_BASE_URL` contains only the public API base URL.
5. **Reverse Proxy Hardening (Recommended, Not Yet Provisioned):** Terminate TLS at Caddy/Nginx or tunnel edge, enforce request-body limits (`<= 25 MB` for 20 MB PDF uploads), rate-limit `/api/v1/auth/*`, and strip internal server headers.
