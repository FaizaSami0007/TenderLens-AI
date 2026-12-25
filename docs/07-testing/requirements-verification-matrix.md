# Phase 11 Requirements Verification Matrix

| Requirement ID | Priority | Description | Implementation | Test | Result |
|---|---|---|---|---|---|
| `FR-AUTH-001`..`004`, `006` | Must | Register, login, logout/revocation, `/auth/me`, tenant isolation | `auth`, `security`, `deps` | `test_auth.py`, `test_tenant_isolation.py`, `test_phase11_qa.py` | Verified |
| `FR-AUTH-005` | Should | Password reset token | Deferred | — | Deferred |
| `FR-COMP-001`..`005` | Must | Company profile, projects, private evidence, expiry, lifecycle | `companies`, `company_documents` | `test_documents.py`, `test_compliance.py`, `test_proposals.py` | Verified |
| `FR-COMP-006` | Should | Evidence library filtering | Client/API list | `company-documents.test.tsx` | Partial |
| `FR-TEND-001`..`002` | Must | Multi-authority tenders, search/filter/archive | `tenders` | `test_tenders.py`, `tenders.test.tsx` | Verified |
| `FR-DOC-001`..`002` | Must | Safe PDF intake, page-aware PyMuPDF extraction, OCR flagging | `documents`, `extraction` | `test_documents.py` | Verified |
| `FR-AI-001`..`003` | Must | AI job lifecycle, grounded extraction schema, source citations | `ai/analysis_service.py` | `test_ai_analysis.py` | Verified (Mocked provider; `ADR-007` Proposed) |
| `FR-AI-004` | Must | Human review & correction of requirements | `requirements` | `test_ai_analysis.py`, `tenders.test.tsx` | Verified |
| `FR-MATCH-001`..`002`, `FR-CMPL-001`..`002` | Must | Candidate matching, manual linking, `BR-004` review, audit trail, counts | `matching`, `compliance` | `test_compliance.py`, `compliance.test.tsx` | Verified |
| `FR-QA-001` | Should | Source-grounded Tender Q&A | `rag` (`tsvector`) | `test_assistant.py`, `assistant.test.tsx` | Verified (Lexical + `provider_unavailable`) |
| `FR-BID-001` | Should | Grounded proposal drafting & placeholders | `proposal` | `test_proposals.py`, `proposal.test.tsx` | Verified |
| `FR-REP-001`..`002` | Must/Should | Proposal `.docx` export with disclaimers | `export_service.py` | `test_proposals.py`, `test_phase11_qa.py` | Verified (Proposal export; general tender report deferred) |
| `FR-DLN-001` | Should | Deadline tracking | `Tender.submission_deadline`, `tender_deadlines` | `test_tenders.py` | Partial (Tender deadline field verified; standalone deadline CRUD deferred) |
| `FR-CMP-001` | Could | Multi-tender comparison | Deferred | — | Deferred |
