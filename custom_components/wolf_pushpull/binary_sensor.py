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
    BinarySensorEntityDescription(key="boost", icon="mdi:fan-plus"),
    BinarySensorEntityDescription(key="night", icon="mdi:weather-night"),
    BinarySensorEntityDescription(key="filter_due", device_class=PROBLEM),
    BinarySensorEntityDescription(key="fault", device_class=PROBLEM),
    BinarySensorEntityDescription(
        key="modbus",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
)
TWIN = (
    BinarySensorEntityDescription(key="error", device_class=PROBLEM),
    BinarySensorEntityDescription(key="exhaust", icon="mdi:fan"),
    BinarySensorEntityDescription(key="lost", device_class=PROBLEM),
)


def diagnostic(key, problem=False):
    return BinarySensorEntityDescription(
        key=key,
        entity_category=EntityCategory.DIAGNOSTIC,
        device_class=PROBLEM if problem else None,
    )


MAIN += (
    diagnostic("twin_shutdown", True),
    diagnostic("automatic_0"),
    diagnostic("automatic_1"),
    diagnostic("external_input"),
    diagnostic("imbalance"),
    diagnostic("off_active"),
    diagnostic("master_off"),
    diagnostic("reverse"),
    diagnostic("thermal_warning", True),
)
TWIN += (diagnostic("digital_input"),)
EXTENSION = (diagnostic("extension_off"),)


async def async_setup_entry(hass, entry, async_add_entities):
    add_measurements(
        entry, async_add_entities, WolfBinarySensor, MAIN, TWIN, EXTENSION
    )


class WolfBinarySensor(WolfEntity, BinarySensorEntity):
    def __init__(self, coordinator, description, slot=None):
        super().__init__(coordinator, description.key, slot)
        self.entity_description = description

    @property
    def is_on(self):
        value = self.reading.get(self.key)
        return bool(value) if value is not None else None
