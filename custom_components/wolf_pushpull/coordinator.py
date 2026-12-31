"""Serialisierter USB-Zugriff, bestätigte Ausstattung und Prüfverlauf."""

import asyncio
import logging
import time
from collections import deque
from copy import deepcopy
from datetime import timedelta
from threading import Event

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import (
    DataUpdateCoordinator,
    UpdateFailed,
)

from .api.levels import Unconfirmed
from .api.plant import Reading, blocked, evaluate
from .client import read_state, write_level
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


class Inventory:
    """Erweitere sofort. Verkleinere erst nach zwei gültigen Leserunden."""

    def __init__(self, saved):
        self.active = dict(saved)
        self.pending = {}

    def update(self, observed):
        before = self.active.copy()
        for key, value in observed.items():
            current = self.active.get(key)
            if value is None or value == current:
                self.pending.pop(key, None)
                continue
            removing = current is not None and (
                bool(set(current) - set(value))
                if key == "channels" else value < current
            )
            if removing and self.pending.get(key) != value:
                self.pending[key] = value
                continue
            self.active[key] = value
            self.pending.pop(key, None)
        return before != self.active


class WolfCoordinator(DataUpdateCoordinator[Reading]):
    def __init__(self, hass, entry, saved):
        super().__init__(
            hass, _LOGGER, name=DOMAIN, config_entry=entry,
            update_interval=timedelta(seconds=15),
        )
        self.entry = entry
        self.serial = entry.data["serial"]
        self.inventory = Inventory(saved)
        self._usb_lock = asyncio.Lock()
        self._busy = False
        self._last = self._saved_level()
        self.access = entry.options.get("access", "read")
        self._verify = True
        cache = hass.data.setdefault(DOMAIN, {})
        self.history = cache.setdefault((entry.entry_id, self.serial), deque(maxlen=1200))
        self.recording = False
        for row in reversed(self.history):
            if row.get("note") in ("baseline", "finish"):
                self.recording = row["note"] == "baseline"
                break
        self._details = False

    def _saved_level(self):
        saved = self.entry.data.get("resume", {})
        if saved.get("serial") == self.serial and saved.get("level") in range(1, 6):
            return saved["level"]
        return None

    def _mapping(self):
        return {**self.entry.options.get("channels", {}),
                "_setup": self.entry.options.get("setup")}

    async def _job(self, operation, *args):
        # Bei Abbruch des HA-Tasks hält der Executor das Gerät bis zum close.
        job = asyncio.ensure_future(self.hass.async_add_executor_job(operation, *args))
        try:
            return await asyncio.shield(job)
        except asyncio.CancelledError:
            if operation is write_level:
                args[-1].set()
                self._verify = True
            await asyncio.gather(job, return_exceptions=True)
            raise

    async def _async_update_data(self):
        async with self._usb_lock:
            previous = None if self._verify else self.data.frame
            try:
                state = await self._job(
                    read_state, self.serial, self._verify, previous,
                    self._mapping(),
                    self._details, self.recording,
                )
            except (OSError, ValueError) as err:
                self._verify = True
                self._last = self._saved_level()
                self.inventory.pending.clear()
                self.history.append({"started": time.time(),
                                     "error": type(err).__name__})
                raise UpdateFailed(str(err)) from err
            self._verify = False
            details = self._details
            self._details = False
            if blocked(state.main) is None and state.main["level"]:
                self._last = state.main["level"]
                if self.entry.data.get("resume"):
                    self.hass.config_entries.async_update_entry(
                        self.entry, data={**self.entry.data, "resume": {}}
                    )
            record = state.frame.export()
            record["operation"] = state.main["operation"]
            if not self.recording and not details:
                record["scope"] = "status"
                if self.history and self.history[-1].get("scope") == "status":
                    self.history.pop()
            self.history.append(record)
            _LOGGER.debug("PP2x %s", record)
            if self.inventory.update(state.capabilities):
                self.hass.config_entries.async_update_entry(
                    self.entry, data={**self.entry.data,
                                      "inventory": self.inventory.active.copy()}
                )
                if self.data is not None:
                    self.hass.config_entries.async_schedule_reload(
                        self.entry.entry_id
                    )
            return state

    def reason(self, target=None):
        if self.access not in ("levels", "power"):
            return "Nur Lesen in den Integrationsoptionen freigegeben"
        if target == 0 and self.access != "power":
            return "Dauerhaftes Aus nicht freigegeben"
        if target == 0 and self.data.main.get("off_allowed") != 1:
            return "Aus nicht freigegeben (152)"
        return blocked(self.data.main)

    async def async_change_level(self, target):
        if self._busy:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="pending"
            )
        self._busy = True
        try:
            await self._change_level(target, time.monotonic() + 15)
        finally:
            self._busy = False

    async def _change_level(self, target, deadline):
        failure = None
        async with self._usb_lock:
            if not self.last_update_success or self._verify:
                raise HomeAssistantError(
                    translation_domain=DOMAIN, translation_key="offline"
                )
            reason = self.reason(target)
            if (not reason and target is None and not self._last
                    and self.data.main.get("level") == 0):
                reason = "Bitte ausdrücklich Stufe 1–5 wählen"
            if reason:
                raise HomeAssistantError(
                    translation_domain=DOMAIN, translation_key="not_sent",
                    translation_placeholders={"reason": reason},
                )
            try:
                remembered, feedback, sent = await self._job(
                    write_level, self.serial, target, self._last, deadline, Event()
                )
            except (ValueError, OSError) as err:
                failure = err
                self._verify = True
            else:
                self._last = remembered
                resume = self.entry.data.get("resume", {})
                if sent:
                    resume = ({"serial": self.serial, "level": remembered}
                              if target == 0 and remembered else {})
                    if self.recording:
                        self.history.append({
                            "started": time.time(),
                            "note": f"HA confirmed 206={feedback.get(206)}",
                        })
                if self.entry.data.get("resume", {}) != resume:
                    self.hass.config_entries.async_update_entry(
                        self.entry, data={**self.entry.data, "resume": resume}
                    )
                frame = deepcopy(self.data.frame)
                for key, stamp in feedback.times.items():
                    frame.put(key, feedback.values.get(key), stamp,
                              feedback.failed.get(key))
                state = evaluate(frame, time.time(), self._mapping())
                state.serial = self.serial
                self.async_set_updated_data(state)
                return
        if isinstance(failure, (Unconfirmed, OSError)):
            await self.async_refresh()
        raise HomeAssistantError(
            translation_domain=DOMAIN,
            translation_key="write_failed" if isinstance(failure, Unconfirmed)
            else "not_sent",
            translation_placeholders={"reason": str(failure)},
        ) from failure

    async def async_details(self):
        self._details = True
        await self.async_refresh()
