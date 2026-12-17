"""Geräte und Entitäten anhand der Seriennummer und des PP30-Platzes."""

from homeassistant.core import callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, NAME


class WolfEntity(CoordinatorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, key, slot=None):
        super().__init__(coordinator)
        self.slot = slot
        self.key = key
        self._attr_translation_key = key
        serial = coordinator.serial
        identifier = serial if slot is None else f"{serial}_pp30_{slot + 1}"
        self._attr_unique_id = f"{identifier}_{key}"
        if slot is None:
            self._attr_device_info = DeviceInfo(
                identifiers={(DOMAIN, serial)},
                manufacturer="WOLF",
                model="FWL-PushPull RLS-K",
                name=NAME,
                serial_number=serial,
            )
        else:
            self._attr_device_info = DeviceInfo(
                identifiers={(DOMAIN, identifier)},
                manufacturer="WOLF",
                model="FWL-PushPull-30",
                name=f"PushPull-30 {slot + 1}",
                via_device=(DOMAIN, serial),
            )

    @property
    def reading(self):
        state = self.coordinator.data
        if self.slot is None:
            return state.main
        if self.slot >= len(state.twins):
            return {}
        return state.twins[self.slot]

    @property
    def available(self):
        return super().available and self.key in self.reading


@callback
def add_measurements(entry, add_entities, entity_type, main, twin):
    """Ergänze weitere konfigurierte TwinUnits auch im laufenden Betrieb."""
    coordinator = entry.runtime_data
    added = 0
    add_entities([entity_type(coordinator, desc) for desc in main])

    @callback
    def sync_slots():
        nonlocal added
        count = len(coordinator.data.twins)
        if count <= added:
            return
        entities = [
            entity_type(coordinator, desc, slot)
            for slot in range(added, count)
            for desc in twin
        ]
        added = count
        add_entities(entities)

    sync_slots()
    entry.async_on_unload(coordinator.async_add_listener(sync_slots))


class WolfSetting(WolfEntity):
    """Konfigurationswerte gelten für die gesamte RLS-K."""

    @property
    def available(self):
        if not super().available:
            return False
        if self.key.startswith("twin_"):
            return (
                bool(self.reading.get("count"))
                and self.reading.get("modbus") == 0
            )
        if self.key.startswith(("humidity_", "co2_", "voc_")):
            return bool(self.reading.get("sensor_setup"))
        return True
