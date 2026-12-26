import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";
import { apiClient, setAccessToken } from "@/lib/api/client";
import { AuthProvider } from "@/lib/auth/auth-context";
import { DashboardPage } from "@/features/dashboard/DashboardPage";
import { BidWorkspaceGuidePage } from "@/features/tenders/BidWorkspaceGuidePage";
import { ModulePlaceholderPage } from "@/features/settings/ModulePlaceholderPage";
import { LoginPage } from "@/features/auth/LoginPage";

async function renderAuthenticated(initialPath: string) {
  vi.spyOn(apiClient, "login").mockResolvedValue({
    access_token: "jwt-123",
    token_type: "bearer",
    user_id: "u1",
    company_id: "c1",
    role: "Company Admin",
  });
  vi.spyOn(apiClient, "me").mockResolvedValue({
    id: "u1",
    full_name: "Demo Admin",
    email: "demo@tech.pk",
    company_id: "c1",
    company_name: "Demo Tech Solutions (Pvt) Ltd",
    role: "Company Admin",
  });

  const user = userEvent.setup();
  render(
    <MemoryRouter initialEntries={["/login"]}>
      <AuthProvider>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/bid-workspace" element={<BidWorkspaceGuidePage />} />
          <Route
            path="/deadlines"
            element={
              <ModulePlaceholderPage
                title="Deadlines"
                phaseLabel="Standalone module planned"
                description="Standalone cross-tender deadline tracking is not yet implemented. You can view and manage submission deadlines per tender in the Tender Library."
                actionTo="/tenders"
                actionLabel="Open Tender Library"
              />
            }
          />
          <Route
            path="/reports"
            element={
              <ModulePlaceholderPage
                title="Reports"
                phaseLabel="Standalone module planned"
                description="Standalone cross-tender reporting is not yet implemented. Per-tender proposal DOCX export is available inside each tender's Proposal tab."
                actionTo="/tenders"
                actionLabel="Open Tender Library"
              />
            }
          />
        </Routes>
      </AuthProvider>
    </MemoryRouter>
  );

  await user.type(screen.getByLabelText(/email address/i), "demo@tech.pk");
  await user.type(screen.getByLabelText(/password/i, { selector: "input" }), "Password123");
  await user.click(screen.getByRole("button", { name: /sign in/i }));
  await waitFor(() => {
    expect(screen.getByText(/welcome back, demo admin/i)).toBeInTheDocument();
  });
  void initialPath;
}

describe("Dashboard & Navigation UX Cleanup", () => {
  afterEach(() => {
    setAccessToken(null);
    vi.restoreAllMocks();
  });

  it("renders real workflow links on Dashboard without stale Phase 6 copy", async () => {
    await renderAuthenticated("/dashboard");

    expect(screen.queryByText(/coming in phase 6/i)).not.toBeInTheDocument();
    expect(
      screen.getAllByText(/demo tech solutions \(pvt\) ltd/i).length
    ).toBeGreaterThanOrEqual(1);

    expect(screen.getByRole("link", { name: /open tender library/i })).toHaveAttribute(
      "href",
      "/tenders"
    );
    expect(
      screen.getAllByRole("link", { name: /upload new tender/i })[0]
    ).toHaveAttribute("href", "/tenders/upload");
    expect(screen.getByRole("link", { name: /company documents/i })).toHaveAttribute(
      "href",
      "/company/documents"
    );
    expect(screen.getByRole("link", { name: /compliance center/i })).toHaveAttribute(
      "href",
      "/compliance"
    );
  });

  it("renders BidWorkspaceGuidePage pointing to /tenders without fabricated tender data", () => {
    render(
      <MemoryRouter>
        <BidWorkspaceGuidePage />
      </MemoryRouter>
    );

    expect(screen.queryByText(/planned for phase 10/i)).not.toBeInTheDocument();
    expect(screen.getByRole("link", { name: /open tender library/i })).toHaveAttribute(
      "href",
      "/tenders"
    );
  });

  it("renders honest Deadlines and Reports status with Tender Library navigation", () => {
    render(
      <MemoryRouter>
        <ModulePlaceholderPage
          title="Deadlines"
          phaseLabel="Standalone module planned"
          description="Standalone cross-tender deadline tracking is not yet implemented."
          actionTo="/tenders"
          actionLabel="Open Tender Library"
        />
      </MemoryRouter>
    );

    expect(screen.getByText(/deadlines \(standalone module planned\)/i)).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /open tender library/i })).toHaveAttribute(
      "href",
      "/tenders"
    );
  });
});
