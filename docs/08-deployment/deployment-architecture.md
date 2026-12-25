# Deployment Architecture (Phase 12)

## Candidate Topology
- **Frontend:** React + Vite SPA on Vercel (`frontend/vercel.json`)
- **Backend:** FastAPI + Uvicorn container on Render or equivalent (`backend/Dockerfile`)
- **Database:** Managed PostgreSQL 17 with SSL (`?sslmode=require`)
- **Private File Storage:** `StorageAdapter` (`LocalStorageAdapter` on persistent private disk for single-instance, or S3/R2 once `ADR-008` is approved)
- **AI Provider (Optional):** Gemini API (`ADR-007` remains Proposed; application runs in deterministic-only mode when unset)

```mermaid
flowchart LR
  U[User Browser] -->|HTTPS| FE[Frontend Host / Vercel]
  U -->|HTTPS + Bearer/Cookie| BE[FastAPI Backend / Render]
  BE -->|SSL/TLS| PG[(Managed PostgreSQL 17)]
  BE -->|Private I/O| ST[(Private Storage / ADR-008)]
  BE -.->|Optional if ADR-007 Approved| AI[Gemini API]
```
