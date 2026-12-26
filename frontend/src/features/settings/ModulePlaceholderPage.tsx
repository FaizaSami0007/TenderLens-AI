import { Link } from "react-router-dom";
import { Clock } from "lucide-react";
import { Button } from "@/components/ui/button";
import { EmptyState } from "@/components/ui/empty-state";

export function ModulePlaceholderPage({
  title,
  phaseLabel,
  description,
  actionTo = "/dashboard",
  actionLabel = "Return to Dashboard",
}: {
  title: string;
  phaseLabel: string;
  description: string;
  actionTo?: string;
  actionLabel?: string;
}) {
  return (
    <EmptyState
      icon={<Clock className="h-5 w-5" aria-hidden="true" />}
      title={`${title} (${phaseLabel})`}
      description={description}
      action={
        <Link to={actionTo}>
          <Button variant="secondary" size="sm">
            {actionLabel}
          </Button>
        </Link>
      }
    />
  );
}

export function NotFoundPage() {
  return (
    <div className="flex min-h-[60vh] items-center justify-center p-4">
      <EmptyState
        icon={<Clock className="h-5 w-5" aria-hidden="true" />}
        title="Page not found"
        description="The requested page does not exist or you do not have access to it."
        action={
          <Link to="/dashboard">
            <Button variant="primary" size="sm">
              Go to Dashboard
            </Button>
          </Link>
        }
      />
    </div>
  );
}
