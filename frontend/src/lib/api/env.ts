export const LOCAL_DEV_API_BASE_URL = "http://localhost:8000/api/v1";

const LOCAL_HOSTS = new Set(["localhost", "127.0.0.1", "::1", "[::1]"]);

function validateApiUrl(value: string, requireHttps: boolean): string {
  // Allow same-origin relative /api/v1 path (e.g. Vercel Services single-domain rewrite)
  if (value.startsWith("/")) {
    const normalized = value.replace(/\/+$/, "");
    if (normalized !== "/api/v1") {
      throw new Error(
        `Invalid VITE_API_BASE_URL "${value}": relative path must be /api/v1.`
      );
    }
    return normalized;
  }

  let parsed: URL;
  try {
    parsed = new URL(value);
  } catch {
    throw new Error(
      `Invalid VITE_API_BASE_URL "${value}": must be a valid absolute URL.`
    );
  }

  if (parsed.username || parsed.password) {
    throw new Error(
      "Invalid VITE_API_BASE_URL: embedded credentials are not permitted."
    );
  }

  if (requireHttps) {
    if (parsed.protocol !== "https:") {
      throw new Error(
        `Insecure VITE_API_BASE_URL "${value}": production builds require HTTPS (https://...).`
      );
    }
    const host = parsed.hostname.toLowerCase();
    if (LOCAL_HOSTS.has(host) || host.endsWith(".localhost")) {
      throw new Error(
        `Invalid VITE_API_BASE_URL "${value}": localhost/loopback hosts are not permitted in production builds.`
      );
    }
  } else if (parsed.protocol !== "http:" && parsed.protocol !== "https:") {
    throw new Error(
      `Invalid VITE_API_BASE_URL "${value}": protocol must be http: or https:.`
    );
  }

  const normalizedPath = parsed.pathname.replace(/\/+$/, "");
  if (!normalizedPath.endsWith("/api/v1")) {
    throw new Error(
      `Invalid VITE_API_BASE_URL "${value}": path must end with /api/v1.`
    );
  }

  return `${parsed.origin}${normalizedPath}`;
}

export function resolveApiBaseUrl(params: {
  rawUrl?: string;
  isProd: boolean;
}): string {
  const trimmed = params.rawUrl?.trim() ?? "";

  if (!params.isProd) {
    if (!trimmed) {
      return LOCAL_DEV_API_BASE_URL;
    }
    return validateApiUrl(trimmed, false);
  }

  if (!trimmed) {
    throw new Error(
      "VITE_API_BASE_URL is required for production builds (expected https://<owner-controlled-api-domain>/api/v1). Refusing to fall back to localhost."
    );
  }

  return validateApiUrl(trimmed, true);
}
