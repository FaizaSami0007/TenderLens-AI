# Phase 14C.1C.1 — Vercel Configuration Handoff
**Status:** Not Applied (Vercel production settings untouched in Phase 14C.1C.1)

1. In Vercel Project Settings, ensure **Root Directory = `frontend`** (using `frontend/vercel.json`).
2. Add/update the **non-secret** frontend environment variable:
   ```text
   VITE_API_BASE_URL=https://<temporary-tunnel-host>/api/v1
   ```
3. **Never** add `DATABASE_URL`, `DIRECT_DATABASE_URL`, `JWT_SECRET_KEY`, or backend secrets to Vercel frontend variables.
4. Trigger a **new Vercel frontend build/deployment** whenever `VITE_API_BASE_URL` changes (Vite inlines `VITE_*` at build time).
5. Verify in browser DevTools Network tab that API calls target `https://<temporary-tunnel-host>/api/v1/...`.
