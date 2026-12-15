# Public API methods

Generated from [openapi.yaml](openapi.yaml). Use `client.api` in Python and Node,
`client.API` in Go, and `client.api()` in Rust and Java. Java also provides
an `Async` suffix. Each method makes a single HTTP request. JSON results
include the entire response, including request IDs and credit counters.
File and recording methods return bytes, including when you select a JSON
recording manifest. Decode those bytes as JSON for `format=json`.

Arguments appear in call order. A question mark indicates an optional value.
Use `nil` in Go, `null` in Java or `None` in Rust to skip an optional argument.
Python and Node can omit trailing arguments. Use a JSON object for the body.

| HTTP | Node and Java | Python and Rust | Go | Arguments | Result |
| --- | --- | --- | --- | --- | --- |
| `POST /scrape` | `scrape` | `scrape` | `Scrape` | `body` | JSON |
| `POST /smartscraper` | `smartscraper` | `smartscraper` | `Smartscraper` | `body` | JSON |
| `GET /smartbrowse/recipes` | `listSmartBrowseRecipes` | `list_smart_browse_recipes` | `ListSmartBrowseRecipes` | `limit?`, `offset?` | JSON |
| `GET /smartbrowse/recipes/{id}` | `getSmartBrowseRecipe` | `get_smart_browse_recipe` | `GetSmartBrowseRecipe` | `id` | JSON |
| `GET /smartbrowse/recipes/{id}/runs` | `listSmartBrowseRuns` | `list_smart_browse_runs` | `ListSmartBrowseRuns` | `id`, `limit?`, `offset?` | JSON |
| `POST /smartbrowse/recipes/{id}/run` | `dispatchSmartBrowseRun` | `dispatch_smart_browse_run` | `DispatchSmartBrowseRun` | `id`, `body?` | JSON |
| `GET /smartbrowse/runs/{id}` | `getSmartBrowseRun` | `get_smart_browse_run` | `GetSmartBrowseRun` | `id` | JSON |
| `GET /smartbrowse/usage` | `getSmartBrowseUsage` | `get_smart_browse_usage` | `GetSmartBrowseUsage` |  | JSON |
| `POST /browse/sessions` | `createBrowseSession` | `create_browse_session` | `CreateBrowseSession` | `idempotency_key?`, `body?` | JSON |
| `GET /browse/sessions` | `listBrowseSessions` | `list_browse_sessions` | `ListBrowseSessions` |  | JSON |
| `GET /browse/sessions/{id}` | `getBrowseSession` | `get_browse_session` | `GetBrowseSession` | `id` | JSON |
| `DELETE /browse/sessions/{id}` | `closeBrowseSession` | `close_browse_session` | `CloseBrowseSession` | `id`, `prefer?` | JSON |
| `GET /browse/sessions/{id}/downloads` | `listBrowseDownloads` | `list_browse_downloads` | `ListBrowseDownloads` | `id` | JSON |
| `GET /browse/sessions/{id}/downloads/{download_id}` | `getBrowseDownload` | `get_browse_download` | `GetBrowseDownload` | `id`, `download_id` | Bytes |
| `POST /browse/sessions/{id}/connect` | `connectBrowseSession` | `connect_browse_session` | `ConnectBrowseSession` | `id` | JSON |
| `POST /browse/sessions/{id}/live` | `viewBrowseSession` | `view_browse_session` | `ViewBrowseSession` | `id` | JSON |
| `GET /browse/sessions/{id}/recording` | `fetchBrowseRecording` | `fetch_browse_recording` | `FetchBrowseRecording` | `id`, `format?`, `segment?` | Bytes |
| `GET /browse/usage` | `getBrowseUsage` | `get_browse_usage` | `GetBrowseUsage` |  | JSON |
| `POST /browse/profiles` | `createBrowseProfile` | `create_browse_profile` | `CreateBrowseProfile` | `body` | JSON |
| `GET /browse/profiles` | `listBrowseProfiles` | `list_browse_profiles` | `ListBrowseProfiles` | `limit?`, `offset?` | JSON |
| `GET /browse/profiles/{id}` | `getBrowseProfile` | `get_browse_profile` | `GetBrowseProfile` | `id` | JSON |
| `DELETE /browse/profiles/{id}` | `deleteBrowseProfile` | `delete_browse_profile` | `DeleteBrowseProfile` | `id` | JSON |
| `POST /browse/profiles/{id}/rollback` | `rollbackBrowseProfile` | `rollback_browse_profile` | `RollbackBrowseProfile` | `id`, `body` | JSON |

## Credit rates

| Product | Charge |
| --- | --- |
| Scrape | 1 standard or 5 with browser features per successful request |
| SmartScraper | 5 standard or 10 with browser features per successful request |
| SmartBrowse | 4 per retained listing page or distinct profile with data |
| Browse | 0.4 per minute with a one-minute minimum, plus 2,600 per GB beyond your allowance |

See [billing details](https://webscrape.ai/docs/concepts/credits) before starting a run or session.
