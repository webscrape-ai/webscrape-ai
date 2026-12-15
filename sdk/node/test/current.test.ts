import { expect, it } from "vitest";
import { Webscrape } from "../src";
import { completedEnvelope, mockFetch } from "./helpers";

it("handles supplied HTML and optional capture fields", async () => {
  const mock = mockFetch(completedEnvelope({ markdown: "Hello", warnings: [{ code: "future" }] }));
  const client = new Webscrape({ apiKey: "test", fetch: mock.fetch });
  const response = await client.scrape({ html: "<p>Hello</p>", formats: ["markdown"] });
  expect(mock.calls[0].body).toEqual({ html: "<p>Hello</p>", formats: ["markdown"] });
  expect(response.data.warnings?.[0].code).toBe("future");
  expect(response.data.markdown).toBe("Hello");
  expect(() => client.scrape({ html: "é".repeat(1048577) })).toThrow(RangeError);
});

it("sends named inputs once after a server failure", async () => {
  const mock = mockFetch({ status: 502, json: { status: "error", error: { code: "service_unavailable" } } });
  const client = new Webscrape({ apiKey: "test", fetch: mock.fetch });
  await expect(client.smartbrowse.run("r", { inputs: { city: "Rome" } })).rejects.toMatchObject({ status: 502 });
  expect(mock.calls).toHaveLength(1);
  expect(mock.calls[0].body).toEqual({ inputs: { city: "Rome" } });
});

it("sends optional headers and preserves binary responses and zero offsets", async () => {
  const mock = mockFetch([completedEnvelope({ session_id: "bs_1" }), { text: "BRM1" }, completedEnvelope({})]);
  const api = new Webscrape({ apiKey: "test", fetch: mock.fetch }).api;
  await api.createBrowseSession("key", { record: true });
  expect(mock.calls[0].headers["idempotency-key"]).toBe("key");
  expect(mock.calls[0].body).toEqual({ record: true });
  expect(await api.fetchBrowseRecording("bs_1", undefined, 0)).toEqual(new TextEncoder().encode("BRM1"));
  expect(mock.calls[1].url).toMatch(/recording\?segment=0$/);
  await api.closeBrowseSession("bs_1", "respond-async");
  expect(mock.calls[2].method).toBe("DELETE");
  expect(mock.calls[2].headers.prefer).toBe("respond-async");
  expect(() => api.getBrowseSession("../profiles")).toThrow();
});
