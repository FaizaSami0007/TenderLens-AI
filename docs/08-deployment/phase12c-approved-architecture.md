# Phase 12C Approved Architecture (`D-007` – `D-010`, 2026-12-26)

## Authoritative Decisions
1. **D-007 (Accepted — Deterministic-Only Initial Launch):** Gemini is not activated; `GEMINI_API_KEY` is not required. Deterministic PyMuPDF extraction, PostgreSQL `tsvector` retrieval, candidate evidence matching, `BR-004` compliance review, and 13-section deterministic proposal drafting + `.docx` export are active. AI generation endpoints/UI clearly report `503` / `provider_unavailable`.
2. **D-008 (Accepted — Single-Instance Persistent Private Disk):** Single Render backend instance with durable persistent private disk mounted at `UPLOAD_DIR` (e.g., `/var/data/uploads`). Multi-instance scaling and distributed object storage are out of scope for the initial release.
3. **D-009 (Target Architecture Approved; Provisioning Not Authorized):** Vercel (frontend) → Render single instance + persistent disk (backend) → Managed PostgreSQL 17.
4. **D-010 (Approved Policy Targets):** `RPO = 24h`, `RTO = 2h`, `Retention = 30 days` covering both PostgreSQL and uploaded documents (subject to implementation & end-to-end recovery verification).

```mermaid
flowchart LR
  U[User Browser] -->|HTTPS| V[Vercel SPA]
  U -->|HTTPS + Bearer/Cookie| R[Render Single Backend Instance]
  R -->|SSL/TLS sslmode=require| PG[(Managed PostgreSQL 17)]
  R -->|Private I/O| D[(Render Persistent Disk /var/data/uploads)]
```
