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


def _ere():  # Ereignis-Zeitleiste; in Tests ohne Paket ein stiller Ersatz
    try:
        from .. import ereignisse

        return ereignisse
    except ImportError:
        try:
            import ereignisse  # type: ignore[no-redef]

            return ereignisse
        except ImportError:
            import types as _t

            return _t.SimpleNamespace(merken=lambda *a, **k: None, ausgeloest=lambda *a, **k: None, daten=lambda: {}, laden=lambda d: None)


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


# ====================================================================== Hoymiles HYS / HAS / HYT (S-Miles Cloud)
HM_API = "https://neapi.hoymiles.com"
HM_AUTH = "https://euapi.hoymiles.com"
HM_LESEN, HM_SCHREIBEN, HM_STATUS = "/pvm-ctl/api/0/dev/setting/read", "/pvm-ctl/api/0/dev/setting/write", "/pvm-ctl/api/0/dev/setting/status"
HM_AKTION = 1013
# Betriebsarten der Hybrid-Wechselrichter in der S-Miles Cloud
HM_EIGEN, HM_SPAR, HM_NOTSTROM, HM_ZWANG_LADEN, HM_ZWANG_ENTLADEN = 1, 2, 3, 5, 6


def hm_rechte_text(meldung: str) -> str:
    return (f"Hoymiles erlaubt diesem Konto das Ändern der Akku-Betriebsart nicht ({meldung or 'keine Rechte'}). "
            "Häufigster Grund: Die Anlage gehört dem Konto des Installateurs. Lass sie dir in S-Miles Installer übertragen "
            "bzw. dich als Eigentümer mit Bedienrechten eintragen – prüfe danach, ob du in der S-Miles-App unter "
            "Anlage › Einstellungen › Batterie die Betriebsart selbst umstellen kannst. Erst dann geht es auch hier.")


def hm_werte(d: dict[str, Any], vorzeichen: float = 1.0) -> dict[str, Any]:
    """S-Miles „count_station_real_data“ → Ladestand, Akku (W, + laden), PV (W, nie negativ), Netz (W).

    - bms_power ist immer ein Betrag; die Richtung steht in flows (in: 10 = Akku ist Ziel → lädt, out: 10 = Akku gibt ab).
    - PV kommt aus reflux_station_data.pv_power. real_power ist die Wechselrichter-Leistung am Hausnetz
      (negativ, wenn er aus dem Netz in den Akku lädt) – also nicht die PV.
    - Ohne Akku-Eintrag in flows: Richtung aus real_power (negativ = lädt), sonst ruht der Akku.
    """
    rf = d.get("reflux_station_data") or {}
    bms = abs(_f(rf.get("bms_power")))
    real = _f(d.get("real_power")) if d.get("real_power") not in (None, "") else None
    pv = _f(rf.get("pv_power")) if rf.get("pv_power") not in (None, "") else None
    richtung = 0
    flows = rf.get("flows")
    if isinstance(flows, list):
        for fl in flows:
            if isinstance(fl, dict) and fl.get("out") == 10:
                richtung = -1
            elif isinstance(fl, dict) and fl.get("in") == 10:
                richtung = 1
    if richtung == 0 and bms > 20:
        if real is not None and abs(real) > 50:
            richtung = 1 if real < 0 else -1
        elif not isinstance(flows, list):
            richtung = 1
    if pv is None and real is not None:
        pv = max(0.0, real + (bms if richtung == 1 else -bms if richtung == -1 else 0.0))
    soc = rf.get("bms_soc")
    return {"soc": _f(soc) if soc not in (None, "") else None, "akku_w": bms * richtung * vorzeichen,
            "pv_w": max(0.0, pv) if pv is not None else None,
            "netz_w": _f(rf.get("grid_power")) if rf.get("grid_power") not in (None, "") else None}


# ---------------------------------------------------------------- Hoymiles: Werte lokal vom DTU (Bibliothek hoymiles-wifi)
def _flach(d: Any, pfad: str = "", out: dict[str, Any] | None = None) -> dict[str, Any]:
    """Verschachtelte Antwort → {"a.b.0.c": wert} (nur Zahlen/Text)."""
    out = {} if out is None else out
    if isinstance(d, dict):
        for k, v in d.items():
            _flach(v, f"{pfad}.{k}" if pfad else str(k), out)
    elif isinstance(d, (list, tuple)):
        for i, v in enumerate(d):
            _flach(v, f"{pfad}.{i}", out)
    elif isinstance(d, (int, float, str)) and not isinstance(d, bool):
        out[pfad] = d
    return out


def _als_dict(msg: Any) -> Any:
    if msg is None or isinstance(msg, (dict, list, int, float, str)):
        return msg
    try:
        from google.protobuf.json_format import MessageToDict

        return MessageToDict(msg, preserving_proto_field_name=True)
    except Exception:  # noqa: BLE001
        return {k: _als_dict(v) for k, v in vars(msg).items() if not k.startswith("_")} if hasattr(msg, "__dict__") else str(msg)


LOKAL_SUCHE = {
    # Feld: (muss enthalten, darf nicht enthalten)
    "soc": (("soc",), ("min", "max", "rev", "reserve", "peak", "limit", "soh", "set")),
    "akku": (("bat",), ("soc", "soh", "temp", "_v", "volt", "_i", "curr", "cap", "energy", "sts", "status", "sn", "ver", "max", "min", "limit", "cnt", "num")),
    "netz": (("grid",), ("_v", "volt", "_i", "curr", "freq", "energy", "sn", "ver", "max", "min", "limit", "sts", "status")),
    "pv": (("pv",), ("_v", "volt", "_i", "curr", "energy", "sn", "ver", "max", "min", "limit", "sts", "status", "num", "cnt")),
}


def lokal_werte(flach: dict[str, Any], felder: dict[str, Any] | None = None) -> dict[str, Any]:
    """Aus den DTU-Rohdaten Ladestand, Akku-Leistung (+ laden), PV und Netz holen.

    felder (optional, aus den Einstellungen): {"soc": "pfad", "akku": "pfad", "akku_faktor": 0.1, "akku_laden_negativ": true, …}
    Ohne Angabe: Feldnamen erraten (soc / bat…p / grid…p / pv…p). „Testen“ zeigt alle Rohdaten zum Nachschauen."""
    felder = felder or {}
    zahlen = {k: _f(v, float("nan")) for k, v in flach.items()}
    zahlen = {k: v for k, v in zahlen.items() if v == v}

    def finden(name: str) -> tuple[str, float] | None:
        pfad = felder.get(name)
        if pfad:
            return (pfad, zahlen[pfad]) if pfad in zahlen else None
        muss, nicht = LOKAL_SUCHE[name]
        kandidaten = []
        for k, v in zahlen.items():
            n = k.lower().split(".")[-1]
            if all(m in n for m in muss) and not any(x in n for x in nicht):
                if name != "soc" and not any(x in n for x in ("p", "power", "pw")):
                    continue
                kandidaten.append((k, v))
        return kandidaten[0] if kandidaten else None

    out: dict[str, Any] = {"felder_gefunden": {}}
    for name in ("soc", "akku", "netz", "pv"):
        r = finden(name)
        if r is None:
            continue
        pfad, v = r
        out["felder_gefunden"][name] = pfad
        faktor = _f(felder.get(f"{name}_faktor"), 0) or None
        if name == "soc":
            v = v * faktor if faktor else (v / 100 if 100 < v <= 10000 else v)
            out["soc"] = max(0.0, min(100.0, v))
        else:
            v = v * (faktor or 1.0)
            if name == "akku":
                out["akku_w"] = -v if felder.get("akku_laden_negativ", True) else v
            elif name == "netz":
                out["netz_w"] = v
            else:
                out["pv_w"] = max(0.0, v)
    return out


class HoymilesLokal:
    """Liest den Hybrid-Wechselrichter lokal über den DTU-Stick (wie die Hoymiles-Toolkit-App) – Steuern bleibt in der Cloud.

    Hersteller-Grenze: schneller als etwa alle 32 s abfragen kann die Cloud-Verbindung des Sticks stören (bei neuer
    Firmware eher 120 s) – deshalb mindestens 35 s."""

    def __init__(self, host: str) -> None:
        self.host = host
        self._dtu: Any = None
        self._kw: dict[str, Any] | None = None
        self.roh: dict[str, Any] = {}
        self.roh_info: dict[str, Any] = {}
        self.stufe = ""

    @staticmethod
    def _als_zahl(v: Any) -> Any:
        """Seriennummern kommen aus Protobuf-JSON als Text („412345…“) – die Bibliothek braucht eine Ganzzahl."""
        if isinstance(v, int) or v is None:
            return v
        t = str(v).strip()
        if t.isdigit():
            return int(t)
        try:
            return int(t, 16)
        except ValueError:
            return v

    @staticmethod
    def _serien(msg: Any, flach: dict[str, Any], ausser: Any = None) -> Any:
        """Seriennummer direkt am Protobuf-Objekt (bleibt Ganzzahl), sonst aus den flachen Daten."""
        for attr in ("serial_number", "dtu_serial_number", "sn", "dtu_sn"):
            v = getattr(msg, attr, None)
            if v not in (None, "", 0) and v != ausser:
                return v
        for k, v in flach.items():
            n = k.lower().split(".")[-1]
            if ("serial" in n or n.endswith("sn")) and v not in (None, "", 0, "0") and v != ausser and str(v) != str(ausser):
                return v
        return None

    @staticmethod
    def _kwargs(fn: Any, werte: dict[str, Any]) -> dict[str, Any]:
        import inspect

        try:
            sig = inspect.signature(fn)
        except (TypeError, ValueError):
            return {}
        out = {}
        for name in sig.parameters:
            n = name.lower()
            if "dtu" in n and "serial" in n and werte.get("dtu"):
                out[name] = HoymilesLokal._als_zahl(werte["dtu"])
            elif "inverter" in n and "serial" in n and werte.get("wr"):
                out[name] = HoymilesLokal._als_zahl(werte["wr"])
        return out

    async def _verbinden(self) -> None:
        try:
            from hoymiles_wifi.dtu import DTU  # Bibliothek wird von Home Assistant aus manifest.json installiert
        except ImportError as err:
            raise GeraetFehler("Bibliothek „hoymiles-wifi“ fehlt – Home Assistant neu starten, sie wird dann installiert") from err
        if self._dtu is None:
            self._dtu = DTU(self.host)
        if self._kw is None:
            werte: dict[str, Any] = {}
            self.stufe = "Stick-Info"
            gi_msg = await self._dtu.async_get_gateway_info()
            if gi_msg is None:
                raise GeraetFehler("Der DTU-Stick antwortet lokal nicht (IP richtig? gleiches Netz?)")
            werte["dtu"] = self._serien(gi_msg, _flach(_als_dict(gi_msg)))
            fn_reg = getattr(self._dtu, "async_get_energy_storage_registry", None)
            if fn_reg is not None:
                self.stufe = "Wechselrichter suchen"
                reg_msg = await fn_reg(**self._kwargs(fn_reg, werte))
                inv = None
                for attr in ("inverters", "inverter", "devices", "storages"):
                    liste = getattr(reg_msg, attr, None)
                    if liste:
                        try:
                            inv = liste[0]
                        except (TypeError, IndexError, KeyError):
                            inv = None
                        break
                werte["wr"] = (self._serien(inv, {}) if inv is not None else None) or self._serien(None, _flach(_als_dict(reg_msg)), werte["dtu"])
            self._kw = werte
            self.roh_info = {"dtu_serial": str(werte.get("dtu")), "wr_serial": str(werte.get("wr"))}

    async def lesen(self) -> dict[str, Any]:
        await self._verbinden()
        fn = self._dtu.async_get_energy_storage_data
        self.stufe = "Daten lesen"
        antwort = await fn(**self._kwargs(fn, self._kw))
        if antwort is None:
            self._kw = None
            raise GeraetFehler("Der DTU-Stick hat lokal nicht geantwortet (IP richtig? Stick unterstützt lokale Daten?)")
        self.roh = _flach(_als_dict(antwort))
        return self.roh

    @staticmethod
    def _modus_objekt(nummer: int) -> Any:
        """Betriebsart für die Bibliothek: passendes Mitglied von BMSWorkingMode (gleiche Nummern wie in der Cloud),
        sonst ein kleines Ersatzobjekt mit .value – die Bibliothek liest nur .value."""
        for modul in ("hoymiles_wifi.hoymiles", "hoymiles_wifi.const", "hoymiles_wifi.dtu", "hoymiles_wifi"):
            try:
                m = __import__(modul, fromlist=["BMSWorkingMode"])
            except ImportError:
                continue
            enum = getattr(m, "BMSWorkingMode", None)
            if enum is None:
                continue
            try:
                for mitglied in enum:
                    if int(getattr(mitglied, "value", -1)) == int(nummer):
                        return mitglied
            except TypeError:
                pass
        return type("Modus", (), {"value": int(nummer), "name": f"MODE_{nummer}"})()

    async def modus_setzen(self, nummer: int, reserve_soc: int | None = None, max_power: float | None = None) -> None:
        """Betriebsart lokal über den DTU-Stick setzen (wie die Hoymiles-Toolkit-App)."""
        await self._verbinden()
        fn = getattr(self._dtu, "async_set_energy_storage_working_mode", None)
        if fn is None:
            raise GeraetFehler("Diese Version von „hoymiles-wifi“ kann die Betriebsart nicht lokal setzen")
        kw = self._kwargs(fn, self._kw or {})
        import inspect

        try:
            namen = list(inspect.signature(fn).parameters)
        except (TypeError, ValueError):
            namen = []
        for n in namen:
            nl = n.lower()
            if "mode" in nl:
                kw[n] = self._modus_objekt(nummer)
            elif "soc" in nl and "rev" in nl and reserve_soc is not None:
                kw[n] = int(reserve_soc)
            elif nl == "max_power" and max_power is not None:
                kw[n] = float(max(0.0, min(100.0, max_power)))
        self.stufe = "Betriebsart setzen"
        antwort = await fn(**kw)
        if antwort is None:
            self._kw = None
            raise GeraetFehler("Der DTU-Stick hat die Betriebsart nicht bestätigt")
        self.letzte_antwort = _flach(_als_dict(antwort))


class HoymilesCloud(Speicher):
    """Hoymiles Hybrid-Wechselrichter HYS-LV, HAS-LV, HYT-HV (und HiBattery) über die S-Miles Cloud.

    Die Wechselrichter haben keine offene lokale Steuer-Schnittstelle; die Betriebsart wird – wie in der S-Miles-App –
    über die Cloud umgestellt (Befehl → Auftragsnummer → Rückmeldung). Deshalb schaltet die Hauszentrale nur, wenn
    sich die Betriebsart wirklich ändert:
    - normal: Eigenverbrauch mit deinem Mindest-Ladestand als Reserve
    - halten: Eigenverbrauch, Reserve = aktueller Ladestand (der Speicher gibt nichts mehr ab, lädt aber Überschuss)
    - laden:  Zwangsladen bis zum Ziel (falls das Gerät es anbietet), sonst Notstrom-Modus mit Reserve = Ziel
    """

    wiederholen_s = 0
    nur_bei_aenderung = True
    lese_intervall = 30.0
    zeitlimit = 60.0

    def __init__(self, cfg: dict[str, Any], umgebung: Any) -> None:
        super().__init__(cfg, umgebung)
        self._token = ""
        self._token_at = 0.0
        self.sid = str(cfg.get("sn") or "").strip()
        self.modi: dict[int, dict[str, Any]] = {}
        self._modi_at = -1e9
        self.schreibrecht: bool | None = None
        self.rechte_meldung = ""
        lh = str(cfg.get("lokal_host") or "").strip()
        self.lokal = HoymilesLokal(lh) if lh else None
        self.lokal_fehler = ""
        self.lokal_steuern = bool(self.lokal is not None and self.cfg.get("lokal_steuern"))
        self.steuer_weg = ""  # „lokal“ oder „cloud“ – womit zuletzt umgeschaltet wurde
        self.steuer_fehler = ""
        self._cloud_at = -1e9
        self._cloud_werte: dict[str, Any] = {}
        if self.lokal is not None:
            self.lese_intervall = max(35.0, _f(cfg.get("lokal_intervall"), 35))

    # -------------------------------------------------------- Verbindung
    # Die S-Miles Cloud kennt mehrere Anmelde-Wege (Web, S-Miles Installer, S-Miles Home, alt). Welcher für ein Konto
    # funktioniert, hängt davon ab, mit welcher App es angelegt wurde – wir probieren sie der Reihe nach.
    PROFILE = (
        ("web", HM_API, {"User-Agent": "HomeAssistant-HoymilesCloud"}),
        ("installer", HM_API, {"User-Agent": "S-Miles Installer/3.7.1", "App-Version": "3.7.1", "X-App-Version": "3.7.1", "X-Client-Type": "mobile"}),
        ("home", HM_AUTH, {"User-Agent": "sma/ad/2.10.0/159/0"}),
    )

    def _kopf(self, profil: dict[str, str] | None = None) -> dict[str, str]:
        k = {"Content-Type": "application/json", "Accept": "application/json", "language": "de-de"}
        k.update(profil if profil is not None else getattr(self, "_profil_kopf", self.PROFILE[0][2]))
        return k

    async def _post(self, url: str, daten: dict[str, Any], token: bool = True, kopf: dict[str, str] | None = None) -> dict[str, Any]:
        s = self.u.http()
        k = self._kopf(kopf)
        if token:
            await self._anmelden()
            k = self._kopf()
            k["Authorization"] = self._token
        try:
            async with s.post(url, json=daten, headers=k, timeout=20, allow_redirects=False) as r:
                if r.status == 401 and token:
                    self._token = ""
                    raise GeraetFehler("Hoymiles: Anmeldung abgelaufen – wird neu versucht")
                if r.status in (301, 302, 307, 308):
                    raise GeraetFehler(f"umgeleitet (HTTP {r.status})")
                if r.status != 200:
                    raise GeraetFehler(f"Hoymiles-Cloud antwortet mit HTTP {r.status}")
                text = await r.text()
        except asyncio.TimeoutError as err:
            raise GeraetFehler("Hoymiles-Cloud antwortet nicht (Zeitüberschreitung) – Internet erreichbar?") from err
        except OSError as err:
            raise GeraetFehler(f"Hoymiles-Cloud nicht erreichbar ({err})") from err
        try:
            return json.loads(text)
        except ValueError as err:
            raise GeraetFehler("Hoymiles-Cloud: unerwartete Antwort (kein JSON)") from err

    @staticmethod
    def _ok(d: dict[str, Any]) -> bool:
        return str(d.get("status")) == "0"

    async def _hash_kandidaten(self, pw: str, salz: str | None) -> list[tuple[str, str]]:
        import base64
        import hashlib

        if salz:
            try:
                from argon2.low_level import Type, hash_secret_raw  # type: ignore[import-not-found]
            except ImportError as err:
                raise GeraetFehler("Für die Hoymiles-Anmeldung fehlt das Python-Paket argon2-cffi – Home Assistant einmal neu starten (es wird dann mitinstalliert)") from err
            try:
                roh = bytes.fromhex(salz) if len(salz) % 2 == 0 else base64.b64decode(salz)
            except ValueError:
                roh = base64.b64decode(salz)
            h = await asyncio.to_thread(hash_secret_raw, secret=pw.encode(), salt=roh, time_cost=3, memory_cost=32768, parallelism=1, hash_len=32, type=Type.ID)
            return [("argon2", h.hex())]
        sha = hashlib.sha256(pw.encode())
        return [("md5.sha256", f"{hashlib.md5(pw.encode()).hexdigest()}.{base64.b64encode(sha.digest()).decode()}"), ("sha256", sha.hexdigest())]  # noqa: S324

    async def _anmelden(self) -> None:
        if self._token and time.monotonic() - self._token_at < 6 * 3600:
            return
        import hashlib

        benutzer, pw = str(self.cfg.get("benutzer") or "").strip(), str(self.cfg.get("passwort") or "")
        if not benutzer or not pw:
            raise GeraetFehler("S-Miles-Zugang fehlt (E-Mail und Passwort)")
        versuche: list[str] = []
        abgelehnt = False
        for name, basis, kopf in self.PROFILE:
            try:
                vor = await self._post(basis + "/iam/pub/3/auth/pre-insp", {"u": benutzer}, token=False, kopf=kopf)
                d = vor.get("data") if isinstance(vor.get("data"), dict) else vor
                if not d.get("n"):
                    versuche.append(f"{name}: {vor.get('message') or 'keine Antwort'}")
                    continue
                for i, (art, ch) in enumerate(await self._hash_kandidaten(pw, d.get("a"))):
                    if i:
                        vor = await self._post(basis + "/iam/pub/3/auth/pre-insp", {"u": benutzer}, token=False, kopf=kopf)
                        d = vor.get("data") if isinstance(vor.get("data"), dict) else vor
                    r = await self._post(basis + "/iam/pub/3/auth/login", {"u": benutzer, "ch": ch, "n": d.get("n")}, token=False, kopf=kopf)
                    if self._ok(r) and (r.get("data") or {}).get("token"):
                        self._token, self._token_at, self._profil_kopf = r["data"]["token"], time.monotonic(), kopf
                        self.werte["anmeldung"] = f"{name}/{art}"
                        return
                    m = str(r.get("message") or r.get("status"))
                    abgelehnt = abgelehnt or "password" in m.lower() or "credential" in m.lower() or str(r.get("status")) == "7"
                    versuche.append(f"{name}/{art}: {m}")
            except GeraetFehler as err:
                if "argon2" in str(err):
                    raise
                versuche.append(f"{name}: {err}")
        # ganz alte Anmeldung (MD5)
        try:
            r = await self._post(HM_API + "/iam/pub/0/auth/login", {"user_name": benutzer, "password": hashlib.md5(pw.encode()).hexdigest()}, token=False, kopf=self.PROFILE[0][2])  # noqa: S324
            if self._ok(r) and (r.get("data") or {}).get("token"):
                self._token, self._token_at, self._profil_kopf = r["data"]["token"], time.monotonic(), self.PROFILE[0][2]
                self.werte["anmeldung"] = "alt/md5"
                return
            versuche.append(f"alt: {r.get('message') or r.get('status')}")
        except GeraetFehler as err:
            versuche.append(f"alt: {err}")
        tipp = ("E-Mail und Passwort genau wie in der S-Miles-App (Groß-/Kleinschreibung, keine Leerzeichen)? "
                "Konten, die nur in „S-Miles Home“ angelegt wurden, brauchen manchmal ein neues Passwort über „Passwort vergessen“ in der App.") if abgelehnt else \
               "Die Hoymiles-Cloud war nicht erreichbar oder hat die Anmeldung nicht angenommen."
        raise GeraetFehler(f"S-Miles-Anmeldung fehlgeschlagen. {tipp} (Versuche: {' · '.join(versuche)[:400]})")

    async def _anlage(self) -> str:
        if self.sid:
            return self.sid
        r = await self._post(HM_API + "/pvm/api/0/station/select_by_page", {"page_size": 50, "page_num": 1})
        liste = (r.get("data") or {}).get("list") or []
        if not liste:
            raise GeraetFehler("In diesem S-Miles-Konto ist keine Anlage zu sehen")
        self.sid = str(liste[0].get("id"))
        self.werte["sn"] = self.sid
        self.werte["anlagen"] = {str(x.get("id")): x.get("name") for x in liste}
        return self.sid

    async def _auftrag(self, url: str, daten: dict[str, Any]) -> dict[str, Any]:
        r = await self._post(HM_API + url, daten)
        if not self._ok(r):
            return r
        auftrag = r.get("data")
        if not isinstance(auftrag, (str, int)):
            return r
        for _ in range(12):
            await asyncio.sleep(2)
            s = await self._post(HM_API + HM_STATUS, {"id": str(auftrag)})
            if not self._ok(s) or not isinstance(s.get("data"), dict) or s["data"].get("code") != 2:
                return s
        return {"status": "timeout", "message": "Wechselrichter hat nicht geantwortet (ist der DTU-Stick online?)"}

    async def _modi_lesen(self) -> None:
        if self.modi and time.monotonic() - self._modi_at < 1800:
            return
        sid = await self._anlage()
        r = await self._auftrag(HM_LESEN, {"action": HM_AKTION, "data": {"sid": int(sid)}})
        d = r.get("data") if isinstance(r.get("data"), dict) else {}
        inhalt = d.get("data") if isinstance(d.get("data"), dict) else None
        if not self._ok(r) or d.get("code") not in (None, 0) or not inhalt:
            self._modi_at = time.monotonic()
            self.schreibrecht = False
            self.rechte_meldung = str(d.get("message") or r.get("message") or "Einstellungen nicht lesbar")
            raise GeraetFehler(hm_rechte_text(self.rechte_meldung))
        self.modi = {int(k[2:]): (v if isinstance(v, dict) else {}) for k, v in (inhalt.get("data") or {}).items() if str(k).startswith("k_") and str(k)[2:].isdigit()}
        self.werte["modus_geraet"] = inhalt.get("mode")
        self.schreibrecht = True
        self._modi_at = time.monotonic()

    # -------------------------------------------------------- Lesen
    async def lesen(self) -> dict[str, Any]:
        if self.lokal is None:
            return await self._cloud_lesen()
        # lokal vom DTU-Stick (alle 35 s), die Cloud nur noch alle 5 min für Betriebsart/Rechte und als Ersatz
        out: dict[str, Any] = {}
        try:
            roh = await self.lokal.lesen()
            felder = self.cfg.get("lokal_felder") if isinstance(self.cfg.get("lokal_felder"), dict) else {}
            lw = lokal_werte(roh, felder)
            out.update({k: v for k, v in lw.items() if k != "felder_gefunden"})
            if "akku_w" in out:
                out["akku_w"] *= self.vorzeichen
            out["quelle"] = "lokal"
            ereignisse = _ere()

            ereignisse.ausgeloest("hoymiles_lesen")
            out["lokal_felder"] = lw["felder_gefunden"]
            out["lokal_roh"] = dict(list(roh.items())[:120])
            self.lokal_fehler = ""
        except GeraetFehler as err:
            self.lokal_fehler = str(err)
        except Exception as err:  # noqa: BLE001
            self.lokal_fehler = f"{self.lokal.stufe or 'lokal'}: {type(err).__name__}: {err}"
            if self.lokal.roh_info:
                self.lokal_fehler += f" (Stick {self.lokal.roh_info.get('dtu_serial')}, Wechselrichter {self.lokal.roh_info.get('wr_serial')})"
            self.lokal._kw = None  # beim nächsten Mal neu suchen
        if time.monotonic() - self._cloud_at > 300 or "soc" not in out:
            try:
                self._cloud_werte = await self._cloud_lesen()
                self._cloud_at = time.monotonic()
            except GeraetFehler:
                if "soc" not in out:
                    raise
        for k, v in self._cloud_werte.items():
            out.setdefault(k, v)
        if self.lokal_steuern:
            out["steuer_weg"] = self.steuer_weg or "lokal"
            if self.steuer_fehler:
                out["steuer_hinweis"] = f"Lokal umschalten ging nicht ({self.steuer_fehler}) – über die Cloud geschaltet"
        if self.lokal_fehler:
            out["hinweis"] = f"Lokal nicht lesbar ({self.lokal_fehler}) – Werte aus der Cloud"
            out["quelle"] = "cloud"
        return out

    async def _cloud_lesen(self) -> dict[str, Any]:
        sid = await self._anlage()
        r = await self._post(HM_API + "/pvm-data/api/0/station/data/count_station_real_data", {"sid": int(sid)})
        if not self._ok(r):
            raise GeraetFehler(f"Hoymiles: {r.get('message') or 'keine Daten'}")
        d = r.get("data") or {}
        rf = d.get("reflux_station_data") or {}
        out = hm_werte(d, self.vorzeichen)
        out["sn"] = sid
        # Die Cloud erneuert diese Werte nur etwa alle 5 Minuten – Alter mitgeben, damit die Anzeige es sagen kann
        stand = str(d.get("last_data_time") or rf.get("last_data_time") or "")
        if stand:
            out["stand"] = stand
        out["roh"] = {"real_power": d.get("real_power"), "last_data_time": stand, **{k: rf.get(k) for k in ("pv_power", "bms_power", "bms_soc", "grid_power", "load_power", "flows")}}
        # Betriebsarten lesen dauert über die Cloud oft 5–20 s – nur ab und zu und nicht bei jedem Lesen warten
        if time.monotonic() - self._modi_at > (1800 if self.modi else 600):
            try:
                await asyncio.wait_for(self._modi_lesen(), 40)
            except asyncio.TimeoutError:
                self.rechte_meldung = "Wechselrichter hat beim Lesen der Betriebsart nicht geantwortet (DTU-Stick online?)"
            except GeraetFehler as err:
                self.rechte_meldung = str(err)
        if self.schreibrecht is not None:
            out["schreibrecht"] = self.schreibrecht
        if self.schreibrecht is not True and self.rechte_meldung:
            out["hinweis"] = self.rechte_meldung
        return out

    # -------------------------------------------------------- Steuern
    async def _schreiben(self, modus: int, daten: dict[str, Any]) -> None:
        await self._modi_lesen()
        sid = await self._anlage()
        werte = {**(self.modi.get(modus) or {}), **daten}
        r = await self._auftrag(HM_SCHREIBEN, {"action": HM_AKTION, "data": {"sid": int(sid), "data": {"mode": modus, "data": werte}}})
        d = r.get("data") if isinstance(r.get("data"), dict) else {}
        if not self._ok(r) or d.get("code") not in (None, 0):
            meldung = str(d.get("message") or r.get("message") or "abgelehnt")
            if "dto" in meldung.lower() or "permission" in meldung.lower() or "auth" in meldung.lower():
                raise GeraetFehler(hm_rechte_text(meldung))
            raise GeraetFehler(f"Hoymiles hat die Betriebsart nicht übernommen: {meldung}")
        self.modi[modus] = werte
        self.werte["modus_geraet"] = modus

    async def _lokal_schreiben(self, modus: int, reserve: int, max_power: float | None = None) -> bool:
        """True, wenn der DTU-Stick die Betriebsart lokal übernommen hat – sonst übernimmt die Cloud."""
        if not self.lokal_steuern or self.lokal is None:
            return False
        try:
            await asyncio.wait_for(self.lokal.modus_setzen(modus, reserve, max_power), 30)
        except Exception as err:  # noqa: BLE001 – lokal darf nie das Umschalten verhindern
            self.steuer_fehler = f"{type(err).__name__}: {err}" if not isinstance(err, GeraetFehler) else str(err)
            self.lokal._kw = None
            return False
        self.steuer_fehler = ""
        self.steuer_weg = "lokal"
        self.werte["modus_geraet"] = modus
        self.modi[modus] = {**(self.modi.get(modus) or {}), "reserve_soc": reserve, **({"max_power": max_power} if max_power is not None else {})}
        return True

    async def modus(self, aktion: str, ziel_soc: float | None) -> None:
        mind = int(max(0.0, min(90.0, _f(self.cfg.get("min_soc"), 10))))
        soc = int(round(_f(self.werte.get("soc"), mind)))
        if self.lokal_steuern:
            if aktion == "normal":
                ok = await self._lokal_schreiben(HM_EIGEN, mind)
            elif aktion == "halten":
                ok = await self._lokal_schreiben(HM_EIGEN, max(mind, min(100, soc)))
            else:
                ziel = int(max(mind, min(100.0, ziel_soc if ziel_soc is not None else 100)))
                proz = max(10.0, min(100.0, _f(self.cfg.get("lade_prozent"), 100)))
                ok = await self._lokal_schreiben(HM_ZWANG_LADEN, ziel, proz) or await self._lokal_schreiben(HM_NOTSTROM, ziel)
            if ok:
                return
        self.steuer_weg = "cloud"
        if aktion == "normal":
            await self._schreiben(HM_EIGEN, {"reserve_soc": mind})
        elif aktion == "halten":
            await self._schreiben(HM_EIGEN, {"reserve_soc": max(mind, min(100, soc))})
        else:
            ziel = int(max(mind, min(100.0, ziel_soc if ziel_soc is not None else 100)))
            await self._modi_lesen()
            if HM_ZWANG_LADEN in self.modi:
                proz = max(10.0, min(100.0, _f(self.cfg.get("lade_prozent"), 100)))
                await self._schreiben(HM_ZWANG_LADEN, {"reserve_soc": ziel, "max_power": proz})
            else:
                await self._schreiben(HM_NOTSTROM, {"reserve_soc": ziel})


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
    "hoymiles_cloud": HoymilesCloud,
    "eigen": EigeneRegister,
}


async def mit_zeitlimit(coro: Any, s: float = 12.0) -> Any:  # noqa: D103
    try:
        return await asyncio.wait_for(coro, s)
    except asyncio.TimeoutError as err:
        raise GeraetFehler("Zeitüberschreitung") from err
    except ModbusFehler as err:
        raise GeraetFehler(str(err)) from err
