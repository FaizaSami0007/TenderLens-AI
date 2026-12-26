# Phase 14C.0.3 — Self-Hosted Architecture Assessment
**Date Assessed:** 2026-12-26

## 1. Verified Local Windows Host Resources
- **CPU:** `Intel(R) Core(TM) i5-8365U CPU @ 1.60GHz` (`4` cores / `8` logical processors)
- **RAM:** `15.75 GB` physical memory
- **Disk Space:**
  - `D:` drive: `102.35 GB` free (`6.52 GB` used) — project workspace location
  - `C:` drive: `11.9 GB` free (`116.9 GB` used)
- **Existing Services:** PostgreSQL 17 (`127.0.0.1:5432`, `tenderlens_app` least-privilege role), FastAPI (`uvicorn`), Vite/React frontend, local private storage (`./storage/uploads`).

## 2. Operational & Demonstration Assessment
- **Billing Risk:** `$0/month`, zero payment methods, zero external account dependencies.
- **20 MB PDFs & Performance:** Native `20 MB` upload support without any `4.5 MB` serverless cap; sub-millisecond DB latency; zero cold starts.
- **Backups:** Encrypted `pg_dump -Fc` + storage snapshots can be stored directly on `D:` (`102.35 GB` free) with full 30-day retention.
- **Availability Limitation:** Application stops whenever the laptop sleeps, shuts down, or loses power.
- **Remote Access Limitation:** Not reachable off-LAN without configuring tunnels/port forwarding (explicitly excluded from this phase).
- **Academic Demonstration:** Ideal for **live in-person or screen-shared demos** to a teacher/evaluator; unsuitable for asynchronous 24/7 remote evaluation when the owner's machine is off.
