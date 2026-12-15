// Code generated from openapi.yaml by codegen/generate.py. DO NOT EDIT.
package webscrape

import (
	"context"
	"encoding/json"
	"errors"
	"net/url"
	"regexp"
	"strconv"
)

// API provides one-shot methods returning the complete JSON response or file bytes.
type API struct{ client *Client }

var resourceID = regexp.MustCompile("^[a-zA-Z0-9_-]+$")

// Scrape calls POST /scrape.
func (a *API) Scrape(ctx context.Context, body map[string]any) (map[string]any, error) {
	path := "/scrape"
	var payload []byte
	if body != nil {
		encoded, err := json.Marshal(body)
		if err != nil {
			return nil, err
		}
		payload = encoded
	}
	return a.json(ctx, "POST", path, payload, nil)
}

// Smartscraper calls POST /smartscraper.
func (a *API) Smartscraper(ctx context.Context, body map[string]any) (map[string]any, error) {
	path := "/smartscraper"
	var payload []byte
	if body != nil {
		encoded, err := json.Marshal(body)
		if err != nil {
			return nil, err
		}
		payload = encoded
	}
	return a.json(ctx, "POST", path, payload, nil)
}

// ListSmartBrowseRecipes calls GET /smartbrowse/recipes.
func (a *API) ListSmartBrowseRecipes(ctx context.Context, limit *int, offset *int) (map[string]any, error) {
	path := "/smartbrowse/recipes"
	query := url.Values{}
	if limit != nil {
		query.Set("limit", strconv.Itoa(*limit))
	}
	if offset != nil {
		query.Set("offset", strconv.Itoa(*offset))
	}
	if len(query) > 0 {
		path += "?" + query.Encode()
	}
	return a.json(ctx, "GET", path, nil, nil)
}

// GetSmartBrowseRecipe calls GET /smartbrowse/recipes/{id}.
func (a *API) GetSmartBrowseRecipe(ctx context.Context, id string) (map[string]any, error) {
	if !resourceID.MatchString(id) {
		return nil, errors.New("webscrape: invalid resource ID")
	}
	path := "/smartbrowse/recipes/" + id
	return a.json(ctx, "GET", path, nil, nil)
}

// ListSmartBrowseRuns calls GET /smartbrowse/recipes/{id}/runs.
func (a *API) ListSmartBrowseRuns(ctx context.Context, id string, limit *int, offset *int) (map[string]any, error) {
	if !resourceID.MatchString(id) {
		return nil, errors.New("webscrape: invalid resource ID")
	}
	path := "/smartbrowse/recipes/" + id + "/runs"
	query := url.Values{}
	if limit != nil {
		query.Set("limit", strconv.Itoa(*limit))
	}
	if offset != nil {
		query.Set("offset", strconv.Itoa(*offset))
	}
	if len(query) > 0 {
		path += "?" + query.Encode()
	}
	return a.json(ctx, "GET", path, nil, nil)
}

// DispatchSmartBrowseRun calls POST /smartbrowse/recipes/{id}/run.
func (a *API) DispatchSmartBrowseRun(ctx context.Context, id string, body map[string]any) (map[string]any, error) {
	if !resourceID.MatchString(id) {
		return nil, errors.New("webscrape: invalid resource ID")
	}
	path := "/smartbrowse/recipes/" + id + "/run"
	var payload []byte
	if body != nil {
		encoded, err := json.Marshal(body)
		if err != nil {
			return nil, err
		}
		payload = encoded
	}
	return a.json(ctx, "POST", path, payload, nil)
}

// GetSmartBrowseRun calls GET /smartbrowse/runs/{id}.
func (a *API) GetSmartBrowseRun(ctx context.Context, id string) (map[string]any, error) {
	if !resourceID.MatchString(id) {
		return nil, errors.New("webscrape: invalid resource ID")
	}
	path := "/smartbrowse/runs/" + id
	return a.json(ctx, "GET", path, nil, nil)
}

// GetSmartBrowseUsage calls GET /smartbrowse/usage.
func (a *API) GetSmartBrowseUsage(ctx context.Context) (map[string]any, error) {
	path := "/smartbrowse/usage"
	return a.json(ctx, "GET", path, nil, nil)
}

// CreateBrowseSession calls POST /browse/sessions.
func (a *API) CreateBrowseSession(ctx context.Context, idempotency_key *string, body map[string]any) (map[string]any, error) {
	path := "/browse/sessions"
	var payload []byte
	if body != nil {
		encoded, err := json.Marshal(body)
		if err != nil {
			return nil, err
		}
		payload = encoded
	}
	headers := map[string]string{}
	if idempotency_key != nil {
		headers["Idempotency-Key"] = *idempotency_key
	}
	return a.json(ctx, "POST", path, payload, headers)
}

// ListBrowseSessions calls GET /browse/sessions.
func (a *API) ListBrowseSessions(ctx context.Context) (map[string]any, error) {
	path := "/browse/sessions"
	return a.json(ctx, "GET", path, nil, nil)
}

// GetBrowseSession calls GET /browse/sessions/{id}.
func (a *API) GetBrowseSession(ctx context.Context, id string) (map[string]any, error) {
	if !resourceID.MatchString(id) {
		return nil, errors.New("webscrape: invalid resource ID")
	}
	path := "/browse/sessions/" + id
	return a.json(ctx, "GET", path, nil, nil)
}

// CloseBrowseSession calls DELETE /browse/sessions/{id}.
func (a *API) CloseBrowseSession(ctx context.Context, id string, prefer *string) (map[string]any, error) {
	if !resourceID.MatchString(id) {
		return nil, errors.New("webscrape: invalid resource ID")
	}
	path := "/browse/sessions/" + id
	headers := map[string]string{}
	if prefer != nil {
		headers["Prefer"] = *prefer
	}
	return a.json(ctx, "DELETE", path, nil, headers)
}

// ListBrowseDownloads calls GET /browse/sessions/{id}/downloads.
func (a *API) ListBrowseDownloads(ctx context.Context, id string) (map[string]any, error) {
	if !resourceID.MatchString(id) {
		return nil, errors.New("webscrape: invalid resource ID")
	}
	path := "/browse/sessions/" + id + "/downloads"
	return a.json(ctx, "GET", path, nil, nil)
}

// GetBrowseDownload calls GET /browse/sessions/{id}/downloads/{download_id}.
func (a *API) GetBrowseDownload(ctx context.Context, id string, download_id string) ([]byte, error) {
	if !resourceID.MatchString(id) {
		return nil, errors.New("webscrape: invalid resource ID")
	}
	if !resourceID.MatchString(download_id) {
		return nil, errors.New("webscrape: invalid resource ID")
	}
	path := "/browse/sessions/" + id + "/downloads/" + download_id
	return a.bytes(ctx, "GET", path, nil, map[string]string{"Accept": "*/*"})
}

// ConnectBrowseSession calls POST /browse/sessions/{id}/connect.
func (a *API) ConnectBrowseSession(ctx context.Context, id string) (map[string]any, error) {
	if !resourceID.MatchString(id) {
		return nil, errors.New("webscrape: invalid resource ID")
	}
	path := "/browse/sessions/" + id + "/connect"
	return a.json(ctx, "POST", path, nil, nil)
}

// ViewBrowseSession calls POST /browse/sessions/{id}/live.
func (a *API) ViewBrowseSession(ctx context.Context, id string) (map[string]any, error) {
	if !resourceID.MatchString(id) {
		return nil, errors.New("webscrape: invalid resource ID")
	}
	path := "/browse/sessions/" + id + "/live"
	return a.json(ctx, "POST", path, nil, nil)
}

// FetchBrowseRecording calls GET /browse/sessions/{id}/recording.
func (a *API) FetchBrowseRecording(ctx context.Context, id string, format *string, segment *int) ([]byte, error) {
	if !resourceID.MatchString(id) {
		return nil, errors.New("webscrape: invalid resource ID")
	}
	path := "/browse/sessions/" + id + "/recording"
	query := url.Values{}
	if format != nil {
		query.Set("format", *format)
	}
	if segment != nil {
		query.Set("segment", strconv.Itoa(*segment))
	}
	if len(query) > 0 {
		path += "?" + query.Encode()
	}
	return a.bytes(ctx, "GET", path, nil, map[string]string{"Accept": "*/*"})
}

// GetBrowseUsage calls GET /browse/usage.
func (a *API) GetBrowseUsage(ctx context.Context) (map[string]any, error) {
	path := "/browse/usage"
	return a.json(ctx, "GET", path, nil, nil)
}

// CreateBrowseProfile calls POST /browse/profiles.
func (a *API) CreateBrowseProfile(ctx context.Context, body map[string]any) (map[string]any, error) {
	path := "/browse/profiles"
	var payload []byte
	if body != nil {
		encoded, err := json.Marshal(body)
		if err != nil {
			return nil, err
		}
		payload = encoded
	}
	return a.json(ctx, "POST", path, payload, nil)
}

// ListBrowseProfiles calls GET /browse/profiles.
func (a *API) ListBrowseProfiles(ctx context.Context, limit *int, offset *int) (map[string]any, error) {
	path := "/browse/profiles"
	query := url.Values{}
	if limit != nil {
		query.Set("limit", strconv.Itoa(*limit))
	}
	if offset != nil {
		query.Set("offset", strconv.Itoa(*offset))
	}
	if len(query) > 0 {
		path += "?" + query.Encode()
	}
	return a.json(ctx, "GET", path, nil, nil)
}

// GetBrowseProfile calls GET /browse/profiles/{id}.
func (a *API) GetBrowseProfile(ctx context.Context, id string) (map[string]any, error) {
	if !resourceID.MatchString(id) {
		return nil, errors.New("webscrape: invalid resource ID")
	}
	path := "/browse/profiles/" + id
	return a.json(ctx, "GET", path, nil, nil)
}

// DeleteBrowseProfile calls DELETE /browse/profiles/{id}.
func (a *API) DeleteBrowseProfile(ctx context.Context, id string) (map[string]any, error) {
	if !resourceID.MatchString(id) {
		return nil, errors.New("webscrape: invalid resource ID")
	}
	path := "/browse/profiles/" + id
	return a.json(ctx, "DELETE", path, nil, nil)
}

// RollbackBrowseProfile calls POST /browse/profiles/{id}/rollback.
func (a *API) RollbackBrowseProfile(ctx context.Context, id string, body map[string]any) (map[string]any, error) {
	if !resourceID.MatchString(id) {
		return nil, errors.New("webscrape: invalid resource ID")
	}
	path := "/browse/profiles/" + id + "/rollback"
	var payload []byte
	if body != nil {
		encoded, err := json.Marshal(body)
		if err != nil {
			return nil, err
		}
		payload = encoded
	}
	return a.json(ctx, "POST", path, payload, nil)
}
