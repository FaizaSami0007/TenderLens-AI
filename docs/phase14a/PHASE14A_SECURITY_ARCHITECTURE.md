# Phase 14A — Security Architecture

**Date:** 2026-12-26

- **Credentials & OIDC:** Database and object storage secrets stored strictly in Vercel Server/Project Environment Variables (never `VITE_*`); use Vercel OIDC where supported (e.g., AWS/Vercel Blob) and rotate `JWT_SECRET_KEY` / storage keys periodically.
- **Transport & Cookies:** HTTPS enforced end-to-end; same-origin `/api/v1` via Vercel Services eliminates cross-site cookie friction for `tl_refresh_token` (`HttpOnly; Secure; path=/api/v1/auth`).
- **CORS & CSP:** `FRONTEND_ORIGIN` locked to exact Vercel HTTPS origin(s); CSP `connect-src 'self'` suffices for same-origin `/api/v1` (plus object storage endpoint if using direct presigned PUT/GET).
- **Private Document Authorization:** Presigned URLs must use short expiry (`60s`–`300s`), strict `company_id` ownership verification, PDF magic-byte/size validation, and SHA-256 verification.
- **Deterministic AI (`D-007`):** Gemini remains disabled; deterministic extraction/retrieval prevents external AI prompt-injection/data-exfiltration.
