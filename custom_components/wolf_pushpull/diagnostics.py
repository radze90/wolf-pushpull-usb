"""Bereinigter Export ohne Seriennummer, Räume und Klimawerte."""

import time

from .api.history import summary
from .api.plant import VERSION


async def async_get_config_entry_diagnostics(hass, entry):
    coordinator = entry.runtime_data
    data = coordinator.data
    frame = data.frame
    now = time.time()
    online = coordinator.last_update_success

    def quality(key):
        if not online:
            return "stale"
        if key in frame.skipped:
            return "not_applicable"
        return frame.failed.get(key, "valid")

    return {
        "available": online,
        "historical": not online,
        "last_confirmed_command": coordinator.last_command,
        "version": VERSION,
        "equipment": data.overview,
        "inventory": coordinator.inventory.active,
        "blocked": coordinator.reason() if online else "offline",
        "age_s": {k: round(now - t, 3) for k, t in frame.times.items()},
        "latest": frame.export(),
        "quality": {k: quality(k) for k in frame.times},
        "summary": summary(coordinator.history),
        "history": list(coordinator.history),
    }
