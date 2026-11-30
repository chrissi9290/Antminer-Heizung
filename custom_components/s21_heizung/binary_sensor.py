"""Heizbedarf (Puffer) aus der Regelung."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, HEIZBEDARF_ENTITY_ID, SIGNAL_UPDATE


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    async_add_entities([Heizbedarf()])


class Heizbedarf(BinarySensorEntity):
    _attr_should_poll = False
    _attr_name = "Antminer Heizung Heizbedarf"
    _attr_unique_id = "s21_heizung_heizbedarf"
    _attr_icon = "mdi:fire"

    def __init__(self) -> None:
        self.entity_id = HEIZBEDARF_ENTITY_ID

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(async_dispatcher_connect(self.hass, SIGNAL_UPDATE, self._update))
        self._update()

    @callback
    def _update(self) -> None:
        ctrl = self.hass.data.get(DOMAIN, {}).get("controller")
        self._attr_is_on = bool(ctrl and ctrl.heizbedarf)
        self._attr_extra_state_attributes = {"warmwasser_laden": bool(ctrl and ctrl.ww)}
        if self.hass and self.platform:
            self.async_write_ha_state()
