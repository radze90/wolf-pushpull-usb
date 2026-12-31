"""Betriebszustände und Wartungshinweise."""

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.const import EntityCategory

from .entity import WolfEntity, add_measurements

PROBLEM = BinarySensorDeviceClass.PROBLEM
MAIN = (
    BinarySensorEntityDescription(key="filter_due", device_class=PROBLEM),
    BinarySensorEntityDescription(key="fault", device_class=PROBLEM),
)
TWIN = (
    BinarySensorEntityDescription(key="error", device_class=PROBLEM),
    BinarySensorEntityDescription(key="exhaust", icon="mdi:fan"),
    BinarySensorEntityDescription(key="lost", device_class=PROBLEM),
)


def diagnostic(key, problem=False):
    return BinarySensorEntityDescription(
        key=key, entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        device_class=PROBLEM if problem else None,
    )


MAIN += tuple(diagnostic(key) for key in (
    "modbus", "automatic_0", "automatic_1", "external_input",
    "off_active", "master_off",
))
EXTENSION = (diagnostic("extension_off"),)


async def async_setup_entry(hass, entry, async_add_entities):
    main = MAIN
    if entry.runtime_data.inventory.active.get("twins"):
        main += (diagnostic("twin_shutdown", True),)
    add_measurements(entry, async_add_entities, WolfBinarySensor, main, TWIN, EXTENSION)


class WolfBinarySensor(WolfEntity, BinarySensorEntity):
    def __init__(self, coordinator, description, slot=None):
        super().__init__(coordinator, description.key, slot)
        self.entity_description = description

    @property
    def is_on(self):
        value = self.reading.get(self.key)
        return bool(value) if value is not None else None
