"""In der RLS-K gespeicherte Dauer in Minuten."""

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.const import UnitOfTime
from homeassistant.exceptions import HomeAssistantError

from .api.levels import TIMERS
from .api.plant import slot, valid
from .api.settings import CONFIG
from .const import DOMAIN
from .entity import WolfEntity


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = entry.runtime_data
    async_add_entities([TimerDuration(coordinator, kind)
                        for kind in TIMERS if coordinator.enabled(kind)])


class TimerDuration(WolfEntity, NumberEntity):
    _attr_native_unit_of_measurement = UnitOfTime.MINUTES
    _attr_mode = NumberMode.BOX

    def __init__(self, coordinator, kind):
        super().__init__(coordinator, kind + "_minutes")
        self.kind = kind
        self.pid = TIMERS[kind][1]
        (self._attr_native_min_value, self._attr_native_max_value,
         self._attr_native_step) = CONFIG[slot(self.pid)][2]

    @property
    def available(self):
        return super().available and not self.coordinator.timer_reason(self.kind, "duration")

    @property
    def native_value(self):
        return self.reading.get(self.kind + "_duration")

    async def async_set_native_value(self, value):
        if not valid(self.pid, value):
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="not_sent",
                translation_placeholders={"reason": "Ungültige Dauer in Minuten"},
            )
        await self.coordinator.async_timer(self.kind, "duration", int(value))
