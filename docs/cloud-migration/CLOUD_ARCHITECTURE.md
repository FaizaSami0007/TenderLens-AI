# TenderLens AI — Cloud Architecture

**Status:** Implemented locally; external provisioning pending owner approval.

## 1. Target Laptop-Independent Architecture

```text
USERS (Browser)
   │  HTTPS
   ▼
VERCEL (React + TypeScript + Vite SPA)
   │  HTTPS (VITE_API_BASE_URL=https://<hosted-api>/api/v1)
   ▼
RENDER WEB SERVICE (FastAPI Docker Container, Python 3.12)
   ├──► NEON POSTGRESQL 17 (Pooled runtime URL + Direct migration/backup URL)
   └──► BACKBLAZE B2 (Private S3-compatible bucket via S3StorageAdapter)
```

## 2. Preserved Architectural Decisions
- **Modular Monolith:** FastAPI remains the single backend service (`/api/v1`). No microservices, Redis, or Kubernetes.
- **Deterministic-only AI:** `GEMINI_API_KEY` remains unset; deterministic extraction, compliance, and proposal workflows remain intact.
- **Zero Laptop Dependency:** No Cloudflare Quick Tunnel, no local FastAPI process, and no local PostgreSQL 17 dependency in production.
- **Local Rollback Preserved:** Existing Windows PostgreSQL 17, `LocalStorageAdapter`, and `scripts/start_local_pilot.ps1` remain untouched.
