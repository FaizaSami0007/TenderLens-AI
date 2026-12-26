# Phase 14C.1C — Executive Summary
**Date:** 2026-12-26  
**Architecture:** Vercel React Frontend + Cloudflare Quick Tunnel + Laptop FastAPI + Local PostgreSQL 17  
**Status:** **`PASS — ADAPTATION & OFFLINE VERIFICATION COMPLETE`** *(Live tunnel & Vercel production update require manual owner execution)*

## 1. Key Findings & Decisions
- **Scope Change:** Neon and Backblaze B2 are **removed from the active academic pilot scope** (historical decision records in `docs/phase14c01/`–`docs/phase14c1b0/` are preserved).
- **Existing Deployment Finding:** Root `vercel.json` currently uses **Vercel Services** (`services.backend` + `services.frontend`), while `frontend/vercel.json` uses static SPA rewrites. For Phase 14C.1C, the Vercel project should deploy **`frontend/`** only (Root Directory = `frontend`) so API requests route to the laptop FastAPI backend instead of Vercel Serverless Python.
- **Same-Origin Rewrite vs. Direct Tunnel URL (`20 MB` PDF Finding):**
  - Vercel external rewrites (`/api/v1/:path*` -> `https://<tunnel>.trycloudflare.com/api/v1/:path*`) preserve same-origin cookies, **but** standard Vercel routing/Hobby enforces a **`4.5 MB` body limit** and **`120s` proxy timeout**.
  - **Direct Tunnel Mode (`VITE_API_BASE_URL=https://<tunnel>.trycloudflare.com/api/v1`)** routes `Browser -> Cloudflare Quick Tunnel (100 MB cap) -> Laptop FastAPI (20 MB cap)` cleanly, preserving full **20 MB PDF uploads** while leveraging existing `SameSite=None; Secure` refresh cookies and `FRONTEND_ORIGIN` CORS.
- **Backend Hardening Implemented:** Added `Cache-Control: no-store` on all `/api/v1/*` responses (`backend/app/main.py`), added `backend/tests/test_tunnel_proxy_readiness.py`, and created `scripts/start_local_pilot.ps1`.
