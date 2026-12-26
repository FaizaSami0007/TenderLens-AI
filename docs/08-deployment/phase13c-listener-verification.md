# Phase 13C — Listener Verification

**Phase:** 13C — PostgreSQL Localhost Binding Remediation & Production Security Verification  
**Verification Date:** 2026-12-26 (Pre-remediation state; elevated change `BLOCKED`)

## 1. Observed Runtime & Listener State
- **Service:** `postgresql-x64-17` — `Running` (`Automatic`)
- **SQL `SHOW listen_addresses;`:** `*`
- **SQL `SHOW port;`:** `5432`
- **Observed TCP Listeners (`netstat -ano | Select-String ":5432 "`):**
  - `TCP    0.0.0.0:5432           0.0.0.0:0              LISTENING       7396`
  - `TCP    [::]:5432              [::]:0                 LISTENING       7396`
  - `TCP    [::1]:5432             [::1]:65349            ESTABLISHED     7396`
  - `TCP    [::1]:5432             [::1]:65469            ESTABLISHED     7396`
- **FastAPI Listener:** `127.0.0.1:8000` (`LISTENING`, PID `23252`)

## 2. Expected Post-Remediation Target
After the owner executes the elevated Administrator PowerShell script:
- `SHOW listen_addresses;` must return `localhost`.
- `netstat -ano | Select-String ":5432 "` must show `127.0.0.1:5432` and `[::1]:5432` **only**, with zero `0.0.0.0:5432` or `[::]:5432` listeners.
