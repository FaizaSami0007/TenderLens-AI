# Phase 12B Release-Readiness Matrix

| # | Capability / Gate | Status | Scope & Evidence |
|---|---|---|---|
| 1 | Backend regression tests | **VERIFIED** | `ruff` (`0` errors) + `pytest` (`33/33` passed locally) |
| 2 | Frontend regression tests | **VERIFIED** | `eslint` (`0` errors) + `vitest` (`24/24` passed locally) |
| 3 | TypeScript and production build | **VERIFIED** | `tsc -b && vite build` succeeded (`dist/`) |
| 4 | Production `npm audit` | **VERIFIED** | `npm audit --omit=dev` → `0` vulnerabilities |
| 5 | Full `npm audit` | **VERIFIED WITH LIMITATIONS** | `8` dev-only advisories (`vitest`, `jsdom`, `vite`, `esbuild`) requiring major upgrade; zero prod runtime exposure |
| 6 | Database migrations | **VERIFIED** | Linear Alembic `0001`–`0007`; live `base` <-> `head` tested on `tenderlens_test` |
| 7 | Backup and restore | **VERIFIED WITH LIMITATIONS** | Local `pg_dump` (`93,313` B) + `pg_restore` (`22` tables) verified; managed cloud backups pending `D-009`/`D-010` |
| 8 | Docker build | **NOT EXECUTED** | `docker` CLI unavailable in local Windows environment |
| 9 | Container runtime verification | **NOT EXECUTED** | Blocked by missing local Docker Engine |
| 10 | Private storage durability | **OWNER DECISION REQUIRED** | `LocalStorageAdapter` verified locally; cloud durability requires `D-008` decision |
| 11 | Authentication and authorization | **VERIFIED** | Argon2id, JWT, `token_version` logout revocation, RBAC verified |
| 12 | Tenant isolation | **VERIFIED** | Cross-company IDOR (`403`/`404`) verified across all resources |
| 13 | Production configuration | **VERIFIED** | `config.py` production validators & `/docs` disablement tested |
| 14 | AI provider readiness | **OWNER DECISION REQUIRED** | `D-007` (`ADR-007`) remains `Proposed`; deterministic-only mode verified |
| 15 | Frontend/backend hosting | **OWNER DECISION REQUIRED** | `D-009`: No Vercel/Render accounts or credentials configured |
| 16 | Managed database | **OWNER DECISION REQUIRED** | `D-009`: No managed PostgreSQL 17 instance provisioned |
| 17 | Staging smoke tests | **ENVIRONMENT BLOCKED** | Local `scripts/smoke_test.py` passed; cloud staging not deployed |
| 18 | Backup policy approval | **OWNER DECISION REQUIRED** | `D-010`: `24h` RPO / `2h` RTO / `30d` retention awaiting owner sign-off |
