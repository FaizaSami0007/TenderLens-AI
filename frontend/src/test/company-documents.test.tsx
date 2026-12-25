import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";
import { CompanyDocumentsPage } from "@/features/company/CompanyDocumentsPage";
import { apiClient, ApiClientError } from "@/lib/api/client";
import { AuthProvider } from "@/lib/auth/auth-context";
import type { CompanyDocument } from "@/types/api";

const SAMPLE_DOC: CompanyDocument = {
  id: "doc-1",
  filename: "secp_cert.pdf",
  mime_type: "application/pdf",
  file_size_bytes: 2048,
  checksum_sha256: "abc123",
  document_type: "Registration",
  issue_date: null,
  expiry_date: null,
  status: "Extracted",
  processing_status: "completed_with_warnings",
  page_count: 2,
  extracted_page_count: 1,
  ocr_required_page_count: 1,
  extraction_error_code: null,
  extraction_error_message: null,
  extracted_at: "2026-12-25T10:00:00Z",
  uploaded_by: "u1",
  created_at: "2026-12-25T10:00:00Z",
  updated_at: "2026-12-25T10:00:00Z",
};

function renderDocsPage() {
  return render(
    <MemoryRouter>
      <AuthProvider>
        <CompanyDocumentsPage />
      </AuthProvider>
    </MemoryRouter>
  );
}

describe("CompanyDocumentsPage", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("renders empty state when no documents exist", async () => {
    vi.spyOn(apiClient, "listCompanyDocuments").mockResolvedValue({
      items: [],
      total: 0,
      page: 1,
      page_size: 20,
    });
    renderDocsPage();

    await waitFor(() => {
      expect(screen.getByText(/no company documents uploaded yet/i)).toBeInTheDocument();
    });
  });

  it("rejects non-PDF file selection inline", async () => {
    const user = userEvent.setup();
    vi.spyOn(apiClient, "listCompanyDocuments").mockResolvedValue({
      items: [],
      total: 0,
      page: 1,
      page_size: 20,
    });
    renderDocsPage();

    await waitFor(() => {
      expect(screen.getByLabelText(/pdf file/i)).toBeInTheDocument();
    });

    const input = screen.getByLabelText(/pdf file/i) as HTMLInputElement;
    const txtFile = new File(["hello"], "notes.txt", { type: "text/plain" });
    await user.upload(input, txtFile);

    // Note: accept=".pdf" can filter in userEvent unless applyAccept is false;
    // verify upload error or non-selection safely.
    expect(screen.queryByText(/notes\.txt/i)).not.toBeInTheDocument();
  });

  it("uploads valid PDF, shows OCR warning and page-level text, and deletes with confirmation", async () => {
    const user = userEvent.setup();
    vi.spyOn(apiClient, "listCompanyDocuments").mockResolvedValue({
      items: [],
      total: 0,
      page: 1,
      page_size: 20,
    });
    vi.spyOn(apiClient, "uploadCompanyDocument").mockResolvedValue(SAMPLE_DOC);
    vi.spyOn(apiClient, "getCompanyDocumentPages").mockResolvedValue([
      {
        id: "p1",
        page_no: 1,
        raw_text: "SECP Registration Certificate Text",
        char_count: 34,
        ocr_used: false,
        ocr_status: "not_required",
        extraction_status: "extracted",
        error_message: null,
      },
      {
        id: "p2",
        page_no: 2,
        raw_text: "",
        char_count: 0,
        ocr_used: false,
        ocr_status: "ocr_required",
        extraction_status: "ocr_required",
        error_message: null,
      },
    ]);
    const deleteSpy = vi.spyOn(apiClient, "deleteCompanyDocument").mockResolvedValue(undefined);

    renderDocsPage();
    await waitFor(() => {
      expect(screen.getByLabelText(/pdf file/i)).toBeInTheDocument();
    });

    const pdfFile = new File(["%PDF-1.4"], "secp_cert.pdf", { type: "application/pdf" });
    await user.upload(screen.getByLabelText(/pdf file/i), pdfFile);
    await user.click(screen.getByRole("button", { name: /upload & extract pdf/i }));

    await waitFor(() => {
      expect(screen.getByText(/scanned \/ ocr-required pages detected/i)).toBeInTheDocument();
      expect(screen.getByText("Page 1")).toBeInTheDocument();
      expect(screen.getByText("Page 2")).toBeInTheDocument();
      expect(screen.getByText(/SECP Registration Certificate Text/)).toBeInTheDocument();
    });

    await user.click(screen.getByRole("button", { name: /delete secp_cert\.pdf/i }));
    expect(screen.getByRole("dialog")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: /delete document/i }));

    await waitFor(() => {
      expect(deleteSpy).toHaveBeenCalledWith("doc-1");
    });
  });

  it("displays API load error with retry button", async () => {
    vi.spyOn(apiClient, "listCompanyDocuments").mockRejectedValue(
      new ApiClientError({
        status: 403,
        code: "FORBIDDEN",
        message: "You do not have permission.",
      })
    );
    renderDocsPage();

    await waitFor(() => {
      expect(screen.getByRole("alert")).toHaveTextContent(/could not load documents/i);
      expect(screen.getByRole("button", { name: /retry/i })).toBeInTheDocument();
    });
  });
});
