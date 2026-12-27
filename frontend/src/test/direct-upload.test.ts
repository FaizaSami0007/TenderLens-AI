import { afterEach, describe, expect, it, vi } from "vitest";
import { apiClient, DIRECT_UPLOAD_THRESHOLD_BYTES, setAccessToken } from "@/lib/api/client";

afterEach(() => {
  setAccessToken(null);
  vi.restoreAllMocks();
});

describe("Direct-to-B2 large PDF upload routing", () => {
  it("uses FormData upload for small PDFs <= 4 MB", async () => {
    setAccessToken("jwt-token");
    const fetchMock = vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(JSON.stringify({ id: "doc-1", filename: "small.pdf" }), {
        status: 201,
        headers: { "Content-Type": "application/json" },
      }),
    );

    const smallFile = new File([new Uint8Array(1024)], "small.pdf", { type: "application/pdf" });
    const res = await apiClient.uploadCompanyDocument(smallFile, "Certificate");

    expect(res.id).toBe("doc-1");
    expect(fetchMock).toHaveBeenCalledTimes(1);
    expect(fetchMock.mock.calls[0]?.[0]).toMatch(/\/company\/documents$/);
  });

  it("uses presigned upload-url -> PUT -> complete for PDFs > 4 MB and reports progress", async () => {
    setAccessToken("jwt-token");
    const fetchMock = vi
      .spyOn(globalThis, "fetch")
      .mockResolvedValueOnce(
        new Response(
          JSON.stringify({
            storage_key: "companies/c1/evidence/abc.pdf",
            upload_url: "https://s3.us-west-004.backblazeb2.com/bucket/key?sig=1",
            expires_in_seconds: 300,
            method: "PUT",
            required_headers: { "Content-Type": "application/pdf" },
          }),
          { status: 200, headers: { "Content-Type": "application/json" } },
        ),
      )
      .mockResolvedValueOnce(
        new Response(JSON.stringify({ id: "doc-big", filename: "large.pdf" }), {
          status: 201,
          headers: { "Content-Type": "application/json" },
        }),
      );

    class FakeXHR {
      upload: { onprogress?: (ev: ProgressEvent) => void } = {};
      onload: (() => void) | null = null;
      onerror: (() => void) | null = null;
      onabort: (() => void) | null = null;
      status = 200;
      open = vi.fn();
      setRequestHeader = vi.fn();
      abort = vi.fn();
      send = vi.fn(() => {
        this.upload.onprogress?.({ lengthComputable: true, loaded: 50, total: 100 } as ProgressEvent);
        this.onload?.();
      });
    }
    vi.stubGlobal("XMLHttpRequest", FakeXHR);

    const largeFile = new File(
      [new Uint8Array(DIRECT_UPLOAD_THRESHOLD_BYTES + 1024)],
      "large.pdf",
      { type: "application/pdf" },
    );
    const progressValues: number[] = [];
    const res = await apiClient.uploadCompanyDocument(largeFile, "Registration", {
      onProgress: (pct) => progressValues.push(pct),
    });

    expect(res.id).toBe("doc-big");
    expect(progressValues).toContain(50);
    expect(progressValues).toContain(100);
    expect(fetchMock).toHaveBeenCalledTimes(2);
    expect(fetchMock.mock.calls[0]?.[0]).toMatch(/\/company\/documents\/upload-url$/);
    expect(fetchMock.mock.calls[1]?.[0]).toMatch(/\/company\/documents\/complete$/);

    vi.unstubAllGlobals();
  });

  it("rejects cancelled direct upload before calling complete", async () => {
    setAccessToken("jwt-token");
    const fetchMock = vi.spyOn(globalThis, "fetch").mockResolvedValueOnce(
      new Response(
        JSON.stringify({
          storage_key: "companies/c1/evidence/abc.pdf",
          upload_url: "https://s3.us-west-004.backblazeb2.com/bucket/key?sig=1",
          expires_in_seconds: 300,
          method: "PUT",
          required_headers: { "Content-Type": "application/pdf" },
        }),
        { status: 200, headers: { "Content-Type": "application/json" } },
      ),
    );

    const controller = new AbortController();
    controller.abort();

    const largeFile = new File(
      [new Uint8Array(DIRECT_UPLOAD_THRESHOLD_BYTES + 1024)],
      "large.pdf",
      { type: "application/pdf" },
    );

    await expect(
      apiClient.uploadCompanyDocument(largeFile, "Registration", { signal: controller.signal }),
    ).rejects.toThrow("Upload cancelled.");
    expect(fetchMock).toHaveBeenCalledTimes(1);
  });
});
