# Phase 12A Blocker Register

| ID | Severity | Description | Affected Component | Fix / Proposed Resolution | Verification Evidence | Remaining Owner Decision |
|---|---|---|---|---|---|---|
| `BLK-12A-01` | High (Resolved) | React Router 6 security advisories (1 High, 3 Moderate) | `frontend/package.json`, `package-lock.json` | Upgraded `react-router-dom` to `^7.18.8` after auditing all 18 SPA imports | `npm audit --omit=dev` → `0` vulnerabilities; `vitest` + `vite build` pass | None |
| `BLK-12A-02` | External Dependency | Docker Engine unavailable locally | `backend/Dockerfile` | Static Dockerfile inspection completed; run `docker build` in CI/host | `container-verification.md` | Hosting / CI runner |
| `BLK-12A-03` | External Dependency | `ADR-008` private storage unresolved | `StorageAdapter` | Compared persistent disk vs S3/R2 | `storage-decision-assessment.md` | Owner approval of Option 1 or 2 |
| `BLK-12A-04` | External Dependency | `ADR-007` AI provider remains `Proposed` | `AIProviderAdapter`, `AIAnswerProvider` | Verified deterministic-only launch works without `GEMINI_API_KEY` | `test_ai_analysis.py`, `test_assistant.py` | Owner approval of Gemini or deterministic-only launch |
| `BLK-12A-05` | External Dependency | Hosting, managed PostgreSQL, and RPO/RTO targets unselected | Deployment topology | Documented recommendations and `pg_dump`/`pg_restore` test | `backup-restore-verification.md` | Owner platform & policy approval |

*Phase 12B Note:* Dev-only `npm audit` (`8` advisories in `vitest`/`jsdom`) is tracked in `phase12b-security-audit.md`; `D-007`–`D-010` are consolidated in `phase12b-owner-decision-register.md`.
