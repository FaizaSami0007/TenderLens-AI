export interface ApiErrorEnvelope {
  error: {
    code: string;
    message: string;
    request_id?: string;
    details?: Array<{
      loc?: Array<string | number>;
      msg?: string;
      type?: string;
    }>;
  };
}

export interface HealthResponse {
  status: string;
  database: string;
  environment: string;
}

export interface RegisterPayload {
  full_name: string;
  email: string;
  password: string;
  company_name: string;
}

export interface LoginPayload {
  email: string;
  password: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user_id: string;
  company_id: string;
  role: string;
}

export interface CurrentUser {
  id: string;
  full_name: string;
  email: string;
  company_id: string;
  company_name: string;
  role: string;
}

export interface CompanyProfile {
  id: string;
  name: string;
  registration_no: string | null;
  tax_no: string | null;
  address: string | null;
  contact_email: string | null;
  industry: string | null;
  services: string | null;
  team_summary: string | null;
  created_at: string;
  updated_at: string;
}

export interface CompanyProfileUpdatePayload {
  name: string;
  registration_no: string | null;
  tax_no: string | null;
  address: string | null;
  contact_email: string | null;
  industry: string | null;
  services: string | null;
  team_summary: string | null;
}

export interface DocumentPage {
  id: string;
  page_no: number;
  raw_text: string;
  char_count: number;
  ocr_used: boolean;
  ocr_status: "not_required" | "ocr_required" | "ocr_attempted" | "ocr_completed" | "ocr_failed";
  extraction_status: "extracted" | "ocr_required" | "empty" | "failed";
  error_message: string | null;
}

export interface CompanyDocument {
  id: string;
  filename: string;
  mime_type: string;
  file_size_bytes: number;
  checksum_sha256: string;
  document_type: string;
  issue_date: string | null;
  expiry_date: string | null;
  issuing_authority?: string | null;
  document_reference_no?: string | null;
  verification_notes?: string | null;
  expiry_date_source?: "user_supplied" | "extracted" | "reviewer_verified";
  expiry_verified_by?: string | null;
  expiry_verified_at?: string | null;
  status: string;
  processing_status:
    | "uploaded"
    | "queued"
    | "processing"
    | "completed"
    | "completed_with_warnings"
    | "failed"
    | "deleted";
  page_count: number;
  extracted_page_count: number;
  ocr_required_page_count: number;
  extraction_error_code: string | null;
  extraction_error_message: string | null;
  extracted_at: string | null;
  uploaded_by: string;
  created_at: string;
  updated_at: string;
}

export interface CompanyDocumentListResponse {
  items: CompanyDocument[];
  total: number;
  page: number;
  page_size: number;
}

export interface Tender {
  id: string;
  title: string;
  reference_no: string | null;
  authority: string;
  jurisdiction: string;
  category: string | null;
  description: string | null;
  publication_date: string | null;
  submission_deadline: string | null;
  currency: string | null;
  estimated_value: string | null;
  status: string;
  is_archived: boolean;
  created_by: string;
  created_at: string;
  updated_at: string;
}

export interface TenderListResponse {
  items: Tender[];
  total: number;
  page: number;
  page_size: number;
}

export interface TenderCreatePayload {
  title: string;
  reference_no?: string | null;
  authority: string;
  jurisdiction: string;
  category?: string | null;
  description?: string | null;
  publication_date?: string | null;
  submission_deadline?: string | null;
  currency?: string | null;
  estimated_value?: number | null;
}

export interface TenderDocument {
  id: string;
  tender_id: string;
  filename: string;
  mime_type: string;
  file_size_bytes: number;
  checksum_sha256: string;
  page_count: number;
  ocr_used: boolean;
  ocr_status: string;
  processing_status: string;
  extracted_page_count: number;
  ocr_required_page_count: number;
  extraction_error_code: string | null;
  extraction_error_message: string | null;
  extracted_at: string | null;
  uploaded_by: string;
  uploaded_at: string;
}

export interface TenderDocumentListResponse {
  items: TenderDocument[];
  total: number;
  page: number;
  page_size: number;
}

export interface AnalysisJob {
  id: string;
  tender_id: string;
  tender_document_id: string;
  status: string;
  progress_pct: number;
  current_stage: string | null;
  provider_name: string | null;
  model_id: string | null;
  prompt_version: string | null;
  warnings_json: string[] | null;
  error_code: string | null;
  error_message: string | null;
  started_at: string | null;
  completed_at: string | null;
  created_at: string;
}

export interface AIAnalysisHistory {
  id: string;
  tender_id: string;
  job_id: string | null;
  task_type: string;
  provider_name: string;
  model_id: string;
  prompt_version: string;
  status: string;
  error_message: string | null;
  created_at: string;
}

export interface TenderRequirement {
  id: string;
  tender_id: string;
  source_document_id: string | null;
  category: string;
  requirement_text: string;
  mandatory: "true" | "false" | "unknown";
  page_no: number | null;
  source_pages: number[] | null;
  section_ref: string | null;
  source_quote: string | null;
  confidence: string | null;
  extraction_status: string;
  validation_status: string;
  review_status: "Pending Review" | "Confirmed" | "Edited" | "Ambiguous" | "Rejected";
  reviewer_notes: string | null;
  reviewed_by: string | null;
  reviewed_at: string | null;
  created_at: string;
}

export interface TenderRequirementListResponse {
  items: TenderRequirement[];
  total: number;
  page: number;
  page_size: number;
}

export interface RequirementReviewPayload {
  review_status: "Confirmed" | "Edited" | "Ambiguous" | "Rejected";
  requirement_text?: string;
  reviewer_notes?: string | null;
}

export type ComplianceStatus = "Matched" | "Gap Identified" | "Needs Verification";

export interface CompanyDocumentValidityPayload {
  issue_date?: string | null;
  expiry_date?: string | null;
  issuing_authority?: string | null;
  document_reference_no?: string | null;
  verification_notes?: string | null;
  confirm_expiry_verified?: boolean;
  status?: "Uploaded" | "Extracted" | "Reviewed" | "Verified";
}

export interface CandidateEvidence {
  company_document_id: string;
  filename: string;
  document_type: string;
  status: string;
  processing_status: string;
  relevance_score: number;
  matched_signals: string[];
  matched_pages: number[];
  expiry_date: string | null;
  expiry_date_source: string;
  expiry_warning: string | null;
  notice: string;
}

export interface RequirementEvidenceLink {
  id: string;
  requirement_id: string;
  company_document_id: string | null;
  document_filename: string | null;
  document_type: string | null;
  document_status: string | null;
  expiry_date: string | null;
  expiry_date_source: string | null;
  link_source: string;
  review_status: string;
  rationale: string | null;
  reviewed_by: string | null;
  reviewed_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface ComplianceAssessmentPayload {
  status: ComplianceStatus;
  explanation?: string | null;
  reviewer_notes?: string | null;
  gap_reason?: string | null;
  verification_reason?: string | null;
}

export interface ComplianceResult {
  id: string;
  requirement_id: string;
  status: ComplianceStatus;
  explanation: string | null;
  reviewer_notes: string | null;
  gap_reason: string | null;
  verification_reason: string | null;
  reviewer_id: string | null;
  reviewed_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface ComplianceAuditEntry {
  id: string;
  tender_id: string;
  requirement_id: string;
  previous_status: string | null;
  new_status: string;
  reviewer_id: string | null;
  reason_or_note: string | null;
  evidence_change_summary: string | null;
  created_at: string;
}

export interface TenderComplianceOverviewItem {
  requirement_id: string;
  category: string;
  requirement_text: string;
  mandatory: string;
  page_no: number | null;
  source_quote: string | null;
  review_status: string;
  evidence_count: number;
  compliance_status: ComplianceStatus | null;
  reviewer_notes: string | null;
  reviewed_at: string | null;
}

export interface TenderComplianceOverview {
  tender_id: string;
  total_requirements: number;
  matched_count: number;
  gap_identified_count: number;
  needs_verification_count: number;
  not_assessed_count: number;
  workflow_completeness_pct: number;
  advisory_disclaimer: string;
  items: TenderComplianceOverviewItem[];
}
