"""Button platform for MalDruck.

Creates:
  - One "Print Random" button (always present)
  - One "Print Random: <Category>" button per category (dynamic, from coordinator data)
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from homeassistant.components.button import ButtonEntity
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
    coordinator = entry.runtime_data.coordinator
    categories: list[str] = (coordinator.data or {}).get("stats", {}).get("categories", [])

    entities: list[ButtonEntity] = [MalDruckPrintRandomButton(coordinator)]
    entities += [
        MalDruckPrintCategoryButton(coordinator, category)
        for category in categories
    ]
    async_add_entities(entities)


class MalDruckPrintRandomButton(MalDruckEntity, ButtonEntity):
    """Button that prints a random coloring page."""

    _attr_translation_key = "print_random"
    _attr_icon = "mdi:dice-multiple"

    def __init__(self, coordinator: MalDruckCoordinator) -> None:
        super().__init__(coordinator, "print_random")

    async def async_press(self) -> None:
        client = self.coordinator.config_entry.runtime_data.client
        await client.async_print_random()
        await self.coordinator.async_request_refresh()


class MalDruckPrintCategoryButton(MalDruckEntity, ButtonEntity):
    """Button that prints a random page from a specific category."""

    _attr_icon = "mdi:printer"

    def __init__(self, coordinator: MalDruckCoordinator, category: str) -> None:
        slug = category.lower().replace(" ", "_")
        super().__init__(coordinator, f"print_random_{slug}")
        self._category = category
        self._attr_name = f"Print Random: {category}"

    async def async_press(self) -> None:
        client = self.coordinator.config_entry.runtime_data.client
        await client.async_print_random(category=self._category)
        await self.coordinator.async_request_refresh()
