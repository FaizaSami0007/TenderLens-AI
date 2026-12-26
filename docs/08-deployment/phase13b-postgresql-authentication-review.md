# Phase 13B — PostgreSQL Authentication & Access Security Review

**Phase:** 13B — PostgreSQL Network Exposure Remediation & Local Security Verification

## 1. Active `pg_hba.conf` Rules (Verified)
- `local all all scram-sha-256`
- `host all all 127.0.0.1/32 scram-sha-256`
- `host all all ::1/128 scram-sha-256`
- `local replication all scram-sha-256`
- `host replication all 127.0.0.1/32 scram-sha-256`
- `host replication all ::1/128 scram-sha-256`

**Assessment:** Zero `trust` rules, zero `0.0.0.0/0` rules, and `scram-sha-256` is enforced on all local connections.

## 2. Database Roles & Least-Privilege Recommendation
- **Observed `pg_roles` (`rolcanlogin = true`):** `[('postgres', True, True)]` — only the `postgres` superuser role currently exists.
- **Recommendation (Future Hardening):** Create a dedicated non-superuser application role (e.g., `tenderlens_app`) owning `tenderlens` tables/sequences for runtime FastAPI `DATABASE_URL`, reserving `postgres` for administrative maintenance/migrations.

## 3. Local vs. Remote TLS
- Local loopback traffic (`127.0.0.1:5432` / `::1:5432`) runs with `ssl = off` on the same host.
- Port `5432` must **never** be exposed through Cloudflare Tunnel or public interfaces.
