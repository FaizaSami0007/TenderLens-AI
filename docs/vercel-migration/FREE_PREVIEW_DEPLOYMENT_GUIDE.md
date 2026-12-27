# Free Preview Deployment Guide ($0 / No Credit Card)

1. **Neon Free:** Sign up (no card) → create PG 17 project + `preview` branch → copy pooled `DATABASE_URL` and direct `DIRECT_DATABASE_URL` (`?sslmode=require`).
2. **Backblaze B2 Free:** Sign up (no card) → create **private** preview bucket (`tenderlens-preview-docs`) + scoped Application Key → configure CORS on the bucket to allow `PUT` from your Vercel Preview origin.
3. **Vercel Hobby:** Clear `Root Directory` to repo root (`vercel.json` Services), set Preview env vars (`VITE_API_BASE_URL=/api/v1`, `STORAGE_BACKEND=s3`, `MAX_TOTAL_STORAGE_MB=9000`, `DATABASE_URL`, `JWT_SECRET_KEY`, `FRONTEND_ORIGIN`, `S3_*`).
4. **Migrate & Verify:** Run `alembic upgrade head` against Preview `DIRECT_DATABASE_URL`, deploy Preview, and verify `/api/v1/health/ready`, auth, small/large PDF upload, and cross-tenant isolation with synthetic data only.
