import * as React from "react";
import {
  apiClient,
  ApiClientError,
  setAccessToken,
  setUnauthorizedHandler,
} from "@/lib/api/client";
import type { CurrentUser, LoginPayload, RegisterPayload } from "@/types/api";

interface AuthState {
  user: CurrentUser | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  sessionMessage: string | null;
}

interface AuthContextValue extends AuthState {
  login: (payload: LoginPayload) => Promise<void>;
  register: (payload: RegisterPayload) => Promise<void>;
  logout: () => Promise<void>;
  clearSessionMessage: () => void;
}

const AuthContext = React.createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [state, setState] = React.useState<AuthState>({
    user: null,
    isAuthenticated: false,
    isLoading: false,
    sessionMessage: null,
  });

  const handleSessionExpired = React.useCallback(() => {
    setAccessToken(null);
    setState({
      user: null,
      isAuthenticated: false,
      isLoading: false,
      sessionMessage: "Your session has expired. Please sign in again.",
    });
  }, []);

  React.useEffect(() => {
    setUnauthorizedHandler(handleSessionExpired);
    return () => setUnauthorizedHandler(null);
  }, [handleSessionExpired]);

  const login = React.useCallback(async (payload: LoginPayload) => {
    setState((prev) => ({ ...prev, isLoading: true, sessionMessage: null }));
    try {
      const tokenRes = await apiClient.login(payload);
      setAccessToken(tokenRes.access_token);
      const currentUser = await apiClient.me();
      setState({
        user: currentUser,
        isAuthenticated: true,
        isLoading: false,
        sessionMessage: null,
      });
    } catch (err) {
      setAccessToken(null);
      setState({
        user: null,
        isAuthenticated: false,
        isLoading: false,
        sessionMessage: null,
      });
      throw err;
    }
  }, []);

  const register = React.useCallback(async (payload: RegisterPayload) => {
    setState((prev) => ({ ...prev, isLoading: true, sessionMessage: null }));
    try {
      const tokenRes = await apiClient.register(payload);
      setAccessToken(tokenRes.access_token);
      const currentUser = await apiClient.me();
      setState({
        user: currentUser,
        isAuthenticated: true,
        isLoading: false,
        sessionMessage: null,
      });
    } catch (err) {
      setAccessToken(null);
      setState({
        user: null,
        isAuthenticated: false,
        isLoading: false,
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
