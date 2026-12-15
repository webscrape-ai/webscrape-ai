package webscrape

import (
	"context"
	"encoding/json"
	"net/http"
	"strings"
	"testing"
)

func TestCurrentScrape(t *testing.T) {
	c := newTestClient(t, func(w http.ResponseWriter, r *http.Request) {
		var req map[string]any
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			t.Error(err)
		}
		if _, ok := req["website_url"]; ok || req["html"] != "<p>Hello</p>" || req["format"] != "markdown" {
			t.Errorf("body %v", req)
		}
		mustJSON(t, w, 200, `{"status":"completed","data":{"markdown":"Hello","source":{"cached":false},"warnings":[{"code":"new_code"}]}}`)
	})
	result, err := c.Scrape(context.Background(), &ScrapeRequest{HTML: "<p>Hello</p>", Format: "markdown"})
	if err != nil || *result.Data.Markdown != "Hello" || result.Data.Warnings[0]["code"] != "new_code" {
		t.Fatalf("%v %v", result, err)
	}
	if _, err := c.Scrape(context.Background(), &ScrapeRequest{Markdown: strings.Repeat("é", 1048577)}); err == nil {
		t.Fatal("expected size check")
	}
}

func TestGeneratedBrowse(t *testing.T) {
	c := newTestClient(t, func(w http.ResponseWriter, r *http.Request) {
		if r.Header.Get("X-API-Key") != "wsg_live_testkey" {
			t.Error("missing key")
		}
		switch r.URL.RequestURI() {
		case "/browse/sessions":
			if r.Method != "POST" || r.Header.Get("Idempotency-Key") != "key" {
				t.Error("create request")
			}
			mustJSON(t, w, 201, `{"status":"completed","data":{"session_id":"bs_1"}}`)
		case "/browse/sessions/bs_1/recording?segment=0":
			w.Write([]byte{0, 255, 0})
		default:
			t.Errorf("unexpected path %s", r.URL)
		}
	})
	ctx := context.Background()
	resp, err := c.API.CreateBrowseSession(ctx, String("key"), map[string]any{"record": true})
	if err != nil || resp["status"] != "completed" {
		t.Fatalf("%v %v", resp, err)
	}
	b, err := c.API.FetchBrowseRecording(ctx, "bs_1", nil, Int(0))
	if err != nil || string(b) != "\x00\xff\x00" {
		t.Fatal(b, err)
	}
	if _, err := c.API.GetBrowseSession(ctx, "../profiles"); err == nil {
		t.Fatal("expected invalid ID")
	}
}

func TestNamedDispatchSingleAttempt(t *testing.T) {
	var cap capture
	c := newTestClient(t, func(w http.ResponseWriter, r *http.Request) {
		cap.record(r)
		mustJSON(t, w, 502, `{"status":"error","error":{"code":"service_unavailable"}}`)
	})
	_, err := c.SmartBrowse.RunWithInputs(context.Background(), "abc", map[string]string{"city": "Rome"})
	_, _, _, body, count := cap.snapshot()
	if err == nil || count != 1 || string(body) != `{"inputs":{"city":"Rome"}}` {
		t.Fatal(err, count, string(body))
	}
}
