import * as React from "react";
import {
  AlertTriangle,
  Download,
  FileText,
  History,
  RefreshCw,
  RotateCcw,
  Save,
  ShieldCheck,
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
import type {
  ProposalComplianceMatrixItem,
  ProposalSection,
  ProposalSectionState,
  ProposalWorkspace,
} from "@/types/api";

interface ProposalWorkspacePanelProps {
  tenderId: string;
}

type SubTab = "sections" | "matrix" | "versions";

function sectionStateBadge(state: ProposalSectionState): BadgeVariant {
  switch (state) {
    case "Reviewed":
      return "matched";
    case "Needs Information":
      return "verification";
    case "Ready for Review":
      return "info";
    case "Draft":
      return "neutral";
    default:
      return "neutral";
  }
}

export function ProposalWorkspacePanel({ tenderId }: ProposalWorkspacePanelProps) {
  const [workspace, setWorkspace] = React.useState<ProposalWorkspace | null>(null);
  const [matrix, setMatrix] = React.useState<ProposalComplianceMatrixItem[]>([]);
  const [subTab, setSubTab] = React.useState<SubTab>("sections");
  const [activeKey, setActiveKey] = React.useState<string>("cover_page");

  const [editContent, setEditContent] = React.useState("");
  const [editState, setEditState] = React.useState<ProposalSectionState>("Draft");
  const [versionNote, setVersionNote] = React.useState("");

  const [matrixDrafts, setMatrixDrafts] = React.useState<
    Record<string, { response_text: string; review_state: ProposalSectionState }>
  >({});

  const [loading, setLoading] = React.useState(true);
  const [saving, setSaving] = React.useState(false);
  const [error, setError] = React.useState<string | null>(null);
  const [message, setMessage] = React.useState<string | null>(null);

  const loadAll = React.useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [ws, mx] = await Promise.all([
        apiClient.getProposalWorkspace(tenderId),
        apiClient.getProposalComplianceMatrix(tenderId),
      ]);
      setWorkspace(ws);
      setMatrix(mx);
      const map: Record<string, { response_text: string; review_state: ProposalSectionState }> =
        {};
      for (const item of mx) {
        map[item.requirement_id] = {
          response_text: item.response_text,
          review_state: item.review_state,
        };
      }
      setMatrixDrafts(map);
      if (ws.sections.length > 0) {
        setActiveKey((prev) =>
          ws.sections.some((s) => s.section_key === prev) ? prev : ws.sections[0].section_key
        );
      }
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to load proposal workspace.");
    } finally {
      setLoading(false);
    }
  }, [tenderId]);

  React.useEffect(() => {
    void loadAll();
  }, [loadAll]);

  const activeSection: ProposalSection | null = React.useMemo(() => {
    if (!workspace) return null;
    return workspace.sections.find((s) => s.section_key === activeKey) || null;
  }, [workspace, activeKey]);

  React.useEffect(() => {
    if (activeSection) {
      setEditContent(activeSection.content);
      setEditState(activeSection.state);
    }
  }, [activeSection]);

  async function handleSaveSection(e: React.FormEvent) {
    e.preventDefault();
    if (!activeSection) return;
    setSaving(true);
    setError(null);
    setMessage(null);
    try {
      await apiClient.updateProposalSection(tenderId, activeSection.section_key, {
        content: editContent,
        state: editState,
        expected_edit_version: activeSection.edit_version,
      });
      setMessage(`Saved "${activeSection.title}" (${editState}).`);
      await loadAll();
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to save section.");
    } finally {
      setSaving(false);
    }
  }

  async function handlePopulateTemplates() {
    setSaving(true);
    setError(null);
    setMessage(null);
    try {
      await apiClient.populateProposalTemplates(tenderId);
      setMessage("Populated sections from verified company & tender records.");
      await loadAll();
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to populate templates.");
    } finally {
      setSaving(false);
    }
  }

  async function handleSaveMatrixRow(reqId: string) {
    const draft = matrixDrafts[reqId];
    if (!draft) return;
    setSaving(true);
    setError(null);
    setMessage(null);
    try {
      await apiClient.updateProposalComplianceResponse(tenderId, reqId, draft);
      setMessage("Compliance response saved.");
      await loadAll();
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to save response.");
    } finally {
      setSaving(false);
    }
  }

  async function handleCreateVersion(e: React.FormEvent) {
    e.preventDefault();
    setSaving(true);
    setError(null);
    setMessage(null);
    try {
      const v = await apiClient.createProposalVersion(tenderId, {
        version_note: versionNote.trim() || undefined,
      });
      setVersionNote("");
      setMessage(`Created immutable snapshot v${v.version}.`);
      await loadAll();
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to create version.");
    } finally {
      setSaving(false);
    }
  }

  async function handleRestoreVersion(versionId: string, versionNum: number) {
    setSaving(true);
    setError(null);
    setMessage(null);
    try {
      const restored = await apiClient.restoreProposalVersion(tenderId, versionId);
      setMessage(`Restored v${versionNum} into working draft (saved as v${restored.version}).`);
      await loadAll();
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to restore version.");
    } finally {
      setSaving(false);
    }
  }

  async function handleExportDocx() {
    setSaving(true);
    setError(null);
    try {
      const { blob, filename } = await apiClient.exportProposalDocx(tenderId);
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
      setMessage(`Exported ${filename}.`);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to export DOCX.");
    } finally {
      setSaving(false);
    }
  }

  if (loading || !workspace) {
    return <Skeleton className="h-64 w-full" />;
  }

  const r = workspace.readiness;

  return (
    <div className="space-y-4">
      <Alert variant="warning" title="Proposal Preparation Disclaimer">
        {workspace.advisory_disclaimer}
      </Alert>

      {error && (
        <Alert variant="error" title="Proposal Error">
          {error}
        </Alert>
      )}
      {message && (
        <Alert variant="success" title="Saved">
          {message}
        </Alert>
      )}

      {/* Readiness & Actions Bar */}
      <Card>
        <CardContent className="flex flex-wrap items-center justify-between gap-4 pt-5">
          <div className="flex flex-wrap gap-4 text-xs">
            <div>
              <span className="text-ink-muted">Sections Reviewed: </span>
              <span className="font-semibold text-navy">
                {r.reviewed_count} / {r.total_sections}
              </span>
            </div>
            <div>
              <span className="text-ink-muted">Needs Info: </span>
              <span className="font-semibold text-amber-700">{r.needs_information_count}</span>
            </div>
            <div>
              <span className="text-ink-muted">Placeholders: </span>
              <span className="font-semibold text-navy">{r.unresolved_placeholders}</span>
            </div>
            <div>
              <span className="text-ink-muted">Evidence Linked: </span>
              <span className="font-semibold text-teal">
                {r.requirements_with_evidence} / {r.total_requirements}
              </span>
            </div>
          </div>

          <div className="flex flex-wrap gap-2">
            <Button
              type="button"
              size="sm"
              variant="secondary"
              disabled={saving}
              onClick={() => void handlePopulateTemplates()}
            >
              <RefreshCw className="mr-1.5 h-3.5 w-3.5" aria-hidden="true" />
              Refresh from Verified Data
            </Button>
            <Button
              type="button"
              size="sm"
              disabled={saving}
              onClick={() => void handleExportDocx()}
            >
              <Download className="mr-1.5 h-3.5 w-3.5" aria-hidden="true" />
              Export DOCX
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Sub-tabs */}
      <div className="flex gap-2 border-b border-border">
        {(
          [
            ["sections", `Sections (${workspace.sections.length})`],
            ["matrix", `Compliance Matrix (${matrix.length})`],
            ["versions", `Versions (${workspace.versions.length})`],
          ] as Array<[SubTab, string]>
        ).map(([key, label]) => (
          <button
            key={key}
            type="button"
            onClick={() => setSubTab(key)}
            className={`border-b-2 px-3 py-2 text-sm font-medium ${
              subTab === key
                ? "border-teal text-navy"
                : "border-transparent text-ink-muted hover:text-navy"
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {subTab === "sections" && (
        <div className="grid gap-4 lg:grid-cols-12">
          <Card className="lg:col-span-4">
            <CardHeader className="pb-3">
              <CardTitle className="text-sm text-navy">Proposal Sections</CardTitle>
            </CardHeader>
            <CardContent className="max-h-[540px] space-y-1.5 overflow-y-auto">
              {workspace.sections.map((sec) => (
                <button
                  key={sec.section_key}
                  type="button"
                  onClick={() => setActiveKey(sec.section_key)}
                  className={`w-full rounded-md border p-2.5 text-left text-xs ${
                    sec.section_key === activeKey
                      ? "border-teal bg-teal/5 text-navy"
                      : "border-border bg-white text-ink hover:bg-canvas"
                  }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-medium">{sec.title}</span>
                    <Badge variant={sectionStateBadge(sec.state)}>{sec.state}</Badge>
                  </div>
                </button>
              ))}
            </CardContent>
          </Card>

          <Card className="lg:col-span-8">
            <CardHeader className="pb-3">
              <div className="flex items-center justify-between">
                <CardTitle className="flex items-center gap-2 text-sm text-navy">
                  <FileText className="h-4 w-4 text-teal" aria-hidden="true" />
                  {activeSection?.title || "Select a section"}
                </CardTitle>
                {activeSection && (
                  <Badge variant={sectionStateBadge(activeSection.state)}>
                    {activeSection.state}
                  </Badge>
                )}
              </div>
            </CardHeader>
            <CardContent>
              {activeSection && (
                <form onSubmit={handleSaveSection} className="space-y-3">
                  {activeSection.missing_items_json &&
                    activeSection.missing_items_json.length > 0 && (
                      <div className="rounded-md border border-amber-200 bg-amber-50/70 p-2.5 text-xs text-amber-900">
                        <p className="flex items-center gap-1 font-semibold">
                          <AlertTriangle className="h-3.5 w-3.5" aria-hidden="true" />
                          Missing Information / Placeholders
                        </p>
                        <ul className="mt-1 list-disc pl-4">
                          {activeSection.missing_items_json.map((m, idx) => (
                            <li key={idx}>{m}</li>
                          ))}
                        </ul>
                      </div>
                    )}

                  <div>
                    <Label htmlFor="section-content" className="text-xs">
                      Section Content
                    </Label>
                    <Textarea
                      id="section-content"
                      rows={12}
                      value={editContent}
                      onChange={(e) => setEditContent(e.target.value)}
                      className="mt-1 font-mono text-xs"
                    />
                  </div>

                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <div className="flex items-center gap-2">
                      <Label htmlFor="section-state" className="text-xs">
                        Review State
                      </Label>
                      <select
                        id="section-state"
                        value={editState}
                        onChange={(e) => setEditState(e.target.value as ProposalSectionState)}
                        className="rounded-md border border-border bg-white px-2.5 py-1.5 text-xs text-ink"
                      >
                        <option value="Not Started">Not Started</option>
                        <option value="Draft">Draft</option>
                        <option value="Needs Information">Needs Information</option>
                        <option value="Ready for Review">Ready for Review</option>
                        <option value="Reviewed">Reviewed</option>
                      </select>
                    </div>

                    <Button type="submit" disabled={saving}>
                      <Save className="mr-1.5 h-3.5 w-3.5" aria-hidden="true" />
                      {saving ? "Saving..." : "Save Section"}
                    </Button>
                  </div>
                </form>
              )}
            </CardContent>
          </Card>
        </div>
      )}

      {subTab === "matrix" && (
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="flex items-center gap-2 text-sm text-navy">
              <ShieldCheck className="h-4 w-4 text-teal" aria-hidden="true" />
              Compliance Response Matrix
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            {matrix.length === 0 ? (
              <p className="text-sm text-ink-muted">
                No extracted tender requirements available yet.
              </p>
            ) : (
              matrix.map((item) => {
                const draft = matrixDrafts[item.requirement_id] || {
                  response_text: item.response_text,
                  review_state: item.review_state,
                };
                return (
                  <div
                    key={item.requirement_id}
                    className="space-y-2 rounded-lg border border-border p-3.5"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="font-mono text-xs font-semibold text-navy">
                        {item.category} · Page {item.page_no || "N/A"} · Mandatory:{" "}
                        {item.mandatory}
                      </span>
                      <Badge variant={item.compliance_status === "Matched" ? "matched" : "verification"}>
                        Compliance: {item.compliance_status || "Not Assessed"}
                      </Badge>
                    </div>
                    <p className="text-sm text-ink">{item.requirement_text}</p>
                    <p className="text-xs text-ink-muted">
                      Linked Evidence:{" "}
                      {item.linked_evidence_filenames.join(", ") || "None linked"}
                    </p>
                    <Textarea
                      aria-label={`Proposal response for ${item.requirement_id}`}
                      rows={2}
                      value={draft.response_text}
                      onChange={(e) =>
                        setMatrixDrafts((prev) => ({
                          ...prev,
                          [item.requirement_id]: {
                            ...draft,
                            response_text: e.target.value,
                          },
                        }))
                      }
                      placeholder="Draft proposal response for this requirement..."
                    />
                    <div className="flex items-center justify-between">
                      <select
                        aria-label={`Review state for ${item.requirement_id}`}
                        value={draft.review_state}
                        onChange={(e) =>
                          setMatrixDrafts((prev) => ({
                            ...prev,
                            [item.requirement_id]: {
                              ...draft,
                              review_state: e.target.value as ProposalSectionState,
                            },
                          }))
                        }
                        className="rounded-md border border-border bg-white px-2.5 py-1 text-xs"
                      >
                        <option value="Not Started">Not Started</option>
                        <option value="Draft">Draft</option>
                        <option value="Needs Information">Needs Information</option>
                        <option value="Ready for Review">Ready for Review</option>
                        <option value="Reviewed">Reviewed</option>
                      </select>
                      <Button
                        type="button"
                        size="sm"
                        disabled={saving}
                        onClick={() => void handleSaveMatrixRow(item.requirement_id)}
                      >
                        Save Response
                      </Button>
                    </div>
                  </div>
                );
              })
            )}
          </CardContent>
        </Card>
      )}

      {subTab === "versions" && (
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="flex items-center gap-2 text-sm text-navy">
              <History className="h-4 w-4 text-teal" aria-hidden="true" />
              Immutable Draft Versions
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <form onSubmit={handleCreateVersion} className="flex flex-wrap gap-2">
              <Input
                value={versionNote}
                onChange={(e) => setVersionNote(e.target.value)}
                placeholder="Version snapshot note (e.g., Technical review complete)..."
                className="flex-1"
              />
              <Button type="submit" disabled={saving}>
                Create Version Snapshot
              </Button>
            </form>

            <div className="space-y-2">
              {workspace.versions.map((v) => (
                <div
                  key={v.id}
                  className="flex flex-wrap items-center justify-between gap-2 rounded-md border border-border p-3 text-xs"
                >
                  <div>
                    <p className="font-semibold text-navy">
                      v{v.version} — {v.title}
                    </p>
                    <p className="text-ink-muted">
                      {v.version_note || "Snapshot"} · {new Date(v.created_at).toLocaleString()}
                    </p>
                  </div>
                  <Button
                    type="button"
                    size="sm"
                    variant="secondary"
                    disabled={saving}
                    onClick={() => void handleRestoreVersion(v.id, v.version)}
                  >
                    <RotateCcw className="mr-1 h-3.5 w-3.5" aria-hidden="true" />
                    Restore
                  </Button>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
