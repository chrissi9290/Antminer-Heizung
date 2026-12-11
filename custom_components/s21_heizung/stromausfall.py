"""Stromausfall-Ablauf: Wenn das Netz weg ist und der Speicher (Ersatzstrom/Inselbetrieb) das Haus versorgt, schaltet die
Hauszentrale alles ab, was die Notstrom-Reserve schnell leer zieht – und nach dem Ausfall wieder ein.

Erkennung (eins davon zuordnen):
- Rolle „Netz ausgefallen“ (Schalter/Binärsensor/Sensor, an = Ausfall – z. B. Inselbetrieb-Meldung des Wechselrichters)
- Rolle „Netzspannung“ (V) – unter der Grenze (Standard 180 V) für 10 s = Ausfall

Bei Ausfall: Miner aus (bleibt aus), Wallboxen laden nicht, Autos laden nicht (V2H darf weiter ins Haus abgeben),
Wärmepumpe auf Sperre (einstellbar), Heizstab aus, eigene Liste von Schaltern aus. Push mit Restlaufzeit.
Nach dem Ausfall (2 min stabil): eingeschaltete Schalter der Liste wieder an, Push.

Restlaufzeit: nutzbare Energie aller Speicher (über Mindest-Ladestand) + Autos mit V2H (über Fahrreserve) / Hausverbrauch.
"""

from __future__ import annotations

import logging
import re
import time
from typing import Any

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


def _f(v: Any, d: float = 0.0) -> float:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return d
    return x if x == x else d


def liste(text: Any) -> list[str]:
    return [x for x in re.split(r"[\s,;]+", str(text or "")) if EID.match(x)][:30]


def restlaufzeit(speicher: list[tuple[float | None, float, float]], autos: list[tuple[float | None, float, float]], last_w: float | None) -> dict[str, Any]:
    """speicher/autos: (Ladestand %, Kapazität kWh, Mindest-Ladestand %). → kWh, Stunden (bei last_w)."""
    kwh_sp = sum(max(0.0, (s - m)) / 100 * k for s, k, m in speicher if s is not None)
    kwh_auto = sum(max(0.0, (s - m)) / 100 * k for s, k, m in autos if s is not None)
    kwh = kwh_sp + kwh_auto
    h = kwh / (last_w / 1000) if last_w and last_w > 50 else None
    return {"kwh": round(kwh, 2), "kwh_speicher": round(kwh_sp, 2), "kwh_auto": round(kwh_auto, 2), "h": None if h is None else round(h, 1), "last_w": last_w}


class Stromausfall:
    def __init__(self, c: Any) -> None:
        self.c = c
        self.aktiv = False
        self.seit: float | None = None
        self._unter_at: float | None = None
        self._ok_at: float | None = None
        self.abgeschaltet: list[str] = []
        self.letzter: dict[str, Any] = {}

    # ---------------------------------------------------------------- Erkennung
    def eingerichtet(self) -> bool:
        return bool(self.c.cfg("ausfall_aktiv")) and bool(self.c.ent("netz_ausfall") or self.c.ent("netz_spannung"))

    def _netz_weg(self, jetzt: float) -> bool | None:
        c = self.c
        if c.ent("netz_ausfall"):
            st = c.s("netz_ausfall")
            if st not in (None, "unavailable", "unknown"):
                return c.on_or_pos("netz_ausfall") or str(st).lower() in ("off-grid", "offgrid", "insel", "island", "backup", "notstrom", "eps")
        if c.ent("netz_spannung"):
            v = c.f("netz_spannung")
            if v is None:
                return None
            if v < _f(c.cfg("ausfall_v"), 180):
                self._unter_at = self._unter_at or jetzt
                return jetzt - self._unter_at >= 10
            self._unter_at = None
            return False
        return None

    # ---------------------------------------------------------------- Restlaufzeit
    def reicht(self) -> dict[str, Any]:
        c = self.c
        sp: list[tuple[float | None, float, float]] = []
        g = getattr(c, "geraete", None)
        if g is not None:
            for x in g.speicher():
                kap = _f(x.cfg.get("kap_kwh")) or 10.0
                sp.append((x.werte.get("soc"), kap, _f(x.cfg.get("min_soc"), 10)))
        if not sp:
            soc = c.soc()
            if soc is not None:
                sp.append((soc, c.speicher_kwh(), _f(c.cfg("ausfall_min_soc"), 5)))
        autos = []
        if g is not None and hasattr(g, "bidi"):
            for x in g.bidi():
                if x.werte.get("auto") and str(x.cfg.get("bidi_modus") or "v2h") == "v2h":
                    autos.append((x.werte.get("soc"), _f(x.cfg.get("kap_kwh"), 60), _f(x.cfg.get("min_soc"), 40)))
        last = None
        try:
            fl = c.fluss_daten() if hasattr(c, "fluss_daten") else {}
            teile = [fl.get(k) for k in ("haus", "wp", "auto", "km")] + ([] if self.aktiv else [])
            if fl.get("haus") is not None:
                last = sum(_f(x) for x in teile)  # bei Ausfall läuft der Miner nicht mehr – ohne ihn rechnen
        except Exception:  # noqa: BLE001
            last = None
        return restlaufzeit(sp, autos, last)

    # ---------------------------------------------------------------- Ablauf
    async def tick(self) -> None:
        if not self.eingerichtet():
            if self.aktiv:
                await self._ende()
            return
        jetzt = time.monotonic()
        weg = self._netz_weg(jetzt)
        if weg is None:
            return
        if weg:
            self._ok_at = None
            if not self.aktiv:
                await self._start()
            else:
                await self._halten()
        elif self.aktiv:
            self._ok_at = self._ok_at or jetzt
            if jetzt - self._ok_at >= 120:
                await self._ende()

    def _geraete_sperren(self, an: bool) -> None:
        g = getattr(self.c, "geraete", None)
        if g is not None:
            g.ausfall = an
            g.ausfall_wp_sperren = bool(self.c.cfg("ausfall_wp_sperren") if self.c.cfg("ausfall_wp_sperren") is not None else True)

    async def _start(self) -> None:
        c = self.c
        self.aktiv, self.seit = True, time.time()
        self._geraete_sperren(True)
        _LOGGER.warning("Hauszentrale: Stromausfall erkannt – Notstrom-Ablauf")
        ereignisse = _ere()

        ereignisse.merken("sicherheit", "Stromausfall erkannt – Notstrom-Ablauf", "", "stromausfall")
        if c.running():
            c.run(c.sequence_stop())
        self.abgeschaltet = []
        ziele = liste(c.cfg("ausfall_abwerfen"))
        for rolle in ("ww_sonne_schalter",):
            eid = str(c.cfg(rolle) or "")
            if EID.match(eid) and eid not in ziele:
                ziele.append(eid)
        for eid in ziele:
            st = c.hass.states.get(eid)
            if st is not None and st.state == "on":
                try:
                    await c.call(eid.split(".")[0], "turn_off", eid)
                    self.abgeschaltet.append(eid)
                except Exception:  # noqa: BLE001
                    _LOGGER.debug("Stromausfall: %s nicht abschaltbar", eid, exc_info=True)
        r = self.reicht()
        self.letzter = r
        txt = f"Speicher versorgt das Haus. Miner, Wallbox{', Wärmepumpe' if c.cfg('ausfall_wp_sperren') else ''} und {len(self.abgeschaltet)} Verbraucher aus."
        if r.get("h") is not None:
            txt += f" Reicht etwa {r['h']:.1f} h ({r['kwh']:.1f} kWh)".replace(".", ",")
        c.notifier._send("stromausfall", "⚡ Stromausfall", txt, [], force=True)

    async def _halten(self) -> None:
        if self.c.running():
            self.c.run(self.c.sequence_stop())
        self.letzter = self.reicht()

    async def _ende(self) -> None:
        c = self.c
        dauer = (time.time() - self.seit) / 60 if self.seit else 0
        self.aktiv, self.seit = False, None
        self._geraete_sperren(False)
        for eid in self.abgeschaltet:
            try:
                await c.call(eid.split(".")[0], "turn_on", eid)
            except Exception:  # noqa: BLE001
                _LOGGER.debug("Stromausfall: %s nicht einschaltbar", eid, exc_info=True)
        n = len(self.abgeschaltet)
        self.abgeschaltet = []
        c.next_auto = 0
        c.notifier._send("stromausfall", "✅ Strom ist wieder da", f"Ausfall nach {dauer:.0f} min vorbei – {n} Verbraucher wieder an, Regelung läuft normal.", [], force=True)

    def anzeige(self) -> dict[str, Any]:
        return {"eingerichtet": self.eingerichtet(), "aktiv": self.aktiv, "seit": self.seit, "abgeschaltet": self.abgeschaltet,
                "reicht": self.reicht()}
