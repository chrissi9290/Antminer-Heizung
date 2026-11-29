"""Einrichtung: ein Klick. Sensoren werden direkt auf der Seite zugeordnet."""

from __future__ import annotations

from typing import Any

from homeassistant import config_entries

from .const import DOMAIN, GROUPS, PANEL_TITLE


class S21HeizungConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Erstkonfiguration mit Vorgabe-Entitäten."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None):
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        if user_input is not None:
            data = {key: default for roles in GROUPS.values() for key, default, *_ in roles if default}
            return self.async_create_entry(title=PANEL_TITLE, data=data)
        return self.async_show_form(step_id="user")
