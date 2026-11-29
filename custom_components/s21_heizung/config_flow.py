"""Einrichtung über die Oberfläche: Entitäten in drei Schritten auswählen."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import DOMAIN, GROUPS, PANEL_TITLE

STEPS = list(GROUPS)  # anlage -> miner -> steuerung


def _schema(group: str, current: dict[str, Any]) -> vol.Schema:
    fields: dict[Any, Any] = {}
    for key, default, domains, _de, _en in GROUPS[group]:
        value = current.get(key, default)
        fields[vol.Optional(key, description={"suggested_value": value})] = selector.EntitySelector(
            selector.EntitySelectorConfig(domain=domains)
        )
    return vol.Schema(fields)


def _merge(data: dict[str, Any], group: str, user_input: dict[str, Any]) -> None:
    """Werte eines Schritts übernehmen; geleerte Felder entfernen."""
    for key, *_ in GROUPS[group]:
        if user_input.get(key):
            data[key] = user_input[key]
        else:
            data.pop(key, None)


class S21HeizungConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Erstkonfiguration."""

    VERSION = 1

    def __init__(self) -> None:
        self._data: dict[str, Any] = {}

    async def async_step_user(self, user_input: dict[str, Any] | None = None):
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        return await self.async_step_anlage()

    async def _step(self, group: str, user_input: dict[str, Any] | None):
        if user_input is not None:
            _merge(self._data, group, user_input)
            idx = STEPS.index(group)
            if idx + 1 < len(STEPS):
                return await getattr(self, f"async_step_{STEPS[idx + 1]}")()
            return self.async_create_entry(title=PANEL_TITLE, data=self._data)
        return self.async_show_form(step_id=group, data_schema=_schema(group, self._data))

    async def async_step_anlage(self, user_input=None):
        return await self._step("anlage", user_input)

    async def async_step_miner(self, user_input=None):
        return await self._step("miner", user_input)

    async def async_step_steuerung(self, user_input=None):
        return await self._step("steuerung", user_input)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: config_entries.ConfigEntry):
        return S21HeizungOptionsFlow()


class S21HeizungOptionsFlow(config_entries.OptionsFlow):
    """Entitäten später ändern (Integration -> Konfigurieren)."""

    def __init__(self) -> None:
        self._data: dict[str, Any] | None = None

    def _current(self) -> dict[str, Any]:
        if self._data is None:
            entry = self.config_entry
            self._data = dict(entry.options) if entry.options else dict(entry.data)
        return self._data

    async def _step(self, group: str, user_input: dict[str, Any] | None):
        data = self._current()
        if user_input is not None:
            _merge(data, group, user_input)
            idx = STEPS.index(group)
            if idx + 1 < len(STEPS):
                return await getattr(self, f"async_step_{STEPS[idx + 1]}")()
            return self.async_create_entry(title="", data=data)
        return self.async_show_form(step_id=group, data_schema=_schema(group, data))

    async def async_step_init(self, user_input=None):
        return await self.async_step_anlage()

    async def async_step_anlage(self, user_input=None):
        return await self._step("anlage", user_input)

    async def async_step_miner(self, user_input=None):
        return await self._step("miner", user_input)

    async def async_step_steuerung(self, user_input=None):
        return await self._step("steuerung", user_input)
