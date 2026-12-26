# Phase 13B — Windows Host Security Assessment

**Phase:** 13B — PostgreSQL Network Exposure Remediation & Local Security Verification  
**Host:** `DESKTOP-E85F3PN` (`Microsoft Windows 11 Pro`, `10.0.26300`, 64-bit) — Read-only audit

## 1. Observed Host Security State
- **PostgreSQL Service:** `postgresql-x64-17` (`Running`, `StartMode: Auto`).
- **Windows Firewall:** `Domain`, `Private`, and `Public` profiles all `Enabled = True`; zero enabled inbound rules matching `postgres|5432|8000|uvicorn`.
- **Network Interfaces (Non-Loopback IPv4):** `Wi-Fi` (`192.168.18.25`), `VMnet8` (`192.168.114.1`), `VMnet1` (`192.168.64.1`), plus link-local `169.254.x.x` adapters.
- **Disk Space:** `C:` `11.9 GB` free; `D:` `102.35 GB` free.
- **Reliability Recommendations (Not Applied):** Use `D:\TenderLensData\uploads` for `UPLOAD_DIR`, run Uvicorn as a Windows service bound to `127.0.0.1:8000`, disable sleep/hibernate if hosting continuously, and schedule `D-010` off-host backups.
