# Database Indexing & Integrity Strategy

Every index below is justified by an explicit Phase 1/2 query pattern.

## 1. Index Catalogue
| Table | Index | Type | Query / Use-Case Justification |
|---|---|---|---|
| `users` | `uq_users_email` on `(email)` | Unique B-Tree | Login & duplicate registration check (`FR-AUTH-001`, `FR-AUTH-002`) |
| `company_memberships` | `ix_memberships_user_company` on `(user_id, company_id)` | Unique B-Tree | Fast tenant-guard lookup on every API call (`FR-AUTH-006`) |
| `company_documents` | `ix_comp_docs_company_status` on `(company_id, status, expiry_date)` | Composite B-Tree | Evidence library filtering & expiry alerts (`SCR-13`, `FR-COMP-006`) |
| `tenders` | `ix_tenders_company_status_deadline` on `(company_id, status, submission_deadline)` | Composite B-Tree | Tender Library & Dashboard KPI/deadline queries (`SCR-05`, `SCR-06`) |
| `tender_documents` | `ix_tender_docs_tender` on `(tender_id, company_id)` | Composite B-Tree | Lookup uploaded PDFs for a tender |
| `document_chunks` | `ix_chunks_search_gin` on `(search_vector)` | GIN | PostgreSQL full-text search for Tender Q&A (`FR-QA-001`, `ADR-005`) |
| `document_chunks` | `ix_chunks_tender_page` on `(tender_id, page_no)` | Composite B-Tree | Scoped chunk retrieval per tender |
| `analysis_jobs` | `ix_jobs_doc_status` on `(tender_document_id, status)` | Composite B-Tree | Duplicate active job guard & status polling (`SCR-08`, `FR-AI-001`) |
| `tender_requirements` | `ix_reqs_tender_cat_review` on `(tender_id, category, review_status)` | Composite B-Tree | Requirements Explorer filters (`SCR-10`) |
| `requirement_evidence` | `ix_req_ev_requirement` on `(requirement_id)` | B-Tree | Evidence Matching & Compliance Center joins (`SCR-14`, `SCR-15`) |
| `tender_deadlines` | `ix_deadlines_company_due` on `(company_id, status, due_at)` | Composite B-Tree | Upcoming & overdue deadline queries (`SCR-19`) |

## 2. Delete, Concurrency & Transaction Boundaries
- **Cascade Deletes:** Deleting a `Tender` cascades to `tender_documents`, `document_pages`, `document_chunks`, `analysis_jobs`, `tender_requirements`, `requirement_evidence`, `compliance_results`, `proposal_drafts`, `tender_deadlines`, and `ai_analysis_history` (and triggers async cleanup of private storage object).
- **Original Document Preservation:** `tender_documents` records and their private storage objects are immutable once uploaded; re-analysis reads the preserved file without overwriting it.
- **Concurrency & Transactions:**
  - Duplicate active `analysis_jobs` (`status IN ('Queued', 'Validating', 'Extracting', 'Analyzing', 'Validating Results')`) prevented using a partial unique index `uq_active_job_per_doc ON analysis_jobs(tender_document_id) WHERE status NOT IN ('Completed', 'Failed')`.
  - AI extraction persistence runs in a single DB transaction: insert `tender_requirements` + `ai_analysis_history` + update `analysis_jobs.status = 'Completed'`.
