"""Registry-Einträge aus 0.3.1 behalten, ausgelaufene Funktionen stilllegen."""

import re

from homeassistant.helpers import entity_registry as er

from .const import DOMAIN

RETIRED = {
    "switch": {"switch_night", "switch_boost"},
    "number": set("""
        twin_delay twin_humidity_min twin_humidity_max twin_duration
        boost_duration filter_interval night_duration led_brightness
        led_standby led_timeout humidity_min humidity_max co2_min co2_max
        voc_min voc_max
    """.split()),
    "select": {"twin_button", "twin_mode", "twin_sensor"},
    "binary_sensor": {"night", "boost", "imbalance", "reverse", "thermal_warning"},
    "sensor": set("""
        radio bus_address baud supply_delay remaining off_timer boost_timer
        night_timer imbalance_delay imbalance_run_on manual_timer fault_id
        fault_sub_id severity fault_code last_parameter last_address
        master_state active_address active_parameter ntc run_on twin_system
    """.split()) | {f"{key}_{i}" for key in ("interval", "twin_interval")
                   for i in range(1, 6)} | {f"hours_{i}" for i in range(6)},
}
OLD_TWIN = {"raw_humidity", "raw_temperature", "corrected_humidity",
            "digital_input", "delay_left", "run_on_left", "maximum_left"}


def existing(hass, entry):
    prefix = f"{entry.data['serial']}_"
    registry = er.async_get(hass)
    for item in er.async_entries_for_config_entry(registry, entry.entry_id):
        if item.platform == DOMAIN and item.unique_id.startswith(prefix):
            yield item, item.unique_id[len(prefix):]


def initial_inventory(hass, entry):
    if "inventory" in entry.data:
        return entry.data["inventory"]
    saved = {}
    for _, key in existing(hass, entry):
        match = re.fullmatch(r"(pp30|extension)_([123])_.+", key)
        if match:
            name = "twins" if match[1] == "pp30" else "extensions"
            saved[name] = max(saved.get(name, 0), int(match[2]))
    return saved


def reconcile(hass, entry, active):
    registry = er.async_get(hass)
    # Nur von uns stillgelegte Einträge bei Rückkehr wieder aktivieren.
    paused = set(entry.data.get("paused", ()))
    for item, key in existing(hass, entry):
        domain = item.entity_id.split(".")[0]
        token = f"{domain}.{key}"
        obsolete = key in RETIRED.get(domain, ())
        match = re.fullmatch(r"(pp30|extension)_([123])_(.+)", key)
        if match:
            group = "twins" if match[1] == "pp30" else "extensions"
            obsolete |= group == "twins" and match[3] in OLD_TWIN
            obsolete |= int(match[2]) > active.get(group, 3)
        if key in ("twin_mode", "twin_sensor", "twin_shutdown"):
            obsolete |= active.get("twins") == 0
        if re.fullmatch(r"internal_humidity|external_[123]_(humidity|co2|voc)", key):
            obsolete |= "channels" in active and key not in active["channels"]
        if obsolete and item.disabled_by is None:
            registry.async_update_entity(
                item.entity_id, disabled_by=er.RegistryEntryDisabler.INTEGRATION
            )
            paused.add(token)
        elif not obsolete and token in paused:
            if item.disabled_by == er.RegistryEntryDisabler.INTEGRATION:
                registry.async_update_entity(item.entity_id, disabled_by=None)
            paused.remove(token)
    if paused != set(entry.data.get("paused", ())):
        hass.config_entries.async_update_entry(
            entry, data={**entry.data, "paused": sorted(paused)}
        )
