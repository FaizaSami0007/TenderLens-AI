import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";
import { TenderDetailPage } from "@/features/tenders/TenderDetailPage";
import { TenderLibraryPage } from "@/features/tenders/TenderLibraryPage";
import { apiClient, ApiClientError } from "@/lib/api/client";
import { AuthProvider } from "@/lib/auth/auth-context";
import type { Tender, TenderRequirement } from "@/types/api";

const SAMPLE_TENDER: Tender = {
  id: "t1",
  title: "KPITB Cloud RFP",
  reference_no: "KP-2026-01",
  authority: "KPPRA",
  jurisdiction: "Khyber Pakhtunkhwa",
  category: null,
  description: "Cloud migration",
  publication_date: null,
  submission_deadline: null,
  currency: null,
  estimated_value: null,
  status: "Draft",
  is_archived: false,
  created_by: "u1",
  created_at: "2026-12-25T10:00:00Z",
  updated_at: "2026-12-25T10:00:00Z",
};

const SAMPLE_REQ: TenderRequirement = {
  id: "r1",
  tender_id: "t1",
  source_document_id: "d1",
  category: "eligibility",
  requirement_text: "Valid SECP registration required.",
  mandatory: "true",
  page_no: 2,
  source_pages: [2],
  section_ref: "Sec 2.1",
  source_quote: "Valid SECP registration",
  confidence: "0.91",
  extraction_status: "extracted",
  validation_status: "validated",
  review_status: "Pending Review",
  reviewer_notes: null,
  reviewed_by: null,
  reviewed_at: null,
  created_at: "2026-12-25T10:00:00Z",
};

describe("Tender Workspace & Analysis UI", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("renders TenderLibrary empty state and creates a tender", async () => {
    const user = userEvent.setup();
    vi.spyOn(apiClient, "listTenders").mockResolvedValue({
      items: [],
      total: 0,
      page: 1,
      page_size: 20,
    });
    const createSpy = vi.spyOn(apiClient, "createTender").mockResolvedValue(SAMPLE_TENDER);

    render(
      <MemoryRouter>
        <AuthProvider>
          <TenderLibraryPage />
        </AuthProvider>
      </MemoryRouter>
    );

    await waitFor(() => {
      expect(screen.getByText(/no tender workspaces found/i)).toBeInTheDocument();
    });

    await user.click(screen.getByRole("button", { name: /new tender/i }));
    await user.type(screen.getByLabelText(/tender title/i), "KPITB Cloud RFP");
    await user.type(screen.getByLabelText(/procuring authority/i), "KPPRA");
    await user.type(screen.getByLabelText(/jurisdiction/i), "Khyber Pakhtunkhwa");
    await user.click(screen.getByRole("button", { name: /create tender/i }));

    await waitFor(() => {
      expect(createSpy).toHaveBeenCalledTimes(1);
      expect(screen.getByText("KPITB Cloud RFP")).toBeInTheDocument();
    });
  });

  it("renders TenderDetail tabs, analysis error notice, and requirement review", async () => {
    const user = userEvent.setup();
    vi.spyOn(apiClient, "getTender").mockResolvedValue(SAMPLE_TENDER);
    vi.spyOn(apiClient, "listTenderDocuments").mockResolvedValue({
      items: [
        {
          id: "d1",
          tender_id: "t1",
          filename: "rfp.pdf",
          mime_type: "application/pdf",
          file_size_bytes: 1024,
          checksum_sha256: "abc",
          page_count: 2,
          ocr_used: false,
          ocr_status: "ocr_required",
          processing_status: "completed_with_warnings",
          extracted_page_count: 1,
          ocr_required_page_count: 1,
          extraction_error_code: null,
          extraction_error_message: null,
          extracted_at: null,
          uploaded_by: "u1",
          uploaded_at: "2026-12-25T10:00:00Z",
        },
      ],
      total: 1,
      page: 1,
      page_size: 20,
    });
    vi.spyOn(apiClient, "listTenderRequirements").mockResolvedValue({
      items: [SAMPLE_REQ],
      total: 1,
      page: 1,
      page_size: 50,
    });
    vi.spyOn(apiClient, "getAnalysisHistory").mockResolvedValue([]);
    vi.spyOn(apiClient, "startTenderAnalysis").mockRejectedValue(
      new ApiClientError({
        status: 503,
        code: "AI_PROVIDER_NOT_APPROVED",
        message: "Live AI extraction is paused: ADR-007 requires approval.",
      })
    );
    const revSpy = vi.spyOn(apiClient, "reviewTenderRequirement").mockResolvedValue({
      ...SAMPLE_REQ,
      review_status: "Confirmed",
    });

    render(
      <MemoryRouter initialEntries={["/tenders/t1"]}>
        <AuthProvider>
          <Routes>
            <Route path="/tenders/:tenderId" element={<TenderDetailPage />} />
          </Routes>
        </AuthProvider>
      </MemoryRouter>
    );

    await waitFor(() => {
      expect(screen.getByText("KPITB Cloud RFP")).toBeInTheDocument();
    });

    await user.click(screen.getByRole("tab", { name: /documents/i }));
    expect(screen.getByText(/1 OCR Required/i)).toBeInTheDocument();

    await user.click(screen.getByRole("tab", { name: /analysis/i }));
    await user.click(screen.getByRole("button", { name: /start analysis/i }));
    await waitFor(() => {
      expect(screen.getByRole("alert")).toHaveTextContent(/ADR-007/i);
    });

    await user.click(screen.getByRole("tab", { name: /requirements/i }));
    expect(screen.getByText("Page 2")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: /confirm/i }));
    await waitFor(() => {
      expect(revSpy).toHaveBeenCalledWith("r1", { review_status: "Confirmed" });
    });
  });
});
