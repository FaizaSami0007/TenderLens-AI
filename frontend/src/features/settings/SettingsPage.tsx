import { Shield } from "lucide-react";
import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { useAuth } from "@/lib/auth/auth-context";

export function SettingsPage() {
  const { user } = useAuth();

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-semibold text-navy">Workspace &amp; Account Settings</h2>
        <p className="mt-1 text-sm text-ink-muted">
          Review your current account identity, active company workspace, and session security.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Active Identity</CardTitle>
        </CardHeader>
        <CardContent className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div>
            <p className="text-xs font-medium text-ink-muted">Full Name</p>
            <p className="mt-0.5 text-sm font-medium text-ink">{user?.full_name}</p>
          </div>
          <div>
            <p className="text-xs font-medium text-ink-muted">Email</p>
            <p className="mt-0.5 text-sm font-medium text-ink">{user?.email}</p>
          </div>
          <div>
            <p className="text-xs font-medium text-ink-muted">Company Workspace</p>
            <p className="mt-0.5 text-sm font-medium text-ink">{user?.company_name}</p>
          </div>
          <div>
            <p className="text-xs font-medium text-ink-muted">Assigned Role</p>
            <div className="mt-1">
              <Badge variant="info">{user?.role}</Badge>
            </div>
          </div>
        </CardContent>
      </Card>

      <Alert variant="info" title="Session security">
        <div className="flex items-start gap-2">
          <Shield className="mt-0.5 h-4 w-4 shrink-0 text-status-info" aria-hidden="true" />
          <p>
            Access tokens are kept strictly in memory (never in localStorage). Refreshing the
            browser tab or letting the token expire will prompt you to sign in again until silent
            refresh is enabled in a later phase.
          </p>
        </div>
      </Alert>
    </div>
  );
}
