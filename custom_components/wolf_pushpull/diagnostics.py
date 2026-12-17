"""Diagnosedaten ohne USB-Pfad, Seriennummer oder Messwerte der Räume."""


async def async_get_config_entry_diagnostics(hass, entry):
    coordinator = entry.runtime_data
    data = coordinator.data
    return {
        "available": coordinator.last_update_success,
        "controller": data.main if data else {},
        "twin_status": [t.get("status") for t in data.twins] if data else [],
    }
