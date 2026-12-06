"""Geräte-Manager: hält die direkt angebundenen Geräte, liest sie regelmäßig, steuert die Speicher.

Unabhängig von Home Assistant: Die Umgebung (HTTP, MQTT, Werte veröffentlichen, Netzleistung) kommt von außen.
In Home Assistant erscheinen die Werte als sensor.hauszentrale_<gerät>_<wert> bzw. switch.hauszentrale_<gerät>_<nr>
und lassen sich wie jede andere Entität zuordnen.

Regelung für Speicher mit Leistungsvorgabe (Zendure, Marstek, Hoymiles, SMA Storage):
- normal: Nulleinspeisung – Netzbezug wird aus dem Speicher gedeckt, Überschuss geladen (oder Geräte-Automatik)
- halten: nur Überschuss laden, nicht entladen
- laden:  mit voller Leistung aus dem Netz laden bis zum Ziel
"""

from __future__ import annotations

import asyncio
import logging
import re
import time
from typing import Any, Callable

from .klein import KLEIN
from .speicher import TREIBER, GeraetFehler, mit_zeitlimit
from .wallbox import WALLBOXEN, WbRegler
from .wp import WAERMEPUMPEN_DIREKT

ARTEN = {"speicher": TREIBER, "klein": KLEIN, "wallbox": WALLBOXEN, "wp": WAERMEPUMPEN_DIREKT}
WB_MODI = ("aus", "pv", "minpv", "schnell")

_LOGGER = logging.getLogger(__name__)


def _f(v: Any, d: float = 0.0) -> float:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return d
    return x if x == x else d


def slug(s: str) -> str:
    s = s.lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")[:30] or "geraet"


def geraete_pruefen(value: Any) -> list[dict[str, Any]]:
    """Geräteliste aus den Einstellungen prüfen."""
    if not isinstance(value, list):
        raise ValueError("Geräte: Liste erwartet")
    out, ids = [], set()
    for g in value[:20]:
        if not isinstance(g, dict):
            continue
        art = str(g.get("art") or "speicher")
        treiber = str(g.get("treiber") or "")
        if art not in ARTEN:
            continue
        if treiber not in ARTEN[art]:
            raise ValueError(f"Treiber „{treiber}“ ({art}) unbekannt")
        gid = slug(str(g.get("id") or g.get("name") or treiber))
        while gid in ids:
            gid += "_2"
        ids.add(gid)
        host = str(g.get("host") or "").strip()
        if host and not re.fullmatch(r"[A-Za-z0-9.\-:\[\]]{1,80}", host):
            raise ValueError(f"Adresse „{host}“ ungültig")
        x = {
            "id": gid, "art": art, "treiber": treiber, "katalog": str(g.get("katalog") or "")[:40], "name": str(g.get("name") or gid)[:60],
            "host": host, "port": int(_f(g.get("port"), 502 if art == "speicher" else 80)), "unit": int(_f(g.get("unit"), 1)),
            "rtu": bool(g.get("rtu")), "sn": str(g.get("sn") or "").strip()[:40], "modell_variante": str(g.get("modell_variante") or "")[:10],
            "max_lade_w": max(50.0, min(50000.0, _f(g.get("max_lade_w"), 2500))), "max_entlade_w": max(50.0, min(50000.0, _f(g.get("max_entlade_w"), 2500))),
            "kap_kwh": max(0.0, min(500.0, _f(g.get("kap_kwh"), 0))), "min_soc": max(0.0, min(90.0, _f(g.get("min_soc"), 10))),
            "vorzeichen_umkehren": bool(g.get("vorzeichen_umkehren")), "steuern": bool(g.get("steuern")),
            "normal_selbst": bool(g.get("normal_selbst", True)), "ziel_netz_w": max(-500.0, min(500.0, _f(g.get("ziel_netz_w"), 20))),
            "benutzer": str(g.get("benutzer") or "")[:40], "passwort": str(g.get("passwort") or "")[:80],
            "sensoren": str(g.get("sensoren") or "")[:300], "schalter": str(g.get("schalter") or "")[:300],
            "register": g.get("register") if isinstance(g.get("register"), dict) else {},
            "aktiv": bool(g.get("aktiv", True)),
            # Speicher mit mehreren: Rangfolge (1 = zuerst), Zwangsladen-Leistung (Hoymiles, %)
            "prio": int(max(1, min(9, _f(g.get("prio"), 1)))), "lade_prozent": max(10.0, min(100.0, _f(g.get("lade_prozent"), 100))),
            # Wallbox
            "ladepunkt": int(max(1, min(8, _f(g.get("ladepunkt"), 1)))), "min_a": max(6.0, min(16.0, _f(g.get("min_a"), 6))),
            "max_a": max(6.0, min(32.0, _f(g.get("max_a"), 16))), "phasen_max": 1 if int(_f(g.get("phasen_max"), 3)) == 1 else 3,
            "wb_modus": str(g.get("wb_modus") or "pv") if str(g.get("wb_modus") or "pv") in WB_MODI else "pv",
            "vorrang_ab_soc": max(0.0, min(101.0, _f(g.get("vorrang_ab_soc"), 101))), "reserve_w": max(0.0, min(5000.0, _f(g.get("reserve_w"), 0))),
            # Wärmepumpe
            "ueberschuss_negativ": bool(g.get("ueberschuss_negativ")), "sg_ab_w": max(0.0, min(20000.0, _f(g.get("sg_ab_w"), 1500))),
        }
        if art == "wallbox" and x["min_a"] > x["max_a"]:
            x["min_a"] = x["max_a"]
        out.append(x)
    return out


def anteil_info(g: Any) -> dict[str, Any]:
    c = g.cfg
    return {"id": c["id"], "soc": _f(g.werte.get("soc"), 50), "kap": max(0.5, _f(c.get("kap_kwh"), 0) or 2.0), "min": _f(c.get("min_soc"), 10),
            "max_lade": g.t.max_lade, "max_entlade": g.t.max_entlade, "prio": int(_f(c.get("prio"), 1))}


def aufteilen(gesamt: float, liste: list[dict[str, Any]]) -> dict[str, float]:
    """Gesamt-Sollwert (+ entladen, − laden) klug auf mehrere Speicher verteilen – ohne dass sie gegeneinander arbeiten.

    Nach Rangfolge (1 zuerst); innerhalb einer Rangstufe nach verfügbarer Energie (Entladen) bzw. freiem Platz (Laden),
    jeweils begrenzt durch die Höchstleistung des Geräts.
    """
    out = {x["id"]: 0.0 for x in liste}
    rest = abs(gesamt)
    if rest < 1 or not liste:
        return out
    entladen = gesamt > 0
    for prio in sorted({x["prio"] for x in liste}):
        stufe = [x for x in liste if x["prio"] == prio]
        offen = list(stufe)
        while rest > 1 and offen:
            gew = {}
            for x in offen:
                if entladen:
                    gew[x["id"]] = max(0.0, x["soc"] - x["min"]) * x["kap"]
                else:
                    gew[x["id"]] = max(0.0, 100.0 - x["soc"]) * x["kap"]
            summe = sum(gew.values())
            if summe <= 0:
                break
            voll = []
            verteilt = 0.0
            for x in offen:
                grenze = (x["max_entlade"] if entladen else x["max_lade"]) - out[x["id"]]
                teil = rest * gew[x["id"]] / summe
                if teil >= grenze:
                    teil = grenze
                    voll.append(x)
                out[x["id"]] += teil
                verteilt += teil
            rest -= verteilt
            offen = [x for x in offen if x not in voll and gew[x["id"]] > 0]
            if not voll:
                break
    vz = 1.0 if entladen else -1.0
    return {k: round(v * vz, 1) for k, v in out.items()}


class Umgebung:  # noqa: D101
    """Was die Geräte von außen brauchen. In Home Assistant von ha_umgebung() gefüllt; in Tests ersetzt."""

    def __init__(self, http: Callable[[], Any], mqtt_abo: Callable[..., Any] | None = None, mqtt_senden: Callable[..., Any] | None = None,
                 setzen: Callable[[str, Any, dict[str, Any]], None] | None = None, netz_w: Callable[[], float | None] | None = None,
                 darf_steuern: Callable[[], bool] | None = None) -> None:
        self.http = http
        self.darf_steuern = darf_steuern or (lambda: True)
        self._abo, self._senden = mqtt_abo, mqtt_senden
        self.setzen = setzen or (lambda eid, v, a: None)
        self.netz_w = netz_w or (lambda: None)
        self.akku_soc: Callable[[], float | None] = lambda: None  # Hausspeicher, falls nicht direkt angebunden
        self.akku_lade_w: Callable[[], float] = lambda: 0.0

    async def mqtt_abo(self, thema: str, cb: Callable[[str], None]) -> Callable[[], None]:
        if not self._abo:
            raise GeraetFehler("MQTT ist nicht eingerichtet (z. B. Mosquitto-Broker in Home Assistant hinzufügen)")
        return await self._abo(thema, cb)

    async def mqtt_senden(self, thema: str, payload: str) -> None:
        if not self._senden:
            raise GeraetFehler("MQTT ist nicht eingerichtet")
        await self._senden(thema, payload)


class Geraet:
    def __init__(self, cfg: dict[str, Any], u: Umgebung) -> None:
        self.cfg = cfg
        self.u = u
        self.art = cfg["art"]
        self.t = ARTEN[self.art][cfg["treiber"]](cfg, u)
        self.wb = WbRegler() if self.art == "wallbox" else None
        self.wb_a: float | None = None
        self.wb_ph: int | None = None
        self.wp_stufe: int | None = None
        self.wp_ueber: float | None = None
        self.werte: dict[str, Any] = {}
        self.schalter: dict[str, bool] = {}
        self.fehler = ""
        self.ok_at = 0.0
        self.gelesen_at = 0.0
        # Steuerung (Speicher)
        self.aktion = ""
        self.ziel: float | None = None
        self.sollwert = 0.0
        self.gesendet_at = 0.0
        self.gesendet: Any = None
        self.selbst_aktiv = False

    def intervall(self) -> float:
        li = getattr(self.t, "lese_intervall", 0)
        if li:
            return float(li)
        if self.art == "wp":
            return 5.0
        if self.art == "speicher" and getattr(self.t, "steuerung", "") == "sollwert" and self.cfg.get("steuern"):
            return 4.0
        return 10.0

    async def lesen(self) -> None:
        self.gelesen_at = time.monotonic()
        try:
            r = await mit_zeitlimit(self.t.lesen(), float(getattr(self.t, "zeitlimit", 12.0)))
        except (GeraetFehler, OSError, RuntimeError, ValueError) as err:
            self.fehler = str(err) or type(err).__name__
            return
        except Exception as err:  # noqa: BLE001
            self.fehler = f"{type(err).__name__}: {err}"
            _LOGGER.debug("Gerät %s: Lesen fehlgeschlagen", self.cfg["id"], exc_info=True)
            return
        self.fehler = ""
        self.ok_at = time.monotonic()
        if self.art in ("speicher", "wallbox", "wp"):
            self.werte = {k: v for k, v in r.items() if v is not None}
            if hasattr(self.t, "werte"):
                self.t.werte.update(self.werte)
        else:
            self.werte = dict(r.get("werte") or {})
            self.schalter = dict(r.get("schalter") or {})

    def veroeffentlichen(self) -> None:
        gid = self.cfg["id"]
        basis = {"friendly_name_prefix": self.cfg["name"], "quelle": "Hauszentrale (direkt)"}
        verfuegbar = not self.fehler or time.monotonic() - self.ok_at < 60
        if self.art == "speicher":
            for key, einheit, name, klasse in (("soc", "%", "Ladestand", "battery"), ("akku_w", "W", "Leistung (+ laden)", "power"), ("pv_w", "W", "PV", "power")):
                if key in self.werte or key in ("soc", "akku_w"):
                    v = self.werte.get(key)
                    self.u.setzen(f"sensor.hauszentrale_{gid}_{'leistung' if key == 'akku_w' else 'pv' if key == 'pv_w' else 'soc'}",
                                  round(v, 1) if isinstance(v, (int, float)) and verfuegbar else "unavailable",
                                  {**basis, "unit_of_measurement": einheit, "device_class": klasse, "state_class": "measurement", "friendly_name": f"{self.cfg['name']} {name}"})
        elif self.art in ("wallbox", "wp"):
            felder = [("w", "W", "Leistung", "power", "leistung")]
            if self.art == "wallbox":
                felder += [("a", "A", "Ladestrom", "current", "strom"), ("kwh", "kWh", "Zähler", "energy", "energie")]
            for key, einheit, name, klasse, suffix in felder:
                if key not in self.werte and key != "w":
                    continue
                v = self.werte.get(key)
                attrs = {**basis, "unit_of_measurement": einheit, "device_class": klasse, "friendly_name": f"{self.cfg['name']} {name}",
                         "state_class": "total_increasing" if klasse == "energy" else "measurement"}
                self.u.setzen(f"sensor.hauszentrale_{gid}_{suffix}", round(v, 2) if isinstance(v, (int, float)) and verfuegbar else "unavailable", attrs)
        else:
            for key, (v, einheit) in self.werte.items():
                attrs = {**basis, "unit_of_measurement": einheit, "friendly_name": f"{self.cfg['name']} {key}"}
                if einheit == "W":
                    attrs.update({"device_class": "power", "state_class": "measurement"})
                elif einheit == "kWh":
                    attrs.update({"device_class": "energy", "state_class": "total_increasing"})
                elif einheit == "°C":
                    attrs.update({"device_class": "temperature", "state_class": "measurement"})
                self.u.setzen(f"sensor.hauszentrale_{gid}_{slug(key)}", round(v, 3) if verfuegbar else "unavailable", attrs)
            for nr, an in self.schalter.items():
                self.u.setzen(f"switch.hauszentrale_{gid}_{slug(nr)}", ("on" if an else "off") if verfuegbar else "unavailable", {**basis, "friendly_name": f"{self.cfg['name']} Schalter {nr}"})


class GeraeteManager:
    def __init__(self, umgebung: Umgebung) -> None:
        self.u = umgebung
        self.geraete: dict[str, Geraet] = {}
        self._cfg_sig = ""
        self._task: asyncio.Task | None = None
        self.speicher_aktion = "normal"
        self.speicher_ziel: float | None = None
        self.protokoll: list[str] = []

    # ------------------------------------------------------------ Konfiguration
    async def setzen(self, liste: list[dict[str, Any]]) -> None:
        sig = repr(liste)
        if sig == self._cfg_sig:
            return
        self._cfg_sig = sig
        alt = self.geraete
        self.geraete = {}
        for cfg in liste:
            if not cfg.get("aktiv", True):
                continue
            try:
                self.geraete[cfg["id"]] = Geraet(cfg, self.u)
            except Exception:  # noqa: BLE001
                _LOGGER.warning("Gerät %s konnte nicht angelegt werden", cfg.get("id"), exc_info=True)
        for g in alt.values():
            try:
                await g.t.schliessen()
            except Exception:  # noqa: BLE001
                pass
        for gid, g in alt.items():
            if gid not in self.geraete:
                for eid in self._entitaeten(g):
                    self.u.setzen(eid, None, {})

    @staticmethod
    def _entitaeten(g: Geraet) -> list[str]:
        gid = g.cfg["id"]
        if g.art == "speicher":
            return [f"sensor.hauszentrale_{gid}_soc", f"sensor.hauszentrale_{gid}_leistung", f"sensor.hauszentrale_{gid}_pv"]
        if g.art == "wallbox":
            return [f"sensor.hauszentrale_{gid}_leistung", f"sensor.hauszentrale_{gid}_strom", f"sensor.hauszentrale_{gid}_energie"]
        if g.art == "wp":
            return [f"sensor.hauszentrale_{gid}_leistung"]
        return [f"sensor.hauszentrale_{gid}_{slug(k)}" for k in g.werte] + [f"switch.hauszentrale_{gid}_{slug(n)}" for n in g.schalter]

    def starten(self, erstellen: Callable[[Any], asyncio.Task]) -> None:
        if self._task is None or self._task.done():
            self._task = erstellen(self._schleife())

    async def stoppen(self) -> None:
        if self._task:
            self._task.cancel()
            self._task = None
        for g in self.geraete.values():
            try:
                await g.t.schliessen()
            except Exception:  # noqa: BLE001
                pass

    # ------------------------------------------------------------ Schleife
    async def _schleife(self) -> None:
        while True:
            try:
                await self.runde()
            except asyncio.CancelledError:
                raise
            except Exception:  # noqa: BLE001
                _LOGGER.warning("Geräte: Runde fehlgeschlagen", exc_info=True)
            await asyncio.sleep(2)

    async def runde(self) -> None:
        jetzt = time.monotonic()
        for g in list(self.geraete.values()):
            if jetzt - g.gelesen_at < g.intervall():
                continue
            await g.lesen()
            g.veroeffentlichen()
            if g.fehler or not g.cfg.get("steuern"):
                continue
            if not self.u.darf_steuern():
                g.aktion = "beobachten"
                continue
            if g.art == "speicher":
                await self._steuern(g)
            elif g.art == "wallbox":
                await self._wallbox(g, jetzt)
            elif g.art == "wp":
                await self._wp(g, jetzt)

    # ------------------------------------------------------------ Speicher steuern
    def speicher_setzen(self, aktion: str, ziel: float | None = None) -> None:
        """Vom Energieplan: normal | halten | laden (bis ziel %)."""
        self.speicher_aktion = aktion if aktion in ("normal", "halten", "laden") else "normal"
        self.speicher_ziel = ziel

    def speicher(self) -> list[Geraet]:
        return [g for g in self.geraete.values() if g.art == "speicher"]

    def kann(self) -> dict[str, bool]:
        sp = [g for g in self.speicher() if g.cfg.get("steuern")]
        return {
            "steuern": bool(sp),
            "halten": any(getattr(g.t, "kann_halten", True) for g in sp),
            "laden": any(getattr(g.t, "kann_laden", True) for g in sp),
        }

    async def _steuern(self, g: Geraet) -> None:
        aktion, ziel = self.speicher_aktion, self.speicher_ziel
        soc = g.werte.get("soc")
        if aktion == "laden" and (not getattr(g.t, "kann_laden", True) or (soc is not None and ziel is not None and soc >= ziel)):
            aktion = "halten"
        if aktion == "halten" and not getattr(g.t, "kann_halten", True):
            aktion = "normal"
        try:
            if getattr(g.t, "steuerung", "modi") == "modi":
                wdh = getattr(g.t, "wiederholen_s", 0)
                if g.aktion != aktion or g.ziel != ziel or (wdh and aktion != "normal" and time.monotonic() - g.gesendet_at > wdh) or (time.monotonic() - g.gesendet_at > 3600 and not getattr(g.t, "nur_bei_aenderung", False)):
                    await mit_zeitlimit(g.t.modus(aktion, ziel), float(getattr(g.t, "zeitlimit", 12.0)))
                    self._log(g, aktion)
                    g.aktion, g.ziel, g.gesendet_at = aktion, ziel, time.monotonic()
                return
            await self._regeln(g, aktion)
        except (GeraetFehler, OSError, RuntimeError) as err:
            g.fehler = f"Steuern: {err}"
            _LOGGER.warning("Gerät %s: Steuern fehlgeschlagen: %s", g.cfg["id"], err)

    async def _regeln(self, g: Geraet, aktion: str) -> None:
        t = g.t
        mc, md = t.max_lade, t.max_entlade
        soc = _f(g.werte.get("soc"), 50)
        if aktion == "normal" and getattr(t, "eigenregie", False) and g.cfg.get("normal_selbst", True):
            if not g.selbst_aktiv or time.monotonic() - g.gesendet_at > 3600:
                await mit_zeitlimit(t.selbst())
                g.selbst_aktiv, g.gesendet_at, g.aktion = True, time.monotonic(), aktion
                self._log(g, "normal (eigene Automatik)")
            return
        g.selbst_aktiv = False
        if aktion == "laden":
            soll = -mc
        else:
            netz = self.u.netz_w()
            if netz is None:
                g.fehler = "Kein Netz-Zähler – für die Regelung „Netz-/PV-Sensor“ zuordnen"
                soll = 0.0
            else:
                # bisherige Abgabe aller geregelten Speicher + Netzbezug − gewünschter Restbezug, dann aufteilen
                gruppe = self._regelgruppe(aktion)
                if g not in gruppe:
                    gruppe.append(g)
                abgabe = sum(-_f(x.werte.get("akku_w"), -x.sollwert) for x in gruppe)
                gesamt = abgabe + netz - _f(g.cfg.get("ziel_netz_w"), 20)
                soll = aufteilen(gesamt, [anteil_info(x) for x in gruppe]).get(g.cfg["id"], 0.0) if len(gruppe) > 1 else gesamt
            soll = max(-mc, min(md, soll))
            if aktion == "halten":
                soll = min(0.0, soll)
            if soc <= _f(g.cfg.get("min_soc"), 10):
                soll = min(0.0, soll)
        if soc >= 99.5:
            soll = max(0.0, soll)
        soll = round(soll / 10) * 10
        wdh = max(20.0, float(getattr(t, "wiederholen_s", 0) or 20))
        if abs(soll - g.sollwert) >= 25 or time.monotonic() - g.gesendet_at > wdh or g.aktion != aktion:
            await mit_zeitlimit(t.sollwert(soll))
            if g.aktion != aktion:
                self._log(g, f"{aktion} ({soll:+.0f} W)")
            g.sollwert, g.gesendet_at, g.aktion = soll, time.monotonic(), aktion

    def _regelgruppe(self, aktion: str) -> list[Geraet]:
        """Alle Speicher, die gerade per Leistungsvorgabe auf das Netz regeln (nicht: eigene Automatik, Laden)."""
        out = []
        for x in self.speicher():
            if not x.cfg.get("steuern") or x.fehler or getattr(x.t, "steuerung", "") != "sollwert":
                continue
            if aktion == "normal" and getattr(x.t, "eigenregie", False) and x.cfg.get("normal_selbst", True):
                continue
            out.append(x)
        return out

    def akku_lade_w(self) -> float:
        """Was die direkt angebundenen Speicher gerade laden (W, nur positiv)."""
        return sum(max(0.0, _f(g.werte.get("akku_w"))) for g in self.speicher() if not g.fehler)

    def akku_soc(self) -> float | None:
        werte = [(_f(g.werte.get("soc")), max(0.1, _f(g.cfg.get("kap_kwh"), 1))) for g in self.speicher() if g.werte.get("soc") is not None]
        if not werte:
            return None
        return sum(s * k for s, k in werte) / sum(k for _, k in werte)

    # ------------------------------------------------------------ Wallboxen
    def wallbox_modus(self, gid: str, modus: str) -> None:
        g = self.geraete.get(gid)
        if g is None or g.art != "wallbox" or modus not in WB_MODI:
            raise GeraetFehler("Wallbox oder Modus unbekannt")
        g.cfg["wb_modus"] = modus
        g.gelesen_at = 0

    def _ueberschuss(self, eigen_w: float, vorrang_soc: float) -> float | None:
        netz = self.u.netz_w()
        if netz is None:
            return None
        ueb = -netz + eigen_w
        soc = self.akku_soc()
        if soc is None:
            soc = self.u.akku_soc() if hasattr(self.u, "akku_soc") else None
        if soc is not None and soc >= vorrang_soc:
            ueb += self.akku_lade_w() or (self.u.akku_lade_w() if hasattr(self.u, "akku_lade_w") else 0.0)
        return ueb

    async def _wallbox(self, g: Geraet, jetzt: float) -> None:
        t, cfg = g.t, g.cfg
        modus = cfg.get("wb_modus", "pv")
        ueb = self._ueberschuss(_f(g.werte.get("w")), _f(cfg.get("vorrang_ab_soc"), 101))
        if ueb is None and modus in ("pv", "minpv"):
            g.fehler = "Kein Netz-Zähler – für PV-Laden „Netz-/PV-Sensor“ zuordnen"
            ueb = 0.0
        ueb = (ueb or 0.0) - _f(cfg.get("reserve_w"))
        if not g.werte.get("auto") and modus != "schnell":
            a, ph = 0.0, g.wb.phasen
            g.wb.an, g.wb.grund = False, "kein Auto"
        else:
            a, ph = g.wb.schritt(modus, ueb, cfg, jetzt, getattr(t, "kann_phasen", False), g.werte.get("phasen"))
        a = float(int(a)) if a >= 1 else 0.0
        try:
            if getattr(t, "kann_phasen", False) and g.werte.get("phasen") in (1, 3) and ph != g.werte.get("phasen") and g.wb_ph != ph:
                await mit_zeitlimit(t.strom(0))
                await mit_zeitlimit(t.phasen(ph))
                g.wb_ph, g.wb_a, g.gesendet_at = ph, 0.0, jetzt
                self._log(g, f"Phasen → {ph}")
                return
            wdh = getattr(t, "wiederholen_s", 0) or 0
            if g.wb_a is None or abs(a - g.wb_a) >= 1 or (wdh and jetzt - g.gesendet_at > wdh) or jetzt - g.gesendet_at > 600:
                if g.wb_a is not None and a != g.wb_a and jetzt - g.gesendet_at < 10:
                    return
                await mit_zeitlimit(t.strom(a))
                if (g.wb_a or 0) == 0 and a > 0 or (g.wb_a or 0) > 0 and a == 0:
                    self._log(g, f"{'Laden an' if a else 'Laden aus'} ({g.wb.grund})")
                g.wb_a, g.gesendet_at = a, jetzt
            g.aktion = f"{modus}: {g.wb.grund}" + (f" · {a:.0f} A × {ph}" if a else "")
        except (GeraetFehler, OSError, RuntimeError) as err:
            g.fehler = f"Steuern: {err}"

    # ------------------------------------------------------------ Wärmepumpen
    def wp_sg_setzen(self, stufe: int) -> None:
        """Von der Wärmepumpen-Logik (SG-Ready): 1 Sperre, 2 Normal, 3 Anheben, 4 Anlauf."""
        for g in self.geraete.values():
            if g.art == "wp":
                g.wp_stufe = stufe

    def hat_wp_sg(self) -> bool:
        return any(g.art == "wp" and g.cfg.get("steuern") and getattr(g.t, "art", "") == "sg" for g in self.geraete.values())

    async def _wp(self, g: Geraet, jetzt: float) -> None:
        t, cfg = g.t, g.cfg
        wdh = getattr(t, "wiederholen_s", 60) or 60
        try:
            if getattr(t, "art", "") == "ueberschuss":
                ueb = self._ueberschuss(_f(g.werte.get("w")), _f(cfg.get("vorrang_ab_soc"), 101))
                ueb = max(0.0, (ueb or 0.0) - _f(cfg.get("reserve_w")))
                if g.wp_stufe == 1:
                    ueb = 0.0  # Sperre (§14a / Energieplan): kein Überschuss melden
                ueb = round(ueb / 50) * 50
                if g.wp_ueber is None or abs(ueb - g.wp_ueber) >= 100 or jetzt - g.gesendet_at > wdh:
                    await mit_zeitlimit(t.ueberschuss(ueb))
                    g.wp_ueber, g.gesendet_at = ueb, jetzt
                g.aktion = f"Überschuss {ueb:.0f} W gemeldet"
                return
            stufe = g.wp_stufe
            if stufe is None:
                ueb = self._ueberschuss(_f(g.werte.get("w")), _f(cfg.get("vorrang_ab_soc"), 101)) or 0.0
                stufe = 3 if ueb >= _f(cfg.get("sg_ab_w"), 1500) else 2
            if g.gesendet != stufe or jetzt - g.gesendet_at > max(wdh, 300):
                await mit_zeitlimit(t.sg(stufe))
                if g.gesendet != stufe:
                    self._log(g, f"SG-Ready Stufe {stufe}")
                g.gesendet, g.gesendet_at = stufe, jetzt
            g.aktion = {1: "Sperre", 2: "Normal", 3: "Anheben", 4: "Anlauf"}.get(stufe, "")
        except (GeraetFehler, OSError, RuntimeError) as err:
            g.fehler = f"Steuern: {err}"

    def _log(self, g: Geraet, text: str) -> None:
        z = time.strftime("%H:%M:%S")
        self.protokoll = (self.protokoll + [f"{z} {g.cfg['name']}: {text}"])[-40:]
        _LOGGER.info("Hauszentrale: %s → %s", g.cfg["name"], text)

    # ------------------------------------------------------------ Schalter (für switch.hauszentrale_…)
    async def schalten(self, entity_id: str, an: bool) -> bool:
        m = re.fullmatch(r"switch\.hauszentrale_(.+)", entity_id)
        if not m:
            return False
        for g in self.geraete.values():
            if g.art != "klein":
                continue
            for nr in g.schalter:
                if f"{g.cfg['id']}_{slug(nr)}" == m.group(1):
                    await mit_zeitlimit(g.t.schalten(nr, an))
                    g.schalter[nr] = an
                    g.veroeffentlichen()
                    g.gelesen_at = 0
                    return True
        raise GeraetFehler(f"Schalter {entity_id} nicht gefunden")

    # ------------------------------------------------------------ Test und Probelauf
    async def testen(self, cfg: dict[str, Any]) -> dict[str, Any]:
        g = Geraet(cfg, self.u)
        try:
            await g.lesen()
            return {"ok": not g.fehler, "fehler": g.fehler, "werte": g.werte, "schalter": g.schalter,
                    "steuerung": getattr(g.t, "steuerung", ""), "kann_halten": getattr(g.t, "kann_halten", True), "kann_laden": getattr(g.t, "kann_laden", True)}
        finally:
            await g.t.schliessen()

    async def probelauf(self, gid: str, schritt_s: float = 20.0) -> dict[str, Any]:
        """Speicher kurz entladen (bzw. laden) lassen und prüfen, ob die gemessene Leistung in die richtige Richtung geht."""
        g = self.geraete.get(gid)
        if g is None or g.art != "speicher":
            raise GeraetFehler("Speicher nicht gefunden – erst speichern")
        t = g.t
        await g.lesen()
        if g.fehler:
            raise GeraetFehler(g.fehler)
        vorher = _f(g.werte.get("akku_w"))
        soc = _f(g.werte.get("soc"), 50)
        richtung = "entladen" if soc > 30 else "laden"
        w = min(300.0, t.max_entlade if richtung == "entladen" else t.max_lade)
        try:
            if getattr(t, "steuerung", "") == "sollwert":
                await mit_zeitlimit(t.sollwert(w if richtung == "entladen" else -w))
            else:
                await mit_zeitlimit(t.modus("laden" if richtung == "laden" else "halten", None))
            await asyncio.sleep(schritt_s)
            await g.lesen()
            nachher = _f(g.werte.get("akku_w"))
        finally:
            try:
                if getattr(t, "steuerung", "") == "sollwert":
                    if getattr(t, "eigenregie", False):
                        await mit_zeitlimit(t.selbst())
                    else:
                        await mit_zeitlimit(t.sollwert(0))
                else:
                    await mit_zeitlimit(t.modus("normal", None))
            except Exception:  # noqa: BLE001
                _LOGGER.warning("Probelauf: Zurückstellen fehlgeschlagen", exc_info=True)
        diff = nachher - vorher
        erwartet = -1 if richtung == "entladen" else 1
        if abs(diff) < 50:
            urteil, text = "unklar", f"Keine deutliche Änderung ({vorher:+.0f} → {nachher:+.0f} W). Speicher voll/leer oder Steuerung am Gerät nicht freigegeben?"
        elif (diff > 0) == (erwartet > 0):
            urteil, text = "ok", f"Passt: {richtung} wurde gemessen ({vorher:+.0f} → {nachher:+.0f} W)."
        else:
            urteil, text = "umgekehrt", f"Vorzeichen verkehrt herum ({vorher:+.0f} → {nachher:+.0f} W) – „Vorzeichen umkehren“ einschalten."
        return {"urteil": urteil, "text": text, "richtung": richtung, "vorher": vorher, "nachher": nachher}

    # ------------------------------------------------------------ Anzeige
    def anzeige(self) -> dict[str, Any]:
        jetzt = time.monotonic()
        out = []
        for g in self.geraete.values():
            out.append({
                "id": g.cfg["id"], "name": g.cfg["name"], "art": g.art, "treiber": g.cfg["treiber"], "fehler": g.fehler,
                "ok_vor_s": round(jetzt - g.ok_at) if g.ok_at else None, "werte": g.werte, "schalter": g.schalter,
                "aktion": g.aktion, "sollwert": g.sollwert if getattr(g.t, "steuerung", "") == "sollwert" else None,
                "steuern": bool(g.cfg.get("steuern")), "steuerung": getattr(g.t, "steuerung", ""),
                "entitaeten": self._entitaeten(g),
                "wb_modus": g.cfg.get("wb_modus") if g.art == "wallbox" else None,
                "wp_art": getattr(g.t, "art", None) if g.art == "wp" else None,
                "prio": g.cfg.get("prio") if g.art == "speicher" else None,
            })
        return {"geraete": out, "aktion": self.speicher_aktion, "ziel": self.speicher_ziel, "protokoll": self.protokoll[-15:]}


def ha_umgebung(hass: Any, netz_w: Callable[[], float | None], darf_steuern: Callable[[], bool] | None = None) -> Umgebung:
    """Anbindung an Home Assistant: HTTP-Sitzung, MQTT (falls eingerichtet), Werte als Zustände."""
    def http() -> Any:
        from homeassistant.helpers.aiohttp_client import async_get_clientsession

        return async_get_clientsession(hass)

    async def abo(thema: str, cb: Callable[[str], None]) -> Callable[[], None]:
        try:
            from homeassistant.components import mqtt
        except ImportError as err:
            raise GeraetFehler("MQTT nicht verfügbar") from err
        if not hass.config_entries.async_entries("mqtt"):
            raise GeraetFehler("MQTT ist nicht eingerichtet (Mosquitto-Broker in Home Assistant hinzufügen)")
        return await mqtt.async_subscribe(hass, thema, lambda msg: cb(msg.payload if isinstance(msg.payload, str) else msg.payload.decode()))

    async def senden(thema: str, payload: str) -> None:
        from homeassistant.components import mqtt

        await mqtt.async_publish(hass, thema, payload)

    def setzen(eid: str, wert: Any, attrs: dict[str, Any]) -> None:
        if wert is None:
            hass.states.async_remove(eid)
        else:
            hass.states.async_set(eid, wert, attrs)

    return Umgebung(http, abo, senden, setzen, netz_w, darf_steuern)
