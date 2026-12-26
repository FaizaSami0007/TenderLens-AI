# Phase 14C.0.2 — Revised Owner Decision Register
**Date:** 2026-12-26  
**Target Posture:** Zero-Cost Academic Pilot (`$0/month` within free allowances)  
**Status:** All decisions remain **`PENDING OWNER APPROVAL`**

| Decision | Proposed Selection | Key Constraint / Note | Status |
|---|---|---|---|
| **PostgreSQL provider** | **Neon** | Native PG 17, `-pooler` + direct URL | **PENDING OWNER APPROVAL** |
| **Database plan** | **Neon Free** | `$0/mo`, 1 GB storage, 100 CU-hrs/mo, 5-min scale-to-zero, 6h PITR | **PENDING OWNER APPROVAL** |
| **Database version** | **PostgreSQL 17** | Matches existing SQLAlchemy/Alembic schema | **PENDING OWNER APPROVAL** |
| **Database region** | **AWS `ap-south-1` (Mumbai)** (or `eu-central-1` if preferred) | Co-located with Vercel `bom1` (Mumbai) | **PENDING OWNER APPROVAL** |
| **Object storage** | **Cloudflare R2** | S3-compatible `boto3`, `$0.00` egress | **PENDING OWNER APPROVAL** |
| **Storage plan** | **R2 Free monthly allowance** | `10 GB-mo`, `1M` Class A, `10M` Class B; **credit card required on file** | **PENDING OWNER APPROVAL** |
| **Bucket access** | **Private** | Presigned PUT/GET URLs only; no public access | **PENDING OWNER APPROVAL** |
| **Frontend / backend** | **Vercel Hobby** (subject to non-commercial eligibility) | 4.5 MB request body limit (requires direct-to-R2 uploads); commercial use requires **Pro (`$20/mo`)** | **PENDING OWNER APPROVAL** |
| **Monthly infrastructure target** | **`$0/month`** | Academic pilot within free allowances | **PENDING OWNER APPROVAL** |
| **Backup approach** | **Independent encrypted `pg_dump -Fc` to R2 (30d lifecycle) + branch restore test** | Required because Neon Free PITR is only 6h (D-010 gap documented for pilot) | **PENDING OWNER APPROVAL** |
