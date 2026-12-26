# Phase 14C.0.1 — Executive Summary

**Phase:** 14C.0.1 — Final Cloud Provider Selection, Budget Approval and Architecture Decision Record  
**Date:** 2026-12-26  
**Overall Verdict:** **PASS WITH ISSUES** (Decision package complete; all choices remain `PENDING OWNER APPROVAL`, and no cloud resources were created)

## Summary of Final Recommendations
- **PostgreSQL:** **Neon** (`Free` for dev/preview -> `Launch` + daily encrypted `pg_dump` to R2 for 30-day `D-010` retention in small production; `Scale` optional for SOC 2 / 30d native PITR).
- **Private Object Storage:** **Cloudflare R2 Private Bucket** (`Free Tier` -> Pay-As-You-Go, `$0` egress, `boto3` S3-compatible presigned PUT/GET for `20 MB` PDFs).
- **Co-Located Region:** **AWS `ap-south-1` (Mumbai)** on Neon + **Vercel `bom1` (Mumbai)** + **R2 `apac` location hint** (Alternative: `eu-central-1` / `fra1` / `weur` or `eu` jurisdiction).
- **Recommended Starting Monthly Budget:** **`~$31–$47/mo`** (`~$372–$564/yr`) for small commercial production (Vercel Pro `$20/mo` + Neon Launch `~$10–$25/mo` + R2 `$0–$1/mo` + Domain `~$1/mo`), or **`~$0–$1/mo`** during non-commercial pilot.
