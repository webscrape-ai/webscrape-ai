package ai.webscrape.sdk;

import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.time.Duration;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** Retry policy. */
class RetryTest {

    private MockServer server;

    @BeforeEach
    void setUp() throws IOException {
        server = new MockServer();
    }

    @AfterEach
    void tearDown() {
        server.close();
    }

    private WebscrapeClient client(int maxRetries) {
        return WebscrapeClient.builder()
                .apiKey("wsg_live_testkey000000000000000000000")
                .baseUrl(server.baseUrl())
                .maxRetries(maxRetries)
                .backoffBaseMillis(1) // keep tests fast; full jitter over ~[0,1ms]
                .build();
    }

    @Test
    void retriesOn429ThenSucceeds() {
        server.enqueueJson(429, "{\"status\":\"error\",\"error\":{\"code\":\"rate_limited\","
                + "\"message\":\"slow down\",\"details\":{\"reason\":\"rate_limit_per_min\",\"limit_per_min\":60}},"
                + "\"request_id\":\"req_429\"}");
        server.enqueueJson(200, "{\"status\":\"completed\",\"data\":{\"runs_used_30d\":2},"
                + "\"credits_used\":0,\"credits_remaining\":9,\"request_id\":\"req_ok\"}");

        WebscrapeResponse<SmartBrowseUsage> resp =
                client(2).smartBrowse().usage();

        assertEquals(2, resp.getData().getRunsUsed30d());
        assertEquals(2, server.requestCount(), "one retry after the 429");
    }

    @Test
    void maxRetriesZeroSurfacesFirst429() {
        server.enqueueJson(429, "{\"status\":\"error\",\"error\":{\"code\":\"rate_limited\","
                + "\"message\":\"slow down\",\"details\":{\"reason\":\"rate_limit_per_min\"}},"
                + "\"request_id\":\"req_429\"}");
        // A success is queued behind it that must NOT be consumed.
        server.enqueueJson(200, "{\"status\":\"completed\",\"data\":{\"request_id\":\"eng\"},"
                + "\"credits_used\":0,\"credits_remaining\":9,\"request_id\":\"req_ok\"}");

        assertThrows(RateLimitException.class,
                () -> client(0).smartBrowse().usage());
        assertEquals(1, server.requestCount(), "no retry when maxRetries=0");
    }

    @Test
    void singleAttemptForWrites() {
        WebscrapeClient c = client(2);
        for (int status : new int[]{307, 308, 402, 409, 429, 500, 502, 503}) {
            int before = server.requestCount();
            String code = status == 409 ? "settlement_unconfirmed" : "failed";
            server.enqueue(new MockServer.Canned(status, "{\"status\":\"error\",\"error\":{\"code\":\"" + code + "\"}}")
                    .header("X-Request-ID", "req_header").header("Location", "/redirect"));
            WebscrapeApiException ex = assertThrows(WebscrapeApiException.class,
                    () -> c.scrape(ScrapeRequest.builder("https://example.com").build()));
            assertEquals(status, ex.getStatusCode());
            assertEquals(code, ex.getCode());
            assertEquals("req_header", ex.getRequestId());
            assertEquals(before + 1, server.requestCount());
        }
    }

    @Test
    void serverDelayBeyondRetryBudgetSurfacesRateLimit() {
        server.enqueue(new MockServer.Canned(429, "{\"error\":{\"code\":\"rate_limited\"}}")
                .header("Retry-After", "61").header("X-Request-ID", "req_header"));
        RateLimitException ex = assertThrows(RateLimitException.class, () -> client(2).smartBrowse().usage());
        assertEquals("req_header", ex.getRequestId());
        assertEquals(1, server.requestCount());
    }

    @Test
    void oversizedServerDelayDoesNotFallBackToJitter() {
        server.enqueue(new MockServer.Canned(429, "{\"error\":{\"code\":\"rate_limited\"}}")
                .header("Retry-After", "18446744073709551616"));
        assertThrows(RateLimitException.class, () -> client(2).smartBrowse().usage());
        assertEquals(1, server.requestCount());
    }

    @Test
    void noJitterRetryOncePollBudgetExpires() {
        server.enqueueJson(503, "{\"error\":{\"code\":\"service_unavailable\"}}");
        WaitOptions opts = WaitOptions.builder().timeout(Duration.ofNanos(1)).build();
        assertThrows(ServerException.class, () -> client(2).smartBrowse().waitForRun("r", opts));
        assertEquals(1, server.requestCount());
    }

    @Test
    void serverDelayBeyondPollDeadlineStopsRead() {
        server.enqueue(new MockServer.Canned(429, "{\"error\":{\"code\":\"rate_limited\"}}")
                .header("Retry-After", "2"));
        WaitOptions opts = WaitOptions.builder().timeout(Duration.ofSeconds(1)).build();
        assertThrows(RateLimitException.class, () -> client(2).smartBrowse().waitForRun("r", opts));
        assertEquals(1, server.requestCount());
    }

    @Test
    void stringErrorKeepsBodyRequestId() {
        server.enqueue(new MockServer.Canned(401, "{\"error\":\"unauthorized\",\"request_id\":\"req_body\"}")
                .header("X-Request-ID", "req_header"));
        AuthenticationException ex = assertThrows(AuthenticationException.class, () -> client(2).smartBrowse().usage());
        assertEquals("req_body", ex.getRequestId());
        assertEquals(1, server.requestCount());
    }

    @Test
    void plainBadRequestIsNotRetried() {
        server.enqueueJson(400, "{\"status\":\"error\",\"error\":{\"code\":\"invalid_request\","
                + "\"message\":\"url is required\"},\"request_id\":\"req_400\"}");

        assertThrows(BadRequestException.class,
                () -> client(2).scrape(ScrapeRequest.builder("https://example.com").build()));
        assertEquals(1, server.requestCount(), "4xx (other than 429) is never retried");
    }

    @Test
    void exhaustedRetriesSurfaceTypedError() {
        // Three 500s; maxRetries=2 => 3 attempts, then the typed ServerException.
        for (int i = 0; i < 3; i++) {
            server.enqueueJson(500, "{\"status\":\"error\",\"error\":{\"code\":\"internal_error\","
                    + "\"message\":\"boom\"},\"request_id\":\"req_500\"}");
        }

        ServerException ex = assertThrows(ServerException.class,
                () -> client(2).smartBrowse().usage());
        assertEquals(500, ex.getStatusCode());
        assertEquals(3, server.requestCount(), "3 attempts total");
    }

    @Test
    void connectionFailureWrapsAsTransportException() {
        // Point at a closed port: connection refused => ConnectException => TransportException.
        WebscrapeClient c = WebscrapeClient.builder()
                .apiKey("wsg_live_testkey000000000000000000000")
                .baseUrl("http://127.0.0.1:1/v1")
                .maxRetries(0)
                .build();

        TransportException ex = assertThrows(TransportException.class,
                () -> c.scrape(ScrapeRequest.builder("https://example.com").build()));
        assertTrue(ex.getCause() instanceof IOException || ex.getCause() != null);
    }
}
