# Phase 14C.0.1 — PostgreSQL Final Selection

**Date:** 2026-12-26  
**Recommendation:** **Option A — Neon** (`PENDING OWNER APPROVAL`) | **Alternative:** **Option B — Supabase PostgreSQL**

## Comparison Summary
- **Option A — Neon:** Native PG 17, built-in PgBouncer `-pooler` (`10,000` client conns) + separate direct endpoint for Alembic, instant branching, autoscaling up to `16 CU`, `Free` (`$0`, `1 GB`, `100` CU-hrs, 6h PITR) -> `Launch` (`$0.106/CU-hr`, `$0.35/GB-mo`, 7d PITR @ `$0.20/GB-mo` history) -> `Scale` (`$0.222/CU-hr`, 30d PITR, SOC 2).
- **Option B — Supabase PostgreSQL:** Native PG 17, Supavisor pooler + direct endpoint, `Free` (`$0`, `500 MB`, pauses after 7d idle), `Pro` (`$25/mo` flat + 7d daily backups; true PITR requires `~$100+/mo` add-on).
- **Decision Rationale:** Neon's usage-based `Launch` plan avoids paying `$100+/mo` for PITR while still providing `7`-day native PITR and clean `-pooler` + direct URL separation for Vercel Functions and Alembic.
