"""Betrieb, Verbindungsübersicht und Messwerte bestätigter Quellen."""

from homeassistant.components.sensor import (
    SensorDeviceClass, SensorEntity, SensorEntityDescription, SensorStateClass,
)
from homeassistant.const import (
    PERCENTAGE, EntityCategory, UnitOfTemperature, UnitOfTime,
)

from .entity import WolfEntity, add_measurements

STATES = ("off", "level_1", "level_2", "level_3", "level_4", "level_5",
          "intensive", "disconnected", "button", "exhaust", "sensor", "night")
OPERATIONS = (*STATES[:6], "automatic", "shutdown", "night", "boost", "unclear")
DIAGNOSTIC = EntityCategory.DIAGNOSTIC


def diagnostic(key, unit=None):
    return SensorEntityDescription(
        key=key, entity_category=DIAGNOSTIC, native_unit_of_measurement=unit,
        entity_registry_enabled_default=False,
    )


def enum(key, options, category=None):
    return SensorEntityDescription(
        key=key, device_class=SensorDeviceClass.ENUM, options=list(options),
        entity_category=category,
    )


def climate(key):
    kind = key.split("_")[-1]
    unit, device = {
        "humidity": (PERCENTAGE, SensorDeviceClass.HUMIDITY),
        "temperature": (UnitOfTemperature.CELSIUS, SensorDeviceClass.TEMPERATURE),
        "co2": ("ppm", SensorDeviceClass.CO2),
        "voc": ("ppm", None),
    }[kind]
    return SensorEntityDescription(
        key=key, native_unit_of_measurement=unit, device_class=device,
        suggested_display_precision=1 if kind in ("humidity", "temperature") else 0,
        state_class=SensorStateClass.MEASUREMENT,
    )


MAIN = (
    enum("operation", OPERATIONS),
    SensorEntityDescription(
        key="remaining_minutes", device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
    ),
    enum("overview", ("internal_master", "unconfirmed"), DIAGNOSTIC),
    SensorEntityDescription(
        key="filter_days", device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.DAYS, entity_category=DIAGNOSTIC,
    ),
    *(diagnostic(key) for key in (
        "level", "mode", "target", "direction", "count", "pp45_setting",
        "bus_errors", "timeouts", "mismatches", "panel_level", "mode_target",
        "level_raw", "off_allowed", "input_function", "extension",
        "sensor_setup", "internal_enabled", "sensor_count",
        "bus_address_internal", "bus_master",
    )),
    *(diagnostic(key, PERCENTAGE) for key in (
        "actual_1", "actual_2", "target_1", "target_2"
    )),
    diagnostic("hours", UnitOfTime.HOURS),
    diagnostic("night_duration", UnitOfTime.MINUTES),
    diagnostic("boost_duration", UnitOfTime.MINUTES),
)
TWIN = (
    enum("status", STATES), climate("humidity"), climate("temperature"),
    diagnostic("pwm_1", PERCENTAGE), diagnostic("pwm_2", PERCENTAGE),
    diagnostic("error_id"), diagnostic("sub_error"),
)
EXTENSION = (diagnostic("extension_error"), diagnostic("extension_sub_error"))


async def async_setup_entry(hass, entry, async_add_entities):
    active = entry.runtime_data.inventory.active
    main = list(MAIN)
    if active.get("twins"):
        main.extend((
            enum("twin_mode", ("automatic", "system"), DIAGNOSTIC),
            enum("twin_sensor", ("exhaust", "intensive"), DIAGNOSTIC),
        ))
    main.extend(climate(key) for key in active.get("channels", ()))
    add_measurements(entry, async_add_entities, WolfSensor, main, TWIN, EXTENSION)


class WolfSensor(WolfEntity, SensorEntity):
    def __init__(self, coordinator, description, slot=None):
        super().__init__(coordinator, description.key, slot)
        self.entity_description = description

    @property
    def native_value(self):
        value = self.reading.get(self.key)
        if self.key in ("status", "twin_mode", "twin_sensor") and value is not None:
            return self.entity_description.options[value]
        return value

    @property
    def extra_state_attributes(self):
        if self.key == "overview":
            return self.coordinator.data.overview
        if self.key == "operation":
            return {"blocked": self.coordinator.reason(), **{k: self.reading.get(k) for k in (
                "mode", "level", "target", "night_duration", "boost_duration"
            )}}
        return None
