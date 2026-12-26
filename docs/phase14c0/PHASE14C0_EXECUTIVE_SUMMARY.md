# Phase 14C.0 — Executive Summary

**Phase:** 14C.0 — Cloud PostgreSQL & Private Object Storage Provider Evaluation, Cost Analysis and Owner Approval  
**Date:** 2026-12-26  
**Overall Verdict:** **PASS WITH ISSUES** (Evaluation complete; all provider selections remain `PENDING OWNER APPROVAL`, and no cloud resources were created)

## Summary of Recommendations
- **Preferred Cloud PostgreSQL:** **Neon** (PostgreSQL 17, built-in PgBouncer `-pooler` for serverless runtime + direct endpoint for Alembic migrations, native WAL PITR up to 30 days on Scale / 7 days on Launch, AWS `ap-south-1` / `eu-central-1` / `us-east-1` regions, usage-based pricing with no monthly minimum). Second-best: **Supabase PostgreSQL**.
- **Preferred Private Object Storage:** **Cloudflare R2 Private Bucket** (`boto3` S3-compatible, `10 GB/mo` free tier, `$0.015/GB-mo` transitioning to `$0.0185/GB-mo` in 2027, **`$0` egress**, native presigned PUT/GET URLs to bypass Vercel's `4.5 MB` function payload limit for `20 MB` PDFs). Second-best: **Vercel Blob Private Store**.
- **Existing Codebase Readiness:** `StorageAdapter` (`base.py`) already abstracts persistence cleanly; `session.py` (`pool_size=5, max_overflow=10`) must be updated to `NullPool` (with pooled runtime URL + separate direct migration URL) in Phase 14C.1, and `company_documents.py` / `tender_documents.py` (`20 MB` multipart uploads) need a presigned direct upload/download flow in Phase 14D.
