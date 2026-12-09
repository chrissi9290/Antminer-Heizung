"""Mittagsspitze abfangen: an sonnigen Tagen den Hausspeicher nicht schon morgens volladen, sondern erst den
Teil der PV-Leistung, der über einer Grenze liegt. So ist mittags noch Platz – die Spitze wird gespeichert statt
abgeregelt (Einspeisegrenze) bzw. statt teuer eingespeist zu werden, und der Akku steht kürzer bei 100 %.

Nur wenn die Prognose sicher reicht: Rest-PV heute − erwarteter Hausverbrauch bis abends ≥ freier Platz × Faktor.
Nach „bis“ (Standard 13 Uhr) lädt der Speicher wieder alles, was übrig ist.
"""

from __future__ import annotations

from typing import Any

SICHERHEIT = 1.4  # so viel mehr Überschuss als freier Platz muss die Prognose versprechen


def grenze_w(cfg: dict[str, Any], einspeise_grenze: float | None, kwp: float) -> float | None:
    """Ab welcher Einspeiseleistung (W) der Speicher den Rest aufnimmt."""
    eigen = float(cfg.get("pv_spitze_grenze_w") or 0)
    if eigen > 0:
        return eigen
    if einspeise_grenze is not None:
        if einspeise_grenze <= 0:
            return None  # Nulleinspeisung: Verzögern würde nur abregeln
        return max(0.0, einspeise_grenze - 300)  # etwas Abstand zur Grenze, damit nichts abgeregelt wird
    if kwp > 0:
        return kwp * 1000 * 0.5
    return None


def pruefen(
    cfg: dict[str, Any], stunde: float, rest_kwh: float | None, haus_rest_kwh: float, soc: float | None,
    kap_kwh: float, einspeise_grenze: float | None, kwp: float, war_aktiv: bool = False,
) -> dict[str, Any]:
    """→ {"aktiv": bool, "grenze_w": W | None, "grund": Text}"""
    if not float(cfg.get("pv_spitze_aktiv") or 0):
        return {"aktiv": False, "grenze_w": None, "grund": "aus"}
    von = float(cfg.get("pv_spitze_von") or 8)
    bis = float(cfg.get("pv_spitze_bis") or 13)
    if not von <= stunde < bis:
        return {"aktiv": False, "grenze_w": None, "grund": f"nur {von:.0f}–{bis:.0f} Uhr"}
    g = grenze_w(cfg, einspeise_grenze, kwp)
    if g is None:
        return {"aktiv": False, "grenze_w": None, "grund": "Nulleinspeisung oder keine Anlagengröße – Verzögern bringt nichts"}
    if rest_kwh is None or soc is None or kap_kwh <= 0:
        return {"aktiv": False, "grenze_w": None, "grund": "keine PV-Prognose oder kein Ladestand"}
    frei = kap_kwh * max(0.0, 100.0 - soc) / 100
    if frei < 0.3:
        return {"aktiv": False, "grenze_w": None, "grund": "Speicher fast voll"}
    ueber = rest_kwh - haus_rest_kwh
    # Hysterese: einmal aktiv, erst abschalten, wenn es knapp wird
    faktor = SICHERHEIT * (0.85 if war_aktiv else 1.0)
    if ueber < frei * faktor:
        return {"aktiv": False, "grenze_w": None, "grund": f"Prognose reicht nicht sicher ({ueber:.1f} kWh Überschuss, {frei:.1f} kWh frei)"}
    return {"aktiv": True, "grenze_w": round(g), "grund": f"{ueber:.1f} kWh Überschuss erwartet, {frei:.1f} kWh frei – lädt nur über {g:.0f} W Einspeisung"}


def begrenzen(gesamt: float, grenze: float | None) -> float:
    """Regelwert der Speichergruppe (+ entladen, − laden): Laden nur mit dem Teil über der Grenze."""
    if grenze is None or gesamt >= 0:
        return gesamt
    return -max(0.0, -gesamt - grenze)
