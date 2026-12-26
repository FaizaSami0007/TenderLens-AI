# Phase 13A — Owner Authorization Checklist

**Status:** All items below require explicit owner action or authorization. None were executed in Phase 13A.

1. [ ] Confirm `<owner-domain>` and add domain to Cloudflare DNS (update registrar nameservers).
2. [ ] Set `listen_addresses = 'localhost'` in `C:\Program Files\PostgreSQL\17\data\postgresql.conf` and restart `postgresql-x64-17`.
3. [ ] Provision `D:\TenderLensData\uploads` with restricted NTFS permissions for the backend service account.
4. [ ] Create Cloudflare Zero Trust Tunnel in Cloudflare Dashboard (`Networks -> Tunnels -> Windows`) and install `cloudflared` service as Administrator.
5. [ ] Configure Public Hostname `api.<owner-domain>` -> `http://127.0.0.1:8000` (no wildcard, no port `5432`, no static `UPLOAD_DIR`).
6. [ ] Configure Cloudflare edge rate limiting on `/api/v1/auth/*` and document upload paths.
7. [ ] Configure `backend/.env` with `APP_ENV=production`, `FRONTEND_ORIGIN=https://app.<owner-domain>`, and strong `JWT_SECRET_KEY`; start FastAPI service on `127.0.0.1:8000`.
8. [ ] Create Vercel project (`frontend/`), set `VITE_API_BASE_URL=https://api.<owner-domain>/api/v1`, finalize CSP `connect-src`, attach `app.<owner-domain>`, and deploy.
9. [ ] Execute browser test matrix (Chrome, Firefox, Safari) and `D-010` backup/restore verification.
