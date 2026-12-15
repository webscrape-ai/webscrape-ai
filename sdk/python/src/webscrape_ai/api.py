# Generated from openapi.yaml by codegen/generate.py.
from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any
from urllib.parse import urlencode

if TYPE_CHECKING:
    from .client import Client
    from .async_client import AsyncClient


def _id(value: str) -> str:
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", value):
        raise ValueError("Expected a resource ID")
    return value


def _query(**params: Any) -> str:
    query = urlencode({k: v for k, v in params.items() if v is not None})
    return "?" + query if query else ""


class Api:
    def __init__(self, client: Client) -> None:
        self._client = client

    def scrape(self, body: dict[str, Any]) -> dict[str, Any]:
        """POST /scrape"""
        path = "/scrape"
        return self._client._send(
            "POST", path, body, single=True,
        )

    def smartscraper(self, body: dict[str, Any]) -> dict[str, Any]:
        """POST /smartscraper"""
        path = "/smartscraper"
        return self._client._send(
            "POST", path, body, single=True,
        )

    def list_smart_browse_recipes(self, limit: int | None = None, offset: int | None = None) -> dict[str, Any]:
        """GET /smartbrowse/recipes"""
        path = "/smartbrowse/recipes"
        path += _query(limit=limit, offset=offset)
        return self._client._send(
            "GET", path, None, single=True,
        )

    def get_smart_browse_recipe(self, id: str) -> dict[str, Any]:
        """GET /smartbrowse/recipes/{id}"""
        path = f"/smartbrowse/recipes/{_id(id)}"
        return self._client._send(
            "GET", path, None, single=True,
        )

    def list_smart_browse_runs(self, id: str, limit: int | None = None, offset: int | None = None) -> dict[str, Any]:
        """GET /smartbrowse/recipes/{id}/runs"""
        path = f"/smartbrowse/recipes/{_id(id)}/runs"
        path += _query(limit=limit, offset=offset)
        return self._client._send(
            "GET", path, None, single=True,
        )

    def dispatch_smart_browse_run(self, id: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
        """POST /smartbrowse/recipes/{id}/run"""
        path = f"/smartbrowse/recipes/{_id(id)}/run"
        return self._client._send(
            "POST", path, body, single=True,
        )

    def get_smart_browse_run(self, id: str) -> dict[str, Any]:
        """GET /smartbrowse/runs/{id}"""
        path = f"/smartbrowse/runs/{_id(id)}"
        return self._client._send(
            "GET", path, None, single=True,
        )

    def get_smart_browse_usage(self) -> dict[str, Any]:
        """GET /smartbrowse/usage"""
        path = "/smartbrowse/usage"
        return self._client._send(
            "GET", path, None, single=True,
        )

    def create_browse_session(self, idempotency_key: str | None = None, body: dict[str, Any] | None = None) -> dict[str, Any]:
        """POST /browse/sessions"""
        path = "/browse/sessions"
        return self._client._send(
            "POST", path, body, single=True,
            extra={"Idempotency-Key": idempotency_key} if idempotency_key is not None else None,
        )

    def list_browse_sessions(self) -> dict[str, Any]:
        """GET /browse/sessions"""
        path = "/browse/sessions"
        return self._client._send(
            "GET", path, None, single=True,
        )

    def get_browse_session(self, id: str) -> dict[str, Any]:
        """GET /browse/sessions/{id}"""
        path = f"/browse/sessions/{_id(id)}"
        return self._client._send(
            "GET", path, None, single=True,
        )

    def close_browse_session(self, id: str, prefer: str | None = None) -> dict[str, Any]:
        """DELETE /browse/sessions/{id}"""
        path = f"/browse/sessions/{_id(id)}"
        return self._client._send(
            "DELETE", path, None, single=True,
            extra={"Prefer": prefer} if prefer is not None else None,
        )

    def list_browse_downloads(self, id: str) -> dict[str, Any]:
        """GET /browse/sessions/{id}/downloads"""
        path = f"/browse/sessions/{_id(id)}/downloads"
        return self._client._send(
            "GET", path, None, single=True,
        )

    def get_browse_download(self, id: str, download_id: str) -> bytes:
        """GET /browse/sessions/{id}/downloads/{download_id}"""
        path = f"/browse/sessions/{_id(id)}/downloads/{_id(download_id)}"
        return self._client._send(
            "GET", path, None, single=True, binary=True,
        )

    def connect_browse_session(self, id: str) -> dict[str, Any]:
        """POST /browse/sessions/{id}/connect"""
        path = f"/browse/sessions/{_id(id)}/connect"
        return self._client._send(
            "POST", path, None, single=True,
        )

    def view_browse_session(self, id: str) -> dict[str, Any]:
        """POST /browse/sessions/{id}/live"""
        path = f"/browse/sessions/{_id(id)}/live"
        return self._client._send(
            "POST", path, None, single=True,
        )

    def fetch_browse_recording(self, id: str, format: str | None = None, segment: int | None = None) -> bytes:
        """GET /browse/sessions/{id}/recording"""
        path = f"/browse/sessions/{_id(id)}/recording"
        path += _query(format=format, segment=segment)
        return self._client._send(
            "GET", path, None, single=True, binary=True,
        )

    def get_browse_usage(self) -> dict[str, Any]:
        """GET /browse/usage"""
        path = "/browse/usage"
        return self._client._send(
            "GET", path, None, single=True,
        )

    def create_browse_profile(self, body: dict[str, Any]) -> dict[str, Any]:
        """POST /browse/profiles"""
        path = "/browse/profiles"
        return self._client._send(
            "POST", path, body, single=True,
        )

    def list_browse_profiles(self, limit: int | None = None, offset: int | None = None) -> dict[str, Any]:
        """GET /browse/profiles"""
        path = "/browse/profiles"
        path += _query(limit=limit, offset=offset)
        return self._client._send(
            "GET", path, None, single=True,
        )

    def get_browse_profile(self, id: str) -> dict[str, Any]:
        """GET /browse/profiles/{id}"""
        path = f"/browse/profiles/{_id(id)}"
        return self._client._send(
            "GET", path, None, single=True,
        )

    def delete_browse_profile(self, id: str) -> dict[str, Any]:
        """DELETE /browse/profiles/{id}"""
        path = f"/browse/profiles/{_id(id)}"
        return self._client._send(
            "DELETE", path, None, single=True,
        )

    def rollback_browse_profile(self, id: str, body: dict[str, Any]) -> dict[str, Any]:
        """POST /browse/profiles/{id}/rollback"""
        path = f"/browse/profiles/{_id(id)}/rollback"
        return self._client._send(
            "POST", path, body, single=True,
        )


class AsyncApi:
    def __init__(self, client: AsyncClient) -> None:
        self._client = client

    async def scrape(self, body: dict[str, Any]) -> dict[str, Any]:
        """POST /scrape"""
        path = "/scrape"
        return await self._client._send(
            "POST", path, body, single=True,
        )

    async def smartscraper(self, body: dict[str, Any]) -> dict[str, Any]:
        """POST /smartscraper"""
        path = "/smartscraper"
        return await self._client._send(
            "POST", path, body, single=True,
        )

    async def list_smart_browse_recipes(self, limit: int | None = None, offset: int | None = None) -> dict[str, Any]:
        """GET /smartbrowse/recipes"""
        path = "/smartbrowse/recipes"
        path += _query(limit=limit, offset=offset)
        return await self._client._send(
            "GET", path, None, single=True,
        )

    async def get_smart_browse_recipe(self, id: str) -> dict[str, Any]:
        """GET /smartbrowse/recipes/{id}"""
        path = f"/smartbrowse/recipes/{_id(id)}"
        return await self._client._send(
            "GET", path, None, single=True,
        )

    async def list_smart_browse_runs(self, id: str, limit: int | None = None, offset: int | None = None) -> dict[str, Any]:
        """GET /smartbrowse/recipes/{id}/runs"""
        path = f"/smartbrowse/recipes/{_id(id)}/runs"
        path += _query(limit=limit, offset=offset)
        return await self._client._send(
            "GET", path, None, single=True,
        )

    async def dispatch_smart_browse_run(self, id: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
        """POST /smartbrowse/recipes/{id}/run"""
        path = f"/smartbrowse/recipes/{_id(id)}/run"
        return await self._client._send(
            "POST", path, body, single=True,
        )

    async def get_smart_browse_run(self, id: str) -> dict[str, Any]:
        """GET /smartbrowse/runs/{id}"""
        path = f"/smartbrowse/runs/{_id(id)}"
        return await self._client._send(
            "GET", path, None, single=True,
        )

    async def get_smart_browse_usage(self) -> dict[str, Any]:
        """GET /smartbrowse/usage"""
        path = "/smartbrowse/usage"
        return await self._client._send(
            "GET", path, None, single=True,
        )

    async def create_browse_session(self, idempotency_key: str | None = None, body: dict[str, Any] | None = None) -> dict[str, Any]:
        """POST /browse/sessions"""
        path = "/browse/sessions"
        return await self._client._send(
            "POST", path, body, single=True,
            extra={"Idempotency-Key": idempotency_key} if idempotency_key is not None else None,
        )

    async def list_browse_sessions(self) -> dict[str, Any]:
        """GET /browse/sessions"""
        path = "/browse/sessions"
        return await self._client._send(
            "GET", path, None, single=True,
        )

    async def get_browse_session(self, id: str) -> dict[str, Any]:
        """GET /browse/sessions/{id}"""
        path = f"/browse/sessions/{_id(id)}"
        return await self._client._send(
            "GET", path, None, single=True,
        )

    async def close_browse_session(self, id: str, prefer: str | None = None) -> dict[str, Any]:
        """DELETE /browse/sessions/{id}"""
        path = f"/browse/sessions/{_id(id)}"
        return await self._client._send(
            "DELETE", path, None, single=True,
            extra={"Prefer": prefer} if prefer is not None else None,
        )

    async def list_browse_downloads(self, id: str) -> dict[str, Any]:
        """GET /browse/sessions/{id}/downloads"""
        path = f"/browse/sessions/{_id(id)}/downloads"
        return await self._client._send(
            "GET", path, None, single=True,
        )

    async def get_browse_download(self, id: str, download_id: str) -> bytes:
        """GET /browse/sessions/{id}/downloads/{download_id}"""
        path = f"/browse/sessions/{_id(id)}/downloads/{_id(download_id)}"
        return await self._client._send(
            "GET", path, None, single=True, binary=True,
        )

    async def connect_browse_session(self, id: str) -> dict[str, Any]:
        """POST /browse/sessions/{id}/connect"""
        path = f"/browse/sessions/{_id(id)}/connect"
        return await self._client._send(
            "POST", path, None, single=True,
        )

    async def view_browse_session(self, id: str) -> dict[str, Any]:
        """POST /browse/sessions/{id}/live"""
        path = f"/browse/sessions/{_id(id)}/live"
        return await self._client._send(
            "POST", path, None, single=True,
        )

    async def fetch_browse_recording(self, id: str, format: str | None = None, segment: int | None = None) -> bytes:
        """GET /browse/sessions/{id}/recording"""
        path = f"/browse/sessions/{_id(id)}/recording"
        path += _query(format=format, segment=segment)
        return await self._client._send(
            "GET", path, None, single=True, binary=True,
        )

    async def get_browse_usage(self) -> dict[str, Any]:
        """GET /browse/usage"""
        path = "/browse/usage"
        return await self._client._send(
            "GET", path, None, single=True,
        )

    async def create_browse_profile(self, body: dict[str, Any]) -> dict[str, Any]:
        """POST /browse/profiles"""
        path = "/browse/profiles"
        return await self._client._send(
            "POST", path, body, single=True,
        )

    async def list_browse_profiles(self, limit: int | None = None, offset: int | None = None) -> dict[str, Any]:
        """GET /browse/profiles"""
        path = "/browse/profiles"
        path += _query(limit=limit, offset=offset)
        return await self._client._send(
            "GET", path, None, single=True,
        )

    async def get_browse_profile(self, id: str) -> dict[str, Any]:
        """GET /browse/profiles/{id}"""
        path = f"/browse/profiles/{_id(id)}"
        return await self._client._send(
            "GET", path, None, single=True,
        )

    async def delete_browse_profile(self, id: str) -> dict[str, Any]:
        """DELETE /browse/profiles/{id}"""
        path = f"/browse/profiles/{_id(id)}"
        return await self._client._send(
            "DELETE", path, None, single=True,
        )

    async def rollback_browse_profile(self, id: str, body: dict[str, Any]) -> dict[str, Any]:
        """POST /browse/profiles/{id}/rollback"""
        path = f"/browse/profiles/{_id(id)}/rollback"
        return await self._client._send(
            "POST", path, body, single=True,
        )
