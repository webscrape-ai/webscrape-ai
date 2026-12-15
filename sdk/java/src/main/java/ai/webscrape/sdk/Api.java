// Generated from openapi.yaml by codegen/generate.py.
package ai.webscrape.sdk;

import com.fasterxml.jackson.databind.JsonNode;
import java.net.URLEncoder;
import java.net.http.HttpRequest;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import java.util.StringJoiner;
import java.util.concurrent.CompletableFuture;

/** One-shot methods returning full JSON responses or file bytes. */
public final class Api {
    private final WebscrapeClient client;

    Api(WebscrapeClient client) {
        this.client = client;
    }

    static String resourceId(String value) {
        if (!value.matches("[a-zA-Z0-9_-]+")) throw new IllegalArgumentException("Expected a resource ID");
        return value;
    }

    /** POST /scrape */
    public JsonNode scrape(Map<String, ?> body) {
        return WebscrapeClient.await(scrapeAsync(body));
    }

    public CompletableFuture<JsonNode> scrapeAsync(Map<String, ?> body) {
        String path = "/scrape";
        HttpRequest.Builder req = client.baseRequest(path);
        if (body != null) req.header("Content-Type", "application/json").POST(HttpRequest.BodyPublishers.ofByteArray(Json.write(body)));
        else req.POST(HttpRequest.BodyPublishers.noBody());
        return client.readJson(req.build());
    }

    /** POST /smartscraper */
    public JsonNode smartscraper(Map<String, ?> body) {
        return WebscrapeClient.await(smartscraperAsync(body));
    }

    public CompletableFuture<JsonNode> smartscraperAsync(Map<String, ?> body) {
        String path = "/smartscraper";
        HttpRequest.Builder req = client.baseRequest(path);
        if (body != null) req.header("Content-Type", "application/json").POST(HttpRequest.BodyPublishers.ofByteArray(Json.write(body)));
        else req.POST(HttpRequest.BodyPublishers.noBody());
        return client.readJson(req.build());
    }

    /** GET /smartbrowse/recipes */
    public JsonNode listSmartBrowseRecipes(Integer limit, Integer offset) {
        return WebscrapeClient.await(listSmartBrowseRecipesAsync(limit, offset));
    }

    public CompletableFuture<JsonNode> listSmartBrowseRecipesAsync(Integer limit, Integer offset) {
        String path = "/smartbrowse/recipes";
        StringJoiner query = new StringJoiner("&", "?", "").setEmptyValue("");
        if (limit != null) query.add("limit=" + URLEncoder.encode(limit.toString(), StandardCharsets.UTF_8));
        if (offset != null) query.add("offset=" + URLEncoder.encode(offset.toString(), StandardCharsets.UTF_8));
        path += query;
        HttpRequest.Builder req = client.baseRequest(path);
        req.GET();
        return client.readJson(req.build());
    }

    /** GET /smartbrowse/recipes/{id} */
    public JsonNode getSmartBrowseRecipe(String id) {
        return WebscrapeClient.await(getSmartBrowseRecipeAsync(id));
    }

    public CompletableFuture<JsonNode> getSmartBrowseRecipeAsync(String id) {
        String path = "/smartbrowse/recipes/" + resourceId(id);
        HttpRequest.Builder req = client.baseRequest(path);
        req.GET();
        return client.readJson(req.build());
    }

    /** GET /smartbrowse/recipes/{id}/runs */
    public JsonNode listSmartBrowseRuns(String id, Integer limit, Integer offset) {
        return WebscrapeClient.await(listSmartBrowseRunsAsync(id, limit, offset));
    }

    public CompletableFuture<JsonNode> listSmartBrowseRunsAsync(String id, Integer limit, Integer offset) {
        String path = "/smartbrowse/recipes/" + resourceId(id) + "/runs";
        StringJoiner query = new StringJoiner("&", "?", "").setEmptyValue("");
        if (limit != null) query.add("limit=" + URLEncoder.encode(limit.toString(), StandardCharsets.UTF_8));
        if (offset != null) query.add("offset=" + URLEncoder.encode(offset.toString(), StandardCharsets.UTF_8));
        path += query;
        HttpRequest.Builder req = client.baseRequest(path);
        req.GET();
        return client.readJson(req.build());
    }

    /** POST /smartbrowse/recipes/{id}/run */
    public JsonNode dispatchSmartBrowseRun(String id, Map<String, ?> body) {
        return WebscrapeClient.await(dispatchSmartBrowseRunAsync(id, body));
    }

    public CompletableFuture<JsonNode> dispatchSmartBrowseRunAsync(String id, Map<String, ?> body) {
        String path = "/smartbrowse/recipes/" + resourceId(id) + "/run";
        HttpRequest.Builder req = client.baseRequest(path);
        if (body != null) req.header("Content-Type", "application/json").POST(HttpRequest.BodyPublishers.ofByteArray(Json.write(body)));
        else req.POST(HttpRequest.BodyPublishers.noBody());
        return client.readJson(req.build());
    }

    /** GET /smartbrowse/runs/{id} */
    public JsonNode getSmartBrowseRun(String id) {
        return WebscrapeClient.await(getSmartBrowseRunAsync(id));
    }

    public CompletableFuture<JsonNode> getSmartBrowseRunAsync(String id) {
        String path = "/smartbrowse/runs/" + resourceId(id);
        HttpRequest.Builder req = client.baseRequest(path);
        req.GET();
        return client.readJson(req.build());
    }

    /** GET /smartbrowse/usage */
    public JsonNode getSmartBrowseUsage() {
        return WebscrapeClient.await(getSmartBrowseUsageAsync());
    }

    public CompletableFuture<JsonNode> getSmartBrowseUsageAsync() {
        String path = "/smartbrowse/usage";
        HttpRequest.Builder req = client.baseRequest(path);
        req.GET();
        return client.readJson(req.build());
    }

    /** POST /browse/sessions */
    public JsonNode createBrowseSession(String idempotency_key, Map<String, ?> body) {
        return WebscrapeClient.await(createBrowseSessionAsync(idempotency_key, body));
    }

    public CompletableFuture<JsonNode> createBrowseSessionAsync(String idempotency_key, Map<String, ?> body) {
        String path = "/browse/sessions";
        HttpRequest.Builder req = client.baseRequest(path);
        if (idempotency_key != null) req.header("Idempotency-Key", idempotency_key);
        if (body != null) req.header("Content-Type", "application/json").POST(HttpRequest.BodyPublishers.ofByteArray(Json.write(body)));
        else req.POST(HttpRequest.BodyPublishers.noBody());
        return client.readJson(req.build());
    }

    /** GET /browse/sessions */
    public JsonNode listBrowseSessions() {
        return WebscrapeClient.await(listBrowseSessionsAsync());
    }

    public CompletableFuture<JsonNode> listBrowseSessionsAsync() {
        String path = "/browse/sessions";
        HttpRequest.Builder req = client.baseRequest(path);
        req.GET();
        return client.readJson(req.build());
    }

    /** GET /browse/sessions/{id} */
    public JsonNode getBrowseSession(String id) {
        return WebscrapeClient.await(getBrowseSessionAsync(id));
    }

    public CompletableFuture<JsonNode> getBrowseSessionAsync(String id) {
        String path = "/browse/sessions/" + resourceId(id);
        HttpRequest.Builder req = client.baseRequest(path);
        req.GET();
        return client.readJson(req.build());
    }

    /** DELETE /browse/sessions/{id} */
    public JsonNode closeBrowseSession(String id, String prefer) {
        return WebscrapeClient.await(closeBrowseSessionAsync(id, prefer));
    }

    public CompletableFuture<JsonNode> closeBrowseSessionAsync(String id, String prefer) {
        String path = "/browse/sessions/" + resourceId(id);
        HttpRequest.Builder req = client.baseRequest(path);
        if (prefer != null) req.header("Prefer", prefer);
        req.DELETE();
        return client.readJson(req.build());
    }

    /** GET /browse/sessions/{id}/downloads */
    public JsonNode listBrowseDownloads(String id) {
        return WebscrapeClient.await(listBrowseDownloadsAsync(id));
    }

    public CompletableFuture<JsonNode> listBrowseDownloadsAsync(String id) {
        String path = "/browse/sessions/" + resourceId(id) + "/downloads";
        HttpRequest.Builder req = client.baseRequest(path);
        req.GET();
        return client.readJson(req.build());
    }

    /** GET /browse/sessions/{id}/downloads/{download_id} */
    public byte[] getBrowseDownload(String id, String download_id) {
        return WebscrapeClient.await(getBrowseDownloadAsync(id, download_id));
    }

    public CompletableFuture<byte[]> getBrowseDownloadAsync(String id, String download_id) {
        String path = "/browse/sessions/" + resourceId(id) + "/downloads/" + resourceId(download_id);
        HttpRequest.Builder req = client.baseRequest(path);
        req.setHeader("Accept", "*/*");
        req.GET();
        return client.readBytes(req.build());
    }

    /** POST /browse/sessions/{id}/connect */
    public JsonNode connectBrowseSession(String id) {
        return WebscrapeClient.await(connectBrowseSessionAsync(id));
    }

    public CompletableFuture<JsonNode> connectBrowseSessionAsync(String id) {
        String path = "/browse/sessions/" + resourceId(id) + "/connect";
        HttpRequest.Builder req = client.baseRequest(path);
        req.POST(HttpRequest.BodyPublishers.noBody());
        return client.readJson(req.build());
    }

    /** POST /browse/sessions/{id}/live */
    public JsonNode viewBrowseSession(String id) {
        return WebscrapeClient.await(viewBrowseSessionAsync(id));
    }

    public CompletableFuture<JsonNode> viewBrowseSessionAsync(String id) {
        String path = "/browse/sessions/" + resourceId(id) + "/live";
        HttpRequest.Builder req = client.baseRequest(path);
        req.POST(HttpRequest.BodyPublishers.noBody());
        return client.readJson(req.build());
    }

    /** GET /browse/sessions/{id}/recording */
    public byte[] fetchBrowseRecording(String id, String format, Integer segment) {
        return WebscrapeClient.await(fetchBrowseRecordingAsync(id, format, segment));
    }

    public CompletableFuture<byte[]> fetchBrowseRecordingAsync(String id, String format, Integer segment) {
        String path = "/browse/sessions/" + resourceId(id) + "/recording";
        StringJoiner query = new StringJoiner("&", "?", "").setEmptyValue("");
        if (format != null) query.add("format=" + URLEncoder.encode(format.toString(), StandardCharsets.UTF_8));
        if (segment != null) query.add("segment=" + URLEncoder.encode(segment.toString(), StandardCharsets.UTF_8));
        path += query;
        HttpRequest.Builder req = client.baseRequest(path);
        req.setHeader("Accept", "*/*");
        req.GET();
        return client.readBytes(req.build());
    }

    /** GET /browse/usage */
    public JsonNode getBrowseUsage() {
        return WebscrapeClient.await(getBrowseUsageAsync());
    }

    public CompletableFuture<JsonNode> getBrowseUsageAsync() {
        String path = "/browse/usage";
        HttpRequest.Builder req = client.baseRequest(path);
        req.GET();
        return client.readJson(req.build());
    }

    /** POST /browse/profiles */
    public JsonNode createBrowseProfile(Map<String, ?> body) {
        return WebscrapeClient.await(createBrowseProfileAsync(body));
    }

    public CompletableFuture<JsonNode> createBrowseProfileAsync(Map<String, ?> body) {
        String path = "/browse/profiles";
        HttpRequest.Builder req = client.baseRequest(path);
        if (body != null) req.header("Content-Type", "application/json").POST(HttpRequest.BodyPublishers.ofByteArray(Json.write(body)));
        else req.POST(HttpRequest.BodyPublishers.noBody());
        return client.readJson(req.build());
    }

    /** GET /browse/profiles */
    public JsonNode listBrowseProfiles(Integer limit, Integer offset) {
        return WebscrapeClient.await(listBrowseProfilesAsync(limit, offset));
    }

    public CompletableFuture<JsonNode> listBrowseProfilesAsync(Integer limit, Integer offset) {
        String path = "/browse/profiles";
        StringJoiner query = new StringJoiner("&", "?", "").setEmptyValue("");
        if (limit != null) query.add("limit=" + URLEncoder.encode(limit.toString(), StandardCharsets.UTF_8));
        if (offset != null) query.add("offset=" + URLEncoder.encode(offset.toString(), StandardCharsets.UTF_8));
        path += query;
        HttpRequest.Builder req = client.baseRequest(path);
        req.GET();
        return client.readJson(req.build());
    }

    /** GET /browse/profiles/{id} */
    public JsonNode getBrowseProfile(String id) {
        return WebscrapeClient.await(getBrowseProfileAsync(id));
    }

    public CompletableFuture<JsonNode> getBrowseProfileAsync(String id) {
        String path = "/browse/profiles/" + resourceId(id);
        HttpRequest.Builder req = client.baseRequest(path);
        req.GET();
        return client.readJson(req.build());
    }

    /** DELETE /browse/profiles/{id} */
    public JsonNode deleteBrowseProfile(String id) {
        return WebscrapeClient.await(deleteBrowseProfileAsync(id));
    }

    public CompletableFuture<JsonNode> deleteBrowseProfileAsync(String id) {
        String path = "/browse/profiles/" + resourceId(id);
        HttpRequest.Builder req = client.baseRequest(path);
        req.DELETE();
        return client.readJson(req.build());
    }

    /** POST /browse/profiles/{id}/rollback */
    public JsonNode rollbackBrowseProfile(String id, Map<String, ?> body) {
        return WebscrapeClient.await(rollbackBrowseProfileAsync(id, body));
    }

    public CompletableFuture<JsonNode> rollbackBrowseProfileAsync(String id, Map<String, ?> body) {
        String path = "/browse/profiles/" + resourceId(id) + "/rollback";
        HttpRequest.Builder req = client.baseRequest(path);
        if (body != null) req.header("Content-Type", "application/json").POST(HttpRequest.BodyPublishers.ofByteArray(Json.write(body)));
        else req.POST(HttpRequest.BodyPublishers.noBody());
        return client.readJson(req.build());
    }
}
