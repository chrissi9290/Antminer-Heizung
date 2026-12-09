"""Wallboxen direkt ansprechen – ohne fremde Integration.

Jede Wallbox liefert: Leistung (W), ob ein Auto steckt, ob geladen wird, eingestellter Strom und Phasen.
Gesteuert wird nur über den Ladestrom (A) und – wenn die Box es kann – die Umschaltung 1 ↔ 3 Phasen.
Strom 0 = Laden pausieren.

- go-e Charger (HOMEfix/HOME+/Gemini, API v2 über HTTP – „HTTP API v2“ in der go-e-App einschalten)
- KEBA KeContact P30 c/x (UDP-Port 7090 – im Gerät per DIP-Schalter „UDP/SmartHome“ einschalten)
- Alfen Eve (Modbus TCP – im ACE Service Installer „Active Load Balancing / EMS: Modbus TCP/IP“)
- openWB (Software 2.x, Modbus TCP Port 1502, Ladepunkt 1 …)
- Easee (Cloud-API mit Easee-Zugang)

Registerangaben folgen den Herstellerunterlagen bzw. den erprobten Treibern des Open-Source-Projekts evcc.
"""

from __future__ import annotations

import asyncio
import json
import time
from typing import Any

from .modbus import ModbusClient
from .speicher import GeraetFehler


def _f(v: Any, d: float = 0.0) -> float:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return d
    return x if x == x else d


class Wallbox:
    kann_phasen = False
    wiederholen_s = 0.0  # Befehl regelmäßig erneuern (Ausfallsicherung im Gerät)
    lese_intervall = 5.0

    def __init__(self, cfg: dict[str, Any], umgebung: Any) -> None:
        self.cfg = cfg
        self.u = umgebung
        self.host = str(cfg.get("host") or "").strip()
        self.werte: dict[str, Any] = {}

    async def lesen(self) -> dict[str, Any]:
        """{"w": Leistung, "auto": steckt, "laedt": bool, "a": Strom-Vorgabe, "phasen": 1|3, "kwh": Zähler}"""
        raise NotImplementedError

    async def strom(self, ampere: float) -> None:
        raise NotImplementedError

    async def phasen(self, n: int) -> None:
        raise GeraetFehler("Diese Wallbox kann die Phasen nicht umschalten")

    async def schliessen(self) -> None:
        return None


# ---------------------------------------------------------------------- go-e (API v2)
class GoE(Wallbox):
    kann_phasen = True

    async def _get(self, pfad: str) -> dict[str, Any]:
        s = self.u.http()
        async with s.get(f"http://{self.host}{pfad}", timeout=6) as r:
            if r.status != 200:
                raise GeraetFehler(f"go-e antwortet mit HTTP {r.status} – „HTTP API v2“ in der go-e-App eingeschaltet?")
            return json.loads(await r.text())

    async def lesen(self) -> dict[str, Any]:
        d = await self._get("/api/status?filter=car,amp,frc,psm,nrg,wh,eto,alw")
        nrg = d.get("nrg") or []
        car = int(_f(d.get("car")))
        return {
            "w": _f(nrg[11]) if len(nrg) > 11 else 0.0, "auto": car in (2, 3, 4), "laedt": car == 2,
            "a": _f(d.get("amp")), "phasen": 1 if int(_f(d.get("psm"), 2)) == 1 else 3,
            "kwh": _f(d.get("eto")) / 1000 if d.get("eto") is not None else None, "frei": int(_f(d.get("frc"))) != 1,
        }

    async def _set(self, **kw: Any) -> None:
        q = "&".join(f"{k}={v}" for k, v in kw.items())
        d = await self._get(f"/api/set?{q}")
        for k in kw:
            if d.get(k) not in (True, None):
                raise GeraetFehler(f"go-e: {k} nicht übernommen ({d.get(k)})")

    async def strom(self, ampere: float) -> None:
        if ampere < 1:
            await self._set(frc=1)  # 1 = Laden aus
        else:
            await self._set(amp=int(ampere), frc=2)  # 2 = Laden an

    async def phasen(self, n: int) -> None:
        await self._set(psm=1 if n == 1 else 2)


# ---------------------------------------------------------------------- KEBA (UDP 7090)
class Keba(Wallbox):
    lese_intervall = 6.0

    async def _udp(self, befehl: str, antwort: bool = True) -> dict[str, Any] | str:
        loop = asyncio.get_running_loop()
        fertig: asyncio.Future = loop.create_future()

        class P(asyncio.DatagramProtocol):
            def datagram_received(self, data: bytes, addr: Any) -> None:  # noqa: ARG002
                if not fertig.done():
                    fertig.set_result(data.decode(errors="replace"))

            def error_received(self, exc: Exception) -> None:
                if not fertig.done():
                    fertig.set_exception(exc)

        try:
            tr, _ = await loop.create_datagram_endpoint(P, local_addr=("0.0.0.0", 7090), remote_addr=(self.host, 7090))
        except OSError:
            tr, _ = await loop.create_datagram_endpoint(P, remote_addr=(self.host, 7090))
        try:
            tr.sendto(befehl.encode())
            text = await asyncio.wait_for(fertig, 4)
        except asyncio.TimeoutError as err:
            raise GeraetFehler("KEBA antwortet nicht – UDP (DIP-Schalter „SmartHome“) eingeschaltet, Port 7090 frei?") from err
        finally:
            tr.close()
        await asyncio.sleep(0.15)  # KEBA braucht Pausen zwischen Befehlen
        if not antwort:
            return text
        try:
            return json.loads(text)
        except ValueError:
            return text

    async def lesen(self) -> dict[str, Any]:
        r2 = await self._udp("report 2")
        r3 = await self._udp("report 3")
        if not isinstance(r2, dict) or not isinstance(r3, dict):
            raise GeraetFehler("KEBA: unerwartete Antwort")
        return {"w": _f(r3.get("P")) / 1000, "auto": int(_f(r2.get("Plug"))) >= 5, "laedt": int(_f(r2.get("State"))) == 3,
                "a": _f(r2.get("Curr user"), _f(r2.get("Max curr"))) / 1000, "phasen": 3, "kwh": _f(r3.get("E total")) / 10000 if r3.get("E total") is not None else None}

    async def strom(self, ampere: float) -> None:
        if ampere < 1:
            await self._udp("ena 0", antwort=False)
        else:
            await self._udp(f"curr {int(ampere * 1000)}", antwort=False)
            await self._udp("ena 1", antwort=False)


# ---------------------------------------------------------------------- Modbus-Grundlage
class _MbWallbox(Wallbox):
    port_standard = 502
    unit_standard = 1

    def __init__(self, cfg: dict[str, Any], umgebung: Any) -> None:
        super().__init__(cfg, umgebung)
        self.unit = int(_f(cfg.get("unit"), self.unit_standard))
        self.mb = ModbusClient(self.host, int(_f(cfg.get("port"), self.port_standard)))

    async def schliessen(self) -> None:
        await self.mb.schliessen()


class Alfen(_MbWallbox):
    """Alfen Eve Single/Double Pro-line. Die Strom-Vorgabe muss regelmäßig erneuert werden (sonst Rückfall auf den Sicherheitsstrom)."""

    kann_phasen = True
    wiederholen_s = 30.0

    async def lesen(self) -> dict[str, Any]:
        w = await self.mb.wert(self.unit, 344, "f32")
        regs = await self.mb.lesen(self.unit, 1201, 5)
        status = b"".join(r.to_bytes(2, "big") for r in regs).decode(errors="ignore").strip("\x00 ")
        a = await self.mb.wert(self.unit, 1210, "f32")
        ph = await self.mb.wert(self.unit, 1215, "u16")
        e = await self.mb.wert(self.unit, 374, "f64")
        return {"w": _f(w), "auto": status[:1] in ("B", "C", "D"), "laedt": status[:1] in ("C", "D"),
                "a": _f(a), "phasen": 1 if int(_f(ph, 3)) == 1 else 3, "kwh": _f(e) / 1000 if e else None, "status": status}

    async def strom(self, ampere: float) -> None:
        await self.mb.schreiben(self.unit, 1210, float(ampere if ampere >= 1 else 0), "f32", mehrfach=True)

    async def phasen(self, n: int) -> None:
        await self.mb.schreiben(self.unit, 1215, 1 if n == 1 else 3, "u16")


class OpenWB2(_MbWallbox):
    """openWB mit Software 2.x: Modbus TCP Port 1502, Ladepunkt n → Register + (n−1)·100."""

    kann_phasen = True
    port_standard = 1502
    wiederholen_s = 20.0

    def __init__(self, cfg: dict[str, Any], umgebung: Any) -> None:
        super().__init__(cfg, umgebung)
        self.basis = (max(1, int(_f(cfg.get("ladepunkt"), 1))) - 1) * 100

    async def lesen(self) -> dict[str, Any]:
        b = self.basis
        w = await self.mb.wert(self.unit, b + 10100, "i32", "input")
        e = await self.mb.wert(self.unit, b + 10102, "i32", "input")
        steckt = await self.mb.wert(self.unit, b + 10114, "u16", "input")
        laedt = await self.mb.wert(self.unit, b + 10115, "u16", "input")
        a = await self.mb.wert(self.unit, b + 10116, "u16", "input")
        return {"w": _f(w), "auto": int(_f(steckt)) == 1, "laedt": int(_f(laedt)) == 1, "a": _f(a) / 100,
                "phasen": int(_f(self.werte.get("phasen"), 3)), "kwh": _f(e) / 1000 if e is not None else None}

    async def strom(self, ampere: float) -> None:
        await self.mb.schreiben(self.unit, self.basis + 10190, 1, "u16")  # Lebenszeichen
        await self.mb.schreiben(self.unit, self.basis + 10171, int(ampere * 100) if ampere >= 1 else 0, "u16")

    async def phasen(self, n: int) -> None:
        await self.mb.schreiben(self.unit, self.basis + 10180, 1 if n == 1 else 3, "u16")
        await self.mb.schreiben(self.unit, self.basis + 10181, 1, "u16")
        self.werte["phasen"] = 1 if n == 1 else 3


# ---------------------------------------------------------------------- Easee (Cloud)
class Easee(Wallbox):
    lese_intervall = 20.0

    def __init__(self, cfg: dict[str, Any], umgebung: Any) -> None:
        super().__init__(cfg, umgebung)
        self._token = ""
        self._token_at = 0.0
        self.id = str(cfg.get("sn") or "").strip()

    async def _req(self, methode: str, pfad: str, daten: Any = None, token: bool = True) -> Any:
        s = self.u.http()
        kopf = {"Accept": "application/json", "Content-Type": "application/json"}
        if token:
            await self._anmelden()
            kopf["Authorization"] = f"Bearer {self._token}"
        async with s.request(methode, "https://api.easee.com" + pfad, json=daten, headers=kopf, timeout=15) as r:
            if r.status == 401 and token:
                self._token = ""
                raise GeraetFehler("Easee: Anmeldung abgelaufen – wird neu versucht")
            if r.status >= 400:
                raise GeraetFehler(f"Easee antwortet mit HTTP {r.status}")
            t = await r.text()
            return json.loads(t) if t else {}

    async def _anmelden(self) -> None:
        if self._token and time.monotonic() - self._token_at < 3000:
            return
        d = await self._req("POST", "/api/accounts/login", {"userName": self.cfg.get("benutzer"), "password": self.cfg.get("passwort")}, token=False)
        if not d.get("accessToken"):
            raise GeraetFehler("Easee-Anmeldung abgelehnt")
        self._token, self._token_at = d["accessToken"], time.monotonic()

    async def lesen(self) -> dict[str, Any]:
        if not self.id:
            raise GeraetFehler("Easee: Seriennummer der Wallbox (EH……) fehlt")
        d = await self._req("GET", f"/api/chargers/{self.id}/state")
        modus = int(_f(d.get("chargerOpMode")))  # 1 frei, 2 wartet, 3 lädt, 4 fertig, 6 bereit
        return {"w": _f(d.get("totalPower")) * 1000, "auto": modus in (2, 3, 4, 6), "laedt": modus == 3,
                "a": _f(d.get("dynamicChargerCurrent")), "phasen": 3, "kwh": _f(d.get("lifetimeEnergy")) or None}

    async def strom(self, ampere: float) -> None:
        await self._req("POST", f"/api/chargers/{self.id}/settings", {"dynamicChargerCurrent": float(ampere if ampere >= 1 else 0)})


WALLBOXEN: dict[str, type[Wallbox]] = {"goe": GoE, "keba": Keba, "alfen": Alfen, "openwb2": OpenWB2, "easee": Easee}


# ---------------------------------------------------------------------- Regelung (ohne Geräte – testbar)
class WbRegler:
    """Entscheidet Strom und Phasen aus dem Überschuss. Modi: aus | pv | minpv | schnell.

    Überschuss = Einspeisung + was die Box gerade lädt (+ ggf. was der Hausspeicher lädt, wenn die Wallbox Vorrang hat).
    Start erst nach 1 Minute genug Überschuss, Stopp nach 3 Minuten zu wenig; Phasenwechsel frühestens alle 5 Minuten.
    """

    def __init__(self) -> None:
        self.an = False
        self.phasen = 3
        self._ueber_at: float | None = None
        self._unter_at: float | None = None
        self._ph_at = 0.0
        self.grund = ""

    def schritt(self, modus: str, ueberschuss_w: float, cfg: dict[str, Any], jetzt: float, kann_phasen: bool, phasen_ist: int | None = None) -> tuple[float, int]:
        min_a, max_a = max(6.0, _f(cfg.get("min_a"), 6)), max(6.0, min(32.0, _f(cfg.get("max_a"), 16)))
        ph_max = 1 if int(_f(cfg.get("phasen_max"), 3)) == 1 else 3
        if phasen_ist in (1, 3) and not kann_phasen:
            self.phasen = phasen_ist
        if not kann_phasen:
            self.phasen = ph_max if phasen_ist not in (1, 3) else phasen_ist
        v = 230.0
        if modus == "aus":
            self.an, self.grund = False, "aus"
            return 0.0, self.phasen
        if modus == "schnell":
            if kann_phasen and self.phasen != ph_max and jetzt - self._ph_at > 300:
                self.phasen, self._ph_at = ph_max, jetzt
            self.an, self.grund = True, "Schnellladen"
            return max_a, self.phasen
        # Phasen nach Überschuss (nur pv/minpv)
        if kann_phasen and ph_max == 3 and jetzt - self._ph_at > 300:
            if self.phasen == 1 and ueberschuss_w > min_a * v * 3 + 300:
                self.phasen, self._ph_at = 3, jetzt
            elif self.phasen == 3 and ueberschuss_w < min_a * v * 3 - 200:
                self.phasen, self._ph_at = 1, jetzt
        a = ueberschuss_w / (v * self.phasen)
        if modus == "minpv":
            self.an = True
            self.grund = "Mindeststrom + Überschuss"
            return max(min_a, min(max_a, a)), self.phasen
        # pv: nur Überschuss, mit Verzögerung an/aus
        if a >= min_a:
            self._unter_at = None
            self._ueber_at = self._ueber_at or jetzt
            if not self.an and jetzt - self._ueber_at >= 60:
                self.an = True
        else:
            self._ueber_at = None
            self._unter_at = self._unter_at or jetzt
            if self.an and jetzt - self._unter_at >= 180:
                self.an = False
        if not self.an:
            self.grund = "wartet auf Überschuss" if ueberschuss_w > 200 else "kein Überschuss"
            return 0.0, self.phasen
        self.grund = "PV-Überschuss"
        return max(min_a, min(max_a, a)), self.phasen
