# Phase 14A — Cloud PostgreSQL Provider Comparison

**Date:** 2026-12-26  
**Recommendation:** **Neon** (Preferred) | **Supabase PostgreSQL** (Second-best)

| Criterion | Neon (Preferred) | Supabase PostgreSQL (2nd) | Prisma Postgres | AWS Aurora Serverless v2 |
|---|---|---|---|---|
| **PG 17 / SQLAlchemy / Psycopg / Alembic** | Full support | Full support | Full support | Full support |
| **Serverless Pooling** | Built-in PgBouncer pooler + direct URL | Built-in Supavisor pooler + direct URL | Built-in pooling | Requires RDS Proxy (extra cost) or `NullPool` |
| **Branching / Preview** | Instant DB branching per preview | Branching on Pro+ | Supported | Snapshot restore (slow) |
| **PITR & Backups** | Native WAL PITR (`$0.20/GB-mo` change history on Launch/Scale; 6h on Free) | Daily 7-day backups on Pro (`$25/mo`); PITR is separate add-on (~`$100+/mo`) | 7–30 day PITR on paid tiers | Up to 35-day continuous PITR |
| **Pricing Model** | Free (`$0` dev) -> Launch/Scale usage-based (compute scale-to-zero) | Free (`$0` dev) -> Pro `$25/mo` flat base + overages | Free -> operation-based paid tiers | ~$0.12+/ACU-hr (standing baseline) + `$0.10/GB-mo` + `$0.20/M` I/O |
| **Production Suitability** | High for Vercel serverless Python | High if flat `$25/mo` + daily backup suffices | Moderate (TypeScript-centric) | Enterprise/AWS-heavy (higher cost/ops) |

## Connection Strategy for Vercel Serverless (`session.py`)
- **Runtime (`DATABASE_URL`):** Use provider's **pooled transaction URL** with SQLAlchemy `NullPool` (avoids per-lambda connection exhaustion across concurrent invocations) and `connect_args={"sslmode": "require"}`.
- **Migrations (`MIGRATION_DATABASE_URL` / Alembic):** Use provider's **direct non-pooled URL** so transactional DDL and advisory locks execute reliably.

**Sources:** `neon.tech/docs`, `supabase.com/docs`, `prisma.io/docs/postgres`, `aws.amazon.com/rds/aurora/pricing/` (verified 2026-12-26).
