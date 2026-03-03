"""MalDruck API client."""

from __future__ import annotations

import socket
from typing import Any

import aiohttp

from .const import LOGGER


class MalDruckApiClientError(Exception):
    """General API error."""


class MalDruckApiClientCommunicationError(MalDruckApiClientError):
    """Network or timeout error."""


class MalDruckApiClientAuthenticationError(MalDruckApiClientError):
    """Invalid API token."""


class MalDruckApiClient:
    """Async HTTP client for the MalDruck API."""

    def __init__(
        self,
        url: str,
        api_token: str,
        session: aiohttp.ClientSession,
    ) -> None:
        self._base = url.rstrip("/")
        self._token = api_token
        self._session = session

    # ------------------------------------------------------------------
    # Read endpoints
    # ------------------------------------------------------------------

    async def async_get_stats(self) -> dict[str, Any]:
        """GET /api/stats"""
        return await self._get("/api/stats")

    async def async_get_health(self) -> dict[str, Any]:
        """GET /api/health"""
        return await self._get("/api/health")

    async def async_get_categories(self) -> list[str]:
        """GET /api/categories → list of category name strings."""
        data = await self._get("/api/categories")
        # Response is {"categories": ["Tiere", "Pferde", ...]}
        return data.get("categories", [])

    # ------------------------------------------------------------------
    # Print actions
    # ------------------------------------------------------------------

    async def async_print_random(self, category: str | None = None) -> dict[str, Any]:
        """POST /api/print/random[?category=X]"""
        url = f"{self._base}/api/print/random"
        if category:
            url = f"{url}?category={aiohttp.helpers.quote(category, safe='')}"
        return await self._request("POST", url)

    async def async_print_page(self, page_id: str) -> dict[str, Any]:
        """POST /api/print/{page_id}"""
        return await self._request("POST", f"{self._base}/api/print/{page_id}")

    # ------------------------------------------------------------------
    # Write config
    # ------------------------------------------------------------------

    async def async_set_daily_limit(self, limit: int) -> None:
        """PUT /api/config with {"daily_limit": limit}"""
        await self._request("PUT", f"{self._base}/api/config", json={"daily_limit": limit})

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    async def _get(self, path: str) -> dict[str, Any]:
        return await self._request("GET", f"{self._base}{path}")

    async def _request(
        self,
        method: str,
        url: str,
        json: dict | None = None,
    ) -> dict[str, Any]:
        headers = {"X-API-Token": self._token}
        try:
            async with self._session.request(
                method, url, headers=headers, json=json, timeout=aiohttp.ClientTimeout(total=10)
            ) as response:
                if response.status in (401, 403):
                    raise MalDruckApiClientAuthenticationError(
                        f"Invalid API token (HTTP {response.status})"
                    )
                response.raise_for_status()
                return await response.json()
        except MalDruckApiClientError:
            raise
        except TimeoutError as exc:
            raise MalDruckApiClientCommunicationError(f"Timeout: {url}") from exc
        except aiohttp.ClientResponseError as exc:
            raise MalDruckApiClientCommunicationError(
                f"HTTP {exc.status}: {url}"
            ) from exc
        except (aiohttp.ClientError, socket.gaierror) as exc:
            raise MalDruckApiClientCommunicationError(
                f"Connection error: {url} — {exc}"
            ) from exc
