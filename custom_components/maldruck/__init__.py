"""MalDruck Home Assistant Integration."""

from __future__ import annotations

from datetime import timedelta
from typing import TYPE_CHECKING

import voluptuous as vol
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import MalDruckApiClient, MalDruckApiClientError
from .const import CONF_API_TOKEN, CONF_URL, DOMAIN, LOGGER, UPDATE_INTERVAL
from .coordinator import MalDruckCoordinator
from .data import MalDruckData

if TYPE_CHECKING:
    from .data import MalDruckConfigEntry

PLATFORMS: list[Platform] = [
    Platform.SENSOR,
    Platform.BUTTON,
    Platform.NUMBER,
]

# Service names
_SVC_PRINT_RANDOM   = "print_random"
_SVC_PRINT_CATEGORY = "print_category"
_SVC_PRINT_PAGE     = "print_page"

# Service schemas
_SVC_PRINT_RANDOM_SCHEMA = vol.Schema({
    vol.Optional("entry_id"): cv.string,
})
_SVC_PRINT_CATEGORY_SCHEMA = vol.Schema({
    vol.Required("category"): cv.string,
    vol.Optional("entry_id"): cv.string,
})
_SVC_PRINT_PAGE_SCHEMA = vol.Schema({
    vol.Required("page_id"): cv.string,
    vol.Optional("entry_id"): cv.string,
})


def _get_client(hass: HomeAssistant, call: ServiceCall) -> MalDruckApiClient:
    """Resolve the API client from a service call.

    If the call provides an entry_id, use that specific entry.
    Otherwise, use the first loaded MalDruck entry.
    """
    entry_id = call.data.get("entry_id")
    entries = hass.config_entries.async_entries(DOMAIN)
    if not entries:
        raise ValueError("No MalDruck integration configured")
    if entry_id:
        matches = [e for e in entries if e.entry_id == entry_id]
        if not matches:
            raise ValueError(f"No MalDruck entry with id {entry_id}")
        entry = matches[0]
    else:
        entry = entries[0]
    return entry.runtime_data.client


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MalDruckConfigEntry,
) -> bool:
    """Set up MalDruck from a config entry."""
    client = MalDruckApiClient(
        url=entry.data[CONF_URL],
        api_token=entry.data[CONF_API_TOKEN],
        session=async_get_clientsession(hass),
    )
    coordinator = MalDruckCoordinator(
        hass=hass,
        logger=LOGGER,
        name=DOMAIN,
        update_interval=timedelta(seconds=UPDATE_INTERVAL),
    )
    entry.runtime_data = MalDruckData(client=client, coordinator=coordinator)

    await coordinator.async_config_entry_first_refresh()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))

    # Register services (idempotent — HA deduplicates by domain)
    if not hass.services.has_service(DOMAIN, _SVC_PRINT_RANDOM):
        async def handle_print_random(call: ServiceCall) -> None:
            c = _get_client(hass, call)
            try:
                await c.async_print_random()
            except MalDruckApiClientError as exc:
                LOGGER.error("print_random failed: %s", exc)

        async def handle_print_category(call: ServiceCall) -> None:
            c = _get_client(hass, call)
            try:
                await c.async_print_random(category=call.data["category"])
            except MalDruckApiClientError as exc:
                LOGGER.error("print_category failed: %s", exc)

        async def handle_print_page(call: ServiceCall) -> None:
            c = _get_client(hass, call)
            try:
                await c.async_print_page(page_id=call.data["page_id"])
            except MalDruckApiClientError as exc:
                LOGGER.error("print_page failed: %s", exc)

        hass.services.async_register(
            DOMAIN, _SVC_PRINT_RANDOM,   handle_print_random,   _SVC_PRINT_RANDOM_SCHEMA
        )
        hass.services.async_register(
            DOMAIN, _SVC_PRINT_CATEGORY, handle_print_category, _SVC_PRINT_CATEGORY_SCHEMA
        )
        hass.services.async_register(
            DOMAIN, _SVC_PRINT_PAGE,     handle_print_page,     _SVC_PRINT_PAGE_SCHEMA
        )

    return True


async def async_unload_entry(
    hass: HomeAssistant,
    entry: MalDruckConfigEntry,
) -> bool:
    """Unload a config entry."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

    # Remove services only when the last entry is removed
    remaining = hass.config_entries.async_entries(DOMAIN)
    if len(remaining) <= 1:  # current entry is still counted during unload
        for svc in (_SVC_PRINT_RANDOM, _SVC_PRINT_CATEGORY, _SVC_PRINT_PAGE):
            hass.services.async_remove(DOMAIN, svc)

    return unloaded


async def async_reload_entry(
    hass: HomeAssistant,
    entry: MalDruckConfigEntry,
) -> None:
    """Reload config entry."""
    await hass.config_entries.async_reload(entry.entry_id)
