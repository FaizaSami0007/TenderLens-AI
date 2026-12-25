import type {
  ApiErrorEnvelope,
  CompanyDocument,
  CompanyDocumentListResponse,
  CompanyProfile,
  CompanyProfileUpdatePayload,
  CurrentUser,
  DocumentPage,
  HealthResponse,
  LoginPayload,
  RegisterPayload,
  TokenResponse,
} from "@/types/api";

export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1";

export class ApiClientError extends Error {
  status: number;
  code: string;
  requestId?: string;
  details: Array<{ loc?: Array<string | number>; msg?: string; type?: string }>;

  constructor(params: {
    status: number;
    code: string;
    message: string;
    requestId?: string;
    details?: Array<{ loc?: Array<string | number>; msg?: string; type?: string }>;
  }) {
    super(params.message);
    this.name = "ApiClientError";
    this.status = params.status;
    this.code = params.code;
    this.requestId = params.requestId;
    this.details = params.details ?? [];
  }
}

let inMemoryAccessToken: string | null = null;
let onUnauthorizedCallback: (() => void) | null = null;

export function setAccessToken(token: string | null): void {
  inMemoryAccessToken = token;
}

export function getAccessToken(): string | null {
  return inMemoryAccessToken;
}

export function setUnauthorizedHandler(handler: (() => void) | null): void {
  onUnauthorizedCallback = handler;
}

function mapStatusFallbackMessage(status: number): string {
  switch (status) {
    case 400:
      return "The request could not be processed. Please check your input.";
    case 401:
      return "Your session has expired or credentials are invalid. Please sign in again.";
    case 403:
      return "You do not have permission to access this resource.";
    case 404:
      return "The requested resource was not found.";
    case 409:
      return "This record already exists or conflicts with an existing resource.";
    case 422:
      return "Please check the highlighted form fields and try again.";
    case 429:
      return "Too many requests. Please wait a moment and try again.";
    default:
      return status >= 500
        ? "The server encountered an error. Please try again shortly."
        : "An unexpected request error occurred.";
  }
}

async function request<T>(
  path: string,
  options: RequestInit & { skipAuthHandler?: boolean } = {}
): Promise<T> {
  const { skipAuthHandler = false, headers, ...rest } = options;
  const mergedHeaders = new Headers(headers);
  const isFormData = typeof FormData !== "undefined" && rest.body instanceof FormData;
  if (!mergedHeaders.has("Content-Type") && rest.body && !isFormData) {
    mergedHeaders.set("Content-Type", "application/json");
  }
  if (inMemoryAccessToken) {
    mergedHeaders.set("Authorization", `Bearer ${inMemoryAccessToken}`);
  }

  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...rest,
      headers: mergedHeaders,
      credentials: "include",
    });
  } catch {
    throw new ApiClientError({
      status: 0,
      code: "BACKEND_UNAVAILABLE",
      message: "Unable to reach the TenderLens AI server. Please check your connection.",
    });
  }

  if (!response.ok) {
    let parsed: ApiErrorEnvelope | null = null;
    try {
      parsed = (await response.json()) as ApiErrorEnvelope;
    } catch {
      parsed = null;
    }

    if (response.status === 401 && !skipAuthHandler && onUnauthorizedCallback) {
      onUnauthorizedCallback();
    }

    const errBody = parsed?.error;
    throw new ApiClientError({
      status: response.status,
      code: errBody?.code ?? `HTTP_${response.status}`,
      message:
        response.status >= 500
          ? mapStatusFallbackMessage(response.status)
          : errBody?.message || mapStatusFallbackMessage(response.status),
      requestId: errBody?.request_id,
      details: errBody?.details,
    });
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}

export const apiClient = {
  health: () => request<HealthResponse>("/health", { method: "GET", skipAuthHandler: true }),

  register: (payload: RegisterPayload) =>
    request<TokenResponse>("/auth/register", {
      method: "POST",
      body: JSON.stringify(payload),
      skipAuthHandler: true,
    }),

  login: (payload: LoginPayload) =>
    request<TokenResponse>("/auth/login", {
      method: "POST",
      body: JSON.stringify(payload),
      skipAuthHandler: true,
    }),

  logout: () =>
    request<{ message: string }>("/auth/logout", {
      method: "POST",
      skipAuthHandler: true,
    }),

  me: () => request<CurrentUser>("/auth/me", { method: "GET" }),

  getCompanyProfile: () => request<CompanyProfile>("/company/profile", { method: "GET" }),

  updateCompanyProfile: (payload: CompanyProfileUpdatePayload) =>
    request<CompanyProfile>("/company/profile", {
      method: "PUT",
      body: JSON.stringify(payload),
    }),

  listCompanyDocuments: (page = 1, pageSize = 20) =>
    request<CompanyDocumentListResponse>(
      `/company/documents?page=${page}&page_size=${pageSize}`,
      { method: "GET" }
    ),

  uploadCompanyDocument: (file: File, documentType: string) => {
    const formData = new FormData();
    formData.append("file", file);
    formData.append("document_type", documentType);
    return request<CompanyDocument>("/company/documents", {
      method: "POST",
      body: formData,
    });
  },

  getCompanyDocumentPages: (documentId: string) =>
    request<DocumentPage[]>(`/company/documents/${documentId}/pages`, {
      method: "GET",
    }),

  reprocessCompanyDocument: (documentId: string) =>
    request<CompanyDocument>(`/company/documents/${documentId}/reprocess`, {
      method: "POST",
    }),

  deleteCompanyDocument: (documentId: string) =>
    request<void>(`/company/documents/${documentId}`, {
      method: "DELETE",
    }),
};
