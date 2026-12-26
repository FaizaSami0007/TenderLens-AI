# Phase 14C.0 — Private Cloud Object Storage Comparison

**Checked Date:** 2026-12-26  
**Preferred:** **Cloudflare R2 Private Bucket** (`PENDING OWNER APPROVAL`) | **Second-Best:** **Vercel Blob Private Store**

| Criterion | Cloudflare R2 (Preferred) | Vercel Blob Private (2nd) | Amazon S3 Private | Supabase Storage Private |
|---|---|---|---|---|
| **Private Access & Auth** | Private bucket + IAM API tokens + presigned URLs | `access="private"` + Vercel token/OIDC | Private bucket + IAM + presigned URLs | Private bucket + RLS / signed URLs |
| **Python SDK & S3 Compat** | `boto3` (100% S3-compatible) | `vercel` / `vercel-blob` (`put_blob`, `get_blob`) | `boto3` (native) | `supabase-py` / REST |
| **>4.5 MB Upload Bypass** | Native presigned PUT/GET URLs directly to R2 | Client upload token exchange | Native presigned PUT/GET URLs | Signed upload/download URLs |
| **Max Object Size** | Up to `5 TB` (multipart) | Up to `5 TB` (multipart) | Up to `5 TB` (multipart) | Plan-dependent |
| **Free Tier** | `10 GB/mo`, `1M` Class A, `10M` Class B, **`$0` egress** | Included baseline (e.g., `1 GB` Hobby) | `5 GB` (12-mo free tier only) | Included in Supabase plan |
| **Paid Storage & Ops** | `$0.015/GB-mo` (`$0.0185/GB-mo` in 2027), `$4.50/M` Class A, `$0.36/M` Class B | `~$0.023/GB-mo`, `$0.40/M` simple, `$5.00/M` advanced | `~$0.023/GB-mo`, `$5.00/M` PUT, `$0.40/M` GET | Overages above included quota |
| **Egress Fees** | **`$0.00` (Unlimited)** | `~$0.05/GB` (1 TB team pool on Pro) | `~$0.09/GB` | Overages above included quota |
| **Encryption & Versioning** | AES-256 at rest + TLS in transit + versioning/lifecycle | Encrypted at rest + TLS | SSE-S3 / SSE-KMS + versioning/lifecycle | S3-backed encryption |

**Sources:** `https://developers.cloudflare.com/r2/pricing/`, `https://vercel.com/docs/storage/vercel-blob`, `https://aws.amazon.com/s3/pricing/` (verified 2026-12-26).
