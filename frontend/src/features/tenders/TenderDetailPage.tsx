import * as React from "react";
import { Link, useParams, useSearchParams } from "react-router-dom";
import {
  CheckCircle2,
  ChevronRight,
  FileText,
  Play,
} from "lucide-react";
import { Alert } from "@/components/ui/alert";
import { Badge, type BadgeVariant } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { Textarea } from "@/components/ui/textarea";
import { apiClient, ApiClientError } from "@/lib/api/client";
import { TenderAssistantPanel } from "@/features/tenders/TenderAssistantPanel";
import { TenderDocumentsPanel } from "@/features/tenders/TenderDocumentsPanel";
import { ProposalWorkspacePanel } from "@/features/tenders/ProposalWorkspacePanel";
import { useAuth } from "@/lib/auth/auth-context";
import { cn } from "@/lib/utils";
import type {
  AIAnalysisHistory,
  DocumentPage,
  Tender,
  TenderDocument,
  TenderRequirement,
} from "@/types/api";

type TabKey = "overview" | "documents" | "analysis" | "requirements" | "assistant" | "proposal";
const VALID_TABS: readonly TabKey[] = [
  "overview",
  "documents",
  "analysis",
  "requirements",
  "assistant",
  "proposal",
];

function parseTabParam(raw: string | null): TabKey {
  if (raw && (VALID_TABS as readonly string[]).includes(raw)) {
    return raw as TabKey;
  }
  return "overview";
}

function reviewBadgeVariant(status: TenderRequirement["review_status"]): BadgeVariant {
  switch (status) {
    case "Confirmed":
    case "Edited":
      return "matched";
    case "Rejected":
      return "gap";
    case "Ambiguous":
      return "verification";
    default:
      return "info";
  }
}

export function TenderDetailPage() {
  const { tenderId = "" } = useParams();
  const [searchParams, setSearchParams] = useSearchParams();
  const { user } = useAuth();
  const canMutate = user?.role !== "Reviewer";

  const tab: TabKey = parseTabParam(searchParams.get("tab"));
  const setTab = React.useCallback(
    (nextTab: TabKey) => {
      const next = new URLSearchParams(searchParams);
      if (nextTab === "overview") {
        next.delete("tab");
      } else {
        next.set("tab", nextTab);
      }
      setSearchParams(next);
    },
    [searchParams, setSearchParams]
  );
  const [tender, setTender] = React.useState<Tender | null>(null);
  const [docs, setDocs] = React.useState<TenderDocument[]>([]);
  const [requirements, setRequirements] = React.useState<TenderRequirement[]>([]);
  const [history, setHistory] = React.useState<AIAnalysisHistory[]>([]);
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState<string | null>(null);

  // Overview edit
  const [editTitle, setEditTitle] = React.useState("");
  const [editDescription, setEditDescription] = React.useState("");
  const [savingMeta, setSavingMeta] = React.useState(false);
  const [metaMsg, setMetaMsg] = React.useState<string | null>(null);

  // Documents
  const [activeDoc, setActiveDoc] = React.useState<TenderDocument | null>(null);
  const [pages, setPages] = React.useState<DocumentPage[]>([]);
  const [pagesLoading, setPagesLoading] = React.useState(false);
  const [pagesError, setPagesError] = React.useState<string | null>(null);

  // Analysis
  const [analyzing, setAnalyzing] = React.useState(false);
  const [analysisError, setAnalysisError] = React.useState<string | null>(null);
  const [analysisSuccess, setAnalysisSuccess] = React.useState<string | null>(null);

  // Requirements filter
  const [catFilter, setCatFilter] = React.useState("");

  const loadAll = React.useCallback(async () => {
    if (!tenderId) return;
    setLoading(true);
    setError(null);
    try {
      const [t, d, r, h] = await Promise.all([
        apiClient.getTender(tenderId),
        apiClient.listTenderDocuments(tenderId),
        apiClient.listTenderRequirements(tenderId),
        apiClient.getAnalysisHistory(tenderId),
      ]);
      setTender(t);
      setEditTitle(t.title);
      setEditDescription(t.description ?? "");
      setDocs(d.items);
      setRequirements(r.items);
      setHistory(h);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Unable to load tender.");
    } finally {
      setLoading(false);
    }
  }, [tenderId]);

  React.useEffect(() => {
    setActiveDoc(null);
    setPages([]);
    setPagesError(null);
    void loadAll();
  }, [loadAll]);

  const handleSaveOverview = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!tender) return;
    setSavingMeta(true);
    setMetaMsg(null);
    try {
      const updated = await apiClient.updateTender(tender.id, {
        title: editTitle.trim(),
        description: editDescription.trim() || null,
      });
      setTender(updated);
      setMetaMsg("Tender metadata saved.");
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Unable to save metadata.");
    } finally {
      setSavingMeta(false);
    }
  };

  const openPages = React.useCallback(async (doc: TenderDocument) => {
    setActiveDoc(doc);
    setPages([]);
    setPagesLoading(true);
    setPagesError(null);
    try {
      const list = await apiClient.getTenderDocumentPages(doc.tender_id, doc.id);
      setPages(list);
    } catch (err) {
      setPagesError(
        err instanceof ApiClientError ? err.message : "Unable to load extracted pages."
      );
    } finally {
      setPagesLoading(false);
    }
  }, []);

  const handleUploadDoc = async (
    file: File,
    onProgress: (percent: number) => void
  ): Promise<TenderDocument> => {
    if (!tender) {
      throw new Error("Tender workspace is not loaded.");
    }
    const created = await apiClient.uploadTenderDocument(tender.id, file, {
      onProgress,
    });
    setDocs((prev) => [created, ...prev]);
    await openPages(created);
    return created;
  };

  const handleReprocessDoc = async (doc: TenderDocument) => {
    if (!tender) return;
    const updated = await apiClient.reprocessTenderDocument(tender.id, doc.id);
    setDocs((prev) => prev.map((d) => (d.id === updated.id ? updated : d)));
    if (activeDoc?.id === updated.id) {
      await openPages(updated);
    }
  };

  const handleDeleteDoc = async (doc: TenderDocument) => {
    if (!tender) return;
    await apiClient.deleteTenderDocument(tender.id, doc.id);
    setDocs((prev) => prev.filter((d) => d.id !== doc.id));
    if (activeDoc?.id === doc.id) {
      setActiveDoc(null);
      setPages([]);
      setPagesError(null);
    }
  };

  const handleStartAnalysis = async () => {
    if (!tender) return;
    setAnalyzing(true);
    setAnalysisError(null);
    setAnalysisSuccess(null);
    try {
      const job = await apiClient.startTenderAnalysis(tender.id);
      setAnalysisSuccess(`Analysis ${job.status} using ${job.model_id}.`);
      await loadAll();
    } catch (err) {
      setAnalysisError(
        err instanceof ApiClientError ? err.message : "Unable to start tender analysis."
      );
      const h = await apiClient.getAnalysisHistory(tender.id).catch(() => []);
      setHistory(h);
    } finally {
      setAnalyzing(false);
    }
  };

  const handleReviewReq = async (
    req: TenderRequirement,
    statusVal: "Confirmed" | "Ambiguous" | "Rejected"
  ) => {
    try {
      const updated = await apiClient.reviewTenderRequirement(req.id, {
        review_status: statusVal,
      });
      setRequirements((prev) => prev.map((r) => (r.id === updated.id ? updated : r)));
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Unable to update review.");
    }
  };

  if (loading) {
    return <Skeleton className="h-48 w-full" />;
  }

  if (error || !tender) {
    return (
      <Alert variant="error" title="Tender unavailable">
        <p>{error ?? "Tender not found."}</p>
        <Link to="/tenders" className="mt-3 inline-block text-sm font-semibold text-teal">
          Return to Tender Library
        </Link>
      </Alert>
    );
  }

  const filteredReqs = catFilter
    ? requirements.filter((r) => r.category === catFilter)
    : requirements;

  return (
    <div className="space-y-6">
      <div className="space-y-3 rounded-lg border border-border bg-surface p-5 shadow-sm">
        <nav
          aria-label="Breadcrumb"
          className="flex flex-wrap items-center gap-1.5 text-xs text-ink-muted"
        >
          <Link to="/tenders" className="font-medium hover:text-navy hover:underline">
            Tender Library
          </Link>
          <ChevronRight className="h-3.5 w-3.5 text-ink-muted/70" aria-hidden="true" />
          <span className="truncate font-medium text-navy">{tender.title}</span>
        </nav>

        <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
          <div className="min-w-0">
            <h2 className="text-2xl font-semibold tracking-tight text-navy">{tender.title}</h2>
            <div className="mt-1.5 flex flex-wrap items-center gap-x-2.5 gap-y-1 text-xs text-ink-muted">
              <span className="font-medium text-ink">{tender.authority}</span>
              <span>•</span>
              <span>{tender.jurisdiction}</span>
              {tender.reference_no && (
                <>
                  <span>•</span>
                  <span className="rounded bg-canvas px-1.5 py-0.5 font-mono text-[11px] font-medium text-navy">
                    {tender.reference_no}
                  </span>
                </>
              )}
              {tender.submission_deadline && (
                <>
                  <span>•</span>
                  <span>Deadline: {tender.submission_deadline.slice(0, 10)}</span>
                </>
              )}
            </div>
          </div>
          <Badge
            variant={
              tender.status === "Completed"
                ? "matched"
                : tender.status === "Failed"
                  ? "gap"
                  : tender.status === "Draft" || tender.status === "Archived"
                    ? "neutral"
                    : "info"
            }
          >
            {tender.status}
          </Badge>
        </div>
      </div>

      {/* Tabs */}
      <div
        role="tablist"
        aria-label="Tender sections"
        className="flex gap-1 overflow-x-auto border-b border-border"
      >
        {(
          [
            ["overview", "Overview"],
            ["documents", `Documents (${docs.length})`],
            ["analysis", "Analysis"],
            ["requirements", `Requirements (${requirements.length})`],
            ["assistant", "Assistant"],
            ["proposal", "Proposal Workspace"],
          ] as Array<[TabKey, string]>
        ).map(([key, label]) => (
          <button
            key={key}
            type="button"
            role="tab"
            aria-selected={tab === key}
            onClick={() => setTab(key)}
            className={cn(
              "shrink-0 border-b-2 px-3.5 py-2.5 text-sm font-medium transition-colors focus-visible:outline focus-visible:outline-2 focus-visible:outline-teal",
              tab === key
                ? "border-teal text-navy"
                : "border-transparent text-ink-muted hover:border-border hover:text-ink"
            )}
          >
            {label}
          </button>
        ))}
      </div>

      {tab === "overview" && (
        <Card>
          <CardHeader>
            <CardTitle>Tender Metadata</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSaveOverview} className="space-y-4">
              {metaMsg && <Alert variant="success">{metaMsg}</Alert>}
              <div className="space-y-1.5">
                <Label htmlFor="edit-title">Title</Label>
                <Input
                  id="edit-title"
                  value={editTitle}
                  onChange={(e) => setEditTitle(e.target.value)}
                  disabled={!canMutate || tender.is_archived}
                />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="edit-desc">Description</Label>
                <Textarea
                  id="edit-desc"
                  value={editDescription}
                  onChange={(e) => setEditDescription(e.target.value)}
                  disabled={!canMutate || tender.is_archived}
                />
              </div>
              {canMutate && !tender.is_archived && (
                <Button type="submit" isLoading={savingMeta}>
                  Save Metadata
                </Button>
              )}
            </form>
          </CardContent>
        </Card>
      )}

      {tab === "documents" && (
        <TenderDocumentsPanel
          documents={docs}
          canMutate={canMutate}
          isArchived={tender.is_archived}
          activeDoc={activeDoc}
          pages={pages}
          pagesLoading={pagesLoading}
          pagesError={pagesError}
          onSelectDocument={openPages}
          onUploadDocument={handleUploadDoc}
          onReprocessDocument={handleReprocessDoc}
          onDeleteDocument={handleDeleteDoc}
        />
      )}

      {tab === "analysis" && (
        <Card>
          <CardHeader className="flex flex-row items-center justify-between">
            <CardTitle>AI Requirement Extraction</CardTitle>
            {canMutate && !tender.is_archived && (
              <Button
                type="button"
                onClick={() => void handleStartAnalysis()}
                isLoading={analyzing}
                disabled={docs.length === 0}
              >
                <Play className="h-4 w-4" aria-hidden="true" />
                Start Analysis
              </Button>
            )}
          </CardHeader>
          <CardContent className="space-y-4">
            {analysisError && <Alert variant="warning">{analysisError}</Alert>}
            {analysisSuccess && <Alert variant="success">{analysisSuccess}</Alert>}
            <p className="text-xs text-ink-muted">
              AI extraction is advisory and requires human review. Every extracted requirement must
              cite a valid source document and 1-based page number.
            </p>
            <div>
              <h3 className="mb-2 text-sm font-semibold text-navy">Analysis History</h3>
              {history.length === 0 ? (
                <p className="text-sm text-ink-muted">No analysis runs recorded yet.</p>
              ) : (
                <ul className="space-y-2 text-xs">
                  {history.map((h) => (
                    <li
                      key={h.id}
                      className="flex items-center justify-between rounded border border-border p-2.5"
                    >
                      <div>
                        <span className="font-semibold text-navy">
                          {h.provider_name} / {h.model_id}
                        </span>{" "}
                        <span className="font-mono text-ink-muted">({h.prompt_version})</span>
                        {h.error_message && (
                          <p className="mt-1 text-status-error">{h.error_message}</p>
                        )}
                      </div>
                      <Badge variant={h.status === "failed" ? "gap" : "matched"}>{h.status}</Badge>
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </CardContent>
        </Card>
      )}

      {tab === "requirements" && (
        <Card>
          <CardHeader className="flex flex-row items-center justify-between">
            <CardTitle>Extracted Requirements</CardTitle>
            <select
              aria-label="Filter requirements by category"
              value={catFilter}
              onChange={(e) => setCatFilter(e.target.value)}
              className="h-9 rounded-md border border-border bg-surface px-2.5 text-xs text-ink"
            >
              <option value="">All categories</option>
              <option value="eligibility">Eligibility</option>
              <option value="technical">Technical</option>
              <option value="financial">Financial</option>
              <option value="deadline">Deadline</option>
              <option value="document">Document</option>
            </select>
          </CardHeader>
          <CardContent>
            {filteredReqs.length === 0 ? (
              <div className="flex items-center gap-2 text-sm text-ink-muted">
                <FileText className="h-4 w-4" aria-hidden="true" />
                No extracted requirements yet. Run AI analysis after uploading a tender PDF.
              </div>
            ) : (
              <ul className="divide-y divide-border">
                {filteredReqs.map((r) => (
                  <li key={r.id} className="space-y-2 py-3">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="flex items-center gap-2">
                        <Badge variant="neutral">{r.category}</Badge>
                        {r.page_no && (
                          <span className="font-mono text-xs font-semibold text-navy">
                            Page {r.page_no}
                          </span>
                        )}
                        <Badge variant={reviewBadgeVariant(r.review_status)}>
                          {r.review_status}
                        </Badge>
                      </div>
                      <div className="flex items-center gap-1.5">
                        <Button
                          type="button"
                          size="sm"
                          variant="secondary"
                          onClick={() => void handleReviewReq(r, "Confirmed")}
                        >
                          <CheckCircle2 className="h-3.5 w-3.5 text-teal" aria-hidden="true" />
                          Confirm
                        </Button>
                        <Button
                          type="button"
                          size="sm"
                          variant="ghost"
                          onClick={() => void handleReviewReq(r, "Ambiguous")}
                        >
                          Ambiguous
                        </Button>
                        <Button
                          type="button"
                          size="sm"
                          variant="ghost"
                          onClick={() => void handleReviewReq(r, "Rejected")}
                        >
                          Reject
                        </Button>
                      </div>
                    </div>
                    <p className="text-sm text-ink">{r.requirement_text}</p>
                    {r.source_quote && (
                      <blockquote className="border-l-2 border-teal bg-canvas px-3 py-1.5 text-xs italic text-ink-muted">
                        &ldquo;{r.source_quote}&rdquo;
                      </blockquote>
                    )}
                  </li>
                ))}
              </ul>
            )}
          </CardContent>
        </Card>
      )}

      {tab === "assistant" && (
        <TenderAssistantPanel
          tenderId={tender.id}
          hasExtractedDocs={docs.some((d) => d.extracted_page_count > 0)}
          onInspectDocument={(docId) => {
            const found = docs.find((d) => d.id === docId) ?? null;
            setTab("documents");
            if (found) {
              void openPages(found);
            }
          }}
        />
      )}

      {tab === "proposal" && <ProposalWorkspacePanel tenderId={tender.id} />}
    </div>
  );
}
