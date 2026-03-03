"""DataUpdateCoordinator for MalDruck."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import asyncio

from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import (
    MalDruckApiClientAuthenticationError,
    MalDruckApiClientError,
)
from .const import LOGGER

if TYPE_CHECKING:
    from .data import MalDruckConfigEntry


class MalDruckCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinator that polls /api/stats and /api/health in parallel."""

    config_entry: MalDruckConfigEntry

    async def _async_update_data(self) -> dict[str, Any]:
        client = self.config_entry.runtime_data.client
        try:
            stats, health = await asyncio.gather(
                client.async_get_stats(),
                client.async_get_health(),
            )
            return {"stats": stats, "health": health}
        except MalDruckApiClientAuthenticationError as exc:
            raise ConfigEntryAuthFailed(exc) from exc
        except MalDruckApiClientError as exc:
            raise UpdateFailed(exc) from exc
