# Phase 13D — PostgreSQL Security Audit

**Date:** 2026-12-26  
**Service:** `postgresql-x64-17` (`Status: Running`, `StartType: Automatic`)  
**Version:** `PostgreSQL 17.2 on x86_64-windows, compiled by msvc-19.42.34435, 64-bit`

## 1. Network Binding Verification (3 Independent Checks)
1. **`C:\Program Files\PostgreSQL\17\data\postgresql.conf`:** Line 59 `listen_addresses = 'localhost'`, Line 63 `port = 5432`.
2. **SQL Effective Runtime:** `SHOW listen_addresses;` -> `localhost`; `SHOW port;` -> `5432`.
3. **Active TCP Listeners (`netstat -ano`, PID `22928`):**
   - `127.0.0.1:5432` (`LISTENING`)
   - `[::1]:5432` (`LISTENING`)
   - **Zero** `0.0.0.0:5432`, `[::]:5432`, or LAN/public listeners.

## 2. `pg_hba.conf` & Backup Evidence
- **Active `pg_hba.conf` Rules:** Only `local`, `127.0.0.1/32`, and `::1/128` using `scram-sha-256` (zero `trust` or broad CIDR rules).
- **Backup Observation:** `C:\Program Files\PostgreSQL\17\data\` contains `pg_hba.conf.bak_20261225_221935`, `pg_hba.conf.bak_20261225_222159`, and `pg_hba.conf.bak_20261225_222211` (5,639 bytes each), but no `postgresql.conf.bak_*` file was present.
