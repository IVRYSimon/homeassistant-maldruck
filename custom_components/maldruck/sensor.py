"""Sensor platform for MalDruck."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from homeassistant.components.sensor import SensorEntity, SensorEntityDescription
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import MalDruckEntity

if TYPE_CHECKING:
    from .coordinator import MalDruckCoordinator
    from .data import MalDruckConfigEntry


@dataclass(frozen=True, kw_only=True)
class MalDruckSensorDescription(SensorEntityDescription):
    """Describes a MalDruck sensor."""
    value_path: tuple[str, ...]  # path into coordinator.data, e.g. ("stats", "prints_today")


SENSOR_DESCRIPTIONS: tuple[MalDruckSensorDescription, ...] = (
    MalDruckSensorDescription(
        key="prints_today",
        translation_key="prints_today",
        icon="mdi:printer",
        native_unit_of_measurement="prints",
        value_path=("stats", "prints_today"),
    ),
    MalDruckSensorDescription(
        key="total_pages",
        translation_key="total_pages",
        icon="mdi:file-document-multiple",
        value_path=("stats", "total_pages"),
    ),
    MalDruckSensorDescription(
        key="total_prints",
        translation_key="total_prints",
        icon="mdi:counter",
        value_path=("stats", "total_prints"),
    ),
    MalDruckSensorDescription(
        key="last_printed",
        translation_key="last_printed",
        icon="mdi:image",
        value_path=("stats", "last_print"),
    ),
    MalDruckSensorDescription(
        key="printer_status",
        translation_key="printer_status",
        icon="mdi:printer-check",
        value_path=("health", "status"),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MalDruckConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    async_add_entities(
        MalDruckSensor(entry.runtime_data.coordinator, desc)
        for desc in SENSOR_DESCRIPTIONS
    )


class MalDruckSensor(MalDruckEntity, SensorEntity):
    entity_description: MalDruckSensorDescription

    def __init__(
        self,
        coordinator: MalDruckCoordinator,
        description: MalDruckSensorDescription,
    ) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> Any:
        data = self.coordinator.data
        value: Any = data
        for key in self.entity_description.value_path:
            if not isinstance(value, dict):
                return None
            value = value.get(key)
        # last_print is a dict {"page_name": ..., "timestamp": ...} — return the name
        if isinstance(value, dict):
            return value.get("page_name")
        return value
