# Data Dictionary — Conceptual & Logical Baseline

> Phase 1 conceptual data model. Authoritative Phase 3 PostgreSQL schema (16 tables including `document_pages`, `document_chunks`, and `analysis_jobs`), ERD, and indexing strategy are finalized in [database-design.md](../04-system-design/database-design.md) and [erd.md](../04-system-design/erd.md).

## 1. Ownership & Isolation Boundary
Every tenant-scoped entity (`CompanyDocument`, `CompanyProject`, `Tender`, `TenderDocument`, `TenderRequirement`, `RequirementEvidence`, `ComplianceResult`, `ProposalDraft`, `TenderDeadline`, `AIAnalysisHistory`) is owned by a `company_id` (directly or via FK to `Tender` / `Company`) to enforce strict workspace isolation (`BR-001`).

## 2. Entity Specifications

| Entity | Primary Key | Foreign Keys | Unique Constraints | Required Fields | Nullable Fields | Audit Fields |
|---|---|---|---|---|---|---|
| **User** | `id` (UUID) | — | `email` | `full_name`, `email`, `password_hash`, `is_active` | `last_login_at` | `created_at`, `updated_at` |
| **Company** | `id` (UUID) | — | `registration_no` (when set) | `name` | `registration_no`, `tax_no`, `address`, `contact_email`, `industry`, `services`, `team_summary` | `created_at`, `updated_at` |
| **CompanyMembership** | `id` (UUID) | `user_id` → `User.id`, `company_id` → `Company.id` | `(user_id, company_id)` | `user_id`, `company_id`, `role` (`Company Admin`, `Tender Officer`, `Reviewer`), `is_active` | `invited_by` | `created_at`, `updated_at` |
| **CompanyDocument** | `id` (UUID) | `company_id` → `Company.id`, `uploaded_by` → `User.id`, `reviewed_by` → `User.id` | `storage_key` | `company_id`, `filename`, `storage_key`, `checksum_sha256`, `mime_type`, `file_size_bytes`, `document_type`, `status` (`Uploaded`/`Extracted`/`Reviewed`/`Verified`) | `issue_date`, `expiry_date`, `reviewed_at` | `created_at`, `updated_at` |
| **CompanyProject** | `id` (UUID) | `company_id` → `Company.id` | — | `company_id`, `title`, `description` | `client`, `scope`, `value_amount`, `currency`, `completion_date` | `created_at`, `updated_at` |
| **Tender** | `id` (UUID) | `company_id` → `Company.id`, `created_by` → `User.id` | `(company_id, reference_no)` (when set) | `company_id`, `title`, `authority`, `jurisdiction`, `status`, `created_by` | `reference_no`, `category`, `submission_deadline` | `created_at`, `updated_at` |
| **TenderDocument** | `id` (UUID) | `tender_id` → `Tender.id`, `company_id` → `Company.id`, `uploaded_by` → `User.id` | `storage_key` | `tender_id`, `company_id`, `storage_key`, `filename`, `checksum_sha256`, `file_size_bytes`, `page_count` | `ocr_used` | `uploaded_at` |
| **TenderRequirement** | `id` (UUID) | `tender_id` → `Tender.id`, `company_id` → `Company.id`, `reviewed_by` → `User.id` | — | `tender_id`, `company_id`, `category`, `requirement_text`, `mandatory` (`true`/`false`/`unknown`), `review_status` | `page_no`, `section_ref`, `source_quote`, `confidence`, `reviewed_at` | `created_at`, `updated_at` |
| **RequirementEvidence** | `id` (UUID) | `requirement_id` → `TenderRequirement.id`, `company_id` → `Company.id`, `company_document_id` → `CompanyDocument.id`, `company_project_id` → `CompanyProject.id`, `reviewed_by` → `User.id` | — | `requirement_id`, `company_id`, `link_source` (`AI`/`Manual`) | `company_document_id`, `company_project_id`, `rationale`, `reviewed_at` | `created_at` |
| **ComplianceResult** | `id` (UUID) | `requirement_id` → `TenderRequirement.id`, `company_id` → `Company.id`, `reviewer_id` → `User.id` | `requirement_id` (active result) | `requirement_id`, `company_id`, `status` (`Matched`/`Gap Identified`/`Needs Verification`) | `explanation`, `reviewer_notes`, `reviewer_id`, `reviewed_at` | `created_at`, `updated_at` |
| **ProposalDraft** | `id` (UUID) | `tender_id` → `Tender.id`, `company_id` → `Company.id`, `created_by` → `User.id` | `(tender_id, version)` | `tender_id`, `company_id`, `version`, `content`, `created_by` | `ai_model_id`, `prompt_version` | `created_at`, `updated_at` |
| **TenderDeadline** | `id` (UUID) | `tender_id` → `Tender.id`, `company_id` → `Company.id`, `confirmed_by` → `User.id` | — | `tender_id`, `company_id`, `label`, `status` (`Unconfirmed`/`Confirmed`/`Completed`/`Overdue`) | `due_at`, `source_page`, `reminder_days_before`, `confirmed_at` | `created_at`, `updated_at` |
| **AIAnalysisHistory** | `id` (UUID) | `tender_id` → `Tender.id`, `company_id` → `Company.id`, `triggered_by` → `User.id` | — | `tender_id`, `company_id`, `task_type`, `model_id`, `prompt_version`, `status` (`Queued`/`Extracting`/`Analyzing`/`Validating`/`Completed`/`Failed`) | `error_code`, `error_message`, `completed_at` | `created_at` |

## 3. Relationship Summary
- `Company` 1──* `CompanyMembership` *──1 `User`
- `Company` 1──* `CompanyDocument`, `CompanyProject`, `Tender`
- `Tender` 1──* `TenderDocument`, `TenderRequirement`, `ProposalDraft`, `TenderDeadline`, `AIAnalysisHistory`
- `TenderRequirement` 1──* `RequirementEvidence` *──0..1 `CompanyDocument` / `CompanyProject`
- `TenderRequirement` 1──1 `ComplianceResult`

## 4. Integrity Principles
- Enforce foreign keys and `company_id` scoping on all tenant queries.
- Store files outside public web roots; database stores metadata, SHA-256 checksums, and opaque storage keys.
- Preserve original tender files, page numbers, AI model/prompt versions, and human review audit trails.
- Never store raw secrets or API keys in database records.
