# Phase 14C.0.3 — 20 MB PDF Upload & Private Storage Assessment

## 1. The 4.5 MB Serverless Constraint
Vercel Hobby enforces a hard **4.5 MB** request body size limit on Serverless Functions (the 20 MiB opt-in requires Vercel Pro + Fluid Compute + 4 GB memory). TenderLens AI's `MAX_UPLOAD_MB` is **20 MB** (`backend/app/core/config.py`).

## 2. Evaluated Upload Approaches (Zero Billing Risk)
| Approach | Max Size | Works on Vercel Hobby? | Security & Integrity |
|---|---|---|---|
| **1. Direct Browser-to-B2 SigV4 Presigned PUT (Recommended for Option A)** | **20 MB** (or up to B2's multi-GB limit) | **Yes** (bypasses 4.5 MB Vercel limit) | JWT + tenant membership verified before issuing short-lived `PutObject` URL; completion endpoint runs `%PDF-` magic-byte, size `<= 20 MB`, and SHA-256 checks |
| **2. Backend Upload via Render Free** | > 4.5 MB | N/A (replaces Vercel backend) | Introduces 15-minute spin-down / ~1 min cold starts and splits origin from Vercel frontend |
| **3. Local / Self-Hosted Upload (Option B)** | **20 MB** | N/A (local `uvicorn`) | Existing `LocalStorageAdapter` + `validate_pdf_upload` works unmodified |
| **4. Reduce Pilot Limit to 4 MB** | **4 MB** | Yes | **Not recommended** while direct-to-B2 presigned PUT preserves the full 20 MB requirement |

## 3. Security Controls Preserved
- Private Backblaze B2 bucket (`private` ACL, no public-read).
- Server-only B2 application keys stored in Vercel backend environment variables.
- Short-lived SigV4 presigned `GetObject` URLs issued only after tenant authorization.
- Immutable UUID object keys (`<company_id>/<document_uuid>.pdf`) + B2 native object versioning.
