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
        if art == "speicher" and treiber not in TREIBER:
            raise ValueError(f"Speicher-Treiber „{treiber}“ unbekannt")
        if art == "klein" and treiber not in KLEIN:
            raise ValueError(f"Geräteart „{treiber}“ unbekannt")
        if art not in ("speicher", "klein"):
            continue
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
        }
        out.append(x)
    return out


class Umgebung:
    """Was die Geräte von außen brauchen. In Home Assistant von ha_umgebung() gefüllt; in Tests ersetzt."""

    def __init__(self, http: Callable[[], Any], mqtt_abo: Callable[..., Any] | None = None, mqtt_senden: Callable[..., Any] | None = None,
                 setzen: Callable[[str, Any, dict[str, Any]], None] | None = None, netz_w: Callable[[], float | None] | None = None,
                 darf_steuern: Callable[[], bool] | None = None) -> None:
        self.http = http
        self.darf_steuern = darf_steuern or (lambda: True)
        self._abo, self._senden = mqtt_abo, mqtt_senden
        self.setzen = setzen or (lambda eid, v, a: None)
        self.netz_w = netz_w or (lambda: None)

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
        self.t = (TREIBER[cfg["treiber"]] if self.art == "speicher" else KLEIN[cfg["treiber"]])(cfg, u)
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
        if self.art == "speicher" and getattr(self.t, "steuerung", "") == "sollwert" and self.cfg.get("steuern"):
            return 4.0
        return 10.0

    async def lesen(self) -> None:
        self.gelesen_at = time.monotonic()
        try:
            r = await mit_zeitlimit(self.t.lesen())
        except (GeraetFehler, OSError, RuntimeError, ValueError) as err:
            self.fehler = str(err) or type(err).__name__
            return
        except Exception as err:  # noqa: BLE001
            self.fehler = f"{type(err).__name__}: {err}"
            _LOGGER.debug("Gerät %s: Lesen fehlgeschlagen", self.cfg["id"], exc_info=True)
            return
        self.fehler = ""
        self.ok_at = time.monotonic()
        if self.art == "speicher":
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
            if g.art == "speicher" and g.cfg.get("steuern") and not g.fehler:
                if self.u.darf_steuern():
                    await self._steuern(g)
                else:
                    g.aktion = "beobachten"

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
                if g.aktion != aktion or g.ziel != ziel or (wdh and aktion != "normal" and time.monotonic() - g.gesendet_at > wdh) or time.monotonic() - g.gesendet_at > 3600:
                    await mit_zeitlimit(g.t.modus(aktion, ziel))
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
                # bisherige Abgabe + Netzbezug − gewünschter Restbezug
                abgabe = -_f(g.werte.get("akku_w"), -g.sollwert)
                soll = abgabe + netz - _f(g.cfg.get("ziel_netz_w"), 20)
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
