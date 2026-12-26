# Phase 13A — Authentication & Cloudflare Edge Security

**Phase:** 13A — Secure Outbound Tunnel Implementation Preparation & Preflight

## 1. Application Auth & CORS Verification
- `tl_refresh_token`: `HttpOnly`, `Secure=True` (`APP_ENV=production`), `SameSite=None` (`APP_ENV=production`), `path="/api/v1/auth"`.
- Access token: React memory only; no `/api/v1/auth/refresh` endpoint exists (preserved as-is).
- `FRONTEND_ORIGIN`: Exact `https://app.<owner-domain>` (no wildcard `*`, no `http://`, no `localhost`).

## 2. Future Browser Test Matrix (Unexecuted)
| Browser | Focus |
|---|---|
| **Chrome (Desktop)** | Login, Bearer API calls, `/logout` cookie clearing, `401` redirect |
| **Firefox (ETP Standard/Strict)** | Same-site `app.` -> `api.` vs cross-site `*.vercel.app` cookie behavior |
| **Safari (macOS/iOS ITP)** | Verify `app.` + `api.` same-site cookie compatibility |
| **Strict Privacy / Incognito** | Verify graceful sign-in/error handling if cookies are blocked |

## 3. Cloudflare Edge Security Controls (Future Owner Setup)
- **Rate Limiting:** Protect `/api/v1/auth/login`, `/api/v1/auth/register`, and PDF upload endpoints.
- **Request-Size Limits:** Align with backend `MAX_UPLOAD_MB=20` (Cloudflare Free plan default upload limit is 100 MB, which accommodates 20 MB PDFs).
- **DDoS & WAF:** Enable Cloudflare Managed Rules / Bot Fight Mode where compatible with API JSON/multipart requests.
- **Do NOT Gate Entire API Behind Cloudflare Access Login:** Putting interactive Cloudflare Access in front of `api.<owner-domain>` breaks browser `fetch()` CORS/preflight calls from Vercel. Rely on FastAPI JWT + tenant isolation.
- **Origin Health & Error Handling:** Monitor `/api/v1/health` (`200` vs `503`); `/docs` and `/redoc` remain disabled (`404`) in production.
