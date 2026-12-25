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
