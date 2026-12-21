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

## Convert an HTML table to Markdown

Riga shipped 406 units. The empty **In** cell keeps that number under **Out**.

| Depot | In | Out |
| --- | ---: | ---: |
| Oslo | 134 | 227 |
| Riga | | 406 |

[Check the saved result in Go](sdk/go/README.md#check-a-table-without-an-api-key) or try the Python comparison below. Neither requires an API key.

<details>
<summary>Compare two saved conversions in Python</summary>

[Download the sample tables](https://webscrape.ai/research/table-conversion.zip)
and run this Python 3 example in the folder containing the ZIP. It reads the
same ledger before and after the [table fix](https://webscrape.ai/blog/html-table-to-markdown).

```python
from zipfile import ZipFile

with ZipFile("table-conversion.zip") as tables:
    for version in ("before", "after"):
        page = tables.read(f"{version}/02-blank.md").decode("utf-8")
        row = next(line for line in page.splitlines() if line.startswith("| Riga |"))
        print(version, row)
```

```text
before | Riga | 406 |  |
after | Riga |  | 406 |
```

The first conversion lost the blank cell and put the shipment under **In**.

</details>

### Run a live request

Install the SDK with `python -m pip install webscrape-ai` (Python 3.10+).
Set `WEBSCRAPE_API_KEY` to a [dashboard key](https://webscrape.ai/app/api-keys).
This [Scrape](https://webscrape.ai/docs/features/scrape) request costs
[one credit on success](https://webscrape.ai/docs/concepts/credits).

```python
from webscrape_ai import Client

html = """<table>
<tr><th>Depot</th><th>In</th><th>Out</th></tr>
<tr><td>Oslo</td><td>134</td><td>227</td></tr>
<tr><td>Riga</td><td></td><td>406</td></tr>
</table>"""

with Client(max_retries=0) as client:
    response = client.scrape(html=html, format="markdown")
    print(response.data.markdown)
```

Look for `| Riga |  | 406 |` in the output. To convert a web page, replace
`html=html` with `website_url="https://example.com"`.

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
- SmartBrowse dispatch makes one attempt. After a lost response, check run history before dispatching again. The polling helpers still retry transient errors.
- Store Browse connection URLs and screenshot URLs as secrets. Check [rates](https://webscrape.ai/docs/concepts/credits) before starting a session.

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
