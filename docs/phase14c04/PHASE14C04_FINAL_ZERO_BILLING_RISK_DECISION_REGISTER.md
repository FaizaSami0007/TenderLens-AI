# Phase 14C.0.4 — Final Zero-Billing-Risk Owner Decision Register
**Date:** 2026-12-26  
**Status:** All 16 decisions remain **`PENDING OWNER APPROVAL`**

| # | Dimension | Proposed Selection (Option A — Cloud Academic Pilot) | Option B (Self-Hosted Fallback) | Status |
|---|---|---|---|---|
| 1 | **Hosting architecture** | **Zero-Billing-Risk Cloud Pilot (Vercel + Neon + B2)** | Local Windows Self-Hosted | **PENDING OWNER APPROVAL** |
| 2 | **Database provider & plan** | **Neon Free** (`$0/mo`, `1 GB`, `100 CU-hrs/mo`) | Local PostgreSQL 17 | **PENDING OWNER APPROVAL** |
| 3 | **Database region** | **AWS `ap-south-1` (Mumbai)** | `127.0.0.1:5432` | **PENDING OWNER APPROVAL** |
| 4 | **Backend hosting** | **Vercel Hobby** (`services.backend`, FastAPI) | Local `uvicorn` (`127.0.0.1:8000`) | **PENDING OWNER APPROVAL** |
| 5 | **Frontend hosting** | **Vercel Hobby** (`services.frontend`, Vite) | Local Vite (`5173`) | **PENDING OWNER APPROVAL** |
| 6 | **Document storage** | **Backblaze B2 Free** (`10 GB`, private bucket, S3-compatible) | Local private disk | **PENDING OWNER APPROVAL** |
| 7 | **Upload architecture** | **Direct browser-to-B2 SigV4 presigned PUT (`<= 20 MB`)** | Local FastAPI multipart (`<= 20 MB`) | **PENDING OWNER APPROVAL** |
| 8 | **Backup location** | **Backblaze B2 private prefix (`backups/db/`)** | Local `D:` drive | **PENDING OWNER APPROVAL** |
| 9 | **Backup strategy** | **Encrypted `pg_dump -Fc` (direct URL) + B2 30d lifecycle** | Local encrypted `pg_dump -Fc` | **PENDING OWNER APPROVAL** |
| 10 | **Monthly financial exposure** | **`$0/month`** | **`$0/month`** | **PENDING OWNER APPROVAL** |
| 11 | **Payment-method requirement** | **None (0 cards attached; private B2 buckets only)** | **None** | **PENDING OWNER APPROVAL** |
| 12 | **Automatic billing risk** | **None (hard-capped / `403` / pause)** | **None** | **PENDING OWNER APPROVAL** |
| 13 | **Usage limit behaviour** | **Suspends/blocks (`403` / pause) instead of billing** | Local hardware bounds | **PENDING OWNER APPROVAL** |
| 14 | **Academic pilot restrictions** | **Non-commercial academic data only; Hobby fair-use** | PC must stay powered on for demos | **PENDING OWNER APPROVAL** |
| 15 | **Commercial production restrictions** | **Prohibited on Hobby; requires Vercel Pro + Neon Launch** | Not suitable for SaaS | **PENDING OWNER APPROVAL** |
| 16 | **D-010 status** | **Pilot-only posture (6h Neon PITR gap documented)** | Local `pg_dump` verified; single-disk risk | **PENDING OWNER APPROVAL** |
