# TenderLens AI — Vercel Environment Variables Matrix

| Variable | Location | Secret? | Purpose |
|---|---|---|---|
| `VITE_API_BASE_URL` | Vercel Frontend | No | Same-origin `/api/v1` (with root `vercel.json` Services) |
| `APP_ENV` | Vercel Backend | No | `production` |
| `DEBUG` | Vercel Backend | No | `false` |
| `DB_POOL_MODE` | Vercel Backend | No | `auto` (resolves to `nullpool` when `VERCEL=1`) |
| `DATABASE_URL` | Vercel Backend | Yes | Neon pooled `-pooler` PostgreSQL 17 URL (`?sslmode=require`) |
| `DIRECT_DATABASE_URL` | Local / CI Migration | Yes | Neon direct PostgreSQL 17 URL for `alembic upgrade head` & `pg_dump` |
| `JWT_SECRET_KEY` | Vercel Backend | Yes | >= 32-char random signing secret |
| `FRONTEND_ORIGIN` | Vercel Backend | No | `https://tenderlens-ai-eight.vercel.app` |
| `STORAGE_BACKEND` | Vercel Backend | No | `s3` |
| `S3_ENDPOINT_URL` | Vercel Backend | No | Backblaze B2 HTTPS S3 endpoint |
| `S3_REGION` | Vercel Backend | No | Backblaze B2 region |
| `S3_BUCKET_NAME` | Vercel Backend | No | Private bucket name |
| `S3_ACCESS_KEY_ID` | Vercel Backend | Yes | Backblaze B2 Application Key ID |
| `S3_SECRET_ACCESS_KEY` | Vercel Backend | Yes | Backblaze B2 Application Key Secret |
| `S3_PRESIGN_EXPIRY_SECONDS` | Vercel Backend | No | `300` |
