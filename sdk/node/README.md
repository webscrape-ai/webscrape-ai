# webscrape-ai

[![npm](https://img.shields.io/npm/v/webscrape-ai.svg)](https://www.npmjs.com/package/webscrape-ai) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/webscrape-ai/webscrape-ai/blob/main/LICENSE)

Official Node / TypeScript SDK for the [webscrape.ai](https://webscrape.ai) API.

- Zero runtime dependencies — uses the global `fetch` (Node ≥ 18, Bun, Deno, edge runtimes).
- Dual ESM + CommonJS builds with bundled type declarations.
- Typed responses, a typed error hierarchy, automatic retries for typed reads, and a
  `runAndWait` helper for SmartBrowse.

## Install

```bash
npm install webscrape-ai
# or: pnpm add webscrape-ai / yarn add webscrape-ai / bun add webscrape-ai
```

## Current API

Use `await client.api.getBrowseUsage()` to check Browse limits for free.
See [all generated methods](https://github.com/webscrape-ai/webscrape-ai/blob/main/sdk/API.md)
for recipe lists, sessions, profiles and file downloads. Generated calls make one attempt.
Use a source checkout for changes ahead of the latest package release.

For named SmartBrowse inputs, use `await client.smartbrowse.run(recipeId, { inputs: { query: "lamp" } })`.
Each dispatch can start a paid run. Check history after an uncertain response.
This source revision makes one attempt for Scrape, SmartScraper and all writes,
even when retries are enabled. On older packages, disable retries to prevent
automatic extraction retries.

## Authentication

Create an API key in the [dashboard](https://webscrape.ai/app/api-keys) (format
`wsg_live_…`). Pass it to the client, or set `WEBSCRAPE_API_KEY` and let the SDK pick it up:

```ts
import { Webscrape } from "webscrape-ai";

const client = new Webscrape({ apiKey: "wsg_live_..." });
// or, with WEBSCRAPE_API_KEY set in the environment:
const client2 = new Webscrape();
```

If no key is passed and none is in the environment, the constructor throws a
`ConfigurationError` immediately (not a late 401).

## Quickstart

### Scrape a page

```ts
const res = await client.scrape({
  website_url: "https://example.com",
  clean: true,          // HTML → cleaned HTML
  extract_links: true,
});

console.log(res.data.html);           // cleaned HTML
console.log(res.data.links);          // [{ url, text }, ...]
console.log(res.credits_remaining);   // watch your balance drain
```

### Structured extraction

`smartscraper<T>()` is generic — `T` types `data.result`:

```ts
interface Stories {
  stories: Array<{ title: string; url: string; score: number }>;
}

const res = await client.smartscraper<Stories>({
  website_url: "https://news.ycombinator.com",
  user_prompt: "Extract the front-page stories with title, url, and score.",
  output_schema: {
    type: "object",
    properties: {
      stories: {
        type: "array",
        items: {
          type: "object",
          properties: {
            title: { type: "string" },
            url: { type: "string" },
            score: { type: "integer" },
          },
        },
      },
    },
  },
});

for (const story of res.data.result?.stories ?? []) {
  console.log(story.score, story.title);
}
```

### SmartBrowse: dispatch and wait

Recipes are authored in the dashboard; an API key can *run* and *poll* them. The dispatch is
asynchronous — `runAndWait` handles the dispatch-then-poll two-step for you:

```ts
const run = await client.smartbrowse.runAndWait("m3Yc2tFvN8q");
console.log(run.data.pages_extracted, run.data.items_extracted, run.data.credits_used);

// Or drive it manually:
const dispatched = await client.smartbrowse.run("m3Yc2tFvN8q");
const finished = await client.smartbrowse.waitForRun(dispatched.data.run_id, {
  pollIntervalMs: 3000,
  timeoutMs: 900_000,
});

// Plan caps + rolling-30-day usage:
const usage = await client.smartbrowse.usage();
```

## Charges and uncertain responses

A confirmed HTTP 402 means this request was uncharged. HTTP 409
`settlement_unconfirmed` means the work and charge may have committed.
Do not retry either response. A timeout, lost reply or intermediary 502/503
can also hide a completed operation. For Browse, `409 session_closed` can
follow paid activation. Keep the activation details and do not replay it.

Keep the top-level `request_id` or `X-Request-ID` for support. For Browse
session creation, keep the original `Idempotency-Key` and body if you used one.
Check the result, run or session history and receipt under the same account.
If the outcome is unclear, ask support to compare the request audit and credit
ledger before submitting new work.

- A blocked page (`422 page_blocked`) costs nothing. Automatic slowdowns
  (HTTP 429 with `site_slowed` or `account_slowed` in `error.details.reason`)
  are free. Wait for `Retry-After`.
- A blank SmartScraper URL result with `no_data_found` costs zero, even with
  stealth or a cached page. Supplied HTML or Markdown, screenshots and browser
  controls use the usual rate. A confirmed empty list is a regular result.
- For `possible_field_mismatch`, check the field at the warning's `path` against
  the source. The returned value is unchanged.

## Error handling

Every failure is an instance of `WebscrapeError`. API errors are typed subclasses keyed off
the server's stable `error.code`; branch on the class, never on `err.message`:

```ts
import {
  Webscrape,
  WebscrapeError,
  APIError,
  InsufficientCreditsError,
  RateLimitError,
  ValidationError,
  AuthenticationError,
  RunFailedError,
  WaitTimeoutError,
} from "webscrape-ai";

try {
  const res = await client.smartscraper({
    website_url: "https://example.com",
    user_prompt: "extract the title",
  });
  console.log(res.data.result);
} catch (err) {
  if (err instanceof InsufficientCreditsError) {
    console.error(`need ${err.required}, have ${err.balance}`);
  } else if (err instanceof RateLimitError) {
    console.error(`rate limited (${err.reason})`);
  } else if (err instanceof ValidationError) {
    console.error("schema validation failed:", err.details);
  } else if (err instanceof AuthenticationError) {
    console.error("bad or missing API key");
  } else if (err instanceof APIError) {
    console.error(err.code, err.requestId);
  } else if (err instanceof WebscrapeError) {
    console.error(`${err.name}: ${err.message}`);
  } else {
    throw err;
  }
}
```

The wait helper throws `RunFailedError` (run ended `failed`/`cancelled`) or `WaitTimeoutError`
(deadline elapsed); both carry the full run on `err.run`.

### Error types

| Class | Trigger |
|---|---|
| `AuthenticationError` | `unauthorized` (401) |
| `InsufficientCreditsError` | `insufficient_credits` (402) — `.balance`, `.required` |
| `EmailVerificationError` | `email_verification_required` (402) |
| `ForbiddenError` | `forbidden` (403) |
| `NotFoundError` | `not_found` (404) |
| `ConflictError` | `conflict`, `account_deletion_pending` (409) |
| `BadRequestError` | `invalid_request` (400) |
| `ValidationError` | `validation_failed` (422) |
| `RateLimitError` | `rate_limited` (429) — `.reason` |
| `ServerError` | `internal_error` (500), `service_unavailable` (502) |
| `APIError` | any other/unknown code (raw `.code` preserved) |
| `TransportError` | network/connection failure |
| `TimeoutError` | per-request timeout elapsed |
| `ConfigurationError` | no API key / no `fetch` at construction |
| `RunFailedError` | SmartBrowse run ended failed/cancelled (`.run`) |
| `WaitTimeoutError` | wait deadline elapsed (`.run`) |

Every `APIError` carries `.status`, `.code`, `.message`, `.details`, and `.requestId`.

## Configuration

```ts
new Webscrape({
  apiKey,          // default: WEBSCRAPE_API_KEY env var
  baseUrl,         // default: "https://api.webscrape.ai/v1"
  timeoutMs,       // default: 180000 (per request)
  maxRetries,      // default: 2 (0 disables). Typed GETs only
  fetch,           // default: global fetch. Provide your own for tests/proxies
});
```

Per-call, every method accepts an `AbortSignal`:

```ts
const controller = new AbortController();
const res = client.scrape({ website_url: "https://example.com" }, { signal: controller.signal });
controller.abort();
```

Only typed SmartBrowse reads can retry HTTP 429, 500, 502, 503 or connection
failures. They use exponential backoff with full jitter up to 30 seconds and
honor `Retry-After` in seconds. Disable retries and redirects in custom transports
and proxies that could replay a write.

## Examples

Runnable programs are in [`examples/`](examples/): `scrape.ts`, `smartscraper.ts`,
`smartbrowse.ts`. Each reads `WEBSCRAPE_API_KEY` from the environment.

## Docs

Full API reference: <https://webscrape.ai/docs>.

## License

MIT
