# Phase 13A — Windows Host Readiness Assessment

**Phase:** 13A — Secure Outbound Tunnel Implementation Preparation & Preflight  
**Inspection Date:** 2026-12-26 (Read-only inspection; no OS, firewall, power, or PostgreSQL settings modified)

## 1. Observed Host Environment

| Item | Observed State | Assessment / Action Required |
|---|---|---|
| **Operating System** | `Microsoft Windows 11 Pro` (`10.0.26300`, 64-bit) | Compatible with `cloudflared-windows-amd64.exe` and Python 3.12. |
| **Python Runtime** | `Python 3.12.10` (`backend/.venv`) | Ready. |
| **PostgreSQL 17 Service** | `postgresql-x64-17` — `Running` (`StartType: Automatic`) | Ready. |
| **PostgreSQL Listening** | `listen_addresses = '*'`, `port = 5432` (`0.0.0.0:5432` & `[::]:5432` `LISTENING`) | **CRITICAL PRE-DEPLOYMENT FIX:** Change `listen_addresses = 'localhost'` in `postgresql.conf` and restart `postgresql-x64-17` before any network exposure. |
| **FastAPI Origin** | `127.0.0.1:8000` (`LISTENING`) | Correct loopback binding; for continuous operation run via Windows Service (e.g., NSSM / Task Scheduler) rather than an interactive terminal. |
| **Disk Space** | `C:` `11.9 GB` free / `D:` `102.35 GB` free | Place `UPLOAD_DIR` (`D:\TenderLensData\uploads`) and backups on `D:` with restricted Windows NTFS ACLs. |
| **Windows Firewall** | `Domain`, `Private`, `Public` profiles all `Enabled = True` | Keep ports `5432` and `8000` blocked externally; `cloudflared` requires outbound HTTPS/QUIC only. |

## 2. Risks of Hosting on a Personal Development Laptop
- **Sleep / Lid Close / Shutdown:** Immediately takes FastAPI, PostgreSQL, and `cloudflared` offline.
- **Windows Update Restarts:** Unscheduled reboots interrupt active requests unless services auto-start (`Automatic` start for PG17, FastAPI service wrapper, and `cloudflared` service).
- **ISP / Wi-Fi Interruptions & Dynamic IP:** Drops tunnel temporarily (tunnel auto-reconnects when network returns, unlike static-IP reverse proxies).
- **Single Point of Failure / Disk Failure:** Mitigated only by enforcing `D-010` off-host encrypted backups.
