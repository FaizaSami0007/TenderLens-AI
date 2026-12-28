import { Navigate, Outlet, useLocation } from "react-router-dom";
import { useAuth } from "@/lib/auth/auth-context";

function getSafeReturnPath(state: unknown): string {
  const from = (state as { from?: { pathname?: string; search?: string } } | null)?.from;
  if (!from?.pathname) return "/dashboard";
  // Reject external / protocol-relative URLs to prevent open redirects
  if (!from.pathname.startsWith("/") || from.pathname.startsWith("//")) {
    return "/dashboard";
  }
  return `${from.pathname}${from.search ?? ""}`;
}

function AuthInitializingScreen() {
  return (
    <div
      className="flex min-h-screen items-center justify-center bg-canvas text-sm text-ink-muted"
      role="status"
      aria-live="polite"
    >
      Restoring session...
    </div>
  );
}

export function ProtectedRoute() {
  const { isAuthenticated, isInitializing } = useAuth();
  const location = useLocation();
  if (isInitializing) {
    return <AuthInitializingScreen />;
  }
  if (!isAuthenticated) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }
  return <Outlet />;
}

export function PublicOnlyRoute() {
  const { isAuthenticated, isInitializing } = useAuth();
  const location = useLocation();
  if (isInitializing) {
    return <AuthInitializingScreen />;
  }
  if (isAuthenticated) {
    return <Navigate to={getSafeReturnPath(location.state)} replace />;
  }
  return <Outlet />;
}
