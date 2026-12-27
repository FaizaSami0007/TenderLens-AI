# Vercel Preview Deployment Runbook

**Rule:** Never point a Preview deployment at Production Neon PostgreSQL or Production Backblaze B2 buckets.

1. **Isolated Preview Resources:**
   - Create a separate **Neon branch** (e.g., `preview`) for `DATABASE_URL` / `DIRECT_DATABASE_URL`.
   - Create a separate **Backblaze B2 preview bucket** (e.g., `tenderlens-preview-docs`).
   - Generate a distinct Preview `JWT_SECRET_KEY`.
2. **Vercel Dashboard Preview Settings:**
   - Set `Root Directory` to repository root (empty) so root `vercel.json` Services applies.
   - Set `VITE_API_BASE_URL=/api/v1` for Preview.
   - Set `FRONTEND_ORIGIN` for Preview to the exact Preview HTTPS origin.
3. **Preview Smoke Verification (Synthetic Data Only):**
   - Verify `/api/v1/health/live` and `/api/v1/health/ready` return `200`.
   - Test registration, manual login, refresh rotation, tender creation, synthetic PDF upload, and cross-tenant `403` isolation.
