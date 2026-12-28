import { afterEach, describe, expect, it, vi } from "vitest";
import {
  API_BASE_URL,
  apiClient,
  ApiClientError,
  setAccessToken,
} from "@/lib/api/client";

describe("API Client", () => {
  afterEach(() => {
    setAccessToken(null);
    vi.restoreAllMocks();
  });

  it("deduplicates concurrent refresh requests into a single in-flight POST /auth/refresh", async () => {
    const fetchMock = vi.fn().mockImplementation(() =>
      Promise.resolve(
        new Response(
          JSON.stringify({
            access_token: "refreshed-jwt",
            token_type: "bearer",
            user_id: "u1",
            company_id: "c1",
            role: "Company Admin",
          }),
          { status: 200, headers: { "Content-Type": "application/json" } }
        )
      )
    );
    vi.stubGlobal("fetch", fetchMock);

    const [first, second] = await Promise.all([apiClient.refresh(), apiClient.refresh()]);
    expect(fetchMock).toHaveBeenCalledTimes(1);
    expect(first.access_token).toBe("refreshed-jwt");
    expect(second.access_token).toBe("refreshed-jwt");
  });

  it("uses /api/v1 base URL, sends Bearer token and credentials: include", async () => {
    expect(API_BASE_URL).toMatch(/\/api\/v1$/);
    setAccessToken("test-jwt-token");

    const fetchMock = vi.fn().mockResolvedValue(
      new Response(
        JSON.stringify({
          id: "u1",
          full_name: "Tariq",
          email: "t@co.pk",
          company_id: "c1",
          company_name: "Co",
          role: "Company Admin",
        }),
        { status: 200, headers: { "Content-Type": "application/json" } }
      )
    );
    vi.stubGlobal("fetch", fetchMock);

    await apiClient.me();

    expect(fetchMock).toHaveBeenCalledTimes(1);
    const [url, init] = fetchMock.mock.calls[0] as [string, RequestInit];
    expect(url).toBe(`${API_BASE_URL}/auth/me`);
    expect(init.credentials).toBe("include");
    expect((init.headers as Headers).get("Authorization")).toBe("Bearer test-jwt-token");
  });

  it("maps 422 API error envelope cleanly", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response(
          JSON.stringify({
            error: {
              code: "VALIDATION_ERROR",
              message: "Request validation failed.",
              request_id: "req-123",
              details: [],
            },
          }),
          { status: 422, headers: { "Content-Type": "application/json" } }
        )
      )
    );

    await expect(apiClient.getCompanyProfile()).rejects.toMatchObject({
      status: 422,
      code: "VALIDATION_ERROR",
      message: "Request validation failed.",
    });
  });

  it("handles backend unavailable / network errors safely", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("Failed to fetch")));

    await expect(apiClient.health()).rejects.toBeInstanceOf(ApiClientError);
    await expect(apiClient.health()).rejects.toMatchObject({
      status: 0,
      code: "BACKEND_UNAVAILABLE",
    });
  });

  it("surfaces 503 degraded database error without masking failure", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response(
          JSON.stringify({
            status: "degraded",
            database: "unavailable",
            environment: "production",
          }),
          { status: 503, headers: { "Content-Type": "application/json" } }
        )
      )
    );

    await expect(apiClient.health()).rejects.toMatchObject({
      status: 503,
    });
  });
});
