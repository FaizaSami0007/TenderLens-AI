import { Navigate, Route, Routes } from "react-router-dom";
import { AppShell } from "@/components/layout/AppShell";
import { LoginPage } from "@/features/auth/LoginPage";
import { RegisterPage } from "@/features/auth/RegisterPage";
import { CompanyProfilePage } from "@/features/company/CompanyProfilePage";
import { DashboardPage } from "@/features/dashboard/DashboardPage";
import { HelpPage } from "@/features/settings/HelpPage";
import {
  ModulePlaceholderPage,
  NotFoundPage,
} from "@/features/settings/ModulePlaceholderPage";
import { SettingsPage } from "@/features/settings/SettingsPage";
import { ProtectedRoute, PublicOnlyRoute } from "@/routes/RouteGuards";

export function AppRouter() {
  return (
    <Routes>
      <Route path="/" element={<Navigate to="/dashboard" replace />} />

      <Route element={<PublicOnlyRoute />}>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
      </Route>

      <Route element={<ProtectedRoute />}>
        <Route element={<AppShell />}>
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/company/profile" element={<CompanyProfilePage />} />
          <Route path="/settings" element={<SettingsPage />} />
          <Route path="/help" element={<HelpPage />} />

          {/* Future-phase module placeholders */}
          <Route
            path="/tenders"
            element={
              <ModulePlaceholderPage
                title="Tender Library"
                phaseLabel="Planned for Phase 6"
                description="Tender workspace listing, search, and multi-authority filtering will be enabled in Phase 6."
              />
            }
          />
          <Route
            path="/tenders/upload"
            element={
              <ModulePlaceholderPage
                title="Upload Tender"
                phaseLabel="Planned for Phase 6"
                description="Validated PDF upload and page-aware text extraction will be enabled in Phase 6."
              />
            }
          />
          <Route
            path="/company/documents"
            element={
              <ModulePlaceholderPage
                title="Company Documents"
                phaseLabel="Planned for Phase 6"
                description="Private company evidence upload, expiry tracking, and verification lifecycle will be enabled in Phase 6."
              />
            }
          />
          <Route
            path="/compliance"
            element={
              <ModulePlaceholderPage
                title="Compliance Center"
                phaseLabel="Planned for Phase 8"
                description="Evidence matching and human-reviewed compliance checklists will be enabled in Phase 8."
              />
            }
          />
          <Route
            path="/bid-workspace"
            element={
              <ModulePlaceholderPage
                title="Bid Workspace"
                phaseLabel="Planned for Phase 10"
                description="Editable proposal drafting grounded in verified company facts will be enabled in Phase 10."
              />
            }
          />
          <Route
            path="/deadlines"
            element={
              <ModulePlaceholderPage
                title="Deadlines"
                phaseLabel="Planned for Phase 10"
                description="Tender submission deadlines and milestone confirmation will be enabled in Phase 10."
              />
            }
          />
          <Route
            path="/reports"
            element={
              <ModulePlaceholderPage
                title="Reports"
                phaseLabel="Planned for Phase 10"
                description="Grounded tender analysis reports and exports will be enabled in Phase 10."
              />
            }
          />
        </Route>
      </Route>

      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  );
}
