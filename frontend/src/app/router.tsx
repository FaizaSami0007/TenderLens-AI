import { Navigate, Route, Routes } from "react-router-dom";
import { AppShell } from "@/components/layout/AppShell";
import { LoginPage } from "@/features/auth/LoginPage";
import { RegisterPage } from "@/features/auth/RegisterPage";
import { CompanyDocumentsPage } from "@/features/company/CompanyDocumentsPage";
import { CompanyProfilePage } from "@/features/company/CompanyProfilePage";
import { ComplianceCenterPage } from "@/features/compliance/ComplianceCenterPage";
import { DashboardPage } from "@/features/dashboard/DashboardPage";
import { HelpPage } from "@/features/settings/HelpPage";
import {
  ModulePlaceholderPage,
  NotFoundPage,
} from "@/features/settings/ModulePlaceholderPage";
import { SettingsPage } from "@/features/settings/SettingsPage";
import { BidWorkspaceGuidePage } from "@/features/tenders/BidWorkspaceGuidePage";
import { TenderDetailPage } from "@/features/tenders/TenderDetailPage";
import { TenderLibraryPage } from "@/features/tenders/TenderLibraryPage";
import { TenderUploadPage } from "@/features/tenders/TenderUploadPage";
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

          <Route path="/tenders" element={<TenderLibraryPage />} />
          <Route path="/tenders/upload" element={<TenderUploadPage />} />
          <Route path="/tenders/:tenderId" element={<TenderDetailPage />} />
          <Route path="/company/documents" element={<CompanyDocumentsPage />} />
          <Route path="/compliance" element={<ComplianceCenterPage />} />
          <Route path="/bid-workspace" element={<BidWorkspaceGuidePage />} />
          <Route
            path="/deadlines"
            element={
              <ModulePlaceholderPage
                title="Deadlines"
                phaseLabel="Standalone module planned"
                description="Standalone cross-tender deadline tracking is not yet implemented. You can view and manage submission deadlines per tender in the Tender Library."
                actionTo="/tenders"
                actionLabel="Open Tender Library"
              />
            }
          />
          <Route
            path="/reports"
            element={
              <ModulePlaceholderPage
                title="Reports"
                phaseLabel="Standalone module planned"
                description="Standalone cross-tender reporting is not yet implemented. Per-tender proposal DOCX export is available inside each tender's Proposal tab."
                actionTo="/tenders"
                actionLabel="Open Tender Library"
              />
            }
          />
        </Route>
      </Route>

      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  );
}
