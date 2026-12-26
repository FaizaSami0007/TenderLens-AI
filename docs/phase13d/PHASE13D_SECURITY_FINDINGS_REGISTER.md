# Phase 13D — Security Findings & Risk Register

**Date:** 2026-12-26

| ID | Category | Description | Evidence | Severity | Impact | Recommended Action | Owner Approval | Status |
|---|---|---|---|---|---|---|---|---|
| **F-13D-01** | DB Network | PostgreSQL `listen_addresses` remediated to `localhost` | `SHOW listen_addresses`=`localhost`; `netstat`: `127.0.0.1:5432` & `[::1]:5432` only | **Informational** | Eliminated LAN/all-interface DB socket exposure | Maintain `localhost` | No | **Closed** |
| **F-13D-02** | DB Privileges | Runtime uses non-superuser `tenderlens_app` | `pg_roles` (`False` flags); `test_db_role_privileges.py` passed | **Informational** | Least-privilege runtime DB access | Maintain separate DDL role | No | **Closed** |
| **F-13D-03** | Auth / UX | Missing `/api/v1/auth/refresh` endpoint | `auth.py` has `/login`, `/register`, `/me`, `/logout` only | **Low** | Browser reload clears in-memory JWT; user must re-login | Documented; evaluate in future feature phase | Yes | **Open (Accepted)** |
| **F-13D-04** | Config Hygiene | Root `vercel.json` Services draft conflicts with `D-009` | `?? vercel.json` in working tree | **Medium** | Deploying root `vercel.json` would deploy `backend` to Vercel serverless without local PG17/disk | Remove root `vercel.json` if keeping `D-009` | Yes | **Open** |
| **F-13D-05** | Ops / Backup | No `postgresql.conf.bak_*` in `PGDATA`; `D-010` backups not yet scheduled | `Get-ChildItem $dataDir\*.bak_*` | **Low** | No pre-edit `postgresql.conf` backup; RPO 24h not yet automated | Create `postgresql.conf` backup & schedule `D-010` backups | Yes | **Open** |
| **F-13D-06** | Edge / CSP | CSP `connect-src` & Cloudflare edge rate-limiting pending domain | `frontend/vercel.json` lacks CSP | **Medium** | Pending owner domain selection & Cloudflare Tunnel provisioning | Finalize once domain is selected | Yes | **Open (Pending)** |
