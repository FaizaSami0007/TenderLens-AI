# Phase 14C.0.2 — Pilot to Commercial Production Upgrade Plan

No application redesign is required to move from the `$0/month` Academic Pilot to Commercial Production. Both environments use the exact same `StorageAdapter` interface, Neon PostgreSQL 17 schema, and Vercel Services layout.

## 1. Side-by-Side Architecture Comparison
| Component | A. Academic Pilot (`$0/mo`) | B. Future Commercial Production (`~$31–$47/mo`) |
|---|---|---|
| **Vercel Plan** | **Hobby (`$0/mo`)** — non-commercial only | **Pro (`$20/mo` per seat)** — commercial license, team seats, 20 MiB opt-in if ever needed |
| **PostgreSQL** | **Neon Free (`$0/mo`)** — 1 GB, 100 CU-hrs, 5-min auto-suspend, 6h PITR | **Neon Launch (`~$10–$25/mo`)** — `$0.106/CU-hr`, `$0.35/GB-mo`, 7d PITR (or **Scale** for 30d PITR + SOC 2) |
| **Object Storage** | **Cloudflare R2 Free Allowance (`$0/mo`)** — 10 GB-mo, `$0.00` egress | **Cloudflare R2 Pay-As-You-Go (`$0–$1+/mo`)** — `$0.015/GB-mo` (`$0.0185/GB-mo` in 2027), `$0.00` egress |
| **Backups & D-010** | Manual/CI encrypted `pg_dump -Fc` to R2 (30d lifecycle); non-critical data only | Neon Launch 7d PITR + automated daily encrypted `pg_dump -Fc` to R2 (30d) + quarterly `pg_restore` drill |
| **Monitoring & Alerts** | Free-tier quota checks | Vercel/Neon/R2 usage alerts, error tracking, and budget caps |

## 2. Zero-Redesign Upgrade Steps (When Commercializing)
1. Upgrade Vercel team/project from Hobby to **Pro (`$20/mo`)** before onboarding commercial customers.
2. Upgrade Neon project from Free to **Launch** (or **Scale**), disabling 5-minute scale-to-zero if low-latency SLA is required.
3. Keep the existing Cloudflare R2 bucket and `R2StorageAdapter` (pay-as-you-go seamlessly covers storage > 10 GB).
4. Enable automated daily encrypted `pg_dump -Fc` + restore drills to satisfy full **D-010 (`RPO 24h`, `RTO 2h`, `30d` retention)**.
