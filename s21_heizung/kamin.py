"""Kamin-Assistent: erkennt Anheizen, Abbrand und Nachlegen und meldet, wann Nachlegen lohnt."""

from __future__ import annotations

import time
from typing import Any


def _f(v: Any, d: float) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return d


class KaminAssistent:
    """Phasen: aus → anheizen → brennt → abbrand (→ nachgelegt → brennt …) → aus.

    Grundlage ist die Kesseltemperatur des Kamins (oder der Vorlauf zum Puffer).
    """

    STEIGT_K = 3.0  # so viel über dem Tiefpunkt = es wurde nachgelegt

    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.phase = "aus"
        self.peak: float | None = None
        self.tief: float | None = None
        self.seit: float | None = None
        self.nachgelegt = 0
        self._gemeldet: set[str] = set()
        self._verlauf: list[tuple[float, float]] = []

    def _temp(self) -> float | None:
        c = self.c
        for rolle in ("kamin_temp", "kamin_heiss"):
            if c.ent(rolle):
                v = c.f(rolle)
                if v is not None:
                    return v
        return None

    def platz_kwh(self) -> float | None:
        return self.c.puffer_platz_kwh()

    def _push(self, key: str, titel: str, text: str) -> None:
        if key in self._gemeldet:
            return
        self._gemeldet.add(key)
        n = getattr(self.c, "notifier", None)
        if n and self.c.cfg("kamin_assist_push") is not False and _f(self.c.cfg("kamin_assist_push"), 1):
            n._send(f"kamin_{key.split('_')[0]}", titel, text, [], force=True)

    def tick(self) -> None:
        c = self.c
        if not _f(c.cfg("kamin_aktiv"), 1) or not _f(c.cfg("kamin_assist"), 1) or c.ueberschuss():
            self.phase = "aus"
            return
        t = self._temp()
        if t is None:
            return
        jetzt = time.monotonic()
        self._verlauf.append((jetzt, t))
        self._verlauf = [(a, b) for a, b in self._verlauf if jetzt - a <= 1800]
        an = c.kamin_an()
        ab_k = _f(c.cfg("kamin_nachlegen_k"), 8)
        voll_pct = _f(c.cfg("kamin_voll_pct"), 85)
        pct = c.puffer_pct()

        if not an:
            if self.phase != "aus":
                self.phase, self.peak, self.tief, self.seit, self.nachgelegt = "aus", None, None, None, 0
                self._gemeldet.clear()
            return
        if self.phase == "aus":
            self.phase, self.peak, self.tief, self.seit = "anheizen", t, t, time.time()
        self.peak = max(self.peak or t, t)

        # Temperatur vor 10 Minuten
        alt = next((b for a, b in self._verlauf if jetzt - a <= 600), t)
        if self.phase == "anheizen" and t - alt < 1.0 and self.peak - t < 2:
            self.phase = "brennt"
        if self.phase in ("anheizen", "brennt") and self.peak - t >= ab_k:
            self.phase, self.tief = "abbrand", t
        if self.phase == "abbrand":
            self.tief = min(self.tief if self.tief is not None else t, t)
            if t >= self.tief + self.STEIGT_K:
                # nachgelegt: neuer Durchgang
                self.nachgelegt += 1
                self.phase, self.peak, self.tief = "anheizen", t, t
                self._gemeldet.discard("nachlegen")
                self._gemeldet.discard("voll")
                return
            if pct is not None and pct < voll_pct:
                platz = self.platz_kwh()
                self._push(
                    "nachlegen",
                    "🪵 Kamin brennt aus – jetzt nachlegen?",
                    f"Kessel {t:.0f} °C (Spitze {self.peak:.0f} °C). Puffer {pct:.0f} %"
                    + (f", es passen noch ca. {platz:.0f} kWh hinein." if platz is not None else "."),
                )
        if pct is not None and pct >= voll_pct and self.phase in ("anheizen", "brennt", "abbrand"):
            self._push(
                "voll",
                "🛑 Puffer fast voll – nicht mehr nachlegen",
                f"Puffer {pct:.0f} %. Das Feuer ausbrennen lassen – mehr Holz würde nur die Sicherheitsgrenze erreichen.",
            )

    def empfehlung(self) -> str:
        if self.phase == "aus":
            return ""
        pct = self.c.puffer_pct()
        voll_pct = _f(self.c.cfg("kamin_voll_pct"), 85)
        if pct is not None and pct >= voll_pct:
            return "voll"
        if self.phase == "abbrand":
            return "nachlegen"
        return "warten"

    def anzeige(self) -> dict[str, Any]:
        return {
            "phase": self.phase,
            "temp": self._temp(),
            "peak": self.peak,
            "nachgelegt": self.nachgelegt,
            "seit": self.seit,
            "platz_kwh": self.platz_kwh(),
            "empfehlung": self.empfehlung(),
        }
