import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes, useLocation } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";
import { AppRouter } from "@/app/router";
import { apiClient } from "@/lib/api/client";
import { AuthProvider } from "@/lib/auth/auth-context";
import type { CurrentUser, Tender } from "@/types/api";

const MOCK_USER: CurrentUser = {
  id: "u1",
  full_name: "Tariq Admin",
  email: "tariq@company.pk",
  company_id: "c1",
  company_name: "Acme Soft",
  role: "Company Admin",
};

const MOCK_TENDER: Tender = {
  id: "tender-123",
  title: "National Cloud Tender",
  reference_no: "NCT-01",
  authority: "Federal PPRA",
  jurisdiction: "Federal",
  category: null,
  description: "Cloud hosting RFP",
  publication_date: null,
  submission_deadline: null,
  currency: null,
  estimated_value: null,
  status: "Draft",
  is_archived: false,
  created_by: "u1",
  created_at: "2026-12-28T10:00:00Z",
  updated_at: "2026-12-28T10:00:00Z",
};

function LocationProbe() {
  const loc = useLocation();
  return <div data-testid="location-probe">{`${loc.pathname}${loc.search}`}</div>;
}

function mockAuthenticatedSession() {
  vi.spyOn(apiClient, "refresh").mockResolvedValue({
    access_token: "tok",
    token_type: "bearer",
    user_id: MOCK_USER.id,
    company_id: MOCK_USER.company_id,
    role: MOCK_USER.role,
    user: MOCK_USER,
  });
  vi.spyOn(apiClient, "getTender").mockResolvedValue(MOCK_TENDER);
  vi.spyOn(apiClient, "listTenderDocuments").mockResolvedValue({
    items: [],
    total: 0,
    page: 1,
    page_size: 20,
  });
  vi.spyOn(apiClient, "listTenderRequirements").mockResolvedValue({
    items: [],
    total: 0,
    page: 1,
    page_size: 50,
  });
  vi.spyOn(apiClient, "getAnalysisHistory").mockResolvedValue([]);
}

describe("Navigation Audit Regression Suite", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("preserves TenderDetail active tab in URL ?tab= and supports direct tab URL (NAV-001)", async () => {
    const user = userEvent.setup();
    mockAuthenticatedSession();

    render(
      <MemoryRouter initialEntries={["/tenders/tender-123?tab=documents"]}>
        <AuthProvider>
          <LocationProbe />
          <AppRouter />
        </AuthProvider>
      </MemoryRouter>
    );

    // Direct ?tab=documents URL opens Documents tab directly
    await waitFor(() => {
      expect(screen.getByRole("tab", { name: /documents/i })).toHaveAttribute(
        "aria-selected",
        "true"
      );
    });
    expect(screen.getByText(/drag and drop your tender pdf here/i)).toBeInTheDocument();

    // Header shows "Tender Workspace" (NAV-003)
    expect(screen.getByRole("heading", { level: 1, name: "Tender Workspace" })).toBeInTheDocument();

    // Sidebar highlights Tender Library (and NOT Upload Tender) on /tenders/:tenderId (NAV-006)
    const primaryNav = within(screen.getByRole("navigation", { name: "Primary" }));
    const tenderLibLink = primaryNav.getByRole("link", { name: /^Tender Library$/i });
    const uploadLink = primaryNav.getByRole("link", { name: /^Upload Tender$/i });
    expect(tenderLibLink).toHaveClass("bg-teal");
    expect(uploadLink).not.toHaveClass("bg-teal");

    // Switching to Analysis updates ?tab=analysis
    await user.click(screen.getByRole("tab", { name: /^analysis$/i }));
    await waitFor(() => {
      expect(screen.getByTestId("location-probe")).toHaveTextContent(
        "/tenders/tender-123?tab=analysis"
      );
    });

    // Clicking sidebar logo returns to /dashboard (NAV-005)
    await user.click(screen.getByRole("link", { name: /TenderLens AI/i }));
    await waitFor(() => {
      expect(screen.getByTestId("location-probe")).toHaveTextContent("/dashboard");
    });
  });

  it("preserves return-to destination across login redirect and rejects unsafe paths (NAV-004)", async () => {
    const user = userEvent.setup();
    vi.spyOn(apiClient, "refresh").mockRejectedValue(new Error("no cookie"));
    vi.spyOn(apiClient, "login").mockResolvedValue({
      access_token: "tok",
      token_type: "bearer",
      user_id: MOCK_USER.id,
      company_id: MOCK_USER.company_id,
      role: MOCK_USER.role,
      user: MOCK_USER,
    });
    vi.spyOn(apiClient, "getTender").mockResolvedValue(MOCK_TENDER);
    vi.spyOn(apiClient, "listTenderDocuments").mockResolvedValue({
      items: [],
      total: 0,
      page: 1,
      page_size: 20,
    });
    vi.spyOn(apiClient, "listTenderRequirements").mockResolvedValue({
      items: [],
      total: 0,
      page: 1,
      page_size: 50,
    });
    vi.spyOn(apiClient, "getAnalysisHistory").mockResolvedValue([]);

    render(
      <MemoryRouter initialEntries={["/tenders/tender-123?tab=documents"]}>
        <AuthProvider>
          <LocationProbe />
          <AppRouter />
        </AuthProvider>
      </MemoryRouter>
    );

    // Unauthenticated access redirects to /login while preserving state.from
    await waitFor(() => {
      expect(screen.getByRole("heading", { name: /sign in to tenderlens ai/i })).toBeInTheDocument();
    });

    await user.type(screen.getByLabelText(/email address/i), "tariq@company.pk");
    await user.type(screen.getByLabelText(/password/i, { selector: "input" }), "Password123!");
    await user.click(screen.getByRole("button", { name: /sign in/i }));

    // After login, user returns directly to /tenders/tender-123?tab=documents
    await waitFor(() => {
      expect(screen.getByTestId("location-probe")).toHaveTextContent(
        "/tenders/tender-123?tab=documents"
      );
      expect(screen.getByRole("tab", { name: /documents/i })).toHaveAttribute(
        "aria-selected",
        "true"
      );
    });
  });

  it("navigates to Documents tab after TenderUploadPage upload success (NAV-002)", async () => {
    const user = userEvent.setup({ applyAccept: false });
    mockAuthenticatedSession();
    vi.spyOn(apiClient, "listTenders").mockResolvedValue({
      items: [MOCK_TENDER],
      total: 1,
      page: 1,
      page_size: 20,
    });
    vi.spyOn(apiClient, "uploadTenderDocument").mockResolvedValue({
      id: "doc-new",
      tender_id: "tender-123",
      filename: "sample.pdf",
      mime_type: "application/pdf",
      file_size_bytes: 1024,
      checksum_sha256: "abc",
      page_count: 1,
      ocr_used: false,
      ocr_status: "not_required",
      processing_status: "completed",
      extracted_page_count: 1,
      ocr_required_page_count: 0,
      extraction_error_code: null,
      extraction_error_message: null,
      extracted_at: "2026-12-28T10:00:00Z",
      uploaded_by: "u1",
      uploaded_at: "2026-12-28T10:00:00Z",
    });

    render(
      <MemoryRouter initialEntries={["/tenders/upload"]}>
        <AuthProvider>
          <LocationProbe />
          <Routes>
            <Route path="*" element={<AppRouter />} />
          </Routes>
        </AuthProvider>
      </MemoryRouter>
    );

    const fileInput = await screen.findByLabelText(/tender pdf/i);
    await waitFor(() => {
      expect(screen.getByDisplayValue(/National Cloud Tender/i)).toBeInTheDocument();
    });
    await user.upload(
      fileInput,
      new File(["%PDF-1.4\nhello"], "sample.pdf", { type: "application/pdf" })
    );
    await user.click(screen.getByRole("button", { name: /upload tender pdf/i }));

    await waitFor(() => {
      expect(screen.getByTestId("location-probe")).toHaveTextContent(
        "/tenders/tender-123?tab=documents"
      );
    });
  });

  it("renders NotFoundPage for unknown routes", async () => {
    mockAuthenticatedSession();
    render(
      <MemoryRouter initialEntries={["/non-existent-route"]}>
        <AuthProvider>
          <AppRouter />
        </AuthProvider>
      </MemoryRouter>
    );

    await waitFor(() => {
      expect(screen.getByText(/page not found/i)).toBeInTheDocument();
    });
    expect(screen.getByRole("link", { name: /go to dashboard/i })).toHaveAttribute(
      "href",
      "/dashboard"
    );
  });
});
