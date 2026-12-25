# Database Implementation (`Phase 4`)

## 1. ORM & Schema Mapping
All **16 Phase 3 entities** are implemented in `backend/app/models/` using SQLAlchemy 2.x declarative mapping (`UUID` primary keys, `TIMESTAMPTZ` timestamps, consistent `NAMING_CONVENTION`):
`users`, `companies`, `company_memberships`, `company_documents`, `company_projects`, `tenders`, `tender_documents`, `document_pages`, `document_chunks`, `analysis_jobs`, `tender_requirements`, `requirement_evidence`, `compliance_results`, `proposal_drafts`, `tender_deadlines`, `ai_analysis_history`.

## 2. Constraints & Indexes
- `CHECK` constraints enforce all documented enums (`role`, `status`, `category`, `mandatory`, `review_status`, `link_source`).
- Partial unique indexes enforce unique non-null `companies.registration_no`, `(company_id, reference_no)` on `tenders`, and `uq_active_job_per_doc` on `analysis_jobs`.
- GIN index `ix_chunks_search_gin` indexes `document_chunks.search_vector` (`TSVECTOR` generated column).

## 3. Alembic Migrations
- Configured in `backend/alembic.ini` and `backend/migrations/env.py` importing `app.models`.
- Initial migration: `backend/migrations/versions/0001_initial_schema.py`.
- To run against a dedicated PostgreSQL 17 test database:
  ```powershell
  alembic -x db_url=postgresql+psycopg://postgres:<PASSWORD>@localhost:5432/tenderlens_test upgrade head
  ```
