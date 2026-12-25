import * as React from "react";
import { NavLink, Outlet, useLocation, useNavigate } from "react-router-dom";
import {
  Building2,
  CalendarClock,
  ChevronLeft,
  ChevronRight,
  FileBarChart2,
  FileCheck2,
  FileEdit,
  FolderKanban,
  HelpCircle,
  LayoutDashboard,
  LogOut,
  Menu,
  Settings,
  ShieldCheck,
  UploadCloud,
  X,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { useAuth } from "@/lib/auth/auth-context";
import { cn } from "@/lib/utils";

interface NavItem {
  label: string;
  to: string;
  icon: React.ComponentType<{ className?: string }>;
  upcomingPhase?: string;
}

interface NavGroup {
  title: string;
  items: NavItem[];
}

const NAV_GROUPS: NavGroup[] = [
  {
    title: "Core",
    items: [
      { label: "Dashboard", to: "/dashboard", icon: LayoutDashboard },
      { label: "Tender Library", to: "/tenders", icon: FolderKanban, upcomingPhase: "P6" },
      { label: "Upload Tender", to: "/tenders/upload", icon: UploadCloud, upcomingPhase: "P6" },
    ],
  },
  {
    title: "Company",
    items: [
      { label: "Company Profile", to: "/company/profile", icon: Building2 },
      {
        label: "Company Documents",
        to: "/company/documents",
        icon: FileCheck2,
        upcomingPhase: "P6",
      },
    ],
  },
  {
    title: "Bid & Review",
    items: [
      {
        label: "Compliance Center",
        to: "/compliance",
        icon: ShieldCheck,
        upcomingPhase: "P8",
      },
      { label: "Bid Workspace", to: "/bid-workspace", icon: FileEdit, upcomingPhase: "P10" },
      { label: "Deadlines", to: "/deadlines", icon: CalendarClock, upcomingPhase: "P10" },
      { label: "Reports", to: "/reports", icon: FileBarChart2, upcomingPhase: "P10" },
    ],
  },
  {
    title: "System",
    items: [
      { label: "Settings", to: "/settings", icon: Settings },
      { label: "Help", to: "/help", icon: HelpCircle },
    ],
  },
];

const ROUTE_TITLES: Record<string, string> = {
  "/dashboard": "Dashboard",
  "/company/profile": "Company Profile",
  "/settings": "Settings",
  "/help": "Help & Advisory Notice",
  "/tenders": "Tender Library",
  "/tenders/upload": "Upload Tender",
  "/company/documents": "Company Documents",
  "/compliance": "Compliance Center",
  "/bid-workspace": "Bid Workspace",
  "/deadlines": "Deadlines",
  "/reports": "Reports",
};

export function AppShell() {
  const { user, logout } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();
  const [collapsed, setCollapsed] = React.useState(false);
  const [mobileOpen, setMobileOpen] = React.useState(false);

  const pageTitle = ROUTE_TITLES[location.pathname] ?? "Workspace";

  React.useEffect(() => {
    setMobileOpen(false);
  }, [location.pathname]);

  const handleLogout = async () => {
    await logout();
    navigate("/login", { replace: true });
  };

  const renderNavLinks = (isCollapsed: boolean) => (
    <div className="flex flex-1 flex-col gap-5 overflow-y-auto px-3 py-4">
      {NAV_GROUPS.map((group) => (
        <div key={group.title}>
          {!isCollapsed && (
            <p className="mb-1.5 px-2.5 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
              {group.title}
            </p>
          )}
          <ul className="space-y-1">
            {group.items.map((item) => {
              const Icon = item.icon;
              return (
                <li key={item.to}>
                  <NavLink
                    to={item.to}
                    title={isCollapsed ? item.label : undefined}
                    className={({ isActive }) =>
                      cn(
                        "flex items-center justify-between rounded-md px-2.5 py-2 text-[13px] font-medium transition-colors focus-visible:outline focus-visible:outline-2 focus-visible:outline-teal",
                        isActive
                          ? "bg-teal text-white"
                          : "text-slate-200 hover:bg-white/10 hover:text-white",
                        isCollapsed && "justify-center px-2"
                      )
                    }
                  >
                    <span className="flex items-center gap-2.5 min-w-0">
                      <Icon className="h-4 w-4 shrink-0" aria-hidden="true" />
                      {!isCollapsed && <span className="truncate">{item.label}</span>}
                    </span>
                    {!isCollapsed && item.upcomingPhase && (
                      <span className="ml-2 rounded bg-white/15 px-1.5 py-0.5 text-[10px] font-semibold text-slate-200">
                        {item.upcomingPhase}
                      </span>
                    )}
                  </NavLink>
                </li>
              );
            })}
          </ul>
        </div>
      ))}
    </div>
  );

  return (
    <div className="flex min-h-screen bg-canvas text-ink">
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:fixed focus:left-4 focus:top-4 focus:z-50 focus:rounded-md focus:bg-navy focus:px-4 focus:py-2 focus:text-sm focus:font-semibold focus:text-white"
      >
        Skip to main content
      </a>

      {/* Desktop Sidebar */}
      <aside
        aria-label="Main navigation"
        className={cn(
          "hidden md:flex md:flex-col md:bg-navy md:text-white transition-all duration-200 shrink-0",
          collapsed ? "md:w-16" : "md:w-[248px]"
        )}
      >
        <div
          className={cn(
            "flex h-14 items-center border-b border-white/10 px-4",
            collapsed ? "justify-center" : "justify-between"
          )}
        >
          {!collapsed && (
            <span className="text-base font-bold tracking-tight text-white">
              TenderLens <span className="text-teal">AI</span>
            </span>
          )}
          <button
            type="button"
            onClick={() => setCollapsed((c) => !c)}
            aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
            className="rounded p-1.5 text-slate-300 hover:bg-white/10 hover:text-white"
          >
            {collapsed ? (
              <ChevronRight className="h-4 w-4" aria-hidden="true" />
            ) : (
              <ChevronLeft className="h-4 w-4" aria-hidden="true" />
            )}
          </button>
        </div>
        <nav aria-label="Primary">{renderNavLinks(collapsed)}</nav>
      </aside>

      {/* Mobile Navigation Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-40 flex md:hidden" role="dialog" aria-modal="true" aria-label="Navigation menu">
          <div
            className="fixed inset-0 bg-navy/50"
            onClick={() => setMobileOpen(false)}
            aria-hidden="true"
          />
          <aside className="relative z-50 flex w-[248px] flex-col bg-navy text-white">
            <div className="flex h-14 items-center justify-between border-b border-white/10 px-4">
              <span className="text-base font-bold text-white">
                TenderLens <span className="text-teal">AI</span>
              </span>
              <button
                type="button"
                onClick={() => setMobileOpen(false)}
                aria-label="Close navigation menu"
                className="rounded p-1.5 text-slate-300 hover:bg-white/10 hover:text-white"
              >
                <X className="h-5 w-5" aria-hidden="true" />
              </button>
            </div>
            <nav aria-label="Mobile primary">{renderNavLinks(false)}</nav>
          </aside>
        </div>
      )}

      {/* Main Content Area */}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-20 flex h-14 items-center justify-between border-b border-border bg-surface px-4 md:px-6">
          <div className="flex items-center gap-3 min-w-0">
            <button
              type="button"
              onClick={() => setMobileOpen(true)}
              aria-label="Open navigation menu"
              className="rounded-md p-2 text-ink hover:bg-canvas md:hidden"
            >
              <Menu className="h-5 w-5" aria-hidden="true" />
            </button>
            <h1 className="truncate text-base font-semibold text-navy md:text-lg">
              {pageTitle}
            </h1>
          </div>

          <div className="flex items-center gap-3">
            {user && (
              <div className="hidden sm:flex items-center gap-2 rounded-md border border-border bg-canvas px-2.5 py-1 text-xs">
                <Building2 className="h-3.5 w-3.5 text-navy" aria-hidden="true" />
                <span className="max-w-[160px] truncate font-medium text-ink">
                  {user.company_name}
                </span>
                <span className="rounded bg-surface px-1.5 py-0.5 text-[11px] text-ink-muted border border-border">
                  {user.role}
                </span>
              </div>
            )}
            <Button
              type="button"
              variant="secondary"
              size="sm"
              onClick={handleLogout}
              aria-label="Sign out"
            >
              <LogOut className="h-3.5 w-3.5" aria-hidden="true" />
              <span className="hidden sm:inline">Sign Out</span>
            </Button>
          </div>
        </header>

        <main id="main-content" className="mx-auto w-full max-w-[1360px] flex-1 p-4 md:p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
