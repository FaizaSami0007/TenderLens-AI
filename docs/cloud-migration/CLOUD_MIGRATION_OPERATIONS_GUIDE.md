# TenderLens AI — Object Storage, Security, Cost & Cutover Summary

## 1. Private Object Storage (`S3StorageAdapter`)
- Implemented in `backend/app/services/storage/s3.py` and wired via `get_storage_adapter()` in `backend/app/services/storage/__init__.py`.
- Production refuses to fall back to local disk (`STORAGE_BACKEND=s3` required when `APP_ENV=production`).
- Enforces private bucket access (`s3v4`), traversal-safe keys (`companies/{company_id}/{context}/{uuid}.pdf`), PDF magic-byte validation, SHA-256 metadata, 20 MB limit, and bounded presigned URLs (30–3600s).

## 2. Security Configuration
- `APP_ENV=production`, `DEBUG=false`, `JWT_SECRET_KEY` (>= 32 chars), `docs_url=None`, `redoc_url=None`.
- `FRONTEND_ORIGIN=https://tenderlens-ai-eight.vercel.app` (no wildcard `*` with `allow_credentials=True`).
- `tl_refresh_token` uses `HttpOnly=True`, `Secure=True`, `SameSite=None` in production with `Origin` CSRF validation on `/api/v1/auth/refresh`.

## 3. Monthly Cost Estimate
| Scenario | Vercel | Render API | Neon PG 17 | Backblaze B2 | Total / Month |
|---|---|---|---|---|---|
| Academic Demo (Free Tier) | $0 (Hobby) | $0 (Free, 15m sleep) | $0 (Free) | $0 (Free <10 GB) | **$0 / mo** |
| Small Pilot (Always-On API) | $0 (Hobby) | $7 (Starter) | $0 (Free) | $0 (Free <10 GB) | **$7 / mo** |
| Growing Production | $0–$20 | $7–$25 | $15–$30 (Launch) | $0–$5 | **$22–$80 / mo** |

## 4. Production Cutover & Laptop-Independence Acceptance Checklist
1. Owner approves provider selection (Render + Neon + Backblaze B2).
2. Provision Neon PG 17, Backblaze B2 private bucket, and Render Web Service.
3. Run `alembic upgrade head` and verify `/api/v1/health/ready` returns `200`.
4. Update `VITE_API_BASE_URL` on Vercel and redeploy.
5. **Mandatory Laptop-Independence Test:** Stop local FastAPI, stop `cloudflared`, shut down/disconnect laptop, and verify login, PDF upload/download, compliance, Q&A, and DOCX export on `https://tenderlens-ai-eight.vercel.app` from another device.
6. **Rollback:** Restore `VITE_API_BASE_URL` to local tunnel or keep local Windows PG 17 + `LocalStorageAdapter` intact until cutover is signed off.
