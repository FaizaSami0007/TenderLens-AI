import * as React from "react";
import { Link, useParams } from "react-router-dom";
import {
  ArrowLeft,
  CheckCircle2,
  FileText,
  Play,
  RefreshCw,
  Trash2,
  UploadCloud,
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
  const { user } = useAuth();
  const canMutate = user?.role !== "Reviewer";

  const [tab, setTab] = React.useState<TabKey>("overview");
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
  const [selectedFile, setSelectedFile] = React.useState<File | null>(null);
  const [uploading, setUploading] = React.useState(false);
  const [docError, setDocError] = React.useState<string | null>(null);
  const [activeDoc, setActiveDoc] = React.useState<TenderDocument | null>(null);
  const [pages, setPages] = React.useState<DocumentPage[]>([]);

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

  const handleUploadDoc = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!tender || !selectedFile) return;
    setUploading(true);
    setDocError(null);
    try {
      const created = await apiClient.uploadTenderDocument(tender.id, selectedFile);
      setDocs((prev) => [created, ...prev]);
      setSelectedFile(null);
      await openPages(created);
    } catch (err) {
      setDocError(err instanceof ApiClientError ? err.message : "Upload failed.");
    } finally {
      setUploading(false);
    }
  };

  const openPages = async (doc: TenderDocument) => {
    setActiveDoc(doc);
    const list = await apiClient.getTenderDocumentPages(doc.tender_id, doc.id);
    setPages(list);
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
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <Link
            to="/tenders"
            className="mb-1 inline-flex items-center gap-1 text-xs font-medium text-ink-muted hover:text-navy"
          >
            <ArrowLeft className="h-3.5 w-3.5" aria-hidden="true" />
            Tender Library
          </Link>
          <h2 className="text-2xl font-semibold text-navy">{tender.title}</h2>
          <p className="text-sm text-ink-muted">
            {tender.authority} • {tender.jurisdiction}
            {tender.reference_no ? ` • Ref: ${tender.reference_no}` : ""}
          </p>
        </div>
        <Badge variant={tender.status === "Completed" ? "matched" : "info"}>
          {tender.status}
        </Badge>
      </div>

      {/* Tabs */}
      <div role="tablist" aria-label="Tender sections" className="flex gap-2 border-b border-border">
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
              "border-b-2 px-3 py-2 text-sm font-medium transition-colors",
              tab === key
                ? "border-teal text-navy"
                : "border-transparent text-ink-muted hover:text-ink"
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
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
          <Card className="lg:col-span-6">
            <CardHeader>
              <CardTitle>Tender PDFs</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              {canMutate && !tender.is_archived && (
                <form onSubmit={handleUploadDoc} className="space-y-3 rounded-md border border-dashed border-border p-4">
                  {docError && <Alert variant="error">{docError}</Alert>}
                  <Label htmlFor="tender-pdf-input">Upload Tender PDF (max 20 MB)</Label>
                  <input
                    id="tender-pdf-input"
                    type="file"
                    accept=".pdf,application/pdf"
                    onChange={(e) => setSelectedFile(e.target.files?.[0] ?? null)}
                    className="block w-full text-xs text-ink"
                  />
                  <Button type="submit" size="sm" isLoading={uploading} disabled={!selectedFile}>
                    <UploadCloud className="h-4 w-4" aria-hidden="true" />
                    Upload &amp; Extract PDF
                  </Button>
                </form>
              )}

              {docs.length === 0 ? (
                <p className="text-sm text-ink-muted">No tender PDFs uploaded yet.</p>
              ) : (
                <ul className="divide-y divide-border">
                  {docs.map((d) => (
                    <li key={d.id} className="flex items-center justify-between py-2.5">
                      <div>
                        <button
                          type="button"
                          onClick={() => void openPages(d)}
                          className="text-sm font-medium text-navy hover:text-teal"
                        >
                          {d.filename}
                        </button>
                        <div className="mt-0.5 flex items-center gap-2 text-xs text-ink-muted">
                          <span>{d.page_count} pages</span>
                          {d.ocr_status === "ocr_required" && (
                            <Badge variant="verification">
                              {d.ocr_required_page_count} OCR Required
                            </Badge>
                          )}
                        </div>
                      </div>
                      <div className="flex items-center gap-1">
                        <Button
                          type="button"
                          variant="ghost"
                          size="icon"
                          aria-label={`Reprocess ${d.filename}`}
                          onClick={() =>
                            void apiClient
                              .reprocessTenderDocument(tender.id, d.id)
                              .then(() => loadAll())
                          }
                        >
                          <RefreshCw className="h-4 w-4" aria-hidden="true" />
                        </Button>
                        <Button
                          type="button"
                          variant="ghost"
                          size="icon"
                          aria-label={`Delete ${d.filename}`}
                          onClick={() =>
                            void apiClient
                              .deleteTenderDocument(tender.id, d.id)
                              .then(() => loadAll())
                          }
                        >
                          <Trash2 className="h-4 w-4 text-status-error" aria-hidden="true" />
                        </Button>
                      </div>
                    </li>
                  ))}
                </ul>
              )}
            </CardContent>
          </Card>

          <Card className="lg:col-span-6">
            <CardHeader>
              <CardTitle>Extracted Pages</CardTitle>
            </CardHeader>
            <CardContent>
              {!activeDoc ? (
                <p className="text-sm text-ink-muted">
                  Select a tender PDF to inspect extracted pages.
                </p>
              ) : (
                <div className="max-h-[420px] space-y-3 overflow-y-auto">
                  {pages.map((p) => (
                    <div key={p.id} className="rounded-md border border-border p-3">
                      <div className="mb-1 flex items-center justify-between">
                        <span className="font-mono text-xs font-semibold text-navy">
                          Page {p.page_no}
                        </span>
                        <Badge
                          variant={p.ocr_status === "ocr_required" ? "verification" : "matched"}
                        >
                          {p.ocr_status === "ocr_required" ? "OCR Required" : p.extraction_status}
                        </Badge>
                      </div>
                      <pre className="whitespace-pre-wrap font-sans text-xs text-ink">
                        {p.raw_text || "(No digital text extracted on this page)"}
                      </pre>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </div>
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
              setActiveDoc(found);
              void apiClient.getTenderDocumentPages(tender.id, found.id).then(setPages);
            }
          }}
        />
      )}

      {tab === "proposal" && <ProposalWorkspacePanel tenderId={tender.id} />}
    </div>
  );
}
