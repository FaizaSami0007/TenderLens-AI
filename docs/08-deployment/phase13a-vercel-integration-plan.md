# Phase 13A — Vercel Integration Plan

**Phase:** 13A — Secure Outbound Tunnel Implementation Preparation & Preflight  
**Status:** Prepared locally; no Vercel project created and no deployment performed.

## 1. Environment & Build Configuration
- **Preview & Production `VITE_API_BASE_URL`:** `https://api.<owner-domain>/api/v1` (or separate staging tunnel hostname for Preview if desired).
- **Build Guards:** `frontend/vite.config.ts` and `frontend/src/lib/api/env.ts` reject missing, non-HTTPS, `localhost`, or malformed URLs during `npm run build`.
- **SPA Rewrite:** `frontend/vercel.json` (`/(.*) -> /index.html`).
- **CSP `connect-src`:** Update `frontend/vercel.json` to include `connect-src 'self' https://api.<owner-domain>` once the domain is finalized.
- **Backend CORS:** Set `FRONTEND_ORIGIN=https://app.<owner-domain>` (comma-separated if a Preview URL is also authorized).
