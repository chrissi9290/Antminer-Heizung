"""Betriebsart Puffer / Kühler als eigener Auswahl-Schalter der Integration."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from .const import BETRIEBSART_ENTITY_ID, BETRIEBSART_OPTIONS, OLD_BETRIEBSART_IDS


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    async_add_entities([BetriebsartSelect()])


class BetriebsartSelect(SelectEntity, RestoreEntity):
    """Puffer = Miner heizt den Puffer, Kühler = Hähne auf Notkühler umgestellt."""

    _attr_name = "S21 Heizung Betriebsart"
    _attr_unique_id = "s21_heizung_betriebsart"
    _attr_icon = "mdi:valve"
    _attr_options = BETRIEBSART_OPTIONS
    _attr_should_poll = False

    def __init__(self) -> None:
        self.entity_id = BETRIEBSART_ENTITY_ID
        self._attr_current_option = BETRIEBSART_OPTIONS[0]

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last and last.state in BETRIEBSART_OPTIONS:
            self._attr_current_option = last.state
            return
        # Erststart: Stellung vom alten Helfer aus dem Paket übernehmen, falls vorhanden
        for old in OLD_BETRIEBSART_IDS:
            state = self.hass.states.get(old)
            if state and state.state in BETRIEBSART_OPTIONS:
                self._attr_current_option = state.state
                break

    async def async_select_option(self, option: str) -> None:
        self._attr_current_option = option
        self.async_write_ha_state()
