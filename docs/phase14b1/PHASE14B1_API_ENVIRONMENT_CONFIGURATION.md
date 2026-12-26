# Phase 14B.1 — API Environment Configuration

**Date:** 2026-12-26

| Mode | `VITE_API_BASE_URL` | Resolved `API_BASE_URL` | Behavior |
|---|---|---|---|
| Development (`isProd: false`) | Unset / blank | `http://localhost:8000/api/v1` | Local FastAPI dev workflow preserved |
| Production (`isProd: true`) | Unset / blank | `/api/v1` | Safe same-origin default for Vercel Services |
| Production (`isProd: true`) | `/api/v1` or `/api/v1/` | `/api/v1` | Normalized same-origin path |
| Production (`isProd: true`) | `https://api.example.com/api/v1` | `https://api.example.com/api/v1` | Explicit HTTPS URL supported |
| Production (`isProd: true`) | `http://...`, `https://localhost...`, `user:pass@...`, `/other` | **Throws Error** | Rejected at both build time (`vite.config.ts`) and runtime (`client.ts`) |

- No Vercel Dashboard environment variable is required for default same-origin `/api/v1` routing on Preview or Production (optional if an explicit `https://.../api/v1` override is ever desired).
