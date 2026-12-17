"""Erkennung und Bestätigung der RLS-K über die Oberfläche."""

import voluptuous as vol
from homeassistant import config_entries

from .client import read_state
from .const import DOMAIN, NAME


class WolfConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Suche beim Hinzufügen nach einer eindeutig zugeordneten RLS-K."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        if self._async_current_entries():
            return self.async_abort(reason="already_configured")
        try:
            state = await self.hass.async_add_executor_job(
                read_state, None, True
            )
        except PermissionError:
            reason = "permission"
        except OSError:
            reason = "cannot_connect"
        except ValueError:
            reason = "invalid_device"
        else:
            await self.async_set_unique_id(state.serial)
            self._abort_if_unique_id_configured()
            self._detected = state
            return await self.async_step_confirm()
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({}),
            errors={"base": reason},
        )

    async def async_step_confirm(self, user_input=None):
        if user_input is not None:
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=NAME, data={"serial": self._detected.serial}
            )
        return self.async_show_form(
            step_id="confirm",
            data_schema=vol.Schema({}),
            description_placeholders={
                "level": str(self._detected.main.get("level", "–")),
                "count": str(self._detected.main.get("count", "–")),
            },
        )
