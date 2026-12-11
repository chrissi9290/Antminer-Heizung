"""Sensor-Wächter: erkennt eingefrorene Sensoren (Wert ändert sich nicht mehr) und reagiert sicher.

- Strom-Sensoren (Netz, PV, Hausverbrauch): ≥ sw_strom_h Stunden unverändert bei |Wert| > 5 W → Warnung; der
  Hausspeicher wird nicht mehr nach diesen Werten geregelt (Speicher regelt sich selbst), bis der Wert wieder lebt.
- Temperaturen, die den Miner absichern: ≥ sw_temp_min Minuten unverändert, während der Miner läuft → Warnung und
  (Einstellung „sw_stop“, Standard an) Notaus – mit eingefrorenem Fühler merkt die Sicherheit Überhitzung nicht.
"""

from __future__ import annotations

import time
from typing import Any

STROM = (("netz", "Netz-Sensor"), ("pv_erzeugung", "PV-Erzeugung"), ("haus_verbrauch", "Hausverbrauch"))
# Wasser am Miner ändert sich bei laufendem Miner immer – eingefroren heißt hier: Fühler tot → Notaus möglich.
TEMP = (("wasser1", "Wasser Miner 1"), ("wasser2", "Wasser Miner 2"), ("miner_vl", "Miner Vorlauf"), ("miner_rl", "Miner Rücklauf"))
# Puffer kann lange gleich bleiben (grobe Auflösung) – nur warnen, und erst nach der doppelten Zeit.
PUFFER = (("puffer_oben", "Puffer oben"), ("puffer_unten", "Puffer unten"))


def pruefen(werte: dict[str, tuple[float | None, float | None]], miner_w: float, cfg: dict[str, Any], jetzt: float) -> list[dict[str, Any]]:
    """werte: rolle → (wert, last_changed-Zeitstempel). → Liste {rolle, name, art, alt_min}."""
    out = []
    strom_s = float(cfg.get("sw_strom_h") or 2) * 3600
    temp_s = float(cfg.get("sw_temp_min") or 45) * 60
    for rolle, name in STROM:
        w, lc = werte.get(rolle, (None, None))
        if w is None or lc is None or abs(w) <= 5:
            continue
        if jetzt - lc >= strom_s:
            out.append({"rolle": rolle, "name": name, "art": "strom", "alt_min": round((jetzt - lc) / 60)})
    if miner_w > 500:
        for rolle, name in TEMP:
            w, lc = werte.get(rolle, (None, None))
            if w is None or lc is None:
                continue
            if jetzt - lc >= temp_s:
                out.append({"rolle": rolle, "name": name, "art": "temp", "alt_min": round((jetzt - lc) / 60)})
        for rolle, name in PUFFER:
            w, lc = werte.get(rolle, (None, None))
            if w is not None and lc is not None and jetzt - lc >= temp_s * 3:
                out.append({"rolle": rolle, "name": name, "art": "puffer", "alt_min": round((jetzt - lc) / 60)})
    return out
