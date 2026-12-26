# Phase 14C.0.3 — Provider Research & Billing-Risk Evaluation
**Date Verified:** 2026-12-26

## 1. Existing Providers Re-Evaluated
| Provider | Card Required? | Auto-Upgrade / Overages? | Hard Cap? | Classification | Key Evidence & Notes |
|---|---|---|---|---|---|
| **Neon Free** (`neon.com/pricing`, `neon.com/docs/introduction/plans`) | **No** | **No** | **Yes** (`1 GB` storage, `100 CU-hrs/mo`) | **ELIGIBLE — ZERO BILLING RISK** | Writes fail at `1 GB`; compute suspends at `100 CU-hrs`. PG 17, `ap-south-1`, `-pooler` + direct URL, 6h PITR. |
| **Cloudflare R2** (`developers.cloudflare.com/r2/pricing/`) | **Yes** (card/payment profile mandatory) | **Yes** (usage-based overages beyond 10 GB / 1M Class A / 10M Class B) | **No** (pay-as-you-go) | **`REJECTED — BILLING RISK`** | Fails Criteria #1, #2, #4, #5. Cannot provision R2 without attaching a payment method. |
| **Vercel Hobby** (`vercel.com/docs/limits`, `vercel.com/pricing`) | **No** | **No** (pauses/throttles on fair-use limits) | **Yes** (fair-use blocks; `4.5 MB` body limit) | **ELIGIBLE — ZERO BILLING RISK** *(non-commercial only)* | Supports Vercel Services (`frontend` + `backend`). Commercial use requires Pro (`$20/mo`). |

## 2. Alternative Providers Evaluated
| Provider | Role | Card Required? | Overages / Auto-Upgrade? | Technical Fit | Classification |
|---|---|---|---|---|---|
| **Backblaze B2 Free Tier** (`backblaze.com/b2/cloud-storage-pricing.html`, `backblaze.com/docs/cloud-storage-s3-compatible-api`) | Private Object Storage | **No** (free 10 GB tier without card) | **No** without card (pay-as-you-go requires adding a card) | `10 GB` storage, S3-compatible `boto3`, private buckets, SigV4 presigned PUT/GET, native versioning & lifecycle rules, 3x storage egress free | **ELIGIBLE — ZERO BILLING RISK** |
| **Supabase Free** (`supabase.com/pricing`, `supabase.com/docs/guides/storage`) | PostgreSQL 17 + Private Storage | **No** | **No** (returns HTTP 402/errors at limit) | PG 17, `500 MB` DB, `1 GB` storage, `50 MB` max file, signed URLs; **pauses after 1 week of inactivity** | **ELIGIBLE — ZERO BILLING RISK** *(secondary)* |
| **Render Free** (`render.com/docs/free`) | FastAPI Backend | **No** | **No** (suspends for month at limit) | Python/FastAPI supported; **15-min spin down (~1 min cold start)** | **ELIGIBLE — ZERO BILLING RISK** *(inferior to Vercel Hobby)* |
| **GitHub Pages** (`docs.github.com/en/pages`) | Static Frontend | **No** (public repos only) | **No** | **Static only** (no FastAPI), private repos require paid GitHub plan, no sensitive/SaaS hosting | **REJECTED — INCOMPATIBLE** |
