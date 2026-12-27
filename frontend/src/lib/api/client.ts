import type {
  AIAnalysisHistory,
  AnalysisJob,
  ApiErrorEnvelope,
  AskQuestionResponse,
  CandidateEvidence,
  CompanyDocument,
  CompanyDocumentListResponse,
  CompanyDocumentValidityPayload,
  CompanyProfile,
  CompanyProfileUpdatePayload,
  ComplianceAssessmentPayload,
  ComplianceAuditEntry,
  ComplianceResult,
  ConversationDetail,
  CurrentUser,
  DirectUploadInitResponse,
  DocumentPage,
  HealthResponse,
  LoginPayload,
  ProposalComplianceMatrixItem,
  ProposalSection,
  ProposalSectionState,
  ProposalVersion,
  ProposalWorkspace,
  RegisterPayload,
  RegisterResponse,
  RequirementEvidenceLink,
  RequirementReviewPayload,
  Tender,
  TenderComplianceOverview,
  TenderConversation,
  TenderCreatePayload,
  TenderDocument,
  TenderDocumentListResponse,
  TenderListResponse,
  TenderRequirement,
  TenderRequirementListResponse,
  TokenResponse,
} from "@/types/api";
import { resolveApiBaseUrl } from "@/lib/api/env";

export const DIRECT_UPLOAD_THRESHOLD_BYTES = 4 * 1024 * 1024;

export interface DirectUploadOptions {
  onProgress?: (percent: number) => void;
  signal?: AbortSignal;
}

export function uploadFileToPresignedUrl(
  uploadUrl: string,
  file: File,
  requiredHeaders: Record<string, string> = {},
  options?: DirectUploadOptions,
): Promise<void> {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest();
    xhr.open("PUT", uploadUrl, true);
    for (const [k, v] of Object.entries(requiredHeaders)) {
      xhr.setRequestHeader(k, v);
    }
    if (!requiredHeaders["Content-Type"]) {
      xhr.setRequestHeader("Content-Type", file.type || "application/pdf");
    }

    const abortHandler = () => {
      xhr.abort();
      reject(new Error("Upload cancelled."));
    };
    if (options?.signal) {
      if (options.signal.aborted) {
        reject(new Error("Upload cancelled."));
        return;
      }
      options.signal.addEventListener("abort", abortHandler, { once: true });
    }

    xhr.upload.onprogress = (ev) => {
      if (ev.lengthComputable && options?.onProgress) {
        options.onProgress(Math.round((ev.loaded / ev.total) * 100));
      }
    };
    xhr.onload = () => {
      options?.signal?.removeEventListener("abort", abortHandler);
      if (xhr.status >= 200 && xhr.status < 300) {
        options?.onProgress?.(100);
        resolve();
      } else {
        reject(new Error(`Direct object storage upload failed with status ${xhr.status}.`));
      }
    };
    xhr.onerror = () => {
      options?.signal?.removeEventListener("abort", abortHandler);
      reject(new Error("Network error while uploading directly to private storage."));
    };
    xhr.onabort = () => {
      options?.signal?.removeEventListener("abort", abortHandler);
      reject(new Error("Upload cancelled."));
    };
    xhr.send(file);
  });
}

export const API_BASE_URL = resolveApiBaseUrl({
  rawUrl: import.meta.env.VITE_API_BASE_URL,
  isProd: import.meta.env.PROD,
});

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
let refreshInFlight: Promise<TokenResponse> | null = null;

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
    request<RegisterResponse>("/auth/register", {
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

  refresh: () => {
    if (!refreshInFlight) {
      refreshInFlight = request<TokenResponse>("/auth/refresh", {
        method: "POST",
        skipAuthHandler: true,
      }).finally(() => {
        refreshInFlight = null;
      });
    }
    return refreshInFlight;
  },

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

  uploadCompanyDocument: async (
    file: File,
    documentType: string,
    options?: DirectUploadOptions,
  ) => {
    if (file.size <= DIRECT_UPLOAD_THRESHOLD_BYTES) {
      const formData = new FormData();
      formData.append("file", file);
      formData.append("document_type", documentType);
      return request<CompanyDocument>("/company/documents", {
        method: "POST",
        body: formData,
      });
    }
    const init = await request<DirectUploadInitResponse>("/company/documents/upload-url", {
      method: "POST",
      body: JSON.stringify({
        filename: file.name,
        content_type: file.type || "application/pdf",
        file_size_bytes: file.size,
      }),
    });
    await uploadFileToPresignedUrl(init.upload_url, file, init.required_headers, options);
    return request<CompanyDocument>("/company/documents/complete", {
      method: "POST",
      body: JSON.stringify({
        storage_key: init.storage_key,
        filename: file.name,
        content_type: file.type || "application/pdf",
        document_type: documentType,
      }),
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

  listTenders: (params?: {
    q?: string;
    status?: string;
    authority?: string;
    include_archived?: boolean;
    sort_by?: "created_at" | "submission_deadline";
    sort_dir?: "asc" | "desc";
    page?: number;
    page_size?: number;
  }) => {
    const qs = new URLSearchParams();
    if (params?.q) qs.set("q", params.q);
    if (params?.status) qs.set("status", params.status);
    if (params?.authority) qs.set("authority", params.authority);
    if (params?.include_archived) qs.set("include_archived", "true");
    if (params?.sort_by) qs.set("sort_by", params.sort_by);
    if (params?.sort_dir) qs.set("sort_dir", params.sort_dir);
    qs.set("page", String(params?.page ?? 1));
    qs.set("page_size", String(params?.page_size ?? 20));
    return request<TenderListResponse>(`/tenders?${qs.toString()}`, { method: "GET" });
  },

  createTender: (payload: TenderCreatePayload) =>
    request<Tender>("/tenders", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getTender: (tenderId: string) =>
    request<Tender>(`/tenders/${tenderId}`, { method: "GET" }),

  updateTender: (tenderId: string, payload: Partial<TenderCreatePayload>) =>
    request<Tender>(`/tenders/${tenderId}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),

  archiveTender: (tenderId: string) =>
    request<Tender>(`/tenders/${tenderId}/archive`, { method: "POST" }),

  deleteTender: (tenderId: string) =>
    request<void>(`/tenders/${tenderId}`, { method: "DELETE" }),

  listTenderDocuments: (tenderId: string) =>
    request<TenderDocumentListResponse>(`/tenders/${tenderId}/documents`, {
      method: "GET",
    }),

  uploadTenderDocument: async (
    tenderId: string,
    file: File,
    options?: DirectUploadOptions,
  ) => {
    if (file.size <= DIRECT_UPLOAD_THRESHOLD_BYTES) {
      const formData = new FormData();
      formData.append("file", file);
      return request<TenderDocument>(`/tenders/${tenderId}/documents`, {
        method: "POST",
        body: formData,
      });
    }
    const init = await request<DirectUploadInitResponse>(
      `/tenders/${tenderId}/documents/upload-url`,
      {
        method: "POST",
        body: JSON.stringify({
          filename: file.name,
          content_type: file.type || "application/pdf",
          file_size_bytes: file.size,
        }),
      },
    );
    await uploadFileToPresignedUrl(init.upload_url, file, init.required_headers, options);
    return request<TenderDocument>(`/tenders/${tenderId}/documents/complete`, {
      method: "POST",
      body: JSON.stringify({
        storage_key: init.storage_key,
        filename: file.name,
        content_type: file.type || "application/pdf",
      }),
    });
  },

  getTenderDocumentPages: (tenderId: string, documentId: string) =>
    request<DocumentPage[]>(`/tenders/${tenderId}/documents/${documentId}/pages`, {
      method: "GET",
    }),

  reprocessTenderDocument: (tenderId: string, documentId: string) =>
    request<TenderDocument>(
      `/tenders/${tenderId}/documents/${documentId}/reprocess`,
      { method: "POST" }
    ),

  deleteTenderDocument: (tenderId: string, documentId: string) =>
    request<void>(`/tenders/${tenderId}/documents/${documentId}`, {
      method: "DELETE",
    }),

  startTenderAnalysis: (tenderId: string, tenderDocumentId?: string) =>
    request<AnalysisJob>(`/tenders/${tenderId}/analyze`, {
      method: "POST",
      body: JSON.stringify(
        tenderDocumentId ? { tender_document_id: tenderDocumentId } : {}
      ),
    }),

  getAnalysisHistory: (tenderId: string) =>
    request<AIAnalysisHistory[]>(`/tenders/${tenderId}/analysis-history`, {
      method: "GET",
    }),

  listTenderRequirements: (
    tenderId: string,
    params?: { category?: string; review_status?: string }
  ) => {
    const qs = new URLSearchParams();
    if (params?.category) qs.set("category", params.category);
    if (params?.review_status) qs.set("review_status", params.review_status);
    return request<TenderRequirementListResponse>(
      `/tenders/${tenderId}/requirements?${qs.toString()}`,
      { method: "GET" }
    );
  },

  reviewTenderRequirement: (
    requirementId: string,
    payload: RequirementReviewPayload
  ) =>
    request<TenderRequirement>(`/requirements/${requirementId}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),

  updateCompanyDocumentValidity: (
    documentId: string,
    payload: CompanyDocumentValidityPayload
  ) =>
    request<CompanyDocument>(`/company/documents/${documentId}/validity`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),

  getTenderComplianceOverview: (tenderId: string) =>
    request<TenderComplianceOverview>(`/tenders/${tenderId}/compliance`, {
      method: "GET",
    }),

  getRequirementCandidates: (requirementId: string) =>
    request<CandidateEvidence[]>(`/requirements/${requirementId}/candidates`, {
      method: "GET",
    }),

  listRequirementEvidence: (requirementId: string) =>
    request<RequirementEvidenceLink[]>(`/requirements/${requirementId}/evidence`, {
      method: "GET",
    }),

  attachRequirementEvidence: (
    requirementId: string,
    companyDocumentId: string,
    rationale?: string
  ) =>
    request<RequirementEvidenceLink>(`/requirements/${requirementId}/evidence`, {
      method: "POST",
      body: JSON.stringify({
        company_document_id: companyDocumentId,
        rationale: rationale ?? null,
      }),
    }),

  removeRequirementEvidence: (requirementId: string, linkId: string) =>
    request<void>(`/requirements/${requirementId}/evidence/${linkId}`, {
      method: "DELETE",
    }),

  assessRequirementCompliance: (
    requirementId: string,
    payload: ComplianceAssessmentPayload
  ) =>
    request<ComplianceResult>(`/requirements/${requirementId}/compliance`, {
      method: "PUT",
      body: JSON.stringify(payload),
    }),

  getRequirementAuditHistory: (requirementId: string) =>
    request<ComplianceAuditEntry[]>(
      `/requirements/${requirementId}/audit-history`,
      { method: "GET" }
    ),

  listTenderConversations: (tenderId: string) =>
    request<TenderConversation[]>(`/tenders/${tenderId}/conversations`, {
      method: "GET",
    }),

  createTenderConversation: (tenderId: string, title?: string) =>
    request<TenderConversation>(`/tenders/${tenderId}/conversations`, {
      method: "POST",
      body: JSON.stringify({ title: title ?? null }),
    }),

  getConversation: (conversationId: string) =>
    request<ConversationDetail>(`/conversations/${conversationId}`, {
      method: "GET",
    }),

  archiveConversation: (conversationId: string) =>
    request<void>(`/conversations/${conversationId}`, {
      method: "DELETE",
    }),

  askTenderQuestion: (conversationId: string, question: string) =>
    request<AskQuestionResponse>(`/conversations/${conversationId}/messages`, {
      method: "POST",
      body: JSON.stringify({ question }),
    }),

  getProposalWorkspace: (tenderId: string) =>
    request<ProposalWorkspace>(`/tenders/${tenderId}/proposal`, {
      method: "GET",
    }),

  populateProposalTemplates: (tenderId: string, sectionKeys?: string[]) =>
    request<ProposalSection[]>(`/tenders/${tenderId}/proposal/populate`, {
      method: "POST",
      body: JSON.stringify({ section_keys: sectionKeys ?? null }),
    }),

  updateProposalSection: (
    tenderId: string,
    sectionKey: string,
    payload: {
      content?: string;
      state?: ProposalSectionState;
      expected_edit_version?: number;
    }
  ) =>
    request<ProposalSection>(
      `/tenders/${tenderId}/proposal/sections/${sectionKey}`,
      {
        method: "PATCH",
        body: JSON.stringify(payload),
      }
    ),

  getProposalComplianceMatrix: (tenderId: string) =>
    request<ProposalComplianceMatrixItem[]>(
      `/tenders/${tenderId}/proposal/compliance-matrix`,
      { method: "GET" }
    ),

  updateProposalComplianceResponse: (
    tenderId: string,
    requirementId: string,
    payload: { response_text: string; review_state: ProposalSectionState }
  ) =>
    request<unknown>(
      `/tenders/${tenderId}/proposal/compliance-matrix/${requirementId}`,
      {
        method: "PUT",
        body: JSON.stringify(payload),
      }
    ),

  createProposalVersion: (
    tenderId: string,
    payload: { title?: string; version_note?: string }
  ) =>
    request<ProposalVersion>(`/tenders/${tenderId}/proposal/versions`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  restoreProposalVersion: (tenderId: string, versionId: string) =>
    request<ProposalVersion>(
      `/tenders/${tenderId}/proposal/versions/${versionId}/restore`,
      { method: "POST" }
    ),

  exportProposalDocx: async (tenderId: string): Promise<{ blob: Blob; filename: string }> => {
    const token = getAccessToken();
    const res = await fetch(`${API_BASE_URL}/tenders/${tenderId}/proposal/export`, {
      method: "GET",
      credentials: "include",
      headers: token ? { Authorization: `Bearer ${token}` } : {},
    });
    if (!res.ok) {
      throw new ApiClientError({
        status: res.status,
        code: "EXPORT_FAILED",
        message: "Unable to export proposal DOCX.",
      });
    }
    const disp = res.headers.get("Content-Disposition") || "";
    const match = disp.match(/filename="([^"]+)"/);
    return {
      blob: await res.blob(),
      filename: match ? match[1] : "proposal_draft.docx",
    };
  },
};
