"""Gemeinsame Abfrage und Serialisierung aller USB-Zugriffe."""

import asyncio
import logging
from datetime import timedelta

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import (
    DataUpdateCoordinator,
    UpdateFailed,
)

from .client import Reading, read_state, write_level
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


class WolfCoordinator(DataUpdateCoordinator[Reading]):
    def __init__(self, hass, entry):
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            config_entry=entry,
            update_interval=timedelta(seconds=15),
            always_update=False,
        )
        self.serial = entry.data["serial"]
        self._usb_lock = asyncio.Lock()
        self._last = 1

    async def _async_update_data(self):
        async with self._usb_lock:
            try:
                state = await self.hass.async_add_executor_job(
                    read_state,
                    self.serial,
                    not self.last_update_success or self.data is None,
                )
            except (OSError, ValueError) as err:
                raise UpdateFailed(str(err)) from err
            if state.main["level"]:
                self._last = state.main["level"]
            return state

    async def async_change_level(self, target):
        async with self._usb_lock:
            if not self.last_update_success:
                raise HomeAssistantError(
                    translation_domain=DOMAIN, translation_key="offline"
                )
            try:
                self._last = await self.hass.async_add_executor_job(
                    write_level, self.serial, target, self._last
                )
            except (ValueError, OSError) as err:
                raise HomeAssistantError(
                    translation_domain=DOMAIN,
                    translation_key="write_failed",
                    translation_placeholders={"reason": str(err)},
                ) from err
        await self.async_refresh()
