# Phase 14C.0.4 — Neon Free Billing & Technical Audit
**Classification:** **`VERIFIED — ZERO BILLING RISK`**  
**Verification Date:** 2026-12-26

## Official Evidence Table
| Claim | Official Source | Relevant Evidence | Conclusion | Classification |
|---|---|---|---|---|
| **No credit card / indefinite Free** | `https://neon.com/pricing`, `https://neon.com/docs/introduction/plans` ("Neon Plans") | Free plan is `$0/month` with no credit card required and no expiration date | Indefinite free usage without payment credentials | `VERIFIED — ZERO BILLING RISK` |
| **Hard caps & no overages** | `https://neon.com/docs/introduction/plans` ("Neon Plans") | Neon does not bill overages on Free; exceeding `100 CU-hrs/mo` suspends compute until next cycle; exceeding `1 GB/project` fails writes | Surprise billing / auto-upgrade impossible | `VERIFIED — ZERO BILLING RISK` |
| **Autoscaling billing** | `https://neon.com/docs/introduction/plans` | Autoscaling up to `2 CU` consumes from the `100 CU-hr` monthly pool; `5-min` scale-to-zero saves quota | Cannot generate charges | `VERIFIED — ZERO BILLING RISK` |
| **PG 17 & `ap-south-1`** | `https://neon.com/docs/introduction/regions` ("Regions") | PostgreSQL 17 and AWS `ap-south-1` (Mumbai) supported on Free | Meets TenderLens DB & latency needs | `VERIFIED — ZERO BILLING RISK` |
| **Pooled, direct & `pg_dump`** | `https://neon.com/docs/connect/connection-pooling`, `https://neon.com/docs/manage/backups` | `-pooler` (up to `10,000` client conns) + direct (~`112` conns) for Alembic and `pg_dump`/`pg_restore`; `6h` Instant Restore | Full runtime, migration & logical backup support | `VERIFIED — ZERO BILLING RISK` |
