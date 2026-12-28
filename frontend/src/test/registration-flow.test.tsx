import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ApiClientError, apiClient, getAccessToken, setAccessToken } from "@/lib/api/client";
import { AuthProvider } from "@/lib/auth/auth-context";
import { ProtectedRoute } from "@/routes/RouteGuards";
import { RegisterPage } from "@/features/auth/RegisterPage";
import { LoginPage } from "@/features/auth/LoginPage";

function renderRegistrationApp(initialPath = "/register") {
  return render(
    <MemoryRouter initialEntries={[initialPath]}>
      <AuthProvider>
        <Routes>
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route element={<ProtectedRoute />}>
            <Route path="/dashboard" element={<div>Dashboard Content</div>} />
          </Route>
        </Routes>
      </AuthProvider>
    </MemoryRouter>,
  );
}

async function fillValidRegistrationForm(user: ReturnType<typeof userEvent.setup>) {
  await user.type(screen.getByPlaceholderText("Tariq Mahmood"), "Tariq Mahmood");
  await user.type(screen.getByPlaceholderText("tariq@lahoresoft.pk"), "tariq@lahoresoft.pk");
  await user.type(screen.getByPlaceholderText("LahoreSoft Pvt Ltd"), "LahoreSoft Pvt Ltd");
  await user.type(
    screen.getByPlaceholderText("At least 8 characters with a letter & number"),
    "Password123",
  );
  await user.type(screen.getByPlaceholderText("Re-enter password"), "Password123");
}

afterEach(() => {
  setAccessToken(null);
  vi.restoreAllMocks();
});

describe("Registration flow without auto-login", () => {
  it("redirects to /login with success message and does not auto-login or call /login, /refresh, or /me", async () => {
    const registerSpy = vi.spyOn(apiClient, "register").mockResolvedValue({
      message: "Your workspace has been created. Please sign in to continue.",
      user_id: "u-1",
      company_id: "c-1",
      role: "Company Admin",
    });
    const loginSpy = vi.spyOn(apiClient, "login");
    const refreshSpy = vi.spyOn(apiClient, "refresh").mockRejectedValue(
      new ApiClientError({
        status: 401,
        code: "INVALID_REFRESH_TOKEN",
        message: "Refresh session is missing or expired.",
      }),
    );
    const meSpy = vi.spyOn(apiClient, "me");

    const user = userEvent.setup({ delay: null });
    renderRegistrationApp("/register");
    await waitFor(() => {
      expect(refreshSpy).toHaveBeenCalledTimes(1);
    });
    refreshSpy.mockClear();

    await fillValidRegistrationForm(user);
    await user.click(screen.getByRole("button", { name: "Create Account" }));

    await waitFor(() => {
      expect(screen.getByText("Sign in to TenderLens AI")).toBeInTheDocument();
    });

    expect(
      screen.getByText("Your workspace has been created. Please sign in to continue."),
    ).toBeInTheDocument();
    expect(screen.queryByText("Dashboard Content")).not.toBeInTheDocument();
    expect(registerSpy).toHaveBeenCalledTimes(1);
    expect(loginSpy).not.toHaveBeenCalled();
    expect(refreshSpy).not.toHaveBeenCalled();
    expect(meSpy).not.toHaveBeenCalled();
    expect(getAccessToken()).toBeNull();
  });

  it("allows newly registered user to manually sign in and reach /dashboard", async () => {
    vi.spyOn(apiClient, "register").mockResolvedValue({
      message: "Your workspace has been created. Please sign in to continue.",
      user_id: "u-1",
      company_id: "c-1",
      role: "Company Admin",
    });
    const loginSpy = vi.spyOn(apiClient, "login").mockResolvedValue({
      access_token: "manual-jwt-token",
      token_type: "bearer",
      user_id: "u-1",
      company_id: "c-1",
      role: "Company Admin",
    });
    vi.spyOn(apiClient, "me").mockResolvedValue({
      id: "u-1",
      full_name: "Tariq Mahmood",
      email: "tariq@lahoresoft.pk",
      company_id: "c-1",
      company_name: "LahoreSoft Pvt Ltd",
      role: "Company Admin",
    });

    const user = userEvent.setup({ delay: null });
    renderRegistrationApp("/register");

    await fillValidRegistrationForm(user);
    await user.click(screen.getByRole("button", { name: "Create Account" }));

    await waitFor(() => {
      expect(screen.getByText("Sign in to TenderLens AI")).toBeInTheDocument();
    });

    await user.type(screen.getByPlaceholderText("tariq@company.pk"), "tariq@lahoresoft.pk");
    await user.type(screen.getByPlaceholderText("Enter your password"), "Password123");
    await user.click(screen.getByRole("button", { name: "Sign In" }));

    await waitFor(() => {
      expect(screen.getByText("Dashboard Content")).toBeInTheDocument();
    });
    expect(loginSpy).toHaveBeenCalledWith({
      email: "tariq@lahoresoft.pk",
      password: "Password123",
    });
  });

  it("displays duplicate email 409 error and stays on /register", async () => {
    vi.spyOn(apiClient, "register").mockRejectedValue(
      new ApiClientError({
        status: 409,
        code: "EMAIL_ALREADY_EXISTS",
        message: "An account with this email already exists.",
      }),
    );

    const user = userEvent.setup({ delay: null });
    renderRegistrationApp("/register");

    await fillValidRegistrationForm(user);
    await user.click(screen.getByRole("button", { name: "Create Account" }));

    await waitFor(() => {
      expect(screen.getByText("An account with this email already exists.")).toBeInTheDocument();
    });
    expect(screen.queryByText("Sign in to TenderLens AI")).not.toBeInTheDocument();
    expect(getAccessToken()).toBeNull();
  });

  it("shows validation errors for invalid input and does not submit", async () => {
    const registerSpy = vi.spyOn(apiClient, "register");
    const user = userEvent.setup({ delay: null });
    renderRegistrationApp("/register");

    await user.type(screen.getByPlaceholderText("Tariq Mahmood"), "T");
    await user.type(
      screen.getByPlaceholderText("At least 8 characters with a letter & number"),
      "short",
    );
    await user.type(screen.getByPlaceholderText("Re-enter password"), "mismatch");
    await user.click(screen.getByRole("button", { name: "Create Account" }));

    expect(registerSpy).not.toHaveBeenCalled();
    expect(screen.queryByText("Sign in to TenderLens AI")).not.toBeInTheDocument();
  });

  it("displays network failure message and stays on /register", async () => {
    vi.spyOn(apiClient, "register").mockRejectedValue(new Error("Network error"));

    const user = userEvent.setup({ delay: null });
    renderRegistrationApp("/register");

    await fillValidRegistrationForm(user);
    await user.click(screen.getByRole("button", { name: "Create Account" }));

    await waitFor(() => {
      expect(screen.getByRole("alert")).toBeInTheDocument();
    });
    expect(screen.queryByText("Sign in to TenderLens AI")).not.toBeInTheDocument();
    expect(getAccessToken()).toBeNull();
  });

  it("disables submit button while submitting to prevent double-submit", async () => {
    let resolveRegister!: (value: {
      message: string;
      user_id: string;
      company_id: string;
      role: string;
    }) => void;
    const registerSpy = vi.spyOn(apiClient, "register").mockImplementation(
      () =>
        new Promise((resolve) => {
          resolveRegister = resolve;
        }),
    );

    const user = userEvent.setup({ delay: null });
    renderRegistrationApp("/register");

    await fillValidRegistrationForm(user);
    const submitBtn = screen.getByRole("button", { name: "Create Account" });
    await user.click(submitBtn);

    await waitFor(() => {
      const loadingBtn = screen.getByRole("button", { name: /Creating workspace/i });
      expect(loadingBtn).toBeDisabled();
    });

    await user.click(screen.getByRole("button", { name: /Creating workspace/i }));
    expect(registerSpy).toHaveBeenCalledTimes(1);

    resolveRegister({
      message: "Your workspace has been created. Please sign in to continue.",
      user_id: "u-1",
      company_id: "c-1",
      role: "Company Admin",
    });

    await waitFor(() => {
      expect(screen.getByText("Sign in to TenderLens AI")).toBeInTheDocument();
    });
  });
});

describe("Independent password visibility controls on RegisterPage", () => {
  it("toggles Password and Confirm Password visibility independently without submitting or losing values", async () => {
    const registerSpy = vi.spyOn(apiClient, "register");
    const user = userEvent.setup({ delay: null });
    renderRegistrationApp("/register");

    const pwdInput = screen.getByPlaceholderText(
      "At least 8 characters with a letter & number",
    ) as HTMLInputElement;
    const confirmInput = screen.getByPlaceholderText("Re-enter password") as HTMLInputElement;

    await user.type(pwdInput, "Password123");
    await user.type(confirmInput, "Password123");

    // 1. Both initially masked with closed-eye (EyeOff) icons
    expect(pwdInput.type).toBe("password");
    expect(confirmInput.type).toBe("password");
    expect(pwdInput.className).toContain("pr-10");
    expect(confirmInput.className).toContain("pr-10");
    expect(
      screen.getByRole("button", { name: "Show password" }).querySelector("svg.lucide-eye-off"),
    ).toBeInTheDocument();
    expect(
      screen
        .getByRole("button", { name: "Show confirm password" })
        .querySelector("svg.lucide-eye-off"),
    ).toBeInTheDocument();

    // 2. Click first eye -> only Password visible, icon becomes open Eye
    await user.click(screen.getByRole("button", { name: "Show password" }));
    expect(pwdInput.type).toBe("text");
    expect(confirmInput.type).toBe("password");
    expect(pwdInput.value).toBe("Password123");
    expect(confirmInput.value).toBe("Password123");
    expect(
      screen.getByRole("button", { name: "Hide password" }).querySelector("svg.lucide-eye"),
    ).toBeInTheDocument();
    expect(
      screen
        .getByRole("button", { name: "Show confirm password" })
        .querySelector("svg.lucide-eye-off"),
    ).toBeInTheDocument();

    // 3. Click first eye again -> both hidden, icon returns to closed-eye (EyeOff)
    await user.click(screen.getByRole("button", { name: "Hide password" }));
    expect(pwdInput.type).toBe("password");
    expect(confirmInput.type).toBe("password");
    expect(
      screen.getByRole("button", { name: "Show password" }).querySelector("svg.lucide-eye-off"),
    ).toBeInTheDocument();

    // 4. Click second eye -> only Confirm Password visible, icon becomes open Eye
    await user.click(screen.getByRole("button", { name: "Show confirm password" }));
    expect(pwdInput.type).toBe("password");
    expect(confirmInput.type).toBe("text");
    expect(
      screen.getByRole("button", { name: "Hide confirm password" }).querySelector("svg.lucide-eye"),
    ).toBeInTheDocument();

    // 5. Click first eye while second is visible -> both visible simultaneously with open Eye
    await user.click(screen.getByRole("button", { name: "Show password" }));
    expect(pwdInput.type).toBe("text");
    expect(confirmInput.type).toBe("text");
    expect(
      screen.getByRole("button", { name: "Hide password" }).querySelector("svg.lucide-eye"),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: "Hide confirm password" }).querySelector("svg.lucide-eye"),
    ).toBeInTheDocument();

    // 6. Click second eye -> Confirm Password hidden (EyeOff), Password stays visible (Eye)
    await user.click(screen.getByRole("button", { name: "Hide confirm password" }));
    expect(pwdInput.type).toBe("text");
    expect(confirmInput.type).toBe("password");
    expect(
      screen
        .getByRole("button", { name: "Show confirm password" })
        .querySelector("svg.lucide-eye-off"),
    ).toBeInTheDocument();

    // 7. Click first eye -> both hidden simultaneously with closed-eye (EyeOff)
    await user.click(screen.getByRole("button", { name: "Hide password" }));
    expect(pwdInput.type).toBe("password");
    expect(confirmInput.type).toBe("password");
    expect(
      screen.getByRole("button", { name: "Show password" }).querySelector("svg.lucide-eye-off"),
    ).toBeInTheDocument();

    // Values unchanged and form was never submitted by eye clicks
    expect(pwdInput.value).toBe("Password123");
    expect(confirmInput.value).toBe("Password123");
    expect(registerSpy).not.toHaveBeenCalled();
  });

  it("supports keyboard toggling and preserves password validation", async () => {
    const registerSpy = vi.spyOn(apiClient, "register");
    const user = userEvent.setup({ delay: null });
    renderRegistrationApp("/register");

    const pwdInput = screen.getByPlaceholderText(
      "At least 8 characters with a letter & number",
    ) as HTMLInputElement;
    const confirmInput = screen.getByPlaceholderText("Re-enter password") as HTMLInputElement;

    await user.type(screen.getByPlaceholderText("Tariq Mahmood"), "Tariq Mahmood");
    await user.type(screen.getByPlaceholderText("tariq@lahoresoft.pk"), "tariq@lahoresoft.pk");
    await user.type(screen.getByPlaceholderText("LahoreSoft Pvt Ltd"), "LahoreSoft Pvt Ltd");
    await user.type(pwdInput, "Password123");
    await user.type(confirmInput, "Password456");

    const showConfirmBtn = screen.getByRole("button", { name: "Show confirm password" });
    showConfirmBtn.focus();
    await user.keyboard("{Enter}");

    expect(confirmInput.type).toBe("text");
    expect(pwdInput.type).toBe("password");

    await user.click(screen.getByRole("button", { name: "Create Account" }));
    expect(screen.getByText("Passwords do not match.")).toBeInTheDocument();
    expect(registerSpy).not.toHaveBeenCalled();
  });
});

describe("LoginPage password visibility standardization", () => {
  it("starts hidden with EyeOff, reveals with Eye, hides back to EyeOff, and does not submit", async () => {
    const loginSpy = vi.spyOn(apiClient, "login");
    const user = userEvent.setup({ delay: null });
    renderRegistrationApp("/login");

    const pwdInput = screen.getByPlaceholderText("Enter your password") as HTMLInputElement;
    await user.type(pwdInput, "MyPassword123");

    // 1 & 2: Starts hidden with closed-eye (EyeOff)
    expect(pwdInput.type).toBe("password");
    expect(
      screen.getByRole("button", { name: "Show password" }).querySelector("svg.lucide-eye-off"),
    ).toBeInTheDocument();

    // 3 & 4: Click closed eye -> reveals password with open-eye (Eye)
    await user.click(screen.getByRole("button", { name: "Show password" }));
    expect(pwdInput.type).toBe("text");
    expect(pwdInput.value).toBe("MyPassword123");
    expect(
      screen.getByRole("button", { name: "Hide password" }).querySelector("svg.lucide-eye"),
    ).toBeInTheDocument();

    // 5 & 6: Click open eye -> hides password with closed-eye (EyeOff)
    await user.click(screen.getByRole("button", { name: "Hide password" }));
    expect(pwdInput.type).toBe("password");
    expect(pwdInput.value).toBe("MyPassword123");
    expect(
      screen.getByRole("button", { name: "Show password" }).querySelector("svg.lucide-eye-off"),
    ).toBeInTheDocument();

    // 7 & 8: Does not submit form and preserves value
    expect(loginSpy).not.toHaveBeenCalled();
  });
});
