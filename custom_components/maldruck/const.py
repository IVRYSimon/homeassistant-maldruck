"""Constants for the MalDruck integration."""

from logging import Logger, getLogger

LOGGER: Logger = getLogger(__package__)

DOMAIN = "maldruck"
ATTRIBUTION = "Data provided by MalDruck"

CONF_URL = "url"
CONF_API_TOKEN = "api_token"

UPDATE_INTERVAL = 60  # seconds
