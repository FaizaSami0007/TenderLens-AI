import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { TenderDocumentsPanel } from "@/features/tenders/TenderDocumentsPanel";
import type { DocumentPage, TenderDocument } from "@/types/api";

const DOC_1: TenderDocument = {
  id: "d1",
  tender_id: "t1",
  filename: "NVMSA_IT_2026_047.pdf",
  mime_type: "application/pdf",
  file_size_bytes: 51200,
  checksum_sha256: "abc123",
  page_count: 2,
  ocr_used: false,
  ocr_status: "ocr_required",
  processing_status: "completed_with_warnings",
  extracted_page_count: 1,
  ocr_required_page_count: 1,
  extraction_error_code: null,
  extraction_error_message: null,
  extracted_at: "2026-12-28T10:00:00Z",
  uploaded_by: "u1",
  uploaded_at: "2026-12-28T10:00:00Z",
};

const PAGES: DocumentPage[] = [
  {
    id: "p1",
    page_no: 1,
    raw_text: "Section 1: Project Scope and Eligibility.",
    char_count: 41,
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
];

describe("TenderDocumentsPanel", () => {
  it("renders empty states when no documents exist and none are selected", () => {
    render(
      <TenderDocumentsPanel
        documents={[]}
        canMutate
        isArchived={false}
        activeDoc={null}
        pages={[]}
        pagesLoading={false}
        pagesError={null}
        onSelectDocument={vi.fn()}
        onUploadDocument={vi.fn()}
        onReprocessDocument={vi.fn()}
        onDeleteDocument={vi.fn()}
      />
    );

    expect(screen.getByText(/drag and drop your tender pdf here/i)).toBeInTheDocument();
    expect(screen.getByText(/no tender pdfs uploaded yet/i)).toBeInTheDocument();
    expect(screen.getByText(/select a document to inspect/i)).toBeInTheDocument();
  });

  it("validates non-PDF, oversized (>20 MB), and duplicate uploads", async () => {
    const user = userEvent.setup({ applyAccept: false });
    const onUpload = vi.fn();

    render(
      <TenderDocumentsPanel
        documents={[DOC_1]}
        canMutate
        isArchived={false}
        activeDoc={null}
        pages={[]}
        pagesLoading={false}
        pagesError={null}
        onSelectDocument={vi.fn()}
        onUploadDocument={onUpload}
        onReprocessDocument={vi.fn()}
        onDeleteDocument={vi.fn()}
      />
    );

    const input = screen.getByLabelText(/upload tender pdf/i);

    await user.upload(input, new File(["hi"], "notes.txt", { type: "text/plain" }));
    expect(screen.getByRole("alert")).toHaveTextContent(/only \.pdf files/i);

    const huge = new File(["%PDF"], "huge.pdf", { type: "application/pdf" });
    Object.defineProperty(huge, "size", { value: 21 * 1024 * 1024 });
    await user.upload(input, huge);
    expect(screen.getByRole("alert")).toHaveTextContent(/20 mb upload limit/i);

    const dup = new File(["%PDF"], "NVMSA_IT_2026_047.pdf", { type: "application/pdf" });
    Object.defineProperty(dup, "size", { value: 51200 });
    await user.upload(input, dup);
    expect(screen.getByRole("alert")).toHaveTextContent(/already be uploaded/i);

    expect(onUpload).not.toHaveBeenCalled();
  });

  it("supports page selection, single/all page view toggle, reprocess, and confirmed delete", async () => {
    const user = userEvent.setup();
    const onReprocess = vi.fn().mockResolvedValue(undefined);
    const onDelete = vi.fn().mockResolvedValue(undefined);

    render(
      <TenderDocumentsPanel
        documents={[DOC_1]}
        canMutate
        isArchived={false}
        activeDoc={DOC_1}
        pages={PAGES}
        pagesLoading={false}
        pagesError={null}
        onSelectDocument={vi.fn()}
        onUploadDocument={vi.fn()}
        onReprocessDocument={onReprocess}
        onDeleteDocument={onDelete}
      />
    );

    // Single page view shows Page 1 extracted text & OCR banner
    expect(screen.getByText(/section 1: project scope/i)).toBeInTheDocument();
    expect(screen.getByText(/scanned \/ ocr-required pages detected/i)).toBeInTheDocument();

    // Selecting Page 2 switches inspector content
    await user.click(screen.getByRole("option", { name: /page 2/i }));
    expect(
      screen.getByText(/no usable digital text was extracted from this page/i)
    ).toBeInTheDocument();

    // Switching to All Pages shows both pages simultaneously
    await user.click(screen.getByRole("button", { name: /all pages/i }));
    expect(screen.getByText(/section 1: project scope/i)).toBeInTheDocument();
    expect(screen.getByText(/ocr required\)/i)).toBeInTheDocument();

    // Reprocess button works
    await user.click(screen.getByRole("button", { name: /reprocess NVMSA_IT_2026_047\.pdf/i }));
    await waitFor(() => expect(onReprocess).toHaveBeenCalledWith(DOC_1));

    // Delete requires explicit confirmation dialog
    await user.click(screen.getByRole("button", { name: /delete NVMSA_IT_2026_047\.pdf/i }));
    const dialog = screen.getByRole("dialog", { name: /delete document\?/i });
    expect(dialog).toHaveTextContent("NVMSA_IT_2026_047.pdf");
    await user.click(screen.getByRole("button", { name: /cancel/i }));
    expect(onDelete).not.toHaveBeenCalled();

    await user.click(screen.getByRole("button", { name: /delete NVMSA_IT_2026_047\.pdf/i }));
    await user.click(screen.getByRole("button", { name: /^delete document$/i }));
    await waitFor(() => expect(onDelete).toHaveBeenCalledWith(DOC_1));
  });

  it("hides mutating controls for Reviewer role", () => {
    render(
      <TenderDocumentsPanel
        documents={[DOC_1]}
        canMutate={false}
        isArchived={false}
        activeDoc={DOC_1}
        pages={PAGES}
        pagesLoading={false}
        pagesError={null}
        onSelectDocument={vi.fn()}
        onUploadDocument={vi.fn()}
        onReprocessDocument={vi.fn()}
        onDeleteDocument={vi.fn()}
      />
    );

    expect(screen.getByText(/signed in as a reviewer/i)).toBeInTheDocument();
    expect(screen.queryByText(/drag and drop your tender pdf here/i)).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /reprocess/i })).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /delete/i })).not.toBeInTheDocument();
  });
});
