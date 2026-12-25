# Data Dictionary — System Design Reference (16 Entities)

Authoritative Phase 3 logical data dictionary aligned 1:1 with [database-design.md](database-design.md) and [erd.md](erd.md).

| # | Entity | Purpose | Key Attributes |
|---|---|---|---|
| 1 | `users` | Account identity | `id`, `full_name`, `email`, `password_hash`, `is_active`, `token_version` |
| 2 | `companies` | Workspace & profile | `id`, `name`, `registration_no`, `tax_no`, `address`, `services`, `team_summary` |
| 3 | `company_memberships` | User-company RBAC link | `id`, `user_id`, `company_id`, `role`, `is_active` |
| 4 | `company_documents` | Evidence file metadata & extraction state | `id`, `company_id`, `filename`, `storage_key`, `checksum_sha256`, `document_type`, `issue_date`, `expiry_date`, `status`, `processing_status`, `page_count`, `extracted_page_count`, `ocr_required_page_count`, `extracted_at` |
| 5 | `company_projects` | Past performance | `id`, `company_id`, `title`, `client`, `scope`, `value_amount`, `currency`, `completion_date`, `description` |
| 6 | `tenders` | Tender workspace | `id`, `company_id`, `title`, `reference_no`, `authority`, `jurisdiction`, `category`, `description`, `publication_date`, `submission_deadline`, `currency`, `estimated_value`, `status`, `is_archived`, `created_by` |
| 7 | `tender_documents` | Uploaded tender PDF & extraction state | `id`, `tender_id`, `company_id`, `storage_key`, `filename`, `checksum_sha256`, `mime_type`, `page_count`, `ocr_used`, `ocr_status`, `processing_status`, `extracted_page_count`, `ocr_required_page_count`, `extracted_at` |
| 8 | `document_pages` | Page-aware text (tender or company doc) | `id`, `tender_document_id`, `company_document_id`, `company_id`, `page_no`, `raw_text`, `ocr_used`, `ocr_status`, `char_count`, `extraction_status`, `error_message` |
| 9 | `document_chunks` | Searchable RAG chunks | `id`, `tender_document_id`, `tender_id`, `company_id`, `chunk_index`, `page_no`, `section_ref`, `content`, `search_vector` |
| 10 | `analysis_jobs` | Async/bounded job state | `id`, `tender_id`, `tender_document_id`, `company_id`, `status`, `progress_pct`, `current_stage`, `provider_name`, `model_id`, `prompt_version`, `warnings_json`, `error_code`, `error_message` |
| 11 | `tender_requirements` | Extracted requirement | `id`, `tender_id`, `company_id`, `source_document_id`, `category`, `requirement_text`, `mandatory`, `page_no`, `source_pages`, `section_ref`, `source_quote`, `confidence`, `extraction_status`, `validation_status`, `review_status` |
| 12 | `requirement_evidence` | Req ↔ Evidence link | `id`, `requirement_id`, `company_id`, `company_document_id`, `company_project_id`, `link_source`, `rationale`, `reviewed_by` |
| 13 | `compliance_results` | Reviewable match state | `id`, `requirement_id`, `company_id`, `status`, `explanation`, `reviewer_notes`, `reviewer_id`, `reviewed_at` |
| 14 | `proposal_drafts` | Editable bid draft | `id`, `tender_id`, `company_id`, `version`, `content_json`, `ai_model_id`, `prompt_version`, `created_by` |
| 15 | `tender_deadlines` | Deadlines & milestones | `id`, `tender_id`, `company_id`, `label`, `due_at`, `source_page`, `status`, `reminder_days_before` |
| 16 | `ai_analysis_history` | AI audit trail | `id`, `tender_id`, `company_id`, `task_type`, `model_id`, `prompt_version`, `status`, `input_tokens`, `output_tokens` |
| 17 | `compliance_audit_history` | Append-only human compliance audit trail (Phase 8) | `id`, `company_id`, `tender_id`, `requirement_id`, `previous_status`, `new_status`, `reviewer_id`, `reason_or_note`, `evidence_change_summary`, `created_at` |
| 18 | `tender_conversations` | User- and tender-scoped Q&A sessions (Phase 9) | `id`, `company_id`, `tender_id`, `user_id`, `title`, `is_archived`, `created_at`, `updated_at` |
| 19 | `tender_messages` | Q&A messages with uncertainty & citations (Phase 9) | `id`, `conversation_id`, `company_id`, `tender_id`, `role`, `content`, `uncertainty_state`, `citations_json`, `limitations_json`, `provider_name`, `model_id`, `prompt_version` |
| 20 | `proposal_sections` | Editable proposal sections with provenance & optimistic lock (Phase 10) | `id`, `tender_id`, `company_id`, `section_key`, `title`, `order_index`, `content`, `state`, `provenance_json`, `missing_items_json`, `edit_version` |
| 21 | `proposal_compliance_responses` | Requirement-by-requirement proposal response matrix (Phase 10) | `id`, `tender_id`, `company_id`, `requirement_id`, `response_text`, `review_state`, `updated_by`, `reviewed_by`, `reviewed_at` |
