import httpx
import pytest

from conftest import make_client, make_async_client, static, ERR_SERVICE_UNAVAILABLE
from webscrape_ai import APIError


def test_saved_content():
    client, capture = make_client(
        static(
            200,
            {
                "status": "completed",
                "data": {
                    "markdown": "Title",
                    "source": {"browser": False},
                    "warnings": [{"code": "new"}],
                },
            },
        )
    )
    response = client.scrape(html="<h1>Title</h1>", formats=["markdown"])
    assert capture.body() == {"html": "<h1>Title</h1>", "formats": ["markdown"]}
    assert response.data.markdown == "Title"
    assert response.data.warnings[0]["code"] == "new"
    with pytest.raises(ValueError):
        client.scrape(html="é" * 1048577)
    with pytest.raises(ValueError):
        client.smartscraper(html="A", markdown="B", user_prompt="title")


def test_named_inputs_single_attempt():
    client, capture = make_client(static(502, ERR_SERVICE_UNAVAILABLE))
    with pytest.raises(APIError):
        client.smartbrowse.run("abc", inputs={"city": "Rome"})
    assert len(capture.requests) == 1
    assert capture.body() == {"inputs": {"city": "Rome"}}


def test_generated_methods():
    client, capture = make_client(
        static(201, {"status": "completed", "data": {"session_id": "bs_1"}})
    )
    assert (
        client.api.create_browse_session("key", {"record": True})["data"]["session_id"]
        == "bs_1"
    )
    assert capture.last.headers["Idempotency-Key"] == "key"
    assert capture.body() == {"record": True}
    client.api.list_smart_browse_runs("abc", limit=2, offset=0)
    assert capture.last.url.query == b"limit=2&offset=0"
    client.api.close_browse_session("bs_1", "respond-async")
    assert capture.last.method == "DELETE"
    assert capture.last.headers["Prefer"] == "respond-async"
    with pytest.raises(ValueError):
        client.api.get_browse_session("../profiles")


async def test_async_binary_and_errors():
    client, capture = make_async_client(
        lambda req: httpx.Response(200, content=b"\x00\xff")
    )
    assert await client.api.fetch_browse_recording("bs_1", segment=0) == b"\x00\xff"
    assert capture.last.url.query == b"segment=0"
    client, capture = make_async_client(static(502, ERR_SERVICE_UNAVAILABLE))
    with pytest.raises(APIError):
        await client.api.get_browse_download("bs_1", "d-1")
    assert len(capture.requests) == 1
