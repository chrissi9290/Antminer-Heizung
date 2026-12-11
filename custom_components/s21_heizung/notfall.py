"""Notfall-Abläufe und Melder-Übersicht der Hauszentrale.

- Wasser (Leck-Melder): Hauptventil zu, optional Miner und Pumpen aus, Push an alle (kritisch).
- Rauch / Gas / CO: alle Lichter an, Rollläden hoch, Miner aus, Push an alle (kritisch).
- Frost (Temperaturfühler z. B. im Keller): Warnung unter einer Grenze.
- Melder-Übersicht: Ist jeder Melder erreichbar, wie voll ist die Batterie? Einmal am Tag ein Hinweis bei Problemen.
Alles wird in der Hauszentrale eingestellt; Geräte werden über den Adapter angesprochen.
"""

from __future__ import annotations

import logging
import re
import time
from typing import Any

import voluptuous as vol

_LOGGER = logging.getLogger(__name__)


def _ere():  # Ereignis-Zeitleiste; in Tests ohne Paket ein stiller Ersatz
    try:
        from . import ereignisse

        return ereignisse
    except ImportError:
        try:
            import ereignisse  # type: ignore[no-redef]

            return ereignisse
        except ImportError:
            import types as _t

            return _t.SimpleNamespace(merken=lambda *a, **k: None, ausgeloest=lambda *a, **k: None, daten=lambda: {}, laden=lambda d: None)
EID = re.compile(r"^[a-z_]+\.[a-z0-9_]+$")
WASSER = ("moisture",)
RAUCH = ("smoke", "gas", "carbon_monoxide")
MELDER = ("smoke", "gas", "carbon_monoxide", "moisture", "door", "window", "garage_door", "motion", "occupancy", "presence", "opening", "vibration", "tamper")


def _eids(v: Any, n: int = 60) -> list[str]:
    out: list[str] = []
    for x in v if isinstance(v, (list, tuple)) else []:
        s = str(x or "").strip().lower()
        if EID.match(s) and s not in out:
            out.append(s)
    return out[:n]


def _f(v: Any, d: float) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return d


def notfall_pruefen(val: Any) -> dict[str, Any]:
    if not isinstance(val, dict):
        raise vol.Invalid("notfall muss ein Objekt sein")
    return {
        "aktiv": bool(val.get("aktiv", True)),
        "wasser": _eids(val.get("wasser")),
        "ventil": _eids(val.get("ventil"), 5),
        "wasser_miner_aus": bool(val.get("wasser_miner_aus", False)),
        "rauch": _eids(val.get("rauch")),
        "rauch_licht": bool(val.get("rauch_licht", True)),
        "rauch_rollaeden": bool(val.get("rauch_rollaeden", True)),
        "rauch_miner_aus": bool(val.get("rauch_miner_aus", True)),
        "rauch_geraete_aus": bool(val.get("rauch_geraete_aus", True)),
        "alle_handys": bool(val.get("alle_handys", True)),
        "frost": _eids(val.get("frost"), 10),
        "frost_grad": max(-20.0, min(15.0, _f(val.get("frost_grad"), 5.0))),
        "batterie_min": max(5, min(60, int(_f(val.get("batterie_min"), 20)))),
        "melder_push": bool(val.get("melder_push", True)),
    }


class Notfall:
    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self._unsub: Any = None
        self._abo: tuple[str, ...] = ()
        self.aktiv: dict[str, dict[str, Any]] = {}  # laufende Notfälle je Melder
        self._frost_gemeldet: dict[str, float] = {}
        self._melder_tag = ""
        self._at = -1e9

    @property
    def g(self) -> Any:
        return self.c.zentrale.g

    def cfg(self) -> dict[str, Any]:
        try:
            return notfall_pruefen(self.c._settings().get("notfall") or {})
        except vol.Invalid:
            return notfall_pruefen({})

    def laden(self, d: dict[str, Any] | None) -> None:
        d = d or {}
        self._melder_tag = str(d.get("melder_tag") or "")
        self.aktiv = {k: v for k, v in (d.get("aktiv") or {}).items() if isinstance(v, dict)}

    def daten(self) -> dict[str, Any]:
        return {"melder_tag": self._melder_tag, "aktiv": self.aktiv}

    # ------------------------------------------------------------ Melder finden
    def wasser(self) -> list[str]:
        c = self.cfg()
        return c["wasser"] or sorted(z.id for z in self.g.alle("binary_sensor") if z.klasse in WASSER)

    def rauch(self) -> list[str]:
        c = self.cfg()
        return c["rauch"] or sorted(z.id for z in self.g.alle("binary_sensor") if z.klasse in RAUCH)

    def melder(self) -> list[dict[str, Any]]:
        """Alle Sicherheits-Melder mit Erreichbarkeit und Batterie."""
        c = self.cfg()
        ids = set(self.wasser()) | set(self.rauch()) | set(c["frost"])
        try:
            ids |= {a for a in self.c.wache.ausloeser()}
        except Exception:  # noqa: BLE001
            pass
        out = []
        for gid in sorted(ids):
            z = self.g.zustand(gid)
            bat = self.g.batterie_von(gid)
            probleme = []
            if z is None or not z.erreichbar:
                probleme.append("nicht erreichbar")
            if bat is not None and bat < c["batterie_min"]:
                probleme.append(f"Batterie {bat:.0f} %")
            out.append({"id": gid, "name": z.name if z else gid, "klasse": z.klasse if z else None, "zustand": z.wert if z else "fehlt",
                        "batterie": bat, "seit": z.seit if z else None, "probleme": probleme})
        return out

    # ------------------------------------------------------------ Takt
    def tick(self) -> None:
        cfg = self.cfg()
        if not cfg["aktiv"] or not self.c.modul("sicherheit"):
            self.stop()
            return
        ids = tuple(sorted(set(self.wasser()) | set(self.rauch())))
        if ids != self._abo:
            self.stop()
            self._abo = ids
            if ids:
                self._unsub = self.g.beobachten(list(ids), self._geaendert)
        if time.monotonic() - self._at < 300:
            return
        self._at = time.monotonic()
        self._frost(cfg)
        self._melder_bericht(cfg)
        # nach einem Neustart: Sperre wiederherstellen, solange ein Rauch-/Gasmelder auslöst
        if cfg.get("rauch_geraete_aus", True):
            self._geraete_sperren(any(v.get("art") == "rauch" for v in self.aktiv.values()))
        # Laufende Notfälle beenden, wenn der Melder wieder „aus“ ist
        for gid in list(self.aktiv):
            z = self.g.zustand(gid)
            if z is not None and z.wert == "off":
                self.aktiv.pop(gid, None)
                if not any(v.get("art") == "rauch" for v in self.aktiv.values()):
                    self._geraete_sperren(False)
                self._log("info", f"Entwarnung: {z.name} wieder trocken/frei")
                self.c.save()

    def stop(self) -> None:
        if self._unsub:
            self._unsub()
            self._unsub = None
        self._abo = ()

    def _geaendert(self, gid: str, neu: Any, alt: Any) -> None:
        if neu is None or neu.wert != "on" or (alt is not None and alt.wert == "on"):
            return
        self.c.hass.async_create_task(self.ausgeloest(gid))

    def _log(self, art: str, text: str, **extra: Any) -> None:
        try:
            self.c.wache._ereignis({"art": art, "text": text, **extra})
        except Exception:  # noqa: BLE001
            pass

    async def ausgeloest(self, gid: str) -> list[str]:
        cfg = self.cfg()
        z = self.g.zustand(gid)
        name = z.name if z else gid
        getan: list[str] = []
        if gid in self.wasser():
            art, titel = "wasser", f"💦 WASSER: {name}"
            if cfg["ventil"]:
                for v in cfg["ventil"]:
                    dom = v.split(".")[0]
                    await self.g.schalten(dom, {"valve": "close_valve", "switch": "turn_off", "lock": "lock"}.get(dom, "turn_off"), [v])
                getan.append("Hauptventil zu")
            if cfg["wasser_miner_aus"]:
                await self._miner_aus("Wasser-Melder: " + name, pumpen_aus=True)
                getan.append("Miner und Pumpen aus")
        elif gid in self.rauch():
            art = "rauch"
            titel = f"🔥 {'GAS' if z and z.klasse == 'gas' else 'CO' if z and z.klasse == 'carbon_monoxide' else 'RAUCH'}: {name}"
            haus = self.c.zentrale
            if cfg["rauch_licht"]:
                await haus.schalten(haus.alle("light"), True)
                getan.append("alle Lichter an")
            if cfg["rauch_rollaeden"]:
                await haus.schalten(haus.alle("cover"), True)
                getan.append("Rollläden hoch")
            if cfg["rauch_miner_aus"]:
                await self._miner_aus("Rauchmelder: " + name, pumpen_aus=False)
                getan.append("Miner aus")
            if cfg.get("rauch_geraete_aus", True) and self._geraete_sperren(True):
                getan.append("Wärmepumpe, Wallbox und Auto-Laden gesperrt")
                ereignisse = _ere()

                ereignisse.merken("sicherheit", f"Rauchmelder {name}: WP/Wallbox gesperrt", "", "rauch_sperre")
        else:
            return []
        self.aktiv[gid] = {"t": time.time(), "art": art, "text": titel}
        self._log("notfall", titel + (f" – {', '.join(getan)}" if getan else ""), e=gid)
        if self.c.notifier:
            text = (", ".join(getan) or "Bitte sofort nachsehen") + "."
            self.c.notifier._send("wache", titel, text, [], force=True)
            if cfg.get("alle_handys", True) and hasattr(self.c.notifier, "an_alle"):
                self.c.notifier.an_alle(titel, text)
        self.c.save()
        return getan

    def _geraete_sperren(self, an: bool) -> bool:
        """Rauch/Gas: große Verbraucher (Wärmepumpe, Wallbox, Autos laden) sperren – wie beim Stromausfall."""
        g = getattr(self.c, "geraete", None)
        if g is None:
            return False
        g.notfall = an
        return an

    async def _miner_aus(self, grund: str, pumpen_aus: bool) -> None:
        c = self.c
        try:
            await c.trip(grund)  # Miner aus (Notaus); Pumpen laufen zum Abkühlen
            if pumpen_aus:
                for p in c.pumps():
                    await c.switch(p, False, zwang=True)
        except Exception:  # noqa: BLE001
            _LOGGER.warning("Notfall: Miner nicht abschaltbar", exc_info=True)

    def _frost(self, cfg: dict[str, Any]) -> None:
        for gid in cfg["frost"]:
            z = self.g.zustand(gid)
            try:
                t = float(z.wert) if z else None
            except (TypeError, ValueError):
                t = None
            if t is None or t >= cfg["frost_grad"]:
                continue
            if time.time() - self._frost_gemeldet.get(gid, 0) < 12 * 3600:
                continue
            self._frost_gemeldet[gid] = time.time()
            text = f"❄️ Frostgefahr: {z.name} {t:.1f} °C".replace(".", ",")
            self._log("notfall", text, e=gid)
            if self.c.notifier:
                self.c.notifier._send("frost_haus", text, f"Unter {cfg['frost_grad']:.0f} °C – Wasserleitungen prüfen, Heizung an?".replace(".", ","), [], force=True)

    def _melder_bericht(self, cfg: dict[str, Any]) -> None:
        from homeassistant.util import dt as dt_util

        n = dt_util.now()
        heute = n.date().isoformat()
        if not cfg["melder_push"] or self._melder_tag == heute or n.hour < 18:
            return
        probleme = [m for m in self.melder() if m["probleme"]]
        self._melder_tag = heute
        if probleme and self.c.notifier:
            self.c.notifier._send("melder", f"🔋 {len(probleme)} Melder brauchen Aufmerksamkeit",
                                  "; ".join(f"{m['name']}: {', '.join(m['probleme'])}" for m in probleme[:6]), [], force=True)
        self.c.save()

    def anzeige(self) -> dict[str, Any]:
        cfg = self.cfg()
        return {"cfg": cfg, "wasser": self.wasser(), "rauch": self.rauch(), "melder": self.melder(), "aktiv": self.aktiv}
