"""Zeitvorgaben, Anzeige und Schwellenwerte der Raumluftsteuerung."""

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.const import EntityCategory
from homeassistant.exceptions import ServiceValidationError

from .api.settings import CONFIG
from .controls import NUMBERS
from .entity import WolfSetting


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(
        [WolfNumber(entry.runtime_data, key) for key in NUMBERS]
    )


class WolfNumber(WolfSetting, NumberEntity):
    _attr_entity_category = EntityCategory.CONFIG
    _attr_mode = NumberMode.BOX

    def __init__(self, coordinator, key):
        super().__init__(coordinator, key)
        slot, unit = NUMBERS[key]
        low, high, step = CONFIG[slot][2]
        self._attr_native_min_value = low
        self._attr_native_max_value = high
        self._attr_native_step = step
        self._attr_native_unit_of_measurement = unit

    @property
    def native_value(self):
        return self.reading.get(self.key)

    async def async_set_native_value(self, value):
        if not float(value).is_integer():
            raise ServiceValidationError("Integer required")
        await self.coordinator.async_control(self.key, int(value))
