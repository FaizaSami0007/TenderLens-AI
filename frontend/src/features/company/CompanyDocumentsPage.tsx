import * as React from "react";
import {
  FileCheck2,
  FileText,
  RefreshCw,
  Trash2,
  UploadCloud,
} from "lucide-react";
import { Alert } from "@/components/ui/alert";
import { Badge, type BadgeVariant } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { EmptyState } from "@/components/ui/empty-state";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { apiClient, ApiClientError } from "@/lib/api/client";
import { useAuth } from "@/lib/auth/auth-context";
import { cn } from "@/lib/utils";
import type { CompanyDocument, DocumentPage } from "@/types/api";

const MAX_MB = 20;
const DOCUMENT_TYPES = [
  "Certificate",
  "Registration",
  "Tax Filing",
  "Past Project",
  "Staff CV",
  "Policy",
  "Other",
];

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

function getProcessingBadge(
  status: CompanyDocument["processing_status"]
): { variant: BadgeVariant; label: string } {
  switch (status) {
    case "completed":
      return { variant: "matched", label: "Completed" };
    case "completed_with_warnings":
      return { variant: "verification", label: "Completed (OCR/Warnings)" };
    case "failed":
      return { variant: "gap", label: "Failed" };
    case "processing":
    case "queued":
      return { variant: "info", label: "Processing" };
    default:
      return { variant: "neutral", label: "Uploaded" };
  }
}

export function CompanyDocumentsPage() {
  const { user } = useAuth();
  const canMutate = user?.role !== "Reviewer";

  const [documents, setDocuments] = React.useState<CompanyDocument[]>([]);
  const [loading, setLoading] = React.useState(true);
  const [loadError, setLoadError] = React.useState<string | null>(null);

  const [selectedFile, setSelectedFile] = React.useState<File | null>(null);
  const [documentType, setDocumentType] = React.useState("Certificate");
  const [isDragOver, setIsDragOver] = React.useState(false);
  const [uploading, setUploading] = React.useState(false);
  const [uploadError, setUploadError] = React.useState<string | null>(null);
  const [uploadSuccess, setUploadSuccess] = React.useState<string | null>(null);

  const [activeDoc, setActiveDoc] = React.useState<CompanyDocument | null>(null);
  const [pages, setPages] = React.useState<DocumentPage[]>([]);
  const [pagesLoading, setPagesLoading] = React.useState(false);
  const [pagesError, setPagesError] = React.useState<string | null>(null);
  const [reprocessingId, setReprocessingId] = React.useState<string | null>(null);

  const [confirmDeleteDoc, setConfirmDeleteDoc] = React.useState<CompanyDocument | null>(null);
  const [deleting, setDeleting] = React.useState(false);

  const fileInputRef = React.useRef<HTMLInputElement | null>(null);

  const loadDocuments = React.useCallback(async () => {
    setLoading(true);
    setLoadError(null);
    try {
      const res = await apiClient.listCompanyDocuments();
      setDocuments(res.items);
    } catch (err) {
      setLoadError(
        err instanceof ApiClientError ? err.message : "Unable to load company documents."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  React.useEffect(() => {
    void loadDocuments();
  }, [loadDocuments]);

  const validateAndSelectFile = (file: File | null) => {
    setUploadError(null);
    setUploadSuccess(null);
    if (!file) {
      setSelectedFile(null);
      return;
    }
    if (!file.name.toLowerCase().endsWith(".pdf")) {
      setSelectedFile(null);
      setUploadError("Unsupported file format. Only .pdf files are accepted.");
      return;
    }
    if (file.size === 0) {
      setSelectedFile(null);
      setUploadError("Selected PDF file is empty.");
      return;
    }
    if (file.size > MAX_MB * 1024 * 1024) {
      setSelectedFile(null);
      setUploadError(`File exceeds the ${MAX_MB} MB upload limit.`);
      return;
    }
    setSelectedFile(file);
  };

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedFile) {
      setUploadError("Please select a PDF file to upload.");
      return;
    }
    setUploading(true);
    setUploadError(null);
    setUploadSuccess(null);
    try {
      const created = await apiClient.uploadCompanyDocument(selectedFile, documentType);
      setDocuments((prev) => [created, ...prev]);
      setSelectedFile(null);
      if (fileInputRef.current) fileInputRef.current.value = "";
      setUploadSuccess(`Uploaded "${created.filename}" (${created.page_count} pages).`);
      void openDocumentDetails(created);
    } catch (err) {
      setUploadError(
        err instanceof ApiClientError ? err.message : "Unable to upload document."
      );
    } finally {
      setUploading(false);
    }
  };

  const openDocumentDetails = async (doc: CompanyDocument) => {
    setActiveDoc(doc);
    setPages([]);
    setPagesLoading(true);
    setPagesError(null);
    try {
      const pageList = await apiClient.getCompanyDocumentPages(doc.id);
      setPages(pageList);
    } catch (err) {
      setPagesError(
        err instanceof ApiClientError ? err.message : "Unable to load extracted pages."
      );
    } finally {
      setPagesLoading(false);
    }
  };

  const handleReprocess = async (doc: CompanyDocument) => {
    setReprocessingId(doc.id);
    try {
      const updated = await apiClient.reprocessCompanyDocument(doc.id);
      setDocuments((prev) => prev.map((d) => (d.id === updated.id ? updated : d)));
      if (activeDoc?.id === updated.id) {
        await openDocumentDetails(updated);
      }
    } catch (err) {
      setPagesError(
        err instanceof ApiClientError ? err.message : "Unable to reprocess document."
      );
    } finally {
      setReprocessingId(null);
    }
  };

  const handleConfirmDelete = async () => {
    if (!confirmDeleteDoc) return;
    setDeleting(true);
    try {
      await apiClient.deleteCompanyDocument(confirmDeleteDoc.id);
      setDocuments((prev) => prev.filter((d) => d.id !== confirmDeleteDoc.id));
      if (activeDoc?.id === confirmDeleteDoc.id) {
        setActiveDoc(null);
        setPages([]);
      }
      setConfirmDeleteDoc(null);
    } catch (err) {
      setLoadError(
        err instanceof ApiClientError ? err.message : "Unable to delete document."
      );
      setConfirmDeleteDoc(null);
    } finally {
      setDeleting(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-3">
        <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-navy text-white">
          <FileCheck2 className="h-5 w-5 text-teal" aria-hidden="true" />
        </div>
        <div>
          <h2 className="text-xl font-semibold text-navy">Company Documents</h2>
          <p className="text-sm text-ink-muted">
            Upload company evidence PDFs privately and inspect page-level extracted text.
          </p>
        </div>
      </div>

      {canMutate && (
        <Card>
          <CardHeader>
            <CardTitle>Upload Evidence PDF</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleUpload} className="space-y-4">
              {uploadError && <Alert variant="error">{uploadError}</Alert>}
              {uploadSuccess && <Alert variant="success">{uploadSuccess}</Alert>}

              <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
                <div className="space-y-1.5">
                  <Label htmlFor="doc-type">Document type</Label>
                  <select
                    id="doc-type"
                    value={documentType}
                    onChange={(e) => setDocumentType(e.target.value)}
                    className="flex h-10 w-full rounded-md border border-border bg-surface px-3 py-2 text-sm text-ink focus-visible:outline focus-visible:outline-2 focus-visible:outline-teal"
                  >
                    {DOCUMENT_TYPES.map((t) => (
                      <option key={t} value={t}>
                        {t}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="md:col-span-2">
                  <Label htmlFor="evidence-file">PDF file (max {MAX_MB} MB)</Label>
                  <div
                    onDragOver={(e) => {
                      e.preventDefault();
                      setIsDragOver(true);
                    }}
                    onDragLeave={() => setIsDragOver(false)}
                    onDrop={(e) => {
                      e.preventDefault();
                      setIsDragOver(false);
                      validateAndSelectFile(e.dataTransfer.files[0] ?? null);
                    }}
                    className={cn(
                      "mt-1.5 flex flex-col items-center justify-center rounded-md border-2 border-dashed px-4 py-5 text-center transition-colors",
                      isDragOver ? "border-teal bg-teal/5" : "border-border bg-canvas/50"
                    )}
                  >
                    <UploadCloud className="mb-2 h-6 w-6 text-navy" aria-hidden="true" />
                    <p className="text-sm text-ink">
                      {selectedFile ? (
                        <span className="font-semibold text-navy">
                          {selectedFile.name} ({formatBytes(selectedFile.size)})
                        </span>
                      ) : (
                        "Drag and drop a PDF here, or browse from your computer"
                      )}
                    </p>
                    <input
                      ref={fileInputRef}
                      id="evidence-file"
                      type="file"
                      accept=".pdf,application/pdf"
                      className="sr-only"
                      onChange={(e) => validateAndSelectFile(e.target.files?.[0] ?? null)}
                    />
                    <Button
                      type="button"
                      variant="secondary"
                      size="sm"
                      className="mt-3"
                      onClick={() => fileInputRef.current?.click()}
                    >
                      Browse PDF
                    </Button>
                  </div>
                </div>
              </div>

              <div className="flex justify-end">
                <Button type="submit" isLoading={uploading} disabled={!selectedFile}>
                  {uploading ? "Uploading & Extracting..." : "Upload & Extract PDF"}
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>
      )}

      {/* Document List & Detail Grid */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <Card className="lg:col-span-6">
          <CardHeader>
            <CardTitle>Evidence Library</CardTitle>
          </CardHeader>
          <CardContent>
            {loading ? (
              <div className="space-y-3">
                <Skeleton className="h-14 w-full" />
                <Skeleton className="h-14 w-full" />
              </div>
            ) : loadError ? (
              <Alert variant="error" title="Could not load documents">
                <p>{loadError}</p>
                <Button
                  variant="secondary"
                  size="sm"
                  className="mt-3"
                  onClick={() => void loadDocuments()}
                >
                  Retry
                </Button>
              </Alert>
            ) : documents.length === 0 ? (
              <EmptyState
                icon={<FileText className="h-5 w-5" aria-hidden="true" />}
                title="No company documents uploaded yet"
                description="Upload your company registration, tax certificates, or project references as PDFs to inspect extracted text."
              />
            ) : (
              <ul className="divide-y divide-border">
                {documents.map((doc) => {
                  const badge = getProcessingBadge(doc.processing_status);
                  const isSelected = activeDoc?.id === doc.id;
                  return (
                    <li
                      key={doc.id}
                      className={cn(
                        "flex flex-col gap-2 py-3 sm:flex-row sm:items-center sm:justify-between",
                        isSelected && "bg-canvas/70 -mx-2 px-2 rounded-md"
                      )}
                    >
                      <div className="min-w-0 flex-1">
                        <button
                          type="button"
                          onClick={() => void openDocumentDetails(doc)}
                          className="text-left font-medium text-navy hover:text-teal focus-visible:underline"
                        >
                          {doc.filename}
                        </button>
                        <div className="mt-1 flex flex-wrap items-center gap-2 text-xs text-ink-muted">
                          <span>{doc.document_type}</span>
                          <span>•</span>
                          <span>{formatBytes(doc.file_size_bytes)}</span>
                          <span>•</span>
                          <span>{doc.page_count} pages</span>
                          {doc.ocr_required_page_count > 0 && (
                            <Badge variant="verification">
                              {doc.ocr_required_page_count} OCR required
                            </Badge>
                          )}
                        </div>
                      </div>

                      <div className="flex items-center gap-2">
                        <Badge variant={badge.variant}>{badge.label}</Badge>
                        {canMutate && (
                          <Button
                            type="button"
                            variant="ghost"
                            size="icon"
                            aria-label={`Delete ${doc.filename}`}
                            onClick={() => setConfirmDeleteDoc(doc)}
                          >
                            <Trash2 className="h-4 w-4 text-status-error" aria-hidden="true" />
                          </Button>
                        )}
                      </div>
                    </li>
                  );
                })}
              </ul>
            )}
          </CardContent>
        </Card>

        <Card className="lg:col-span-6">
          <CardHeader className="flex flex-row items-center justify-between">
            <CardTitle>Document Details &amp; Extracted Pages</CardTitle>
            {activeDoc && canMutate && (
              <Button
                type="button"
                variant="secondary"
                size="sm"
                isLoading={reprocessingId === activeDoc.id}
                onClick={() => void handleReprocess(activeDoc)}
              >
                <RefreshCw className="h-3.5 w-3.5" aria-hidden="true" />
                Reprocess
              </Button>
            )}
          </CardHeader>
          <CardContent>
            {!activeDoc ? (
              <p className="text-sm text-ink-muted">
                Select a document from the library to inspect page-level extracted text and OCR
                status.
              </p>
            ) : (
              <div className="space-y-4">
                <div className="grid grid-cols-3 gap-3 rounded-md border border-border bg-canvas p-3 text-xs">
                  <div>
                    <span className="text-ink-muted">Pages</span>
                    <p className="font-semibold text-navy">{activeDoc.page_count}</p>
                  </div>
                  <div>
                    <span className="text-ink-muted">Extracted</span>
                    <p className="font-semibold text-teal">{activeDoc.extracted_page_count}</p>
                  </div>
                  <div>
                    <span className="text-ink-muted">OCR Required</span>
                    <p className="font-semibold text-status-warning">
                      {activeDoc.ocr_required_page_count}
                    </p>
                  </div>
                </div>

                {activeDoc.ocr_required_page_count > 0 && (
                  <Alert variant="warning" title="Scanned / OCR-required pages detected">
                    {activeDoc.ocr_required_page_count} page(s) had little or no extractable text
                    and are marked as OCR-required. The original PDF is preserved for future OCR
                    processing.
                  </Alert>
                )}

                {pagesLoading ? (
                  <Skeleton className="h-32 w-full" />
                ) : pagesError ? (
                  <Alert variant="error">{pagesError}</Alert>
                ) : (
                  <div className="max-h-[460px] space-y-3 overflow-y-auto pr-1">
                    {pages.map((p) => (
                      <div
                        key={p.id}
                        className="rounded-md border border-border bg-surface p-3 text-sm"
                      >
                        <div className="mb-2 flex items-center justify-between">
                          <span className="font-mono text-xs font-semibold text-navy">
                            Page {p.page_no}
                          </span>
                          <Badge
                            variant={
                              p.extraction_status === "extracted"
                                ? "matched"
                                : p.extraction_status === "ocr_required"
                                  ? "verification"
                                  : "neutral"
                            }
                          >
                            {p.extraction_status}
                          </Badge>
                        </div>
                        {p.extraction_status === "ocr_required" ? (
                          <p className="text-xs italic text-ink-muted">
                            No usable digital text extracted on this page (OCR required).
                          </p>
                        ) : p.extraction_status === "empty" ? (
                          <p className="text-xs italic text-ink-muted">Empty page.</p>
                        ) : (
                          <pre className="whitespace-pre-wrap font-sans text-xs leading-relaxed text-ink">
                            {p.raw_text}
                          </pre>
                        )}
                      </div>
                    ))}
                  </div>
                )}
              </div>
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
          aria-labelledby="delete-doc-title"
        >
          <Card className="w-full max-w-md">
            <CardHeader>
              <CardTitle id="delete-doc-title">Delete document?</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <p className="text-sm text-ink">
                Are you sure you want to delete{" "}
                <span className="font-semibold">{confirmDeleteDoc.filename}</span>? This removes
                the stored PDF and extracted pages.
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
