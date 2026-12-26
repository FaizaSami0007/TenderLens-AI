# Phase 14C.0.2 — Vercel Hobby & Vercel Services Validation
**Provider:** Vercel (`https://vercel.com/docs/limits`, `https://vercel.com/docs/services`, `https://vercel.com/docs/functions/configuring-functions/memory`, `https://vercel.com/pricing`)  
**Date Checked:** 2026-12-26

## 1. Verified Hobby Plan Limits & Eligibility
| Dimension | Vercel Hobby Limit | Behavior / Commercial Requirement |
|---|---|---|
| **Price** | **`$0/month`** | Strictly **non-commercial, personal, learning, and academic** use only |
| **Commercial Eligibility** | **Prohibited on Hobby** | Commercial/business deployment requires **Vercel Pro (`$20/month` per deploying seat)** |
| **Vercel Services** | Supported for multi-service routing (`services` + `rewrites` in `vercel.json`) | Existing `frontend` (Vite) + `backend` (FastAPI) deployment already succeeds |
| **Function Duration** | **300 seconds (5 minutes)** (with Fluid Compute) | Terminates with `504 FUNCTION_INVOCATION_TIMEOUT` if exceeded |
| **Memory & CPU** | Fixed **2 GB RAM / 1 vCPU** | Custom memory/CPU (`4 GB` Performance) requires Pro/Enterprise |
| **Request Body Size Limit** | **4.5 MB hard limit** on Hobby | `20 MiB` beta opt-in (`VERCEL_SUPPORT_LARGE_REQUEST_BODY=1`) requires **Pro/Enterprise + Fluid Compute + 4 GB memory** |
| **Fast Data Transfer** | **100 GB / month** | Fair-use threshold; exceeding may result in temporary throttling/blocks |
| **Fast Origin Transfer** | **10 GB / month** | Fair-use threshold |
| **CDN Requests** | **1,000,000 / month** | Fair-use threshold |
| **Function Invocations** | **1,000,000 / month** | Fair-use threshold |
| **Active CPU / Provisioned Memory** | **4 CPU-hours/mo** / **360 GB-hours/mo** | Fair-use threshold; heavy CPU-bound PDF/AI loops must stay concise |

## 2. Critical Findings for TenderLens AI
1. **Academic Pilot Eligibility:** An academic/student pilot with no monetization or commercial client billing **qualifies** under Vercel Hobby's non-commercial terms.
2. **Mandatory Direct-to-R2 Upload Architecture (4.5 MB Limit):** Because Hobby strictly enforces a **4.5 MB** request body limit and TenderLens AI allows **20 MB PDFs**, uploading PDFs through FastAPI (`multipart/form-data`) will fail for files > 4.5 MB. Direct-to-R2 presigned PUT uploads are **mandatory** on Hobby.
3. **Active CPU Budget (4 CPU-hours/mo):** PyMuPDF text extraction, `python-docx` export, and deterministic compliance matching are fast per request, but bulk/repeated re-extraction of large PDFs should be bounded to stay well inside `4 CPU-hours/month`.
4. **Ephemeral Filesystem:** Vercel Functions have a read-only filesystem except `/tmp`; `LocalStorageAdapter` (`./storage/uploads`) is not durable on Vercel and must be replaced by R2 in Phase 14C.1.
