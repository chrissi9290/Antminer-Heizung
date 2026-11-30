"""Effizienztest: findet den Sweet Spot des Miners (beste J/TH) über mehrere Stunden.

Ablauf
1. Stufen von test_min_w bis test_max_w in test_schritt_w – erst aufwärts, beim 2. Durchgang abwärts.
   Auf- und Abwärts gleicht Temperatur- und Tageszeit-Effekte aus.
2. Jede Stufe läuft test_minuten: die ersten 40 % zum Einschwingen (Chips, Wasser, Lüfter),
   danach alle 30 s eine Messung von Leistung, Hashrate und Temperatur.
3. Je Stufe zählt der Median (robust gegen Ausreißer). Effizienz = Leistung / Hashrate in J/TH.
4. Sweet Spot = Stufe mit der besten Effizienz. Liegen mehrere Stufen innerhalb von 1 % davon,
   gewinnt die höchste Leistung (mehr Wärme und Hashrate bei gleicher Effizienz).
Sicherheit bleibt aktiv: Notaus, Netzbezug-Grenze und volle Puffer brechen den Test ab.
"""

from __future__ import annotations

import asyncio
import logging
import statistics
import time
from typing import Any

from homeassistant.util import dt as dt_util

from .ertrag import hashrate_hs

_LOGGER = logging.getLogger(__name__)
SAMPLE_S = 30
MIN_MINUTEN = 4.0


def stufen(lo: float, hi: float, schritt: float, durchgaenge: int) -> list[int]:
    lo, hi = min(lo, hi), max(lo, hi)
    schritt = max(50.0, schritt)
    auf = []
    w = lo
    while w <= hi + 0.1:
        auf.append(int(round(w / 50) * 50))
        w += schritt
    if auf[-1] != int(hi):
        auf.append(int(hi))
    plan = list(auf)
    if durchgaenge >= 2:
        plan += list(reversed(auf))
    return plan


def auswerten(messungen: list[dict[str, Any]]) -> dict[str, Any]:
    """Messungen je Stufe zusammenfassen und den Sweet Spot bestimmen."""
    je: dict[int, list[dict[str, Any]]] = {}
    for m in messungen:
        je.setdefault(m["ziel"], []).append(m)
    punkte = []
    for ziel, ms in sorted(je.items()):
        w = statistics.mean(m["w"] for m in ms)
        ths = statistics.mean(m["ths"] for m in ms)
        temp = [m["temp"] for m in ms if m.get("temp") is not None]
        if ths <= 0:
            continue
        punkte.append({"ziel": ziel, "w": round(w), "ths": round(ths, 2), "jth": round(w / ths, 2), "temp": round(statistics.mean(temp), 1) if temp else None})
    if not punkte:
        return {"punkte": [], "sweet_w": None}
    best = min(p["jth"] for p in punkte)
    gut = [p for p in punkte if p["jth"] <= best * 1.01]
    sweet = max(gut, key=lambda p: p["ziel"])
    return {"punkte": punkte, "sweet_w": sweet["ziel"], "sweet_jth": sweet["jth"], "sweet_ths": sweet["ths"]}


class Effizienztest:
    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        cfg = ctrl._settings()
        self.plan = stufen(float(cfg.get("test_min_w") or 1000), float(cfg.get("test_max_w") or 3000), float(cfg.get("test_schritt_w") or 250), int(cfg.get("test_durchgaenge") or 2))
        self.minuten = max(MIN_MINUTEN, float(cfg.get("test_minuten") or 18))
        self.laeuft = False
        self.index = 0
        self.grund = ""
        self.messungen: list[dict[str, Any]] = []
        self.start = 0.0
        self.start_zeit = ""
        self._abbruch: str | None = None

    def abbrechen(self, grund: str) -> None:
        self._abbruch = grund

    def dauer_s(self) -> float:
        return len(self.plan) * self.minuten * 60

    def status(self) -> dict[str, Any]:
        ausw = auswerten(self.messungen)
        rest = None
        if self.laeuft:
            rest = max(0, int(self.dauer_s() - (time.monotonic() - self.start)))
        return {
            "laeuft": self.laeuft,
            "stufe": self.index + 1 if self.laeuft else None,
            "stufen": len(self.plan),
            "ziel_w": self.plan[self.index] if self.laeuft and self.index < len(self.plan) else None,
            "rest_s": rest,
            "gestartet": self.start_zeit,
            "grund": self.grund,
            **ausw,
        }

    def _sample(self, ziel: int) -> dict[str, Any] | None:
        c = self.c
        w = c.f("leistung") if c.ent("leistung") else None
        if w is None or w < 100:
            w = c.f("power_limit") or ziel
        ths = hashrate_hs(c.f("hashrate"), c.attr("hashrate", "unit_of_measurement")) / 1e12
        if ths <= 0:
            return None
        return {"ziel": ziel, "w": w, "ths": ths, "temp": c.f("avg_temp")}

    def _check(self) -> str | None:
        c = self.c
        if self._abbruch:
            return self._abbruch
        if c.notaus:
            return f"Notaus: {c.notaus}"
        unten = c.f("puffer_unten")
        if not c.kuehler() and unten is not None and unten >= c.nv("puffer_aus"):
            return "Puffer voll"
        return None

    async def run(self) -> None:
        c = self.c
        self.laeuft = True
        self.start = time.monotonic()
        self.start_zeit = dt_util.now().strftime("%d.%m. %H:%M")
        c.status = f"Effizienztest gestartet ({len(self.plan)} Stufen, ca. {self.dauer_s() / 3600:.1f} h)"
        c.publish()
        try:
            # Weitere Miner aus, damit nur Miner 1 gemessen wird
            for m in c.miners()[1:]:
                await c.switch(m["switch"], False)
            if not c.running() or c.phase != "laeuft":
                await c.sequence_start(self.plan[0])
                if c.phase != "laeuft":
                    raise RuntimeError("Miner ist nicht gestartet")
            for self.index, ziel in enumerate(self.plan):
                await c.call("number", "set_value", c.ent("power_limit"), value=ziel)
                c.ziel = ziel
                c.status = f"Effizienztest: Stufe {self.index + 1}/{len(self.plan)} – {ziel} W"
                c.publish()
                t0 = time.monotonic()
                einschwingen = self.minuten * 60 * 0.4
                while time.monotonic() - t0 < self.minuten * 60:
                    await asyncio.sleep(SAMPLE_S)
                    grund = self._check()
                    if grund:
                        raise RuntimeError(grund)
                    if time.monotonic() - t0 >= einschwingen:
                        m = self._sample(ziel)
                        if m:
                            self.messungen.append(m)
                # nur den Median der Stufe behalten
                stufe = [m for m in self.messungen if m["ziel"] == ziel and m.get("_d") is None]
                if stufe:
                    med = {"ziel": ziel, "w": statistics.median(m["w"] for m in stufe), "ths": statistics.median(m["ths"] for m in stufe),
                           "temp": statistics.median(m["temp"] for m in stufe if m["temp"] is not None) if any(m["temp"] is not None for m in stufe) else None, "_d": 1}
                    self.messungen = [m for m in self.messungen if not (m["ziel"] == ziel and m.get("_d") is None)] + [med]
            self.grund = "Fertig"
        except asyncio.CancelledError:
            self.grund = "Abgebrochen"
            raise
        except Exception as err:  # noqa: BLE001
            self.grund = f"Abgebrochen: {err}"
            _LOGGER.warning("Antminer Heizung: Effizienztest %s", self.grund)
        finally:
            self.laeuft = False
            self.messungen = [m for m in self.messungen if m.get("_d")]
            ergebnis = self.status()
            ergebnis["beendet"] = dt_util.now().strftime("%d.%m. %H:%M")
            c.test_ergebnis = ergebnis
            c.save()
            ausw = f" – Sweet Spot {ergebnis['sweet_w']} W ({ergebnis['sweet_jth']} J/TH)" if ergebnis.get("sweet_w") else ""
            c.status = f"Effizienztest {self.grund.lower() if self.grund == 'Fertig' else self.grund}{ausw} ({dt_util.now().strftime('%H:%M')})"
            if c.notifier and ergebnis.get("sweet_w"):
                c.notifier._send("test", "✅ Effizienztest fertig", f"Sweet Spot: {ergebnis['sweet_w']} W bei {ergebnis['sweet_jth']} J/TH.", [], force=True)
            c.next_auto = 0
            if c.mode() != "Automatik" and not c.notaus:
                c.run(c.sequence_stop())
            c.publish()
