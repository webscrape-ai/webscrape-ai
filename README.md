# webscrape.ai SDKs

Turn a URL or saved HTML into Markdown, extract fields as JSON or automate a
browser with the [webscrape.ai API](https://webscrape.ai/docs).

| Language | Package | Examples and setup |
| --- | --- | --- |
| Go | [github.com/webscrape-ai/webscrape-ai/sdk/go](https://pkg.go.dev/github.com/webscrape-ai/webscrape-ai/sdk/go) | [Go](sdk/go/) |
| Python | [webscrape-ai](https://pypi.org/project/webscrape-ai/) | [Python](sdk/python/) |
| Node.js / TypeScript | [webscrape-ai](https://www.npmjs.com/package/webscrape-ai) | [Node.js](sdk/node/) |
| Rust | [webscrape-ai](https://crates.io/crates/webscrape-ai) | [Rust](sdk/rust/) |
| Java | `ai.webscrape:webscrape-sdk` | [Java](sdk/java/) |

## Turn a page into JSON

Describe the data you want and give it a schema. This example extracts book titles
and prices in pounds from the first catalog page of
[Books to Scrape](https://books.toscrape.com), a public practice site.

Install the SDK with `python -m pip install webscrape-ai` (Python 3.10+) and set
`WEBSCRAPE_API_KEY` to a [dashboard key](https://webscrape.ai/app/api-keys).

```python
import json

from webscrape_ai import Client

schema = {
    "type": "object",
    "properties": {
        "books": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "price": {"type": "number"},
                },
                "required": ["title", "price"],
            },
        }
    },
    "required": ["books"],
}

with Client() as client:
    response = client.smartscraper(
        website_url="https://books.toscrape.com",
        user_prompt="Extract every book with its title and price in pounds.",
        output_schema=schema,
    )

print(json.dumps({"books": response.data.result["books"][:3]}, indent=2))
```

The snippet prints the first three books:

```json
{
  "books": [
    {
      "title": "A Light in the Attic",
      "price": 51.77
    },
    {
      "title": "Tipping the Velvet",
      "price": 53.74
    },
    {
      "title": "Soumission",
      "price": 50.1
    }
  ]
}
```

This [SmartScraper](https://webscrape.ai/docs/features/smartscraper) request costs
[five credits on success](https://webscrape.ai/docs/concepts/credits).

### Get the page as Markdown

To read the whole page, use [Scrape](https://webscrape.ai/docs/features/scrape).
It costs one credit on success.

```python
from webscrape_ai import Client

with Client() as client:
    response = client.scrape(website_url="https://books.toscrape.com", format="markdown")

print(response.data.markdown)
```

## Choose a method

Each SDK reads `WEBSCRAPE_API_KEY` from the environment.
Use typed helpers to fetch or extract a page, dispatch and poll a SmartBrowse run,
or check usage. The [generated methods](sdk/API.md) cover every operation in the
[OpenAPI contract](sdk/openapi.yaml), including recipe discovery, Browse sessions,
persistent profiles, downloads, live view and recordings. They return full JSON
objects or bytes and make one attempt. A method on main may be newer than your package.

```python
from webscrape_ai import Client

with Client() as client:
    recipes = client.api.list_smart_browse_recipes(limit=10)
    for recipe in recipes["data"]["items"]:
        print(recipe["id"], recipe["name"])
```

## Updating an integration

- Use `format: "markdown"` and read `data.markdown`. With `clean: true`, `data.html` contains cleaned HTML.
- Remove the retired `parse_mode` and `experimental` arguments when upgrading from 0.1.0.
- Use `html` or `markdown` for saved content. On URL requests, browser controls and screenshots use the browser rate.
- In this source revision, Scrape, SmartScraper, SmartBrowse dispatch and Browse writes make one attempt. Only typed SmartBrowse reads can retry. If you use an older package, set its retry count to zero to prevent automatic extraction retries.
- Store Browse connection URLs and screenshot URLs as secrets. Check [rates](https://webscrape.ai/docs/concepts/credits) before starting a session.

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

## Develop

Use Python 3.10+, Go 1.22+, Node 18+ with pnpm 10, Rust stable and JDK 11+ with Maven.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r sdk/codegen/requirements.txt
make -C sdk generate
make -C sdk check-generated
make -C sdk all
```

After updating the public spec, regenerate the methods and review changes to typed
helpers and examples. CI checks the generated files, compares typed field names with schemas
and runs each language suite. Add support for new parameter or content types in
[codegen](sdk/codegen/) before regenerating. The generator runs only during development.
To prepare a release, run `bash scripts/release-pr.sh X.Y.Z` from a clean checkout.
Review the [release process](RELEASING.md) before merging. A release PR triggers publication
after checks pass. Ordinary SDK and OpenAPI updates leave package versions unchanged.

[MIT license](LICENSE)
