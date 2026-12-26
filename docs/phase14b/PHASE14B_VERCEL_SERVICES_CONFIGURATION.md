# Phase 14B — Vercel Services Configuration

**Date:** 2026-12-26  
**Authoritative Config:** `vercel.json` (repository root)

```json
{
  "$schema": "https://openapi.vercel.sh/vercel.json",
  "services": {
    "backend": {
      "root": "backend",
      "framework": "fastapi",
      "entrypoint": "app/main.py"
    },
    "frontend": {
      "root": "frontend",
      "framework": "vite",
      "installCommand": "npm ci",
      "buildCommand": "npm run build",
      "outputDirectory": "dist"
    }
  },
  "rewrites": [
    {
      "source": "/api/(.*)",
      "destination": {
        "service": "backend"
      }
    },
    {
      "source": "/(.*)",
      "destination": {
        "service": "frontend"
      }
    }
  ],
  "headers": [
    {
      "source": "/(.*)",
      "headers": [
        { "key": "X-Content-Type-Options", "value": "nosniff" },
        { "key": "X-Frame-Options", "value": "DENY" },
        { "key": "Referrer-Policy", "value": "strict-origin-when-cross-origin" }
      ]
    }
  ]
}
```

- **Service Names & Roots:** `backend` (`backend/`) and `frontend` (`frontend/`).
- **Rewrites:** `/api/(.*)` -> `backend` precedes catch-all `/(.*)` -> `frontend`, preserving `/api/v1` without stripping `/api`.
- **Bindings:** **No service bindings required** (`frontend` is a browser-side SPA calling `/api/v1` via public routing; `backend` calls PostgreSQL/storage directly).
- **Headers:** Reconciled with `frontend/vercel.json` (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, no conflicting values).
