# webscrape.ai Go SDK

[![Go Reference](https://pkg.go.dev/badge/github.com/webscrape-ai/webscrape-ai/sdk/go.svg)](https://pkg.go.dev/github.com/webscrape-ai/webscrape-ai/sdk/go) [![Go Report Card](https://goreportcard.com/badge/github.com/webscrape-ai/webscrape-ai/sdk/go)](https://goreportcard.com/report/github.com/webscrape-ai/webscrape-ai/sdk/go)

Official Go client for the [webscrape.ai](https://webscrape.ai) API. Zero
dependencies (standard library only), context-first, with automatic
retries for typed reads and a SmartBrowse wait helper.

- Docs: <https://webscrape.ai/docs>
- Repository: <https://github.com/webscrape-ai/webscrape-ai>
- Module: `github.com/webscrape-ai/webscrape-ai/sdk/go`, package `webscrape`

## Install

```bash
go get github.com/webscrape-ai/webscrape-ai/sdk/go
```

The import path ends in `/go`, so use a named import:

```go
import webscrape "github.com/webscrape-ai/webscrape-ai/sdk/go"
```

Requires Go 1.22 or newer.

## Check a table without an API key

In the [sample ledger](examples/table/ledger.html), Riga shipped 406 units.
The empty **In** cell keeps the quantity under **Out**. Run the example
from the repository root with Go 1.22 or newer.

```bash
cd sdk/go
go run ./examples/table
```

The example reads [saved Markdown](examples/table/saved.md) locally, checks
the headings and the Riga row, and prints `OK — Riga shipped 406 units. In is blank.`
It makes no API request, even if you already have a key.

To convert the original HTML, set [`WEBSCRAPE_API_KEY`](#authentication)
and run `go run ./examples/table -live` from `sdk/go`. This sends the ledger to
Scrape and costs [one credit on success](https://webscrape.ai/docs/concepts/credits).
The [code](examples/table/main.go) checks this ledger only.
The [full study](https://webscrape.ai/blog/html-table-to-markdown) covers grouped headings and escaped pipes.

## Current API

Use `client.API.GetBrowseUsage(ctx)` to check Browse limits for free.
See [all generated methods](https://github.com/webscrape-ai/webscrape-ai/blob/main/sdk/API.md)
for recipe lists, sessions, profiles and file downloads. Generated calls make one attempt.
Use a source checkout for changes ahead of the latest package release.

For named SmartBrowse inputs, use `client.SmartBrowse.RunWithInputs(ctx, recipeID, inputs)`.
Each dispatch can start a paid run. Check history after an uncertain response.
This source revision makes one attempt for Scrape, SmartScraper and all writes,
even when retries are enabled. On older packages, disable retries to prevent
automatic extraction retries.

## Authentication

Create an API key in the [dashboard](https://webscrape.ai/app/api-keys)
(format `wsg_live_...`). Pass it explicitly or via the `WEBSCRAPE_API_KEY`
environment variable:

```go
client, err := webscrape.New(webscrape.WithAPIKey("wsg_live_..."))
// or, reading WEBSCRAPE_API_KEY from the environment:
client, err := webscrape.New()
```

If no key is provided and the env var is unset, `New` fails fast with
`webscrape.ErrNoAPIKey` — never a late 401.

## Quickstart

### Scrape — HTML, cleaned HTML, or links

```go
ctx := context.Background()
resp, err := client.Scrape(ctx, &webscrape.ScrapeRequest{
    WebsiteURL:   "https://example.com",
    Clean:        webscrape.Bool(true),  // HTML -> cleaned HTML
    ExtractLinks: webscrape.Bool(true),
})
if err != nil {
    log.Fatal(err)
}
fmt.Println(*resp.Data.HTML)
fmt.Printf("used %d credits, %d remaining\n", resp.CreditsUsed, resp.CreditsRemaining)
```

Optional request fields are pointers (`*bool`, `*int`) so an untouched field is
omitted from the request entirely rather than sent as a default. Use the
`webscrape.Bool`, `webscrape.Int`, and `webscrape.String` helpers to set them.

### SmartScraper — structured extraction

Provide a `UserPrompt` and (optionally) an `OutputSchema`; the result is
validated against the schema with one repair attempt. Decode it into your own
type with `DecodeResult`:

```go
resp, err := client.SmartScraper(ctx, &webscrape.SmartScraperRequest{
    WebsiteURL: "https://news.ycombinator.com",
    UserPrompt: "Extract the front-page stories with title, url, and score.",
    OutputSchema: map[string]any{
        "type": "object",
        "properties": map[string]any{
            "stories": map[string]any{"type": "array"},
        },
    },
})
if err != nil {
    log.Fatal(err)
}

var out struct {
    Stories []struct {
        Title string `json:"title"`
        URL   string `json:"url"`
        Score int    `json:"score"`
    } `json:"stories"`
}
if err := resp.DecodeResult(&out); err != nil {
    log.Fatal(err)
}
```

`resp.Data.Result` is a raw `json.RawMessage` if you'd rather handle the JSON
yourself.

### SmartBrowse — dispatch a recipe run and wait

Recipes are created in the dashboard at <https://webscrape.ai/app>; an API key
can *run* and *poll* them. `RunAndWait` combines dispatch + polling:

```go
run, err := client.SmartBrowse.RunAndWait(ctx, "m3Yc2tFvN8q")
if err != nil {
    var failed *webscrape.RunFailedError
    var timedOut *webscrape.WaitTimeoutError
    switch {
    case errors.As(err, &failed):
        log.Fatalf("run failed: %s", failed.Run.Error)
    case errors.As(err, &timedOut):
        log.Fatalf("timed out; last status %s", timedOut.Run.RunStatus)
    default:
        log.Fatal(err)
    }
}
fmt.Printf("%d pages, %d credits\n", run.Data.PagesExtracted, run.Data.CreditsUsed)
```

Lower-level methods are also available: `SmartBrowse.Run`,
`SmartBrowse.GetRun`, `SmartBrowse.WaitForRun`, and `SmartBrowse.Usage`.
Tune the wait with `webscrape.WithPollInterval` and `webscrape.WithWaitTimeout`.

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

All API-level failures return `*webscrape.APIError`, carrying the HTTP status,
stable error `Code`, message, raw `Details` JSON, and request id. Branch with
the predicate helpers or `errors.As`:

```go
_, err := client.Scrape(ctx, req)
switch {
case webscrape.IsInsufficientCredits(err):
    apiErr, _ := webscrape.AsAPIError(err)
    balance, required, _ := apiErr.Credits()
    log.Printf("need %d credits, have %d", required, balance)
case webscrape.IsRateLimited(err):
    apiErr, _ := webscrape.AsAPIError(err)
    log.Printf("rate limited: %s", apiErr.RateLimitReason())
case webscrape.IsNotFound(err):
    log.Print("not found")
default:
    var apiErr *webscrape.APIError
    if errors.As(err, &apiErr) {
        log.Printf("%s: %s (request_id=%s)", apiErr.Code, apiErr.Message, apiErr.RequestID)
    } else if err != nil {
        log.Printf("transport/timeout: %v", err) // errors.Is(err, context.DeadlineExceeded) etc.
    }
}
```

Predicates: `IsBadRequest`, `IsUnauthorized`, `IsInsufficientCredits`,
`IsEmailVerificationRequired`, `IsForbidden`, `IsNotFound`, `IsConflict`,
`IsAccountDeletionPending`, `IsValidationFailed`, `IsRateLimited`,
`IsServerError`. Unknown error codes surface as a generic `*APIError` with the
raw code string preserved in `Code`.

The SmartBrowse wait helpers additionally return `*RunFailedError` (wrapping
`webscrape.ErrRunFailed`) and `*WaitTimeoutError` (wrapping
`webscrape.ErrWaitTimeout`), both carrying the run for inspection.

## Configuration

| Option | Default | Notes |
|---|---|---|
| `WithAPIKey(string)` | `WEBSCRAPE_API_KEY` env var | required (option or env) |
| `WithBaseURL(string)` | `https://api.webscrape.ai/v1` | trailing slash tolerated |
| `WithTimeout(time.Duration)` | 180s | per HTTP attempt; `<=0` defers to the context |
| `WithMaxRetries(int)` | 2 | typed GETs only, up to 3 attempts, 0 disables |
| `WithHTTPClient(*http.Client)` | no redirects | custom transport/proxy/TLS |

Only typed SmartBrowse reads can retry HTTP 429, 500, 502, 503 or connection
failures. They use exponential backoff with full jitter up to 30 seconds and
honor `Retry-After` in seconds. Disable retries and redirects in custom transports
and proxies that could replay a write.

## Examples

The following [examples](examples/) make live requests with `WEBSCRAPE_API_KEY` from
the environment.

```bash
WEBSCRAPE_API_KEY=wsg_live_... go run ./examples/scrape
WEBSCRAPE_API_KEY=wsg_live_... go run ./examples/smartscraper
WEBSCRAPE_API_KEY=wsg_live_... go run ./examples/smartbrowse <recipe_id>
```

## License

MIT — see [LICENSE](LICENSE).
