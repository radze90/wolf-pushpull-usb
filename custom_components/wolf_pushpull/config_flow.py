"""Erkennung und Bestätigung der RLS-K über die Oberfläche."""

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback

from .client import read_state
from .const import DOMAIN, NAME


class WolfConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Suche beim Hinzufügen nach einer eindeutig zugeordneten RLS-K."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return WolfOptionsFlow()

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


class WolfOptionsFlow(config_entries.OptionsFlowWithReload):
    """Messkanäle nur nach dokumentiertem Abgleich mit der WOLF-Anzeige."""

    async def async_step_init(self, user_input=None):
        current = self.config_entry.options.get("channels", {})
        coordinator = getattr(self.config_entry, "runtime_data", None)
        if coordinator is None or not coordinator.last_update_success:
            return self.async_abort(reason="no_sensors")
        data = coordinator.data.overview
        fields = {}
        if data["internal_rh"] or "internal_humidity" in current:
            fields["internal_humidity"] = ["269", "281"]
        for i in range(1, 4):
            for kind in ("humidity", "co2", "voc"):
                key = f"external_{i}_{kind}"
                if i <= (data["external_sensors"] or 0) or key in current:
                    fields[key] = ["0", "1", "2", "3"]

        errors = {}
        if user_input is not None:
            access = user_input.pop("access", "read")
            controls = {key: user_input.pop(key, False) is True and access == "power"
                        for key in ("night_controls", "boost_controls")}
            channels = {k: int(v) for k, v in user_input.items() if v != "-"}
            assigned = [(key.split("_")[-1], sub)
                        for key, sub in channels.items() if key.startswith("external_")]
            if len(assigned) == len(set(assigned)):
                return self.async_create_entry(
                    title="", data={
                        **controls,
                        "channels": channels,
                        "access": access,
                        "setup": coordinator.data.main.get("sensor_setup"),
                    },
                )
            errors["base"] = "duplicate"
        return self.async_show_form(
            step_id="init", errors=errors,
            data_schema=vol.Schema({
                vol.Required("access", default=self.config_entry.options.get("access", "read")):
                    vol.In({"read": "Nur lesen", "levels": "Stufen 1–5",
                            "power": "Stufen und dauerhaftes Aus/Ein"}),
                **{vol.Optional(key, default=self.config_entry.options.get(key, False)): bool
                   for key in ("night_controls", "boost_controls")},
                **{vol.Required(k, default=str(current.get(k, "-"))):
                    vol.In(["-", *choices])
                for k, choices in fields.items()}
            }),
        )
