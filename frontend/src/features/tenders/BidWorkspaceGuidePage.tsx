import { Link } from "react-router-dom";
import {
  ArrowRight,
  Download,
  FileEdit,
  FileText,
  FolderKanban,
  ShieldCheck,
} from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";

const WORKFLOW_STEPS = [
  {
    step: "1",
    title: "Select a tender",
    description: "Open an active solicitation from your Tender Library.",
    icon: FolderKanban,
  },
  {
    step: "2",
    title: "Open Proposal Workspace",
    description: "Switch to the Proposal Workspace tab inside the tender.",
    icon: FileEdit,
  },
  {
    step: "3",
    title: "Prepare & review sections",
    description: "Draft sections, update the compliance matrix, and save versions.",
    icon: ShieldCheck,
  },
  {
    step: "4",
    title: "Export bid document",
    description: "Download the formatted DOCX proposal package for submission.",
    icon: Download,
  },
] as const;

export function BidWorkspaceGuidePage() {
  return (
    <div className="mx-auto w-full max-w-4xl space-y-6 py-2 sm:py-4">
      <p className="text-center text-sm text-ink-muted sm:text-left">
        Proposal preparation is scoped to each individual tender workspace so evidence,
        compliance responses, and version history remain isolated per bid.
      </p>

      {/* Primary Empty-State Card */}
      <Card className="border-border bg-surface shadow-sm">
        <CardContent className="flex flex-col items-center px-6 py-10 text-center sm:px-10 sm:py-12">
          <div className="mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-teal/10 text-teal ring-1 ring-teal/20">
            <FileText className="h-7 w-7" aria-hidden="true" />
          </div>

          <h2 className="text-xl font-semibold tracking-tight text-navy sm:text-2xl">
            Ready to Prepare Your Next Bid?
          </h2>

          <p className="mt-2.5 max-w-xl text-sm leading-relaxed text-ink-muted">
            Select a tender to access its proposal workspace, review compliance responses, manage
            proposal sections, and prepare bid documents.
          </p>

          <div className="mt-7 flex w-full flex-col items-stretch justify-center gap-3 sm:w-auto sm:flex-row sm:items-center">
            <Link
              to="/tenders"
              className="inline-flex h-10 items-center justify-center gap-2 rounded-md bg-teal px-5 text-sm font-semibold text-white transition-colors hover:bg-teal-700 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-teal"
            >
              <FolderKanban className="h-4 w-4 shrink-0" aria-hidden="true" />
              <span>Open Tender Library</span>
              <ArrowRight className="h-4 w-4 shrink-0" aria-hidden="true" />
            </Link>

            <Link
              to="/dashboard"
              className="inline-flex h-10 items-center justify-center gap-2 rounded-md border border-border bg-surface px-5 text-sm font-semibold text-ink transition-colors hover:bg-canvas focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-teal"
            >
              Return to Dashboard
            </Link>
          </div>
        </CardContent>
      </Card>

      {/* Explanatory 4-Step Workflow Guidance */}
      <section aria-labelledby="bid-workflow-heading" className="space-y-3">
        <h3
          id="bid-workflow-heading"
          className="text-xs font-semibold uppercase tracking-wider text-ink-muted"
        >
          How proposal preparation works
        </h3>

        <ol className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {WORKFLOW_STEPS.map((item) => {
            const Icon = item.icon;
            return (
              <li
                key={item.step}
                className="flex flex-col rounded-lg border border-border bg-surface p-4 shadow-sm"
              >
                <div className="mb-3 flex items-center justify-between">
                  <span className="inline-flex h-6 w-6 items-center justify-center rounded-full bg-navy text-[11px] font-semibold text-white">
                    {item.step}
                  </span>
                  <Icon className="h-4 w-4 text-teal" aria-hidden="true" />
                </div>
                <p className="text-sm font-semibold text-navy">{item.title}</p>
                <p className="mt-1 text-xs leading-relaxed text-ink-muted">
                  {item.description}
                </p>
              </li>
            );
          })}
        </ol>
      </section>
    </div>
  );
}
