import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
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
});
