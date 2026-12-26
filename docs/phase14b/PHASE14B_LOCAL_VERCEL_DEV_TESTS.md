# Phase 14B — Local `vercel dev` Tests

**Date:** 2026-12-26  
**Status:** **NOT EXECUTED (CLI Unavailable / Timed Out)**

## Evidence
- `Get-Command vercel`: `VERCEL_CLI_INSTALLED: False` (Vercel CLI is not installed globally).
- `npx --yes vercel --version` + `npx --yes vercel dev --listen 127.0.0.1:3000`: timed out after 60s without output (`task-1987` cancelled).
- **Alternative Local Validation Executed:**
  - `backend/tests/test_vercel_services_config.py` verified root `vercel.json` schema invariants, rewrite order, and `backend/app/main.py` presence.
  - `from app.main import app` verified FastAPI import from `backend/`.
  - `VITE_API_BASE_URL=/api/v1 npm run build` verified frontend same-origin production build.
