"""Diagnose aus abgeschlossenen Abfragen ohne Kennungen und Raumklima."""


async def async_get_config_entry_diagnostics(hass, entry):
    coordinator = entry.runtime_data
    data = coordinator.data
    twins = data.twins if data else ()
    return {
        "available": coordinator.last_update_success,
        "controller": data.main if data else {},
        "extensions": list(data.extensions) if data else [],
        "failed_parameters": data.failures if data else {},
        "history": list(coordinator.history),
        "last_error": (
            type(coordinator.last_exception).__name__
            if coordinator.last_exception
            else None
        ),
        "twin_status": [t.get("status") for t in twins],
        "twins": [
            {
                key: value
                for key, value in twin.items()
                if "humidity" not in key and "temperature" not in key
            }
            for twin in twins
        ],
    }
