"""PV-Überschuss als positiver Wert, berechnet aus dem zugeordneten Netzsensor."""

from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfPower
from homeassistant.core import CALLBACK_TYPE, Event, HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_track_state_change_event

from homeassistant.helpers.dispatcher import async_dispatcher_connect

from .const import DOMAIN, PV_SENSOR_ENTITY_ID, SIGNAL_UPDATE, STATUS_ENTITY_ID


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    sensor = PvUeberschussSensor(hass, entry)
    hass.data[DOMAIN]["pv_sensor"] = sensor
    async_add_entities([sensor, StatusSensor()])


class StatusSensor(SensorEntity):
    """Was die Regelung gerade tut, z. B. „2400 W – PV-Überschuss (10:20)“."""

    _attr_should_poll = False
    _attr_name = "S21 Heizung Status"
    _attr_unique_id = "s21_heizung_status"
    _attr_icon = "mdi:information-outline"

    def __init__(self) -> None:
        self.entity_id = STATUS_ENTITY_ID
        self._attr_native_value = "Startet …"

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(async_dispatcher_connect(self.hass, SIGNAL_UPDATE, self._update))
        self._update()

    @callback
    def _update(self) -> None:
        ctrl = self.hass.data.get(DOMAIN, {}).get("controller")
        if ctrl:
            self._attr_native_value = (ctrl.status or "")[:250]
            self._attr_extra_state_attributes = ctrl.attributes()
        if self.hass and self.platform:
            self.async_write_ha_state()


class PvUeberschussSensor(SensorEntity):
    """Positiv = Überschuss (Einspeisung), negativ = Netzbezug."""

    _attr_name = "S21 Heizung PV-Überschuss"
    _attr_unique_id = "s21_heizung_pv_ueberschuss"
    _attr_icon = "mdi:solar-power"
    _attr_device_class = SensorDeviceClass.POWER
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfPower.WATT
    _attr_should_poll = False

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self._entry = entry
        self.entity_id = PV_SENSOR_ENTITY_ID
        self._unsub: CALLBACK_TYPE | None = None
        self._source: str | None = None
        self._attr_native_value = None
        self._attr_available = False

    async def async_added_to_hass(self) -> None:
        self.refresh()

    async def async_will_remove_from_hass(self) -> None:
        if self._unsub:
            self._unsub()
            self._unsub = None

    @callback
    def refresh(self) -> None:
        """Quelle neu abonnieren (nach geänderter Zuordnung oder Einstellung)."""
        from . import _entities, _settings  # spät importieren, sonst Kreisimport

        source = _entities(self._entry).get("netz")
        if source != self._source:
            if self._unsub:
                self._unsub()
                self._unsub = None
            self._source = source
            if source:
                self._unsub = async_track_state_change_event(self.hass, [source], self._on_change)
        self._negativ = bool(_settings(self._entry).get("netz_negativ", 1))
        self._calc()
        if self.hass and self.entity_id and self.platform:
            self.async_write_ha_state()

    @callback
    def _on_change(self, _event: Event) -> None:
        self._calc()
        self.async_write_ha_state()

    @callback
    def _calc(self) -> None:
        state = self.hass.states.get(self._source) if self._source else None
        try:
            value = float(state.state)
        except (AttributeError, TypeError, ValueError):
            self._attr_available = False
            self._attr_native_value = None
            self._attr_extra_state_attributes = {"quelle": self._source}
            return
        unit = (state.attributes.get("unit_of_measurement") or "W").lower()
        if unit == "kw":
            value *= 1000
        elif unit == "mw":
            value *= 1_000_000
        if self._negativ:
            value = -value
        self._attr_available = True
        self._attr_native_value = round(value)
        self._attr_extra_state_attributes = {"quelle": self._source, "vorzeichen_gedreht": self._negativ}
