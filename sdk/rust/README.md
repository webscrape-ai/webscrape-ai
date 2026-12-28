# webscrape-ai (Rust)

[![crates.io](https://img.shields.io/crates/v/webscrape-ai.svg)](https://crates.io/crates/webscrape-ai) [![docs.rs](https://img.shields.io/docsrs/webscrape-ai)](https://docs.rs/webscrape-ai)

Official Rust SDK for the [webscrape.ai](https://webscrape.ai) API — fetch pages
and get back HTML, cleaned HTML, links, or LLM-structured JSON, plus
real-Chrome recipe replay via SmartBrowse.

- Async-first ([`tokio`]-based), with an optional synchronous `blocking` client.
- Typed, builder-pattern requests; unset options are omitted from the wire.
- One `Error` enum covering typed API errors, transport, timeouts, and the
  SmartBrowse wait-helper outcomes.
- Automatic retries for typed reads with full-jitter backoff.

Full API docs: <https://webscrape.ai/docs>.

## Install

```toml
[dependencies]
webscrape-ai = "0.2"
tokio = { version = "1", features = ["full"] }
```

Enable the synchronous client with the `blocking` feature:

```toml
webscrape-ai = { version = "0.2", features = ["blocking"] }
```

## Current API

Use `client.api().get_browse_usage().await?` to check Browse limits for free.
See [all generated methods](https://github.com/webscrape-ai/webscrape-ai/blob/main/sdk/API.md)
for recipe lists, sessions, profiles and file downloads. Generated calls make one attempt.
Use a source checkout for changes ahead of the latest package release.

For named SmartBrowse inputs, use `client.smartbrowse().run_with_inputs(id, &inputs).await?`.
Each dispatch can start a paid run. Check history after an uncertain response.
This source revision makes one attempt for Scrape, SmartScraper and all writes,
even when retries are enabled. On older packages, disable retries to prevent
automatic extraction retries.

## Authentication

Every request sends an `X-API-Key` header. Provide the key explicitly or via the
`WEBSCRAPE_API_KEY` environment variable. A missing key fails fast at
construction:

```rust,no_run
use webscrape_ai::Client;

# fn main() -> Result<(), webscrape_ai::Error> {
let client = Client::new("wsg_live_...")?; // explicit
let client = Client::from_env()?;          // reads WEBSCRAPE_API_KEY
# Ok(()) }
```

## Quickstart — scrape

```rust,no_run
use webscrape_ai::{Client, ScrapeRequest};

# async fn run() -> Result<(), webscrape_ai::Error> {
let client = Client::from_env()?;

let resp = client
    .scrape(
        ScrapeRequest::new("https://example.com")
            .clean(true)          // HTML -> cleaned HTML
            .extract_links(true),
    )
    .await?;

println!("credits used: {:?}", resp.credits_used);
println!("HTML:\n{}", resp.data.html.unwrap_or_default());
# Ok(()) }
```

## Quickstart — smartscraper (with `output_schema`)

```rust,no_run
use serde::Deserialize;
use serde_json::json;
use webscrape_ai::{Client, SmartScraperRequest};

#[derive(Deserialize)]
struct Page { stories: Vec<Story> }
#[derive(Deserialize)]
struct Story { title: Option<String>, url: Option<String>, score: Option<i64> }

# async fn run() -> Result<(), webscrape_ai::Error> {
let client = Client::from_env()?;

let resp = client
    .smartscraper(
        SmartScraperRequest::new(
            "https://news.ycombinator.com",
            "Extract the front-page stories with title, url, and score.",
        )
        .output_schema(json!({
            "type": "object",
            "properties": { "stories": { "type": "array" } }
        })),
    )
    .await?;

// `data.result` is a serde_json::Value; decode into your own type:
let page: Page = resp.data.result_as()?;
println!("{} stories", page.stories.len());
# Ok(()) }
```

## SmartBrowse — dispatch and wait

An API key can *run* a recipe and *poll* it; recipes are authored in the
dashboard. `run_and_wait` dispatches then polls until the run is terminal.

```rust,no_run
use webscrape_ai::{Client, Error, WaitOptions};

# async fn run() -> Result<(), webscrape_ai::Error> {
let client = Client::from_env()?;

match client
    .smartbrowse()
    .run_and_wait("m3Yc2tFvN8q", WaitOptions::default())
    .await
{
    Ok(resp) => println!("pages: {:?}", resp.data.pages_extracted),
    Err(Error::RunFailed { run }) => eprintln!("failed: {:?}", run.error),
    Err(Error::WaitTimeout { last }) => eprintln!("still {}", last.run_status),
    Err(e) => return Err(e),
}
# Ok(()) }
```

Lower-level methods: `smartbrowse().run(id)`, `.get_run(id)`,
`.wait_for_run(id, opts)`, `.usage()`.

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

All methods return `Result<T, Error>`. Branch on the stable
[`ErrorCode`](https://docs.rs/webscrape-ai) — never on the human message.

```rust,no_run
use webscrape_ai::{Client, Error, ErrorCode, ScrapeRequest};

# async fn run() -> Result<(), Box<dyn std::error::Error>> {
let client = Client::from_env()?;
match client.scrape(ScrapeRequest::new("https://example.com")).await {
    Ok(resp) => println!("{:?}", resp.data.html),
    Err(Error::Api(e)) => match e.kind() {
        ErrorCode::InsufficientCredits => {
            eprintln!("need {:?}, have {:?}", e.required(), e.balance());
        }
        ErrorCode::RateLimited => eprintln!("rate limited ({:?})", e.reason()),
        ErrorCode::Unauthorized => eprintln!("bad API key"),
        other => eprintln!("api error {other}, request ID {:?}", e.request_id()),
    },
    Err(Error::Timeout(d)) => eprintln!("timed out after {d:?}"),
    Err(Error::Transport(e)) => eprintln!("network error: {e}"),
    Err(e) => eprintln!("{e}"),
}
# Ok(()) }
```

## Blocking client

With the `blocking` feature, `webscrape_ai::blocking::Client` mirrors the async
surface synchronously:

```rust,no_run
# #[cfg(feature = "blocking")]
# fn run() -> Result<(), webscrape_ai::Error> {
use webscrape_ai::{blocking::Client, ScrapeRequest};

let client = Client::from_env()?;
let resp = client.scrape(ScrapeRequest::new("https://example.com").clean(true))?;
println!("{:?}", resp.data.html);
# Ok(()) }
```

## Configuration

| Option | Builder method | Default |
|---|---|---|
| API key | `.api_key(...)` | `WEBSCRAPE_API_KEY` env var |
| Base URL | `.base_url(...)` | `https://api.webscrape.ai/v1` |
| Per-request timeout | `.timeout(...)` | 180s |
| Max typed GET retries | `.max_retries(...)` | 2 (0 disables) |
| Custom HTTP client | `.http_client(...)` | new `reqwest::Client` |

```rust,no_run
use std::time::Duration;
use webscrape_ai::Client;

# fn main() -> Result<(), webscrape_ai::Error> {
let client = Client::builder()
    .api_key("wsg_live_...")
    .timeout(Duration::from_secs(60))
    .max_retries(3)
    .build()?;
# let _ = client;
# Ok(()) }
```

Only typed SmartBrowse reads can retry HTTP 429, 500, 502, 503 or connection
failures. They use exponential backoff with full jitter up to 30 seconds and
honor `Retry-After` in seconds. If the server asks for more than 300 seconds
or the wait would reach the polling deadline, the SDK returns the original error.
Disable retries and redirects in custom transports and proxies that could replay a write.

## Examples

Runnable programs in [`examples/`](examples): `scrape`, `smartscraper`,
`smartbrowse`. Each reads `WEBSCRAPE_API_KEY` from the environment.

```bash
WEBSCRAPE_API_KEY=wsg_live_... cargo run --example scrape
```

## License

MIT.
