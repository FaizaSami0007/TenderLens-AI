# Phase 12F — Frontend Security Audit

**Phase:** 12F — Vercel Frontend Deployment Preparation & Production Configuration Audit  
**Scope:** `frontend/` source (`43` `.ts`/`.tsx` files), `frontend/package-lock.json`, `frontend/dist/`, `frontend/vercel.json`, and backend CORS/cookie alignment.

## 1. Dependency Vulnerability Audit

Executed after `npm ci` in `frontend/`:
- `npm audit --omit=dev`: **0 vulnerabilities** (`exit 0`, 322 packages audited)
- `npm audit` (full, including devDependencies): **0 vulnerabilities** (`exit 0`)

## 2. Build Artifact & Secret Exposure Audit

Inspected `frontend/dist/` after `npm run build` (`tsc -b && vite build`):
- **Generated files:**
  - `dist/index.html` (`793 bytes`)
  - `dist/assets/index-D-Q4KQ5c.css` (`23,357 bytes`)
  - `dist/assets/index-DWIdQu6_.js` (`332,209 bytes`)
- **Source maps:** `0` `.map` files generated (`vite.config.ts` does not enable `build.sourcemap`).
- **Secret / backend string scan:** `0` matches for `JWT_SECRET_KEY`, `DATABASE_URL`, `GEMINI_API_KEY`, or `postgresql+psycopg` in `frontend/dist/`.
- **Public directory:** No `frontend/public/` directory exists; no unvetted static files are copied into `dist/`.

## 3. Source Code Security Scan (`frontend/src/`, 43 files)

| Check | Result | Finding |
|---|---|---|
| Hardcoded `localhost` / `127.0.0.1` / `http://` | **1** controlled fallback | `client.ts:41` (`import.meta.env.VITE_API_BASE_URL \|\| "http://localhost:8000/api/v1"`). Safe when `VITE_API_BASE_URL` is set in Vercel. |
| `import.meta.env` usage | **1** variable | Only `VITE_API_BASE_URL` in `client.ts:41`. No secret env vars referenced. |
| `localStorage` / `sessionStorage` | **0** code usages | Only UI explanatory prose in `SettingsPage.tsx:49` confirming access tokens stay in memory. |
| `console.log/debug/info/warn/error` | **0** usages | No sensitive tokens, payloads, or stack traces logged to browser console. |
| `target="_blank"` external links | **0** usages | No external `target="_blank"` links requiring `rel="noopener noreferrer"`. |

## 4. Cross-Origin Auth, Cookies & Security Headers

- **Access Token Storage:** `frontend/src/lib/auth/auth-context.tsx` keeps the JWT access token strictly in React memory (`setAccessToken`), never in `localStorage` or `sessionStorage`.
- **Refresh Cookie (`backend/app/api/routes/auth.py`):** `_set_refresh_cookie` sets `tl_refresh_token` with `httponly=True`, `secure=is_prod`, `samesite="none" if is_prod else "lax"`, and `path="/api/v1/auth"`.
  - In production (`APP_ENV=production`), `Secure=True` and `SameSite=None` require **HTTPS on both** the Vercel frontend and the owner-managed backend API domain.
- **CORS (`backend/app/core/config.py` / `main.py`):** `FRONTEND_ORIGIN` must explicitly list the exact Vercel origin(s) (`https://<vercel-app>.vercel.app`, plus custom domain if any). Wildcard `*` is never used with `allow_credentials=True`.
- **Vercel Security Headers (`frontend/vercel.json`):** `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`.

## 5. Residual Considerations

1. **CSP Header:** `frontend/vercel.json` does not currently define a `Content-Security-Policy` header; once the owner's production API domain is finalized, adding `connect-src 'self' https://<owner-controlled-api-domain>` can be evaluated.
2. **Vercel Build-Time Env Discipline:** Omitting `VITE_API_BASE_URL` in Vercel falls back to `http://localhost:8000/api/v1`; Vercel Preview and Production env vars must both be populated before building.
