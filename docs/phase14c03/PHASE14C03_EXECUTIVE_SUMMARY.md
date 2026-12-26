# Phase 14C.0.3 — Executive Summary
**Date:** 2026-12-26  
**Status:** Research, Architecture Evaluation & Decision Register Only — **PENDING OWNER APPROVAL**

## 1. Mission
Re-evaluate TenderLens AI's cloud infrastructure under one non-negotiable owner requirement:
**THE PROJECT MUST BE COMPLETELY INDEPENDENT OF BILLING RISK.**

## 2. Overall Verdict
**PASS — Zero-Billing-Risk Architecture Identified (Cloudflare R2 Rejected)**

1. **Rejected — Billing Risk:** **Cloudflare R2** is **REJECTED** because Cloudflare requires a valid credit card / payment method on file to enable and use R2 (even within the 10 GB free tier) and operates as a usage-based pay-as-you-go service.
2. **Eligible Zero-Billing-Risk Cloud Stack (Option A — Recommended for Remote Academic Demo):**
   - **Frontend & Backend:** **Vercel Hobby** (`$0/mo`, no credit card, no auto-upgrade, no overage billing, non-commercial/academic eligible, `4.5 MB` request body limit).
   - **PostgreSQL 17:** **Neon Free** (`$0/mo`, no credit card, hard-capped at `1 GB` / `100 CU-hrs/mo`, `-pooler` + direct endpoint, `ap-south-1`).
   - **Private Object Storage:** **Backblaze B2 Free Tier** (`$0/mo`, **no credit card required**, `10 GB` private bucket, S3-compatible `boto3` API, SigV4 presigned PUT/GET URLs for `20 MB` PDFs, native object versioning + lifecycle rules, 3x monthly storage egress free).
   - *(Secondary Eligible Storage Alternative: **Supabase Free** Storage — no card, `1 GB` total, `50 MB` max file, signed URLs, pauses after 1 week of inactivity.)*
3. **Self-Hosted Academic Pilot (Option B — Recommended for In-Person / Offline Demo):** Existing Windows host (`15.75 GB` RAM, `i5-8365U`, `102.35 GB` free on `D:`), PostgreSQL 17 (`127.0.0.1:5432`), FastAPI, React, local private storage, and encrypted local `pg_dump -Fc` backups.
4. **20 MB PDF Upload Resolution:** Solved cleanly under Option A via **direct browser-to-B2 SigV4 presigned PUT uploads** (bypassing Vercel Hobby's `4.5 MB` serverless payload cap) or natively under Option B.
5. **D-010 Recovery Posture:** Neon Free (`6h` PITR) cannot natively satisfy `30d` retention; safe academic pilot posture uses scheduled/manual encrypted `pg_dump -Fc` exports (via Neon direct URL) stored in Backblaze B2 (`backups/db/`) or local `D:` drive with 30-day retention, restricted to non-critical pilot data.
