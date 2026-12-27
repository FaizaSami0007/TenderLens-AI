# Vercel Final Environment Variable Matrix

| Variable | Scope | Secret? | Required? | Purpose / Validation |
|---|---|---|---|---|
| `VITE_API_BASE_URL` | Frontend | No | Yes | `/api/v1` (same-origin Vercel Services) |
| `VERCEL` | Backend | No | Auto | Set to `"1"` by Vercel; triggers `NullPool` |
| `APP_ENV` | Backend | No | Yes | `"production"` |
| `DEBUG` | Backend | No | Yes | `"false"` |
| `DB_POOL_MODE` | Backend | No | Optional | `"auto"` (resolves to `nullpool` on Vercel) |
| `DATABASE_URL` | Backend | Yes | Yes | Neon pooled `-pooler` PG 17 URL (`?sslmode=require`) |
| `DIRECT_DATABASE_URL` | Backend / Migration | Yes | Yes | Neon direct non-pooler URL (`alembic upgrade head`) |
| `JWT_SECRET_KEY` | Backend | Yes | Yes | >= 32-char random secret |
| `FRONTEND_ORIGIN` | Backend | No | Yes | `https://tenderlens-ai-eight.vercel.app` (or Preview URL) |
| `STORAGE_BACKEND` | Backend | No | Yes | `"s3"` (prod refuses local-disk fallback) |
| `S3_ENDPOINT_URL` | Backend | No | Yes | HTTPS Backblaze B2 S3 endpoint |
| `S3_REGION` | Backend | No | Yes | Backblaze B2 region (e.g. `us-west-004`) |
| `S3_BUCKET_NAME` | Backend | No | Yes | Private Backblaze B2 bucket name |
| `S3_ACCESS_KEY_ID` | Backend | Yes | Yes | Scoped Backblaze B2 Application Key ID |
| `S3_SECRET_ACCESS_KEY` | Backend | Yes | Yes | Scoped Backblaze B2 Application Key Secret |
| `S3_PRESIGN_EXPIRY_SECONDS` | Backend | No | Optional | `300` (bounded 30–3600s) |
