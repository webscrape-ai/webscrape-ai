"""Asynchronous client for the webscrape.ai API."""

from __future__ import annotations

import asyncio
import time
from typing import Any, Literal, Mapping, Optional, Sequence

import httpx

from .api import AsyncApi, _id
from ._constants import (
    DEFAULT_BASE_URL,
    DEFAULT_MAX_RETRIES,
    DEFAULT_TIMEOUT,
    RETRYABLE_STATUS,
)
from ._core import (
    _BaseClient,
    build_page_body,
    retry_after_seconds,
)
from .errors import RunFailedError, WaitTimeoutError
from .models import (
    RunStatus,
    ScrapeResponse,
    SmartBrowseRunDispatch,
    SmartBrowseRunResponse,
    SmartBrowseUsageResponse,
    SmartScraperResponse,
)

PageComplexity = Literal["low", "high"]
DetailLevel = Literal["low", "medium", "high"]


class AsyncClient(_BaseClient):
    """Asynchronous webscrape.ai client.

    Usable as an async context manager::

        async with AsyncClient(api_key="wsg_live_...") as client:
            resp = await client.scrape(website_url="https://example.com", clean=True)
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        *,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        http_client: Optional[httpx.AsyncClient] = None,
    ) -> None:
        super().__init__(
            api_key, base_url=base_url, timeout=timeout, max_retries=max_retries
        )
        if http_client is not None:
            self._http = http_client
            self._owns_http = False
        else:
            self._http = httpx.AsyncClient(timeout=timeout)
            self._owns_http = True
        self.api = AsyncApi(self)
        self.smartbrowse = AsyncSmartBrowse(self)

    # --- lifecycle ---------------------------------------------------------

    async def __aenter__(self) -> "AsyncClient":
        return self

    async def __aexit__(self, *exc: object) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        if self._owns_http:
            await self._http.aclose()

    # --- transport ---------------------------------------------------------

    async def _send(
        self,
        method: str,
        path: str,
        body: Optional[dict],
        *,
        single: bool = False,
        binary: bool = False,
        extra: dict[str, str] | None = None,
    ) -> Any:
        url = self._url(path)
        headers = self._request_headers()
        if extra:
            headers.update(extra)
        if binary:
            headers["Accept"] = "*/*"
        retries = self._max_retries if method == "GET" and not single else 0
        attempt = 0
        while True:
            try:
                response = await self._http.request(
                    method, url, headers=headers, json=body, follow_redirects=False
                )
            except httpx.HTTPError as exc:
                if self._is_connect_failure(exc) and attempt < retries:
                    await asyncio.sleep(self._backoff(attempt))
                    attempt += 1
                    continue
                raise self._wrap_transport(exc) from exc

            if response.status_code in RETRYABLE_STATUS and attempt < retries:
                await asyncio.sleep(
                    self._backoff(attempt, retry_after_seconds(response.headers))
                )
                attempt += 1
                continue

            if binary and response.is_success:
                return response.content
            return self._parse_envelope(response)

    # --- endpoints ---------------------------------------------------------

    async def scrape(
        self,
        *,
        website_url: Optional[str] = None,
        html: Optional[str] = None,
        markdown: Optional[str] = None,
        wait_for: Optional[Mapping[str, Any]] = None,
        actions: Optional[Sequence[dict[str, Any]]] = None,
        scroll: Optional[Mapping[str, Any]] = None,
        screenshot: bool | dict[str, Any] | None = None,
        format: Literal["html", "markdown"] | None = None,
        formats: Optional[Sequence[str]] = None,
        clean: Optional[bool] = None,
        tag_truncate: Optional[bool] = None,
        extract_links: Optional[bool] = None,
        include_tags: Optional[Sequence[str]] = None,
        exclude_tags: Optional[Sequence[str]] = None,
        headers: Optional[Mapping[str, str]] = None,
        max_age: Optional[int] = None,
        stealth: Optional[bool] = None,
    ) -> ScrapeResponse:
        """Fetch a page as HTML, Markdown, links, images or a screenshot."""
        body = build_page_body(
            website_url=website_url,
            html=html,
            markdown=markdown,
            wait_for=wait_for,
            actions=actions,
            scroll=scroll,
            screenshot=screenshot,
            format=format,
            formats=formats,
            clean=clean,
            tag_truncate=tag_truncate,
            extract_links=extract_links,
            include_tags=include_tags,
            exclude_tags=exclude_tags,
            headers=headers,
            max_age=max_age,
            stealth=stealth,
        )
        return ScrapeResponse.from_envelope(await self._send("POST", "/scrape", body))

    async def smartscraper(
        self,
        *,
        website_url: Optional[str] = None,
        html: Optional[str] = None,
        markdown: Optional[str] = None,
        wait_for: Optional[Mapping[str, Any]] = None,
        actions: Optional[Sequence[dict[str, Any]]] = None,
        scroll: Optional[Mapping[str, Any]] = None,
        screenshot: bool | dict[str, Any] | None = None,
        user_prompt: str,
        output_schema: Optional[Mapping[str, Any]] = None,
        page_complexity: Optional[PageComplexity] = None,
        detail_level: Optional[DetailLevel] = None,
        plain_text: Optional[bool] = None,
        include_tags: Optional[Sequence[str]] = None,
        exclude_tags: Optional[Sequence[str]] = None,
        reduce_content: Optional[bool] = None,
        headers: Optional[Mapping[str, str]] = None,
        max_age: Optional[int] = None,
        stealth: Optional[bool] = None,
    ) -> SmartScraperResponse:
        """LLM structured extraction → JSON."""
        body = build_page_body(
            website_url=website_url,
            html=html,
            markdown=markdown,
            wait_for=wait_for,
            actions=actions,
            scroll=scroll,
            screenshot=screenshot,
            user_prompt=user_prompt,
            output_schema=output_schema,
            page_complexity=page_complexity,
            detail_level=detail_level,
            plain_text=plain_text,
            include_tags=include_tags,
            exclude_tags=exclude_tags,
            reduce_content=reduce_content,
            headers=headers,
            max_age=max_age,
            stealth=stealth,
        )
        return SmartScraperResponse.from_envelope(
            await self._send("POST", "/smartscraper", body)
        )


class AsyncSmartBrowse:
    """The ``client.smartbrowse`` namespace (asynchronous)."""

    def __init__(self, client: AsyncClient) -> None:
        self._client = client

    async def run(
        self, recipe_id: str, *, inputs: Mapping[str, str] | None = None
    ) -> SmartBrowseRunDispatch:
        """Dispatch a recipe replay run (async on the server). Billed on completion."""
        env = await self._client._send(
            "POST",
            f"/smartbrowse/recipes/{_id(recipe_id)}/run",
            {"inputs": dict(inputs)} if inputs else None,
            single=True,
        )
        return SmartBrowseRunDispatch.from_envelope(env)

    async def get_run(self, run_id: str) -> SmartBrowseRunResponse:
        """Poll a run. Free."""
        env = await self._client._send("GET", f"/smartbrowse/runs/{_id(run_id)}", None)
        return SmartBrowseRunResponse.from_envelope(env)

    async def usage(self) -> SmartBrowseUsageResponse:
        """Plan caps + rolling-30-day usage. Free."""
        env = await self._client._send("GET", "/smartbrowse/usage", None)
        return SmartBrowseUsageResponse.from_envelope(env)

    async def wait_for_run(
        self,
        run_id: str,
        *,
        poll_interval: float = 2.0,
        timeout: float = 900.0,
    ) -> SmartBrowseRunResponse:
        """Poll until the run is terminal.

        Returns the run on ``completed``; raises :class:`RunFailedError` on
        ``failed`` / ``cancelled`` and :class:`WaitTimeoutError` on deadline.
        The interval grows x1.5 per poll, capped at 10s.
        """
        deadline = time.monotonic() + timeout
        interval = poll_interval
        while True:
            run = await self.get_run(run_id)
            status = run.data.run_status
            if status == RunStatus.COMPLETED:
                return run
            if status in (RunStatus.FAILED, RunStatus.CANCELLED):
                raise RunFailedError(run)
            if time.monotonic() >= deadline:
                raise WaitTimeoutError(run)
            remaining = deadline - time.monotonic()
            await asyncio.sleep(min(interval, max(0.0, remaining)))
            interval = min(interval * 1.5, 10.0)

    async def run_and_wait(
        self,
        recipe_id: str,
        *,
        inputs: Mapping[str, str] | None = None,
        poll_interval: float = 2.0,
        timeout: float = 900.0,
    ) -> SmartBrowseRunResponse:
        """Dispatch a run and await its completion."""
        dispatch = await self.run(recipe_id, inputs=inputs)
        run_id = dispatch.data.run_id
        if not run_id:
            raise WaitTimeoutError(None, "dispatch response contained no run_id")
        return await self.wait_for_run(
            run_id, poll_interval=poll_interval, timeout=timeout
        )
