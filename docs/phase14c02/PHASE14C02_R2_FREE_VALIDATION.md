# Phase 14C.0.2 — Cloudflare R2 Free Allowance Validation
**Provider:** Cloudflare R2 (`https://developers.cloudflare.com/r2/pricing/`, `https://developers.cloudflare.com/r2/buckets/object-lifecycles/`, `https://developers.cloudflare.com/r2/api/s3/presigned-urls/`)  
**Date Checked:** 2026-12-26

## 1. Verified Allowances & Limits
| Dimension | Cloudflare R2 Free Allowance | Overage / Account Behavior |
|---|---|---|
| **Standard Storage** | **10 GB-month** | Overages billed at `$0.015/GB-mo` (scheduled adjustment to `$0.0185/GB-mo` in 2027) |
| **Class A Operations (Writes/Lists/Multipart)** | **1,000,000 requests / month** | Overages billed at `$4.50 / million` |
| **Class B Operations (Reads/Head)** | **10,000,000 requests / month** | Overages billed at `$0.36 / million` |
| **Deletes** | **Free** | `$0.00` |
| **Egress (Data Transfer Out)** | **100% Free (`$0.00`)** | Zero egress fees for presigned downloads or S3 API reads |
| **Payment Method Requirement** | **Credit card / payment method required** | Cloudflare requires a valid payment profile for KYC/fraud prevention and potential overages, even when monthly bill is `$0.00` |
| **Lifecycle Rules** | Up to **1,000 rules / bucket** | Supports prefix-based expiry/deletion (e.g., 30-day backup cleanup) and aborting incomplete multipart uploads (7-day default) |
| **Object Versioning** | **Not natively built-in** | Unlike AWS S3, R2 does not offer native S3 bucket versioning; immutability must be enforced at the application layer |
| **Presigned URLs** | AWS SigV4 (`PutObject`, `GetObject`, `HeadObject`) | Expiry configurable from **1 second up to 7 days**; works with Python `boto3` |
| **Location Hints / Jurisdictions** | `apac` / `weur` / `eeur` / `wnam` / `enam` / `oc` hints; `eu` / `us` / `fedramp` jurisdictions | Set at bucket creation (`apac` pairs with Neon `ap-south-1` + Vercel `bom1`) |

## 2. Security & Architecture Fit
- **Private Bucket Only:** No public R2.dev subdomain or public custom domain may be enabled.
- **Presigned Direct Uploads (20 MB PDFs):** Browser requests a short-lived `PutObject` URL from FastAPI after JWT + tenant membership verification, uploads directly to R2, and notifies FastAPI to run PDF magic-byte (`%PDF-`), SHA-256, and PyMuPDF extraction.
- **Versioning Workaround:** Because R2 lacks native object versioning, TenderLens AI must continue using **unique server-generated UUID storage keys** and never overwrite existing keys in place.
