# Phase 14C.0.3 — Pilot to Commercial Production Upgrade Plan

Transitioning from the `$0/month` Zero-Billing-Risk Academic Pilot (Option A) to Commercial Production requires **zero application redesign** because `StorageAdapter` (S3-compatible `boto3`), SQLAlchemy 2.x, Alembic, and Vercel Services remain identical.

## Upgrade Path
1. **Vercel Hobby -> Vercel Pro (`$20/mo` per seat):** Required before any commercial/SaaS usage.
2. **Neon Free -> Neon Launch (`~$10–$25/mo`) or Scale:** Unlocks `7d`–`30d` native PITR, removes `1 GB` / `100 CU-hrs` hard caps, and allows disabling 5-minute scale-to-zero.
3. **Backblaze B2 Free -> B2 Pay-As-You-Go (or R2 Pay-As-You-Go):** Add payment method only when owner authorizes commercial billing (`$6.95/TB-mo` on B2 or `$0.015/GB-mo` on R2).
4. **D-010 Compliance:** Enable automated daily encrypted `pg_dump -Fc` + quarterly `pg_restore` drills alongside Neon Launch/Scale PITR.
