import { Link } from "react-router-dom";
import {
  ArrowRight,
  Building2,
  FileText,
  FileUp,
  FolderKanban,
  ShieldCheck,
} from "lucide-react";
import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { useAuth } from "@/lib/auth/auth-context";

const QUICK_WORKFLOWS = [
  {
    title: "Open Tender Library",
    description: "Browse tenders, run requirement extraction, Q&A, and proposal drafting.",
    to: "/tenders",
    icon: FolderKanban,
  },
  {
    title: "Upload New Tender",
    description: "Create a tender workspace and upload tender PDF documents for extraction.",
    to: "/tenders/upload",
    icon: FileUp,
  },
  {
    title: "Company Documents",
    description: "Manage company certificates, profiles, and reusable bid evidence PDFs.",
    to: "/company/documents",
    icon: FileText,
  },
  {
    title: "Compliance Center",
    description: "Review requirement-to-evidence matches, gaps, and compliance status.",
    to: "/compliance",
    icon: ShieldCheck,
  },
] as const;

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

      {/* Tender Overview & Quick Actions */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <Card className="lg:col-span-7">
          <CardHeader>
            <CardTitle>Tender Overview</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <p className="text-sm text-ink-muted">
              Manage your company&apos;s procurement tenders, upload tender PDFs, review compliance
              gaps, and prepare tender-specific proposal drafts.
            </p>
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
              {QUICK_WORKFLOWS.map((item) => {
                const Icon = item.icon;
                return (
                  <Link
                    key={item.to}
                    to={item.to}
                    aria-label={item.title}
                    className="group flex flex-col justify-between rounded-md border border-border bg-surface p-3.5 transition-colors hover:border-teal focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-teal"
                  >
                    <div className="flex items-start gap-3">
                      <Icon
                        className="mt-0.5 h-4 w-4 shrink-0 text-teal"
                        aria-hidden="true"
                      />
                      <div>
                        <p className="text-sm font-medium text-navy group-hover:text-teal">
                          {item.title}
                        </p>
                        <p className="mt-1 text-xs text-ink-muted">{item.description}</p>
                      </div>
                    </div>
                    <span className="mt-3 inline-flex items-center gap-1 text-xs font-semibold text-teal">
                      Open <ArrowRight className="h-3 w-3" aria-hidden="true" />
                    </span>
                  </Link>
                );
              })}
            </div>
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
              <FolderKanban className="mt-0.5 h-4 w-4 shrink-0 text-navy" aria-hidden="true" />
              <div className="flex-1">
                <p className="text-sm font-medium text-navy">3. Start Tender Analysis</p>
                <p className="text-xs text-ink-muted">
                  Upload a tender PDF, inspect extracted requirements, and draft your bid response.
                </p>
                <Link
                  to="/tenders/upload"
                  className="mt-1.5 inline-flex items-center gap-1 text-xs font-semibold text-teal hover:text-teal-700"
                >
                  Upload New Tender <ArrowRight className="h-3 w-3" aria-hidden="true" />
                </Link>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
