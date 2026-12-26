# Phase 12H — Domain & Cookie Compatibility Review

**Phase:** 12H — Deployment Decision Gate & Final Readiness Runbook  
**Inspected Code:** `backend/app/api/routes/auth.py`, `backend/app/core/config.py`, `frontend/src/lib/auth/auth-context.tsx`, `frontend/src/lib/api/client.ts`

## 1. Current Implementation Facts (Verified)

1. **Access Token:** Returned in JSON on `/api/v1/auth/login` and `/api/v1/auth/register`, stored **strictly in React memory** (`setAccessToken`), and sent via `Authorization: Bearer <token>`.
2. **Refresh Cookie (`tl_refresh_token`):** Set on `/login` and `/register` via `_set_refresh_cookie`:
   - `httponly=True`
   - `secure=is_prod` (`True` when `APP_ENV=production`)
   - `samesite="none" if is_prod else "lax"`
   - `path="/api/v1/auth"`
   - `domain` is omitted (host-only cookie bound to the API hostname)
3. **Important Code Finding — No `/auth/refresh` Endpoint:** `backend/app/api/routes/auth.py` implements `/register`, `/login`, `/me`, and `/logout` (which clears `tl_refresh_token` and increments `token_version`). **No `/api/v1/auth/refresh` endpoint exists.** Consequently, refreshing the browser page clears the in-memory access token and requires signing in again, and `/logout` is the primary consumer of the `tl_refresh_token` cookie path.

## 2. Origin Topology Comparison

| Arrangement | Site Relationship | Cookie & Browser Impact |
|---|---|---|
| `https://<project>.vercel.app` -> `https://api.<owner-domain>` | **Cross-site** (different eTLD+1) | Requires `SameSite=None; Secure; HttpOnly` + exact `FRONTEND_ORIGIN` CORS + `credentials: "include"`. Browsers with aggressive third-party cookie blocking (e.g., Safari ITP, Brave Shields) may block `tl_refresh_token` despite `SameSite=None`. Note: login and Bearer API calls still work because the access token is in memory, though `/logout` cookie clearing may be affected if blocked. |
| `https://app.<owner-domain>` -> `https://api.<owner-domain>` | **Same-site** (same eTLD+1) | **Recommended.** Avoids third-party cookie blocking across Safari/Firefox/Chrome while keeping `HttpOnly`, `Secure`, `path="/api/v1/auth"`, and exact `FRONTEND_ORIGIN=https://app.<owner-domain>`. |

## 3. CORS & Production Guardrails
- `backend/app/core/config.py` enforces non-empty, non-wildcard (`*`), `https://`-only, non-localhost `FRONTEND_ORIGIN` when `APP_ENV=production`.
- `CORSMiddleware` uses `allow_credentials=True` with explicit `allow_origins=settings.cors_origins`.
