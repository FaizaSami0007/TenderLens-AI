# Phase 14C.0 — Cloud PostgreSQL Provider Comparison

**Checked Date:** 2026-12-26  
**Preferred:** **Neon** (`PENDING OWNER APPROVAL`) | **Second-Best:** **Supabase PostgreSQL**

| Criterion | Neon (Preferred) | Supabase PostgreSQL (2nd) | AWS Aurora Serverless v2 |
|---|---|---|---|
| **PG 17 Support** | Yes | Yes | Yes |
| **Serverless Pooling** | Built-in PgBouncer transaction pooler (`-pooler`, up to `10,000` client conns) | Built-in Supavisor transaction pooler | Requires RDS Proxy (extra cost) or `NullPool` |
| **Direct Migration URL** | Yes (non-pooler endpoint for Alembic) | Yes (direct connection string for Alembic) | Yes (cluster writer endpoint) |
| **SSL / TLS** | Enforced (`sslmode=require`) | Enforced (`sslmode=require`) | Configurable TLS |
| **Branching & PITR** | Instant DB branching; PITR: 6h (Free), 7d (Launch), 30d (Scale) @ `$0.20/GB-mo` history | Branching on Pro+; Pro (`$25/mo`) includes 7d daily backups; PITR add-on `~$100+/mo` | Up to 35-day continuous PITR |
| **Regions & Latency** | AWS regions (`ap-south-1` Mumbai, `eu-central-1`, `us-east-1`, etc.) | AWS regions (`ap-south-1`, `eu-central-1`, `us-east-1`, etc.) | All AWS regions |
| **Pricing & Limits** | Free (`$0`, `1 GB`, `100` CU-hrs); Launch (`$0.106/CU-hr`, `$0.35/GB-mo`); Scale (`$0.222/CU-hr`, `$0.35/GB-mo`, SOC 2) | Free (`$0`, `500 MB`, pauses after 7d idle); Pro (`$25/mo` flat + overages) | `~$0.12+/ACU-hr` (no scale-to-zero) + `$0.10/GB-mo` + `$0.20/M` I/O |
| **Lock-in / Migration** | Standard PostgreSQL 17 (`pg_dump`/`pg_restore`) | Standard PostgreSQL 17 (`pg_dump`/`pg_restore`) | Standard PostgreSQL 17 |

**Why Separate Runtime & Migration URLs Are Needed:** Neon's PgBouncer transaction pooler multiplexes serverless connections safely for FastAPI requests, while Alembic schema migrations and `pg_dump` require a direct session-mode endpoint for advisory locks and transactional DDL.

**Sources:** `https://neon.com/docs`, `https://neon.com/pricing`, `https://supabase.com/pricing`, `https://aws.amazon.com/rds/aurora/pricing/` (verified 2026-12-26).
