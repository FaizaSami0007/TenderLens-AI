# Phase 12G — Frontend Production Configuration & Vercel Security

**Phase:** 12G — Secure Backend Connectivity & Production API Readiness

## 1. Resolution of Production Localhost Fallback

Implemented `frontend/src/lib/api/env.ts` (`resolveApiBaseUrl`), wired into both `frontend/src/lib/api/client.ts` and `frontend/vite.config.ts`:
- **Local Development (`isProd: false`):** Falls back to `http://localhost:8000/api/v1` when `VITE_API_BASE_URL` is unset, preserving the local developer workflow.
- **Production Builds (`command === "build" && mode === "production"`):**
  - **Fails the build** if `VITE_API_BASE_URL` is missing or blank.
  - **Requires `https://`** (rejects `http://` or non-HTTP schemes).
  - **Rejects `localhost`, `127.0.0.1`, `[::1]`, and `*.localhost`** even over `https://`.
  - **Rejects embedded credentials** (`user:pass@host`) and malformed URLs.
  - **Requires `/api/v1` path suffix.**
- Verified by 7 unit tests in `frontend/src/test/api-env.test.ts`.

## 2. Vercel Security Headers & Content Security Policy (CSP)

`frontend/vercel.json` currently enforces:
- SPA rewrite: `/(.*) -> /index.html`
- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `Referrer-Policy: strict-origin-when-cross-origin`

### Recommended Production CSP (Pending Owner API Hostname)

Once the owner selects `https://<owner-controlled-api-domain>`, add `Content-Security-Policy` to `frontend/vercel.json`:

```text
default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self' data:; connect-src 'self' https://<owner-controlled-api-domain>; object-src 'none'; base-uri 'self'; frame-ancestors 'none'
```

- `style-src 'self' 'unsafe-inline'` accounts for Tailwind/inline styles if needed; `connect-src` must explicitly include `https://<owner-controlled-api-domain>` (cannot be finalized until the owner selects the actual hostname).

## 3. Offline, 503 & Error-Recovery Behavior

Verified in `frontend/src/lib/api/client.ts` and `frontend/src/test/api-client.test.ts`:
- Network/tunnel/offline failures map to `ApiClientError({ status: 0, code: "BACKEND_UNAVAILABLE" })`.
- `503` degraded database responses reject cleanly without masking failure or exposing stack traces.
- Unsafe write requests (`POST`/`PUT`/`PATCH`/`DELETE`) are not auto-retried; users can retry manually once connectivity returns.
