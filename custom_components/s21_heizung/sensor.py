"""Sensoren: Status, PV-Überschuss, Miner-Leistung gesamt, Ertrag und Gewinn pro Stunde."""

from __future__ import annotations

import time

from homeassistant.components.sensor import RestoreSensor, SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfEnergy, UnitOfPower
from homeassistant.core import CALLBACK_TYPE, Event, HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_track_state_change_event

from homeassistant.helpers.dispatcher import async_dispatcher_connect

from .const import (
    DOMAIN,
    ERTRAG_ENTITY_ID,
    GEWINN_ENTITY_ID,
    MINER_LEISTUNG_ENTITY_ID,
    PV_SENSOR_ENTITY_ID,
    WAERME_ENTITY_ID,
    SIGNAL_UPDATE,
    STATUS_ENTITY_ID,
)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    sensor = PvUeberschussSensor(hass, entry)
    hass.data[DOMAIN]["pv_sensor"] = sensor
    async_add_entities(
        [
            sensor,
            StatusSensor(),
            MinerLeistungSensor(),
            WaermeSensor(),
            EuroSensor(ERTRAG_ENTITY_ID, "ertrag", "Hauszentrale Ertrag pro Stunde", "mdi:bitcoin"),
            EuroSensor(GEWINN_ENTITY_ID, "gewinn", "Hauszentrale Gewinn pro Stunde (nach Netzstrom)", "mdi:cash-plus"),
            *[ZaehlerSensor(*z) for z in ZAEHLER],
            *[PrognoseSensor(*p) for p in PROGNOSE],
            AmpelSensor(),
            GespartSensor(),
            DuschenSensor(),
        ]
    )
    from .braiins_entities import miners, sensoren

    extra = []
    for nr, conn in miners(hass).items():
        extra += sensoren(nr, conn)
    if extra:
        async_add_entities(extra)


class StatusSensor(SensorEntity):
    """Was die Regelung gerade tut, z. B. „2400 W – PV-Überschuss (10:20)“."""

    _attr_should_poll = False
    _attr_name = "Hauszentrale Status"
    _attr_unique_id = "s21_heizung_status"
    # große, sich ständig ändernde Daten nicht in die Datenbank schreiben
    _unrecorded_attributes = frozenset({"ex2", "fuehler", "update", "urlaub", "haushalt_kurz", "waechter", "kamin_assist", "pv_platz", "rent_kurz", "pv_prognose", "pv_check", "em", "netzladen", "labor", "fahrplan", "pool", "haus", "rentabel", "miner", "rangfolge", "jahresbericht"})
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

    _attr_name = "Hauszentrale PV-Überschuss"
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


class _CtrlSensor(SensorEntity):
    """Liest seinen Wert bei jeder Aktualisierung der Regelung."""

    _attr_should_poll = False

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(async_dispatcher_connect(self.hass, SIGNAL_UPDATE, self._update))
        self._update()

    @callback
    def _update(self) -> None:
        ctrl = self.hass.data.get(DOMAIN, {}).get("controller")
        if ctrl:
            self._read(ctrl)
        if self.hass and self.platform:
            self.async_write_ha_state()

    def _read(self, ctrl) -> None:  # pragma: no cover - überschrieben
        raise NotImplementedError


class MinerLeistungSensor(_CtrlSensor):
    """Leistung aller Miner zusammen."""

    _attr_name = "Hauszentrale Miner-Leistung gesamt"
    _attr_unique_id = "s21_heizung_miner_leistung"
    _attr_icon = "mdi:flash"
    _attr_device_class = SensorDeviceClass.POWER
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfPower.WATT

    def __init__(self) -> None:
        self.entity_id = MINER_LEISTUNG_ENTITY_ID

    def _read(self, ctrl) -> None:
        self._attr_native_value = round(ctrl.total_power())
        self._attr_extra_state_attributes = {"miner": ctrl.attributes().get("miner")}


class EuroSensor(_CtrlSensor):
    """Ertrag bzw. Gewinn in € pro Stunde. Der Stundenmittelwert entspricht den € dieser Stunde."""

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = "€/h"
    _attr_suggested_display_precision = 3

    def __init__(self, entity_id: str, key: str, name: str, icon: str) -> None:
        self.entity_id = entity_id
        self._key = key
        self._attr_name = name
        self._attr_unique_id = entity_id.split(".", 1)[1]
        self._attr_icon = icon

    def _read(self, ctrl) -> None:
        e = ctrl.ertrag or {}
        v = e.get(self._key)
        self._attr_available = v is not None
        self._attr_native_value = v
        self._attr_extra_state_attributes = {k: e.get(k) for k in ("sats_h", "btc_kurs", "hashrate_ths", "netzanteil_w", "pv_anteil_w", "stromkosten_h", "belohnung_btc", "difficulty")}


class WaermeSensor(RestoreSensor):
    """Wärme vom Miner ins Wasser als kWh-Zähler (fürs Energie-Dashboard und die Statistik).

    Gezählt wird Miner-Leistung × Anteil ins Wasser, nur im Pufferbetrieb (im Kühlerbetrieb geht die Wärme nach draußen).
    """

    _attr_should_poll = False
    _attr_name = "Hauszentrale Wärme"
    _attr_unique_id = "s21_heizung_waerme"
    _attr_icon = "mdi:radiator"
    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_suggested_display_precision = 2

    def __init__(self) -> None:
        self.entity_id = WAERME_ENTITY_ID
        self._kwh = 0.0
        self._last: float | None = None
        self._last_w = 0.0

    def zuruecksetzen(self) -> None:
        self._kwh = 0.0
        self._attr_native_value = 0.0
        if self.hass:
            self.async_write_ha_state()

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.hass.data.setdefault(DOMAIN, {}).setdefault("zaehler_sensoren", []).append(self)
        last = await self.async_get_last_sensor_data()
        try:
            self._kwh = float(last.native_value) if last and last.native_value is not None else 0.0
        except (TypeError, ValueError):
            self._kwh = 0.0
        self._attr_native_value = round(self._kwh, 3)
        self.async_on_remove(async_dispatcher_connect(self.hass, SIGNAL_UPDATE, self._update))

    @callback
    def _update(self) -> None:
        ctrl = self.hass.data.get(DOMAIN, {}).get("controller")
        now = time.monotonic()
        if self._last is not None:
            dt = min(now - self._last, 60.0)
            self._kwh += self._last_w * dt / 3_600_000
        self._last = now
        w = 0.0
        if ctrl and not ctrl.kuehler():
            anteil = float(ctrl.cfg("wasseranteil") or 90) / 100
            w = ctrl.total_power() * anteil
        self._last_w = w
        self._attr_native_value = round(self._kwh, 3)
        self._attr_extra_state_attributes = {"leistung_w": round(w)}
        if self.hass and self.platform:
            self.async_write_ha_state()


def _kw(ctrl, key: str) -> float:
    e = ctrl.ertrag or {}
    if key == "strom":
        return ctrl.total_power() / 1000
    if key == "netz":
        return float(e.get("netzanteil_w") or 0) / 1000
    if key == "pv":
        return float(e.get("pv_anteil_w") or 0) / 1000
    if key == "sats":
        return float(e.get("sats_h") or 0) if ctrl.total_power() > 200 else 0.0
    if key == "ertrag":
        return float(e.get("ertrag") or 0) if ctrl.total_power() > 200 else 0.0
    return 0.0


# entity_id-Endung, Name, Schlüssel, Einheit, Geräteklasse, Statusklasse, Symbol
ZAEHLER = [
    ("strom", "Hauszentrale Miner-Strom", "strom", UnitOfEnergy.KILO_WATT_HOUR, SensorDeviceClass.ENERGY, SensorStateClass.TOTAL_INCREASING, "mdi:lightning-bolt"),
    ("netzstrom", "Hauszentrale Miner-Netzstrom", "netz", UnitOfEnergy.KILO_WATT_HOUR, SensorDeviceClass.ENERGY, SensorStateClass.TOTAL_INCREASING, "mdi:transmission-tower"),
    ("pvstrom", "Hauszentrale Miner-PV-Strom", "pv", UnitOfEnergy.KILO_WATT_HOUR, SensorDeviceClass.ENERGY, SensorStateClass.TOTAL_INCREASING, "mdi:solar-power"),
    ("sats", "Hauszentrale Bitcoin erheizt", "sats", "sats", None, SensorStateClass.TOTAL_INCREASING, "mdi:bitcoin"),
    ("ertrag_gesamt", "Hauszentrale Ertrag gesamt", "ertrag", "EUR", SensorDeviceClass.MONETARY, SensorStateClass.TOTAL, "mdi:cash"),
]


class ZaehlerSensor(RestoreSensor):
    """Zähler fürs Energie-Dashboard und die Langzeitstatistik (integriert die Leistung bzw. den Wert pro Stunde)."""

    _attr_should_poll = False

    def __init__(self, suffix: str, name: str, key: str, unit, dc, sc, icon: str) -> None:
        self.entity_id = f"sensor.s21_heizung_{suffix}"
        self._attr_unique_id = f"s21_heizung_{suffix}"
        self._attr_name = name
        self._key = key
        self._attr_native_unit_of_measurement = unit
        self._attr_device_class = dc
        self._attr_state_class = sc
        self._attr_icon = icon
        self._attr_suggested_display_precision = 0 if key == "sats" else 2 if key == "ertrag" else 3
        self._wert = 0.0
        self._last: float | None = None
        self._last_rate = 0.0

    def zuruecksetzen(self) -> None:
        self._wert = 0.0
        self._attr_native_value = 0.0
        if self.hass:
            self.async_write_ha_state()

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.hass.data.setdefault(DOMAIN, {}).setdefault("zaehler_sensoren", []).append(self)
        last = await self.async_get_last_sensor_data()
        try:
            self._wert = float(last.native_value) if last and last.native_value is not None else 0.0
        except (TypeError, ValueError):
            self._wert = 0.0
        self._attr_native_value = round(self._wert, 3)
        self.async_on_remove(async_dispatcher_connect(self.hass, SIGNAL_UPDATE, self._update))

    @callback
    def _update(self) -> None:
        ctrl = self.hass.data.get(DOMAIN, {}).get("controller")
        now = time.monotonic()
        if self._last is not None:
            self._wert += self._last_rate * min(now - self._last, 60.0) / 3600
        self._last = now
        self._last_rate = max(0.0, _kw(ctrl, self._key)) if ctrl else 0.0
        self._attr_native_value = round(self._wert, 0 if self._key == "sats" else 4)
        if self.hass and self.platform:
            self.async_write_ha_state()


PROGNOSE = [
    ("heute", "Hauszentrale PV-Prognose heute", "kWh"),
    ("rest", "Hauszentrale PV-Prognose heute noch", "kWh"),
    ("morgen", "Hauszentrale PV-Prognose morgen", "kWh"),
    ("jetzt", "Hauszentrale PV-Prognose jetzt", "W"),
]


class PrognoseSensor(_CtrlSensor):
    """Eigene PV-Prognose der Integration (Open-Meteo oder Wetter-Entität, selbstlernend)."""

    _attr_icon = "mdi:solar-power-variant"
    _unrecorded_attributes = frozenset({"stunden"})

    def __init__(self, art: str, name: str, einheit: str) -> None:
        self._art = art
        self.entity_id = f"sensor.s21_heizung_pv_prognose_{art}"
        self._attr_unique_id = f"s21_heizung_pv_prognose_{art}"
        self._attr_name = name
        self._attr_native_unit_of_measurement = einheit
        self._attr_device_class = SensorDeviceClass.POWER if einheit == "W" else SensorDeviceClass.ENERGY
        if einheit == "W":
            self._attr_state_class = SensorStateClass.MEASUREMENT
        self._attr_suggested_display_precision = 0 if einheit == "W" else 1
        self._last = 0.0

    def _read(self, ctrl) -> None:
        p = getattr(ctrl, "prognose", None)
        if not p or not p.roh:
            self._attr_available = False
            return
        from homeassistant.util import dt as dt_util

        v = p.werte(dt_util.now()).get(self._art)
        self._attr_available = v is not None
        self._attr_native_value = v
        if self._art == "heute" and time.monotonic() - self._last > 300:
            self._last = time.monotonic()
            self._attr_extra_state_attributes = {
                "quelle": p.quelle,
                "stunden": {dt_util.as_local(dt_util.utc_from_timestamp(k)).isoformat(): v for k, v in sorted(p.stunden().items())},
            }


# ---------------------------------------------------------------- 7.5: kleine Sensoren für Handy-Widgets & Dashboards
class AmpelSensor(_CtrlSensor):
    """„grün/gelb/rot“: Sonnenstrom übrig / Haus läuft mit Sonne+Speicher / Netzstrom – mit Text als Attribut."""

    _attr_name = "Hauszentrale Ampel"
    _attr_unique_id = "s21_heizung_ampel"
    _attr_icon = "mdi:traffic-light"

    def __init__(self) -> None:
        self.entity_id = "sensor.s21_heizung_ampel"

    def _read(self, ctrl) -> None:
        from .gastseite import ampel

        fl = (ctrl.attributes() or {}).get("fluss") or {}
        a, text = ampel(fl)
        self._attr_native_value = {"gruen": "grün", "gelb": "gelb", "rot": "rot"}[a]
        self._attr_icon = {"gruen": "mdi:solar-power", "gelb": "mdi:home-battery", "rot": "mdi:transmission-tower"}[a]
        self._attr_extra_state_attributes = {"text": text}


class GespartSensor(_CtrlSensor):
    """Heute gespart (€) – wie die Ersparnis-Karte, nur aus der eigenen Aufzeichnung."""

    _attr_name = "Hauszentrale heute gespart"
    _attr_unique_id = "s21_heizung_heute_gespart"
    _attr_icon = "mdi:piggy-bank"
    _attr_native_unit_of_measurement = "€"
    _attr_suggested_display_precision = 2

    def __init__(self) -> None:
        self.entity_id = "sensor.s21_heizung_heute_gespart"
        self._at = 0.0

    def _read(self, ctrl) -> None:
        import time as _t

        if _t.monotonic() - self._at < 60 and self._attr_native_value is not None:
            return
        self._at = _t.monotonic()
        from homeassistant.util import dt as dt_util

        from .ersparnis import BAUSTEINE, tag_rechnen

        tag = (ctrl.flussbilanz.tage or {}).get(dt_util.now().date().isoformat())
        if not tag:
            self._attr_native_value = 0.0
            return
        r = tag_rechnen(tag, ctrl._settings())
        self._attr_native_value = round(sum(r[k] for k in BAUSTEINE), 2)
        self._attr_extra_state_attributes = {k: round(r[k], 2) for k in BAUSTEINE}


class DuschenSensor(_CtrlSensor):
    """Wie viele warme Duschen noch im Puffer/Warmwasser stecken."""

    _attr_name = "Hauszentrale warme Duschen"
    _attr_unique_id = "s21_heizung_duschen"
    _attr_icon = "mdi:shower-head"

    def __init__(self) -> None:
        self.entity_id = "sensor.s21_heizung_duschen"

    def _read(self, ctrl) -> None:
        d = ctrl.alltag.duschen()
        self._attr_native_value = d.get("anzahl")
        self._attr_extra_state_attributes = {k: v for k, v in d.items() if k != "anzahl"}
