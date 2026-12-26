# Phase 14C.0.5 — Owner Approval Gate & Decision Reconciliation
**Date:** 2026-12-26  
**Repository:** `FaizaSami0007/TenderLens-AI` (`main`, HEAD `bf9720d`)  
**Status:** **ALL DECISIONS `PENDING OWNER APPROVAL`**

---

## 1. Reconciliation of Previous Decision Registers (14C.0.1 – 14C.0.4)

| Phase | Register / Posture | Reconciliation Status |
|---|---|---|
| **14C.0.1** | Paid Small-Prod (`Neon Launch` + `Cloudflare R2` + `Vercel Pro`, `~$31–$47/mo`) | **Superseded** for academic pilot by 14C.0.2–14C.0.4 (`$0` zero-billing-risk mandate); retained as commercial upgrade reference |
| **14C.0.2** | Free-Tier (`Neon Free` + `Cloudflare R2 Free` + `Vercel Hobby`) | **Superseded** — Cloudflare R2 rejected in 14C.0.3 because R2 requires a payment card on file |
| **14C.0.3** | Zero-Billing-Risk (`Vercel Hobby` + `Neon Free` + `Backblaze B2 Free` + Local fallback) | **Confirmed & Refined** in 14C.0.4 |
| **14C.0.4** | Independent Evidence Audit of `Vercel Hobby + Neon Free + Backblaze B2 Free (private only)` | **Current Authoritative Baseline** — carried forward into this Approval Gate |

---

## 2. Proposed Decisions Requiring Owner Approval

### A. Hosting Architecture
- **Vercel Hobby** (`$0/mo`, no card, no auto-upgrade, no overages).
- Existing `vercel.json` multi-service architecture (`services.frontend` Vite + `services.backend` FastAPI).
- **Strictly non-commercial academic pilot only.**
- **Status:** **`PENDING OWNER APPROVAL`**

### B. Database
- **Neon Free** (`$0/mo`, no card, indefinite Free plan, hard-capped at `1 GB/project` and `100 CU-hrs/mo`).
- **PostgreSQL 17**, **AWS `ap-south-1` (Mumbai)** (if confirmed available on the owner's account).
- **Pooled runtime connection** (`-pooler`) + **direct connection** for Alembic migrations and `pg_dump`/`pg_restore`.
- **Status:** **`PENDING OWNER APPROVAL`**

### C. Private Document Storage
- **Backblaze B2 Free** (`$0/mo`, `10 GB` free storage, 3x monthly storage egress free, **no card required for private buckets only**).
- **Private bucket only** (public buckets prohibited; S3 Lifecycle Rules mandatory so retained versions/hide markers do not exhaust `10 GB`).
- Server-side B2 credentials only; browser-to-storage presigned uploads; no public bucket access.
- **Status:** **`PENDING OWNER APPROVAL`**

### D. Upload Design
- Preserve existing **`20 MB` PDF** requirement (`MAX_UPLOAD_MB = 20`).
- **Direct browser-to-B2 SigV4 presigned PUT** (mandatory to bypass Vercel Hobby's `4.5 MB` serverless payload cap).
- Short-lived presigned URLs, authenticated tenant ownership checks, backend completion & `%PDF-` / size / SHA-256 integrity verification.
- **Status:** **`PENDING OWNER APPROVAL`**

### E. Backup Posture
- **Pilot-only recovery posture** (non-critical academic pilot data only; not full commercial D-010 SLA).
- Encrypted `pg_dump -Fc` logical backups (via Neon direct URL) stored in B2 (`backups/db/`) or local `D:` drive with 30-day retention where safely achievable.
- Mandatory `pg_restore` test into a Neon branch before any production claim.
- **Status:** **`PENDING OWNER APPROVAL`**

### F. Billing Safeguards (Mandatory)
- No payment method attached; no paid plan activation; no automatic upgrades; no pay-as-you-go billing; no paid trial activation; no paid feature activation; no usage expansion that can create charges; no commercial customer onboarding under Hobby; stop using any provider immediately if zero-billing conditions change.
- **Status:** **`PENDING OWNER APPROVAL`**

### G. Local Fallback
- Existing **Windows host** (`Intel Core i5-8365U`, `15.75 GB` RAM, `102.35 GB` free on `D:`), PostgreSQL 17 (`127.0.0.1:5432`), FastAPI (`uvicorn`), React/Vite, `LocalStorageAdapter`, local encrypted backups.
- **Status:** **`PENDING OWNER APPROVAL`**

---

## 3. Five-Stage Explicit Approval Boundary

No stage automatically authorizes the next:
1. **Stage 1 — Architecture Approval:** Owner approves or rejects the proposed architecture and constraints in this gate.
2. **Stage 2 — Provider Account Setup:** Requires separate explicit owner authorization.
3. **Stage 3 — Credential Creation & Configuration:** Requires separate explicit owner authorization.
4. **Stage 4 — Phase 14C.1 Implementation:** Requires separate explicit authorization to modify runtime code and configuration.
5. **Stage 5 — Cloud Deployment:** Requires separate explicit deployment authorization.
