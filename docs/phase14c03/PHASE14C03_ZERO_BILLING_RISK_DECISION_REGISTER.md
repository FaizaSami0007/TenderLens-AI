# Phase 14C.0.3 — Zero-Billing-Risk Owner Decision Register
**Date:** 2026-12-26  
**Target Posture:** Strict Zero-Billing-Risk Academic Pilot (`$0/month`, no payment card)  
**Status:** All decisions remain **`PENDING OWNER APPROVAL`**

| Decision | Proposed Selection (Option A — Cloud Pilot) | Option B (Self-Hosted Fallback) | Status |
|---|---|---|---|
| **Selected database provider** | **Neon** | Local PostgreSQL 17 | **PENDING OWNER APPROVAL** |
| **Database hosting model** | **Neon Free** (`$0/mo`, hard-capped `1 GB` / `100 CU-hrs`) | Local Windows `postgresql-x64-17` | **PENDING OWNER APPROVAL** |
| **Database version** | **PostgreSQL 17** | PostgreSQL 17 | **PENDING OWNER APPROVAL** |
| **Database location** | **AWS `ap-south-1` (Mumbai)** | `127.0.0.1:5432` | **PENDING OWNER APPROVAL** |
| **Backend hosting** | **Vercel Hobby** (Vercel Services `/api/*`) | Local `uvicorn` (`127.0.0.1:8000`) | **PENDING OWNER APPROVAL** |
| **Frontend hosting** | **Vercel Hobby** (Vercel Services `/*`) | Local Vite dev/preview (`5173`) | **PENDING OWNER APPROVAL** |
| **Document storage** | **Backblaze B2 Free Tier** (`10 GB`, private, S3-compatible) | Local private disk (`./storage/uploads`) | **PENDING OWNER APPROVAL** |
| **Backup location** | **Backblaze B2 private prefix (`backups/db/`)** | Local `D:` encrypted backup folder | **PENDING OWNER APPROVAL** |
| **Backup mechanism** | **Encrypted `pg_dump -Fc` (Neon direct URL) + 30d lifecycle + B2 versioning** | Scheduled local encrypted `pg_dump -Fc` | **PENDING OWNER APPROVAL** |
| **Upload architecture** | **Direct browser-to-B2 SigV4 presigned PUT (`20 MB` PDFs)** | Local FastAPI multipart upload (`20 MB`) | **PENDING OWNER APPROVAL** |
| **Monthly cost exposure** | **`$0/month`** | **`$0/month`** | **PENDING OWNER APPROVAL** |
| **Payment-method requirements** | **None (0 cards attached)** | **None** | **PENDING OWNER APPROVAL** |
| **Automatic billing exposure** | **Impossible (hard-capped free tiers)** | **Impossible** | **PENDING OWNER APPROVAL** |
| **Commercial restrictions** | **Vercel Hobby strictly non-commercial / academic** | Local academic use only | **PENDING OWNER APPROVAL** |
| **Recovery limitations** | **Pilot-only (6h Neon PITR; not full D-010 SLA)** | Single-machine availability | **PENDING OWNER APPROVAL** |
