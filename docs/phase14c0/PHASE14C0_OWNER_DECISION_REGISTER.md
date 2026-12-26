# Phase 14C.0 — Owner Decision Register

**Date:** 2026-12-26 (All items remain `PENDING OWNER APPROVAL`)

| Decision | Recommendation | Alternatives | Technical / Cost / Security Rationale | Status |
|---|---|---|---|---|
| **PostgreSQL Provider** | **Neon** | Supabase PostgreSQL, AWS Aurora | Built-in `-pooler` + direct URL, native PG17, branching, PITR, usage-based (`$0` Free -> `~$10–$25/mo` Launch) | **PENDING OWNER APPROVAL** |
| **PostgreSQL Region** | **AWS `ap-south-1` (Mumbai)** or **`eu-central-1` (Frankfurt)** | `us-east-1` | `ap-south-1` offers lowest latency for Pakistan SME users; co-locate Vercel Functions in matching region | **PENDING OWNER APPROVAL** |
| **Database Plan** | **Neon Free** (dev/preview) -> **Neon Launch / Scale** (prod) | Supabase Pro (`$25/mo`) | Scale provides 30-day PITR (`D-010`); Launch (`7`-day PITR) + scheduled `pg_dump` reduces cost | **PENDING OWNER APPROVAL** |
| **Object-Storage Provider** | **Cloudflare R2 Private Bucket** | Vercel Blob Private, Amazon S3, Supabase Storage | `10 GB/mo` free, `$0.015/GB-mo`, `$0` egress, `boto3` S3-compatible presigned PUT/GET for `20 MB` PDFs | **PENDING OWNER APPROVAL** |
| **Storage Region / Location** | **Automatic / APAC or EU Jurisdiction** (nearest to DB/Vercel) | Explicit S3 region | Minimizes PDF fetch latency during PyMuPDF extraction | **PENDING OWNER APPROVAL** |
| **Storage Plan** | **R2 Free Tier -> Pay-As-You-Go** | Vercel Blob usage-based | Zero monthly minimum; `$0` egress prevents download bill spikes | **PENDING OWNER APPROVAL** |
| **Expected Monthly Budget** | **`$0/mo` (Pilot)** / **`~$30–$46/mo` (Small Prod)** | `~$56–$125/mo` (Growing SME + Scale) | Includes Vercel Pro (`$20/mo` commercial) + Neon + R2 | **PENDING OWNER APPROVAL** |
| **Backup Strategy (`D-010`)** | **Neon PITR + Scheduled Encrypted `pg_dump` (30d) + R2 Versioning** | Provider backups only | Guarantees 30-day retention & independent restore testing | **PENDING OWNER APPROVAL** |
