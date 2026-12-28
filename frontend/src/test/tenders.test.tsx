import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";
import { TenderDetailPage } from "@/features/tenders/TenderDetailPage";
import { TenderLibraryPage } from "@/features/tenders/TenderLibraryPage";
import { TenderUploadPage } from "@/features/tenders/TenderUploadPage";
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
      expect(screen.getByRole("heading", { name: "KPITB Cloud RFP" })).toBeInTheDocument();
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

  it("validates invalid/oversized PDFs, clears stale errors, and distinguishes server errors on TenderUploadPage", async () => {
    const user = userEvent.setup({ applyAccept: false });
    vi.spyOn(apiClient, "listTenders").mockResolvedValue({
      items: [SAMPLE_TENDER],
      total: 1,
      page: 1,
      page_size: 20,
    });
    const uploadSpy = vi
      .spyOn(apiClient, "uploadTenderDocument")
      .mockRejectedValueOnce(
        new ApiClientError({
          status: 500,
          code: "INTERNAL_SERVER_ERROR",
          message: "The server encountered an error. Please try again shortly.",
          requestId: "req-xyz-500",
        })
      )
      .mockResolvedValueOnce({
        id: "doc-1",
        tender_id: "t1",
        filename: "sample.pdf",
        mime_type: "application/pdf",
        file_size_bytes: 50259,
        checksum_sha256: "deadbeef",
        page_count: 10,
        ocr_used: false,
        ocr_status: "not_required",
        processing_status: "completed",
        extracted_page_count: 10,
        ocr_required_page_count: 0,
        extraction_error_code: null,
        extraction_error_message: null,
        extracted_at: "2026-12-28T09:00:00Z",
        uploaded_by: "u1",
        uploaded_at: "2026-12-28T09:00:00Z",
      });

    render(
      <MemoryRouter initialEntries={["/tenders/upload"]}>
        <AuthProvider>
          <Routes>
            <Route path="/tenders/upload" element={<TenderUploadPage />} />
            <Route path="/tenders/:tenderId" element={<div>Tender Detail Target</div>} />
          </Routes>
        </AuthProvider>
      </MemoryRouter>
    );

    const fileInput = await screen.findByLabelText(/tender pdf/i);
    await waitFor(() => {
      expect(screen.getByDisplayValue(/KPITB Cloud RFP/i)).toBeInTheDocument();
    });

    // 1. Non-PDF file rejected client-side
    const txtFile = new File(["hello"], "notes.txt", { type: "text/plain" });
    await user.upload(fileInput, txtFile);
    expect(screen.getByRole("alert")).toHaveTextContent(/only \.pdf files/i);
    expect(uploadSpy).not.toHaveBeenCalled();

    // 2. Oversized (> 20 MB) PDF rejected client-side
    const oversizedPdf = new File(["%PDF-1.4"], "huge.pdf", { type: "application/pdf" });
    Object.defineProperty(oversizedPdf, "size", { value: 21 * 1024 * 1024 });
    await user.upload(fileInput, oversizedPdf);
    expect(screen.getByRole("alert")).toHaveTextContent(/exceeds the 20 mb upload limit/i);
    expect(uploadSpy).not.toHaveBeenCalled();

    // 3. Valid PDF clears stale error and shows filename + size
    const validPdf = new File(["%PDF-1.4\nhello"], "sample.pdf", { type: "application/pdf" });
    await user.upload(fileInput, validPdf);
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
    expect(screen.getByText(/selected: sample\.pdf/i)).toBeInTheDocument();

    // 4. First submit hits 500 -> shows safe server error with requestId reference
    await user.click(screen.getByRole("button", { name: /upload tender pdf/i }));
    await waitFor(() => {
      expect(screen.getByRole("alert")).toHaveTextContent(/req-xyz-500/i);
    });

    // 5. Retry succeeds and navigates to /tenders/t1
    await user.click(screen.getByRole("button", { name: /upload tender pdf/i }));
    await waitFor(() => {
      expect(screen.getByText("Tender Detail Target")).toBeInTheDocument();
    });
  });

  it("supports pagination, page navigation, and filter reset in TenderLibraryPage (DEF-TL-001)", async () => {
    const user = userEvent.setup();
    const page1Items: Tender[] = Array.from({ length: 20 }, (_, i) => ({
      ...SAMPLE_TENDER,
      id: `p1-${i}`,
      title: `Tender Item ${i + 1}`,
      reference_no: `REF-${i + 1}`,
    }));
    const page2Items: Tender[] = Array.from({ length: 5 }, (_, i) => ({
      ...SAMPLE_TENDER,
      id: `p2-${i}`,
      title: `Tender Item ${21 + i}`,
      reference_no: `REF-${21 + i}`,
    }));

    const listSpy = vi
      .spyOn(apiClient, "listTenders")
      .mockImplementation(async (params) => {
        if (params?.status === "Completed") {
          return { items: [], total: 0, page: params.page ?? 1, page_size: 20 };
        }
        if (params?.page === 2) {
          return { items: page2Items, total: 25, page: 2, page_size: 20 };
        }
        return { items: page1Items, total: 25, page: 1, page_size: 20 };
      });

    render(
      <MemoryRouter>
        <AuthProvider>
          <TenderLibraryPage />
        </AuthProvider>
      </MemoryRouter>
    );

    await waitFor(() => {
      expect(screen.getByText("Tender Item 1")).toBeInTheDocument();
    });

    expect(screen.getByText(/Page 1 of 2/i)).toBeInTheDocument();
    expect(screen.getByText(/Showing/i)).toHaveTextContent("Showing 1–20 of 25 tenders");
    expect(screen.getByRole("button", { name: /previous/i })).toBeDisabled();
    expect(screen.getByRole("button", { name: /next/i })).toBeEnabled();

    await user.click(screen.getByRole("button", { name: /next/i }));

    await waitFor(() => {
      expect(screen.getByText("Tender Item 21")).toBeInTheDocument();
    });
    expect(listSpy).toHaveBeenLastCalledWith(
      expect.objectContaining({ page: 2, page_size: 20 })
    );
    expect(screen.getByText(/Page 2 of 2/i)).toBeInTheDocument();
    expect(screen.getByText(/Showing/i)).toHaveTextContent("Showing 21–25 of 25 tenders");
    expect(screen.getByRole("button", { name: /next/i })).toBeDisabled();

    // Changing status filter resets back to page 1 and shows filter-aware empty state
    await user.selectOptions(screen.getByLabelText(/filter by status/i), "Completed");
    await waitFor(() => {
      expect(listSpy).toHaveBeenLastCalledWith(
        expect.objectContaining({ status: "Completed", page: 1, page_size: 20 })
      );
      expect(
        screen.getByText(/try adjusting your search query, status filter/i)
      ).toBeInTheDocument();
    });
  });

  it("requires explicit confirmation dialog before deleting a draft tender (DEF-TL-002)", async () => {
    const user = userEvent.setup();
    const listSpy = vi
      .spyOn(apiClient, "listTenders")
      .mockResolvedValueOnce({
        items: [SAMPLE_TENDER],
        total: 1,
        page: 1,
        page_size: 20,
      })
      .mockResolvedValueOnce({
        items: [],
        total: 0,
        page: 1,
        page_size: 20,
      });
    const deleteSpy = vi.spyOn(apiClient, "deleteTender").mockResolvedValue(undefined);

    render(
      <MemoryRouter>
        <AuthProvider>
          <TenderLibraryPage />
        </AuthProvider>
      </MemoryRouter>
    );

    await waitFor(() => {
      expect(screen.getByText("KPITB Cloud RFP")).toBeInTheDocument();
    });

    // Click trash icon -> opens confirmation dialog without deleting
    await user.click(screen.getByRole("button", { name: /delete KPITB Cloud RFP/i }));
    const dialog = screen.getByRole("dialog", { name: /delete tender\?/i });
    expect(dialog).toBeInTheDocument();
    expect(dialog).toHaveTextContent("KPITB Cloud RFP");
    expect(dialog).toHaveTextContent("KP-2026-01");
    expect(deleteSpy).not.toHaveBeenCalled();

    // Cancel closes dialog without calling API
    await user.click(screen.getByRole("button", { name: /cancel/i }));
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
    expect(deleteSpy).not.toHaveBeenCalled();

    // Re-open and confirm deletion
    await user.click(screen.getByRole("button", { name: /delete KPITB Cloud RFP/i }));
    await user.click(screen.getByRole("button", { name: /^delete tender$/i }));

    await waitFor(() => {
      expect(deleteSpy).toHaveBeenCalledWith("t1");
      expect(listSpy).toHaveBeenCalledTimes(2);
      expect(screen.getByText(/no tender workspaces found/i)).toBeInTheDocument();
    });
  });

  it("exposes all backend-supported statuses and debounces search (DEF-TL-003)", async () => {
    const user = userEvent.setup();
    const listSpy = vi.spyOn(apiClient, "listTenders").mockResolvedValue({
      items: [SAMPLE_TENDER],
      total: 1,
      page: 1,
      page_size: 20,
    });

    render(
      <MemoryRouter>
        <AuthProvider>
          <TenderLibraryPage />
        </AuthProvider>
      </MemoryRouter>
    );

    await waitFor(() => {
      expect(listSpy).toHaveBeenCalledTimes(1);
    });

    // Verify exact 9 backend statuses (plus default "All statuses")
    const statusSelect = screen.getByLabelText(/filter by status/i);
    const optionValues = Array.from(statusSelect.querySelectorAll("option")).map(
      (o) => o.value
    );
    expect(optionValues).toEqual([
      "",
      "Draft",
      "Uploaded",
      "Queued",
      "Extracting",
      "Analyzing",
      "Validating",
      "Completed",
      "Failed",
      "Archived",
    ]);

    // Selecting Archived automatically sets include_archived: true
    await user.selectOptions(statusSelect, "Archived");
    await waitFor(() => {
      expect(listSpy).toHaveBeenLastCalledWith(
        expect.objectContaining({
          status: "Archived",
          include_archived: true,
          page: 1,
        })
      );
    });

    // Reset status and type into search -> debounced to single call with final query
    await user.selectOptions(statusSelect, "");
    await waitFor(() => {
      expect(listSpy).toHaveBeenLastCalledWith(
        expect.objectContaining({ status: undefined, page: 1 })
      );
    });
    const callsBeforeSearch = listSpy.mock.calls.length;

    await user.type(screen.getByLabelText(/search tenders/i), "KPITB");

    await waitFor(
      () => {
        expect(listSpy).toHaveBeenLastCalledWith(
          expect.objectContaining({ q: "KPITB", page: 1, page_size: 20 })
        );
      },
      { timeout: 1500 }
    );
    // Debounce should avoid firing one request per character
    expect(listSpy.mock.calls.length - callsBeforeSearch).toBeLessThanOrEqual(2);
  });
});
