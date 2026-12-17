"""Gemeinsame PP30-Einstellungen am RLS-K."""

from homeassistant.components.select import SelectEntity
from homeassistant.const import EntityCategory

from .controls import CHOICES
from .entity import WolfSetting


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(
        [WolfSelect(entry.runtime_data, key) for key in CHOICES]
    )


class WolfSelect(WolfSetting, SelectEntity):
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator, key):
        super().__init__(coordinator, key)
        self._attr_options = list(CHOICES[key][1])

    @property
    def current_option(self):
        index = self.reading.get(self.key)
        return self.options[index] if index is not None else None

    async def async_select_option(self, option):
        await self.coordinator.async_control(
            self.key, self.options.index(option)
        )
