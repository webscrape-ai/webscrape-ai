package ai.webscrape.sdk;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Page metadata for HTML scrapes. All fields nullable; the whole object is {@code null} for PDFs. */
@JsonIgnoreProperties(ignoreUnknown = true)
public final class PageMetadata {

    @JsonProperty("canonical")
    private String canonical;

    public String getCanonical() {
        return canonical;
    }

    @JsonProperty("author")
    private String author;

    public String getAuthor() {
        return author;
    }

    @JsonProperty("keywords")
    private java.util.List<String> keywords;

    public java.util.List<String> getKeywords() {
        return keywords;
    }

    @JsonProperty("site_name")
    private String siteName;

    public String getSiteName() {
        return siteName;
    }

    @JsonProperty("image")
    private String image;

    public String getImage() {
        return image;
    }

    @JsonProperty("type")
    private String type;

    public String getType() {
        return type;
    }

    @JsonProperty("published_time")
    private String publishedTime;

    public String getPublishedTime() {
        return publishedTime;
    }

    @JsonProperty("modified_time")
    private String modifiedTime;

    public String getModifiedTime() {
        return modifiedTime;
    }

    @JsonProperty("favicon")
    private String favicon;

    public String getFavicon() {
        return favicon;
    }


    @JsonProperty("title")
    private String title;

    @JsonProperty("description")
    private String description;

    @JsonProperty("language")
    private String language;

    public String getTitle() {
        return title;
    }

    public String getDescription() {
        return description;
    }

    public String getLanguage() {
        return language;
    }
}
