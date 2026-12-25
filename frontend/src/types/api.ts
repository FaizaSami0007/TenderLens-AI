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
  status: "Uploaded" | "Extracted" | "Reviewed" | "Verified";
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
