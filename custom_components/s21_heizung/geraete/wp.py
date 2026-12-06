"""Wärmepumpen direkt über Modbus TCP – ohne fremde Integration.

Zwei Arten:
- „ueberschuss“: die Wärmepumpe bekommt den PV-Überschuss in Watt und regelt ihre Leistung selbst (Lambda, iDM).
- „sg“: SG-Ready über Modbus statt über zwei Relais (Stiebel Eltron mit ISG, NIBE S-Serie).
  Stufen wie bei den Relais: 1 = Sperre, 2 = Normal, 3 = Anheben (Empfehlung), 4 = Anlaufbefehl.

Registerangaben nach den Modbus-Beschreibungen der Hersteller bzw. den erprobten Vorlagen des Open-Source-Projekts evcc.
"""

from __future__ import annotations

from typing import Any

from .modbus import ModbusClient
from .speicher import GeraetFehler


def _f(v: Any, d: float = 0.0) -> float:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return d
    return x if x == x else d


class WpDirekt:
    art = "sg"  # oder "ueberschuss"
    wiederholen_s = 60.0
    port_standard = 502
    unit_standard = 1

    def __init__(self, cfg: dict[str, Any], umgebung: Any) -> None:
        self.cfg = cfg
        self.u = umgebung
        self.unit = int(_f(cfg.get("unit"), self.unit_standard))
        self.mb = ModbusClient(str(cfg.get("host") or ""), int(_f(cfg.get("port"), self.port_standard)))
        self.werte: dict[str, Any] = {}

    async def lesen(self) -> dict[str, Any]:
        """{"w": Leistungsaufnahme (falls bekannt), "sg": Stufe (falls lesbar), "temp": …}"""
        return {}

    async def sg(self, stufe: int) -> None:
        raise GeraetFehler("Diese Wärmepumpe bekommt den Überschuss, keine SG-Stufe")

    async def ueberschuss(self, w: float) -> None:
        raise GeraetFehler("Diese Wärmepumpe wird über SG-Ready gesteuert")

    async def schliessen(self) -> None:
        await self.mb.schliessen()


class Lambda(WpDirekt):
    """Lambda (und baugleich Zewotherm). Am Gerät: E-Manager › Kommunikationsart „ModBus Client“, Messpunkt „E-Eintrag“.
    Der Überschuss muss laufend geschrieben werden (sonst „E-Manager ungültiger Wert“) – auch 0."""

    art = "ueberschuss"
    wiederholen_s = 20.0

    async def lesen(self) -> dict[str, Any]:
        w = await self.mb.wert(self.unit, 103, "i16")
        return {"w": _f(w)} if w is not None else {}

    async def ueberschuss(self, w: float) -> None:
        w = max(0.0, min(30000.0, w))
        if self.cfg.get("ueberschuss_negativ"):
            w = -w
        await self.mb.schreiben(self.unit, 102, int(w), "i16", mehrfach=True)  # Lambda erwartet Funktion 16


class Idm(WpDirekt):
    """iDM mit Navigator 2.0: PV-Signal „Gebäudeleittechnik/Smartfox“; Register 74 = aktueller PV-Überschuss (kW, float)."""

    art = "ueberschuss"
    wiederholen_s = 30.0

    async def lesen(self) -> dict[str, Any]:
        w = await self.mb.wert(self.unit, 4122, "f32")
        return {"w": _f(w) * 1000} if w is not None else {}

    async def ueberschuss(self, w: float) -> None:
        await self.mb.schreiben(self.unit, 74, max(0.0, w) / 1000, "f32", mehrfach=True)


class StiebelSg(WpDirekt):
    """Stiebel Eltron mit ISG (plus/Connect, Modbus-Erweiterung). Im ISG: Energiemanagement › SG Ready „EIN“, Eingang „Modbus“.
    Register (0-basiert): 4000 SG an/aus, 4001 Eingang 1, 4002 Eingang 2; Rückmeldung 5000."""

    async def lesen(self) -> dict[str, Any]:
        s = await self.mb.wert(self.unit, 5000, "u16", "input")
        return {"sg": int(s)} if s is not None else {}

    async def sg(self, stufe: int) -> None:
        e1, e2 = {1: (0, 1), 2: (0, 0), 3: (1, 0), 4: (1, 1)}[stufe]
        await self.mb.schreiben(self.unit, 4000, 1, "u16")
        await self.mb.schreiben(self.unit, 4001, e1, "u16")
        await self.mb.schreiben(self.unit, 4002, e2, "u16")


class NibeSg(WpDirekt):
    """NIBE S-Serie (S1155/S1255/S2125 mit SMO S40 …) ab Firmware 4.13: Menü 7.5.9 Modbus an, Menü 4.2.3 „SG-Ready über API“ an,
    in Menü 7.4 „SG-Ready A/B“ nicht belegen. Register 6008: 0 = gedrosselt, 1 = normal, 3 = Anheben."""

    async def lesen(self) -> dict[str, Any]:
        s = await self.mb.wert(self.unit, 6008, "i16")
        return {"sg": {0: 1, 1: 2, 2: 3, 3: 3}.get(int(s), 2)} if s is not None else {}

    async def sg(self, stufe: int) -> None:
        await self.mb.schreiben(self.unit, 6008, {1: 0, 2: 1, 3: 3, 4: 3}[stufe], "i16")


WAERMEPUMPEN_DIREKT: dict[str, type[WpDirekt]] = {"lambda": Lambda, "idm": Idm, "stiebel_sg": StiebelSg, "nibe_sg": NibeSg}
