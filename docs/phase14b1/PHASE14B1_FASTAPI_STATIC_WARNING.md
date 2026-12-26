# Phase 14B.1 — FastAPI Static-File Collection Warning

**Date:** 2026-12-26  
**Observed Warning:** `Warning: FastAPI static file collection failed. Static files will not be served from the CDN.`

## Investigation & Result
- Inspected `backend/app/` for `StaticFiles` and `.mount(`: **0 matches**.
- `backend/` is a pure JSON/API service mounted at `/api/v1`; all static frontend assets (`dist/`) are built and served independently by the Vercel `frontend` service (`root: "frontend"`).
- **Conclusion:** The warning is emitted by Vercel's `@vercel/python` FastAPI build adapter when no backend static directory exists. It is **harmless**; no static-collection configuration exists to remove, and frontend assets should not be moved into `backend/`.
