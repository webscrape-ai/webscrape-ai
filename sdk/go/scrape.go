package webscrape

import (
	"context"
	"encoding/json"
	"errors"
	"net/http"
)

// ScrapeRequest accepts a URL or supplied HTML or Markdown.
type ScrapeRequest struct {
	WebsiteURL string           `json:"website_url,omitempty"`
	HTML       string           `json:"html,omitempty"`
	Markdown   string           `json:"markdown,omitempty"`
	WaitFor    map[string]any   `json:"wait_for,omitempty"`
	Actions    []map[string]any `json:"actions,omitempty"`
	Scroll     map[string]any   `json:"scroll,omitempty"`
	Screenshot any              `json:"screenshot,omitempty"`
	Format     string           `json:"format,omitempty"`
	Formats    []string         `json:"formats,omitempty"`
	// Clean converts HTML to cleaned HTML. Default false.
	Clean *bool `json:"clean,omitempty"`
	// TagTruncate replaces inline images with their alt text when Clean is
	// set. Server default true; set Bool(false) to keep image tags.
	TagTruncate *bool `json:"tag_truncate,omitempty"`
	// ExtractLinks includes a deduplicated list of outbound links. Default false.
	ExtractLinks *bool `json:"extract_links,omitempty"`
	// IncludeTags is a whitelist of HTML tags to keep when Clean is set.
	IncludeTags []string `json:"include_tags,omitempty"`
	// ExcludeTags is a blacklist of HTML tags to drop when Clean is set.
	ExcludeTags []string `json:"exclude_tags,omitempty"`
	// Headers are custom request headers forwarded to the fetcher. Providing
	// any header disables URL caching for the request.
	Headers map[string]string `json:"headers,omitempty"`
	// MaxAge opts into the URL cache: omitted fetches fresh; a value > 0
	// accepts cache entries fresher than that many seconds. Use Int to set.
	MaxAge *int `json:"max_age,omitempty"`
	// Stealth uses browser-based fetching. Default false.
	Stealth *bool `json:"stealth,omitempty"`
}

// LinkInfo is a single outbound link, present when ExtractLinks was set.
type LinkInfo struct {
	URL  string `json:"url"`
	Text string `json:"text"`
}

// PageMetadata carries HTML page metadata. Every field is nullable; the whole
// object is null for PDFs.
type PageMetadata struct {
	Canonical     *string  `json:"canonical"`
	Author        *string  `json:"author"`
	Keywords      []string `json:"keywords"`
	SiteName      *string  `json:"site_name"`
	Image         *string  `json:"image"`
	Type          *string  `json:"type"`
	PublishedTime *string  `json:"published_time"`
	ModifiedTime  *string  `json:"modified_time"`
	Favicon       *string  `json:"favicon"`
	Title         *string  `json:"title"`
	Description   *string  `json:"description"`
	Language      *string  `json:"language"`
}

// Pagination holds discovered next/prev page URLs.
type Pagination struct {
	Next *string `json:"next"`
	Prev *string `json:"prev"`
}

// StructuredData holds structured data extracted from the page (JSON-LD,
// microdata, pagination hints), when available.
type StructuredData struct {
	JSONLD     []json.RawMessage `json:"json_ld"`
	Microdata  []json.RawMessage `json:"microdata"`
	Pagination *Pagination       `json:"pagination"`
}

// ScrapeData is the data payload of a scrape response. All fields are
// optional/nullable; absent fields are returned as explicit nulls.
type ScrapeData struct {
	Source     map[string]any   `json:"source"`
	Warnings   []map[string]any `json:"warnings"`
	Screenshot map[string]any   `json:"screenshot"`
	Markdown   *string          `json:"markdown"`
	RawHTML    *string          `json:"raw_html"`
	Images     []map[string]any `json:"images"`
	// RequestID is the extraction id (a UUID), distinct from the top-level
	// envelope request id ([ScrapeResponse.RequestID]).
	RequestID string `json:"request_id"`
	// HTML is the raw HTML, or cleaned HTML when Clean was set (or for PDFs).
	HTML *string `json:"html"`
	// ContentType identifies HTML, Markdown or PDF content.
	ContentType string `json:"content_type"`
	// Cleaned is true when the cleaner pass actually ran.
	Cleaned bool `json:"cleaned"`
	// Links is populated only when ExtractLinks was set.
	Links []LinkInfo `json:"links"`
	// Metadata is HTML-only; null for PDFs.
	Metadata *PageMetadata `json:"metadata"`
	// StructuredData is optional (json_ld, microdata, pagination).
	StructuredData *StructuredData `json:"structured_data"`
	// LatencyMs is the total fetch time in milliseconds.
	LatencyMs *int `json:"latency_ms"`
}

// ScrapeResponse is the result of [Client.Scrape]. It preserves the envelope:
// the support-facing RequestID (req_...) plus credit accounting, alongside the
// typed Data (whose own RequestID is the extraction UUID).
type ScrapeResponse struct {
	Data             ScrapeData
	CreditsUsed      int
	CreditsRemaining int
	RequestID        string
}

// Scrape fetches a page as HTML, Markdown, links, images or a screenshot.
func (c *Client) Scrape(ctx context.Context, req *ScrapeRequest) (*ScrapeResponse, error) {
	if req == nil {
		return nil, errors.New("webscrape: nil ScrapeRequest")
	}
	if err := validateSource(req.WebsiteURL, req.HTML, req.Markdown); err != nil {
		return nil, err
	}
	var data ScrapeData
	meta, err := c.call(ctx, http.MethodPost, "/scrape", req, &data)
	if err != nil {
		return nil, err
	}
	return &ScrapeResponse{
		Data:             data,
		CreditsUsed:      meta.creditsUsed,
		CreditsRemaining: meta.creditsRemaining,
		RequestID:        meta.requestID,
	}, nil
}

func validateSource(url, html, markdown string) error {
	if html != "" && markdown != "" {
		return errors.New("webscrape: supply only one of html and markdown")
	}
	if url == "" && html == "" && markdown == "" {
		return errors.New("webscrape: supply website_url, html or markdown")
	}
	if len(html) > 2097152 || len(markdown) > 2097152 {
		return errors.New("webscrape: supplied content exceeds 2 MiB")
	}
	return nil
}
