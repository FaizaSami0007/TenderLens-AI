import * as React from "react";
import { useNavigate } from "react-router-dom";
import { UploadCloud } from "lucide-react";
import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { apiClient, ApiClientError } from "@/lib/api/client";
import type { Tender } from "@/types/api";

export function TenderUploadPage() {
  const navigate = useNavigate();
  const [tenders, setTenders] = React.useState<Tender[]>([]);
  const [tenderId, setTenderId] = React.useState("");
  const [file, setFile] = React.useState<File | null>(null);
  const [uploading, setUploading] = React.useState(false);
  const [error, setError] = React.useState<string | null>(null);

  React.useEffect(() => {
    void apiClient.listTenders().then((res) => {
      setTenders(res.items);
      if (res.items.length > 0) setTenderId(res.items[0].id);
    });
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!tenderId || !file) {
      setError("Select a tender workspace and a PDF file.");
      return;
    }
    setUploading(true);
    setError(null);
    try {
      await apiClient.uploadTenderDocument(tenderId, file);
      navigate(`/tenders/${tenderId}`);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Upload failed.");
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
        <form onSubmit={handleSubmit} className="space-y-4">
          {error && <Alert variant="error">{error}</Alert>}
          <div className="space-y-1.5">
            <Label htmlFor="up-tender">Target tender workspace</Label>
            <select
              id="up-tender"
              value={tenderId}
              onChange={(e) => setTenderId(e.target.value)}
              className="flex h-10 w-full rounded-md border border-border bg-surface px-3 text-sm text-ink"
            >
              {tenders.length === 0 && <option value="">No active tenders</option>}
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
              onChange={(e) => setFile(e.target.files?.[0] ?? null)}
              className="block w-full text-sm text-ink"
            />
          </div>
          <Button type="submit" isLoading={uploading} disabled={!tenderId || !file}>
            <UploadCloud className="h-4 w-4" aria-hidden="true" />
            {uploading ? "Uploading..." : "Upload Tender PDF"}
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}
