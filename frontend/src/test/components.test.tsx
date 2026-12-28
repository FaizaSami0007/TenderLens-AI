import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { AppShell } from "@/components/layout/AppShell";
import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { AuthProvider } from "@/lib/auth/auth-context";

describe("Design System Components", () => {
  it("renders Button loading state with aria-busy and disabled", () => {
    render(<Button isLoading>Saving</Button>);
    const btn = screen.getByRole("button", { name: /saving/i });
    expect(btn).toBeDisabled();
    expect(btn).toHaveAttribute("aria-busy", "true");
  });

  it("renders Input error state with aria-invalid", () => {
    render(<Input aria-label="Company" hasError />);
    expect(screen.getByLabelText("Company")).toHaveAttribute("aria-invalid", "true");
  });

  it("renders Alert error with role=alert", () => {
    render(<Alert variant="error">Invalid input</Alert>);
    expect(screen.getByRole("alert")).toHaveTextContent("Invalid input");
  });

  it("toggles sidebar collapse in AppShell", async () => {
    const user = userEvent.setup();
    render(
      <MemoryRouter initialEntries={["/dashboard"]}>
        <AuthProvider>
          <AppShell />
        </AuthProvider>
      </MemoryRouter>
    );
    const collapseBtn = screen.getByRole("button", { name: /collapse sidebar/i });
    await user.click(collapseBtn);
    expect(screen.getByRole("button", { name: /expand sidebar/i })).toBeInTheDocument();
  });

  it("highlights only Upload Tender on /tenders/upload and only Tender Library on /tenders", async () => {
    const user = userEvent.setup();
    render(
      <MemoryRouter initialEntries={["/tenders/upload"]}>
        <AuthProvider>
          <Routes>
            <Route element={<AppShell />}>
              <Route path="/tenders" element={<div>Tender Library Page</div>} />
              <Route path="/tenders/upload" element={<div>Upload Tender Page</div>} />
              <Route path="/dashboard" element={<div>Dashboard Page</div>} />
              <Route path="/company/profile" element={<div>Company Profile Page</div>} />
            </Route>
          </Routes>
        </AuthProvider>
      </MemoryRouter>
    );

    const uploadLink = screen.getByRole("link", { name: /upload tender/i });
    const libraryLink = screen.getByRole("link", { name: /tender library/i });
    const dashboardLink = screen.getByRole("link", { name: /dashboard/i });

    expect(uploadLink).toHaveClass("bg-teal", "text-white");
    expect(uploadLink).toHaveAttribute("aria-current", "page");
    expect(libraryLink).not.toHaveClass("bg-teal");
    expect(libraryLink).not.toHaveAttribute("aria-current", "page");
    expect(dashboardLink).not.toHaveClass("bg-teal");

    // Navigate to Tender Library and verify exclusive active state switches immediately
    await user.click(libraryLink);
    expect(screen.getByText("Tender Library Page")).toBeInTheDocument();
    expect(libraryLink).toHaveClass("bg-teal", "text-white");
    expect(libraryLink).toHaveAttribute("aria-current", "page");
    expect(uploadLink).not.toHaveClass("bg-teal");
    expect(uploadLink).not.toHaveAttribute("aria-current", "page");

    // Navigate back to Upload Tender
    await user.click(uploadLink);
    expect(screen.getByText("Upload Tender Page")).toBeInTheDocument();
    expect(uploadLink).toHaveClass("bg-teal", "text-white");
    expect(libraryLink).not.toHaveClass("bg-teal");
  });

  it.each([
    ["/dashboard", "Dashboard"],
    ["/company/profile", "Company Profile"],
    ["/company/documents", "Company Documents"],
    ["/compliance", "Compliance Center"],
    ["/bid-workspace", "Bid Workspace"],
  ])("highlights only %s (%s) exclusively", (routePath, expectedLabel) => {
    render(
      <MemoryRouter initialEntries={[routePath]}>
        <AuthProvider>
          <Routes>
            <Route element={<AppShell />}>
              <Route path="*" element={<div>Page</div>} />
            </Route>
          </Routes>
        </AuthProvider>
      </MemoryRouter>
    );

    const activeLinks = screen
      .getAllByRole("link")
      .filter((el) => el.classList.contains("bg-teal"));
    expect(activeLinks).toHaveLength(1);
    expect(activeLinks[0]).toHaveTextContent(expectedLabel);
  });

  it("renders Bid Workspace, Deadlines, and Reports without P10 development badges", () => {
    render(
      <MemoryRouter initialEntries={["/dashboard"]}>
        <AuthProvider>
          <Routes>
            <Route element={<AppShell />}>
              <Route path="/dashboard" element={<div>Dashboard Page</div>} />
            </Route>
          </Routes>
        </AuthProvider>
      </MemoryRouter>
    );

    expect(screen.getByRole("link", { name: /bid workspace/i })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /deadlines/i })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /reports/i })).toBeInTheDocument();
    expect(screen.queryByText("P10")).not.toBeInTheDocument();
  });
});
