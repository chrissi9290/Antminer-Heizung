"""Grenzwerte der Regelung als Zahlen-Entitäten (auf der Seite als Schieberegler)."""

from __future__ import annotations

from homeassistant.components.number import NumberMode, RestoreNumber
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, NUMBER_ENTITY, NUMBERS


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    async_add_entities([S21Number(key, *spec) for key, spec in NUMBERS.items()])
    from .braiins_entities import PowerTarget, miners

    extra = [PowerTarget(nr, conn) for nr, conn in miners(hass).items()]
    if extra:
        async_add_entities(extra)


class S21Number(RestoreNumber):
    _attr_should_poll = False
    _attr_mode = NumberMode.SLIDER

    def __init__(self, key: str, name: str, default: float, lo: float, hi: float, step: float, unit: str, old: str | None) -> None:
        self.key = key
        self.entity_id = NUMBER_ENTITY.format(key)
        self._attr_unique_id = f"s21_heizung_{key}"
        self._attr_name = f"Antminer Heizung {name}"
        self._attr_native_min_value = lo
        self._attr_native_max_value = hi
        self._attr_native_step = step
        self._attr_native_unit_of_measurement = unit
        self._attr_native_value = float(default)
        self._old = old

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_number_data()
        if last and last.native_value is not None:
            self._attr_native_value = last.native_value
            return
        if self._old:  # Erststart: Wert aus dem alten YAML-Paket übernehmen
            st = self.hass.states.get(self._old)
            try:
                self._attr_native_value = float(st.state)
            except (AttributeError, TypeError, ValueError):
                pass

    async def async_set_native_value(self, value: float) -> None:
        self._attr_native_value = value
        self.async_write_ha_state()
        ctrl = self.hass.data.get(DOMAIN, {}).get("controller")
        if ctrl:
            if self.key == "hand_watt":
                await ctrl.hand_power_changed()
            else:
                ctrl.next_auto = 0
