# webscrape-ai (Python)

[![PyPI](https://img.shields.io/pypi/v/webscrape-ai.svg)](https://pypi.org/project/webscrape-ai/) [![Python versions](https://img.shields.io/pypi/pyversions/webscrape-ai.svg)](https://pypi.org/project/webscrape-ai/)

Official Python SDK for the [webscrape.ai](https://webscrape.ai) web scraping API.
Fetch pages, run LLM structured extraction, and dispatch/poll SmartBrowse recipe
replays — with typed responses, an ergonomic error hierarchy, and automatic
retries for typed reads.

- Sync `Client` and async `AsyncClient` (both context managers)
- Frozen dataclass responses, fully type-hinted, ships `py.typed`
- One runtime dependency: [`httpx`](https://www.python-httpx.org/)
- Python 3.10+

## Install

```bash
pip install webscrape-ai
```

## Current API

Use `client.api.get_browse_usage()` to check Browse limits for free.
See [all generated methods](https://github.com/webscrape-ai/webscrape-ai/blob/main/sdk/API.md)
for recipe lists, sessions, profiles and file downloads. Generated calls make one attempt.
Use a source checkout for changes ahead of the latest package release.

For named SmartBrowse inputs, use `client.smartbrowse.run(recipe_id, inputs={"query": "lamp"})`.
Each dispatch can start a paid run. Check history after an uncertain response.
This source revision makes one attempt for Scrape, SmartScraper and all writes,
even when retries are enabled. On older packages, disable retries to prevent
automatic extraction retries.

## Authentication

Every request sends your API key in the `X-API-Key` header. Provide it explicitly
or via the `WEBSCRAPE_API_KEY` environment variable (the client reads it at
construction and fails fast if neither is set):

```python
from webscrape_ai import Client

client = Client(api_key="wsg_live_...")   # or: Client()  → reads WEBSCRAPE_API_KEY
```

Get a key from the [dashboard](https://webscrape.ai/app/api-keys). Format:
`wsg_live_<32 base62 chars>`.

## Quickstart

### Scrape a page

```python
from webscrape_ai import Client

with Client() as client:
    resp = client.scrape(website_url="https://example.com", clean=True)
    print(resp.data.html)            # cleaned HTML
    print(resp.credits_used, resp.credits_remaining)
    print(resp.request_id)           # support-facing envelope id (req_...)
    print(resp.data.request_id)      # extraction id (distinct from the top-level request_id)
```

### Structured extraction with `smartscraper`

```python
schema = {
    "type": "object",
    "properties": {
        "stories": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "url": {"type": "string"},
                    "score": {"type": "integer"},
                },
            },
        }
    },
}

with Client() as client:
    resp = client.smartscraper(
        website_url="https://news.ycombinator.com",
        user_prompt="Extract the front-page stories with title, url, and score.",
        output_schema=schema,
    )
    print(resp.data.result)   # schema-shaped dict (Any)
```

### SmartBrowse: dispatch a run and wait for it

```python
from webscrape_ai import Client, RunFailedError, WaitTimeoutError

with Client() as client:
    try:
        run = client.smartbrowse.run_and_wait("m3Yc2tFvN8q", timeout=900)
        print(run.data.run_status)        # RunStatus.COMPLETED
        print(run.data.pages_extracted, run.data.credits_used)
        for page in (run.data.result.pages or []):
            for item in (page.items or []):
                print(item)
    except RunFailedError as e:
        print("run failed:", e.run.data.error)
    except WaitTimeoutError as e:
        print("still running at deadline:", e.run.data.run_status)

    # Or drive the loop yourself:
    dispatch = client.smartbrowse.run("m3Yc2tFvN8q")
    run = client.smartbrowse.get_run(dispatch.data.run_id)

    usage = client.smartbrowse.usage()
    print(usage.data.runs_used_30d, "/", usage.data.runs_per_month_cap)
```

### Async

Every method is mirrored on `AsyncClient`:

```python
import asyncio
from webscrape_ai import AsyncClient

async def main():
    async with AsyncClient() as client:
        resp = await client.scrape(website_url="https://example.com", clean=True)
        print(resp.data.html)
        run = await client.smartbrowse.run_and_wait("m3Yc2tFvN8q")
        print(run.data.run_status)

asyncio.run(main())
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

Error envelopes are raised as typed exceptions, all rooted at `WebscrapeError`.
Branch on the subtype (never on the human-readable `message`):

```python
from webscrape_ai import (
    Client,
    AuthenticationError,
    InsufficientCreditsError,
    RateLimitError,
    ValidationError,
    NotFoundError,
    APIError,
)

with Client() as client:
    try:
        resp = client.smartscraper(
            website_url="https://example.com",
            user_prompt="Extract the product price.",
        )
    except InsufficientCreditsError as e:
        print(f"need {e.required}, have {e.balance}")
    except RateLimitError as e:
        print("throttled:", e.reason)          # rate_limit_per_min | max_concurrent_requests | sb_runs_per_month
    except AuthenticationError:
        print("bad or missing API key")
    except ValidationError as e:
        print("extraction failed validation:", e.details)
    except NotFoundError:
        print("no such resource")
    except APIError as e:
        # Any other (or brand-new) error code lands here; the raw code is preserved.
        print(e.status_code, e.code, e.message, e.request_id)
```

Exception families (subtypes of `APIError` unless noted):

| Exception | Error code(s) |
|---|---|
| `AuthenticationError` | `unauthorized` |
| `InsufficientCreditsError` | `insufficient_credits` (`.balance`, `.required`) |
| `EmailVerificationError` | `email_verification_required` |
| `ForbiddenError` | `forbidden` |
| `NotFoundError` | `not_found` |
| `ConflictError` | `conflict`, `account_deletion_pending` (`.deletion_scheduled_for`) |
| `BadRequestError` | `invalid_request` |
| `ValidationError` | `validation_failed` |
| `RateLimitError` | `rate_limited` (`.reason`) |
| `ServerError` | `internal_error`, `service_unavailable` |
| `APIError` | any unknown code (raw `.code` preserved) |
| `TransportError` / `APITimeoutError` | network failure / timeout (not HTTP) |
| `ConfigurationError` | missing API key at construction |
| `RunFailedError` / `WaitTimeoutError` | terminal-failed run / wait deadline (carry `.run`) |

## Configuration

| Option | Default | Notes |
|---|---|---|
| `api_key` | `WEBSCRAPE_API_KEY` env var | fails fast if neither set |
| `base_url` | `https://api.webscrape.ai/v1` | override for self-hosted / staging |
| `timeout` | `180.0` seconds | per request |
| `max_retries` | `2` | typed GETs only, up to 3 attempts, `0` disables |
| `http_client` | new `httpx.Client` / `httpx.AsyncClient` | pass your own to customize transport, proxies, TLS |

Only typed SmartBrowse reads can retry HTTP 429, 500, 502, 503 or connection
failures. They use exponential backoff with full jitter up to 30 seconds and
honor `Retry-After` in seconds. Disable retries and redirects in custom transports
and proxies that could replay a write.

## Docs

Full API reference: <https://webscrape.ai/docs>

## License

MIT
