# Phase 14B.1 — Executive Summary

**Phase:** 14B.1 — Vercel Services Build Failure, Environment Configuration and Warning Remediation  
**Date:** 2026-12-26  
**Overall Verdict:** **PASS WITH ISSUES**

## Summary
- **Vercel Build Failure Resolved:** Updated `frontend/src/lib/api/env.ts` (`SAME_ORIGIN_PROD_API_BASE_URL = "/api/v1"`) so production builds (`npm run build`) default safely to same-origin `/api/v1` when `VITE_API_BASE_URL` is unset, while continuing to reject `http://`, `localhost`, embedded credentials, and malformed URLs. Both `npm run build` (no env var) and `VITE_API_BASE_URL=/api/v1 npm run build` succeeded with `0` `localhost:8000` hits in `dist/`.
- **Warnings Classified:**
  - FastAPI static-file warning: **Harmless** (`backend/app` has zero `StaticFiles` mounts; frontend is served by the Vercel `frontend` service).
  - `npm warn Unknown env config "cache-dir"`: Originates from Vercel's build container environment, **not** in this repository.
  - `eslint@9.39.5` deprecated: Latest 9.x `maintenance` release; preserved to avoid an unnecessary major v9 -> v10 migration.
  - `esbuild@0.25.12` `allowScripts` warning: Transitive dependency of `vite@6.4.6` in Vercel's npm 11+ container; `npm ci` works cleanly.
- **Verdict (`PASS WITH ISSUES`):** Local builds and all tests (`38/38` backend, `33/33` frontend) pass; live Vercel cloud build/CLI validation awaits Vercel deployment.
