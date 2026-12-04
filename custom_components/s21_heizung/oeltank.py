"""Öltank ohne Sensor: aus Behälterform, Maßen und gemessener Füllhöhe die Literzahl berechnen.

Formen:
- quader            rechteckig (Kunststoff-Batterietank, Stahl-Kellertank) – Inhalt wächst gleichmäßig mit der Höhe
- zylinder_liegend  liegender Rundtank (Erdtank, Stahltank) – Durchmesser = Höhe
- zylinder_stehend  stehender Rundtank – gleichmäßig
- tabelle           Peiltabelle des Herstellers (cm → Liter je Behälter), dazwischen geradlinig

Mehrere gleiche Behälter, die unten verbunden sind (Batterietanks), haben dieselbe Füllhöhe – gemessen wird
an einem, gerechnet für alle.
"""

from __future__ import annotations

import math
from typing import Any

import voluptuous as vol

FORMEN = ("quader", "zylinder_liegend", "zylinder_stehend", "tabelle")


def _f(v: Any, d: float, lo: float = 0.0, hi: float = 1e9) -> float:
    try:
        x = float(str(v).replace(",", "."))
    except (TypeError, ValueError):
        return d
    return max(lo, min(hi, x))


def oeltank_pruefen(val: Any) -> dict[str, Any]:
    if not isinstance(val, dict):
        raise vol.Invalid("oeltank muss ein Objekt sein")
    form = val.get("form") if val.get("form") in FORMEN else "quader"
    tab = []
    for z in val.get("tabelle") or []:
        if isinstance(z, (list, tuple)) and len(z) == 2:
            cm, l = _f(z[0], -1, -1, 1000), _f(z[1], -1, -1, 1e6)
            if cm >= 0 and l >= 0:
                tab.append([round(cm, 1), round(l, 1)])
    tab = sorted({c: l for c, l in tab}.items())
    if form == "tabelle" and len(tab) < 2:
        raise vol.Invalid("Peiltabelle: mindestens zwei Zeilen „cm = Liter“")
    out = {
        "form": form,
        "anzahl": int(_f(val.get("anzahl"), 1, 1, 20)),
        "laenge_cm": _f(val.get("laenge_cm"), 0, 0, 2000),
        "breite_cm": _f(val.get("breite_cm"), 0, 0, 1000),
        "hoehe_cm": _f(val.get("hoehe_cm"), 0, 0, 1000),
        "liter_je": _f(val.get("liter_je"), 0, 0, 200000),
        "messart": "abstand" if val.get("messart") == "abstand" else "hoehe",
        "tabelle": [list(x) for x in tab][:100],
    }
    if form != "tabelle" and out["hoehe_cm"] <= 0:
        raise vol.Invalid("Bitte die Höhe des Behälters eintragen (bei liegenden Rundtanks: Durchmesser)")
    if form != "tabelle" and out["liter_je"] <= 0 and (out["laenge_cm"] <= 0 or (form == "quader" and out["breite_cm"] <= 0)):
        raise vol.Invalid("Bitte Länge und Breite eintragen – oder den Nenninhalt in Litern")
    return out


def _segment(h: float, d: float) -> float:
    """Anteil der Kreisfläche (0..1), der bis zur Höhe h gefüllt ist (liegender Zylinder, Durchmesser d)."""
    if d <= 0:
        return 0.0
    h = max(0.0, min(d, h))
    r = d / 2
    flaeche = r * r * math.acos((r - h) / r) - (r - h) * math.sqrt(max(0.0, 2 * r * h - h * h))
    return flaeche / (math.pi * r * r)


def hoehe_max(cfg: dict[str, Any]) -> float:
    if cfg["form"] == "tabelle":
        return float(cfg["tabelle"][-1][0]) if cfg["tabelle"] else 0.0
    return float(cfg["hoehe_cm"])


def voll_je(cfg: dict[str, Any]) -> float:
    """Inhalt eines Behälters, randvoll, in Litern."""
    f = cfg["form"]
    if f == "tabelle":
        return float(cfg["tabelle"][-1][1]) if cfg["tabelle"] else 0.0
    if cfg["liter_je"] > 0:
        return float(cfg["liter_je"])
    L, B, H = cfg["laenge_cm"], cfg["breite_cm"], cfg["hoehe_cm"]
    if f == "quader":
        return L * B * H / 1000
    if f == "zylinder_liegend":
        return math.pi * (H / 2) ** 2 * L / 1000
    # stehend: „Länge“ = Durchmesser, wenn Breite fehlt
    d = B or L
    return math.pi * (d / 2) ** 2 * H / 1000


def anteil(cfg: dict[str, Any], h: float) -> float:
    """Füllgrad 0..1 bei Füllhöhe h (cm)."""
    f = cfg["form"]
    H = hoehe_max(cfg)
    if H <= 0:
        return 0.0
    h = max(0.0, min(H, h))
    if f == "zylinder_liegend":
        return _segment(h, H)
    if f == "tabelle":
        tab = cfg["tabelle"]
        voll = tab[-1][1] or 1
        if h <= tab[0][0]:
            return tab[0][1] / voll * (h / tab[0][0] if tab[0][0] > 0 else 1)
        for (c0, l0), (c1, l1) in zip(tab, tab[1:]):
            if c0 <= h <= c1:
                return (l0 + (l1 - l0) * ((h - c0) / (c1 - c0) if c1 > c0 else 0)) / voll
        return 1.0
    return h / H


def liter(cfg: dict[str, Any], messwert_cm: float) -> dict[str, float]:
    """Gemessener Wert (Füllhöhe von unten oder Abstand von oben) → Liter in allen Behältern."""
    H = hoehe_max(cfg)
    h = H - messwert_cm if cfg["messart"] == "abstand" else messwert_cm
    h = max(0.0, min(H, h))
    a = anteil(cfg, h)
    je = voll_je(cfg)
    return {"hoehe_cm": round(h, 1), "pct": round(a * 100, 1), "liter": round(a * je * cfg["anzahl"], 0), "voll": round(je * cfg["anzahl"], 0)}
