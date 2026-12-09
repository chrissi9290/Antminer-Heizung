"""Ersparnis-Tracker: was die Anlage seit dem Neustart bei null gespart hat (€), je Baustein.

Grundlage ist ausschließlich die eigene Energiefluss-Aufzeichnung (flussbilanz) – nichts rückwirkend.

Vergleich: „ohne Anlage“ = aller Hausstrom (Haus, E-Auto, kleine Miner) aus dem Netz, die Wärme von Miner und
Wärmepumpe aus der Ölheizung; kein Akku, keine PV, kein Miner.

Bausteine (Summe = Kosten ohne Anlage − Kosten mit Anlage):
- Solar direkt: PV → Haus/Auto/kleine Miner × Strompreis
- Einspeisung: PV → Netz × Vergütung
- Speicher: Akku → Haus/Auto/kleine Miner × Strompreis − Netz → Akku × Strompreis
- Auto → Haus: bidirektional ins Haus × Strompreis (Strom, der z. B. auf der Arbeit kostenlos geladen wurde)
- Miner-Wärme: Wärme × Öl-Preis je kWh Wärme − Netzstrom des Miners × Strompreis
- Wärmepumpe: Wärme × Öl-Preis je kWh Wärme − Netzstrom der WP × WP-Strompreis
"""

from __future__ import annotations

from typing import Any

HAUSSTROM = ("haus", "auto", "km")


def oel_eur_kwh(cfg: dict[str, Any]) -> float:
    """Preis einer kWh Wärme aus der Ölheizung."""
    preis = float(cfg.get("oelpreis") or 0)
    kwh_l = float(cfg.get("oel_kwh_liter") or 10) or 10.0
    wg = max(10.0, min(100.0, float(cfg.get("kesselwirkungsgrad") or 85))) / 100
    return preis / (kwh_l * wg) if preis > 0 else 0.0


def tag_rechnen(tag: dict[str, Any], cfg: dict[str, Any]) -> dict[str, float]:
    s = tag.get("s") or {}
    w = tag.get("w") or {}
    p = float(cfg.get("strompreis") or 0)
    v = float(cfg.get("einspeiseverguetung") or 0)
    p_wp = float(cfg.get("wp_strompreis") or 0) or p
    oel = oel_eur_kwh(cfg)

    def fl(q: str, z: str) -> float:
        return float(s.get(f"{q}>{z}") or 0)

    solar = sum(fl("pv", z) for z in HAUSSTROM) * p
    einsp = sum(float(x) for k, x in s.items() if k.endswith(">einsp")) * v
    speicher = sum(fl("akku", z) for z in HAUSSTROM) * p - fl("netz", "akku_laden") * p
    auto = sum(fl("v2h", z) for z in HAUSSTROM) * p
    miner_waerme = float(w.get("miner") or 0)
    miner = miner_waerme * oel - fl("netz", "miner") * p
    wp_waerme = float(w.get("wp_strom") or 0) + float(w.get("wp_umwelt") or 0)
    wp = wp_waerme * oel - fl("netz", "wp") * p_wp if wp_waerme > 0 else 0.0
    return {
        "solar": round(solar, 4), "einspeisung": round(einsp, 4), "speicher": round(speicher, 4),
        "auto": round(auto, 4), "miner": round(miner, 4), "wp": round(wp, 4),
        "kwh_miner_waerme": round(miner_waerme, 3), "kwh_wp_waerme": round(wp_waerme, 3),
    }


BAUSTEINE = ("solar", "einspeisung", "speicher", "auto", "miner", "wp")


def berechnen(tage: dict[str, dict[str, Any]], cfg: dict[str, Any], heute: str | None = None) -> dict[str, Any]:
    out_tage: dict[str, dict[str, float]] = {}
    summe = {k: 0.0 for k in BAUSTEINE}
    for d, tag in sorted(tage.items()):
        r = tag_rechnen(tag, cfg)
        r["gesamt"] = round(sum(r[k] for k in BAUSTEINE), 4)
        out_tage[d] = r
        for k in BAUSTEINE:
            summe[k] += r[k]
    gesamt = sum(summe.values())
    n = len(out_tage)
    # Hochrechnung erst ab 14 Tagen (sonst zu wackelig)
    pro_tag = gesamt / n if n else 0.0
    return {
        "seit": min(tage) if tage else None,
        "tage_anzahl": n,
        "summe": {k: round(x, 2) for k, x in summe.items()},
        "gesamt": round(gesamt, 2),
        "heute": out_tage.get(heute) if heute else None,
        "pro_tag": round(pro_tag, 2),
        "jahr_hochgerechnet": round(pro_tag * 365, 0) if n >= 14 else None,
        "tage": {d: {"gesamt": r["gesamt"], **{k: round(r[k], 2) for k in BAUSTEINE}} for d, r in list(out_tage.items())[-60:]},
        "preise": {
            "strom": float(cfg.get("strompreis") or 0), "einspeisung": float(cfg.get("einspeiseverguetung") or 0),
            "oel_kwh": round(oel_eur_kwh(cfg), 4), "wp_strom": float(cfg.get("wp_strompreis") or 0) or float(cfg.get("strompreis") or 0),
        },
    }
