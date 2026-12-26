# Phase 13B — Owner Approval Package (PostgreSQL Localhost Remediation)

**Status:** **PENDING OWNER APPROVAL — NOT APPLIED**

| Field | Exact Detail |
|---|---|
| **Configuration File** | `C:\Program Files\PostgreSQL\17\data\postgresql.conf` (line 60) |
| **Current Effective Setting** | `listen_addresses = '*'` (`0.0.0.0:5432` and `[::]:5432` listening) |
| **Proposed New Setting** | `listen_addresses = 'localhost'` |
| **Existing `pg_hba.conf` Rules** | `local`/`127.0.0.1/32`/`::1/128` with `scram-sha-256` (no change required) |
| **Service Restart Required** | Yes (`Restart-Service -Name postgresql-x64-17`) |
| **Expected Downtime** | ~2–5 seconds during service restart |
| **Affected Local Clients** | None (all observed connections use loopback `::1`) |
| **Pre-Change Backup** | `Copy-Item "C:\Program Files\PostgreSQL\17\data\postgresql.conf" "C:\Program Files\PostgreSQL\17\data\postgresql.conf.bak_<ts>" -Force` |
| **Verification Commands** | `netstat -ano \| Select-String ":5432 "` (expect `127.0.0.1:5432` / `[::1]:5432` only) and `SHOW listen_addresses;` (`localhost`) |
| **Rollback Commands** | `Copy-Item "C:\Program Files\PostgreSQL\17\data\postgresql.conf.bak_<ts>" "C:\Program Files\PostgreSQL\17\data\postgresql.conf" -Force; Restart-Service -Name postgresql-x64-17` |
