"""Reads Harfang once a minute for every sensor."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_API_TOKEN, CONF_URL
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import HarfangAuthError, HarfangClient, HarfangError
from .const import DOMAIN, LOGGER, SCAN_INTERVAL

type HarfangConfigEntry = ConfigEntry[HarfangCoordinator]


class HarfangCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Harfang's summary of one person's day."""

    config_entry: HarfangConfigEntry

    def __init__(self, hass: HomeAssistant, entry: HarfangConfigEntry) -> None:
        super().__init__(hass, LOGGER, config_entry=entry, name=DOMAIN, update_interval=SCAN_INTERVAL)
        self.client = HarfangClient(async_get_clientsession(hass), entry.data[CONF_URL], entry.data[CONF_API_TOKEN])

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            return await self.client.async_get_day()
        except HarfangAuthError as err:
            raise ConfigEntryAuthFailed(translation_domain=DOMAIN, translation_key="token_refused") from err
        except HarfangError as err:
            raise UpdateFailed(translation_domain=DOMAIN, translation_key="cannot_read", translation_placeholders={"error": str(err)}) from err
