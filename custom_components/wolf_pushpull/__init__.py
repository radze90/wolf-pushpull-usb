"""WOLF PushPull USB für Home Assistant."""

from homeassistant.const import Platform
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from .api.plant import EXTENSION as EXTENSION_FIELDS
from .const import DOMAIN
from .coordinator import WolfCoordinator
from .migration import initial_inventory, reconcile
from .services import register_checks

PLATFORMS = (
    Platform.BINARY_SENSOR,
    Platform.FAN,
    Platform.BUTTON,
    Platform.NUMBER,
    Platform.SENSOR,
)


async def async_setup(hass, config):
    register_checks(hass)
    return True


async def async_setup_entry(hass, entry):
    coordinator = WolfCoordinator(hass, entry, initial_inventory(hass, entry))
    try:
        await coordinator.async_config_entry_first_refresh()
        entry.runtime_data = coordinator
        reconcile(hass, entry, coordinator.inventory.active)
        _merge_extensions(hass, entry, coordinator.serial)
        await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    except BaseException:
        await coordinator.async_close()
        raise
    return True


async def async_unload_entry(hass, entry):
    if await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        await entry.runtime_data.async_close()
        return True
    return False


def _merge_extensions(hass, entry, serial):
    """Übernehme die Diagnoseentitäten aus 0.3.0 inklusive deaktivierter."""
    devices = dr.async_get(hass)
    entities = er.async_get(hass)
    controller = devices.async_get_device(identifiers={(DOMAIN, serial)})
    if controller is None or entry.entry_id not in controller.config_entries:
        return
    for number in range(1, 4):
        identifier = f"{serial}_extension_{number}"
        old = devices.async_get_device(identifiers={(DOMAIN, identifier)})
        if old is None or old.config_entries != {entry.entry_id}:
            continue
        known = {f"{identifier}_{key}" for key in EXTENSION_FIELDS}
        for item in er.async_entries_for_device(
            entities, old.id, include_disabled_entities=True
        ):
            if (
                item.config_entry_id == entry.entry_id
                and item.unique_id in known
            ):
                entities.async_update_entity(
                    item.entity_id, device_id=controller.id
                )
        if not er.async_entries_for_device(
            entities, old.id, include_disabled_entities=True
        ):
            devices.async_remove_device(old.id)
