# Phase 14C.0.2 — Executive Summary
**Date Checked:** 2026-12-26  
**Status:** Evaluation & Decision Register Revision Only — **PENDING OWNER APPROVAL**

## 1. Objective
Revise the TenderLens AI cloud infrastructure decision register to prioritize a **$0/month** academic pilot and development setup using legitimate provider free allowances:
- **PostgreSQL:** Neon Free (`$0/month`)
- **Private Object Storage:** Cloudflare R2 Free Allowance (`$0/month` within allowance)
- **Frontend & Backend:** Vercel Hobby (`$0/month`, strictly non-commercial / academic)

## 2. Overall Verdict
**PASS WITH CRITICAL CONSTRAINTS (Feasible for Academic Pilot; Not D-010 Production-Compliant)**

1. **Zero-Cost Feasibility ($0/month):** Achievable for an academic, non-commercial pilot if usage remains inside free quotas. Note that **Cloudflare R2 still requires a valid credit card on file** for account verification and overage billing even when monthly usage stays at `$0`.
2. **Mandatory Architectural Constraint (4.5 MB Vercel Hobby Limit):** Vercel Hobby caps Serverless Function request bodies at **4.5 MB** (the 20 MiB opt-in requires Vercel Pro + Fluid Compute + 4 GB memory). Because TenderLens AI supports **20 MB PDFs** (`MAX_UPLOAD_MB = 20`), Phase 14C.1 **must** implement client-side **direct-to-R2 presigned PUT uploads** rather than proxying PDFs through FastAPI.
3. **D-010 Recovery Gap (`RPO 24h`, `RTO 2h`, `30d` retention):** Neon Free provides only a **6-hour Instant Restore window (max 1 GB change history)**, and Cloudflare R2 lacks native S3-style object versioning. Therefore, **zero-cost native provider features alone do not satisfy D-010**. Safe pilot posture requires scheduled/manual encrypted `pg_dump -Fc` exports (via Neon's **direct** endpoint) stored in a separate private R2 prefix with a 30-day lifecycle policy or off-cloud archive, plus immutable UUID object keys.
4. **Commercial Boundary:** Vercel Hobby is strictly **non-commercial**. Any commercial use or SaaS customer onboarding requires upgrading Vercel to **Pro (`$20/month` per deploying seat)**.

## 3. Summary Cost Comparison
| Environment | Monthly Cost | Annual Cost | Notes |
|---|---|---|---|
| **Academic Pilot ($0 Target)** | **`$0/mo`** | **`$0/yr`** | Neon Free + R2 Free Allowance + Vercel Hobby (non-commercial, R2 card on file) |
| **Commercial Production (D-010 Compliant)** | **`~$31–$47/mo`** | **`~$372–$564/yr`** | Vercel Pro (`$20/mo`) + Neon Launch (`~$10–$25/mo`) + R2 (`$0–$1/mo`) + Domain (`~$1/mo`) |
