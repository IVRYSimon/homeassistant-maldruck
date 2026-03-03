"""Number platform for MalDruck — daily print limit."""

from __future__ import annotations

from typing import TYPE_CHECKING

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import MalDruckEntity

if TYPE_CHECKING:
    from .coordinator import MalDruckCoordinator
    from .data import MalDruckConfigEntry


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MalDruckConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    async_add_entities([MalDruckDailyLimitNumber(entry.runtime_data.coordinator)])


class MalDruckDailyLimitNumber(MalDruckEntity, NumberEntity):
    """Adjustable daily print limit."""

    _attr_translation_key = "daily_limit"
    _attr_icon = "mdi:counter"
    _attr_native_min_value = 0
    _attr_native_max_value = 100
    _attr_native_step = 1
    _attr_mode = NumberMode.BOX

    def __init__(self, coordinator: MalDruckCoordinator) -> None:
        super().__init__(coordinator, "daily_limit")

    @property
    def native_value(self) -> float | None:
        limit = (self.coordinator.data or {}).get("stats", {}).get("daily_limit")
        return float(limit) if limit is not None else None

    async def async_set_native_value(self, value: float) -> None:
        client = self.coordinator.config_entry.runtime_data.client
        await client.async_set_daily_limit(int(value))
        await self.coordinator.async_request_refresh()
