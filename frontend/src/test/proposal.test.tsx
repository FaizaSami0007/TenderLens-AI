import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ProposalWorkspacePanel } from "@/features/tenders/ProposalWorkspacePanel";
import { apiClient } from "@/lib/api/client";
import type {
  ProposalComplianceMatrixItem,
  ProposalWorkspace,
} from "@/types/api";

const SAMPLE_WORKSPACE: ProposalWorkspace = {
  tender_id: "t1",
  advisory_disclaimer:
    "Decision-support & proposal-preparation draft only. Does not certify legal eligibility.",
  sections: [
    {
      id: "s1",
      tender_id: "t1",
      section_key: "cover_page",
      title: "1. Cover Page & Tender Identification",
      order_index: 1,
      content: "Tender Title: PPRA Cloud RFP\n[Company registration number — required information not provided]",
      state: "Needs Information",
      provenance_json: [],
      missing_items_json: ["Company registration number"],
      edit_version: 1,
      updated_by: "u1",
      reviewed_by: null,
      reviewed_at: null,
      updated_at: "2026-12-25T10:00:00Z",
    },
  ],
  readiness: {
    tender_id: "t1",
    total_sections: 1,
    not_started_count: 0,
    draft_count: 0,
    needs_information_count: 1,
    ready_for_review_count: 0,
    reviewed_count: 0,
    total_requirements: 1,
    requirements_with_evidence: 0,
    requirements_needing_verification: 1,
    missing_company_fields: ["Company registration number"],
    unresolved_placeholders: 1,
    advisory_disclaimer: "Decision-support & proposal-preparation draft only.",
  },
  versions: [
    {
      id: "v1",
      tender_id: "t1",
      version: 1,
      title: "PPRA Cloud RFP — Proposal Draft",
      status: "Draft",
      version_note: "Initial deterministic draft",
      ai_model_id: null,
      prompt_version: null,
      created_by: "u1",
      created_at: "2026-12-25T10:00:00Z",
    },
  ],
};

const SAMPLE_MATRIX: ProposalComplianceMatrixItem[] = [
  {
    requirement_id: "r1",
    category: "technical",
    requirement_text: "Must support RBAC.",
    mandatory: "true",
    page_no: 2,
    compliance_status: "Needs Verification",
    reviewer_notes: null,
    verification_reason: "Pending check",
    gap_reason: null,
    linked_evidence_filenames: [],
    response_text: "",
    review_state: "Not Started",
    updated_at: null,
  },
];

describe("ProposalWorkspacePanel", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("renders readiness, missing info warning, saves section, and switches to matrix & versions", async () => {
    const user = userEvent.setup();

    vi.spyOn(apiClient, "getProposalWorkspace").mockResolvedValue(SAMPLE_WORKSPACE);
    vi.spyOn(apiClient, "getProposalComplianceMatrix").mockResolvedValue(SAMPLE_MATRIX);
    const saveSpy = vi
      .spyOn(apiClient, "updateProposalSection")
      .mockResolvedValue({
        ...SAMPLE_WORKSPACE.sections[0],
        content: "Updated cover page",
        state: "Draft",
        edit_version: 2,
      });

    render(<ProposalWorkspacePanel tenderId="t1" />);

    await waitFor(() => {
      expect(
        screen.getByText(/Decision-support & proposal-preparation draft only/i)
      ).toBeInTheDocument();
    });

    expect(screen.getByText("Company registration number")).toBeInTheDocument();

    const editor = screen.getByLabelText(/Section Content/i);
    fireEvent.change(editor, { target: { value: "Updated cover page" } });
    await user.click(screen.getByRole("button", { name: /Save Section/i }));

    await waitFor(
      () => {
        expect(saveSpy).toHaveBeenCalledWith("t1", "cover_page", {
          content: "Updated cover page",
          state: "Needs Information",
          expected_edit_version: 1,
        });
      },
      { timeout: 3000 }
    );

    await user.click(screen.getByRole("button", { name: /Compliance Matrix/i }));
    expect(screen.getByText("Must support RBAC.")).toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: /Versions/i }));
    expect(screen.getByText(/v1 — PPRA Cloud RFP/i)).toBeInTheDocument();
  });
});
