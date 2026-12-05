"""Hausspeicher direkt ansprechen – je Hersteller ein Treiber.

Zwei Arten der Steuerung:
- „modi“: das Gerät kennt Betriebsarten (Normal / Halten / Laden) und regelt selbst (SMA, Huawei, Sungrow, Fox, Fronius, Victron …)
- „sollwert“: das Gerät bekommt eine Leistung vorgegeben (+ entladen, − laden), die Hauszentrale regelt
  Nulleinspeisung selbst nach (Zendure, Marstek, Hoymiles MS-A2, SMA Sunny Boy Storage). Viele davon können für
  „Normal“ auch die eigene Automatik des Geräts zurückbekommen.

Vorzeichen in der Hauszentrale: akku_w > 0 = Laden, < 0 = Entladen; Sollwert > 0 = Entladen.
Registerangaben folgen den Herstellerunterlagen bzw. den erprobten Vorlagen des Open-Source-Projekts evcc.
"""

from __future__ import annotations

import asyncio
import json
import logging
import time
from typing import Any, Callable

from .modbus import ModbusClient, ModbusFehler

_LOGGER = logging.getLogger(__name__)


def _f(v: Any, d: float = 0.0) -> float:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return d
    return x if x == x else d


class GeraetFehler(Exception):
    pass


def rechnen(ausdruck: str) -> float:
    """Kleine sichere Rechnung für eigene Register: Zahlen, + − × ÷ und Klammern."""
    import ast
    import operator

    ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}

    def ev(n: Any) -> float:
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return float(n.value)
        if isinstance(n, ast.BinOp) and type(n.op) in ops:
            return ops[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
            return -ev(n.operand) if isinstance(n.op, ast.USub) else ev(n.operand)
        raise ValueError("nicht erlaubt")

    return ev(ast.parse(str(ausdruck), mode="eval"))


class Speicher:
    """Grundklasse. cfg: Einstellungen aus der Geräteliste (host, port, unit, max_lade_w …)."""

    steuerung = "modi"  # oder "sollwert"
    kann_halten = True
    kann_laden = True
    eigenregie = False  # sollwert-Geräte: gibt es eine eigene Automatik für „Normal“?
    wiederholen_s = 0  # Befehl regelmäßig erneuern (Watchdog im Gerät)

    def __init__(self, cfg: dict[str, Any], umgebung: Any) -> None:
        self.cfg = cfg
        self.u = umgebung
        self.werte: dict[str, Any] = {}
        self.vorzeichen = -1.0 if cfg.get("vorzeichen_umkehren") else 1.0

    @property
    def max_lade(self) -> float:
        return max(50.0, _f(self.cfg.get("max_lade_w"), 2500))

    @property
    def max_entlade(self) -> float:
        return max(50.0, _f(self.cfg.get("max_entlade_w"), 2500))

    async def lesen(self) -> dict[str, Any]:
        raise NotImplementedError

    async def modus(self, aktion: str, ziel_soc: float | None) -> None:  # „modi“-Geräte
        raise NotImplementedError

    async def sollwert(self, w: float) -> None:  # „sollwert“-Geräte: + entladen, − laden
        raise NotImplementedError

    async def selbst(self) -> None:  # eigene Automatik des Geräts zurück
        raise NotImplementedError

    async def schliessen(self) -> None:
        return None


# ====================================================================== Modbus-Grundlage
class _Modbus(Speicher):
    unit_standard = 1
    port_standard = 502
    rtu = False

    def __init__(self, cfg: dict[str, Any], umgebung: Any) -> None:
        super().__init__(cfg, umgebung)
        self.unit = int(_f(cfg.get("unit"), self.unit_standard))
        self.mb = ModbusClient(str(cfg.get("host") or ""), int(_f(cfg.get("port"), self.port_standard)), rtu=bool(cfg.get("rtu", self.rtu)))

    async def r(self, adr: int, typ: str = "u16", art: str = "holding", skal: float = 1.0) -> float | None:
        v = await self.mb.wert(self.unit, adr, typ, art)
        return None if v is None else v * skal

    async def w(self, adr: int, wert: float, typ: str = "u16", mehrfach: bool | None = None) -> None:
        await self.mb.schreiben(self.unit, adr, wert, typ, mehrfach=mehrfach)

    async def schliessen(self) -> None:
        await self.mb.schliessen()


# ---------------------------------------------------------------------- SMA Smart Energy (ennexOS)
class SmaHybrid(_Modbus):
    """SMA Sunny Tripower / Sunny Boy Smart Energy, Sunny Tripower X mit Speicher (ennexOS, Modbus TCP, Unit 3)."""

    unit_standard = 3
    wiederholen_s = 30

    async def lesen(self) -> dict[str, Any]:
        soc = await self.r(30845, "u32")
        lade = await self.r(31393, "u32") or 0.0
        entl = await self.r(31395, "u32") or 0.0
        return {"soc": soc, "akku_w": lade - entl}

    async def modus(self, aktion: str, ziel_soc: float | None) -> None:
        mc, md = self.max_lade, self.max_entlade
        werte = {
            "normal": (2424, 0, mc, 0, md),
            "halten": (2424, 0, mc, 0, 0),
            "laden": (2289, mc, mc, 0, 0),
        }[aktion]
        for adr, v in zip((40236, 40793, 40795, 40797, 40799), werte):
            await self.w(adr, v, "u32", mehrfach=True)
        await self.w(40801, 0, "u32", mehrfach=True)


# ---------------------------------------------------------------------- SMA Sunny Boy Storage (ältere Geräte)
class SmaStorage(_Modbus):
    """SMA Sunny Boy Storage 2.5 / 3.7–6.0: Wirkleistungsvorgabe über 40151/40149."""

    unit_standard = 3
    steuerung = "sollwert"
    eigenregie = True
    wiederholen_s = 30

    async def lesen(self) -> dict[str, Any]:
        soc = await self.r(30845, "u32")
        lade = await self.r(31393, "u32") or 0.0
        entl = await self.r(31395, "u32") or 0.0
        return {"soc": soc, "akku_w": lade - entl}

    async def sollwert(self, w: float) -> None:
        await self.w(40151, 802, "u32", mehrfach=True)
        await self.w(40149, w, "i32", mehrfach=True)

    async def selbst(self) -> None:
        await self.w(40151, 803, "u32", mehrfach=True)


# ---------------------------------------------------------------------- Huawei SUN2000 + LUNA2000
class Huawei(_Modbus):
    """Huawei SUN2000 mit LUNA2000 (Modbus TCP über SDongle Port 502 oder direkt Port 6607, Unit 1)."""

    wiederholen_s = 30

    async def lesen(self) -> dict[str, Any]:
        soc = await self.r(37760, "u16", skal=0.1)
        p = await self.r(37765, "i32")  # + laden
        return {"soc": soc, "akku_w": p}

    async def modus(self, aktion: str, ziel_soc: float | None) -> None:
        mc, md = self.max_lade, self.max_entlade
        if aktion == "laden":
            await self.w(47075, mc, "u32", mehrfach=True)
            await self.w(47247, mc, "u32", mehrfach=True)
            await self.w(47083, 2)  # Dauer in Minuten (wird alle 30 s erneuert)
            await self.w(47246, 0)  # Einstellung nach Dauer
            await self.w(47100, 1)  # zwangsweise laden
            return
        await self.w(47100, 0)  # Zwangsladen beenden
        await self.w(47075, mc, "u32", mehrfach=True)
        await self.w(47077, md if aktion == "normal" else 0, "u32", mehrfach=True)


# ---------------------------------------------------------------------- Sungrow SH-RT / SH-RS
class Sungrow(_Modbus):
    """Sungrow Hybrid SH…RT / RS (Modbus TCP über WiNet-S, Unit 1)."""

    async def lesen(self) -> dict[str, Any]:
        zust = await self.r(13000, "u16", "input") or 0
        strom = await self.r(13020, "i16", "input") or 0
        bp = await self.r(13021, "i16", "input") or 0
        soc = await self.r(13022, "i16", "input", 0.1)
        # Laden: Bit 0x2 im Zustand oder negativer Strom
        laedt = (int(zust) & 0x2) > 0 or strom < 0
        akku = abs(bp) if laedt else -abs(bp)
        return {"soc": soc, "akku_w": akku}

    async def modus(self, aktion: str, ziel_soc: float | None) -> None:
        mc, md = int(self.max_lade / 10), int(self.max_entlade / 10)
        if aktion == "normal":
            seq = [(13050, 0xCC), (13049, 0), (33046, mc), (33047, md)]
        elif aktion == "halten":
            seq = [(13049, 0), (13050, 0xCC), (33046, mc), (33047, 1)]
        else:
            seq = [(13049, 2), (13050, 0xAA), (33046, mc), (33047, md), (13051, int(self.max_lade))]
        for adr, v in seq:
            await self.w(adr, v)


# ---------------------------------------------------------------------- Fox ESS H3
class FoxH3(_Modbus):
    """Fox ESS H3 (Modbus TCP, Unit 247). Laden aus dem Netz ist über Modbus nicht freigegeben."""

    unit_standard = 247
    kann_laden = False

    async def lesen(self) -> dict[str, Any]:
        p = await self.r(31036, "i16")  # + entladen
        soc = await self.r(31038, "i16")
        return {"soc": soc, "akku_w": -p if p is not None else None}

    async def modus(self, aktion: str, ziel_soc: float | None) -> None:
        await self.w(44000, 0)  # Fernsteuerung aus
        await self.w(41000, 0)  # Eigenverbrauch
        if aktion == "normal":
            await self.w(41011, int(_f(self.cfg.get("min_soc"), 10)))
            await self.w(41010, int(_f(self.cfg.get("max_soc"), 100)))
            await self.w(41008, int(_f(self.cfg.get("max_entlade_a"), 26) * 10))
        else:
            await self.w(41008, 0)  # Entladestrom 0 = halten


# ---------------------------------------------------------------------- Marstek Venus
class Marstek(_Modbus):
    """Marstek Venus A/C/D/E (Modbus TCP direkt oder RS485-Wandler, Unit 1). Generation 2: Venus C, E v1/v2."""

    steuerung = "sollwert"
    eigenregie = True

    def gen3(self) -> bool:
        return str(self.cfg.get("modell_variante") or "gen3") != "gen2"

    async def lesen(self) -> dict[str, Any]:
        if self.gen3():
            soc = await self.r(34002, "u16", skal=0.1)
            ac = await self.r(30006, "i16")
        else:
            soc = await self.r(32104, "u16")
            ac = await self.r(32202, "i32")
        return {"soc": soc, "akku_w": -ac if ac is not None else None}  # AC-Leistung + = Abgabe

    async def sollwert(self, w: float) -> None:
        await self.w(42000, 21930)  # RS485-Steuerung an
        if w > 5:
            await self.w(42021, min(w, self.max_entlade))
            await self.w(42010, 2)
        elif w < -5:
            await self.w(42020, min(-w, self.max_lade))
            await self.w(42010, 1)
        else:
            await self.w(42010, 0)

    async def selbst(self) -> None:
        await self.w(42010, 0)
        await self.w(42000, 21947)  # RS485-Steuerung aus
        await self.w(43000, int(_f(self.cfg.get("arbeitsmodus"), 1)))  # 1 = Eigenverbrauch (Anti-Einspeisung)


# ---------------------------------------------------------------------- Victron ESS
class Victron(_Modbus):
    """Victron GX (Cerbo …) mit ESS, Modbus TCP, Unit 100: Halten/Laden über den Mindest-Ladestand."""

    unit_standard = 100

    async def lesen(self) -> dict[str, Any]:
        soc = await self.r(843, "u16", "input")
        p = await self.r(842, "i16", "input")  # + laden
        return {"soc": soc, "akku_w": p}

    async def modus(self, aktion: str, ziel_soc: float | None) -> None:
        normal = _f(self.cfg.get("min_soc"), 10)
        if aktion == "normal":
            wert = normal
        elif aktion == "halten":
            wert = max(normal, round(_f(self.werte.get("soc"), normal)))
        else:
            wert = ziel_soc if ziel_soc is not None else 90
        await self.w(2901, wert * 10)


# ---------------------------------------------------------------------- SunSpec Modell 124 (Fronius GEN24, weitere)
class SunSpec124(_Modbus):
    """Speicher nach SunSpec Modell 124 – z. B. Fronius Symo/Primo GEN24 (Unit 1). Batterieleistung über Modell 160."""

    def __init__(self, cfg: dict[str, Any], umgebung: Any) -> None:
        super().__init__(cfg, umgebung)
        self.modelle: dict[int, int] = {}

    async def _m(self) -> dict[int, int]:
        if not self.modelle:
            self.modelle = await self.mb.sunspec_modelle(self.unit)
            if 124 not in self.modelle:
                raise GeraetFehler("SunSpec-Speichermodell 124 nicht gefunden – Speichersteuerung am Gerät freigeben?")
        return self.modelle

    async def _sf(self, adr: int) -> int:
        v = await self.r(adr, "i16")
        return int(v) if v is not None else 0

    async def lesen(self) -> dict[str, Any]:
        m = await self._m()
        b = m[124]
        soc = await self.r(b + 2 + 6, "u16")  # ChaState
        sf = await self._sf(b + 2 + 20)  # ChaState_SF
        out: dict[str, Any] = {"soc": soc * 10 ** sf if soc is not None else None}
        if 160 in m:
            b160 = m[160]
            dcw_sf = await self._sf(b160 + 2 + 2)
            n = int(await self.r(b160 + 2 + 6) or 0)
            if n >= 4:
                laden = await self.r(b160 + 2 + 8 + 2 * 20 + 11) or 0  # MPPT 3 = Laden
                entl = await self.r(b160 + 2 + 8 + 3 * 20 + 11) or 0  # MPPT 4 = Entladen
                out["akku_w"] = (laden - entl) * 10 ** dcw_sf
        return out

    async def modus(self, aktion: str, ziel_soc: float | None) -> None:
        b = (await self._m())[124] + 2
        sf = await self._sf(b + 23)  # InOutWRte_SF
        pct = lambda x: x / 10 ** sf  # noqa: E731
        if aktion == "normal":
            await self.w(b + 3, 0)  # StorCtl_Mod
            await self.w(b + 10, pct(100), "i16")  # OutWRte
        elif aktion == "halten":
            await self.w(b + 3, 2)
            await self.w(b + 10, 0, "i16")
        else:
            wcha = await self.r(b + 0, "u16") or 0
            wsf = await self._sf(b + 16)
            wmax = wcha * 10 ** wsf or self.max_lade
            rate = min(100.0, self.max_lade / wmax * 100) if wmax else 100.0
            await self.w(b + 15, 1)  # ChaGriSet: Netzladen erlaubt
            await self.w(b + 3, 2)
            await self.w(b + 10, pct(-rate), "i16")


# ====================================================================== Zendure (lokale HTTP-Schnittstelle)
class Zendure(Speicher):
    """Zendure SolarFlow 800 / 800 Pro / 1600 AC+ / 2400 AC, Hyper 2000 – lokale Schnittstelle (zenSDK).

    In der Zendure-App „HEMS“ hinzufügen und wieder verlassen, damit die lokale Schnittstelle an ist.
    Die Hauszentrale regelt dann selbst (Nulleinspeisung über deinen Netz-Zähler)."""

    steuerung = "sollwert"

    def _url(self, pfad: str) -> str:
        host = str(self.cfg.get("host") or "")
        port = int(_f(self.cfg.get("port"), 80))
        return f"http://{host}:{port}{pfad}" if port != 80 else f"http://{host}{pfad}"

    async def _get(self) -> dict[str, Any]:
        s = self.u.http()
        async with s.get(self._url("/properties/report"), timeout=8) as r:
            if r.status != 200:
                raise GeraetFehler(f"Zendure antwortet mit HTTP {r.status}")
            return json.loads(await r.text())

    async def _set(self, props: dict[str, Any]) -> None:
        sn = str(self.cfg.get("sn") or self.werte.get("sn") or "")
        if not sn:
            raise GeraetFehler("Seriennummer fehlt")
        s = self.u.http()
        async with s.post(self._url("/properties/write"), json={"sn": sn, "properties": props}, timeout=8) as r:
            if r.status != 200:
                raise GeraetFehler(f"Zendure: Schreiben fehlgeschlagen (HTTP {r.status})")

    async def lesen(self) -> dict[str, Any]:
        d = await self._get()
        p = d.get("properties") or d
        if d.get("sn"):
            self.werte["sn"] = d["sn"]
        laden = _f(p.get("outputPackPower"))
        entl = _f(p.get("packInputPower"))
        return {"soc": p.get("electricLevel"), "akku_w": (laden - entl) * self.vorzeichen, "pv_w": p.get("solarInputPower"), "sn": d.get("sn")}

    async def sollwert(self, w: float) -> None:
        if not self.werte.get("smart"):
            await self._set({"smartMode": 1})  # Grenzwerte nur in den Arbeitsspeicher (schont den Flash)
            self.werte["smart"] = True
        if w > 5:
            await self._set({"acMode": 2, "inputLimit": 0, "outputLimit": int(min(w, self.max_entlade))})
        elif w < -5:
            await self._set({"acMode": 1, "outputLimit": 0, "inputLimit": int(min(-w, self.max_lade))})
        else:
            await self._set({"inputLimit": 0, "outputLimit": 0})


# ====================================================================== Hoymiles MS-A2 (lokales MQTT)
class HoymilesMsA2(Speicher):
    """Hoymiles MS-A2 ab Firmware V01.05: in der S-Miles-App MQTT auf deinen Broker stellen (z. B. Mosquitto in Home Assistant).

    Die Hauszentrale schaltet auf „mqtt_ctrl“ und gibt die Leistung vor (−1000 … 1000 W); für „Normal“ wird die eigene
    Automatik („general“) zurückgegeben."""

    steuerung = "sollwert"
    eigenregie = True

    def __init__(self, cfg: dict[str, Any], umgebung: Any) -> None:
        super().__init__(cfg, umgebung)
        self.id = str(cfg.get("sn") or "").strip()
        self._abo: Callable[[], None] | None = None
        self._zuletzt: dict[str, Any] = {}
        self._modus = ""

    async def _abonnieren(self) -> None:
        if self._abo or not self.id:
            return

        def an(payload: str) -> None:
            try:
                self._zuletzt = json.loads(payload)
                self._zuletzt["_t"] = time.monotonic()
            except (TypeError, ValueError):
                pass

        self._abo = await self.u.mqtt_abo(f"homeassistant/sensor/{self.id}/quick/state", an)

    async def lesen(self) -> dict[str, Any]:
        if not self.id:
            raise GeraetFehler("Geräte-ID (MSA-…) fehlt")
        await self._abonnieren()
        q = self._zuletzt
        if not q or time.monotonic() - q.get("_t", 0) > 60:
            raise GeraetFehler("Keine MQTT-Daten vom MS-A2 – MQTT in der S-Miles-App auf deinen Broker gestellt?")
        bat = _f(q.get("bat_p")) / 10  # 0,1 W
        return {"soc": _f(q.get("soc")) / 100, "akku_w": -bat * self.vorzeichen, "pv_w": _f(q.get("sys_pv_p")) / 10 if q.get("sys_pv_p") is not None else None}

    async def _ems(self, modus: str) -> None:
        if self._modus != modus:
            await self.u.mqtt_senden(f"homeassistant/select/{self.id}/ems_mode/command", modus)
            self._modus = modus

    async def sollwert(self, w: float) -> None:
        await self._ems("mqtt_ctrl")
        w = max(-self.max_lade, min(self.max_entlade, w)) * self.vorzeichen
        await self.u.mqtt_senden(f"homeassistant/number/{self.id}/power_ctrl/set", f"{max(-1000.0, min(1000.0, w)):.1f}")

    async def selbst(self) -> None:
        await self._ems("general")

    async def schliessen(self) -> None:
        if self._abo:
            self._abo()
            self._abo = None


# ====================================================================== eigene Register (für alle anderen Modbus-Geräte)
class EigeneRegister(_Modbus):
    """Frei einstellbar: Register für Ladestand und Leistung, je Betriebsart eine Schreibfolge.

    cfg["register"] = {"soc": {"adr", "typ", "art", "skal"}, "leistung": {…, "laden_positiv": bool},
                       "normal": [[adr, typ, wert], …], "halten": […], "laden": […]}
    Werte dürfen {max_lade}, {max_entlade}, {ziel}, {soc} enthalten."""

    def __init__(self, cfg: dict[str, Any], umgebung: Any) -> None:
        super().__init__(cfg, umgebung)
        reg = cfg.get("register") or {}
        self.reg = reg
        self.kann_halten = bool(reg.get("halten"))
        self.kann_laden = bool(reg.get("laden"))

    async def _lies(self, d: dict[str, Any] | None) -> float | None:
        if not d or d.get("adr") in (None, ""):
            return None
        return await self.r(int(d["adr"]), str(d.get("typ") or "u16"), str(d.get("art") or "holding"), _f(d.get("skal"), 1.0))

    async def lesen(self) -> dict[str, Any]:
        soc = await self._lies(self.reg.get("soc"))
        p = await self._lies(self.reg.get("leistung"))
        if p is not None and not (self.reg.get("leistung") or {}).get("laden_positiv", True):
            p = -p
        return {"soc": soc, "akku_w": p}

    async def modus(self, aktion: str, ziel_soc: float | None) -> None:
        platz = {"max_lade": self.max_lade, "max_entlade": self.max_entlade, "ziel": ziel_soc or 90, "soc": _f(self.werte.get("soc"))}
        for schritt in self.reg.get(aktion) or []:
            adr, typ, wert = int(schritt[0]), str(schritt[1] or "u16"), schritt[2]
            if isinstance(wert, str):
                try:
                    wert = rechnen(wert.format(**platz))
                except Exception as err:  # noqa: BLE001
                    raise GeraetFehler(f"Wert „{schritt[2]}“ nicht lesbar") from err
            await self.w(adr, float(wert), typ, mehrfach=typ not in ("u16", "i16"))


TREIBER: dict[str, type[Speicher]] = {
    "sma_hybrid": SmaHybrid,
    "sma_storage": SmaStorage,
    "huawei": Huawei,
    "sungrow": Sungrow,
    "fox_h3": FoxH3,
    "marstek": Marstek,
    "victron": Victron,
    "sunspec124": SunSpec124,
    "zendure": Zendure,
    "hoymiles_msa2": HoymilesMsA2,
    "eigen": EigeneRegister,
}


async def mit_zeitlimit(coro: Any, s: float = 12.0) -> Any:
    try:
        return await asyncio.wait_for(coro, s)
    except asyncio.TimeoutError as err:
        raise GeraetFehler("Zeitüberschreitung") from err
    except ModbusFehler as err:
        raise GeraetFehler(str(err)) from err
