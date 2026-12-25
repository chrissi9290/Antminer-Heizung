"""Auswahl-Schalter der Integration: Hand/Automatik, Modus, Betriebsart Puffer/Kühler."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from .const import (
    ANWENDUNG_ENTITY_ID,
    ANWENDUNG_OPTIONS,
    BETRIEBSART_ENTITY_ID,
    BETRIEBSART_OPTIONS,
    DOMAIN,
    MODUS_ENTITY_ID,
    MODUS_OPTIONS,
    OELWP_ENTITY_ID,
    OLD_BETRIEBSART_IDS,
    PROFIL_ENTITY_ID,
    STEUERUNG_ENTITY_ID,
    STEUERUNG_OPTIONS,
)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    async_add_entities(
        [
            S21Select("steuerung", STEUERUNG_ENTITY_ID, "Hauszentrale Hand/Automatik", "mdi:robot", STEUERUNG_OPTIONS, "Hand"),
            S21Select("modus", MODUS_ENTITY_ID, "Hauszentrale Modus", "mdi:heat-wave", MODUS_OPTIONS, MODUS_OPTIONS[1]),
            S21Select("betriebsart", BETRIEBSART_ENTITY_ID, "Hauszentrale Betriebsart", "mdi:valve", BETRIEBSART_OPTIONS, "Puffer"),
            S21Select("anwendung", ANWENDUNG_ENTITY_ID, "Hauszentrale Anwendung", "mdi:solar-power-variant", ANWENDUNG_OPTIONS, "Heizung"),
            OelWpSelect(),
            S21Select("profil", PROFIL_ENTITY_ID, "Hauszentrale Profil", "mdi:speedometer", ["Eco", "Normal", "Turbo", "Auto"], "Normal"),
        ]
    )


class S21Select(SelectEntity, RestoreEntity):
    _attr_should_poll = False

    def __init__(self, key: str, entity_id: str, name: str, icon: str, options: list[str], default: str) -> None:
        self.key = key
        self.entity_id = entity_id
        self._attr_unique_id = f"s21_heizung_{key}"
        self._attr_name = name
        self._attr_icon = icon
        self._attr_options = options
        self._attr_current_option = default

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last and last.state in self.options:
            self._attr_current_option = last.state
            return
        # Erststart: Stand aus dem alten YAML-Paket übernehmen
        if self.key == "betriebsart":
            for old in OLD_BETRIEBSART_IDS:
                st = self.hass.states.get(old)
                if st and st.state in self.options:
                    self._attr_current_option = st.state
        elif self.key == "modus":
            st = self.hass.states.get("input_select.s21_modus")
            if st and st.state in self.options:
                self._attr_current_option = st.state
        elif self.key == "steuerung":
            st = self.hass.states.get("input_boolean.s21_regler_aktiv")
            if st and st.state == "on":
                self._attr_current_option = "Automatik"

    async def async_select_option(self, option: str) -> None:
        self._attr_current_option = option
        self.async_write_ha_state()
        ctrl = self.hass.data.get(DOMAIN, {}).get("controller")
        if ctrl:
            if self.key == "profil":
                await ctrl.profil_changed()
            else:
                await ctrl.mode_changed()


class OelWpSelect(SelectEntity):
    """Öl & Wärmepumpe: Automatik / Hand. Startet nach jedem Neustart bewusst mit Automatik (sicherer Zustand)."""

    _attr_should_poll = False
    _attr_icon = "mdi:radiator"
    _attr_name = "Hauszentrale Öl & Wärmepumpe"
    _attr_unique_id = "s21_heizung_oel_wp"
    _attr_options = ["Automatik", "Hand"]

    def __init__(self) -> None:
        self.entity_id = OELWP_ENTITY_ID
        self._attr_current_option = "Automatik"

    async def async_select_option(self, option: str) -> None:
        self._attr_current_option = option
        self.async_write_ha_state()
        ctrl = self.hass.data.get(DOMAIN, {}).get("controller")
        if ctrl and hasattr(ctrl, "oelwp_tick"):
            self.hass.async_create_task(ctrl.oelwp_tick(sofort=True))
