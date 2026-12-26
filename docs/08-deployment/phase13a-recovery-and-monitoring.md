# Phase 13A — Recovery and Monitoring Checklist (`D-010`)

**Phase:** 13A — Secure Outbound Tunnel Implementation Preparation & Preflight  
**Targets:** RPO 24 hours, RTO 2 hours, 30-day retention (PostgreSQL 17 + `UPLOAD_DIR`).

## 1. Recovery & Restart Sequence (Owner Runbook)
1. **PostgreSQL 17 Check:** Confirm `postgresql-x64-17` is `Running` on `127.0.0.1:5432`.
2. **Storage Integrity Check:** Run `python scripts/check_storage_integrity.py` against `UPLOAD_DIR` (`D:\TenderLensData\uploads`).
3. **Backend Restart:** Start Uvicorn on `127.0.0.1:8000` (`APP_ENV=production`) and verify `GET http://127.0.0.1:8000/api/v1/health` returns `200`.
4. **Tunnel Reconnect:** Verify `cloudflared` service is `Running` and connected in Cloudflare Zero Trust Dashboard; verify `GET https://api.<owner-domain>/api/v1/health` returns `200`.
5. **Backup & Restore Verification:** Verify daily encrypted `pg_dump` + `UPLOAD_DIR` archive jobs (`30`-day rotation) and execute periodic isolated restore test.
