import * as React from "react";
import {
  AlertCircle,
  CheckCircle2,
  FileSearch,
  FileText,
  Layers,
  RefreshCw,
  Trash2,
  UploadCloud,
  X,
} from "lucide-react";
import { Alert } from "@/components/ui/alert";
import { Badge, type BadgeVariant } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { EmptyState } from "@/components/ui/empty-state";
import { Skeleton } from "@/components/ui/skeleton";
import { ApiClientError } from "@/lib/api/client";
import { cn } from "@/lib/utils";
import type { DocumentPage, TenderDocument } from "@/types/api";

const MAX_UPLOAD_MB = 20;
const MAX_UPLOAD_BYTES = MAX_UPLOAD_MB * 1024 * 1024;
const ALLOWED_MIME_TYPES = new Set(["application/pdf", "application/x-pdf", ""]);

function formatBytes(bytes: number): string {
  if (!Number.isFinite(bytes) || bytes < 0) return "—";
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

function formatUploadDate(iso: string | null | undefined): string | null {
  if (!iso) return null;
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return null;
  return date.toLocaleDateString(undefined, {
    year: "numeric",
    month: "short",
    day: "numeric",
  });
}

function getDocumentStatusMeta(doc: TenderDocument): {
  label: string;
  variant: BadgeVariant;
} {
  switch (doc.processing_status) {
    case "completed":
      return { label: "Extracted", variant: "matched" };
    case "completed_with_warnings":
      return { label: "Extracted (OCR)", variant: "verification" };
    case "failed":
      return { label: "Failed", variant: "gap" };
    case "processing":
    case "queued":
      return { label: "Processing", variant: "info" };
    case "uploaded":
    default:
      return { label: "Uploaded", variant: "neutral" };
  }
}

function getPageStatusMeta(page: DocumentPage): {
  label: string;
  variant: BadgeVariant;
} {
  if (page.ocr_status === "ocr_required" || page.extraction_status === "ocr_required") {
    return { label: "OCR Required", variant: "verification" };
  }
  switch (page.extraction_status) {
    case "extracted":
      return { label: "Extracted", variant: "matched" };
    case "failed":
      return { label: "Failed", variant: "gap" };
    case "empty":
    default:
      return { label: "Empty", variant: "neutral" };
  }
}

function validatePdfFile(file: File): string | null {
  if (!file.name.toLowerCase().endsWith(".pdf")) {
    return "Unsupported file format. Only .pdf files are accepted.";
  }
  if (!ALLOWED_MIME_TYPES.has(file.type.toLowerCase())) {
    return "Unsupported file type. Please select a valid PDF document.";
  }
  if (file.size === 0) {
    return "The selected PDF file is empty.";
  }
  if (file.size > MAX_UPLOAD_BYTES) {
    return `File exceeds the ${MAX_UPLOAD_MB} MB upload limit.`;
  }
  return null;
}

function formatActionError(err: unknown, fallback: string): string {
  if (!(err instanceof ApiClientError)) return fallback;
  if (err.status >= 500 && err.requestId) {
    return `${err.message} (Reference: ${err.requestId})`;
  }
  return err.message || fallback;
}

export interface TenderDocumentsPanelProps {
  documents: TenderDocument[];
  canMutate: boolean;
  isArchived: boolean;
  activeDoc: TenderDocument | null;
  pages: DocumentPage[];
  pagesLoading: boolean;
  pagesError: string | null;
  onSelectDocument: (doc: TenderDocument) => Promise<void> | void;
  onUploadDocument: (
    file: File,
    onProgress: (percent: number) => void
  ) => Promise<TenderDocument>;
  onReprocessDocument: (doc: TenderDocument) => Promise<void>;
  onDeleteDocument: (doc: TenderDocument) => Promise<void>;
}

export function TenderDocumentsPanel({
  documents,
  canMutate,
  isArchived,
  activeDoc,
  pages,
  pagesLoading,
  pagesError,
  onSelectDocument,
  onUploadDocument,
  onReprocessDocument,
  onDeleteDocument,
}: TenderDocumentsPanelProps) {
  const allowChanges = canMutate && !isArchived;

  const [selectedFile, setSelectedFile] = React.useState<File | null>(null);
  const [isDragOver, setIsDragOver] = React.useState(false);
  const [uploading, setUploading] = React.useState(false);
  const [uploadProgress, setUploadProgress] = React.useState<number | null>(null);
  const [uploadError, setUploadError] = React.useState<string | null>(null);
  const [uploadSuccess, setUploadSuccess] = React.useState<string | null>(null);

  const [reprocessingId, setReprocessingId] = React.useState<string | null>(null);
  const [actionError, setActionError] = React.useState<string | null>(null);
  const [confirmDeleteDoc, setConfirmDeleteDoc] = React.useState<TenderDocument | null>(null);
  const [deleting, setDeleting] = React.useState(false);

  const [selectedPageNo, setSelectedPageNo] = React.useState<number | null>(null);
  const [viewMode, setViewMode] = React.useState<"single" | "all">("single");

  const fileInputRef = React.useRef<HTMLInputElement | null>(null);

  React.useEffect(() => {
    if (pages.length === 0) {
      setSelectedPageNo(null);
      return;
    }
    setSelectedPageNo((prev) =>
      prev !== null && pages.some((p) => p.page_no === prev) ? prev : pages[0].page_no
    );
  }, [pages, activeDoc?.id]);

  React.useEffect(() => {
    if (!confirmDeleteDoc || deleting) return;
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") setConfirmDeleteDoc(null);
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [confirmDeleteDoc, deleting]);

  const totalPages = React.useMemo(
    () => documents.reduce((acc, d) => acc + (d.page_count || 0), 0),
    [documents]
  );
  const totalExtracted = React.useMemo(
    () => documents.reduce((acc, d) => acc + (d.extracted_page_count || 0), 0),
    [documents]
  );
  const totalOcrRequired = React.useMemo(
    () => documents.reduce((acc, d) => acc + (d.ocr_required_page_count || 0), 0),
    [documents]
  );

  const selectedPage = React.useMemo(() => {
    if (selectedPageNo === null) return pages[0] ?? null;
    return pages.find((p) => p.page_no === selectedPageNo) ?? pages[0] ?? null;
  }, [pages, selectedPageNo]);

  const handleSelectFile = (file: File | null) => {
    setUploadError(null);
    setUploadSuccess(null);
    setUploadProgress(null);
    if (!file) {
      setSelectedFile(null);
      return;
    }
    const validationError = validatePdfFile(file);
    if (validationError) {
      setSelectedFile(null);
      setUploadError(validationError);
      return;
    }
    const duplicate = documents.find(
      (d) => d.filename.toLowerCase() === file.name.toLowerCase() && d.file_size_bytes === file.size
    );
    if (duplicate) {
      setSelectedFile(null);
      setUploadError(
        `"${file.name}" appears to already be uploaded in this tender workspace.`
      );
      return;
    }
    setSelectedFile(file);
  };

  const clearSelectedFile = () => {
    setSelectedFile(null);
    setUploadProgress(null);
    if (fileInputRef.current) fileInputRef.current.value = "";
  };

  const handleUploadSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedFile) {
      setUploadError("Please select a valid PDF file to upload.");
      return;
    }
    const validationError = validatePdfFile(selectedFile);
    if (validationError) {
      setUploadError(validationError);
      return;
    }
    setUploading(true);
    setUploadError(null);
    setUploadSuccess(null);
    setUploadProgress(null);
    try {
      const created = await onUploadDocument(selectedFile, (pct) => setUploadProgress(pct));
      clearSelectedFile();
      setUploadSuccess(
        `Uploaded "${created.filename}" (${created.page_count} ${
          created.page_count === 1 ? "page" : "pages"
        }).`
      );
    } catch (err) {
      setUploadError(formatActionError(err, "Upload failed. Please try again."));
    } finally {
      setUploading(false);
    }
  };

  const handleReprocess = async (doc: TenderDocument) => {
    setActionError(null);
    setReprocessingId(doc.id);
    try {
      await onReprocessDocument(doc);
    } catch (err) {
      setActionError(formatActionError(err, "Unable to reprocess this document."));
    } finally {
      setReprocessingId(null);
    }
  };

  const handleConfirmDelete = async () => {
    if (!confirmDeleteDoc) return;
    setDeleting(true);
    setActionError(null);
    try {
      await onDeleteDocument(confirmDeleteDoc);
      setConfirmDeleteDoc(null);
    } catch (err) {
      setActionError(formatActionError(err, "Unable to delete this document."));
      setConfirmDeleteDoc(null);
    } finally {
      setDeleting(false);
    }
  };

  return (
    <div className="space-y-5">
      {/* Compact real-data metrics strip */}
      {documents.length > 0 && (
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
          <div className="rounded-lg border border-border bg-surface px-4 py-3 shadow-sm">
            <p className="text-[11px] font-semibold uppercase tracking-wide text-ink-muted">
              Documents
            </p>
            <p className="mt-1 text-xl font-bold text-navy">{documents.length}</p>
          </div>
          <div className="rounded-lg border border-border bg-surface px-4 py-3 shadow-sm">
            <p className="text-[11px] font-semibold uppercase tracking-wide text-ink-muted">
              Total Pages
            </p>
            <p className="mt-1 text-xl font-bold text-navy">{totalPages}</p>
          </div>
          <div className="rounded-lg border border-border bg-surface px-4 py-3 shadow-sm">
            <p className="text-[11px] font-semibold uppercase tracking-wide text-ink-muted">
              Extracted Pages
            </p>
            <p className="mt-1 text-xl font-bold text-teal-700">{totalExtracted}</p>
          </div>
          <div
            className={cn(
              "rounded-lg border px-4 py-3 shadow-sm",
              totalOcrRequired > 0
                ? "border-amber-200 bg-amber-50/60"
                : "border-border bg-surface"
            )}
          >
            <p className="text-[11px] font-semibold uppercase tracking-wide text-ink-muted">
              OCR Required
            </p>
            <p
              className={cn(
                "mt-1 text-xl font-bold",
                totalOcrRequired > 0 ? "text-amber-800" : "text-navy"
              )}
            >
              {totalOcrRequired}
            </p>
          </div>
        </div>
      )}

      {/* Drag-and-drop Upload Card */}
      {allowChanges ? (
        <Card className="border-border shadow-sm">
          <CardHeader className="pb-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <CardTitle className="text-base text-navy">Upload Tender PDF</CardTitle>
                <p className="mt-0.5 text-xs text-ink-muted">
                  Uploaded documents are stored privately and processed for page-level text
                  extraction.
                </p>
              </div>
              <Badge variant="neutral" showIcon={false}>
                PDF • Max {MAX_UPLOAD_MB} MB
              </Badge>
            </div>
          </CardHeader>
          <CardContent className="space-y-3">
            {uploadError && <Alert variant="error">{uploadError}</Alert>}
            {uploadSuccess && <Alert variant="success">{uploadSuccess}</Alert>}

            <form onSubmit={handleUploadSubmit} className="space-y-3" noValidate>
              <div
                onDragOver={(e) => {
                  e.preventDefault();
                  if (!uploading) setIsDragOver(true);
                }}
                onDragLeave={() => setIsDragOver(false)}
                onDrop={(e) => {
                  e.preventDefault();
                  setIsDragOver(false);
                  if (!uploading) handleSelectFile(e.dataTransfer.files?.[0] ?? null);
                }}
                className={cn(
                  "flex flex-col items-center justify-center rounded-lg border-2 border-dashed px-6 py-7 text-center transition-colors",
                  isDragOver
                    ? "border-teal bg-teal/5"
                    : "border-border bg-canvas/50 hover:border-teal/60"
                )}
              >
                <div className="mb-3 flex h-11 w-11 items-center justify-center rounded-full bg-surface text-teal shadow-sm ring-1 ring-border">
                  <UploadCloud className="h-5 w-5" aria-hidden="true" />
                </div>
                <p className="text-sm font-medium text-navy">
                  Drag and drop your tender PDF here
                </p>
                <p className="mt-1 text-xs text-ink-muted">
                  Accepted format: PDF • Maximum file size: {MAX_UPLOAD_MB} MB
                </p>
                <input
                  ref={fileInputRef}
                  id="tender-pdf-input"
                  type="file"
                  accept=".pdf,application/pdf"
                  aria-label="Upload Tender PDF (max 20 MB)"
                  disabled={uploading}
                  className="sr-only"
                  onChange={(e) => handleSelectFile(e.target.files?.[0] ?? null)}
                />
                <Button
                  type="button"
                  variant="secondary"
                  size="sm"
                  className="mt-4"
                  disabled={uploading}
                  onClick={() => fileInputRef.current?.click()}
                >
                  or browse files
                </Button>
              </div>

              {selectedFile && (
                <div className="flex flex-col gap-3 rounded-lg border border-teal/30 bg-teal/5 px-4 py-3 sm:flex-row sm:items-center sm:justify-between">
                  <div className="flex min-w-0 items-center gap-3">
                    <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-md bg-surface text-teal ring-1 ring-teal/20">
                      <FileText className="h-4 w-4" aria-hidden="true" />
                    </div>
                    <div className="min-w-0">
                      <p className="truncate text-sm font-semibold text-navy">
                        {selectedFile.name}
                      </p>
                      <p className="text-xs text-ink-muted">
                        {formatBytes(selectedFile.size)} • Ready to upload
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <Button
                      type="button"
                      variant="ghost"
                      size="icon"
                      title="Remove selected file"
                      aria-label="Remove selected file"
                      disabled={uploading}
                      onClick={clearSelectedFile}
                    >
                      <X className="h-4 w-4 text-ink-muted" aria-hidden="true" />
                    </Button>
                    <Button type="submit" size="sm" isLoading={uploading}>
                      <UploadCloud className="h-4 w-4" aria-hidden="true" />
                      {uploading ? "Uploading..." : "Upload & Extract PDF"}
                    </Button>
                  </div>
                </div>
              )}

              {uploading && (
                <div className="space-y-1.5" role="status" aria-live="polite">
                  <div className="flex items-center justify-between text-xs text-ink-muted">
                    <span>
                      {uploadProgress !== null
                        ? "Uploading directly to private storage..."
                        : "Uploading and extracting PDF pages..."}
                    </span>
                    {uploadProgress !== null && (
                      <span className="font-mono font-medium text-navy">{uploadProgress}%</span>
                    )}
                  </div>
                  {uploadProgress !== null && (
                    <div className="h-1.5 w-full overflow-hidden rounded-full bg-canvas">
                      <div
                        className="h-full rounded-full bg-teal transition-all duration-200"
                        style={{ width: `${Math.min(100, Math.max(0, uploadProgress))}%` }}
                      />
                    </div>
                  )}
                </div>
              )}
            </form>
          </CardContent>
        </Card>
      ) : (
        <Alert variant="info">
          {isArchived
            ? "This tender is archived. Documents can be inspected, but uploading, reprocessing, and deleting are disabled."
            : "You are signed in as a Reviewer. Document uploads, reprocessing, and deletions require Company Admin or Tender Officer permissions."}
        </Alert>
      )}

      {actionError && <Alert variant="error">{actionError}</Alert>}

      {/* Two-column Document Library + Extracted Pages Workspace */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        {/* Document Library */}
        <Card className="flex flex-col shadow-sm lg:col-span-5">
          <CardHeader className="border-b border-border pb-3">
            <div className="flex items-center justify-between">
              <CardTitle className="flex items-center gap-2 text-base text-navy">
                <Layers className="h-4 w-4 text-teal" aria-hidden="true" />
                Tender Documents
              </CardTitle>
              <span className="rounded-full bg-canvas px-2 py-0.5 text-xs font-semibold text-ink-muted">
                {documents.length}
              </span>
            </div>
          </CardHeader>
          <CardContent className="flex-1 p-3">
            {documents.length === 0 ? (
              <EmptyState
                icon={<FileText className="h-5 w-5" aria-hidden="true" />}
                title="No tender PDFs uploaded yet"
                description="Upload a tender solicitation PDF above to store it privately and inspect extracted pages."
                className="border-0 bg-canvas/40 py-8"
              />
            ) : (
              <ul className="space-y-2.5" aria-label="Uploaded tender documents">
                {documents.map((doc) => {
                  const statusMeta = getDocumentStatusMeta(doc);
                  const isSelected = activeDoc?.id === doc.id;
                  const uploadedDate = formatUploadDate(doc.uploaded_at);
                  const isReprocessing = reprocessingId === doc.id;

                  return (
                    <li
                      key={doc.id}
                      className={cn(
                        "rounded-lg border p-3 transition-colors",
                        isSelected
                          ? "border-teal bg-teal/5 shadow-sm"
                          : "border-border bg-surface hover:border-teal/50 hover:bg-canvas/40"
                      )}
                    >
                      <div className="flex items-start gap-3">
                        <div
                          className={cn(
                            "mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-md border",
                            isSelected
                              ? "border-teal/30 bg-surface text-teal"
                              : "border-border bg-canvas text-navy"
                          )}
                        >
                          <FileText className="h-4 w-4" aria-hidden="true" />
                        </div>

                        <div className="min-w-0 flex-1">
                          <button
                            type="button"
                            onClick={() => void onSelectDocument(doc)}
                            aria-current={isSelected ? "true" : undefined}
                            className="block w-full truncate text-left text-sm font-semibold text-navy hover:text-teal focus-visible:underline focus-visible:outline-none"
                            title={doc.filename}
                          >
                            {doc.filename}
                          </button>

                          <div className="mt-1 flex flex-wrap items-center gap-x-2 gap-y-0.5 text-xs text-ink-muted">
                            <span>{formatBytes(doc.file_size_bytes)}</span>
                            <span>•</span>
                            <span>
                              {doc.page_count} {doc.page_count === 1 ? "page" : "pages"}
                            </span>
                            {uploadedDate && (
                              <>
                                <span>•</span>
                                <span>{uploadedDate}</span>
                              </>
                            )}
                          </div>

                          <div className="mt-2 flex flex-wrap items-center gap-1.5">
                            <Badge variant={statusMeta.variant}>{statusMeta.label}</Badge>
                            {doc.ocr_required_page_count > 0 && (
                              <Badge variant="verification">
                                {doc.ocr_required_page_count} OCR Required
                              </Badge>
                            )}
                          </div>

                          {doc.extraction_error_message && (
                            <p className="mt-1.5 flex items-start gap-1 text-xs text-red-700">
                              <AlertCircle className="mt-0.5 h-3.5 w-3.5 shrink-0" aria-hidden="true" />
                              <span>{doc.extraction_error_message}</span>
                            </p>
                          )}
                        </div>

                        {allowChanges && (
                          <div className="flex shrink-0 items-center gap-1">
                            <Button
                              type="button"
                              variant="ghost"
                              size="icon"
                              title={`Reprocess ${doc.filename}`}
                              aria-label={`Reprocess ${doc.filename}`}
                              disabled={isReprocessing}
                              onClick={() => void handleReprocess(doc)}
                            >
                              <RefreshCw
                                className={cn("h-4 w-4 text-ink-muted", isReprocessing && "animate-spin")}
                                aria-hidden="true"
                              />
                            </Button>
                            <Button
                              type="button"
                              variant="ghost"
                              size="icon"
                              title={`Delete ${doc.filename}`}
                              aria-label={`Delete ${doc.filename}`}
                              disabled={isReprocessing}
                              onClick={() => setConfirmDeleteDoc(doc)}
                            >
                              <Trash2 className="h-4 w-4 text-status-error" aria-hidden="true" />
                            </Button>
                          </div>
                        )}
                      </div>
                    </li>
                  );
                })}
              </ul>
            )}
          </CardContent>
        </Card>

        {/* Extracted Pages Inspection Workspace */}
        <Card className="flex flex-col shadow-sm lg:col-span-7">
          <CardHeader className="border-b border-border pb-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="min-w-0">
                <CardTitle className="flex items-center gap-2 text-base text-navy">
                  <FileSearch className="h-4 w-4 text-teal" aria-hidden="true" />
                  Extracted Pages
                </CardTitle>
                {activeDoc && (
                  <p className="mt-0.5 truncate text-xs text-ink-muted" title={activeDoc.filename}>
                    {activeDoc.filename} • {activeDoc.page_count}{" "}
                    {activeDoc.page_count === 1 ? "page" : "pages"}
                  </p>
                )}
              </div>

              {activeDoc && pages.length > 0 && (
                <div className="flex items-center gap-1.5">
                  <div
                    role="group"
                    aria-label="Page display mode"
                    className="inline-flex rounded-md border border-border bg-canvas p-0.5 text-xs"
                  >
                    <button
                      type="button"
                      onClick={() => setViewMode("single")}
                      className={cn(
                        "rounded px-2.5 py-1 font-medium transition-colors",
                        viewMode === "single"
                          ? "bg-surface text-navy shadow-sm"
                          : "text-ink-muted hover:text-ink"
                      )}
                    >
                      Single Page
                    </button>
                    <button
                      type="button"
                      onClick={() => setViewMode("all")}
                      className={cn(
                        "rounded px-2.5 py-1 font-medium transition-colors",
                        viewMode === "all"
                          ? "bg-surface text-navy shadow-sm"
                          : "text-ink-muted hover:text-ink"
                      )}
                    >
                      All Pages
                    </button>
                  </div>
                </div>
              )}
            </div>
          </CardHeader>

          <CardContent className="flex-1 space-y-4 p-4">
            {!activeDoc ? (
              <EmptyState
                icon={<FileSearch className="h-5 w-5" aria-hidden="true" />}
                title="Select a document to inspect"
                description="Choose an uploaded tender PDF from the list on the left to browse its page numbers, extraction status, and extracted text."
                className="min-h-[260px] border-0 bg-canvas/40"
              />
            ) : pagesLoading ? (
              <div className="space-y-3" aria-busy="true" aria-label="Loading extracted pages">
                <div className="flex gap-2">
                  <Skeleton className="h-8 w-20" />
                  <Skeleton className="h-8 w-20" />
                  <Skeleton className="h-8 w-20" />
                </div>
                <Skeleton className="h-48 w-full" />
              </div>
            ) : pagesError ? (
              <Alert variant="error" title="Could not load extracted pages">
                <p>{pagesError}</p>
                <Button
                  type="button"
                  variant="secondary"
                  size="sm"
                  className="mt-3"
                  onClick={() => void onSelectDocument(activeDoc)}
                >
                  <RefreshCw className="h-3.5 w-3.5" aria-hidden="true" />
                  Retry
                </Button>
              </Alert>
            ) : pages.length === 0 ? (
              <EmptyState
                icon={<FileText className="h-5 w-5" aria-hidden="true" />}
                title="No extracted pages available"
                description="The backend did not return extracted page records for this document."
                action={
                  allowChanges ? (
                    <Button
                      type="button"
                      variant="secondary"
                      size="sm"
                      isLoading={reprocessingId === activeDoc.id}
                      onClick={() => void handleReprocess(activeDoc)}
                    >
                      <RefreshCw className="h-3.5 w-3.5" aria-hidden="true" />
                      Reprocess Document
                    </Button>
                  ) : undefined
                }
                className="border-0 bg-canvas/40 py-8"
              />
            ) : (
              <>
                {activeDoc.ocr_required_page_count > 0 && (
                  <Alert variant="warning" title="Scanned / OCR-required pages detected">
                    {activeDoc.ocr_required_page_count}{" "}
                    {activeDoc.ocr_required_page_count === 1 ? "page has" : "pages have"} little or
                    no extractable digital text. The original PDF is preserved privately.
                  </Alert>
                )}

                {viewMode === "single" ? (
                  <div className="space-y-4">
                    {/* Selectable Page Pill Grid */}
                    <div
                      role="listbox"
                      aria-label="Document pages"
                      className="flex flex-wrap gap-2"
                    >
                      {pages.map((p) => {
                        const isCurrent = selectedPage?.page_no === p.page_no;
                        const isOcr =
                          p.ocr_status === "ocr_required" ||
                          p.extraction_status === "ocr_required";
                        const isFailed = p.extraction_status === "failed";
                        return (
                          <button
                            key={p.id}
                            type="button"
                            role="option"
                            aria-selected={isCurrent}
                            onClick={() => setSelectedPageNo(p.page_no)}
                            className={cn(
                              "inline-flex items-center gap-1.5 rounded-md border px-2.5 py-1.5 font-mono text-xs font-medium transition-colors focus-visible:outline focus-visible:outline-2 focus-visible:outline-teal",
                              isCurrent
                                ? "border-navy bg-navy text-white shadow-sm"
                                : isFailed
                                  ? "border-red-200 bg-red-50 text-red-700 hover:border-red-300"
                                  : isOcr
                                    ? "border-amber-200 bg-amber-50 text-amber-800 hover:border-amber-300"
                                    : "border-border bg-surface text-navy hover:border-teal hover:bg-canvas"
                            )}
                          >
                            <span>Page {p.page_no}</span>
                            {p.extraction_status === "extracted" && !isOcr && (
                              <CheckCircle2
                                className={cn(
                                  "h-3 w-3",
                                  isCurrent ? "text-teal-300" : "text-teal"
                                )}
                                aria-hidden="true"
                              />
                            )}
                          </button>
                        );
                      })}
                    </div>

                    {/* Active Page Content Card */}
                    {selectedPage && (() => {
                      const pageMeta = getPageStatusMeta(selectedPage);
                      return (
                        <div className="rounded-lg border border-border bg-canvas/30">
                          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-border bg-surface px-4 py-2.5">
                            <div className="flex items-center gap-2">
                              <span className="font-mono text-xs font-semibold text-navy">
                                Page {selectedPage.page_no} of {pages.length}
                              </span>
                              <span className="text-xs text-ink-muted">
                                • {selectedPage.char_count} chars
                              </span>
                            </div>
                            <Badge variant={pageMeta.variant}>{pageMeta.label}</Badge>
                          </div>

                          <div className="max-h-[420px] overflow-y-auto p-4">
                            {selectedPage.error_message ? (
                              <p className="text-xs text-red-700">{selectedPage.error_message}</p>
                            ) : selectedPage.raw_text ? (
                              <pre className="whitespace-pre-wrap font-sans text-xs leading-relaxed text-ink">
                                {selectedPage.raw_text}
                              </pre>
                            ) : selectedPage.ocr_status === "ocr_required" ||
                              selectedPage.extraction_status === "ocr_required" ? (
                              <p className="text-xs italic text-ink-muted">
                                No usable digital text was extracted from this page (OCR required).
                              </p>
                            ) : (
                              <p className="text-xs italic text-ink-muted">
                                No digital text extracted on this page.
                              </p>
                            )}
                          </div>
                        </div>
                      );
                    })()}
                  </div>
                ) : (
                  <div className="max-h-[520px] space-y-3 overflow-y-auto pr-1">
                    {pages.map((p) => {
                      const pageMeta = getPageStatusMeta(p);
                      return (
                        <div
                          key={p.id}
                          className="rounded-lg border border-border bg-surface p-3.5"
                        >
                          <div className="mb-2 flex items-center justify-between gap-2">
                            <span className="font-mono text-xs font-semibold text-navy">
                              Page {p.page_no}
                              <span className="ml-2 font-sans font-normal text-ink-muted">
                                ({p.char_count} chars)
                              </span>
                            </span>
                            <Badge variant={pageMeta.variant}>{pageMeta.label}</Badge>
                          </div>
                          {p.raw_text ? (
                            <pre className="whitespace-pre-wrap font-sans text-xs leading-relaxed text-ink">
                              {p.raw_text}
                            </pre>
                          ) : (
                            <p className="text-xs italic text-ink-muted">
                              {p.ocr_status === "ocr_required" ||
                              p.extraction_status === "ocr_required"
                                ? "No usable digital text extracted on this page (OCR required)."
                                : "No digital text extracted on this page."}
                            </p>
                          )}
                        </div>
                      );
                    })}
                  </div>
                )}
              </>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Delete Confirmation Dialog */}
      {confirmDeleteDoc && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-navy/50 p-4"
          role="dialog"
          aria-modal="true"
          aria-labelledby="delete-tender-doc-title"
        >
          <Card className="w-full max-w-md shadow-lg">
            <CardHeader>
              <CardTitle id="delete-tender-doc-title">Delete document?</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <p className="text-sm text-ink">
                Are you sure you want to delete{" "}
                <span className="font-semibold">{confirmDeleteDoc.filename}</span> (
                {formatBytes(confirmDeleteDoc.file_size_bytes)}, {confirmDeleteDoc.page_count}{" "}
                {confirmDeleteDoc.page_count === 1 ? "page" : "pages"})? This removes the stored
                PDF and its extracted pages.
              </p>
              <div className="flex justify-end gap-2">
                <Button
                  type="button"
                  variant="secondary"
                  size="sm"
                  onClick={() => setConfirmDeleteDoc(null)}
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
                  {deleting ? "Deleting..." : "Delete Document"}
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}
