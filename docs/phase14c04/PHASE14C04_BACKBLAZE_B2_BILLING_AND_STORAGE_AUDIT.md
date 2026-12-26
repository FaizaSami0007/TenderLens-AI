# Phase 14C.0.4 — Backblaze B2 Free Billing & Storage Audit
**Classification:** **`VERIFIED — ZERO BILLING RISK`** *(strictly private buckets, no card attached, lifecycle rules enforced)*  
**Verification Date:** 2026-12-26

## 1. Account & Billing Evidence Table
| Claim | Official Source | Relevant Evidence | Conclusion |
|---|---|---|---|
| **No card for private buckets** | `https://www.backblaze.com/b2/cloud-storage-pricing.html`, `https://www.backblaze.com/docs/cloud-storage-create-and-manage-buckets` | First `10 GB` free without a credit card for **private** buckets (public buckets require a card for identity verification) | Safe if **private buckets only** |
| **No automatic billing / caps** | `https://www.backblaze.com/docs/cloud-storage-caps-and-alerts` ("Caps and Alerts") | Without a payment method, exceeding free caps triggers `403 storage_cap_exceeded` / transaction cap errors and blocks writes rather than billing | No billable overages without card |
| **Permanent free tier** | `https://www.backblaze.com/b2/cloud-storage-pricing.html` | Free `10 GB` storage + 3x monthly average storage egress is ongoing for active accounts, not a timed trial | Usable for academic pilot without card |

## 2. Storage & Security Functionality
- **S3-Compatible API & `boto3`:** Official S3-compatible endpoint (`PutObject`, `GetObject`, `HeadObject`, SigV4 presigned URLs).
- **Upload Size Limits:** Single HTTP request up to `5 GB` (multipart up to `10 TB`) — easily accommodates TenderLens AI's `20 MB` PDFs.
- **Object Versioning & File Count Risk:** B2 keeps all file versions by default, and **every version + S3 hide marker counts toward storage & file limits**. **Mandatory rule:** Configure S3 Lifecycle Rules (`PutBucketLifecycleConfiguration`) to automatically expire old versions/hide markers and prevent silent `10 GB` cap exhaustion.
- **Credential Isolation:** B2 application keys remain strictly server-side in Vercel backend env vars; browser only receives short-lived SigV4 presigned URLs.
