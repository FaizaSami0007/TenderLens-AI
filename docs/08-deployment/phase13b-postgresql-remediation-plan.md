# Phase 13B — PostgreSQL Localhost Remediation & Rollback Plan

**Phase:** 13B — PostgreSQL Network Exposure Remediation & Local Security Verification  
**Status:** **PREPARED ONLY — NOT APPLIED** (Requires elevated Administrator PowerShell and owner approval)

## 1. Proposed Configuration Change
- **Target File:** `C:\Program Files\PostgreSQL\17\data\postgresql.conf`
- **Current Setting (Line 60):** `listen_addresses = '*'`
- **Proposed Setting:** `listen_addresses = 'localhost'`
- **`pg_hba.conf` Impact:** None required (`pg_hba.conf` already permits only `local`, `127.0.0.1/32`, and `::1/128` with `scram-sha-256`).
- **Expected Downtime:** ~2–5 seconds during `Restart-Service postgresql-x64-17`.
- **Affected Clients:** Zero legitimate non-local clients discovered (`pg_stat_activity` shows `::1` only).

## 2. Pre-Change Backup Commands (Elevated PowerShell)
```powershell
$ts = Get-Date -Format 'yyyyMMdd_HHmmss'
$dataDir = "C:\Program Files\PostgreSQL\17\data"
Copy-Item "$dataDir\postgresql.conf" "$dataDir\postgresql.conf.bak_$ts" -Force
Copy-Item "$dataDir\pg_hba.conf" "$dataDir\pg_hba.conf.bak_$ts" -Force
```

## 3. Remediation Procedure (Owner Execution Only)
1. Back up `postgresql.conf` and `pg_hba.conf` using the commands above.
2. Update line 60 of `C:\Program Files\PostgreSQL\17\data\postgresql.conf` from `listen_addresses = '*'` to `listen_addresses = 'localhost'`.
3. Restart PostgreSQL (`listen_addresses` requires a full service restart, not just reload):
   ```powershell
   Restart-Service -Name postgresql-x64-17
   ```
4. Verify:
   - `netstat -ano | Select-String ":5432 "` shows only `127.0.0.1:5432` and `[::1]:5432` (zero `0.0.0.0:5432` or `[::]:5432`).
   - SQL `SHOW listen_addresses;` returns `localhost`.
   - `GET http://127.0.0.1:8000/api/v1/health` returns `200` (`database: connected`).

## 4. Rollback Procedure (If Needed)
```powershell
Copy-Item "$dataDir\postgresql.conf.bak_$ts" "$dataDir\postgresql.conf" -Force
Restart-Service -Name postgresql-x64-17
```
