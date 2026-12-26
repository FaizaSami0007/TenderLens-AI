# Phase 14A — Private Cloud Object Storage Comparison

**Date:** 2026-12-26  
**Recommendation:** **Cloudflare R2 Private Bucket** (Preferred for 20 MB PDFs + `$0` egress) | **Vercel Blob Private Store** (Second-best / Native Vercel)

| Criterion | Cloudflare R2 (Preferred) | Vercel Blob Private | Amazon S3 Private | Supabase Storage Private |
|---|---|---|---|---|
| **Private Access** | Private bucket + IAM/S3 API + presigned URLs | `access="private"` + token/OIDC | Private bucket + IAM + presigned URLs | Private bucket + RLS/signed URLs |
| **Python SDK** | `boto3` (S3-compatible) | `vercel` / `vercel-blob` (`put_blob`, `get_blob`) | `boto3` (native) | `supabase-py` / REST |
| **>4.5 MB Bypass (Vercel Limit)** | Presigned PUT/GET URLs directly between browser & R2 | Client upload token exchange (`handleUpload` equivalent) | Presigned PUT/GET URLs | Signed upload/download URLs |
| **Storage & Egress Cost** | `$0.015/GB-mo`, **`$0` egress** | `~$0.023/GB-mo`, `~$0.05/GB` transfer | `~$0.023/GB-mo`, `~$0.09/GB` egress | Included in Pro (`100 GB`), overages apply |
| **Encryption & Versioning** | SSE-C / AES-256 + object versioning | Encrypted at rest | SSE-S3 / SSE-KMS + versioning | S3-backed encryption |

## Storage Adapter & Authorization Design
- Keep `StorageAdapter` (`base.py`) and `LocalStorageAdapter` (`local.py`) for local dev/tests.
- Add `S3CompatibleStorageAdapter` (for R2/S3) or `VercelBlobStorageAdapter` selected via `STORAGE_BACKEND=local|r2|vercel_blob`.
- **Mandatory Authorization:** Every upload/download authenticates the user, checks `company_id` tenant ownership, verifies document state, and issues a short-lived scoped URL (e.g., 60s–300s) or streams authorized bytes (<= 4.5 MB).

**Sources:** `vercel.com/docs/storage/vercel-blob`, `developers.cloudflare.com/r2/`, `aws.amazon.com/s3/pricing/` (verified 2026-12-26).
