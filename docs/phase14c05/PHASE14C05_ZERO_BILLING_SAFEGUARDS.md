# Phase 14C.0.5 — Mandatory Zero-Billing Safeguards

## 1. Pre-Account Setup Checklist (Before Stage 2)
- [ ] Reconfirm official provider billing terms for **Neon Free**, **Backblaze B2 Free (private buckets)**, and **Vercel Hobby**.
- [ ] Reconfirm that **no payment method / credit card** is required.
- [ ] Reconfirm that usage limits are **hard-capped** or operations suspend/return errors safely (`403` on B2, compute suspend / write fail on Neon, pause/throttle on Vercel Hobby).
- [ ] Confirm **no automatic upgrade** is enabled.
- [ ] Confirm **no pay-as-you-go** exposure and **no paid trial** is active.
- [ ] Confirm the owner can stop using any service at any time without financial obligation.

## 2. Implementation Safeguards (During Future Phase 14C.1)
- Never store database or B2 credentials in frontend code (`frontend/src/`).
- Never commit `.env` files or secrets to Git.
- Store all provider secrets exclusively in server-side environment variables.
- Use least-privilege B2 application keys scoped to the single private bucket.
- Enforce **private bucket ACL** only and configure **S3 Lifecycle Rules** on B2 immediately at bucket setup.
- Issue **short-lived** SigV4 presigned PUT/GET URLs only after JWT + tenant membership verification.
- Monitor free-tier quotas (`1 GB` Neon DB, `100 CU-hrs/mo`, `10 GB` B2 storage, `4 CPU-hrs/mo` Vercel).
- **Never** implement automatic paid fallback services or silently switch providers.

## 3. Safe Failure Behavior When a Free Limit Is Reached
The system must **fail safely** and never create a financial obligation to restore service:
- **Database unavailable / Neon quota exhausted:** Return HTTP `503 Service Unavailable` with a controlled message; preserve existing data.
- **Storage quota exhausted (`403 storage_cap_exceeded`):** Reject new uploads with a clear user-facing quota error (`507`/`503`); do not auto-upgrade or switch providers.
- **Provider outage:** Keep local data intact; switch manually to **Option B (Self-Hosted Windows)** if needed for academic demonstration.
