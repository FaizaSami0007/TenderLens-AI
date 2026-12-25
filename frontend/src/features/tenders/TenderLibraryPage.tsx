import * as React from "react";
import { Link } from "react-router-dom";
import { Archive, FolderKanban, Plus, Search, Trash2 } from "lucide-react";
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
import { useAuth } from "@/lib/auth/auth-context";
import type { Tender } from "@/types/api";

function tenderStatusBadge(status: string): BadgeVariant {
  switch (status) {
    case "Completed":
      return "matched";
    case "Failed":
      return "gap";
    case "Archived":
      return "neutral";
    default:
      return "info";
  }
}

export function TenderLibraryPage() {
  const { user } = useAuth();
  const canMutate = user?.role !== "Reviewer";

  const [tenders, setTenders] = React.useState<Tender[]>([]);
  const [total, setTotal] = React.useState(0);
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState<string | null>(null);

  const [search, setSearch] = React.useState("");
  const [statusFilter, setStatusFilter] = React.useState("");
  const [sortBy, setSortBy] = React.useState<"created_at" | "submission_deadline">("created_at");
  const [includeArchived, setIncludeArchived] = React.useState(false);

  const [showCreate, setShowCreate] = React.useState(false);
  const [title, setTitle] = React.useState("");
  const [referenceNo, setReferenceNo] = React.useState("");
  const [authority, setAuthority] = React.useState("");
  const [jurisdiction, setJurisdiction] = React.useState("");
  const [description, setDescription] = React.useState("");
  const [creating, setCreating] = React.useState(false);
  const [createError, setCreateError] = React.useState<string | null>(null);

  const loadTenders = React.useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await apiClient.listTenders({
        q: search.trim() || undefined,
        status: statusFilter || undefined,
        include_archived: includeArchived,
        sort_by: sortBy,
        sort_dir: sortBy === "submission_deadline" ? "asc" : "desc",
      });
      setTenders(res.items);
      setTotal(res.total);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Unable to load tenders.");
    } finally {
      setLoading(false);
    }
  }, [search, statusFilter, includeArchived, sortBy]);

  React.useEffect(() => {
    void loadTenders();
  }, [loadTenders]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setCreateError(null);
    if (title.trim().length < 2 || authority.trim().length < 2 || jurisdiction.trim().length < 2) {
      setCreateError("Title, procuring authority, and jurisdiction are required.");
      return;
    }
    setCreating(true);
    try {
      const created = await apiClient.createTender({
        title: title.trim(),
        reference_no: referenceNo.trim() || null,
        authority: authority.trim(),
        jurisdiction: jurisdiction.trim(),
        description: description.trim() || null,
      });
      setTenders((prev) => [created, ...prev]);
      setTotal((t) => t + 1);
      setShowCreate(false);
      setTitle("");
      setReferenceNo("");
      setAuthority("");
      setJurisdiction("");
      setDescription("");
    } catch (err) {
      setCreateError(err instanceof ApiClientError ? err.message : "Unable to create tender.");
    } finally {
      setCreating(false);
    }
  };

  const handleArchive = async (tender: Tender) => {
    try {
      const updated = await apiClient.archiveTender(tender.id);
      setTenders((prev) =>
        includeArchived
          ? prev.map((t) => (t.id === updated.id ? updated : t))
          : prev.filter((t) => t.id !== updated.id)
      );
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Unable to archive tender.");
    }
  };

  const handleDelete = async (tender: Tender) => {
    try {
      await apiClient.deleteTender(tender.id);
      setTenders((prev) => prev.filter((t) => t.id !== tender.id));
      setTotal((t) => Math.max(0, t - 1));
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Unable to delete tender.");
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-navy text-white">
            <FolderKanban className="h-5 w-5 text-teal" aria-hidden="true" />
          </div>
          <div>
            <h2 className="text-xl font-semibold text-navy">Tender Library</h2>
            <p className="text-sm text-ink-muted">
              Organize procurement tenders with explicit authority and jurisdiction ({total}).
            </p>
          </div>
        </div>

        {canMutate && (
          <Button type="button" onClick={() => setShowCreate((s) => !s)}>
            <Plus className="h-4 w-4" aria-hidden="true" />
            New Tender
          </Button>
        )}
      </div>

      {showCreate && canMutate && (
        <Card>
          <CardHeader>
            <CardTitle>Create Tender Workspace</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleCreate} className="space-y-4" noValidate>
              {createError && <Alert variant="error">{createError}</Alert>}
              <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                <div className="space-y-1.5 md:col-span-2">
                  <Label htmlFor="t-title" requiredMark>
                    Tender title
                  </Label>
                  <Input
                    id="t-title"
                    placeholder="e.g. Cloud Migration Services RFP"
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                    required
                  />
                </div>
                <div className="space-y-1.5">
                  <Label htmlFor="t-ref">Reference number</Label>
                  <Input
                    id="t-ref"
                    placeholder="Optional (e.g. RFP-2026-01)"
                    value={referenceNo}
                    onChange={(e) => setReferenceNo(e.target.value)}
                  />
                </div>
                <div className="space-y-1.5">
                  <Label htmlFor="t-auth" requiredMark>
                    Procuring authority
                  </Label>
                  <Input
                    id="t-auth"
                    placeholder="e.g. Federal PPRA / KPPRA / Punjab PPRA"
                    value={authority}
                    onChange={(e) => setAuthority(e.target.value)}
                    required
                  />
                </div>
                <div className="space-y-1.5">
                  <Label htmlFor="t-jur" requiredMark>
                    Jurisdiction
                  </Label>
                  <Input
                    id="t-jur"
                    placeholder="e.g. Federal / Khyber Pakhtunkhwa / Punjab"
                    value={jurisdiction}
                    onChange={(e) => setJurisdiction(e.target.value)}
                    required
                  />
                </div>
                <div className="space-y-1.5 md:col-span-2">
                  <Label htmlFor="t-desc">Description</Label>
                  <Textarea
                    id="t-desc"
                    placeholder="Optional summary notes"
                    value={description}
                    onChange={(e) => setDescription(e.target.value)}
                  />
                </div>
              </div>
              <div className="flex justify-end gap-2">
                <Button type="button" variant="secondary" onClick={() => setShowCreate(false)}>
                  Cancel
                </Button>
                <Button type="submit" isLoading={creating}>
                  {creating ? "Creating..." : "Create Tender"}
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>
      )}

      {/* Search & Filter Toolbar */}
      <Card>
        <CardContent className="flex flex-col gap-3 pt-5 md:flex-row md:items-center">
          <div className="relative flex-1">
            <Search
              className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-ink-muted"
              aria-hidden="true"
            />
            <Input
              aria-label="Search tenders"
              placeholder="Search by title or reference number..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="pl-9"
            />
          </div>
          <select
            aria-label="Filter by status"
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="h-10 rounded-md border border-border bg-surface px-3 text-sm text-ink"
          >
            <option value="">All statuses</option>
            <option value="Draft">Draft</option>
            <option value="Completed">Completed</option>
            <option value="Archived">Archived</option>
          </select>
          <select
            aria-label="Sort tenders"
            value={sortBy}
            onChange={(e) =>
              setSortBy(e.target.value as "created_at" | "submission_deadline")
            }
            className="h-10 rounded-md border border-border bg-surface px-3 text-sm text-ink"
          >
            <option value="created_at">Newest first</option>
            <option value="submission_deadline">Deadline</option>
          </select>
          <label className="flex items-center gap-2 text-xs text-ink">
            <input
              type="checkbox"
              checked={includeArchived}
              onChange={(e) => setIncludeArchived(e.target.checked)}
            />
            Show archived
          </label>
        </CardContent>
      </Card>

      {error && <Alert variant="error">{error}</Alert>}

      {loading ? (
        <div className="space-y-3">
          <Skeleton className="h-16 w-full" />
          <Skeleton className="h-16 w-full" />
        </div>
      ) : tenders.length === 0 ? (
        <EmptyState
          icon={<FolderKanban className="h-5 w-5" aria-hidden="true" />}
          title="No tender workspaces found"
          description="Create a tender workspace to upload tender PDFs and inspect extracted requirements."
        />
      ) : (
        <Card>
          <CardContent className="divide-y divide-border p-0">
            {tenders.map((t) => (
              <div
                key={t.id}
                className="flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between"
              >
                <div className="min-w-0 flex-1">
                  <Link
                    to={`/tenders/${t.id}`}
                    className="text-base font-semibold text-navy hover:text-teal"
                  >
                    {t.title}
                  </Link>
                  <div className="mt-1 flex flex-wrap items-center gap-2 text-xs text-ink-muted">
                    {t.reference_no && <span className="font-mono">{t.reference_no}</span>}
                    <span>{t.authority}</span>
                    <span>•</span>
                    <span>{t.jurisdiction}</span>
                    {t.submission_deadline && (
                      <>
                        <span>•</span>
                        <span>Deadline: {t.submission_deadline.slice(0, 10)}</span>
                      </>
                    )}
                  </div>
                </div>

                <div className="flex items-center gap-2">
                  <Badge variant={tenderStatusBadge(t.status)}>{t.status}</Badge>
                  {canMutate && !t.is_archived && (
                    <Button
                      type="button"
                      variant="ghost"
                      size="icon"
                      aria-label={`Archive ${t.title}`}
                      onClick={() => void handleArchive(t)}
                    >
                      <Archive className="h-4 w-4 text-ink-muted" aria-hidden="true" />
                    </Button>
                  )}
                  {canMutate && (
                    <Button
                      type="button"
                      variant="ghost"
                      size="icon"
                      aria-label={`Delete ${t.title}`}
                      onClick={() => void handleDelete(t)}
                    >
                      <Trash2 className="h-4 w-4 text-status-error" aria-hidden="true" />
                    </Button>
                  )}
                </div>
              </div>
            ))}
          </CardContent>
        </Card>
      )}
    </div>
  );
}
