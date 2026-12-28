import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";
import { AppRouter } from "@/app/router";
import { apiClient, ApiClientError, setAccessToken } from "@/lib/api/client";
import { AuthProvider } from "@/lib/auth/auth-context";

function renderApp(initialPath: string) {
  return render(
    <MemoryRouter initialEntries={[initialPath]}>
      <AuthProvider>
        <AppRouter />
      </AuthProvider>
    </MemoryRouter>
  );
}

describe("Authentication & Route Protection", () => {
  afterEach(() => {
    setAccessToken(null);
    vi.restoreAllMocks();
  });

  it("redirects unauthenticated user from /dashboard to /login", async () => {
    vi.spyOn(apiClient, "refresh").mockRejectedValue(
      new ApiClientError({
        status: 401,
        code: "INVALID_REFRESH_TOKEN",
        message: "Refresh session is missing or expired.",
      })
    );
    renderApp("/dashboard");
    await waitFor(() => {
      expect(screen.getByRole("heading", { name: /sign in to tenderlens ai/i })).toBeInTheDocument();
    });
  });

  it("shows loading state while restoring session and keeps user on /dashboard when refresh succeeds", async () => {
    let resolveRefresh!: (value: {
      access_token: string;
      token_type: "bearer";
      user_id: string;
      company_id: string;
      role: string;
    }) => void;
    const refreshPromise = new Promise<{
      access_token: string;
      token_type: "bearer";
      user_id: string;
      company_id: string;
      role: string;
    }>((resolve) => {
      resolveRefresh = resolve;
    });

    vi.spyOn(apiClient, "refresh").mockReturnValue(refreshPromise);
    vi.spyOn(apiClient, "me").mockResolvedValue({
      id: "u1",
      full_name: "Tariq Mahmood",
      email: "tariq@lahoresoft.pk",
      company_id: "c1",
      company_name: "LahoreSoft Pvt Ltd",
      role: "Company Admin",
    });

    renderApp("/dashboard");
    expect(screen.getByText(/restoring session/i)).toBeInTheDocument();
    expect(
      screen.queryByRole("heading", { name: /sign in to tenderlens ai/i })
    ).not.toBeInTheDocument();

    resolveRefresh({
      access_token: "restored-jwt-123",
      token_type: "bearer",
      user_id: "u1",
      company_id: "c1",
      role: "Company Admin",
    });

    await waitFor(() => {
      expect(screen.getByText(/welcome back, tariq mahmood/i)).toBeInTheDocument();
    });
  });

  it("validates login form and toggles password visibility", async () => {
    vi.spyOn(apiClient, "refresh").mockRejectedValue(
      new ApiClientError({
        status: 401,
        code: "INVALID_REFRESH_TOKEN",
        message: "Refresh session is missing or expired.",
      })
    );
    const user = userEvent.setup();
    renderApp("/login");
    await waitFor(() => {
      expect(screen.getByRole("button", { name: /sign in/i })).toBeInTheDocument();
    });

    await user.click(screen.getByRole("button", { name: /sign in/i }));
    expect(screen.getByRole("alert")).toHaveTextContent(/enter both your email/i);

    const pwdInput = screen.getByLabelText(/password/i, { selector: "input" });
    expect(pwdInput).toHaveAttribute("type", "password");
    await user.click(screen.getByRole("button", { name: /show password/i }));
    expect(pwdInput).toHaveAttribute("type", "text");
  });

  it("handles successful login, dashboard access, and logout", async () => {
    const user = userEvent.setup();
    vi.spyOn(apiClient, "refresh").mockRejectedValue(
      new ApiClientError({
        status: 401,
        code: "INVALID_REFRESH_TOKEN",
        message: "Refresh session is missing or expired.",
      })
    );
    vi.spyOn(apiClient, "login").mockResolvedValue({
      access_token: "jwt-123",
      token_type: "bearer",
      user_id: "u1",
      company_id: "c1",
      role: "Company Admin",
    });
    vi.spyOn(apiClient, "me").mockResolvedValue({
      id: "u1",
      full_name: "Tariq Mahmood",
      email: "tariq@lahoresoft.pk",
      company_id: "c1",
      company_name: "LahoreSoft Pvt Ltd",
      role: "Company Admin",
    });
    vi.spyOn(apiClient, "logout").mockResolvedValue({ message: "Successfully logged out." });

    renderApp("/login");
    await user.type(await screen.findByLabelText(/email address/i), "tariq@lahoresoft.pk");
    await user.type(screen.getByLabelText(/password/i, { selector: "input" }), "Password123");
    await user.click(screen.getByRole("button", { name: /sign in/i }));

    await waitFor(() => {
      expect(screen.getByText(/welcome back, tariq mahmood/i)).toBeInTheDocument();
    });

    await user.click(screen.getByRole("button", { name: /sign out/i }));
    await waitFor(() => {
      expect(screen.getByRole("heading", { name: /sign in to tenderlens ai/i })).toBeInTheDocument();
    });
  });

  it("shows backend error on failed login", async () => {
    const user = userEvent.setup();
    vi.spyOn(apiClient, "refresh").mockRejectedValue(
      new ApiClientError({
        status: 401,
        code: "INVALID_REFRESH_TOKEN",
        message: "Refresh session is missing or expired.",
      })
    );
    vi.spyOn(apiClient, "login").mockRejectedValue(
      new ApiClientError({
        status: 401,
        code: "INVALID_CREDENTIALS",
        message: "Invalid email or password.",
      })
    );

    renderApp("/login");
    await user.type(await screen.findByLabelText(/email address/i), "bad@co.pk");
    await user.type(screen.getByLabelText(/password/i, { selector: "input" }), "WrongPass1");
    await user.click(screen.getByRole("button", { name: /sign in/i }));

    await waitFor(() => {
      expect(screen.getByRole("alert")).toHaveTextContent("Invalid email or password.");
    });
  });

  it("validates registration password strength and confirmation match", async () => {
    vi.spyOn(apiClient, "refresh").mockRejectedValue(
      new ApiClientError({
        status: 401,
        code: "INVALID_REFRESH_TOKEN",
        message: "Refresh session is missing or expired.",
      })
    );
    const user = userEvent.setup();
    renderApp("/register");
    await waitFor(() => {
      expect(screen.getByLabelText(/full name/i)).toBeInTheDocument();
    });

    await user.type(screen.getByLabelText(/full name/i), "Ayesha Siddiqui");
    await user.type(screen.getByLabelText(/work email/i), "ayesha@isb.pk");
    await user.type(screen.getByLabelText(/company name/i), "ISB Tech");
    await user.type(screen.getByLabelText(/^password/i, { selector: "input" }), "Password123");
    await user.type(screen.getByLabelText(/confirm password/i, { selector: "input" }), "Mismatch123");
    await user.click(screen.getByRole("button", { name: /create account/i }));

    expect(screen.getByRole("alert")).toHaveTextContent("Passwords do not match.");
  });

  it("skips redundant /auth/me call when refresh or login includes user context", async () => {
    vi.spyOn(apiClient, "refresh").mockResolvedValue({
      access_token: "restored-jwt-with-user",
      token_type: "bearer",
      user_id: "u1",
      company_id: "c1",
      role: "Company Admin",
      user: {
        id: "u1",
        full_name: "Tariq Mahmood",
        email: "tariq@lahoresoft.pk",
        company_id: "c1",
        company_name: "LahoreSoft Pvt Ltd",
        role: "Company Admin",
      },
    });
    const meSpy = vi.spyOn(apiClient, "me");

    renderApp("/dashboard");

    await waitFor(() => {
      expect(screen.getByText(/welcome back, tariq mahmood/i)).toBeInTheDocument();
    });
    expect(meSpy).not.toHaveBeenCalled();
  });
});
