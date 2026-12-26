import { Link } from "react-router-dom";
import { ArrowRight, FileEdit, FolderKanban } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export function BidWorkspaceGuidePage() {
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-semibold text-navy">Bid Workspace</h2>
        <p className="mt-1 text-sm text-ink-muted">
          Proposal preparation is scoped to each individual tender workspace.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <FileEdit className="h-4 w-4 text-teal" aria-hidden="true" />
            Select a Tender to Draft Your Proposal
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <p className="text-sm text-ink-muted">
            To draft proposal sections, review the compliance response matrix, manage immutable
            versions, or export a DOCX bid document, open a tender from the Tender Library and
            switch to its Proposal tab.
          </p>
          <div className="flex flex-wrap gap-3">
            <Link to="/tenders">
              <Button variant="primary" size="md">
                <FolderKanban className="h-4 w-4" aria-hidden="true" />
                Open Tender Library
                <ArrowRight className="h-4 w-4" aria-hidden="true" />
              </Button>
            </Link>
            <Link to="/dashboard">
              <Button variant="secondary" size="md">
                Return to Dashboard
              </Button>
            </Link>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
