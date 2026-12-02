"""Schalter: Abwesenheit (Räume) und direkt verbundene Miner."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.components.switch import SwitchEntity
from homeassistant.core import callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, SIGNAL_UPDATE

from .braiins_entities import MiningSwitch, miners


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    async_add_entities([AbwesendSwitch(), UrlaubSwitch()])
    extra = [MiningSwitch(nr, conn) for nr, conn in miners(hass).items()]
    if extra:
        async_add_entities(extra)


class AbwesendSwitch(SwitchEntity):
    """Abwesenheit: alle Räume auf die Abwesenheits-Temperatur (für Automationen, z. B. „alle weg“)."""

    _attr_should_poll = False
    _attr_name = "Energiezentrale Abwesend"
    _attr_unique_id = "s21_heizung_abwesend"
    _attr_icon = "mdi:home-export-outline"

    def __init__(self) -> None:
        self.entity_id = "switch.energiezentrale_abwesend"

    def _ctrl(self):
        return self.hass.data.get(DOMAIN, {}).get("controller") if self.hass else None

    @property
    def is_on(self) -> bool:
        c = self._ctrl()
        return bool(c and c.raeume.abwesend_aktiv())

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(async_dispatcher_connect(self.hass, SIGNAL_UPDATE, self._update))

    @callback
    def _update(self) -> None:
        if self.hass and self.platform:
            self.async_write_ha_state()

    async def _set(self, an: bool) -> None:
        c = self._ctrl()
        if not c:
            return
        c.raeume.abwesend_setzen(an)
        await c.raeume.tick()
        c.publish()

    async def async_turn_on(self, **kwargs) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs) -> None:
        await self._set(False)


class UrlaubSwitch(AbwesendSwitch):
    """Urlaubsmodus: Räume auf Abwesend, Warmwasser aus, Anwesenheit simulieren, täglicher Bericht."""

    _attr_name = "Energiezentrale Urlaub"
    _attr_unique_id = "s21_heizung_urlaub"
    _attr_icon = "mdi:palm-tree"

    def __init__(self) -> None:
        self.entity_id = "switch.energiezentrale_urlaub"

    @property
    def is_on(self) -> bool:
        c = self._ctrl()
        return bool(c and c.urlaub.aktiv)

    async def _set(self, an: bool) -> None:
        c = self._ctrl()
        if not c:
            return
        c.urlaub.setzen(an)
        await c.raeume.tick()
        c.publish()
