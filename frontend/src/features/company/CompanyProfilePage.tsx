import * as React from "react";
import { Building2, Save } from "lucide-react";
import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { Textarea } from "@/components/ui/textarea";
import { apiClient, ApiClientError } from "@/lib/api/client";
import { useAuth } from "@/lib/auth/auth-context";
import type { CompanyProfileUpdatePayload } from "@/types/api";

const EMPTY_FORM: CompanyProfileUpdatePayload = {
  name: "",
  registration_no: null,
  tax_no: null,
  address: null,
  contact_email: null,
  industry: null,
  services: null,
  team_summary: null,
};

function toNullable(val: string): string | null {
  const trimmed = val.trim();
  return trimmed.length > 0 ? trimmed : null;
}

export function CompanyProfilePage() {
  const { user } = useAuth();
  const isReadOnlyRole = user?.role === "Reviewer";

  const [form, setForm] = React.useState<CompanyProfileUpdatePayload>(EMPTY_FORM);
  const [loading, setLoading] = React.useState(true);
  const [saving, setSaving] = React.useState(false);
  const [loadError, setLoadError] = React.useState<string | null>(null);
  const [saveError, setSaveError] = React.useState<string | null>(null);
  const [saveSuccess, setSaveSuccess] = React.useState<string | null>(null);

  const loadProfile = React.useCallback(async () => {
    setLoading(true);
    setLoadError(null);
    try {
      const data = await apiClient.getCompanyProfile();
      setForm({
        name: data.name,
        registration_no: data.registration_no,
        tax_no: data.tax_no,
        address: data.address,
        contact_email: data.contact_email,
        industry: data.industry,
        services: data.services,
        team_summary: data.team_summary,
      });
    } catch (err) {
      if (err instanceof ApiClientError) {
        setLoadError(err.message);
      } else {
        setLoadError("Unable to load company profile.");
      }
    } finally {
      setLoading(false);
    }
  }, []);

  React.useEffect(() => {
    void loadProfile();
  }, [loadProfile]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaveError(null);
    setSaveSuccess(null);

    if (form.name.trim().length < 2) {
      setSaveError("Company name must be at least 2 characters.");
      return;
    }

    setSaving(true);
    try {
      const updated = await apiClient.updateCompanyProfile({
        name: form.name.trim(),
        registration_no: form.registration_no ? toNullable(form.registration_no) : null,
        tax_no: form.tax_no ? toNullable(form.tax_no) : null,
        address: form.address ? toNullable(form.address) : null,
        contact_email: form.contact_email ? toNullable(form.contact_email) : null,
        industry: form.industry ? toNullable(form.industry) : null,
        services: form.services ? toNullable(form.services) : null,
        team_summary: form.team_summary ? toNullable(form.team_summary) : null,
      });
      setForm({
        name: updated.name,
        registration_no: updated.registration_no,
        tax_no: updated.tax_no,
        address: updated.address,
        contact_email: updated.contact_email,
        industry: updated.industry,
        services: updated.services,
        team_summary: updated.team_summary,
      });
      setSaveSuccess("Company profile saved successfully.");
    } catch (err) {
      if (err instanceof ApiClientError) {
        setSaveError(err.message);
      } else {
        setSaveError("Unable to save company profile.");
      }
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Company Profile</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <Skeleton className="h-10 w-full" />
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            <Skeleton className="h-10 w-full" />
            <Skeleton className="h-10 w-full" />
          </div>
          <Skeleton className="h-24 w-full" />
        </CardContent>
      </Card>
    );
  }

  if (loadError) {
    return (
      <Alert variant="error" title="Could not load company profile">
        <p>{loadError}</p>
        <Button variant="secondary" size="sm" className="mt-3" onClick={() => void loadProfile()}>
          Retry
        </Button>
      </Alert>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-3">
        <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-navy text-white">
          <Building2 className="h-5 w-5 text-teal" aria-hidden="true" />
        </div>
        <div>
          <h2 className="text-xl font-semibold text-navy">Company Profile</h2>
          <p className="text-sm text-ink-muted">
            Maintain accurate company facts for tender evidence matching and proposal drafting.
          </p>
        </div>
      </div>

      {isReadOnlyRole && (
        <Alert variant="info">
          You are signed in as a Reviewer. Only Company Admins or Tender Officers can edit profile
          fields.
        </Alert>
      )}

      {saveError && <Alert variant="error">{saveError}</Alert>}
      {saveSuccess && <Alert variant="success">{saveSuccess}</Alert>}

      <Card>
        <CardHeader>
          <CardTitle>General &amp; Registration Information</CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-5" noValidate>
            <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
              <div className="space-y-1.5 md:col-span-2">
                <Label htmlFor="comp-name" requiredMark>
                  Company name
                </Label>
                <Input
                  id="comp-name"
                  value={form.name}
                  onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))}
                  disabled={isReadOnlyRole}
                  required
                />
              </div>

              <div className="space-y-1.5">
                <Label htmlFor="comp-reg">Registration number (e.g. SECP)</Label>
                <Input
                  id="comp-reg"
                  placeholder="Optional"
                  value={form.registration_no ?? ""}
                  onChange={(e) => setForm((f) => ({ ...f, registration_no: e.target.value }))}
                  disabled={isReadOnlyRole}
                />
              </div>

              <div className="space-y-1.5">
                <Label htmlFor="comp-tax">Tax / NTN number</Label>
                <Input
                  id="comp-tax"
                  placeholder="Optional"
                  value={form.tax_no ?? ""}
                  onChange={(e) => setForm((f) => ({ ...f, tax_no: e.target.value }))}
                  disabled={isReadOnlyRole}
                />
              </div>

              <div className="space-y-1.5">
                <Label htmlFor="comp-email">Contact email</Label>
                <Input
                  id="comp-email"
                  type="email"
                  placeholder="bids@company.pk"
                  value={form.contact_email ?? ""}
                  onChange={(e) => setForm((f) => ({ ...f, contact_email: e.target.value }))}
                  disabled={isReadOnlyRole}
                />
              </div>

              <div className="space-y-1.5">
                <Label htmlFor="comp-industry">Industry</Label>
                <Input
                  id="comp-industry"
                  placeholder="e.g. IT / Software Development"
                  value={form.industry ?? ""}
                  onChange={(e) => setForm((f) => ({ ...f, industry: e.target.value }))}
                  disabled={isReadOnlyRole}
                />
              </div>

              <div className="space-y-1.5 md:col-span-2">
                <Label htmlFor="comp-address">Office address</Label>
                <Textarea
                  id="comp-address"
                  placeholder="Optional"
                  value={form.address ?? ""}
                  onChange={(e) => setForm((f) => ({ ...f, address: e.target.value }))}
                  disabled={isReadOnlyRole}
                />
              </div>

              <div className="space-y-1.5 md:col-span-2">
                <Label htmlFor="comp-services">Core services &amp; technical capabilities</Label>
                <Textarea
                  id="comp-services"
                  placeholder="Describe your company's software, cloud, or IT services..."
                  value={form.services ?? ""}
                  onChange={(e) => setForm((f) => ({ ...f, services: e.target.value }))}
                  disabled={isReadOnlyRole}
                />
              </div>

              <div className="space-y-1.5 md:col-span-2">
                <Label htmlFor="comp-team">Team summary</Label>
                <Textarea
                  id="comp-team"
                  placeholder="Summarize engineering, QA, and project management capacity..."
                  value={form.team_summary ?? ""}
                  onChange={(e) => setForm((f) => ({ ...f, team_summary: e.target.value }))}
                  disabled={isReadOnlyRole}
                />
              </div>
            </div>

            {!isReadOnlyRole && (
              <div className="flex justify-end border-t border-border pt-4">
                <Button type="submit" isLoading={saving}>
                  <Save className="h-4 w-4" aria-hidden="true" />
                  {saving ? "Saving..." : "Save Profile"}
                </Button>
              </div>
            )}
          </form>
        </CardContent>
      </Card>
    </div>
  );
}
