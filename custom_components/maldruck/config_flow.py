"""Config flow for MalDruck."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers import selector
from homeassistant.helpers.aiohttp_client import async_create_clientsession

from .api import (
    MalDruckApiClient,
    MalDruckApiClientAuthenticationError,
    MalDruckApiClientCommunicationError,
    MalDruckApiClientError,
)
from .const import CONF_API_TOKEN, CONF_URL, DOMAIN, LOGGER

STEP_USER_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_URL): selector.TextSelector(
            selector.TextSelectorConfig(type=selector.TextSelectorType.URL)
        ),
        vol.Required(CONF_API_TOKEN): selector.TextSelector(
            selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
        ),
    }
)


class MalDruckConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for MalDruck."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            url = user_input[CONF_URL].rstrip("/")
            token = user_input[CONF_API_TOKEN]

            try:
                client = MalDruckApiClient(
                    url=url,
                    api_token=token,
                    session=async_create_clientsession(self.hass),
                )
                await client.async_get_health()
            except MalDruckApiClientAuthenticationError:
                LOGGER.warning("MalDruck: authentication failed for %s", url)
                errors["base"] = "invalid_auth"
            except MalDruckApiClientCommunicationError:
                LOGGER.error("MalDruck: cannot connect to %s", url)
                errors["base"] = "cannot_connect"
            except MalDruckApiClientError:
                LOGGER.exception("MalDruck: unexpected error")
                errors["base"] = "unknown"
            else:
                await self.async_set_unique_id(url)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=url,
                    data={CONF_URL: url, CONF_API_TOKEN: token},
                )

        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(
                STEP_USER_SCHEMA, user_input or {}
            ),
            errors=errors,
        )
