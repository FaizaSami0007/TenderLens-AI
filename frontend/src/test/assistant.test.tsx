import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { TenderAssistantPanel } from "@/features/tenders/TenderAssistantPanel";
import { apiClient, ApiClientError } from "@/lib/api/client";
import type { AskQuestionResponse, TenderConversation } from "@/types/api";

const SAMPLE_CONV: TenderConversation = {
  id: "conv1",
  tender_id: "t1",
  user_id: "u1",
  title: "New Tender Q&A",
  is_archived: false,
  created_at: "2026-12-25T10:00:00Z",
  updated_at: "2026-12-25T10:00:00Z",
};

const SAMPLE_ASK_RESP: AskQuestionResponse = {
  user_message: {
    id: "m1",
    conversation_id: "conv1",
    tender_id: "t1",
    role: "user",
    content: "What is the bid security?",
    uncertainty_state: null,
    citations_json: null,
    limitations_json: null,
    provider_name: null,
    model_id: null,
    prompt_version: null,
    created_at: "2026-12-25T10:01:00Z",
  },
  assistant_message: {
    id: "m2",
    conversation_id: "conv1",
    tender_id: "t1",
    role: "assistant",
    content: "AI answer generation is currently unavailable, showing retrieved passages.",
    uncertainty_state: "provider_unavailable",
    citations_json: [
      {
        source_document_id: "d1",
        filename: "rfp.pdf",
        page_no: 2,
        supporting_excerpt: "Bid security of PKR 500,000 is required.",
        section_heading: "Section 2",
      },
    ],
    limitations_json: ["ADR-007 awaiting owner approval."],
    provider_name: "unconfigured",
    model_id: "none",
    prompt_version: "tender_qa_v1",
    created_at: "2026-12-25T10:01:01Z",
  },
  advisory_notice: "Advisory decision-support only.",
};

describe("TenderAssistantPanel", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("creates conversation, submits question, displays citations & page button", async () => {
    const user = userEvent.setup();
    const inspectSpy = vi.fn();

    vi.spyOn(apiClient, "listTenderConversations").mockResolvedValue([]);
    vi.spyOn(apiClient, "createTenderConversation").mockResolvedValue(SAMPLE_CONV);
    vi.spyOn(apiClient, "getConversation").mockResolvedValue({
      conversation: SAMPLE_CONV,
      messages: [],
    });
    vi.spyOn(apiClient, "askTenderQuestion").mockResolvedValue(SAMPLE_ASK_RESP);

    render(
      <TenderAssistantPanel
        tenderId="t1"
        hasExtractedDocs={true}
        onInspectDocument={inspectSpy}
      />
    );

    await waitFor(() => {
      expect(screen.getByText(/Ask about this tender/i)).toBeInTheDocument();
    });

    await user.type(
      screen.getByLabelText(/Ask a question about this tender/i),
      "What is the bid security?"
    );
    await user.click(screen.getByRole("button", { name: /Ask Assistant/i }));

    await waitFor(() => {
      expect(
        screen.getByText(/AI Provider Unavailable \(Retrieval Active\)/i)
      ).toBeInTheDocument();
    });

    expect(screen.getByText(/Bid security of PKR 500,000 is required/i)).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Open Page 2" }));
    expect(inspectSpy).toHaveBeenCalledWith("d1", 2);
  });

  it("preserves question text when submission fails", async () => {
    const user = userEvent.setup();

    vi.spyOn(apiClient, "listTenderConversations").mockResolvedValue([SAMPLE_CONV]);
    vi.spyOn(apiClient, "getConversation").mockResolvedValue({
      conversation: SAMPLE_CONV,
      messages: [],
    });
    vi.spyOn(apiClient, "askTenderQuestion").mockRejectedValue(
      new ApiClientError({
        status: 503,
        code: "ASSISTANT_PROVIDER_ERROR",
        message: "Provider failed safely.",
      })
    );

    render(<TenderAssistantPanel tenderId="t1" hasExtractedDocs={false} />);

    await waitFor(() => {
      expect(screen.getByText(/No Extracted Tender Text Available/i)).toBeInTheDocument();
    });

    const input = screen.getByLabelText(/Ask a question about this tender/i);
    await user.type(input, "My question");
    await user.click(screen.getByRole("button", { name: /Ask Assistant/i }));

    await waitFor(() => {
      expect(screen.getByText(/Provider failed safely/i)).toBeInTheDocument();
    });
    expect(input).toHaveValue("My question");
  });
});
