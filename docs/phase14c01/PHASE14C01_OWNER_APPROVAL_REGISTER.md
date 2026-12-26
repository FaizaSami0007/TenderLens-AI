# Phase 14C.0.1 / 14C.0.2 — Owner Approval Register

**Date:** 2026-12-26 (Revised in Phase 14C.0.2 for `$0/month` Academic Pilot; all choices remain **`PENDING OWNER APPROVAL`**)

| Decision | Proposed Selection (Phase 14C.0.2) | Alternatives / Commercial Upgrade | Status |
|---|---|---|---|
| **PostgreSQL provider** | **Neon** | Supabase PostgreSQL | **PENDING OWNER APPROVAL** |
| **Database plan** | **Neon Free** (`$0/mo`, 1 GB, 100 CU-hrs, 6h PITR) | Neon Launch (`~$10–$25/mo`, 7d PITR) / Scale (`30d` PITR) | **PENDING OWNER APPROVAL** |
| **Database version** | **PostgreSQL 17** | — | **PENDING OWNER APPROVAL** |
| **Database region** | **AWS `ap-south-1` (Mumbai)** (best suitable officially available region) | `eu-central-1` (Frankfurt) / `ap-southeast-1` (Singapore) | **PENDING OWNER APPROVAL** |
| **Object storage** | **Cloudflare R2** | Vercel Blob Private, Amazon S3 | **PENDING OWNER APPROVAL** |
| **Storage plan** | **Free monthly allowance** (`10 GB-mo`, `1M` Class A, `10M` Class B; card on file required) | R2 Pay-As-You-Go (`$0.015/GB-mo` -> `$0.0185/GB-mo`) | **PENDING OWNER APPROVAL** |
| **Bucket access** | **Private** (presigned PUT/GET URLs only) | — | **PENDING OWNER APPROVAL** |
| **Frontend / backend** | **Vercel Hobby** (`$0/mo`, subject to non-commercial academic eligibility; 4.5 MB body limit) | **Vercel Pro (`$20/mo` per seat)** for commercial use | **PENDING OWNER APPROVAL** |
| **Monthly infrastructure target** | **`$0/month`** (Academic Pilot) | `~$31–$47/mo` (`~$372–$564/yr`) Small Commercial Prod | **PENDING OWNER APPROVAL** |
| **Backup approach** | **Independent encrypted `pg_dump -Fc` to R2 (30d lifecycle) + branch restore test** (pilot gap documented vs D-010) | Neon Launch 7d PITR + automated daily encrypted `pg_dump` to R2 (30d) | **PENDING OWNER APPROVAL** |
