# Phase 14C.0.2 — D-010 Free-Tier Backup Gap Analysis

## 1. Approved D-010 Recovery Objectives (Unchanged)
- **RPO:** 24 hours
- **RTO:** 2 hours
- **Retention:** 30 days

## 2. Exact Technical Gaps on Zero-Cost Infrastructure
| D-010 Requirement | Zero-Cost Native Capability | Exact Gap |
|---|---|---|
| **30-day PostgreSQL Retention** | Neon Free Instant Restore is **6 hours** (max **1 GB** change history) | **29.75-day gap:** Native PITR cannot recover data older than 6 hours |
| **Automated Daily Backups** | Vercel Hobby has limited cron/compute budgets and no persistent local disk | Requires external scheduled trigger (e.g., GitHub Actions scheduled workflow) calling `pg_dump -Fc` over Neon's **direct** endpoint |
| **Object Versioning / Deletion Protection** | Cloudflare R2 does **not** have native S3-style object versioning | Accidental overwrites or deletes are not natively version-recoverable |
| **2-hour RTO Guarantee** | Neon Free cold starts + manual `pg_restore` from external dump | Achievable for small pilot DBs (< 1 GB), but lacks SLA guarantees |

## 3. Recommended Safe Temporary Pilot Posture ($0/month)
Do **not** claim full production D-010 compliance on the Free tier. For the **academic pilot** only:
1. **Non-Critical Pilot Data Only:** Restrict pilot to synthetic, academic, or non-production tender documents.
2. **Independent Encrypted Logical Backups:** Run scheduled/manual `pg_dump -Fc` via Neon's **direct** connection string, encrypt with AES-256/age, and upload to a dedicated private R2 prefix (`backups/db/`) with a **30-day R2 Lifecycle expiry rule** (within R2's 10 GB free allowance).
3. **Immutable Document Keys:** Never overwrite R2 objects in place; always use unique server-generated UUID keys.
4. **Restore Drill:** Verify `pg_restore` into a Neon Free branch (up to 10 branches included) before trusting any backup.
5. **Production Upgrade Trigger:** Upgrading Neon Free -> **Neon Launch** (`7d` native PITR) + automated daily encrypted `pg_dump` to R2 closes the D-010 gap for commercial production.
