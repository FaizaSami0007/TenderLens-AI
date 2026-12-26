# Phase 12G — Remote Staging Preflight Checklist (Unexecuted)

**Status:** Unexecuted checklist for owner execution. No external accounts, DNS, tunnels, firewall rules, or deployments were performed.

1. [ ] **Select Public API Hostname:** Choose `https://<owner-controlled-api-domain>` (prefer `api.<domain>` matching `app.<domain>` for same-site cookies).
2. [ ] **Select Connectivity Method:** Choose Option B (outbound tunnel such as Cloudflare Tunnel) or Option A (HTTPS reverse proxy on static-IP VPS).
3. [ ] **Configure HTTPS Endpoint:** Terminate TLS 1.2+ at the tunnel/proxy forwarding to `http://127.0.0.1:8000`; keep port `5432` closed externally.
4. [ ] **Configure Backend Service:** Set `APP_ENV=production`, `DEBUG=false`, strong `JWT_SECRET_KEY` (>= 32 chars), `DATABASE_URL`, and `UPLOAD_DIR` on persistent private disk; run `alembic upgrade head`.
5. [ ] **Configure Exact CORS Origins:** Set `FRONTEND_ORIGIN` to the exact HTTPS Vercel origin(s) (no `*`, no `localhost`).
6. [ ] **Verify Production Cookie Behavior:** Confirm `tl_refresh_token` sets `HttpOnly; Secure; SameSite=None` (or same-site subdomain alignment).
7. [ ] **Configure `VITE_API_BASE_URL`:** Set `VITE_API_BASE_URL=https://<owner-controlled-api-domain>/api/v1` in Vercel Production and Preview environments.
8. [ ] **Configure Vercel Project & CSP:** Deploy `frontend/` (`npm ci`, `npm run build`, `dist/`) and add the finalized `Content-Security-Policy` header with the chosen API hostname.
9. [ ] **Verify API Health:** Confirm `GET https://<owner-controlled-api-domain>/api/v1/health` returns `200` (`status: ok`) and `503` when DB is stopped.
10. [ ] **Verify Authentication:** Test register/login/me/logout from the Vercel URL in a real browser.
11. [ ] **Verify PDF Upload & Retrieval:** Upload a PDF, verify extraction and private retrieval, and confirm direct unauthenticated file access is blocked.
12. [ ] **Verify Tenant Isolation:** Confirm Company A cannot read or mutate Company B's resources.
13. [ ] **Verify Deterministic Processing (`D-007`):** Confirm deterministic extraction/matching/retrieval work and generative AI remains explicitly unavailable.
14. [ ] **Verify Backup Coverage (`D-010`):** Confirm scheduled `pg_dump` and `UPLOAD_DIR` backups meet RPO 24h / RTO 2h / 30-day retention.
