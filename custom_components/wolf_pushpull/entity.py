"""Stabile Kennungen für die Zentrale, PP30 und logische PWM-Kanäle."""

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .api.plant import EXTENSION
from .const import DOMAIN, NAME

PWM = {"pp45_setting", "direction", "target_1", "target_2",
       "actual_1", "actual_2"}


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
        self.extension = key in EXTENSION
        if slot is not None:
            number = slot + 1
            if self.extension:
                identifier = f"{serial}_extension_{number}"
                self._attr_translation_placeholders = {"slot": str(number)}
            else:
                identifier = f"{serial}_pp30_{number}"
                model = "FWL-PushPull-30"
                name = f"{model} {number}"
        self._attr_unique_id = f"{identifier}_{key}"
        if self.extension:
            identifier = serial
        elif key in PWM:
            identifier = f"{serial}_pp45"
            model = "RLS-K PWM"
            name = "RLS-K · PWM 1 / 2"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, identifier)}, manufacturer="WOLF",
            model=model, name=name,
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
        if not super().available:
            return False
        if self.slot is None:
            return True
        return bool(self.reading) and (
            self.key in ("status", "lost") or not self.reading.get("lost")
        )


def add_measurements(entry, add_entities, entity_type, main, twin, extension):
    coordinator = entry.runtime_data
    active = coordinator.inventory.active
    entities = [entity_type(coordinator, desc) for desc in main]
    for group, descriptions in (("twins", twin), ("extensions", extension)):
        entities.extend(
            entity_type(coordinator, desc, index)
            for index in range(active.get(group, 0))
            for desc in descriptions
        )
    add_entities(entities)
