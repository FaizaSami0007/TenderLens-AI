# Phase 13A — Cloudflare Tunnel Architecture Preparation

**Phase:** 13A — Secure Outbound Tunnel Implementation Preparation & Preflight  
**Selected Connectivity:** Option B — Cloudflare Tunnel (`cloudflared`) (Preparation Only)  
**Target Topology:** `User Browser -> Vercel Frontend -> HTTPS Cloudflare Edge -> Cloudflare Tunnel -> 127.0.0.1:8000 FastAPI -> 127.0.0.1:5432 PostgreSQL`

## 1. Architecture & Trust Boundaries

```mermaid
flowchart LR
  B[User Browser] -->|HTTPS TLS 1.2+| V[Vercel Frontend SPA]
  B -->|HTTPS + Bearer/Cookie + CORS| CF[Cloudflare Edge]
  CF -->|Outbound Encrypted Tunnel| CFD[cloudflared on Owner Host]
  CFD -->|HTTP 127.0.0.1:8000| API[FastAPI Backend]
  API -->|127.0.0.1:5432| PG[(PostgreSQL 17)]
  API -->|Private Disk I/O| ST[(UPLOAD_DIR)]
```

### Trust Boundaries
1. **Browser -> Vercel & Cloudflare Edge:** Untrusted public internet; protected by HTTPS TLS, Vercel security headers/CSP, and Cloudflare edge filtering.
2. **Cloudflare Edge -> `cloudflared`:** Encrypted outbound-only tunnel initiated from the owner host; **no inbound router/firewall ports opened**.
3. **`cloudflared` -> FastAPI (`127.0.0.1:8000`):** Loopback-only HTTP on the owner host; routes **only** `api.<owner-domain>` to `127.0.0.1:8000`.
4. **FastAPI -> PostgreSQL (`127.0.0.1:5432`) & `UPLOAD_DIR`:** Never exposed to `cloudflared` or public routes; all data/document access requires FastAPI JWT authentication and `company_id` tenant authorization.

## 2. Failure Points
- **Host sleep/shutdown or Windows reboot:** Stops `cloudflared`, FastAPI, or PostgreSQL -> frontend receives `502`/`503` or `BACKEND_UNAVAILABLE`.
- **ISP outage:** Drops outbound tunnel -> Cloudflare returns `502`/`530`; frontend surfaces `BACKEND_UNAVAILABLE`.
- **PostgreSQL unavailable:** FastAPI `/api/v1/health` returns `503` (`degraded`).
