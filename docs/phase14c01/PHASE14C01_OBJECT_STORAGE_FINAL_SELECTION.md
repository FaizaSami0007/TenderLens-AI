# Phase 14C.0.1 — Private Object Storage Final Selection

**Date:** 2026-12-26  
**Recommendation:** **Option A — Cloudflare R2 Private Bucket** (`PENDING OWNER APPROVAL`) | **Alternative:** **Option B — Vercel Blob Private**

## Comparison Summary
- **Option A — Cloudflare R2:** `10 GB/mo` free, `$0.015/GB-mo` (`$0.0185/GB-mo` in 2027), `$4.50/M` Class A, `$0.36/M` Class B, **`$0.00` unlimited egress**, `boto3` S3-compatible presigned PUT/GET URLs (bypasses Vercel's `4.5 MB` payload limit for `20 MB` PDFs), AES-256 encryption, versioning, and 30-day lifecycle rules.
- **Option B — Vercel Blob Private:** Native `vercel-blob` Python SDK (`access="private"`), `~$0.023/GB-mo` + `~$0.05/GB` transfer; requires client upload token exchange for > `4.5 MB` files and incurs egress fees.
- **Option C — Amazon S3:** Industry-standard `boto3`, but `~$0.09/GB` egress and IAM/VPC setup add unnecessary cost and complexity vs. R2.
