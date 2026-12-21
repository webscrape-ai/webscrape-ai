// Command table checks a saved Markdown table. Pass -live to convert the HTML again.
package main

import (
	"context"
	_ "embed"
	"flag"
	"fmt"
	"log"
	"strings"
	"time"

	webscrape "github.com/webscrape-ai/webscrape-ai/sdk/go"
)

// From the blank-cell case at https://webscrape.ai/blog/html-table-to-markdown.
//
//go:embed ledger.html
var ledger string

//go:embed saved.md
var saved string

func main() {
	live := flag.Bool("live", false, "convert the ledger with WEBSCRAPE_API_KEY (one credit on success)")
	flag.Parse()

	markdown := saved
	if *live {
		client, err := webscrape.New(webscrape.WithMaxRetries(0))
		if err != nil {
			log.Fatal(err)
		}
		ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
		resp, err := client.Scrape(ctx, &webscrape.ScrapeRequest{
			HTML:   ledger,
			Format: "markdown",
		})
		cancel()
		if err != nil {
			log.Fatal(err)
		}
		if resp.Data.Markdown == nil {
			log.Fatal("Scrape returned no Markdown")
		}
		markdown = *resp.Data.Markdown
	} else {
		fmt.Println("Saved result. No API request.")
	}

	fmt.Println(markdown)
	if !correctShipment(markdown) {
		log.Fatal("expected an empty In cell and 406 under Out for Riga")
	}
	fmt.Println("OK — Riga shipped 406 units. In is blank.")
}

// This ledger has one table and no escaped pipes. Keep empty cells when splitting.
func correctShipment(markdown string) bool {
	header, found := false, false
	for _, line := range strings.Split(markdown, "\n") {
		cells := strings.Split(strings.Trim(strings.TrimSpace(line), "|"), "|")
		for i := range cells {
			cells[i] = strings.TrimSpace(cells[i])
		}
		switch cells[0] {
		case "Depot":
			header = len(cells) == 3 && cells[1] == "In" && cells[2] == "Out"
		case "Riga":
			if !header || found || len(cells) != 3 || cells[1] != "" || cells[2] != "406" {
				return false
			}
			found = true
		}
	}
	return found
}
