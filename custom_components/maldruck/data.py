"""Type aliases for the MalDruck integration."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry

    from .api import MalDruckApiClient
    from .coordinator import MalDruckCoordinator

type MalDruckConfigEntry = ConfigEntry[MalDruckData]


@dataclass
class MalDruckData:
    """Runtime data stored on the config entry."""

    client: MalDruckApiClient
    coordinator: MalDruckCoordinator
