# Phase 14C.1C.2 — Cookie and CSRF Security

- **Cookie Attributes (`_set_refresh_cookie` in `auth.py`):**
  - `httponly=True` (inaccessible to JS / XSS).
  - `secure=True` when `APP_ENV == "production"` (`https://*.trycloudflare.com`).
  - `samesite="none"` in production (required for cross-origin `https://*.vercel.app` -> `https://*.trycloudflare.com`), `"lax"` in local dev.
  - `path="/api/v1/auth"` (cookie is never sent to non-auth endpoints).
  - No hardcoded `domain` attribute.
- **Cross-Origin CSRF Protection:** `POST /api/v1/auth/refresh` validates the `Origin` header against `settings.cors_origins` when `APP_ENV == "production"`, rejecting untrusted origins with `403 CSRF_ORIGIN_MISMATCH`.
- **Logout Cleanup:** `/auth/logout` deletes `tl_refresh_token` with matching `path`, `httponly`, `secure`, and `samesite` attributes.
