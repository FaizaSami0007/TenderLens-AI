import * as React from "react";
import { Link } from "react-router-dom";
import { Archive, ChevronLeft, ChevronRight, FolderKanban, Plus, Search, Trash2 } from "lucide-react";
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

const PAGE_SIZE = 20;
const SEARCH_DEBOUNCE_MS = 300;

/** Exact tender statuses enforced by backend CheckConstraint("valid_status"). */
export const TENDER_STATUSES = [
  "Draft",
  "Uploaded",
  "Queued",
  "Extracting",
  "Analyzing",
  "Validating",
  "Completed",
  "Failed",
  "Archived",
] as const;

function tenderStatusBadge(status: string): BadgeVariant {
  switch (status) {
    case "Completed":
      return "matched";
    case "Failed":
      return "gap";
    case "Archived":
    case "Draft":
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
  const [page, setPage] = React.useState(1);
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState<string | null>(null);

  const [search, setSearch] = React.useState("");
  const [debouncedSearch, setDebouncedSearch] = React.useState("");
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

  const [confirmDeleteTender, setConfirmDeleteTender] = React.useState<Tender | null>(null);
  const [deleting, setDeleting] = React.useState(false);

  React.useEffect(() => {
    const timer = window.setTimeout(() => {
      setDebouncedSearch(search.trim());
    }, SEARCH_DEBOUNCE_MS);
    return () => window.clearTimeout(timer);
  }, [search]);

  React.useEffect(() => {
    setPage(1);
  }, [debouncedSearch, statusFilter, includeArchived, sortBy]);

  React.useEffect(() => {
    if (!confirmDeleteTender || deleting) return;
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") setConfirmDeleteTender(null);
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [confirmDeleteTender, deleting]);

  const effectiveIncludeArchived = includeArchived || statusFilter === "Archived";

  const loadTenders = React.useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await apiClient.listTenders({
        q: debouncedSearch || undefined,
        status: statusFilter || undefined,
        include_archived: effectiveIncludeArchived,
        sort_by: sortBy,
        sort_dir: sortBy === "submission_deadline" ? "asc" : "desc",
        page,
        page_size: PAGE_SIZE,
      });
      setTenders(res.items);
      setTotal(res.total);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Unable to load tenders.");
    } finally {
      setLoading(false);
    }
  }, [debouncedSearch, statusFilter, effectiveIncludeArchived, sortBy, page]);

  React.useEffect(() => {
    void loadTenders();
  }, [loadTenders]);

  const totalPages = Math.max(1, Math.ceil(total / PAGE_SIZE));
  const showPagination = total > PAGE_SIZE || page > 1;
  const rangeStart = total === 0 ? 0 : (page - 1) * PAGE_SIZE + 1;
  const rangeEnd = Math.min(total, page * PAGE_SIZE);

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
      setShowCreate(false);
      setTitle("");
      setReferenceNo("");
      setAuthority("");
      setJurisdiction("");
      setDescription("");
      if (page === 1) {
        setTenders((prev) => [created, ...prev].slice(0, PAGE_SIZE));
        setTotal((t) => t + 1);
      } else {
        setPage(1);
      }
    } catch (err) {
      setCreateError(err instanceof ApiClientError ? err.message : "Unable to create tender.");
    } finally {
      setCreating(false);
    }
  };

  const handleArchive = async (tender: Tender) => {
    try {
      const updated = await apiClient.archiveTender(tender.id);
      if (effectiveIncludeArchived) {
        setTenders((prev) => prev.map((t) => (t.id === updated.id ? updated : t)));
      } else if (tenders.length === 1 && page > 1) {
        setPage((p) => p - 1);
      } else {
        await loadTenders();
      }
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Unable to archive tender.");
    }
  };

  const handleConfirmDelete = async () => {
    if (!confirmDeleteTender) return;
    setDeleting(true);
    setError(null);
    try {
      await apiClient.deleteTender(confirmDeleteTender.id);
      const removedLastOnPage = tenders.length === 1 && page > 1;
      setConfirmDeleteTender(null);
      if (removedLastOnPage) {
        setPage((p) => p - 1);
      } else {
        await loadTenders();
      }
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Unable to delete tender.");
      setConfirmDeleteTender(null);
    } finally {
      setDeleting(false);
    }
  };

  const hasActiveFilters = Boolean(debouncedSearch || statusFilter || includeArchived);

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
        <CardContent className="flex flex-col gap-3 pt-5 md:flex-row md:flex-wrap md:items-center">
          <div className="relative flex-1 min-w-[200px]">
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
            {TENDER_STATUSES.map((status) => (
              <option key={status} value={status}>
                {status}
              </option>
            ))}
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
              checked={effectiveIncludeArchived}
              disabled={statusFilter === "Archived"}
              onChange={(e) => setIncludeArchived(e.target.checked)}
            />
            Show archived
          </label>
        </CardContent>
      </Card>

      {error && <Alert variant="error">{error}</Alert>}

      {loading ? (
        <div className="space-y-3" aria-busy="true" aria-label="Loading tenders">
          <Skeleton className="h-16 w-full" />
          <Skeleton className="h-16 w-full" />
        </div>
      ) : tenders.length === 0 ? (
        <EmptyState
          icon={<FolderKanban className="h-5 w-5" aria-hidden="true" />}
          title="No tender workspaces found"
          description={
            hasActiveFilters
              ? "Try adjusting your search query, status filter, or archive visibility."
              : "Create a tender workspace to upload tender PDFs and inspect extracted requirements."
          }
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
                      onClick={() => setConfirmDeleteTender(t)}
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

      {showPagination && (
        <nav
          aria-label="Tender library pagination"
          className="flex flex-col items-center justify-between gap-3 rounded-lg border border-border bg-surface px-4 py-3 text-sm sm:flex-row"
        >
          <p className="text-xs text-ink-muted">
            Showing <span className="font-medium text-ink">{rangeStart}</span>–
            <span className="font-medium text-ink">{rangeEnd}</span> of{" "}
            <span className="font-medium text-ink">{total}</span> tenders
          </p>
          <div className="flex items-center gap-2">
            <Button
              type="button"
              variant="secondary"
              size="sm"
              disabled={loading || page <= 1}
              onClick={() => setPage((p) => Math.max(1, p - 1))}
            >
              <ChevronLeft className="h-4 w-4" aria-hidden="true" />
              Previous
            </Button>
            <span className="px-2 text-xs font-medium text-ink" aria-live="polite">
              Page {page} of {totalPages}
            </span>
            <Button
              type="button"
              variant="secondary"
              size="sm"
              disabled={loading || page >= totalPages}
              onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
            >
              Next
              <ChevronRight className="h-4 w-4" aria-hidden="true" />
            </Button>
          </div>
        </nav>
      )}

      {/* Delete Confirmation Dialog */}
      {confirmDeleteTender && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-navy/50 p-4"
          role="dialog"
          aria-modal="true"
          aria-labelledby="delete-tender-title"
        >
          <Card className="w-full max-w-md">
            <CardHeader>
              <CardTitle id="delete-tender-title">Delete tender?</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <p className="text-sm text-ink">
                Are you sure you want to permanently delete{" "}
                <span className="font-semibold">{confirmDeleteTender.title}</span>
                {confirmDeleteTender.reference_no ? (
                  <>
                    {" "}
                    (<span className="font-mono text-xs">{confirmDeleteTender.reference_no}</span>)
                  </>
                ) : null}
                ? This action cannot be undone.
              </p>
              <p className="text-xs text-ink-muted">
                Only draft tenders with no uploaded documents or analysis history can be deleted.
                Archive the tender instead if you want to preserve its records.
              </p>
              <div className="flex justify-end gap-2">
                <Button
                  type="button"
                  variant="secondary"
                  size="sm"
                  onClick={() => setConfirmDeleteTender(null)}
                  disabled={deleting}
                >
                  Cancel
                </Button>
                <Button
                  type="button"
                  variant="destructive"
                  size="sm"
                  isLoading={deleting}
                  onClick={() => void handleConfirmDelete()}
                >
                  {deleting ? "Deleting..." : "Delete Tender"}
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}
