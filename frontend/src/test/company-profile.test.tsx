import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";
import { CompanyProfilePage } from "@/features/company/CompanyProfilePage";
import { apiClient, ApiClientError } from "@/lib/api/client";
import { AuthProvider } from "@/lib/auth/auth-context";

const SAMPLE_PROFILE = {
  id: "c1",
  name: "LahoreSoft Pvt Ltd",
  registration_no: "SECP-001",
  tax_no: "NTN-999",
  address: "Gulberg III, Lahore",
  contact_email: "bids@lahoresoft.pk",
  industry: "IT / Software",
  services: "Web and cloud systems",
  team_summary: "25 engineers",
  created_at: "2026-12-25T10:00:00Z",
  updated_at: "2026-12-25T10:00:00Z",
};

describe("CompanyProfilePage", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("loads and saves company profile", async () => {
    const user = userEvent.setup();
    vi.spyOn(apiClient, "getCompanyProfile").mockResolvedValue(SAMPLE_PROFILE);
    const updateSpy = vi
      .spyOn(apiClient, "updateCompanyProfile")
      .mockResolvedValue({ ...SAMPLE_PROFILE, industry: "Cloud & AI" });

    render(
      <MemoryRouter>
        <AuthProvider>
          <CompanyProfilePage />
        </AuthProvider>
      </MemoryRouter>
    );

    await waitFor(() => {
      expect(screen.getByDisplayValue("LahoreSoft Pvt Ltd")).toBeInTheDocument();
    });

    const industryInput = screen.getByLabelText(/industry/i);
    await user.clear(industryInput);
    await user.type(industryInput, "Cloud & AI");
    await user.click(screen.getByRole("button", { name: /save profile/i }));

    await waitFor(() => {
      expect(updateSpy).toHaveBeenCalledTimes(1);
      expect(screen.getByRole("status")).toHaveTextContent(/saved successfully/i);
    });
  });

  it("renders error state with retry button when profile fails to load", async () => {
    vi.spyOn(apiClient, "getCompanyProfile").mockRejectedValue(
      new ApiClientError({
        status: 500,
        code: "INTERNAL_SERVER_ERROR",
        message: "The server encountered an error.",
      })
    );

    render(
      <MemoryRouter>
        <AuthProvider>
          <CompanyProfilePage />
        </AuthProvider>
      </MemoryRouter>
    );

    await waitFor(() => {
      expect(screen.getByRole("alert")).toHaveTextContent(/could not load company profile/i);
      expect(screen.getByRole("button", { name: /retry/i })).toBeInTheDocument();
    });
  });
});
