# Phase 12E Vercel Frontend Deployment Plan

## Verified Local Configuration
- `frontend/vercel.json` provides SPA rewrite fallback (`/(.*) -> /index.html`) and security headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`).
- `frontend/.env.production.example` documents `VITE_API_BASE_URL=https://<owner-controlled-api-domain>/api/v1` while `frontend/.env.example` preserves `http://localhost:8000/api/v1` for local dev.
- Production build (`npm run build`) verified clean with zero secrets bundled.

## Remote Verification (NOT EXECUTED — Requires Vercel Project & Live HTTPS Backend)
- Verify Vercel SPA direct-route refresh (`/tenders`, `/compliance`), HTTPS API connectivity, CORS preflight, login/logout cookie behavior, and graceful error display when the owner-managed backend is offline.
