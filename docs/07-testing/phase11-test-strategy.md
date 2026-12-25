# Phase 11 Test Strategy

## Scope & Approach
Phase 11 verifies end-to-end system quality across backend, PostgreSQL 17, Alembic migrations (`0001`–`0007`), API contracts, multi-tenant security, OOXML `.docx` generation, and frontend UI/UX without adding new features or modifying `ADR-007` (`Proposed`).

## Test Layers Executed
1. **Static Analysis:** `ruff check app tests`, `eslint .`, `tsc -b`.
2. **Backend Integration & E2E (`pytest -v`):** Live PostgreSQL `tenderlens_test` with per-test transaction rollback, covering Auth, Documents, Tenders, AI Extraction Guard, Compliance, Assistant/RAG, Proposals, and Phase 11 integrated E2E/Security/DOCX/Latency (`tests/test_phase11_qa.py`).
3. **Frontend Component & Flow (`vitest run` + `vite build`):** 9 test suites (`24` tests) in jsdom + production bundle build.
4. **Browser & Visual DOCX Rendering:** Noted as **NOT EXECUTED** where headless Chrome remote debugging (`DevToolsActivePort`) and desktop Microsoft Word/LibreOffice renderers were unavailable in the execution environment.
