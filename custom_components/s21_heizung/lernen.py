"""Lernt, wie schnell der Puffer ohne Wärmezufuhr abkühlt – getrennt nach Außentemperatur."""

from __future__ import annotations

import math
from typing import Any

FENSTER_S = 3600  # eine Messung je Stunde ohne Wärmezufuhr
ALPHA = 0.3  # Gewicht einer neuen Messung
MIN_ANZAHL = 2  # ab so vielen Messungen gilt ein Bereich als gelernt
BIN_K = 5  # Außentemperatur in 5-K-Schritten


def bereich(aussen: float | None) -> str:
    """Schlüssel des Temperaturbereichs, z. B. "0" für 0 bis 5 °C, "x" ohne Außenfühler."""
    if aussen is None:
        return "x"
    return str(int(math.floor(aussen / BIN_K) * BIN_K))


class Abkuehlung:
    """Speichert je Außentemperatur-Bereich die mittlere Abkühlrate in K/h."""

    def __init__(self, kurve: dict[str, Any] | None = None) -> None:
        self.kurve: dict[str, list[float]] = {}
        for k, v in (kurve or {}).items():
            try:
                rate, n = float(v[0]), int(v[1])
            except (TypeError, ValueError, IndexError):
                continue
            if 0 <= rate < 20 and n > 0:
                self.kurve[str(k)] = [rate, n]
        self._start: tuple[float, float, list[float]] | None = None  # (Zeit, Temperatur, Außenwerte)
        self.geaendert = False

    # ---------------------------------------------------------------- Messen
    def messen(self, t: float, puffer: float | None, aussen: float | None, zufuhr: bool) -> None:
        """Mit jedem Regeltakt aufrufen. t in Sekunden (monoton)."""
        if puffer is None or zufuhr:
            self._start = None
            return
        if self._start is None:
            self._start = (t, puffer, [aussen] if aussen is not None else [])
            return
        t0, p0, aw = self._start
        if aussen is not None:
            aw.append(aussen)
        if t - t0 < FENSTER_S:
            return
        rate = (p0 - puffer) / ((t - t0) / 3600)
        mittel = sum(aw) / len(aw) if aw else None
        self._start = (t, puffer, [aussen] if aussen is not None else [])
        if rate < 0 or rate > 15:  # wärmer geworden oder Ausreißer
            return
        key = bereich(mittel)
        alt = self.kurve.get(key)
        if alt:
            self.kurve[key] = [round(alt[0] + ALPHA * (rate - alt[0]), 3), int(alt[1]) + 1]
        else:
            self.kurve[key] = [round(rate, 3), 1]
        self.geaendert = True

    # ---------------------------------------------------------------- Vorhersage
    def rate(self, aussen: float | None) -> tuple[float | None, int]:
        """Gelernte Abkühlrate (K/h) und Zahl der Messungen dahinter."""
        gelernt = {k: v for k, v in self.kurve.items() if v[1] >= MIN_ANZAHL}
        if not gelernt:
            return None, 0
        key = bereich(aussen)
        if key in gelernt:
            return gelernt[key][0], int(gelernt[key][1])
        if aussen is None or key == "x":
            v = gelernt.get("x") or max(gelernt.values(), key=lambda x: x[1])
            return v[0], int(v[1])
        # Nächste gelernte Bereiche links/rechts linear verbinden
        pts = sorted((int(k) + BIN_K / 2, v) for k, v in gelernt.items() if k != "x")
        if not pts:
            v = gelernt["x"]
            return v[0], int(v[1])
        lo = [p for p in pts if p[0] <= aussen]
        hi = [p for p in pts if p[0] >= aussen]
        if lo and hi:
            (x0, v0), (x1, v1) = lo[-1], hi[0]
            f = 0 if x1 == x0 else (aussen - x0) / (x1 - x0)
            return v0[0] + f * (v1[0] - v0[0]), int(min(v0[1], v1[1]))
        x, v = (lo[-1] if lo else hi[0])
        return v[0], int(v[1])

    def reicht_h(self, puffer: float | None, leer: float, aussen: float | None) -> tuple[float | None, int]:
        """Stunden, bis der Puffer bei gelernter Abkühlung die Leer-Temperatur erreicht."""
        r, n = self.rate(aussen)
        if puffer is None or r is None or r <= 0.05:
            return None, n
        return max(0.0, (puffer - leer) / r), n

    def daten(self) -> dict[str, list[float]]:
        return dict(sorted(self.kurve.items(), key=lambda kv: (kv[0] == "x", int(kv[0]) if kv[0] != "x" else 0)))
