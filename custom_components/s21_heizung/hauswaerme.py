"""Wärmebedarf des Hauses lernen: kWh pro Tag in Abhängigkeit von der Außentemperatur.

Tagesbilanz: Wärme rein (Miner ins Wasser, Kamin, Ölbrenner) minus Änderung des Pufferinhalts.
Daraus entsteht eine Gerade kWh/Tag = steigung × (heizgrenze − Außentemperatur), die mit jedem Tag besser wird.
Tage mit Kamin ohne Wärmemengenzähler oder mit Lücken zählen nicht.
"""

from __future__ import annotations

from typing import Any

MAX_TAGE = 180
MIN_PUNKTE = 5


def regression(punkte: list[list[float]]) -> dict[str, float] | None:
    """Gerade kwh = a + b·T durch die Punkte [T, kwh]. Nur sinnvoll mit fallender Steigung."""
    p = [(float(t), float(k)) for t, k, *_ in punkte if k is not None and k >= 0]
    if len(p) < MIN_PUNKTE:
        return None
    n = len(p)
    mt = sum(t for t, _ in p) / n
    mk = sum(k for _, k in p) / n
    sxx = sum((t - mt) ** 2 for t, _ in p)
    if sxx < 4:  # zu wenig Temperatur-Spreizung
        return None
    b = sum((t - mt) * (k - mk) for t, k in p) / sxx
    if b >= -0.05:
        return None
    a = mk - b * mt
    ss = sum((k - (a + b * t)) ** 2 for t, k in p)
    st = sum((k - mk) ** 2 for _, k in p) or 1
    return {"a": round(a, 3), "b": round(b, 3), "heizgrenze": round(-a / b, 1), "r2": round(1 - ss / st, 2), "n": n}


class Hauswaerme:
    def __init__(self, daten: dict[str, Any] | None = None) -> None:
        d = daten or {}
        self.punkte: list[list[Any]] = [x for x in d.get("punkte") or [] if isinstance(x, list) and len(x) >= 3][-MAX_TAGE:]
        self.tag: dict[str, Any] = dict(d.get("tag") or {})
        self.modell = regression(self.punkte)

    def daten(self) -> dict[str, Any]:
        return {"punkte": self.punkte[-MAX_TAGE:], "tag": self.tag}

    # ---------------------------------------------------------------- Messen (jeder Regeltakt)
    def messen(
        self,
        datum: str,
        dt_h: float,
        puffer_kwh: float | None,
        aussen: float | None,
        miner_kw: float,
        oel_kw: float,
        kamin_kwh_zaehler: float | None,
        kamin_an: bool,
        heiz_kw: float | None = None,
    ) -> bool:
        """Gibt True zurück, wenn ein Tag abgeschlossen wurde."""
        fertig = False
        if self.tag.get("datum") != datum:
            fertig = self._abschliessen(puffer_kwh, kamin_kwh_zaehler)
            self.tag = {
                "datum": datum, "start_kwh": puffer_kwh, "kamin_start": kamin_kwh_zaehler,
                "zufuhr": 0.0, "t_sum": 0.0, "t_n": 0, "h": 0.0, "kamin_ohne": False,
                "heiz": 0.0, "heiz_h": 0.0,
            }
        if dt_h <= 0 or dt_h > 0.1:
            return fertig
        t = self.tag
        t["h"] = t.get("h", 0.0) + dt_h
        t["zufuhr"] = t.get("zufuhr", 0.0) + (miner_kw + oel_kw) * dt_h
        if aussen is not None:
            t["t_sum"] = t.get("t_sum", 0.0) + aussen
            t["t_n"] = t.get("t_n", 0) + 1
        if heiz_kw is not None:
            t["heiz"] = t.get("heiz", 0.0) + heiz_kw * dt_h
            t["heiz_h"] = t.get("heiz_h", 0.0) + dt_h
        if kamin_an and kamin_kwh_zaehler is None:
            t["kamin_ohne"] = True
        if puffer_kwh is None:
            t["luecke"] = True
        return fertig

    def _abschliessen(self, puffer_kwh: float | None, kamin_ende: float | None) -> bool:
        t = self.tag
        if t.get("datum") and t.get("h", 0) >= 22 and t.get("t_n", 0) >= 10 and t.get("heiz_h", 0) >= t.get("h", 0) - 0.5:
            # Heizkreis mit Durchfluss gemessen: direkt die abgegebene Wärme – auch an Kamin-Tagen
            bedarf = float(t.get("heiz", 0.0))
            if 0 <= bedarf <= 400:
                self.punkte.append([round(t["t_sum"] / t["t_n"], 1), round(bedarf, 1), t["datum"], "gemessen"])
                self.punkte = self.punkte[-MAX_TAGE:]
                self.modell = regression(self.punkte)
                return True
        if not t.get("datum") or t.get("h", 0) < 22 or t.get("t_n", 0) < 10 or t.get("kamin_ohne") or t.get("luecke"):
            return False
        if t.get("start_kwh") is None or puffer_kwh is None:
            return False
        kamin = 0.0
        if t.get("kamin_start") is not None and kamin_ende is not None:
            kamin = max(0.0, kamin_ende - t["kamin_start"])
        bedarf = t["zufuhr"] + kamin - (puffer_kwh - t["start_kwh"])
        if bedarf < 0 or bedarf > 400:
            return False
        self.punkte.append([round(t["t_sum"] / t["t_n"], 1), round(bedarf, 1), t["datum"]])
        self.punkte = self.punkte[-MAX_TAGE:]
        self.modell = regression(self.punkte)
        return True

    # ---------------------------------------------------------------- Vorhersage
    def kwh_tag(self, aussen: float | None) -> float | None:
        m = self.modell
        if not m or aussen is None:
            return None
        return max(0.0, m["a"] + m["b"] * aussen)

    def kw(self, aussen: float | None) -> float | None:
        v = self.kwh_tag(aussen)
        return v / 24 if v is not None else None

    def status(self, aussen: float | None, miner_kwh_tag: float, rate_kw: Any) -> dict[str, Any]:
        """Für die Seite: Modell, Punkte und Abschätzung aus der Abkühlkurve, solange zu wenig Tage da sind."""
        schaetzung = []
        for temp in (-10, -5, 0, 5, 10, 15):
            kw = rate_kw(temp)
            schaetzung.append([temp, round(kw * 24, 1) if kw is not None else None])
        return {
            "modell": self.modell,
            "punkte": self.punkte[-90:],
            "aus_abkuehlung": schaetzung,
            "heute_kwh": round(self.kwh_tag(aussen), 1) if self.kwh_tag(aussen) is not None else None,
            "miner_kwh_tag": round(miner_kwh_tag, 1),
            "min_punkte": MIN_PUNKTE,
        }
