import { describe, expect, it } from "vitest";
import {
  BadRequestError,
  RateLimitError,
  TransportError,
  Webscrape,
  type FetchImpl,
} from "../src";
import { completedEnvelope, errorEnvelope, mockFetch } from "./helpers";

const API_KEY = "wsg_live_0123456789abcdefghijklmnopqrstuv";

describe("retry policy", () => {
  it("retries a 429 then succeeds (max_retries=2)", async () => {
    const mock = mockFetch([
      {
        status: 429,
        json: errorEnvelope("rate_limited", "slow down", { reason: "rate_limit_per_min" }),
        // Retry-After: 0 keeps the backoff instant and deterministic.
        headers: { "Retry-After": "0" },
      },
      { status: 200, json: completedEnvelope({ runs_used_30d: 2 }) },
    ]);
    const client = new Webscrape({ apiKey: API_KEY, fetch: mock.fetch, maxRetries: 2 });

    const res = await client.smartbrowse.usage();

    expect(mock.calls).toHaveLength(2);
    expect(res.data.runs_used_30d).toBe(2);
  });

  it("max_retries=0 surfaces the 429 immediately", async () => {
    const mock = mockFetch({
      status: 429,
      json: errorEnvelope("rate_limited", "slow down", { reason: "max_concurrent_requests" }),
    });
    const client = new Webscrape({ apiKey: API_KEY, fetch: mock.fetch, maxRetries: 0 });

    await expect(client.smartbrowse.usage()).rejects.toBeInstanceOf(
      RateLimitError,
    );
    expect(mock.calls).toHaveLength(1);
  });

  it.each([402, 409, 429, 500, 502, 503])("attempts a POST once on HTTP %i", async (status) => {
    const code = status === 409 ? "settlement_unconfirmed" : "failed";
    const mock = mockFetch({
      status,
      json: { status: "error", error: { code } },
      headers: { "X-Request-ID": "req_header" },
    });
    const client = new Webscrape({ apiKey: API_KEY, fetch: mock.fetch, maxRetries: 2 });
    await expect(client.scrape({ html: "<p>sample</p>" })).rejects.toMatchObject({
      status, code, requestId: "req_header",
    });
    expect(mock.calls).toHaveLength(1);
  });

  it.each(["", "{", "{}", '{"status":"completed","data":{}}'])(
    "rejects broken HTTP 200 envelopes without reporting a charge or replaying (%s)",
    async (text) => {
      const mock = mockFetch({ status: 200, text, headers: { "X-Request-ID": "req_header" } });
      const client = new Webscrape({ apiKey: API_KEY, fetch: mock.fetch });
      await expect(client.scrape({ html: "<p>sample</p>" })).rejects.toMatchObject({
        name: "TransportError", retryable: false, requestId: "req_header",
      });
      expect(mock.calls).toHaveLength(1);
    },
  );

  it("does not poll a dispatch without a usable run ID", async () => {
    const mock = mockFetch({ status: 202, json: { status: "queued", data: {}, request_id: "req_body" } });
    const client = new Webscrape({ apiKey: API_KEY, fetch: mock.fetch });
    await expect(client.smartbrowse.runAndWait("abc")).rejects.toMatchObject({
      name: "TransportError", requestId: "req_body",
    });
    expect(mock.calls).toHaveLength(1);
  });

  it("disables fetch redirects for writes", async () => {
    const modes: unknown[] = [];
    const fetch: FetchImpl = async (_, init) => {
      modes.push(init?.redirect);
      return new Response("", { status: 307, headers: { Location: "/redirect" } });
    };
    const client = new Webscrape({ apiKey: API_KEY, fetch });
    await expect(client.scrape({ html: "<p>sample</p>" })).rejects.toMatchObject({ status: 307 });
    expect(modes).toEqual(["manual"]);
  });

  it("surfaces the original API error in a 200 envelope", async () => {
    const mock = mockFetch({ status: 200, json: errorEnvelope("settlement_unconfirmed", "unknown") });
    const client = new Webscrape({ apiKey: API_KEY, fetch: mock.fetch });
    await expect(client.scrape({ html: "<p>sample</p>" })).rejects.toMatchObject({
      status: 200, code: "settlement_unconfirmed",
    });
    expect(mock.calls).toHaveLength(1);
  });

  it("keeps the request ID on truncated typed, JSON and binary responses", async () => {
    let calls = 0;
    const fetch: FetchImpl = async () => {
      calls++;
      const response = new Response("partial", { headers: { "X-Request-ID": "req_header" } });
      await response.text(); // A consumed body throws on the next read.
      return response;
    };
    const client = new Webscrape({ apiKey: API_KEY, fetch });
    const failure = { name: "TransportError", requestId: "req_header", retryable: false };
    await expect(client.scrape({ html: "<p>sample</p>" })).rejects.toMatchObject(failure);
    await expect(client.api.scrape({ html: "<p>sample</p>" })).rejects.toMatchObject(failure);
    await expect(client.api.fetchBrowseRecording("bs_1")).rejects.toMatchObject(failure);
    expect(calls).toBe(3);
  });

  it("does not retry a plain 400", async () => {
    const mock = mockFetch([
      { status: 400, json: errorEnvelope("invalid_request", "url is required") },
      { status: 200, json: completedEnvelope({ request_id: "x" }) },
    ]);
    const client = new Webscrape({ apiKey: API_KEY, fetch: mock.fetch, maxRetries: 2 });

    await expect(client.scrape({ website_url: "https://example.com" })).rejects.toBeInstanceOf(
      BadRequestError,
    );
    expect(mock.calls).toHaveLength(1);
  });

  it("exhausts retries and throws the final error", async () => {
    const mock = mockFetch({
      status: 503,
      json: errorEnvelope("service_unavailable", "down"),
      headers: { "Retry-After": "0" },
    });
    const client = new Webscrape({ apiKey: API_KEY, fetch: mock.fetch, maxRetries: 2 });

    await expect(client.smartbrowse.usage()).rejects.toMatchObject({
      status: 503,
    });
    // 1 initial + 2 retries = 3 attempts.
    expect(mock.calls).toHaveLength(3);
  });

  it("retries connection-establishment failures but not mid-response resets", async () => {
    let calls = 0;
    const connectRefused: FetchImpl = (async () => {
      calls += 1;
      if (calls === 1) {
        const err = new TypeError("fetch failed");
        (err as { cause?: unknown }).cause = { code: "ECONNREFUSED" };
        throw err;
      }
      return new Response(JSON.stringify(completedEnvelope({ runs_used_30d: 2 })), {
        status: 200,
        headers: { "content-type": "application/json" },
      });
    }) as unknown as FetchImpl;

    const client = new Webscrape({ apiKey: API_KEY, fetch: connectRefused, maxRetries: 2 });
    const res = await client.smartbrowse.usage();
    expect(res.data.runs_used_30d).toBe(2);
    expect(calls).toBe(2);
  });

  it("does not retry ECONNRESET (may be mid-response, billing-unsafe)", async () => {
    let calls = 0;
    const reset: FetchImpl = (async () => {
      calls += 1;
      const err = new TypeError("fetch failed");
      (err as { cause?: unknown }).cause = { code: "ECONNRESET" };
      throw err;
    }) as unknown as FetchImpl;

    const client = new Webscrape({ apiKey: API_KEY, fetch: reset, maxRetries: 2 });
    await expect(client.scrape({ website_url: "https://example.com" })).rejects.toBeInstanceOf(
      TransportError,
    );
    expect(calls).toBe(1);
  });
});
