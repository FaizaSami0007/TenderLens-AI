import * as React from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { Eye, EyeOff, ShieldCheck } from "lucide-react";
import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { ApiClientError } from "@/lib/api/client";
import { useAuth } from "@/lib/auth/auth-context";

export function LoginPage() {
  const { login, sessionMessage, clearSessionMessage } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const locationState = location.state as {
    registrationSuccess?: string;
    from?: { pathname?: string; search?: string };
  } | null;
  const registrationSuccess = locationState?.registrationSuccess;
  const rawFromPath = locationState?.from?.pathname;
  const returnTo =
    rawFromPath && rawFromPath.startsWith("/") && !rawFromPath.startsWith("//")
      ? `${rawFromPath}${locationState?.from?.search ?? ""}`
      : "/dashboard";

  const [email, setEmail] = React.useState("");
  const [password, setPassword] = React.useState("");
  const [showPassword, setShowPassword] = React.useState(false);
  const [submitting, setSubmitting] = React.useState(false);
  const [error, setError] = React.useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    clearSessionMessage();
    setError(null);

    if (!email.trim() || !password) {
      setError("Please enter both your email address and password.");
      return;
    }

    setSubmitting(true);
    try {
      await login({ email: email.trim(), password });
      navigate(returnTo, { replace: true });
    } catch (err) {
      if (err instanceof ApiClientError) {
        setError(err.message);
      } else {
        setError("Unable to sign in right now. Please try again.");
      }
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-canvas px-4 py-8">
      <div className="w-full max-w-[420px] space-y-6">
        <div className="text-center">
          <div className="mx-auto mb-3 flex h-11 w-11 items-center justify-center rounded-lg bg-navy text-white">
            <ShieldCheck className="h-6 w-6 text-teal" aria-hidden="true" />
          </div>
          <h1 className="text-2xl font-semibold text-navy">Sign in to TenderLens AI</h1>
          <p className="mt-1 text-sm text-ink-muted">
            Tender intelligence &amp; bid preparation workspace
          </p>
        </div>

        <Card>
          <CardContent className="space-y-4 pt-6">
            {registrationSuccess && !error && (
              <Alert variant="success">{registrationSuccess}</Alert>
            )}
            {sessionMessage && <Alert variant="warning">{sessionMessage}</Alert>}
            {error && <Alert variant="error">{error}</Alert>}

            <form onSubmit={handleSubmit} className="space-y-4" noValidate>
              <div className="space-y-1.5">
                <Label htmlFor="login-email" requiredMark>
                  Email address
                </Label>
                <Input
                  id="login-email"
                  type="email"
                  autoComplete="email"
                  placeholder="tariq@company.pk"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  hasError={Boolean(error && !email.trim())}
                  required
                />
              </div>

              <div className="space-y-1.5">
                <Label htmlFor="login-password" requiredMark>
                  Password
                </Label>
                <div className="relative">
                  <Input
                    id="login-password"
                    type={showPassword ? "text" : "password"}
                    autoComplete="current-password"
                    placeholder="Enter your password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    hasError={Boolean(error && !password)}
                    className="pr-10"
                    required
                  />
                  <button
                    type="button"
                    onClick={() => setShowPassword((prev) => !prev)}
                    aria-label={showPassword ? "Hide password" : "Show password"}
                    aria-pressed={showPassword}
                    className="absolute right-2.5 top-1/2 -translate-y-1/2 rounded p-1 text-ink-muted hover:text-ink focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-teal"
                  >
                    {showPassword ? (
                      <Eye className="h-4 w-4" aria-hidden="true" />
                    ) : (
                      <EyeOff className="h-4 w-4" aria-hidden="true" />
                    )}
                  </button>
                </div>
              </div>

              <Button type="submit" className="w-full" isLoading={submitting}>
                {submitting ? "Signing in..." : "Sign In"}
              </Button>
            </form>

            <p className="text-center text-sm text-ink-muted">
              New to TenderLens AI?{" "}
              <Link to="/register" className="font-semibold text-teal hover:text-teal-700">
                Create a workspace
              </Link>
            </p>
          </CardContent>
        </Card>

        <p className="text-center text-xs text-ink-muted">
          Decision-support platform only. Does not guarantee legal eligibility or bid awards.
        </p>
      </div>
    </div>
  );
}
