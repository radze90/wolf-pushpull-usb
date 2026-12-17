"""Geräte und Entitäten für Steuerung, Lüfterkanäle und Busplätze."""

from homeassistant.core import callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, NAME
from .measurements import EXTENSION_FIELDS, PP45


class WolfEntity(CoordinatorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, key, slot=None):
        super().__init__(coordinator)
        self.slot = slot
        self.key = key
        self._attr_translation_key = key
        serial = coordinator.serial
        identifier = serial
        model = "FWL-PushPull RLS-K"
        name = NAME
        self.extension = key in EXTENSION_FIELDS
        if slot is not None:
            number = slot + 1
            if self.extension:
                identifier = f"{serial}_extension_{number}"
                self._attr_translation_placeholders = {"slot": str(number)}
            else:
                identifier = f"{serial}_pp30_{number}"
                model = "FWL-PushPull-30"
                name = f"{model} {number}"
        # Die Gerätezuordnung ändert sich, die Entitätskennung bleibt.
        self._attr_unique_id = f"{identifier}_{key}"
        if self.extension:
            identifier = serial
        elif (
            key in PP45 or key == "pp45_setting" or key.startswith("interval_")
        ):
            identifier = f"{serial}_pp45"
            model = "FWL-PushPull-45"
            name = f"{model} PWM 1 / 2"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, identifier)},
            manufacturer="WOLF",
            model=model,
            name=name,
        )
        if identifier == serial:
            self._attr_device_info["serial_number"] = serial
        else:
            self._attr_device_info["via_device"] = (DOMAIN, serial)

    @property
    def reading(self):
        state = self.coordinator.data
        if self.slot is None:
            return state.main
        slots = state.extensions if self.extension else state.twins
        return slots[self.slot] if self.slot < len(slots) else {}

    @property
    def available(self):
        return super().available and self.key in self.reading


@callback
def add_measurements(entry, add_entities, entity_type, main, twin, extension):
    """Ergänze neu konfigurierte Busplätze bei der nächsten Abfrage."""
    coordinator = entry.runtime_data
    added = {"twins": 0, "extensions": 0}
    add_entities([entity_type(coordinator, desc) for desc in main])

    @callback
    def sync_slots():
        for group, descriptions in (
            ("twins", twin),
            ("extensions", extension),
        ):
            count = len(getattr(coordinator.data, group))
            if count <= added[group]:
                continue
            entities = [
                entity_type(coordinator, desc, slot)
                for slot in range(added[group], count)
                for desc in descriptions
            ]
            added[group] = count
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
