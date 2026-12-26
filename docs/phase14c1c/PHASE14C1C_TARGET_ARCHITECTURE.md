# Phase 14C.1C — Target Architecture

```
Browser
  ├─ Static SPA (HTML/JS/CSS) ──> Vercel Hobby (frontend/, frontend/vercel.json)
  └─ API & 20 MB PDF Uploads  ──> HTTPS Cloudflare Quick Tunnel (*.trycloudflare.com, 100 MB cap)
                                      └─> Laptop FastAPI (127.0.0.1:8000, LocalStorageAdapter)
                                            └─> Local PostgreSQL 17 (127.0.0.1:5432, tenderlens_app)
```

- **Zero Additional Cloud Accounts:** Cloudflare Quick Tunnel (`trycloudflare.com`) requires no Cloudflare account and no payment method.
- **Database Isolation:** PostgreSQL 17 remains bound strictly to `127.0.0.1:5432` and `[::1]:5432`; only FastAPI (`127.0.0.1:8000`) is exposed through the outbound tunnel.
- **Academic Pilot Availability:** Backend is active only when the owner's Windows laptop is powered on and `uvicorn` + `cloudflared` are running.
