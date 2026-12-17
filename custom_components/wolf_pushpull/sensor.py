"""Messwerte der Raumluftsteuerung und der angeschlossenen TwinUnits."""

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    PERCENTAGE,
    EntityCategory,
    UnitOfTemperature,
    UnitOfTime,
)

from .api.groups import PP45_COUNTS
from .controls import READ_ONLY
from .entity import WolfEntity, add_measurements

DIAGNOSTIC = EntityCategory.DIAGNOSTIC
MEASUREMENT = SensorStateClass.MEASUREMENT
STATES = (
    "off",
    "level_1",
    "level_2",
    "level_3",
    "level_4",
    "level_5",
    "intensive",
    "disconnected",
    "button",
    "exhaust",
    "sensor",
    "night",
)
MAIN = (
    SensorEntityDescription(key="level", icon="mdi:fan"),
    SensorEntityDescription(key="mode", icon="mdi:fan-auto"),
    SensorEntityDescription(
        key="direction",
        icon="mdi:swap-horizontal",
        entity_category=DIAGNOSTIC,
    ),
    SensorEntityDescription(
        key="target",
        icon="mdi:fan",
        entity_category=DIAGNOSTIC,
    ),
    SensorEntityDescription(
        key="remaining",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        suggested_display_precision=1,
        entity_category=DIAGNOSTIC,
    ),
    SensorEntityDescription(
        key="filter_days",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.DAYS,
    ),
    SensorEntityDescription(
        key="hours",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.HOURS,
        entity_category=DIAGNOSTIC,
    ),
    SensorEntityDescription(key="bus_errors", entity_category=DIAGNOSTIC),
    SensorEntityDescription(key="timeouts", entity_category=DIAGNOSTIC),
    SensorEntityDescription(key="count", entity_category=DIAGNOSTIC),
)
MAIN += tuple(
    SensorEntityDescription(
        key=key,
        entity_category=DIAGNOSTIC,
        entity_registry_enabled_default=False,
    )
    for key in READ_ONLY
)
TWIN = (
    SensorEntityDescription(
        key="humidity",
        device_class=SensorDeviceClass.HUMIDITY,
        native_unit_of_measurement=PERCENTAGE,
        suggested_display_precision=1,
        state_class=MEASUREMENT,
    ),
    SensorEntityDescription(
        key="temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        suggested_display_precision=1,
        state_class=MEASUREMENT,
    ),
    SensorEntityDescription(
        key="status",
        device_class=SensorDeviceClass.ENUM,
        options=list(STATES),
    ),
    SensorEntityDescription(
        key="pwm_1",
        native_unit_of_measurement=PERCENTAGE,
        entity_category=DIAGNOSTIC,
    ),
    SensorEntityDescription(
        key="pwm_2",
        native_unit_of_measurement=PERCENTAGE,
        entity_category=DIAGNOSTIC,
    ),
)


async def async_setup_entry(hass, entry, async_add_entities):
    add_measurements(entry, async_add_entities, WolfSensor, MAIN, TWIN)


class WolfSensor(WolfEntity, SensorEntity):
    def __init__(self, coordinator, description, slot=None):
        super().__init__(coordinator, description.key, slot)
        self.entity_description = description

    @property
    def native_value(self):
        value = self.reading.get(self.key)
        if self.key == "baud":
            return {0: 9600, 1: 19200}.get(value)
        if self.key == "pp45_setting":
            return PP45_COUNTS[value] if value is not None else None
        if self.key == "status" and value is not None:
            return STATES[value] if value < len(STATES) else None
        return value
