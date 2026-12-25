import { HelpCircle } from "lucide-react";
import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export function HelpPage() {
  return (
    <div className="space-y-6">
      <div className="flex items-center gap-3">
        <HelpCircle className="h-6 w-6 text-navy" aria-hidden="true" />
        <div>
          <h2 className="text-xl font-semibold text-navy">Help &amp; Advisory Guide</h2>
          <p className="text-sm text-ink-muted">
            Understanding TenderLens AI status labels and decision-support boundaries.
          </p>
        </div>
      </div>

      <Alert variant="warning" title="Advisory Disclaimer">
        TenderLens AI is an internal decision-support tool. It does not provide legal advice,
        official procurement authority determinations, or tender-winning probability.
      </Alert>

      <Card>
        <CardHeader>
          <CardTitle>Compliance Status Definitions</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3 text-sm">
          <div className="flex items-center gap-3">
            <Badge variant="matched">Matched</Badge>
            <span className="text-ink-muted">
              Supporting company evidence is linked and has been reviewed by a human user.
            </span>
          </div>
          <div className="flex items-center gap-3">
            <Badge variant="verification">Needs Verification</Badge>
            <span className="text-ink-muted">
              Candidate evidence is unreviewed, expired, or requires human confirmation.
            </span>
          </div>
          <div className="flex items-center gap-3">
            <Badge variant="gap">Gap Identified</Badge>
            <span className="text-ink-muted">
              No suitable company evidence is linked or the evidence does not satisfy the condition.
            </span>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
