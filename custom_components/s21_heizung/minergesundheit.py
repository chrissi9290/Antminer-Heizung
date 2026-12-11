"""Miner-Gesundheit: Hashrate je Board, Effizienz (J/TH), Chip-Temperatur und Wassertemperatur über Wochen.

Je Miner und Tag werden Mediane gespeichert (nur, solange er wirklich arbeitet). Verglichen werden die letzten 3 Tage
mit den 30 Tagen davor – so fällt ein langsam nachlassendes Board, steigender Verbrauch je TH oder ein heißer
werdender Chip (bei gleicher Wassertemperatur) auf, bevor etwas ausfällt.
"""

from __future__ import annotations

import time
from datetime import date
from statistics import median
from typing import Any


def _m(x: list[float]) -> float | None:
    x = [v for v in x if v is not None]
    return median(x) if x else None


def bewerten(tage: list[dict[str, Any]]) -> dict[str, Any]:
    """tage: [{d, ths, w, jth, chip, ein, boards:[ths…]}] aufsteigend. → {stufe, punkte:[…], jetzt, vorher}"""
    if len(tage) < 4:
        return {"stufe": "lernt", "punkte": [], "tage": len(tage)}
    neu, alt = tage[-3:], tage[-33:-3]
    if not alt:
        return {"stufe": "lernt", "punkte": [], "tage": len(tage)}

    def mm(t: list[dict[str, Any]], k: str) -> float | None:
        return _m([x.get(k) for x in t])

    j = {k: mm(neu, k) for k in ("ths", "w", "jth", "chip", "ein")}
    v = {k: mm(alt, k) for k in ("ths", "w", "jth", "chip", "ein")}
    punkte = []
    if j["ths"] and v["ths"] and j["ths"] < v["ths"] * 0.95:
        punkte.append({"art": "warn", "text": f"Hashrate {j['ths']:.1f} TH/s – {100 - j['ths'] / v['ths'] * 100:.0f} % weniger als in den Wochen davor ({v['ths']:.1f} TH/s)."})
    if j["jth"] and v["jth"] and j["jth"] > v["jth"] * 1.05:
        punkte.append({"art": "warn", "text": f"Effizienz {j['jth']:.1f} J/TH – {j['jth'] / v['jth'] * 100 - 100:.0f} % mehr Strom je TH als vorher ({v['jth']:.1f})."})
    if j["chip"] is not None and v["chip"] is not None:
        korr = (j["ein"] - v["ein"]) if (j["ein"] is not None and v["ein"] is not None) else 0.0
        mehr = j["chip"] - v["chip"] - korr
        if mehr >= 5:
            punkte.append({"art": "warn", "text": f"Chips {mehr:.0f} K heißer als sonst bei gleicher Wassertemperatur – Durchfluss, Filter, Wärmetauscher prüfen."})
    # Boards gegeneinander: ein Board deutlich schwächer als der Rest
    nb = max((len(x.get("boards") or []) for x in neu), default=0)
    for i in range(nb):
        b = _m([(x.get("boards") or [None] * nb)[i] if i < len(x.get("boards") or []) else None for x in neu])
        rest = _m([_m([y for k, y in enumerate(x.get("boards") or []) if k != i and y is not None]) for x in neu])
        if b is not None and rest and b < rest * 0.85:
            punkte.append({"art": "warn", "text": f"Board {i + 1}: {b:.1f} TH/s statt etwa {rest:.1f} wie die anderen – Stecker, Kühlung oder Chips prüfen."})
    return {"stufe": "warn" if punkte else "gut", "punkte": punkte, "jetzt": j, "vorher": v, "tage": len(tage)}


class MinerGesundheit:
    def __init__(self) -> None:
        self.tage: dict[str, list[dict[str, Any]]] = {}  # miner → Tage
        self._proben: dict[str, list[dict[str, Any]]] = {}
        self._tag = ""
        self._gemeldet: dict[str, float] = {}

    def laden(self, d: dict[str, Any] | None) -> None:
        self.tage = {str(k): [x for x in v if isinstance(x, dict)][-120:] for k, v in ((d or {}).get("tage") or {}).items() if isinstance(v, list)}

    def daten(self) -> dict[str, Any]:
        return {"tage": {k: v[-120:] for k, v in self.tage.items()}}

    def probe(self, name: str, d: dict[str, Any], jetzt_tag: str | None = None) -> None:
        """Einmal je Minute je Miner (geparste Braiins-Daten)."""
        tag = jetzt_tag or date.today().isoformat()
        if tag != self._tag:
            self.abschliessen()
            self._tag = tag
        ths, w = d.get("hashrate"), d.get("leistung")
        if not d.get("mining") or not ths or not w or w < 500:
            return
        boards = [b.get("hashrate") for b in d.get("boards") or [] if b.get("an", True)]
        self._proben.setdefault(name, []).append({"ths": ths, "w": w, "jth": d.get("effizienz") or (w / ths if ths else None), "chip": d.get("chip_temp_max"), "ein": d.get("einlass"), "boards": boards})

    def abschliessen(self) -> None:
        if not self._tag:
            return
        for name, pr in self._proben.items():
            if len(pr) < 30:  # mindestens eine halbe Stunde Betrieb
                continue
            nb = max(len(p["boards"]) for p in pr)
            boards = [_m([p["boards"][i] for p in pr if i < len(p["boards"])]) for i in range(nb)]
            e = {"d": self._tag, **{k: (round(v, 2) if v is not None else None) for k, v in ((k, _m([p[k] for p in pr])) for k in ("ths", "w", "jth", "chip", "ein"))},
                 "boards": [round(b, 2) if b is not None else None for b in boards], "min": len(pr)}
            t = [x for x in self.tage.setdefault(name, []) if x.get("d") != self._tag]
            t.append(e)
            self.tage[name] = t[-120:]
        self._proben = {}

    def anzeige(self) -> dict[str, Any]:
        out = {}
        for name, t in self.tage.items():
            out[name] = {"bewertung": bewerten(t), "verlauf": t[-60:]}
        return out

    def melden(self) -> list[tuple[str, str]]:
        """Einmal je Woche je Miner und Thema."""
        neu = []
        for name, t in self.tage.items():
            for p in bewerten(t).get("punkte", []):
                k = f"{name}:{p['text'][:20]}"
                if time.time() - self._gemeldet.get(k, 0) > 7 * 86400:
                    self._gemeldet[k] = time.time()
                    neu.append((name, p["text"]))
        return neu
