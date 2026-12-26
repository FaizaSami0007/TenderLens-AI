# Deployment Architecture (Revised `D-009` — Phase 12E)

## Approved Target Topology
- **Frontend:** React + Vite SPA on Vercel (`frontend/vercel.json`, `VITE_API_BASE_URL=https://<owner-controlled-api-domain>/api/v1`)
- **Backend:** Owner-managed FastAPI + Uvicorn server (single instance initially) behind HTTPS reverse proxy / tunnel
- **Database:** Owner-managed PostgreSQL 17 (private/local bind ONLY; port 5432 never exposed publicly)
- **Private File Storage:** `LocalStorageAdapter` (`UPLOAD_DIR`) on persistent private disk attached to the owner-managed backend host
- **AI Provider (`D-007`):** Deterministic-only initial launch (Gemini disabled)

```mermaid
flowchart LR
  U[User Browser] -->|HTTPS| V[Vercel Frontend SPA]
  U -->|HTTPS API + Strict CORS| RP[HTTPS Reverse Proxy / Tunnel]
  RP -->|HTTP Local| BE[Owner-Managed FastAPI Backend]
  BE -->|Private / Localhost 5432| PG[(Owner-Managed PostgreSQL 17)]
  BE -->|Private Disk I/O| ST[(Persistent Private Disk UPLOAD_DIR)]
```

## Phase 12G Connectivity & Hardening Notes
- **Recommended Ingress:** Secure outbound tunnel (Option B) for Windows/CG-NAT hosts, or HTTPS reverse proxy (Option A) on static-IP VPS, forwarding to FastAPI bound on `127.0.0.1:8000`.
- **Hardening:** Backend `APP_ENV=production` validates HTTPS-only non-wildcard `FRONTEND_ORIGIN` and emits `X-Content-Type-Options`, `X-Frame-Options`, and `Referrer-Policy` headers. See `phase12g-connectivity-assessment.md`, `phase12g-network-security.md`, and `phase12g-backend-hardening.md`.
