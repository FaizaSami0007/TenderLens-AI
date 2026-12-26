# Phase 14C.1C — Vercel Proxy vs. Direct Tunnel Configuration

## 1. Current Repository Vercel State
- **Root `vercel.json`:** Configured for Vercel Services (`services.backend` + `services.frontend`).
- **`frontend/vercel.json`:** Configured for static Vite SPA (`rewrites: [{ "source": "/(.*)", "destination": "/index.html" }]` + security headers).

## 2. Two Routing Options Analyzed
| Aspect | Option 1: Vercel External Rewrite (`/api/v1/:path*`) | Option 2: Direct Tunnel (`VITE_API_BASE_URL=https://<tunnel>.trycloudflare.com/api/v1`) — **Recommended for 20 MB PDFs** |
|---|---|---|
| **Browser Origin** | Same-origin (`*.vercel.app`) | Cross-origin (`*.vercel.app` -> `*.trycloudflare.com`) |
| **Max Upload Size** | **`4.5 MB`** (Vercel Hobby proxy/routing cap) | **`20 MB`** (Cloudflare Quick Tunnel `100 MB` cap + FastAPI `20 MB` cap) |
| **Proxy Timeout** | `120s` Vercel external rewrite cap | Direct to Cloudflare/FastAPI |
| **Auth / Cookies** | `SameSite=Lax` works | `SameSite=None; Secure` + `FRONTEND_ORIGIN` CORS (already implemented in `auth.py` & `config.py`) |
| **URL Change Update** | Edit `frontend/vercel.json` destination & redeploy | Update `VITE_API_BASE_URL` in Vercel Env Vars & redeploy |

## 3. Caching Protection
- `backend/app/main.py` now sets `Cache-Control: no-store` on all `/api/v1/*` responses to prevent proxy/CDN caching of authenticated JSON or presigned/document responses.
