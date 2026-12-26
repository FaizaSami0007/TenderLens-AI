# Phase 14C.0.2 — Neon Free Plan Validation
**Provider:** Neon (`https://neon.com/pricing`, `https://neon.com/docs/introduction/plans`, `https://neon.com/docs/introduction/regions`)  
**Date Checked:** 2026-12-26

## 1. Verified Allowances & Limits
| Dimension | Neon Free Limit | Limit Type / Behavior |
|---|---|---|
| **Monthly Price** | **`$0/month`** | No credit card required |
| **PostgreSQL Version** | **PostgreSQL 17** supported | Matches TenderLens AI target (`PG 17`) |
| **Projects** | Up to **100 projects** | Account-wide total storage capped at **20 GB** |
| **Storage per Project** | **1 GB** | **Hard limit:** writes expanding storage fail until space is freed or upgraded; no overage billing |
| **Compute Allowance** | **100 CU-hours / project / month** | Equivalent to `0.25 CU` (~1 GB RAM) for ~400 hours/month. **Hard limit:** compute suspends until next cycle or upgrade |
| **Autoscaling** | Up to **2 CU (~8 GB RAM)** | Automatic when active |
| **Scale-to-Zero** | **5 minutes of inactivity** | **Cannot be disabled** on Free; idle time consumes 0 CU-hours; cold start wake-up takes a few hundred milliseconds |
| **Connection Pooling** | Built-in PgBouncer-compatible pooler | Up to **10,000 client connections** (`-pooler` endpoint) |
| **Direct Connections** | Standard `max_connections` (~112) | Required for **Alembic DDL migrations** and **`pg_dump`/`pg_restore`** |
| **Instant Restore (PITR)** | **6 hours**, capped at **1 GB** change history | Insufficient for D-010's 30-day retention |
| **Branching** | Up to **10 branches** per project | Suitable for dev/preview/testing |
| **Available Regions** | `ap-south-1` (Mumbai), `ap-southeast-1` (Singapore), `eu-central-1` (Frankfurt), `us-east-1`, `us-east-2`, `us-west-2`, `eu-west-2`, `ap-southeast-2` | Azure regions deprecated |

## 2. TenderLens AI Technical Compatibility
- **SQLAlchemy 2.x + `psycopg`:** Compatible with Neon `-pooler` for runtime queries (`pool_pre_ping=True` already configured in `backend/app/db/session.py`, mitigating 5-minute scale-to-zero disconnects).
- **Alembic Migrations:** Must use the **direct (unpooled)** Neon connection string (`TEST_DATABASE_URL` / migration URL), never the `-pooler` endpoint.
- **Scale-to-Zero Impact:** First API call after 5 minutes of pilot inactivity experiences a brief cold-start wake-up (~hundreds of milliseconds). Acceptable for academic pilot; unacceptable for latency-sensitive commercial SLA.
- **1 GB Storage Cap:** Adequate for academic pilot metadata, extracted `DocumentPage` text, `tsvector` indexes, and tender requirements, provided PDF binaries live in **Cloudflare R2** (never in PostgreSQL).
