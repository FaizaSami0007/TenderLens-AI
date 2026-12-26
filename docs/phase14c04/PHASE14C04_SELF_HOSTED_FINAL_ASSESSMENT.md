# Phase 14C.0.4 — Self-Hosted Windows Final Assessment

## 1. Host & Stack Verification
- **Reported Host Specs (Phase 14C.0.3):** `Intel(R) Core(TM) i5-8365U` (`4` cores / `8` logical), `15.75 GB` RAM, `102.35 GB` free on `D:`, `11.9 GB` free on `C:`.
- **Stack:** PostgreSQL 17 (`127.0.0.1:5432`, `tenderlens_app` least-privilege role), FastAPI (`uvicorn`), Vite/React frontend, `LocalStorageAdapter` (`./storage/uploads`).

## 2. Operational Trade-Offs
- **Strengths:** `$0/mo`, zero external accounts/cards, native `20 MB` uploads, zero cold starts, full `30-day` local encrypted `pg_dump -Fc` retention on `D:`.
- **Limitations:** Unavailable whenever the Windows host sleeps, shuts down, or loses power; no remote evaluator access without configuring tunnels/port forwarding (not authorized).
- **Demo Suitability:** Safest offline/in-person or screen-shared demo fallback; inferior to Option A for asynchronous remote evaluator testing.
