import { Link } from "react-router-dom";
import { ArrowRight, Building2, Clock, FolderKanban, ShieldCheck } from "lucide-react";
import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { EmptyState } from "@/components/ui/empty-state";
import { useAuth } from "@/lib/auth/auth-context";

export function DashboardPage() {
  const { user } = useAuth();

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h2 className="text-2xl font-semibold text-navy">
            Welcome back, {user?.full_name ?? "Team Member"}
          </h2>
          <p className="mt-1 text-sm text-ink-muted">
            Active workspace: <span className="font-medium text-ink">{user?.company_name}</span>{" "}
            <Badge variant="info" className="ml-1.5">
              {user?.role ?? "Member"}
            </Badge>
          </p>
        </div>

        <div className="flex flex-wrap gap-2">
          <Link to="/company/profile">
            <Button variant="primary" size="md">
              <Building2 className="h-4 w-4" aria-hidden="true" />
              Manage Company Profile
            </Button>
          </Link>
          <Link to="/settings">
            <Button variant="secondary" size="md">
              Workspace Settings
            </Button>
          </Link>
        </div>
      </div>

      <Alert variant="info" title="Decision-support workspace">
        TenderLens AI assists procurement teams with requirement review and bid preparation. It
        does not guarantee legal eligibility, official compliance, or tender-winning probability.
      </Alert>

      {/* Onboarding & Quick Actions */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <Card className="lg:col-span-7">
          <CardHeader>
            <CardTitle>Tender Overview</CardTitle>
          </CardHeader>
          <CardContent>
            <EmptyState
              icon={<FolderKanban className="h-5 w-5" aria-hidden="true" />}
              title="Tender workspace coming in Phase 6"
              description="PDF upload, requirement extraction, and tender tracking are scheduled for the next implementation phases. Complete your company profile now so your workspace is ready."
              action={
                <Link to="/company/profile">
                  <Button variant="secondary" size="sm">
                    Update Company Profile
                    <ArrowRight className="h-4 w-4" aria-hidden="true" />
                  </Button>
                </Link>
              }
            />
          </CardContent>
        </Card>

        <Card className="lg:col-span-5">
          <CardHeader>
            <CardTitle>Workspace Onboarding</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-start gap-3 rounded-md border border-border bg-canvas p-3">
              <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-teal" aria-hidden="true" />
              <div>
                <p className="text-sm font-medium text-navy">1. Account &amp; Company Created</p>
                <p className="text-xs text-ink-muted">
                  Your private workspace is isolated to {user?.company_name}.
                </p>
              </div>
            </div>

            <div className="flex items-start gap-3 rounded-md border border-border bg-surface p-3">
              <Building2 className="mt-0.5 h-4 w-4 shrink-0 text-navy" aria-hidden="true" />
              <div className="flex-1">
                <p className="text-sm font-medium text-navy">2. Complete Company Profile</p>
                <p className="text-xs text-ink-muted">
                  Add registration, tax, services, and team summary details.
                </p>
                <Link
                  to="/company/profile"
                  className="mt-1.5 inline-flex items-center gap-1 text-xs font-semibold text-teal hover:text-teal-700"
                >
                  Open Company Profile <ArrowRight className="h-3 w-3" aria-hidden="true" />
                </Link>
              </div>
            </div>

            <div className="flex items-start gap-3 rounded-md border border-border bg-surface p-3">
              <Clock className="mt-0.5 h-4 w-4 shrink-0 text-ink-muted" aria-hidden="true" />
              <div>
                <p className="text-sm font-medium text-navy">3. Recent Activity</p>
                <p className="text-xs text-ink-muted">
                  No tender analyses have been run yet. Activity will appear here once tender
                  pipelines are enabled.
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
