# Phase 14C.1A — SQLAlchemy Serverless Strategy
- **Local / Persistent Process (`DB_POOL_MODE=pooled`):** `QueuePool` (`pool_size=5, max_overflow=10, pool_pre_ping=True, pool_recycle=300`) reuses connections safely with stale-connection pre-ping.
- **Vercel Serverless (`VERCEL=1` or `DB_POOL_MODE=nullpool`):** `NullPool` closes connections immediately after each request/session, preventing idle connection exhaustion and stale sockets across frozen serverless function instances and Neon's 5-minute scale-to-zero cycles.
- **Bounded Timeouts:** `connect_timeout=5s` and `statement_timeout=15000ms` prevent infinite waits when Neon is suspended or unreachable.
