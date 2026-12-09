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
    monate: dict[str, dict[str, float]] = {}
    for d, tag in sorted(tage.items()):
        r = tag_rechnen(tag, cfg)
        r["gesamt"] = round(sum(r[k] for k in BAUSTEINE), 4)
        out_tage[d] = r
        m = monate.setdefault(d[:7], {k: 0.0 for k in (*BAUSTEINE, "gesamt")})
        for k in BAUSTEINE:
            summe[k] += r[k]
            m[k] += r[k]
        m["gesamt"] += r["gesamt"]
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
        "monate": {k: {a: round(b, 2) for a, b in v.items()} for k, v in monate.items()},
        "tage": {d: {"gesamt": r["gesamt"], **{k: round(r[k], 2) for k in BAUSTEINE}} for d, r in list(out_tage.items())[-60:]},
        "preise": {
            "strom": float(cfg.get("strompreis") or 0), "einspeisung": float(cfg.get("einspeiseverguetung") or 0),
            "oel_kwh": round(oel_eur_kwh(cfg), 4), "wp_strom": float(cfg.get("wp_strompreis") or 0) or float(cfg.get("strompreis") or 0),
        },
    }


def miner_monate(tage: dict[str, dict[str, Any]], ertraege: list[dict[str, Any]], cfg: dict[str, Any]) -> list[dict[str, Any]]:
    """Mining-Abwärme-Bilanz je Monat (nur ab dem ersten Tag der eigenen Aufzeichnung):
    Ertrag (Sats/€) + eingesparte Öl-Wärme − Stromkosten (Netzstrom × Preis, Sonnenstrom × entgangene Vergütung)."""
    p = float(cfg.get("strompreis") or 0)
    v = float(cfg.get("einspeiseverguetung") or 0)
    oel = oel_eur_kwh(cfg)
    oel_l = oel / float(cfg.get("oelpreis") or 1) if float(cfg.get("oelpreis") or 0) > 0 else 0.0  # Liter je kWh Wärme
    seit = min(tage) if tage else None
    mon: dict[str, dict[str, float]] = {}
    for d, tag in tage.items():
        s, w = tag.get("s") or {}, tag.get("w") or {}
        m = mon.setdefault(d[:7], {"sats": 0.0, "eur": 0.0, "netz_kwh": 0.0, "pv_kwh": 0.0, "akku_kwh": 0.0, "waerme_kwh": 0.0, "tage": 0})
        m["netz_kwh"] += float(s.get("netz>miner") or 0)
        m["pv_kwh"] += float(s.get("pv>miner") or 0)
        m["akku_kwh"] += float(s.get("akku>miner") or 0) + float(s.get("v2h>miner") or 0)
        m["waerme_kwh"] += float(w.get("miner") or 0)
        m["tage"] += 1
    for e in ertraege or []:
        d = str(e.get("d") or "")
        if not seit or d < seit or d[:7] not in mon:
            continue
        mon[d[:7]]["sats"] += float(e.get("sats") or 0)
        mon[d[:7]]["eur"] += float(e.get("eur") or 0)
    out = []
    for mo, m in sorted(mon.items()):
        strom_eur = m["netz_kwh"] * p + (m["pv_kwh"] + m["akku_kwh"]) * v
        oel_eur = m["waerme_kwh"] * oel
        out.append({
            "monat": mo, "tage": m["tage"], "sats": round(m["sats"]), "ertrag_eur": round(m["eur"], 2),
            "strom_kwh": round(m["netz_kwh"] + m["pv_kwh"] + m["akku_kwh"], 1), "netz_kwh": round(m["netz_kwh"], 1), "pv_kwh": round(m["pv_kwh"] + m["akku_kwh"], 1),
            "strom_eur": round(strom_eur, 2), "waerme_kwh": round(m["waerme_kwh"], 1), "oel_eur": round(oel_eur, 2), "oel_liter": round(m["waerme_kwh"] * oel_l, 1),
            "ergebnis_eur": round(m["eur"] + oel_eur - strom_eur, 2),
        })
    return out
