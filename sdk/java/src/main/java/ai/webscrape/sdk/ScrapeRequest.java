package ai.webscrape.sdk;

import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;

/**
 * Request body for {@code POST /scrape}. Build with {@link #builder(String)}. Only fields the
 * caller sets are serialized — unset optionals are omitted entirely, so a tri-state field like
 * {@code tag_truncate} stays absent unless explicitly configured.
 */
@JsonInclude(JsonInclude.Include.NON_NULL)
public final class ScrapeRequest {

    @JsonProperty("html")
    private final String html;

    @JsonProperty("markdown")
    private final String markdown;

    @JsonProperty("wait_for")
    private final Map<String, Object> waitFor;

    @JsonProperty("actions")
    private final List<Map<String, Object>> actions;

    @JsonProperty("scroll")
    private final Map<String, Object> scroll;

    @JsonProperty("screenshot")
    private final Object screenshot;

    @JsonProperty("format")
    private final String format;

    @JsonProperty("formats")
    private final List<String> formats;

    @JsonProperty("website_url")
    private final String websiteUrl;

    @JsonProperty("clean")
    private final Boolean clean;

    @JsonProperty("tag_truncate")
    private final Boolean tagTruncate;

    @JsonProperty("extract_links")
    private final Boolean extractLinks;

    @JsonProperty("include_tags")
    private final List<String> includeTags;

    @JsonProperty("exclude_tags")
    private final List<String> excludeTags;

    @JsonProperty("headers")
    private final Map<String, String> headers;

    @JsonProperty("max_age")
    private final Integer maxAge;

    @JsonProperty("stealth")
    private final Boolean stealth;

    private ScrapeRequest(Builder b) {
        this.html = b.html;
        this.markdown = b.markdown;
        this.waitFor = b.waitFor;
        this.actions = b.actions;
        this.scroll = b.scroll;
        this.screenshot = b.screenshot;
        this.format = b.format;
        this.formats = b.formats;
        this.websiteUrl = b.websiteUrl;
        this.clean = b.clean;
        this.tagTruncate = b.tagTruncate;
        this.extractLinks = b.extractLinks;
        this.includeTags = b.includeTags;
        this.excludeTags = b.excludeTags;
        this.headers = b.headers;
        this.maxAge = b.maxAge;
        this.stealth = b.stealth;
    }

    public static Builder builder() {
        return new Builder();
    }

    public static Builder builder(String websiteUrl) {
        return new Builder().websiteUrl(websiteUrl);
    }

    public String websiteUrl() {
        return websiteUrl;
    }

    /** Fluent builder. */
    public static final class Builder {
        private String html;
        private String markdown;
        private Map<String, Object> waitFor;
        private List<Map<String, Object>> actions;
        private Map<String, Object> scroll;
        private Object screenshot;
        private String format;
        private List<String> formats;
        private String websiteUrl;
        private Boolean clean;
        private Boolean tagTruncate;
        private Boolean extractLinks;
        private List<String> includeTags;
        private List<String> excludeTags;
        private Map<String, String> headers;
        private Integer maxAge;
        private Boolean stealth;

        public Builder html(String value) {
            this.html = value;
            return this;
        }

        public Builder markdown(String value) {
            this.markdown = value;
            return this;
        }

        public Builder waitFor(Map<String, Object> value) {
            this.waitFor = value;
            return this;
        }

        public Builder actions(List<Map<String, Object>> value) {
            this.actions = value;
            return this;
        }

        public Builder scroll(Map<String, Object> value) {
            this.scroll = value;
            return this;
        }

        public Builder screenshot(Object value) {
            this.screenshot = value;
            return this;
        }

        public Builder format(String value) {
            this.format = value;
            return this;
        }

        public Builder formats(List<String> value) {
            this.formats = value;
            return this;
        }

        public Builder websiteUrl(String websiteUrl) {
            this.websiteUrl = websiteUrl;
            return this;
        }

        /** Convert HTML to cleaned HTML. */
        public Builder clean(boolean clean) {
            this.clean = clean;
            return this;
        }

        /** When cleaning, replace inline images with their alt text (server default true). */
        public Builder tagTruncate(boolean tagTruncate) {
            this.tagTruncate = tagTruncate;
            return this;
        }

        /** Include a deduplicated list of outbound links. */
        public Builder extractLinks(boolean extractLinks) {
            this.extractLinks = extractLinks;
            return this;
        }

        /** Whitelist of HTML tags to keep when cleaning. */
        public Builder includeTags(List<String> includeTags) {
            this.includeTags = includeTags == null ? null : List.copyOf(includeTags);
            return this;
        }

        /** Blacklist of HTML tags to drop when cleaning. */
        public Builder excludeTags(List<String> excludeTags) {
            this.excludeTags = excludeTags == null ? null : List.copyOf(excludeTags);
            return this;
        }

        /** Custom request headers forwarded to the fetcher; providing any disables URL caching. */
        public Builder headers(Map<String, String> headers) {
            this.headers = headers == null ? null : new LinkedHashMap<>(headers);
            return this;
        }

        /** Add a single custom header. */
        public Builder header(String name, String value) {
            if (this.headers == null) {
                this.headers = new LinkedHashMap<>();
            }
            this.headers.put(name, value);
            return this;
        }

        /** URL-cache opt-in: accept cache entries fresher than {@code maxAge} seconds. */
        public Builder maxAge(int maxAge) {
            this.maxAge = maxAge;
            return this;
        }

        /** Browser-based stealth fetch. */
        public Builder stealth(boolean stealth) {
            this.stealth = stealth;
            return this;
        }

        public ScrapeRequest build() {
            if (html == null && markdown == null) Objects.requireNonNull(websiteUrl, "A content source is required");
            if (html != null && markdown != null) throw new IllegalArgumentException("Choose HTML or Markdown");
            String content = html != null ? html : markdown;
            if (content != null && content.getBytes(java.nio.charset.StandardCharsets.UTF_8).length > 2097152) {
                throw new IllegalArgumentException("Supplied content exceeds 2 MiB");
            }
            return new ScrapeRequest(this);
        }
    }
}
