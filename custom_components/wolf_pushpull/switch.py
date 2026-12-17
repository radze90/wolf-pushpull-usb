"""Zeitlich begrenzte Sonderfunktionen der RLS-K."""

from homeassistant.components.switch import SwitchEntity

from .controls import MODES
from .entity import WolfEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([WolfMode(entry.runtime_data, key) for key in MODES])


class WolfMode(WolfEntity, SwitchEntity):
    def __init__(self, coordinator, key):
        super().__init__(coordinator, key)
        self._attr_icon = (
            "mdi:weather-night" if key == "night" else "mdi:fan-plus"
        )
        self._attr_unique_id = f"{coordinator.serial}_switch_{key}"

    @property
    def is_on(self):
        value = self.reading.get(self.key)
        return None if value is None else bool(value)

    async def async_turn_on(self, **kwargs):
        await self.coordinator.async_control(self.key, 1)

    async def async_turn_off(self, **kwargs):
        await self.coordinator.async_control(self.key, 0)
