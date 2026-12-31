"""Die RLS-K steuert fünf gemeinsame Lüftungsstufen."""

from math import ceil

from homeassistant.components.fan import FanEntity, FanEntityFeature

from .entity import WolfEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([WolfFan(entry.runtime_data)])


class WolfFan(WolfEntity, FanEntity):
    @property
    def speed_count(self):
        return 5

    @property
    def supported_features(self):
        if self.coordinator.reason():
            return FanEntityFeature(0)
        features = FanEntityFeature.SET_SPEED | FanEntityFeature.TURN_ON
        if self.coordinator.access == "power" and self.reading.get("off_allowed") == 1:
            features |= FanEntityFeature.TURN_OFF
        return features

    @property
    def extra_state_attributes(self):
        return {"blocked": self.coordinator.reason()}

    def __init__(self, coordinator):
        super().__init__(coordinator, "level")
        self._attr_translation_key = "ventilation"
        self._attr_unique_id = f"{coordinator.serial}_ventilation"

    @property
    def percentage(self):
        level = self.reading.get("level")
        return None if level is None else level * 20

    @property
    def is_on(self):
        return None if self.percentage is None else self.percentage > 0

    async def async_set_percentage(self, percentage):
        if not 0 <= percentage <= 100:
            raise ValueError("0–100 %")
        await self.coordinator.async_change_level(ceil(percentage / 20))

    async def async_turn_on(self, percentage=None, preset_mode=None, **kwargs):
        if percentage is None:
            await self.coordinator.async_change_level(None)
        else:
            await self.async_set_percentage(percentage)

    async def async_turn_off(self, **kwargs):
        await self.coordinator.async_change_level(0)
