import * as React from "react";
import {
  apiClient,
  ApiClientError,
  setAccessToken,
  setUnauthorizedHandler,
} from "@/lib/api/client";
import type {
  CurrentUser,
  LoginPayload,
  RegisterPayload,
  RegisterResponse,
} from "@/types/api";

interface AuthState {
  user: CurrentUser | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  isInitializing: boolean;
  sessionMessage: string | null;
}

interface AuthContextValue extends AuthState {
  login: (payload: LoginPayload) => Promise<void>;
  register: (payload: RegisterPayload) => Promise<RegisterResponse>;
  logout: () => Promise<void>;
  clearSessionMessage: () => void;
}

const AuthContext = React.createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [state, setState] = React.useState<AuthState>({
    user: null,
    isAuthenticated: false,
    isLoading: false,
    isInitializing: true,
    sessionMessage: null,
  });

  const handleSessionExpired = React.useCallback(() => {
    setAccessToken(null);
    setState({
      user: null,
      isAuthenticated: false,
      isLoading: false,
      isInitializing: false,
      sessionMessage: "Your session has expired. Please sign in again.",
    });
  }, []);

  React.useEffect(() => {
    setUnauthorizedHandler(handleSessionExpired);
    return () => setUnauthorizedHandler(null);
  }, [handleSessionExpired]);

  React.useEffect(() => {
    let cancelled = false;

    async function restoreSession() {
      try {
        const tokenRes = await apiClient.refresh();
        if (cancelled) return;
        setAccessToken(tokenRes.access_token);
        const currentUser = tokenRes.user ?? (await apiClient.me());
        if (cancelled) return;
        setState({
          user: currentUser,
          isAuthenticated: true,
          isLoading: false,
          isInitializing: false,
          sessionMessage: null,
        });
      } catch {
        if (cancelled) return;
        setAccessToken(null);
        setState({
          user: null,
          isAuthenticated: false,
          isLoading: false,
          isInitializing: false,
          sessionMessage: null,
        });
      }
    }

    void restoreSession();
    return () => {
      cancelled = true;
    };
  }, []);

  const login = React.useCallback(async (payload: LoginPayload) => {
    setState((prev) => ({ ...prev, isLoading: true, sessionMessage: null }));
    try {
      const tokenRes = await apiClient.login(payload);
      setAccessToken(tokenRes.access_token);
      const currentUser = tokenRes.user ?? (await apiClient.me());
      setState({
        user: currentUser,
        isAuthenticated: true,
        isLoading: false,
        isInitializing: false,
        sessionMessage: null,
      });
    } catch (err) {
      setAccessToken(null);
      setState({
        user: null,
        isAuthenticated: false,
        isLoading: false,
        isInitializing: false,
        sessionMessage: null,
      });
      throw err;
    }
  }, []);

  const register = React.useCallback(async (payload: RegisterPayload) => {
    setState((prev) => ({ ...prev, isLoading: true, sessionMessage: null }));
    try {
      const res = await apiClient.register(payload);
      setAccessToken(null);
      setState({
        user: null,
        isAuthenticated: false,
        isLoading: false,
        isInitializing: false,
        sessionMessage: null,
      });
      return res;
    } catch (err) {
      setAccessToken(null);
      setState({
        user: null,
        isAuthenticated: false,
        isLoading: false,
        isInitializing: false,
        sessionMessage: null,
      });
      throw err;
    }
  }, []);

  const logout = React.useCallback(async () => {
    try {
      await apiClient.logout();
    } catch (err) {
      // Clear local state even if backend token already expired
      if (!(err instanceof ApiClientError && err.status === 401)) {
        // Non-401 logout error still clears local in-memory session safely
      }
    } finally {
      setAccessToken(null);
      setState({
        user: null,
        isAuthenticated: false,
        isLoading: false,
        isInitializing: false,
        sessionMessage: null,
      });
    }
  }, []);

  const clearSessionMessage = React.useCallback(() => {
    setState((prev) => ({ ...prev, sessionMessage: null }));
  }, []);

  const value = React.useMemo<AuthContextValue>(
    () => ({
      ...state,
      login,
      register,
      logout,
      clearSessionMessage,
    }),
    [state, login, register, logout, clearSessionMessage]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const ctx = React.useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return ctx;
}
