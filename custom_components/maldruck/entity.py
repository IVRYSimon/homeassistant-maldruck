"""Base entity class for MalDruck."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import ATTRIBUTION, DOMAIN
from .coordinator import MalDruckCoordinator


class MalDruckEntity(CoordinatorEntity[MalDruckCoordinator]):
    """Base class for all MalDruck entities."""

    _attr_attribution = ATTRIBUTION
    _attr_has_entity_name = True

    def __init__(self, coordinator: MalDruckCoordinator, unique_suffix: str) -> None:
        super().__init__(coordinator)
        entry = coordinator.config_entry
        self._attr_unique_id = f"{entry.entry_id}_{unique_suffix}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="MalDruck",
            manufacturer="MalDruck",
            model="Ausmalbilder-Drucker",
            configuration_url=entry.data.get("url"),
        )
