import * as React from "react";
import {
  AlertTriangle,
  BookOpen,
  MessageSquare,
  Plus,
  Send,
  Trash2,
} from "lucide-react";
import { Alert } from "@/components/ui/alert";
import { Badge, type BadgeVariant } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { EmptyState } from "@/components/ui/empty-state";
import { Skeleton } from "@/components/ui/skeleton";
import { Textarea } from "@/components/ui/textarea";
import { apiClient, ApiClientError } from "@/lib/api/client";
import type {
  TenderConversation,
  TenderMessage,
  UncertaintyState,
} from "@/types/api";

interface TenderAssistantPanelProps {
  tenderId: string;
  hasExtractedDocs: boolean;
  onInspectDocument?: (documentId: string, pageNo: number) => void;
}

function uncertaintyBadge(state: UncertaintyState | null): {
  label: string;
  variant: BadgeVariant;
} {
  switch (state) {
    case "supported":
      return { label: "Supported by Sources", variant: "matched" };
    case "partially_supported":
      return { label: "Partially Supported", variant: "verification" };
    case "conflicting_sources":
      return { label: "Conflicting Sources", variant: "verification" };
    case "provider_unavailable":
      return { label: "AI Provider Unavailable (Retrieval Active)", variant: "info" };
    case "insufficient_extraction":
      return { label: "Insufficient Extracted Text", variant: "gap" };
    case "not_found":
      return { label: "Not Found in Tender", variant: "neutral" };
    default:
      return { label: "Advisory", variant: "neutral" };
  }
}

export function TenderAssistantPanel({
  tenderId,
  hasExtractedDocs,
  onInspectDocument,
}: TenderAssistantPanelProps) {
  const [conversations, setConversations] = React.useState<TenderConversation[]>([]);
  const [activeConvId, setActiveConvId] = React.useState<string | null>(null);
  const [messages, setMessages] = React.useState<TenderMessage[]>([]);
  const [loading, setLoading] = React.useState(true);
  const [sending, setSending] = React.useState(false);
  const [question, setQuestion] = React.useState("");
  const [error, setError] = React.useState<string | null>(null);
  const skipNextLoadRef = React.useRef(false);

  const loadConversations = React.useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const list = await apiClient.listTenderConversations(tenderId);
      setConversations(list);
      setActiveConvId((prev) =>
        prev && list.some((c) => c.id === prev) ? prev : list[0]?.id || null
      );
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to load conversations.");
    } finally {
      setLoading(false);
    }
  }, [tenderId]);

  React.useEffect(() => {
    void loadConversations();
  }, [loadConversations]);

  const loadMessages = React.useCallback(async (convId: string | null) => {
    if (!convId) {
      setMessages([]);
      return;
    }
    try {
      const detail = await apiClient.getConversation(convId);
      setMessages(detail.messages);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to load messages.");
    }
  }, []);

  React.useEffect(() => {
    if (skipNextLoadRef.current) {
      skipNextLoadRef.current = false;
      return;
    }
    void loadMessages(activeConvId);
  }, [activeConvId, loadMessages]);

  async function handleNewConversation() {
    setError(null);
    try {
      const conv = await apiClient.createTenderConversation(tenderId);
      setConversations((prev) => [conv, ...prev]);
      setActiveConvId(conv.id);
      setMessages([]);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Could not start conversation.");
    }
  }

  async function handleArchiveConversation(convId: string) {
    setError(null);
    try {
      await apiClient.archiveConversation(convId);
      setConversations((prev) => {
        const next = prev.filter((c) => c.id !== convId);
        if (activeConvId === convId) {
          setActiveConvId(next[0]?.id || null);
        }
        return next;
      });
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Could not archive conversation.");
    }
  }

  async function handleSend(e?: React.FormEvent) {
    if (e) e.preventDefault();
    const trimmed = question.trim();
    if (!trimmed || sending) return;

    setSending(true);
    setError(null);
    try {
      let targetConvId = activeConvId;
      if (!targetConvId) {
        const created = await apiClient.createTenderConversation(tenderId);
        skipNextLoadRef.current = true;
        setConversations((prev) => [created, ...prev]);
        setActiveConvId(created.id);
        targetConvId = created.id;
      }
      const resp = await apiClient.askTenderQuestion(targetConvId, trimmed);
      setMessages((prev) => [...prev, resp.user_message, resp.assistant_message]);
      setQuestion("");
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to send question.");
    } finally {
      setSending(false);
    }
  }

  function handleKeyDown(e: React.KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      void handleSend();
    }
  }

  if (loading) {
    return <Skeleton className="h-64 w-full" />;
  }

  return (
    <div className="space-y-4">
      <Alert variant="warning" title="Source-Grounded Tender Assistant (Advisory)">
        Answers are grounded strictly in extracted tender text. Does not constitute legal
        eligibility, official compliance, or tender-winning probability.
      </Alert>

      {!hasExtractedDocs && (
        <Alert variant="info" title="No Extracted Tender Text Available">
          Upload a readable tender PDF in the Documents tab before asking questions.
        </Alert>
      )}

      {error && (
        <Alert variant="error" title="Assistant Error">
          {error}
        </Alert>
      )}

      <div className="grid gap-4 lg:grid-cols-12">
        {/* Conversations sidebar */}
        <Card className="lg:col-span-4">
          <CardHeader className="flex flex-row items-center justify-between pb-3">
            <CardTitle className="text-sm font-semibold text-navy">Conversations</CardTitle>
            <Button type="button" size="sm" onClick={() => void handleNewConversation()}>
              <Plus className="mr-1 h-3.5 w-3.5" aria-hidden="true" />
              New
            </Button>
          </CardHeader>
          <CardContent className="space-y-2">
            {conversations.length === 0 ? (
              <p className="text-xs text-ink-muted">
                No conversations yet. Ask a question or click New to start.
              </p>
            ) : (
              conversations.map((conv) => (
                <div
                  key={conv.id}
                  className={`flex items-center justify-between rounded-md border p-2.5 text-xs ${
                    conv.id === activeConvId
                      ? "border-teal bg-teal/5 text-navy"
                      : "border-border bg-white text-ink hover:bg-canvas"
                  }`}
                >
                  <button
                    type="button"
                    onClick={() => setActiveConvId(conv.id)}
                    className="min-w-0 flex-1 text-left font-medium"
                  >
                    <p className="truncate">{conv.title}</p>
                  </button>
                  <button
                    type="button"
                    aria-label={`Delete conversation ${conv.title}`}
                    onClick={() => void handleArchiveConversation(conv.id)}
                    className="ml-2 text-ink-muted hover:text-status-error"
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </div>
              ))
            )}
          </CardContent>
        </Card>

        {/* Message thread + input */}
        <Card className="lg:col-span-8">
          <CardHeader className="pb-3">
            <CardTitle className="flex items-center gap-2 text-sm font-semibold text-navy">
              <MessageSquare className="h-4 w-4 text-teal" aria-hidden="true" />
              Tender Q&A Thread
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div
              aria-live="polite"
              className="max-h-[460px] space-y-3 overflow-y-auto pr-1"
            >
              {messages.length === 0 ? (
                <EmptyState
                  icon={<MessageSquare className="h-5 w-5" />}
                  title="Ask about this tender"
                  description="Ask questions about submission deadlines, eligibility criteria, bid security, or technical scope."
                />
              ) : (
                messages.map((msg) => {
                  if (msg.role === "user") {
                    return (
                      <div key={msg.id} className="flex justify-end">
                        <div className="max-w-[85%] rounded-lg bg-navy px-3.5 py-2.5 text-sm text-white">
                          {msg.content}
                        </div>
                      </div>
                    );
                  }
                  const badge = uncertaintyBadge(msg.uncertainty_state);
                  return (
                    <div
                      key={msg.id}
                      className="space-y-2.5 rounded-lg border border-border bg-canvas/50 p-3.5"
                    >
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <Badge variant={badge.variant}>{badge.label}</Badge>
                        {msg.prompt_version && (
                          <span className="font-mono text-[11px] text-ink-muted">
                            {msg.provider_name || "retrieval"} · {msg.prompt_version}
                          </span>
                        )}
                      </div>

                      <p className="whitespace-pre-wrap text-sm text-ink">{msg.content}</p>

                      {msg.limitations_json && msg.limitations_json.length > 0 && (
                        <div className="rounded border border-amber-200 bg-amber-50/70 p-2 text-xs text-amber-900">
                          <p className="flex items-center gap-1 font-semibold">
                            <AlertTriangle className="h-3.5 w-3.5" aria-hidden="true" />
                            Limitations & Uncertainty
                          </p>
                          <ul className="mt-1 list-disc pl-4">
                            {msg.limitations_json.map((lim, idx) => (
                              <li key={idx}>{lim}</li>
                            ))}
                          </ul>
                        </div>
                      )}

                      {msg.citations_json && msg.citations_json.length > 0 && (
                        <div className="space-y-1.5 pt-1">
                          <p className="flex items-center gap-1 text-xs font-semibold text-navy">
                            <BookOpen className="h-3.5 w-3.5 text-teal" aria-hidden="true" />
                            Sources ({msg.citations_json.length})
                          </p>
                          {msg.citations_json.map((cit, idx) => (
                            <div
                              key={`${cit.source_document_id}-${cit.page_no}-${idx}`}
                              className="rounded border border-border bg-white p-2.5 text-xs"
                            >
                              <div className="flex flex-wrap items-center justify-between gap-2">
                                <span className="font-medium text-navy">
                                  {cit.filename} ·{" "}
                                  <span className="font-mono">Page {cit.page_no}</span>
                                  {cit.section_heading ? ` · ${cit.section_heading}` : ""}
                                </span>
                                {onInspectDocument && (
                                  <Button
                                    type="button"
                                    size="sm"
                                    variant="secondary"
                                    onClick={() =>
                                      onInspectDocument(cit.source_document_id, cit.page_no)
                                    }
                                  >
                                    Open Page {cit.page_no}
                                  </Button>
                                )}
                              </div>
                              <p className="mt-1 text-ink-muted">
                                &ldquo;{cit.supporting_excerpt}&rdquo;
                              </p>
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  );
                })
              )}
            </div>

            <form onSubmit={handleSend} className="space-y-2 border-t border-border pt-3">
              <Textarea
                aria-label="Ask a question about this tender"
                rows={2}
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Ask a question about this tender (Enter to send, Shift+Enter for new line)..."
                disabled={sending}
              />
              <div className="flex justify-end">
                <Button type="submit" disabled={sending || !question.trim()}>
                  <Send className="mr-1.5 h-3.5 w-3.5" aria-hidden="true" />
                  {sending ? "Retrieving..." : "Ask Assistant"}
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
