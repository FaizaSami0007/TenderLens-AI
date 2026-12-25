import * as React from "react";
import { useSearchParams } from "react-router-dom";
import {
  AlertTriangle,
  CheckCircle2,
  Clock,
  FileCheck2,
  History,
  Link2,
  Search,
  ShieldAlert,
  ShieldCheck,
  Trash2,
} from "lucide-react";
import { Alert } from "@/components/ui/alert";
import { Badge, type BadgeVariant } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { EmptyState } from "@/components/ui/empty-state";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { Textarea } from "@/components/ui/textarea";
import { apiClient, ApiClientError } from "@/lib/api/client";
import type {
  CandidateEvidence,
  CompanyDocument,
  ComplianceAuditEntry,
  ComplianceStatus,
  RequirementEvidenceLink,
  Tender,
  TenderComplianceOverview,
  TenderComplianceOverviewItem,
} from "@/types/api";

function complianceBadgeVariant(status: ComplianceStatus | null): BadgeVariant {
  switch (status) {
    case "Matched":
      return "matched";
    case "Gap Identified":
      return "gap";
    case "Needs Verification":
      return "verification";
    default:
      return "neutral";
  }
}

export function ComplianceCenterPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const initialTenderId = searchParams.get("tenderId") || "";

  const [tenders, setTenders] = React.useState<Tender[]>([]);
  const [selectedTenderId, setSelectedTenderId] = React.useState(initialTenderId);
  const [overview, setOverview] = React.useState<TenderComplianceOverview | null>(null);
  const [companyDocs, setCompanyDocs] = React.useState<CompanyDocument[]>([]);
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState<string | null>(null);

  const [searchQuery, setSearchQuery] = React.useState("");
  const [categoryFilter, setCategoryFilter] = React.useState("");
  const [statusFilter, setStatusFilter] = React.useState("");

  const [selectedReqId, setSelectedReqId] = React.useState<string | null>(null);
  const [candidates, setCandidates] = React.useState<CandidateEvidence[]>([]);
  const [linkedEvidence, setLinkedEvidence] = React.useState<RequirementEvidenceLink[]>([]);
  const [auditHistory, setAuditHistory] = React.useState<ComplianceAuditEntry[]>([]);
  const [detailLoading, setDetailLoading] = React.useState(false);

  const [manualDocId, setManualDocId] = React.useState("");
  const [linkRationale, setLinkRationale] = React.useState("");
  const [decisionStatus, setDecisionStatus] = React.useState<ComplianceStatus>("Needs Verification");
  const [reviewerNotes, setReviewerNotes] = React.useState("");
  const [gapReason, setGapReason] = React.useState("");
  const [verificationReason, setVerificationReason] = React.useState("");
  const [saving, setSaving] = React.useState(false);
  const [actionMessage, setActionMessage] = React.useState<string | null>(null);

  const loadInitial = React.useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [tenderResp, docsResp] = await Promise.all([
        apiClient.listTenders({ include_archived: false }),
        apiClient.listCompanyDocuments(1, 100),
      ]);
      setTenders(tenderResp.items);
      setCompanyDocs(docsResp.items);
      const targetTenderId =
        initialTenderId && tenderResp.items.some((t) => t.id === initialTenderId)
          ? initialTenderId
          : tenderResp.items[0]?.id || "";
      setSelectedTenderId(targetTenderId);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to load compliance workspace.");
    } finally {
      setLoading(false);
    }
  }, [initialTenderId]);

  React.useEffect(() => {
    void loadInitial();
  }, [loadInitial]);

  const loadOverview = React.useCallback(async (tenderId: string) => {
    if (!tenderId) {
      setOverview(null);
      return;
    }
    setError(null);
    try {
      const data = await apiClient.getTenderComplianceOverview(tenderId);
      setOverview(data);
      setSelectedReqId((prev) =>
        prev && data.items.some((i) => i.requirement_id === prev)
          ? prev
          : data.items[0]?.requirement_id || null
      );
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to load compliance overview.");
    }
  }, []);

  React.useEffect(() => {
    if (selectedTenderId) {
      setSearchParams({ tenderId: selectedTenderId }, { replace: true });
      void loadOverview(selectedTenderId);
    }
  }, [selectedTenderId, loadOverview, setSearchParams]);

  const loadRequirementDetail = React.useCallback(async (reqId: string | null) => {
    if (!reqId) {
      setCandidates([]);
      setLinkedEvidence([]);
      setAuditHistory([]);
      return;
    }
    setDetailLoading(true);
    try {
      const [cand, ev, hist] = await Promise.all([
        apiClient.getRequirementCandidates(reqId),
        apiClient.listRequirementEvidence(reqId),
        apiClient.getRequirementAuditHistory(reqId),
      ]);
      setCandidates(cand);
      setLinkedEvidence(ev);
      setAuditHistory(hist);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to load requirement details.");
    } finally {
      setDetailLoading(false);
    }
  }, []);

  React.useEffect(() => {
    void loadRequirementDetail(selectedReqId);
  }, [selectedReqId, loadRequirementDetail]);

  const selectedItem: TenderComplianceOverviewItem | null = React.useMemo(() => {
    if (!overview || !selectedReqId) return null;
    return overview.items.find((i) => i.requirement_id === selectedReqId) || null;
  }, [overview, selectedReqId]);

  React.useEffect(() => {
    if (selectedItem) {
      setDecisionStatus(selectedItem.compliance_status || "Needs Verification");
      setReviewerNotes(selectedItem.reviewer_notes || "");
      setGapReason("");
      setVerificationReason("");
    }
  }, [selectedItem]);

  const categories = React.useMemo(() => {
    if (!overview) return [];
    return Array.from(new Set(overview.items.map((i) => i.category))).sort();
  }, [overview]);

  const filteredItems = React.useMemo(() => {
    if (!overview) return [];
    return overview.items.filter((item) => {
      if (categoryFilter && item.category !== categoryFilter) return false;
      if (statusFilter === "Not Assessed" && item.compliance_status !== null) return false;
      if (
        statusFilter &&
        statusFilter !== "Not Assessed" &&
        item.compliance_status !== statusFilter
      ) {
        return false;
      }
      if (
        searchQuery.trim() &&
        !item.requirement_text.toLowerCase().includes(searchQuery.trim().toLowerCase())
      ) {
        return false;
      }
      return true;
    });
  }, [overview, categoryFilter, statusFilter, searchQuery]);

  async function handleAttachEvidence(docId: string) {
    if (!selectedReqId || !docId) return;
    setSaving(true);
    setError(null);
    setActionMessage(null);
    try {
      await apiClient.attachRequirementEvidence(
        selectedReqId,
        docId,
        linkRationale.trim() || undefined
      );
      setLinkRationale("");
      setManualDocId("");
      setActionMessage("Evidence linked for human review.");
      await Promise.all([loadOverview(selectedTenderId), loadRequirementDetail(selectedReqId)]);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Could not attach evidence.");
    } finally {
      setSaving(false);
    }
  }

  async function handleRemoveEvidence(linkId: string) {
    if (!selectedReqId) return;
    setSaving(true);
    setError(null);
    setActionMessage(null);
    try {
      await apiClient.removeRequirementEvidence(selectedReqId, linkId);
      setActionMessage("Evidence link removed and recorded in audit trail.");
      await Promise.all([loadOverview(selectedTenderId), loadRequirementDetail(selectedReqId)]);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Could not remove evidence link.");
    } finally {
      setSaving(false);
    }
  }

  async function handleSaveAssessment(e: React.FormEvent) {
    e.preventDefault();
    if (!selectedReqId) return;
    setSaving(true);
    setError(null);
    setActionMessage(null);
    try {
      await apiClient.assessRequirementCompliance(selectedReqId, {
        status: decisionStatus,
        reviewer_notes: reviewerNotes.trim() || null,
        gap_reason: gapReason.trim() || null,
        verification_reason: verificationReason.trim() || null,
      });
      setActionMessage(`Compliance status saved as "${decisionStatus}" with audit log.`);
      await Promise.all([loadOverview(selectedTenderId), loadRequirementDetail(selectedReqId)]);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to save compliance decision.");
    } finally {
      setSaving(false);
    }
  }

  if (loading) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-10 w-64" />
        <Skeleton className="h-32 w-full" />
        <Skeleton className="h-64 w-full" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-[#172B4D]">
            Evidence Matching & Compliance Center
          </h1>
          <p className="mt-1 text-sm text-[#667085]">
            Review tender requirements against company evidence, identify gaps, and maintain a
            human-verified audit trail.
          </p>
        </div>

        <div className="w-full sm:w-80">
          <Label htmlFor="tender-select" className="text-xs font-medium text-[#667085]">
            Active Tender Workspace
          </Label>
          <select
            id="tender-select"
            value={selectedTenderId}
            onChange={(e) => setSelectedTenderId(e.target.value)}
            className="mt-1 w-full rounded-md border border-[#E4E7EC] bg-white px-3 py-2 text-sm text-[#243247] focus:border-[#168C85] focus:outline-none"
          >
            {tenders.length === 0 ? (
              <option value="">No tenders available</option>
            ) : (
              tenders.map((t) => (
                <option key={t.id} value={t.id}>
                  {t.title} {t.reference_no ? `(${t.reference_no})` : ""}
                </option>
              ))
            )}
          </select>
        </div>
      </div>

      <Alert variant="warning" title="Advisory Decision-Support Notice">
        {overview?.advisory_disclaimer ||
          "Internal workflow & evidence-review indicator only. Does not represent official procurement eligibility, legal compliance, or tender-winning probability."}
      </Alert>

      {error && (
        <Alert variant="error" title="Action Required">
          {error}
        </Alert>
      )}
      {actionMessage && (
        <Alert variant="success" title="Updated">
          {actionMessage}
        </Alert>
      )}

      {!selectedTenderId ? (
        <EmptyState
          icon={<ShieldCheck className="h-5 w-5" />}
          title="No tender selected"
          description="Create a tender workspace and extract requirements before reviewing compliance."
        />
      ) : (
        <>
          {overview && (
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
              <Card>
                <CardContent className="pt-5">
                  <p className="text-xs font-medium uppercase text-[#667085]">Requirements</p>
                  <p className="mt-1 text-2xl font-bold text-[#172B4D]">
                    {overview.total_requirements}
                  </p>
                </CardContent>
              </Card>
              <Card>
                <CardContent className="pt-5">
                  <p className="text-xs font-medium uppercase text-[#168C85]">Matched (Reviewed)</p>
                  <p className="mt-1 text-2xl font-bold text-[#168C85]">
                    {overview.matched_count}
                  </p>
                </CardContent>
              </Card>
              <Card>
                <CardContent className="pt-5">
                  <p className="text-xs font-medium uppercase text-[#D9534F]">Gap Identified</p>
                  <p className="mt-1 text-2xl font-bold text-[#D9534F]">
                    {overview.gap_identified_count}
                  </p>
                </CardContent>
              </Card>
              <Card>
                <CardContent className="pt-5">
                  <p className="text-xs font-medium uppercase text-[#D69E36]">Needs Verification</p>
                  <p className="mt-1 text-2xl font-bold text-[#D69E36]">
                    {overview.needs_verification_count + overview.not_assessed_count}
                  </p>
                </CardContent>
              </Card>
              <Card>
                <CardContent className="pt-5">
                  <p className="text-xs font-medium uppercase text-[#667085]">
                    Review Completeness
                  </p>
                  <p className="mt-1 text-2xl font-bold text-[#172B4D]">
                    {overview.workflow_completeness_pct}%
                  </p>
                </CardContent>
              </Card>
            </div>
          )}

          <div className="grid gap-6 lg:grid-cols-12">
            {/* Left column: Requirement checklist & filters */}
            <div className="space-y-4 lg:col-span-5">
              <Card>
                <CardHeader className="pb-3">
                  <CardTitle className="text-base text-[#172B4D]">
                    Requirements Checklist
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-3">
                  <div className="relative">
                    <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-[#667085]" />
                    <Input
                      value={searchQuery}
                      onChange={(e) => setSearchQuery(e.target.value)}
                      placeholder="Filter requirements..."
                      className="pl-9"
                    />
                  </div>
                  <div className="grid grid-cols-2 gap-2">
                    <select
                      aria-label="Filter by category"
                      value={categoryFilter}
                      onChange={(e) => setCategoryFilter(e.target.value)}
                      className="rounded-md border border-[#E4E7EC] bg-white px-2.5 py-1.5 text-xs text-[#243247]"
                    >
                      <option value="">All Categories</option>
                      {categories.map((c) => (
                        <option key={c} value={c}>
                          {c}
                        </option>
                      ))}
                    </select>
                    <select
                      aria-label="Filter by compliance status"
                      value={statusFilter}
                      onChange={(e) => setStatusFilter(e.target.value)}
                      className="rounded-md border border-[#E4E7EC] bg-white px-2.5 py-1.5 text-xs text-[#243247]"
                    >
                      <option value="">All Statuses</option>
                      <option value="Matched">Matched</option>
                      <option value="Gap Identified">Gap Identified</option>
                      <option value="Needs Verification">Needs Verification</option>
                      <option value="Not Assessed">Not Assessed</option>
                    </select>
                  </div>

                  {filteredItems.length === 0 ? (
                    <EmptyState
                      icon={<FileCheck2 className="h-5 w-5" />}
                      title="No requirements match filters"
                      description="Run AI requirement extraction in the Tender Workspace or adjust filters."
                    />
                  ) : (
                    <div className="max-h-[560px] space-y-2 overflow-y-auto pr-1">
                      {filteredItems.map((item) => {
                        const isSelected = item.requirement_id === selectedReqId;
                        return (
                          <button
                            key={item.requirement_id}
                            type="button"
                            onClick={() => setSelectedReqId(item.requirement_id)}
                            className={`w-full rounded-lg border p-3 text-left transition-colors ${
                              isSelected
                                ? "border-[#168C85] bg-[#168C85]/5"
                                : "border-[#E4E7EC] bg-white hover:bg-[#F5F7FA]"
                            }`}
                          >
                            <div className="flex flex-wrap items-center justify-between gap-2">
                              <span className="rounded bg-[#F5F7FA] px-2 py-0.5 font-mono text-[11px] font-medium text-[#172B4D]">
                                {item.category}
                              </span>
                              <Badge variant={complianceBadgeVariant(item.compliance_status)}>
                                {item.compliance_status || "Not Assessed"}
                              </Badge>
                            </div>
                            <p className="mt-2 line-clamp-2 text-sm text-[#243247]">
                              {item.requirement_text}
                            </p>
                            <div className="mt-2 flex items-center justify-between text-xs text-[#667085]">
                              <span>
                                {item.page_no ? `Page ${item.page_no}` : "Page N/A"} · Evidence:{" "}
                                {item.evidence_count}
                              </span>
                              <span>{item.review_status}</span>
                            </div>
                          </button>
                        );
                      })}
                    </div>
                  )}
                </CardContent>
              </Card>
            </div>

            {/* Right column: Detail, candidates, linked evidence, review & audit */}
            <div className="space-y-4 lg:col-span-7">
              {!selectedItem ? (
                <Card>
                  <CardContent className="py-12">
                    <EmptyState
                      icon={<ShieldCheck className="h-5 w-5" />}
                      title="Select a requirement"
                      description="Choose a requirement from the checklist to inspect candidate evidence and record a review decision."
                    />
                  </CardContent>
                </Card>
              ) : (
                <>
                  <Card>
                    <CardHeader className="pb-3">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <CardTitle className="text-base text-[#172B4D]">
                          Requirement Details
                        </CardTitle>
                        <Badge variant={complianceBadgeVariant(selectedItem.compliance_status)}>
                          {selectedItem.compliance_status || "Not Assessed"}
                        </Badge>
                      </div>
                    </CardHeader>
                    <CardContent className="space-y-3">
                      <p className="text-sm font-medium text-[#243247]">
                        {selectedItem.requirement_text}
                      </p>
                      {selectedItem.source_quote && (
                        <blockquote className="rounded border-l-2 border-[#168C85] bg-[#F5F7FA] px-3 py-2 text-xs text-[#667085]">
                          &ldquo;{selectedItem.source_quote}&rdquo;{" "}
                          {selectedItem.page_no && (
                            <span className="font-mono font-semibold text-[#172B4D]">
                              (Page {selectedItem.page_no})
                            </span>
                          )}
                        </blockquote>
                      )}
                    </CardContent>
                  </Card>

                  {/* Linked Evidence */}
                  <Card>
                    <CardHeader className="pb-3">
                      <CardTitle className="flex items-center gap-2 text-base text-[#172B4D]">
                        <Link2 className="h-4 w-4 text-[#168C85]" />
                        Linked Company Evidence ({linkedEvidence.length})
                      </CardTitle>
                    </CardHeader>
                    <CardContent className="space-y-3">
                      {detailLoading ? (
                        <Skeleton className="h-20 w-full" />
                      ) : linkedEvidence.length === 0 ? (
                        <p className="text-sm text-[#667085]">
                          No company evidence linked yet. Attach a candidate below or select from
                          your Company Documents.
                        </p>
                      ) : (
                        <div className="space-y-2">
                          {linkedEvidence.map((ev) => (
                            <div
                              key={ev.id}
                              className="flex items-center justify-between gap-3 rounded-lg border border-[#E4E7EC] bg-[#F5F7FA]/60 p-3"
                            >
                              <div className="min-w-0">
                                <p className="truncate text-sm font-medium text-[#172B4D]">
                                  {ev.document_filename || "Unknown document"}
                                </p>
                                <p className="text-xs text-[#667085]">
                                  {ev.document_type || "Document"} · Status:{" "}
                                  {ev.document_status || "Pending"}
                                  {ev.expiry_date
                                    ? ` · Expires: ${ev.expiry_date} (${ev.expiry_date_source || "user_supplied"})`
                                    : ""}
                                </p>
                                {ev.rationale && (
                                  <p className="mt-1 text-xs text-[#243247]">
                                    Note: {ev.rationale}
                                  </p>
                                )}
                              </div>
                              <Button
                                type="button"
                                variant="secondary"
                                size="sm"
                                disabled={saving}
                                onClick={() => void handleRemoveEvidence(ev.id)}
                              >
                                <Trash2 className="mr-1 h-3.5 w-3.5" />
                                Remove
                              </Button>
                            </div>
                          ))}
                        </div>
                      )}

                      {/* Manual attach */}
                      <div className="mt-3 grid gap-2 border-t border-[#E4E7EC] pt-3 sm:grid-cols-12">
                        <div className="sm:col-span-5">
                          <select
                            aria-label="Select company document to attach"
                            value={manualDocId}
                            onChange={(e) => setManualDocId(e.target.value)}
                            className="w-full rounded-md border border-[#E4E7EC] bg-white px-2.5 py-2 text-xs text-[#243247]"
                          >
                            <option value="">Attach company document...</option>
                            {companyDocs.map((d) => (
                              <option key={d.id} value={d.id}>
                                {d.filename} ({d.document_type})
                              </option>
                            ))}
                          </select>
                        </div>
                        <div className="sm:col-span-5">
                          <Input
                            value={linkRationale}
                            onChange={(e) => setLinkRationale(e.target.value)}
                            placeholder="Optional link rationale..."
                            className="h-9 text-xs"
                          />
                        </div>
                        <div className="sm:col-span-2">
                          <Button
                            type="button"
                            size="sm"
                            className="w-full"
                            disabled={!manualDocId || saving}
                            onClick={() => void handleAttachEvidence(manualDocId)}
                          >
                            Attach
                          </Button>
                        </div>
                      </div>
                    </CardContent>
                  </Card>

                  {/* Candidate Evidence Suggestions */}
                  <Card>
                    <CardHeader className="pb-3">
                      <CardTitle className="flex items-center gap-2 text-base text-[#172B4D]">
                        <AlertTriangle className="h-4 w-4 text-[#D69E36]" />
                        Candidate Evidence Suggestions
                      </CardTitle>
                    </CardHeader>
                    <CardContent className="space-y-2">
                      <p className="text-xs text-[#667085]">
                        Potentially relevant evidence — human review required. Deterministic
                        keyword and category suggestions do not verify compliance.
                      </p>
                      {candidates.length === 0 ? (
                        <p className="text-sm text-[#667085]">
                          No strong deterministic candidates found in uploaded company documents.
                        </p>
                      ) : (
                        candidates.map((cand) => {
                          const alreadyLinked = linkedEvidence.some(
                            (l) => l.company_document_id === cand.company_document_id
                          );
                          return (
                            <div
                              key={cand.company_document_id}
                              className="flex flex-col justify-between gap-2 rounded-lg border border-[#E4E7EC] p-3 sm:flex-row sm:items-center"
                            >
                              <div>
                                <div className="flex items-center gap-2">
                                  <span className="text-sm font-medium text-[#172B4D]">
                                    {cand.filename}
                                  </span>
                                  <Badge variant="info">Score {cand.relevance_score}</Badge>
                                  {cand.expiry_warning && (
                                    <Badge variant="verification">{cand.expiry_warning}</Badge>
                                  )}
                                </div>
                                <p className="mt-1 text-xs text-[#667085]">
                                  {cand.document_type} · Signals:{" "}
                                  {cand.matched_signals.join(", ") || "None"}
                                  {cand.matched_pages.length > 0
                                    ? ` · Pages: ${cand.matched_pages.join(", ")}`
                                    : ""}
                                </p>
                              </div>
                              <Button
                                type="button"
                                size="sm"
                                variant={alreadyLinked ? "secondary" : "primary"}
                                disabled={alreadyLinked || saving}
                                onClick={() => void handleAttachEvidence(cand.company_document_id)}
                              >
                                {alreadyLinked ? "Linked" : "Attach Evidence"}
                              </Button>
                            </div>
                          );
                        })
                      )}
                    </CardContent>
                  </Card>

                  {/* Human Review Decision Form */}
                  <Card>
                    <CardHeader className="pb-3">
                      <CardTitle className="flex items-center gap-2 text-base text-[#172B4D]">
                        <CheckCircle2 className="h-4 w-4 text-[#168C85]" />
                        Human Compliance Review Decision
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <form onSubmit={handleSaveAssessment} className="space-y-3">
                        <div className="grid grid-cols-3 gap-2">
                          {(["Matched", "Gap Identified", "Needs Verification"] as const).map(
                            (st) => (
                              <button
                                key={st}
                                type="button"
                                onClick={() => setDecisionStatus(st)}
                                className={`rounded-md border px-3 py-2 text-xs font-semibold transition-colors ${
                                  decisionStatus === st
                                    ? "border-[#168C85] bg-[#168C85] text-white"
                                    : "border-[#E4E7EC] bg-white text-[#243247] hover:bg-[#F5F7FA]"
                                }`}
                              >
                                {st}
                              </button>
                            )
                          )}
                        </div>

                        <div>
                          <Label htmlFor="reviewer-notes" className="text-xs">
                            Reviewer Notes{" "}
                            {decisionStatus === "Matched"
                              ? "(Required to mark Matched)"
                              : "(Recommended)"}
                          </Label>
                          <Textarea
                            id="reviewer-notes"
                            rows={3}
                            value={reviewerNotes}
                            onChange={(e) => setReviewerNotes(e.target.value)}
                            placeholder="Explain why linked evidence satisfies, lacks, or needs verification for this requirement..."
                            className="mt-1"
                          />
                        </div>

                        {decisionStatus === "Gap Identified" && (
                          <div>
                            <Label htmlFor="gap-reason" className="text-xs">
                              Gap Reason
                            </Label>
                            <Input
                              id="gap-reason"
                              value={gapReason}
                              onChange={(e) => setGapReason(e.target.value)}
                              placeholder="e.g., Missing valid NTN registration certificate"
                              className="mt-1"
                            />
                          </div>
                        )}

                        {decisionStatus === "Needs Verification" && (
                          <div>
                            <Label htmlFor="verification-reason" className="text-xs">
                              Verification Reason
                            </Label>
                            <Input
                              id="verification-reason"
                              value={verificationReason}
                              onChange={(e) => setVerificationReason(e.target.value)}
                              placeholder="e.g., Expiry date needs confirmation against original certificate"
                              className="mt-1"
                            />
                          </div>
                        )}

                        <div className="flex items-center justify-between pt-1">
                          <span className="flex items-center gap-1 text-xs text-[#667085]">
                            <ShieldAlert className="h-3.5 w-3.5" />
                            Human decision is logged to the append-only audit trail.
                          </span>
                          <Button type="submit" disabled={saving}>
                            {saving ? "Saving..." : "Save Review Decision"}
                          </Button>
                        </div>
                      </form>
                    </CardContent>
                  </Card>

                  {/* Audit History */}
                  <Card>
                    <CardHeader className="pb-3">
                      <CardTitle className="flex items-center gap-2 text-base text-[#172B4D]">
                        <History className="h-4 w-4 text-[#667085]" />
                        Assessment Audit History ({auditHistory.length})
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      {auditHistory.length === 0 ? (
                        <p className="text-sm text-[#667085]">No assessment changes recorded yet.</p>
                      ) : (
                        <div className="space-y-2">
                          {auditHistory.map((entry) => (
                            <div
                              key={entry.id}
                              className="rounded-md border border-[#E4E7EC] px-3 py-2 text-xs"
                            >
                              <div className="flex items-center justify-between text-[#172B4D]">
                                <span className="font-semibold">
                                  {entry.previous_status
                                    ? `${entry.previous_status} → ${entry.new_status}`
                                    : `Initial: ${entry.new_status}`}
                                </span>
                                <span className="flex items-center gap-1 text-[#667085]">
                                  <Clock className="h-3 w-3" />
                                  {new Date(entry.created_at).toLocaleString()}
                                </span>
                              </div>
                              {entry.reason_or_note && (
                                <p className="mt-1 text-[#243247]">{entry.reason_or_note}</p>
                              )}
                              {entry.evidence_change_summary && (
                                <p className="mt-0.5 font-mono text-[11px] text-[#667085]">
                                  {entry.evidence_change_summary}
                                </p>
                              )}
                            </div>
                          ))}
                        </div>
                      )}
                    </CardContent>
                  </Card>
                </>
              )}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
