# Database Design — PostgreSQL Schema Specification

- **Engine:** PostgreSQL 17 (`ADR-004`), accessed via SQLAlchemy 2.x + Alembic (`ADR-010`).
- **Identifiers:** `UUID` primary keys (`gen_random_uuid()` / Python `uuid4`).
- **Timestamps:** All timestamps use `TIMESTAMPTZ` (UTC).
- **Tenant Isolation:** All tenant-owned tables carry `company_id UUID NOT NULL REFERENCES companies(id) ON DELETE CASCADE` (`BR-001`).

## Entity Specifications (16 Tables)

### 1. `users`
- **Purpose:** Authenticated user accounts.
- **PK:** `id UUID` | **Unique:** `email`
- **Columns:** `full_name VARCHAR(150) NOT NULL`, `email VARCHAR(255) NOT NULL`, `password_hash VARCHAR(255) NOT NULL`, `is_active BOOLEAN NOT NULL DEFAULT true`, `token_version INTEGER NOT NULL DEFAULT 1`, `last_login_at TIMESTAMPTZ NULL`, `created_at TIMESTAMPTZ NOT NULL DEFAULT now()`, `updated_at TIMESTAMPTZ NOT NULL DEFAULT now()`.

### 2. `companies`
- **Purpose:** Company workspace & profile information.
- **PK:** `id UUID` | **Unique:** `registration_no` (partial unique `WHERE registration_no IS NOT NULL`)
- **Columns:** `name VARCHAR(200) NOT NULL`, `registration_no VARCHAR(100) NULL`, `tax_no VARCHAR(100) NULL`, `address TEXT NULL`, `contact_email VARCHAR(255) NULL`, `industry VARCHAR(120) NULL`, `services TEXT NULL`, `team_summary TEXT NULL`, `created_at TIMESTAMPTZ NOT NULL`, `updated_at TIMESTAMPTZ NOT NULL`.

### 3. `company_memberships`
- **Purpose:** Links users to companies with RBAC roles.
- **PK:** `id UUID` | **FKs:** `user_id -> users(id) ON DELETE CASCADE`, `company_id -> companies(id) ON DELETE CASCADE`, `invited_by -> users(id) ON DELETE SET NULL`
- **Unique:** `(user_id, company_id)`
- **Check:** `role IN ('Company Admin', 'Tender Officer', 'Reviewer')`
- **Columns:** `user_id UUID NOT NULL`, `company_id UUID NOT NULL`, `role VARCHAR(32) NOT NULL`, `is_active BOOLEAN NOT NULL DEFAULT true`, `created_at`, `updated_at`.

### 4. `company_documents`
- **Purpose:** Private company evidence metadata & verification lifecycle.
- **PK:** `id UUID` | **FKs:** `company_id -> companies(id)`, `uploaded_by -> users(id)`, `reviewed_by -> users(id)`
- **Unique:** `storage_key`
- **Check:** `status IN ('Uploaded', 'Extracted', 'Reviewed', 'Verified')`, `expiry_date IS NULL OR issue_date IS NULL OR expiry_date >= issue_date`
- **Columns:** `company_id`, `filename VARCHAR(255) NOT NULL`, `storage_key VARCHAR(255) NOT NULL`, `checksum_sha256 CHAR(64) NOT NULL`, `mime_type VARCHAR(100) NOT NULL`, `file_size_bytes BIGINT NOT NULL`, `document_type VARCHAR(80) NOT NULL`, `issue_date DATE NULL`, `expiry_date DATE NULL`, `status VARCHAR(20) NOT NULL DEFAULT 'Uploaded'`, `uploaded_by`, `reviewed_by NULL`, `reviewed_at TIMESTAMPTZ NULL`, `created_at`, `updated_at`.

### 5. `company_projects`
- **Purpose:** Past performance records for matching and proposal grounding.
- **PK:** `id UUID` | **FK:** `company_id -> companies(id)`
- **Check:** `value_amount IS NULL OR value_amount >= 0`
- **Columns:** `company_id`, `title VARCHAR(255) NOT NULL`, `client VARCHAR(200) NULL`, `scope TEXT NULL`, `value_amount NUMERIC(15,2) NULL`, `currency VARCHAR(10) NULL`, `completion_date DATE NULL`, `description TEXT NOT NULL`, `created_at`, `updated_at`.

### 6. `tenders`
- **Purpose:** Tender workspace record with explicit authority & jurisdiction (`BR-002`).
- **PK:** `id UUID` | **FKs:** `company_id -> companies(id)`, `created_by -> users(id)`
- **Unique:** `(company_id, reference_no)` (partial `WHERE reference_no IS NOT NULL`)
- **Check:** `status IN ('Draft', 'Uploaded', 'Queued', 'Extracting', 'Analyzing', 'Validating', 'Completed', 'Failed')`
- **Columns:** `company_id`, `title VARCHAR(300) NOT NULL`, `reference_no VARCHAR(120) NULL`, `authority VARCHAR(150) NOT NULL`, `jurisdiction VARCHAR(120) NOT NULL`, `category VARCHAR(100) NULL`, `submission_deadline TIMESTAMPTZ NULL`, `status VARCHAR(20) NOT NULL DEFAULT 'Draft'`, `created_by`, `created_at`, `updated_at`.

### 7. `tender_documents`
- **Purpose:** Uploaded tender PDF metadata in private storage.
- **PK:** `id UUID` | **FKs:** `tender_id -> tenders(id) ON DELETE CASCADE`, `company_id -> companies(id)`, `uploaded_by -> users(id)`
- **Unique:** `storage_key`
- **Columns:** `tender_id`, `company_id`, `storage_key VARCHAR(255) NOT NULL`, `filename VARCHAR(255) NOT NULL`, `checksum_sha256 CHAR(64) NOT NULL`, `file_size_bytes BIGINT NOT NULL`, `page_count INTEGER NOT NULL DEFAULT 0`, `ocr_used BOOLEAN NOT NULL DEFAULT false`, `uploaded_by`, `uploaded_at TIMESTAMPTZ NOT NULL DEFAULT now()`.

### 8. `document_pages`
- **Purpose:** Page-level extracted text preserving exact 1-based page boundaries.
- **PK:** `id UUID` | **FKs:** `tender_document_id -> tender_documents(id) ON DELETE CASCADE`, `company_id -> companies(id)`
- **Unique:** `(tender_document_id, page_no)`
- **Columns:** `tender_document_id`, `company_id`, `page_no INTEGER NOT NULL`, `raw_text TEXT NOT NULL`, `ocr_used BOOLEAN NOT NULL DEFAULT false`, `char_count INTEGER NOT NULL`, `created_at`.

### 9. `document_chunks`
- **Purpose:** Searchable text chunks with PostgreSQL `tsvector` for grounded Q&A (`ADR-005`).
- **PK:** `id UUID` | **FKs:** `tender_document_id -> tender_documents(id) ON DELETE CASCADE`, `tender_id -> tenders(id) ON DELETE CASCADE`, `company_id -> companies(id)`
- **Columns:** `tender_document_id`, `tender_id`, `company_id`, `chunk_index INTEGER NOT NULL`, `page_no INTEGER NOT NULL`, `section_ref VARCHAR(150) NULL`, `content TEXT NOT NULL`, `search_vector TSVECTOR GENERATED ALWAYS AS (to_tsvector('english', content)) STORED`, `created_at`.

### 10. `analysis_jobs`
- **Purpose:** Asynchronous processing state machine (`ADR-003`).
- **PK:** `id UUID` | **FKs:** `tender_id -> tenders(id) ON DELETE CASCADE`, `tender_document_id -> tender_documents(id) ON DELETE CASCADE`, `company_id -> companies(id)`, `triggered_by -> users(id)`
- **Check:** `status IN ('Queued', 'Validating', 'Extracting', 'Analyzing', 'Validating Results', 'Completed', 'Failed')`
- **Columns:** `tender_id`, `tender_document_id`, `company_id`, `status VARCHAR(30) NOT NULL`, `progress_pct SMALLINT NOT NULL DEFAULT 0`, `current_stage VARCHAR(100) NULL`, `error_code VARCHAR(50) NULL`, `error_message TEXT NULL`, `triggered_by`, `started_at TIMESTAMPTZ NULL`, `completed_at TIMESTAMPTZ NULL`, `created_at`, `updated_at`.

### 11. `tender_requirements`
- **Purpose:** Extracted & human-reviewed tender requirements with source citations.
- **PK:** `id UUID` | **FKs:** `tender_id -> tenders(id) ON DELETE CASCADE`, `company_id -> companies(id)`, `reviewed_by -> users(id)`
- **Check:** `category IN ('eligibility', 'technical', 'financial', 'document', 'deadline', 'evaluation', 'scope', 'other')`, `mandatory IN ('true', 'false', 'unknown')`, `review_status IN ('Pending Review', 'Confirmed', 'Edited', 'Ambiguous', 'Rejected')`
- **Columns:** `tender_id`, `company_id`, `category VARCHAR(30) NOT NULL`, `requirement_text TEXT NOT NULL`, `mandatory VARCHAR(10) NOT NULL DEFAULT 'unknown'`, `page_no INTEGER NULL`, `section_ref VARCHAR(150) NULL`, `source_quote TEXT NULL`, `confidence NUMERIC(4,3) NULL`, `review_status VARCHAR(20) NOT NULL DEFAULT 'Pending Review'`, `reviewer_notes TEXT NULL`, `reviewed_by NULL`, `reviewed_at TIMESTAMPTZ NULL`, `created_at`, `updated_at`.

### 12. `requirement_evidence`
- **Purpose:** Many-to-many link between requirements and company evidence/projects.
- **PK:** `id UUID` | **FKs:** `requirement_id -> tender_requirements(id) ON DELETE CASCADE`, `company_id -> companies(id)`, `company_document_id -> company_documents(id) ON DELETE CASCADE`, `company_project_id -> company_projects(id) ON DELETE CASCADE`, `reviewed_by -> users(id)`
- **Check:** `company_document_id IS NOT NULL OR company_project_id IS NOT NULL`, `link_source IN ('AI', 'Manual')`
- **Columns:** `requirement_id`, `company_id`, `company_document_id NULL`, `company_project_id NULL`, `link_source VARCHAR(10) NOT NULL`, `rationale TEXT NULL`, `reviewed_by NULL`, `reviewed_at TIMESTAMPTZ NULL`, `created_at`.

### 13. `compliance_results`
- **Purpose:** Current reviewable compliance state per requirement (`BR-004`).
- **PK:** `id UUID` | **Unique:** `requirement_id`
- **FKs:** `requirement_id -> tender_requirements(id) ON DELETE CASCADE`, `company_id -> companies(id)`, `reviewer_id -> users(id)`
- **Check:** `status IN ('Matched', 'Gap Identified', 'Needs Verification')`
- **Columns:** `requirement_id`, `company_id`, `status VARCHAR(25) NOT NULL DEFAULT 'Needs Verification'`, `explanation TEXT NULL`, `reviewer_notes TEXT NULL`, `reviewer_id NULL`, `reviewed_at TIMESTAMPTZ NULL`, `created_at`, `updated_at`.

### 14. `proposal_drafts`
- **Purpose:** Versioned editable proposal drafts grounded in verified company facts.
- **PK:** `id UUID` | **Unique:** `(tender_id, version)`
- **FKs:** `tender_id -> tenders(id) ON DELETE CASCADE`, `company_id -> companies(id)`, `created_by -> users(id)`
- **Columns:** `tender_id`, `company_id`, `version INTEGER NOT NULL`, `content_json JSONB NOT NULL`, `ai_model_id VARCHAR(100) NULL`, `prompt_version VARCHAR(30) NULL`, `created_by`, `created_at`, `updated_at`.

### 15. `tender_deadlines`
- **Purpose:** Submission deadlines and milestones with explicit confirmation state (`BR-009`).
- **PK:** `id UUID` | **FKs:** `tender_id -> tenders(id) ON DELETE CASCADE`, `company_id -> companies(id)`, `confirmed_by -> users(id)`
- **Check:** `status IN ('Unconfirmed', 'Confirmed', 'Completed', 'Overdue')`
- **Columns:** `tender_id`, `company_id`, `label VARCHAR(200) NOT NULL`, `due_at TIMESTAMPTZ NULL`, `source_page INTEGER NULL`, `status VARCHAR(20) NOT NULL DEFAULT 'Unconfirmed'`, `reminder_days_before INTEGER NULL`, `confirmed_by NULL`, `confirmed_at TIMESTAMPTZ NULL`, `created_at`, `updated_at`.

### 16. `ai_analysis_history`
- **Purpose:** Immutable audit log of AI model calls, prompt versions, token usage, and outcomes (`NFR-AUD-001`).
- **PK:** `id UUID` | **FKs:** `tender_id -> tenders(id) ON DELETE CASCADE`, `company_id -> companies(id)`, `triggered_by -> users(id)`
- **Columns:** `tender_id`, `company_id`, `task_type VARCHAR(50) NOT NULL`, `model_id VARCHAR(100) NOT NULL`, `prompt_version VARCHAR(30) NOT NULL`, `status VARCHAR(20) NOT NULL`, `input_tokens INTEGER NULL`, `output_tokens INTEGER NULL`, `error_message TEXT NULL`, `triggered_by`, `created_at TIMESTAMPTZ NOT NULL DEFAULT now()`.
