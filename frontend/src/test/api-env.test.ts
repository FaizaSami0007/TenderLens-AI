import { describe, expect, it } from "vitest";
import {
  LOCAL_DEV_API_BASE_URL,
  resolveApiBaseUrl,
  SAME_ORIGIN_PROD_API_BASE_URL,
} from "@/lib/api/env";

describe("resolveApiBaseUrl", () => {
  it("falls back to localhost in non-production when VITE_API_BASE_URL is unset", () => {
    expect(resolveApiBaseUrl({ rawUrl: undefined, isProd: false })).toBe(
      LOCAL_DEV_API_BASE_URL
    );
    expect(resolveApiBaseUrl({ rawUrl: "   ", isProd: false })).toBe(
      LOCAL_DEV_API_BASE_URL
    );
  });

  it("accepts explicit localhost URL in non-production", () => {
    expect(
      resolveApiBaseUrl({ rawUrl: "http://localhost:8000/api/v1/", isProd: false })
    ).toBe("http://localhost:8000/api/v1");
  });

  it("defaults to same-origin /api/v1 in production when VITE_API_BASE_URL is unset", () => {
    expect(resolveApiBaseUrl({ rawUrl: undefined, isProd: true })).toBe(
      SAME_ORIGIN_PROD_API_BASE_URL
    );
    expect(resolveApiBaseUrl({ rawUrl: "   ", isProd: true })).toBe(
      SAME_ORIGIN_PROD_API_BASE_URL
    );
  });

  it("rejects HTTP URLs in production", () => {
    expect(() =>
      resolveApiBaseUrl({ rawUrl: "http://api.example.com/api/v1", isProd: true })
    ).toThrow(/require HTTPS/);
  });

  it("rejects localhost and loopback hosts in production even with HTTPS", () => {
    expect(() =>
      resolveApiBaseUrl({ rawUrl: "https://localhost:8000/api/v1", isProd: true })
    ).toThrow(/localhost\/loopback/);
    expect(() =>
      resolveApiBaseUrl({ rawUrl: "https://127.0.0.1:8000/api/v1", isProd: true })
    ).toThrow(/localhost\/loopback/);
  });

  it("rejects malformed URLs, missing /api/v1 suffix, and embedded credentials", () => {
    expect(() =>
      resolveApiBaseUrl({ rawUrl: "not-a-url", isProd: true })
    ).toThrow(/valid absolute URL/);
    expect(() =>
      resolveApiBaseUrl({ rawUrl: "https://api.example.com", isProd: true })
    ).toThrow(/end with \/api\/v1/);
    expect(() =>
      resolveApiBaseUrl({
        rawUrl: "https://user:pass@api.example.com/api/v1",
        isProd: true,
      })
    ).toThrow(/embedded credentials/);
  });

  it("accepts valid HTTPS production URL and normalizes trailing slash", () => {
    expect(
      resolveApiBaseUrl({
        rawUrl: "https://api.tenderlens.example/api/v1/",
        isProd: true,
      })
    ).toBe("https://api.tenderlens.example/api/v1");
  });

  it("accepts same-origin relative /api/v1 path in production for Vercel Services", () => {
    expect(
      resolveApiBaseUrl({
        rawUrl: "/api/v1/",
        isProd: true,
      })
    ).toBe("/api/v1");
    expect(() =>
      resolveApiBaseUrl({
        rawUrl: "/other",
        isProd: true,
      })
    ).toThrow(/relative path must be \/api\/v1/);
  });
});
