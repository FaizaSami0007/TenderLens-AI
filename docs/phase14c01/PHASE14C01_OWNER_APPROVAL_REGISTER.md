# Phase 14C.0.1 — Owner Approval Register

**Date:** 2026-12-26 (All choices remain `PENDING OWNER APPROVAL`)

| Decision | Recommended Choice | Alternatives | Status |
|---|---|---|---|
| **PostgreSQL provider** | **Neon** | Supabase PostgreSQL | **PENDING OWNER APPROVAL** |
| **PostgreSQL region** | **AWS `ap-south-1` (Mumbai)** (+ Vercel `bom1`) | `eu-central-1` (Frankfurt + `fra1`) | **PENDING OWNER APPROVAL** |
| **Database plan** | **Neon Free** (dev) -> **Neon Launch** (prod, lowest D-010 cost) | Neon Scale (`30d` PITR), Supabase Pro (`$25/mo`) | **PENDING OWNER APPROVAL** |
| **Storage provider** | **Cloudflare R2 Private Bucket** | Vercel Blob Private, Amazon S3 | **PENDING OWNER APPROVAL** |
| **Storage location** | **`apac` location hint** | `weur` hint or `eu` strict jurisdiction | **PENDING OWNER APPROVAL** |
| **Storage plan** | **R2 Free Tier -> Pay-As-You-Go** | Vercel Blob usage-based | **PENDING OWNER APPROVAL** |
| **Monthly budget** | **`~$31–$47/mo` (`~$372–$564/yr`) Small Prod** | `~$0–$1/mo` pilot / `~$57.50–$131/mo` Scale | **PENDING OWNER APPROVAL** |
| **Backup strategy** | **Neon Launch 7d PITR + Daily Encrypted `pg_dump` to R2 (30d) + R2 Versioning** | Neon Scale 30d native PITR | **PENDING OWNER APPROVAL** |
