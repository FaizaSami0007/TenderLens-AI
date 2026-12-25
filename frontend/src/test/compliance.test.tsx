import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ComplianceCenterPage } from "@/features/compliance/ComplianceCenterPage";
import { apiClient } from "@/lib/api/client";
import type {
  CandidateEvidence,
  ComplianceAuditEntry,
  RequirementEvidenceLink,
  Tender,
  TenderComplianceOverview,
} from "@/types/api";

const SAMPLE_TENDER: Tender = {
  id: "t1",
  title: "KPITB Cloud RFP",
  reference_no: "KP-2026-01",
  authority: "KPPRA",
  jurisdiction: "Khyber Pakhtunkhwa",
  category: null,
  description: null,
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

const SAMPLE_OVERVIEW: TenderComplianceOverview = {
  tender_id: "t1",
  total_requirements: 1,
  matched_count: 0,
  gap_identified_count: 0,
  needs_verification_count: 1,
  not_assessed_count: 0,
  workflow_completeness_pct: 0,
  advisory_disclaimer:
    "Internal workflow & evidence-review indicator only. Does not represent official procurement eligibility, legal compliance, or tender-winning probability.",
  items: [
    {
      requirement_id: "r1",
      category: "registration_legal",
      requirement_text: "Bidder must submit valid SECP registration certificate.",
      mandatory: "true",
      page_no: 2,
      source_quote: "Valid SECP certificate required",
      review_status: "Confirmed",
      evidence_count: 0,
      compliance_status: "Needs Verification",
      reviewer_notes: null,
      reviewed_at: null,
    },
  ],
};

const SAMPLE_CANDIDATE: CandidateEvidence = {
  company_document_id: "d1",
  filename: "secp_cert.pdf",
  document_type: "Registration",
  status: "Verified",
  processing_status: "completed",
  relevance_score: 65,
  matched_signals: ["Type affinity: Registration", "Keywords: secp, registration"],
  matched_pages: [1],
  expiry_date: "2027-01-01",
  expiry_date_source: "reviewer_verified",
  expiry_warning: null,
  notice: "Potentially relevant evidence — human review required.",
};

describe("ComplianceCenterPage", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("renders advisory disclaimer, candidate notice, and saves human review", async () => {
    const user = userEvent.setup();

    vi.spyOn(apiClient, "listTenders").mockResolvedValue({
      items: [SAMPLE_TENDER],
      total: 1,
      page: 1,
      page_size: 20,
    });
    vi.spyOn(apiClient, "listCompanyDocuments").mockResolvedValue({
      items: [],
      total: 0,
      page: 1,
      page_size: 100,
    });
    vi.spyOn(apiClient, "getTenderComplianceOverview").mockResolvedValue(SAMPLE_OVERVIEW);
    vi.spyOn(apiClient, "getRequirementCandidates").mockResolvedValue([SAMPLE_CANDIDATE]);
    vi.spyOn(apiClient, "listRequirementEvidence").mockResolvedValue(
      [] as RequirementEvidenceLink[]
    );
    vi.spyOn(apiClient, "getRequirementAuditHistory").mockResolvedValue(
      [] as ComplianceAuditEntry[]
    );

    const attachSpy = vi
      .spyOn(apiClient, "attachRequirementEvidence")
      .mockResolvedValue({
        id: "lnk1",
        requirement_id: "r1",
        company_document_id: "d1",
        document_filename: "secp_cert.pdf",
        document_type: "Registration",
        document_status: "Verified",
        expiry_date: "2027-01-01",
        expiry_date_source: "reviewer_verified",
        link_source: "Human",
        review_status: "Needs Verification",
        rationale: null,
        reviewed_by: "u1",
        reviewed_at: null,
        created_at: "2026-12-25T10:00:00Z",
        updated_at: "2026-12-25T10:00:00Z",
      });

    const assessSpy = vi
      .spyOn(apiClient, "assessRequirementCompliance")
      .mockResolvedValue({
        id: "c1",
        requirement_id: "r1",
        status: "Matched",
        explanation: null,
        reviewer_notes: "Verified SECP certificate.",
        gap_reason: null,
        verification_reason: null,
        reviewer_id: "u1",
        reviewed_at: "2026-12-25T10:05:00Z",
        created_at: "2026-12-25T10:00:00Z",
        updated_at: "2026-12-25T10:05:00Z",
      });

    render(
      <MemoryRouter>
        <ComplianceCenterPage />
      </MemoryRouter>
    );

    await waitFor(
      () => {
        expect(
          screen.getByText(/Potentially relevant evidence — human review required/i)
        ).toBeInTheDocument();
      },
      { timeout: 3000 }
    );

    expect(
      screen.getByText(/Does not represent official procurement eligibility/i)
    ).toBeInTheDocument();
    expect(screen.getByText("secp_cert.pdf")).toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: "Attach Evidence" }));
    expect(attachSpy).toHaveBeenCalledWith("r1", "d1", undefined);

    await user.click(screen.getByRole("button", { name: "Matched" }));
    await user.type(
      screen.getByLabelText(/Reviewer Notes/i),
      "Verified SECP certificate."
    );
    await user.click(screen.getByRole("button", { name: "Save Review Decision" }));

    await waitFor(() => {
      expect(assessSpy).toHaveBeenCalledWith("r1", {
        status: "Matched",
        reviewer_notes: "Verified SECP certificate.",
        gap_reason: null,
        verification_reason: null,
      });
    });
  });
});
