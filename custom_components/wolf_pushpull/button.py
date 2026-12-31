"""Explizite Einzelbefehle für die Zeitfunktionen."""

from homeassistant.components.button import ButtonEntity

from .api.levels import TIMERS
from .entity import WolfEntity


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = entry.runtime_data
    async_add_entities([
        TimerButton(coordinator, kind, action)
        for kind in TIMERS if coordinator.enabled(kind)
        for action in ("start", "stop")
    ])


class TimerButton(WolfEntity, ButtonEntity):
    def __init__(self, coordinator, kind, action):
        super().__init__(coordinator, f"{kind}_{action}")
        self.kind = kind
        self.action = action

    @property
    def available(self):
        return super().available and not self.coordinator.timer_reason(self.kind, self.action)

    async def async_press(self):
        await self.coordinator.async_timer(self.kind, self.action)
