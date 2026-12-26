# Phase 12H — Final Deployment & Operations Runbook

**Phase:** 12H — Deployment Decision Gate & Final Readiness Runbook  
**Status:** Ready for owner execution. Steps marked `[OWNER-AUTH]` require owner authorization, credentials, or external account access.

## 1. Prerequisites
- Owner-managed Windows or Linux host with Python 3.12+, PostgreSQL 17, and persistent private disk.
- Vercel account and GitHub repository access (`FaizaSami0007/TenderLens-AI`).
- Registered domain (recommended: `app.<owner-domain>` + `api.<owner-domain>`).

## 2. Owner Decisions Required `[OWNER-AUTH]`
1. Approve connectivity method: **Option A** (HTTPS reverse proxy) or **Option B** (outbound tunnel).
2. Confirm public API hostname (`https://<owner-controlled-api-domain>`) and frontend origin(s).

## 3. Backend Host Preparation `[OWNER-AUTH]`
1. Ensure host OS updates and non-admin service account for FastAPI/Uvicorn.
2. Confirm inbound firewall blocks port `8000` and port `5432` from external networks.

## 4. PostgreSQL 17 Preparation `[OWNER-AUTH]`
1. Verify PostgreSQL 17 listens on `127.0.0.1:5432` (`listen_addresses = 'localhost'`).
2. Verify `pg_hba.conf` uses `scram-sha-256` with zero `trust` rules.
3. Run `alembic upgrade head` (`0007_phase10_proposal_workspace`) against the production database.

## 5. Private Storage Preparation `[OWNER-AUTH]`
1. Provision `UPLOAD_DIR` on persistent private disk (e.g., `D:\TenderLensData\uploads` or `/var/lib/tenderlens/uploads`).
2. Restrict filesystem ACLs to the backend service user only; never serve `UPLOAD_DIR` via static web server.

## 6. HTTPS Connectivity Setup `[OWNER-AUTH]`
- **Option A (Public HTTPS Reverse Proxy — Caddy/Nginx):**
  1. Point DNS `A`/`AAAA` record for `api.<owner-domain>` to static public IP (or DDNS).
  2. Configure router NAT for TCP `80`/`443` only; configure Caddy/Nginx TLS + rate limiting proxying to `http://127.0.0.1:8000`.
- **Option B (Secure Outbound Tunnel — Cloudflare Tunnel):**
  1. Authenticate `cloudflared` with owner's Cloudflare account (`cloudflared tunnel login`).
  2. Create tunnel and map `https://<owner-controlled-api-domain>` -> `http://127.0.0.1:8000`.
  3. Run `cloudflared` as a system service; configure Cloudflare rate-limiting/WAF rules for `/api/v1/auth/*`.

## 7. Backend Environment Configuration `[OWNER-AUTH]`
Configure `backend/.env` (never committed):
- `APP_ENV=production`, `DEBUG=false`, `API_V1_PREFIX=/api/v1`
- `DATABASE_URL=postgresql+psycopg://<user>:<url-encoded-pass>@127.0.0.1:5432/<db>`
- `JWT_SECRET_KEY=<random-48-byte-secret>`
- `FRONTEND_ORIGIN=https://<exact-vercel-frontend-origin>`
- `UPLOAD_DIR=<persistent-private-path>`
- Leave `GEMINI_API_KEY` unset (`D-007` deterministic-only).
Start Uvicorn bound strictly to `127.0.0.1:8000`.

## 8. Vercel Environment Configuration `[OWNER-AUTH]`
1. Import `FaizaSami0007/TenderLens-AI` in Vercel with Root Directory `frontend`, Framework `Vite`, Install `npm ci`, Build `npm run build`, Output `dist`.
2. Set `VITE_API_BASE_URL=https://<owner-controlled-api-domain>/api/v1` for Preview and Production.
3. Add finalized `Content-Security-Policy` header to `frontend/vercel.json` with `connect-src 'self' https://<owner-controlled-api-domain>`.
4. Deploy Preview first, then Production.

## 9. Authentication & Cookie Verification `[OWNER-AUTH]`
1. Open the deployed Vercel URL and register/sign in.
2. Verify `POST /api/v1/auth/login` returns `200`, `tl_refresh_token` is `HttpOnly; Secure; SameSite=None`, and `GET /api/v1/auth/me` succeeds.
3. Verify `/logout` clears session and `/dashboard` redirects to `/login`.

## 10. Health & API Smoke Tests `[OWNER-AUTH]`
1. `GET https://<owner-controlled-api-domain>/api/v1/health` returns `200` (`status: ok`, `database: connected`).
2. Confirm `/docs` and `/redoc` return `404` (`APP_ENV=production`).

## 11. Upload/Download Authorization Tests `[OWNER-AUTH]`
1. Upload a PDF as Company A; verify extraction and authenticated download succeed.
2. Attempt access from Company B or unauthenticated client; verify `401`/`403`/`404`.

## 12. Backup & Restore Verification `[OWNER-AUTH]`
1. Execute automated `pg_dump` + `UPLOAD_DIR` archive backup (`D-010`: RPO 24h, RTO 2h, 30-day retention).
2. Perform a test restore to an isolated DB/directory and verify row counts and file integrity.

## 13. Rollback Procedure `[OWNER-AUTH]`
- **Frontend:** Promote previous known-good deployment in Vercel Dashboard.
- **Backend:** Stop Uvicorn, restore previous release/tag, run `alembic downgrade` only if a schema change occurred, and restart `127.0.0.1:8000`.

## 14. Post-Deployment Security Checks `[OWNER-AUTH]`
- Confirm port `5432` and port `8000` are unreachable from an external network scan.
- Confirm `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, and `Content-Security-Policy` headers on Vercel responses.
- Confirm deterministic-only (`D-007`) behavior and no leaked secrets in logs or browser console.
