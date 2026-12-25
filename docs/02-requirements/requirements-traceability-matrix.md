# Requirements Traceability Matrix (RTM)

Connects **Business Objectives (`project-charter.md`) → Functional Requirements (`functional-requirements.md`) → Use Cases (`use-case-specification.md`) → System Modules (`system-architecture.md`) → Test Cases (`test-plan.md` & planned tests)**.

## 1. Traceability Matrix

| Business Objective | FR ID | Priority | Use Case | Backend / Frontend Module | Test Case(s) | Coverage Status |
|---|---|---|---|---|---|---|
| Secure workspace & access control | `FR-AUTH-001` | Must | `UC-01` | `auth` | `TC-13` (Register & hash password) | Covered |
| Secure workspace & access control | `FR-AUTH-002` | Must | `UC-02` | `auth` | `TC-14` (Valid/invalid login) | Covered |
| Secure workspace & access control | `FR-AUTH-003` | Must | `UC-02` | `auth` | `TC-15` (Logout invalidates session) | Covered |
| Secure workspace & access control | `FR-AUTH-004` | Must | `UC-02` | `auth` | `TC-16` (`GET /api/v1/auth/me`) | Covered |
| Account recovery | `FR-AUTH-005` | Should | `UC-02` | `auth` | `TC-17` (Password reset token) | Planned (Should) |
| Company-level data isolation | `FR-AUTH-006` | Must | `UC-03` | `auth` | `TC-10` (Cross-company access denied) | Covered |
| Company profile & capabilities | `FR-COMP-001` | Must | `UC-03` | `companies` | `TC-18` (Save & reload company profile) | Covered |
| Company past performance | `FR-COMP-002` | Must | `UC-03` | `companies` | `TC-19` (CRUD company past projects) | Covered |
| Private company evidence library | `FR-COMP-003` | Must | `UC-04` | `documents` | `TC-20` (Private evidence upload) | Covered |
| Evidence metadata & expiry | `FR-COMP-004` | Must | `UC-04` | `documents` | `TC-21` (Metadata & expiry flagging) | Covered |
| Human-verified evidence lifecycle | `FR-COMP-005` | Must | `UC-04` | `documents` | `TC-09`, `TC-22` (Lifecycle state rules) | Covered |
| Evidence searchability | `FR-COMP-006` | Should | `UC-04` | `documents` | `TC-23` (Filter evidence library) | Planned (Should) |
| Multi-authority tender organization | `FR-TEND-001` | Must | `UC-05` | `tenders` | `TC-24` (Create tender with authority) | Covered |
| Tender library management | `FR-TEND-002` | Must | `UC-05` | `tenders` | `TC-25` (Search/filter company tenders) | Covered |
| Safe tender PDF intake | `FR-DOC-001` | Must | `UC-06` | `documents` | `TC-01`, `TC-02`, `TC-03`, `TC-04` | Covered |
| Page-aware text & OCR fallback | `FR-DOC-002` | Must | `UC-06` | `extraction` | `TC-01`, `TC-04`, `TC-26` (Page/OCR) | Covered |
| Reliable async AI execution | `FR-AI-001` | Must | `UC-07` | `ai` | `TC-01`, `TC-11`, `TC-27` (Job polling) | Covered |
| Structured requirement extraction | `FR-AI-002` | Must | `UC-07` | `ai` | `TC-05`, `TC-06`, `TC-11` | Covered |
| Source traceability | `FR-AI-003` | Must | `UC-07` | `ai` | `TC-05` (Page/section citations) | Covered |
| Human review & correction | `FR-AI-004` | Must | `UC-08` | `tenders` / `requirements` | `TC-28` (Edit/confirm/reject req) | Covered |
| Evidence-to-requirement matching | `FR-MATCH-001` | Must | `UC-09` | `matching` | `TC-09` (Unreviewed != Matched) | Covered |
| Manual linking & override | `FR-MATCH-002` | Must | `UC-09` | `matching` | `TC-29` (Manual link & Matched state) | Covered |
| Compliance checklist & audit | `FR-CMPL-001` | Must | `UC-10` | `matching` / `compliance` | `TC-30` (Checklist notes & audit) | Covered |
| Honest completeness indicator | `FR-CMPL-002` | Must | `UC-10` | `matching` / `compliance` | `TC-31` (Counts & non-legal disclaimer) | Covered |
| Source-grounded Tender Q&A | `FR-QA-001` | Should | `UC-11` | `retrieval` / `ai` | `TC-07`, `TC-08` | Covered |
| Grounded proposal drafting | `FR-BID-001` | Should | `UC-12` | `reports` / `ai` | `TC-12` (Missing fact placeholder) | Covered |
| Grounded analysis report | `FR-REP-001` | Must | `UC-13` | `reports` | `TC-32` (Report compilation & caveats) | Covered |
| Report export | `FR-REP-002` | Should | `UC-13` | `reports` | `TC-33` (Downloadable report export) | Planned (Should) |
| Deadline tracking | `FR-DLN-001` | Should | `UC-14` | `tenders` / `deadlines` | `TC-06`, `TC-34` (Deadline confirmation) | Covered |
| Multi-tender comparison | `FR-CMP-001` | Could | `UC-15` | `tenders` | `TC-35` (Side-by-side comparison) | Planned (Could) |

## 2. Coverage Summary
- **Total Functional Requirements:** 30
- **Must Requirements:** 23 — **23 / 23 (100%)** mapped to Use Cases, Modules, and Test Cases.
- **Should Requirements:** 6 — **6 / 6 (100%)** mapped to Use Cases and Test Cases (`TC-07`, `TC-08`, `TC-12`, `TC-17`, `TC-23`, `TC-33`, `TC-34`).
- **Could Requirements:** 1 — **1 / 1 (100%)** mapped (`FR-CMP-001` → `UC-15` → `TC-35`).
- **Orphan Requirements:** 0.
- **Note on Test Plan Alignment:** `docs/07-testing/test-plan.md` currently lists `TC-01`–`TC-12`; `TC-13`–`TC-35` are identified here as required Phase 4 test cases to achieve full automated coverage of all Must/Should/Could requirements.
