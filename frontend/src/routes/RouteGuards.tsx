import { Navigate, Outlet } from "react-router-dom";
import { useAuth } from "@/lib/auth/auth-context";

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
  if (isInitializing) {
    return <AuthInitializingScreen />;
  }
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }
  return <Outlet />;
}

export function PublicOnlyRoute() {
  const { isAuthenticated, isInitializing } = useAuth();
  if (isInitializing) {
    return <AuthInitializingScreen />;
  }
  if (isAuthenticated) {
    return <Navigate to="/dashboard" replace />;
  }
  return <Outlet />;
}
