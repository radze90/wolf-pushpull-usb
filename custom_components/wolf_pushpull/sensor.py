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
from .measurements import SLOW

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


def diagnostic(key, unit=None, enabled=True):
    return SensorEntityDescription(
        key=key,
        entity_category=DIAGNOSTIC,
        native_unit_of_measurement=unit,
        entity_registry_enabled_default=enabled,
        suggested_display_precision=1
        if unit in (PERCENTAGE, UnitOfTemperature.CELSIUS)
        else None,
    )


def slow_sensor(key):
    unit = None
    if key.startswith(("interval_", "twin_interval_")):
        unit = UnitOfTime.SECONDS
    elif key == "run_on":
        unit = UnitOfTime.MINUTES
    elif key.startswith("hours_"):
        unit = UnitOfTime.HOURS
    return diagnostic(key, unit, enabled=False)


MAIN += (
    diagnostic("panel_level"),
    diagnostic("mode_target"),
    diagnostic("level_raw", enabled=False),
    diagnostic("off_timer", enabled=False),
    diagnostic("boost_timer"),
    diagnostic("target_1", PERCENTAGE),
    diagnostic("target_2", PERCENTAGE),
    diagnostic("actual_1", PERCENTAGE),
    diagnostic("actual_2", PERCENTAGE),
    diagnostic("night_timer"),
    diagnostic("imbalance_delay", enabled=False),
    diagnostic("imbalance_run_on", enabled=False),
    diagnostic("manual_timer", enabled=False),
    diagnostic("fault_id"),
    diagnostic("fault_sub_id"),
    diagnostic("severity"),
    diagnostic("fault_code"),
    diagnostic("mismatches"),
    diagnostic("last_parameter"),
    diagnostic("last_address"),
    diagnostic("master_state"),
    diagnostic("active_address", enabled=False),
    diagnostic("active_parameter", enabled=False),
    diagnostic("ntc", UnitOfTemperature.CELSIUS),
)
MAIN += tuple(slow_sensor(key) for key in SLOW)
TWIN += (
    diagnostic("raw_humidity", PERCENTAGE, False),
    diagnostic("raw_temperature", UnitOfTemperature.CELSIUS, False),
    diagnostic("error_id"),
    diagnostic("sub_error"),
    diagnostic("delay_left", UnitOfTime.SECONDS),
    diagnostic("run_on_left", UnitOfTime.SECONDS),
    diagnostic("maximum_left", UnitOfTime.SECONDS),
    diagnostic("corrected_humidity", PERCENTAGE, False),
)
EXTENSION = (
    diagnostic("extension_error"),
    diagnostic("extension_sub_error"),
)


async def async_setup_entry(hass, entry, async_add_entities):
    add_measurements(
        entry, async_add_entities, WolfSensor, MAIN, TWIN, EXTENSION
    )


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
