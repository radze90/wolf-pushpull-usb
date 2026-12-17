"""Gemeinsame Abfrage und Serialisierung aller USB-Zugriffe."""

import asyncio
import logging
from collections import deque
from datetime import datetime, timedelta, timezone
from time import monotonic

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import (
    DataUpdateCoordinator,
    UpdateFailed,
)

from .client import Reading, read_state, write_control, write_level
from .const import DOMAIN
from .controls import MODES, SETTINGS
from .measurements import SLOW

_LOGGER = logging.getLogger(__name__)


HISTORY_KEYS = (
    "twin_mode",
    "mode",
    "panel_level",
    "direction",
    "automatic_0",
    "automatic_1",
    "mode_target",
    "target",
    "level_raw",
    "boost",
    "night",
    "remaining",
    "off_timer",
    "boost_timer",
    "actual_1",
    "actual_2",
    "filter_days",
    "filter_due",
    "night_timer",
    "fault",
    "bus_errors",
    "timeouts",
)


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
        self.history = deque(maxlen=12)
        self._last = 1
        self._settings_until = 0

    async def _async_update_data(self):
        async with self._usb_lock:
            verify = not self.last_update_success or self.data is None
            settings = None
            if not verify and monotonic() < self._settings_until:
                settings = {
                    key: self.data.main[key]
                    for key in (*SETTINGS, *SLOW)
                    if key in self.data.main
                }
            started = monotonic()
            _LOGGER.debug(
                "PP2x poll verify=%s settings=%s", verify, settings is None
            )
            try:
                state = await self.hass.async_add_executor_job(
                    read_state,
                    self.serial,
                    verify,
                    settings,
                )
            except (OSError, ValueError) as err:
                _LOGGER.debug(
                    "PP2x poll failed after %.3f s (%s, errno=%s)",
                    monotonic() - started,
                    type(err).__name__,
                    getattr(err, "errno", None),
                )
                raise UpdateFailed(str(err)) from err
            elapsed = round(monotonic() - started, 3)
            _LOGGER.debug(
                "PP2x poll completed in %.3f s, failures=%s",
                elapsed,
                list(state.failures),
            )
            if settings is None:
                complete = (SETTINGS.keys() | SLOW.keys()) <= state.main.keys()
                self._settings_until = monotonic() + (300 if complete else 30)
            previous = self.data.failures if self.data else {}
            if state.failures and state.failures != previous:
                _LOGGER.warning("PP2x partial read: %s", state.failures)
            elif previous and not state.failures:
                _LOGGER.info("PP2x read recovered")
            if (
                state.main.get("level")
                and state.main.get("night") == 0
                and state.main.get("boost") == 0
            ):
                self._last = state.main["level"]
            sample = {
                k: state.main[k] for k in HISTORY_KEYS if k in state.main
            }
            self.history.append(
                {
                    "utc": datetime.now(timezone.utc).isoformat(),
                    "duration_s": elapsed,
                    "failed": list(state.failures),
                    "twins": [
                        {
                            key: twin[key]
                            for key in ("status", "exhaust", "pwm_1", "pwm_2")
                            if key in twin
                        }
                        for twin in state.twins
                    ],
                    **sample,
                }
            )
            return state

    async def async_change_level(self, target):
        await self._async_write(write_level, target)

    async def async_control(self, key, value):
        await self._async_write(write_control, key, value)

    async def _async_write(self, operation, *args):
        failure = None
        async with self._usb_lock:
            if not self.last_update_success:
                raise HomeAssistantError(
                    translation_domain=DOMAIN, translation_key="offline"
                )
            _LOGGER.debug("PP2x request %s %s", operation.__name__, args)
            if operation is write_control:
                if args[0] not in MODES:
                    self._settings_until = 0
            else:
                args = (*args, self._last)
            try:
                result = await self.hass.async_add_executor_job(
                    operation, self.serial, *args
                )
                if operation is write_level:
                    self._last = result
            except (ValueError, OSError) as err:
                _LOGGER.debug("PP2x request failed: %s", err)
                failure = err
            else:
                _LOGGER.debug("PP2x request confirmed: %s", operation.__name__)
        # Auch eine verlorene Quittung kann eine wirksame Änderung bedeuten.
        await self.async_refresh()
        if failure is not None:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="write_failed",
                translation_placeholders={"reason": str(failure)},
            ) from failure
