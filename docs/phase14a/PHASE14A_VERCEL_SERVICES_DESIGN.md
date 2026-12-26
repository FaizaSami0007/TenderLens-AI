# Phase 14A — Vercel Services Design

**Date:** 2026-12-26

## 1. Proposed Service Topology
- **Project:** Single Vercel project using root `vercel.json`.
- **Services:**
  - `backend`: `root: "backend"`, `framework: "fastapi"`, `entrypoint: "app/main.py"`.
  - `frontend`: `root: "frontend"`, `framework: "vite"`, `installCommand: "npm ci"`, `buildCommand: "npm run build"`, `outputDirectory: "dist"`.
- **Public Rewrites (Specific -> Catch-all):**
  1. `/api/(.*)` -> `{ "service": "backend" }` (preserves `/api/v1/...` prefix on FastAPI)
  2. `/(.*)` -> `{ "service": "frontend" }` (SPA routes)
- **Top-Level Security Headers:** `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`.

## 2. Service Binding Assessment
**No service bindings required for the current architecture.**
- The React `frontend` executes in the user's browser and calls `/api/v1` via the same-origin `/api/(.*)` public rewrite. Browser code cannot consume server-side Vercel binding environment variables, and bindings do not resolve during static builds or middleware.
- `backend` connects to cloud PostgreSQL (`DATABASE_URL`) and private object storage via provider SDK/credentials, not another Vercel service.
