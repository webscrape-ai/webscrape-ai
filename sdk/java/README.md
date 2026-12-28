# webscrape.ai Java SDK

Official Java client for the [webscrape.ai](https://webscrape.ai) API. Use typed extraction helpers or generated methods for all four products.

- Java 11+, single runtime dependency (Jackson databind). HTTP via the JDK's `java.net.http.HttpClient`.
- Synchronous and `...Async()` (`CompletableFuture`) methods.
- Automatic retries with backoff for typed reads.
- A `runAndWait` helper that collapses SmartBrowse dispatch + polling into one call.
- Typed exceptions you can branch on.

## Install

Maven:

```xml
<dependency>
  <groupId>ai.webscrape</groupId>
  <artifactId>webscrape-sdk</artifactId>
  <version>0.2.0</version>
</dependency>
```

Gradle:

```groovy
implementation "ai.webscrape:webscrape-sdk:0.2.0"
```

## Current API

Use `client.api().getBrowseUsage()` to check Browse limits for free.
See [all generated methods](https://github.com/webscrape-ai/webscrape-ai/blob/main/sdk/API.md)
for recipe lists, sessions, profiles and file downloads. Generated calls make one attempt.
Use a source checkout for changes ahead of the latest package release.

For named SmartBrowse inputs, use `client.smartBrowse().run(recipeId, Map.of("query", "lamp"))`.
Each dispatch can start a paid run. Check history after an uncertain response.
This source revision makes one attempt for Scrape, SmartScraper and all writes,
even when retries are enabled. On older packages, disable retries to prevent
automatic extraction retries.

## Authentication

Generate a key in the [dashboard](https://webscrape.ai/app/api-keys) (format
`wsg_live_...`). Pass it to the builder, or set the `WEBSCRAPE_API_KEY` environment variable
and let the builder pick it up:

```java
WebscrapeClient client = WebscrapeClient.builder()
        .apiKey("wsg_live_...")   // optional; falls back to WEBSCRAPE_API_KEY
        .build();
```

If neither is present, `build()` throws `IllegalStateException` immediately — no late 401.

## Quickstart

### Scrape a page

```java
import ai.webscrape.sdk.*;

WebscrapeResponse<ScrapeData> resp = client.scrape(
        ScrapeRequest.builder("https://example.com")
                .clean(true)          // HTML -> cleaned HTML
                .extractLinks(true)
                .build());

System.out.println(resp.getData().getHtml());
System.out.println("credits used: " + resp.getCreditsUsed()
        + ", remaining: " + resp.getCreditsRemaining());
```

### Structured extraction with an output schema

```java
Map<String, Object> schema = Map.of(
        "type", "object",
        "properties", Map.of(
                "title", Map.of("type", "string"),
                "score", Map.of("type", "integer")));

WebscrapeResponse<SmartscraperData> resp = client.smartscraper(
        SmartscraperRequest.builder("https://news.ycombinator.com",
                        "Extract the top story's title and score")
                .outputSchema(schema)
                .detailLevel("high")
                .build());

// Raw tree...
JsonNode result = resp.getData().getResult();
// ...or bind to your own type:
Story story = resp.getData().resultAs(Story.class);
```

### Run a SmartBrowse recipe and wait for the result

```java
WebscrapeResponse<SmartBrowseRun> run =
        client.smartBrowse().runAndWait("m3Yc2tFvN8q");   // dispatch + poll to terminal

System.out.println("pages: " + run.getData().getPagesExtracted()
        + ", items: " + run.getData().getItemsExtracted()
        + ", credits: " + run.getData().getCreditsUsed());
```

Prefer to drive it yourself?

```java
WebscrapeResponse<SmartBrowseRunDispatch> dispatch = client.smartBrowse().run("m3Yc2tFvN8q");
String runId = dispatch.getData().getRunId();

WaitOptions opts = WaitOptions.builder()
        .pollInterval(Duration.ofSeconds(2))
        .timeout(Duration.ofMinutes(10))
        .build();
WebscrapeResponse<SmartBrowseRun> result = client.smartBrowse().waitForRun(runId, opts);
```

### Async

Every method has an `...Async()` variant returning a `CompletableFuture`:

```java
client.scrapeAsync(ScrapeRequest.builder("https://example.com").build())
        .thenAccept(r -> System.out.println(r.getData().getHtml()));
```

Async futures **complete exceptionally with the same exceptions** as the sync methods.
Because that is how `CompletableFuture` works, `join()` surfaces them wrapped in a
`CompletionException` and `get()` wrapped in an `ExecutionException` — unwrap `getCause()`.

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

Every failure is an unchecked `WebscrapeException`. Server error envelopes become typed
`WebscrapeApiException` subtypes you can branch on; branch on `getCode()` / the subtype,
never on the human-readable message.

```java
try {
    client.smartscraper(SmartscraperRequest.builder(url, prompt).build());
} catch (InsufficientCreditsException e) {
    System.out.println("need " + e.getRequired() + ", have " + e.getBalance());
} catch (RateLimitException e) {
    System.out.println("rate limited: " + e.getReason());
} catch (ValidationException e) {
    System.out.println("schema mismatch: " + e.getDetails());
} catch (AuthenticationException e) {
    System.out.println("bad API key");
} catch (WebscrapeApiException e) {
    // any other/unknown API error — raw code is still available
    System.out.println("api error " + e.getCode() + ", request ID " + e.getRequestId());
} catch (WebscrapeException e) {
    // transport, timeout, run-failed, wait-timeout
    System.out.println("client error: " + e.getMessage());
}
```

Exception families: `AuthenticationException`, `InsufficientCreditsException`,
`EmailVerificationException`, `ForbiddenException`, `NotFoundException`, `ConflictException`,
`BadRequestException`, `ValidationException`, `RateLimitException`, `ServerException`, and the
generic `WebscrapeApiException` for unknown codes. Plus `TransportException`,
`WebscrapeTimeoutException`, `RunFailedException` (carries the run), and `WaitTimeoutException`
(carries the last-seen run).

## Configuration

| Builder option | Default | Notes |
|---|---|---|
| `apiKey(String)` | `WEBSCRAPE_API_KEY` env var | required (via option or env) |
| `baseUrl(String)` | `https://api.webscrape.ai/v1` | trailing slash tolerated |
| `timeout(Duration)` | 180s | per request |
| `maxRetries(int)` | 2 | typed GETs only, up to 3 attempts, 0 disables |
| `httpClient(HttpClient)` | built-in | supply your own for proxy/TLS/executor |

Only typed SmartBrowse reads can retry HTTP 429, 500, 502, 503 or connection
failures. They use exponential backoff with full jitter up to 30 seconds and
honor `Retry-After` in seconds. If the server asks for more than 30 seconds
or the wait would reach the polling deadline, the SDK returns the original error.
Disable retries and redirects in custom transports and proxies that could replay a write.

## Examples

Runnable programs in [`examples/`](examples/) (`ScrapeExample`, `SmartscraperExample`,
`SmartbrowseExample`) read `WEBSCRAPE_API_KEY` from the environment. Build the jar, then run
one with Java's single-file launcher:

```bash
mvn -q -B package
export WEBSCRAPE_API_KEY=wsg_live_...
java --class-path target/classes examples/ScrapeExample.java
```

## License

MIT. Full API docs: <https://webscrape.ai/docs>.
