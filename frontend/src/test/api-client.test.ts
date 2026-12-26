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
