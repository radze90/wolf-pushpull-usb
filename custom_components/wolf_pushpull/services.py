"""Ein Prüfaufruf in HA nutzt ausschließlich die reguläre Leserunde."""

import time

import voluptuous as vol
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import SupportsResponse
from homeassistant.exceptions import HomeAssistantError

from .api.history import summary, utc
from .api.plant import VERSION, blocked
from .const import DOMAIN

MARKERS = (
    "status", "baseline", "night_start", "boost_start", "natural_end",
    "restart", "cancel", "wall_off", "wall_on", "finish", "details",
)


def register_checks(hass):
    async def check(call):
        entries = [
            entry for entry in hass.config_entries.async_entries(DOMAIN)
            if entry.state == ConfigEntryState.LOADED
        ]
        if len(entries) != 1:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="offline"
            )
        coordinator = entries[0].runtime_data
        marker = call.data.get("marker", "status")
        if marker in ("baseline", "finish"):
            coordinator.recording = marker == "baseline"
        if marker not in ("status", "details"):
            coordinator.history.append({"started": time.time(), "note": marker})
        if marker == "details":
            await coordinator.async_details()
        else:
            await coordinator.async_refresh()
        result = {
            "available": coordinator.last_update_success,
            "history": summary(coordinator.history),
        }
        if not coordinator.last_update_success:
            return {**result, "blocked": "offline"}
        state = coordinator.data
        frame = state.frame
        main = state.main
        return {
            **result,
            "utc": utc(frame.started),
            "last_confirmed_command": coordinator.last_command,
            "version": list(VERSION),
            "duration_s": frame.duration,
            "failed": frame.failed,
            "equipment": state.overview,
            "operation": main["operation"],
            "level": main.get("level"),
            "level_raw": main.get("level_raw"),
            "remaining_minutes": main.get("remaining_minutes"),
            "target": main.get("target"),
            "blocked": coordinator.reason(),
            "device_block": blocked(main),
            "access": coordinator.access,
            "timer_controls": {kind: coordinator.enabled(kind)
                               for kind in ("night", "boost")},
            "recording": coordinator.recording,
            "missing": frame.export()["missing"],
            "off_allowed": main.get("off_allowed"),
            "filter_due": main.get("filter_due"),
            "fault": main.get("fault"),
            "automatic": [frame.get(204, i) for i in range(2)],
            "observations": {str(pid): frame.get(pid) for pid in (
                138, 152, 201, 252, 259, 264, 280, 283, 284, 289, 400, 1200,
                200, 205, 208, 209, 253, 260, 153, 401, 800, 801, 802,
            )},
        }

    hass.services.async_register(
        DOMAIN, "check", check,
        schema=vol.Schema({vol.Optional("marker", default="status"): vol.In(MARKERS)}),
        supports_response=SupportsResponse.ONLY,
    )
