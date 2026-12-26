# Phase 13B — PostgreSQL 17 Exposure Audit

**Phase:** 13B — PostgreSQL Network Exposure Remediation & Local Security Verification  
**Audit Date:** 2026-12-26 (Read-only inspection; no configuration modified)

## 1. Service & Configuration Paths
- **Service:** `postgresql-x64-17` (`State: Running`, `StartMode: Auto`)
- **Executable:** `"C:\Program Files\PostgreSQL\17\bin\pg_ctl.exe" runservice -N "postgresql-x64-17" -D "C:\Program Files\PostgreSQL\17\data" -w`
- **Active `postgresql.conf`:** `C:\Program Files\PostgreSQL\17\data\postgresql.conf`
- **Active `pg_hba.conf`:** `C:\Program Files\PostgreSQL\17\data\pg_hba.conf`

## 2. Configured vs. Effective Runtime Settings
| Setting | Configured (`postgresql.conf`) | Effective Runtime (SQL) | Observed TCP Listeners (`netstat -ano`) |
|---|---|---|---|
| `listen_addresses` | `*` (line 60) | `*` | `0.0.0.0:5432` & `[::]:5432` (`LISTENING`, PID `7396`) |
| `port` | `5432` (line 64) | `5432` | Port `5432` |
| `ssl` | Default (unset) | `off` | Loopback local traffic |

## 3. Active Clients & Impact Assessment
- `pg_stat_activity` showed only loopback `::1` connections (`backend` / local admin).
- Non-loopback host interfaces (`192.168.18.25`, VMware adapters `192.168.114.1`, `192.168.64.1`) are currently reachable at the TCP socket layer on port `5432`, even though `pg_hba.conf` blocks non-localhost authentication and Windows Firewall profiles are enabled.
- **Finding:** `listen_addresses = '*'` violates defense-in-depth and must be narrowed to `listen_addresses = 'localhost'`.
