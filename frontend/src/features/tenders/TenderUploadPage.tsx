import * as React from "react";
import { useNavigate } from "react-router-dom";
import { UploadCloud } from "lucide-react";
import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { apiClient, ApiClientError } from "@/lib/api/client";
import type { Tender } from "@/types/api";

const MAX_UPLOAD_BYTES = 20 * 1024 * 1024;
const ALLOWED_MIME_TYPES = new Set(["application/pdf", "application/x-pdf", ""]);

function validateSelectedPdf(selected: File): string | null {
  if (!selected.name.toLowerCase().endsWith(".pdf")) {
    return "Unsupported file format. Only .pdf files are accepted.";
  }
  if (!ALLOWED_MIME_TYPES.has(selected.type.toLowerCase())) {
    return "Unsupported file type. Please select a valid PDF document.";
  }
  if (selected.size === 0) {
    return "The selected PDF file is empty.";
  }
  if (selected.size > MAX_UPLOAD_BYTES) {
    return "File exceeds the 20 MB upload limit.";
  }
  return null;
}

function formatUploadError(err: unknown): string {
  if (!(err instanceof ApiClientError)) {
    return "Upload failed due to a network or unexpected client error. Please try again.";
  }
  if (err.status === 401) {
    return "Your session has expired. Please sign in again before uploading.";
  }
  if (err.status === 403) {
    return "You do not have permission to upload documents to this tender workspace.";
  }
  if (err.status === 413 || err.code === "FILE_TOO_LARGE") {
    return err.message || "File exceeds the 20 MB upload limit.";
  }
  if (err.code === "STORAGE_QUOTA_EXCEEDED") {
    return err.message;
  }
  if (err.code === "DATABASE_UNAVAILABLE" || err.code === "DATABASE_ERROR") {
    return "A database error occurred while saving the document. Please try again shortly.";
  }
  if (err.code === "DIRECT_UPLOAD_NOT_SUPPORTED" || err.code.startsWith("STORAGE_")) {
    return "Document storage is temporarily unavailable. Please try again shortly.";
  }
  if (err.status >= 500) {
    return err.requestId
      ? `The server encountered an error while storing your PDF (Reference: ${err.requestId}). Please try again shortly.`
      : "The server encountered an error while storing your PDF. Please try again shortly.";
  }
  return err.message || "Upload failed. Please check the file and try again.";
}

export function TenderUploadPage() {
  const navigate = useNavigate();
  const [tenders, setTenders] = React.useState<Tender[]>([]);
  const [loadingTenders, setLoadingTenders] = React.useState(true);
  const [tenderId, setTenderId] = React.useState("");
  const [file, setFile] = React.useState<File | null>(null);
  const [uploading, setUploading] = React.useState(false);
  const [uploadProgress, setUploadProgress] = React.useState<number | null>(null);
  const [error, setError] = React.useState<string | null>(null);

  React.useEffect(() => {
    let cancelled = false;
    setLoadingTenders(true);
    void apiClient
      .listTenders()
      .then((res) => {
        if (cancelled) return;
        setTenders(res.items);
        if (res.items.length > 0) setTenderId(res.items[0].id);
      })
      .catch((err) => {
        if (cancelled) return;
        setError(
          err instanceof ApiClientError
            ? err.message
            : "Unable to load tender workspaces. Please refresh and try again."
        );
      })
      .finally(() => {
        if (!cancelled) setLoadingTenders(false);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selected = e.target.files?.[0] ?? null;
    setError(null);
    setUploadProgress(null);
    if (!selected) {
      setFile(null);
      return;
    }
    const validationError = validateSelectedPdf(selected);
    if (validationError) {
      setFile(null);
      setError(validationError);
      return;
    }
    setFile(selected);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setUploadProgress(null);

    if (!tenderId || !file) {
      setError("Select a tender workspace and a valid PDF file.");
      return;
    }
    const validationError = validateSelectedPdf(file);
    if (validationError) {
      setError(validationError);
      return;
    }

    setUploading(true);
    try {
      await apiClient.uploadTenderDocument(tenderId, file, {
        onProgress: (percent) => setUploadProgress(percent),
      });
      navigate(`/tenders/${tenderId}?tab=documents`);
    } catch (err) {
      setError(formatUploadError(err));
    } finally {
      setUploading(false);
    }
  };

  return (
    <Card className="mx-auto max-w-xl">
      <CardHeader>
        <CardTitle>Upload Tender PDF</CardTitle>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="space-y-4" noValidate>
          {error && <Alert variant="error">{error}</Alert>}
          <div className="space-y-1.5">
            <Label htmlFor="up-tender">Target tender workspace</Label>
            <select
              id="up-tender"
              value={tenderId}
              onChange={(e) => {
                setTenderId(e.target.value);
                setError(null);
              }}
              disabled={loadingTenders || uploading}
              className="flex h-10 w-full rounded-md border border-border bg-surface px-3 text-sm text-ink"
            >
              {loadingTenders && <option value="">Loading tenders...</option>}
              {!loadingTenders && tenders.length === 0 && (
                <option value="">No active tenders</option>
              )}
              {tenders.map((t) => (
                <option key={t.id} value={t.id}>
                  {t.title} ({t.authority})
                </option>
              ))}
            </select>
          </div>
          <div className="space-y-1.5">
            <Label htmlFor="up-file">Tender PDF (max 20 MB)</Label>
            <input
              id="up-file"
              type="file"
              accept=".pdf,application/pdf"
              onChange={handleFileChange}
              disabled={uploading}
              className="block w-full text-sm text-ink"
            />
            {file && (
              <p className="text-xs text-ink-muted">
                Selected: {file.name} ({Math.max(1, Math.round(file.size / 1024))} KB)
              </p>
            )}
            {uploading && uploadProgress !== null && (
              <p className="text-xs text-ink-muted" role="status">
                Uploading: {uploadProgress}%
              </p>
            )}
          </div>
          <Button
            type="submit"
            isLoading={uploading}
            disabled={loadingTenders || !tenderId || !file}
          >
            <UploadCloud className="h-4 w-4" aria-hidden="true" />
            {uploading ? "Uploading..." : "Upload Tender PDF"}
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}
