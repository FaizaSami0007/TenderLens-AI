# Phase 13E — Authentication Limitation Review

**Date:** 2026-12-26  
**Risk Classification:** **Low** (`F-13D-03` — Accepted UX limitation, no security regression)

## 1. Current Implementation (`backend/app/api/routes/auth.py`, `config.py`, `auth-context.tsx`)
- **Access Token Lifetime:** `ACCESS_TOKEN_EXPIRE_MINUTES = 60` (stored strictly in React memory, never `localStorage`).
- **Refresh Cookie (`tl_refresh_token`):** `REFRESH_TOKEN_EXPIRE_DAYS = 7`, `httponly=True`, `secure=is_prod`, `samesite="none" if is_prod else "lax"`, `path="/api/v1/auth"`.
- **Refresh Endpoint:** **Does not exist** (`/register`, `/login`, `/me`, `/logout` only).
- **Reload Behavior & Impact:** Refreshing the browser clears the in-memory JWT; the user is redirected to `/login` and must re-authenticate.
- **Security Consideration & Future Scope:** Keeping JWTs in memory prevents XSS token theft; adding `POST /api/v1/auth/refresh` in a future feature phase should validate the `tl_refresh_token` cookie, check `token_version`, and issue a fresh short-lived access token.
