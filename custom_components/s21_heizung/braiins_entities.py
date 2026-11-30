"""Entitäten für direkt verbundene Miner (Schalter, Leistungsziel, Sensoren)."""

from __future__ import annotations

from typing import Any

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.components.switch import SwitchEntity
from homeassistant.const import UnitOfPower, UnitOfTemperature
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, braiins_eid


def miners(hass) -> dict[str, dict[str, Any]]:
    return hass.data.get(DOMAIN, {}).get("braiins", {})


class _Base(CoordinatorEntity):
    _attr_has_entity_name = False

    def __init__(self, nr: str, conn: dict[str, Any], platform: str, key: str, name: str, icon: str | None = None) -> None:
        super().__init__(conn["coord"])
        self.nr = nr
        self.client = conn["client"]
        self.entity_id = braiins_eid(platform, nr, key)
        self._attr_unique_id = f"s21_heizung_braiins_{nr}_{key}"
        self._attr_name = f"Miner {nr} {name}"
        if icon:
            self._attr_icon = icon

    @property
    def d(self) -> dict[str, Any]:
        return self.coordinator.data or {}

    @property
    def available(self) -> bool:
        return super().available and bool(self.d.get("online"))

    @property
    def device_info(self) -> dict[str, Any]:
        return {
            "identifiers": {(DOMAIN, f"braiins_{self.nr}")},
            "name": f"Miner {self.nr} ({self.d.get('hostname') or self.client.ip})",
            "manufacturer": "Bitmain",
            "model": self.d.get("modell") or "Antminer",
            "sw_version": self.d.get("version"),
            "configuration_url": f"http://{self.client.ip}",
        }


class MiningSwitch(_Base, SwitchEntity):
    """An = Mining läuft (Fortsetzen/Start), Aus = Pause."""

    def __init__(self, nr: str, conn: dict[str, Any]) -> None:
        super().__init__(nr, conn, "switch", "mining", "Mining", "mdi:pickaxe")
        self._soll: bool | None = None
        self._soll_bis = 0.0

    @property
    def is_on(self) -> bool | None:
        import time

        if self._soll is not None and time.monotonic() < self._soll_bis:
            return self._soll  # kurz nach einem Befehl den gewünschten Zustand zeigen
        return bool(self.d.get("mining"))

    async def _set(self, an: bool) -> None:
        import time

        if an:
            if self.d.get("status_code") == 1:  # bosminer nicht gestartet
                await self.client.start()
            else:
                await self.client.fortsetzen()
        else:
            await self.client.pause()
        self._soll, self._soll_bis = an, time.monotonic() + 60
        self.async_write_ha_state()
        await self.coordinator.async_request_refresh()

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set(False)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {"status": self.d.get("status"), "tuner": self.d.get("tuner")}


class PowerTarget(_Base, NumberEntity):
    _attr_native_step = 50
    _attr_mode = NumberMode.BOX
    _attr_native_unit_of_measurement = UnitOfPower.WATT

    def __init__(self, nr: str, conn: dict[str, Any]) -> None:
        super().__init__(nr, conn, "number", "leistungsziel", "Leistungsziel", "mdi:flash")

    @property
    def native_value(self) -> float | None:
        return self.d.get("leistungsziel")

    @property
    def native_min_value(self) -> float:
        return float(self.d.get("pt_min") or 500)

    @property
    def native_max_value(self) -> float:
        return float(self.d.get("pt_max") or 6000)

    async def async_set_native_value(self, value: float) -> None:
        watt = int(min(max(value, self.native_min_value), self.native_max_value))
        await self.client.leistungsziel(watt)
        if self.coordinator.data:
            self.coordinator.data["leistungsziel"] = watt
        self.async_write_ha_state()
        await self.coordinator.async_request_refresh()


class Wert(_Base, SensorEntity):
    def __init__(self, nr: str, conn: dict[str, Any], key: str, name: str, getter, unit=None, dclass=None, icon=None, sclass=SensorStateClass.MEASUREMENT) -> None:
        super().__init__(nr, conn, "sensor", key, name, icon)
        self._get = getter
        self._attr_native_unit_of_measurement = unit
        self._attr_device_class = dclass
        self._attr_state_class = sclass if (unit or sclass == SensorStateClass.TOTAL_INCREASING) else None

    @property
    def native_value(self) -> Any:
        try:
            return self._get(self.d)
        except (KeyError, IndexError, TypeError):
            return None


def _board(i: int, key: str):
    def g(d: dict[str, Any]) -> Any:
        b = (d.get("boards") or [])
        return b[i][key] if i < len(b) else None

    return g


def sensoren(nr: str, conn: dict[str, Any]) -> list[SensorEntity]:
    T, P = SensorDeviceClass.TEMPERATURE, SensorDeviceClass.POWER
    C = UnitOfTemperature.CELSIUS
    out = [
        Wert(nr, conn, "leistung", "Leistung", lambda d: d.get("leistung"), UnitOfPower.WATT, P, "mdi:flash"),
        Wert(nr, conn, "hashrate", "Hashrate", lambda d: d.get("hashrate"), "TH/s", None, "mdi:speedometer"),
        Wert(nr, conn, "effizienz", "Effizienz", lambda d: d.get("effizienz"), "J/TH", None, "mdi:leaf"),
        Wert(nr, conn, "boardtemp", "Board-Temperatur", lambda d: d.get("board_temp"), C, T),
        Wert(nr, conn, "chiptemp", "Chip-Temperatur max.", lambda d: d.get("chip_temp_max"), C, T),
        Wert(nr, conn, "einlass", "Wasser Einlass", lambda d: d.get("einlass"), C, T, "mdi:water-thermometer"),
        Wert(nr, conn, "auslass", "Wasser Auslass", lambda d: d.get("auslass"), C, T, "mdi:water-thermometer"),
        Wert(nr, conn, "chips", "Aktive Chips", lambda d: d.get("chips"), None, None, "mdi:chip"),
        Wert(nr, conn, "pool", "Pool", lambda d: d.get("pool"), None, None, "mdi:server-network"),
        Wert(nr, conn, "status", "Status", lambda d: d.get("status"), None, None, "mdi:information"),
        Wert(nr, conn, "tuner", "Tuner", lambda d: d.get("tuner"), None, None, "mdi:tune"),
        Wert(nr, conn, "fehler", "Fehler", lambda d: d.get("fehler"), None, None, "mdi:alert"),
        Wert(nr, conn, "laufzeit", "Laufzeit", lambda d: d.get("uptime_s"), "s", SensorDeviceClass.DURATION, "mdi:timer", None),
        Wert(nr, conn, "soll_hashrate", "Soll-Hashrate", lambda d: d.get("soll_hashrate"), "TH/s", None, "mdi:speedometer-medium"),
        Wert(nr, conn, "shares_ok", "Shares angenommen", lambda d: d.get("shares_ok"), None, None, "mdi:check-circle", SensorStateClass.TOTAL_INCREASING),
        Wert(nr, conn, "shares_abgelehnt", "Shares abgelehnt", lambda d: d.get("shares_abgelehnt"), None, None, "mdi:close-circle", SensorStateClass.TOTAL_INCREASING),
    ]
    for f in range(4):
        out.append(Wert(nr, conn, f"luefter{f + 1}", f"Lüfter {f + 1}", (lambda i: lambda d: (d.get("lueft") or [None] * 4)[i] if i < len(d.get("lueft") or []) else None)(f), "U/min", None, "mdi:fan"))
    anzahl = max(3, len((conn["coord"].data or {}).get("boards") or []))
    for i in range(min(anzahl, 4)):
        b = i + 1
        out += [
            Wert(nr, conn, f"board{b}_hashrate", f"Board {b} Hashrate", _board(i, "hashrate"), "TH/s", None, "mdi:speedometer"),
            Wert(nr, conn, f"board{b}_temp", f"Board {b} Temperatur", _board(i, "temp"), C, T),
            Wert(nr, conn, f"board{b}_chiptemp", f"Board {b} Chip-Temperatur", _board(i, "chip_temp"), C, T),
            Wert(nr, conn, f"board{b}_chips", f"Board {b} Chips", _board(i, "chips"), None, None, "mdi:chip"),
            Wert(nr, conn, f"board{b}_freq", f"Board {b} Frequenz", _board(i, "freq"), "MHz", None, "mdi:sine-wave"),
            Wert(nr, conn, f"board{b}_volt", f"Board {b} Spannung", _board(i, "volt"), "V", SensorDeviceClass.VOLTAGE),
        ]
    return out
