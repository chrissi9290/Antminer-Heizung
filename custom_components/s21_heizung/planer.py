"""Fahrplan-Steuerung: legt je Stunde fest, wie der Miner laufen soll.

Strategien
- regelung: keine Vorgabe, die Automatik regelt wie bisher
- pv:       nur PV-Überschuss, Puffer bis zur Abschalttemperatur laden
- boerse:   PV immer nutzen; Netzstrom nur in den günstigsten Stunden, und nur so viel,
            dass der Puffer oben nie unter die Soll-Temperatur fällt
- waerme:   Puffer auf Soll-Temperatur halten (Tag/Nacht), PV-Überschuss lädt darüber hinaus
- manuell:  eigene Zeitfenster (Tage, von–bis): an mit x W, aus oder Temperatur halten

Eine Vorgabe ist ein dict für controller.decide (Schlüssel "plan"):
  {"art": "aus" | "pv" | "netz" | "fix" | "temp", "watt": W, "soll": °C, "hyst": K, "grund": Text}
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any, Callable

STRATEGIEN = ("regelung", "pv", "boerse", "waerme", "manuell")
TAGE = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]


def _min(hhmm: Any) -> int | None:
    try:
        h, m = str(hhmm).strip().split(":")[:2]
        v = int(h) * 60 + int(m)
    except (ValueError, TypeError):
        return None
    return v if 0 <= v <= 24 * 60 else None


def zeiten_pruefen(value: Any) -> list[dict[str, Any]]:
    """Zeitfenster aus der Seite prüfen und vereinheitlichen. Wirft ValueError bei Unsinn."""
    if not isinstance(value, list):
        raise ValueError("Zeitfenster müssen eine Liste sein")
    out = []
    for z in value[:30]:
        if not isinstance(z, dict):
            raise ValueError("Ungültiges Zeitfenster")
        tage = sorted({int(t) for t in z.get("tage") or [] if str(t).isdigit() and 0 <= int(t) <= 6})
        von, bis = _min(z.get("von")), _min(z.get("bis"))
        art = z.get("art")
        if not tage or von is None or bis is None or von == bis or art not in ("an", "aus", "temp"):
            raise ValueError("Zeitfenster unvollständig (Tage, von, bis, Aktion)")
        e: dict[str, Any] = {"tage": tage, "von": f"{von // 60:02d}:{von % 60:02d}", "bis": f"{bis // 60:02d}:{bis % 60:02d}", "art": art}
        if art == "an":
            e["watt"] = max(0.0, float(z.get("watt") or 0))
        if art == "temp":
            soll = float(z.get("soll") or 0)
            if not 20 <= soll <= 80:
                raise ValueError("Soll-Temperatur muss zwischen 20 und 80 °C liegen")
            e["soll"] = soll
        out.append(e)
    return out


def zeitfenster(zeiten: list[dict[str, Any]], t: datetime) -> dict[str, Any] | None:
    """Passendes Zeitfenster für Zeitpunkt t (auch über Mitternacht, z. B. 22:00–06:00)."""
    m = t.hour * 60 + t.minute
    wt = t.weekday()
    for z in zeiten or []:
        von, bis = _min(z.get("von")), _min(z.get("bis"))
        if von is None or bis is None:
            continue
        tage = z.get("tage") or []
        if von < bis:
            if wt in tage and von <= m < bis:
                return z
        else:  # über Mitternacht: Start-Tag zählt
            if (wt in tage and m >= von) or ((wt - 1) % 7 in tage and m < bis):
                return z
    return None


def soll_um(cfg: dict[str, Any], t: datetime) -> float:
    von = float(cfg.get("fp_tag_von") or 6)
    bis = float(cfg.get("fp_tag_bis") or 22)
    h = t.hour + t.minute / 60
    tag = von <= h < bis if von < bis else (h >= von or h < bis)
    return float(cfg.get("fp_soll_tag" if tag else "fp_soll_nacht") or (45 if tag else 40))


def vorgabe(cfg: dict[str, Any], t: datetime, maxw: float) -> dict[str, Any] | None:
    """Vorgabe ohne Vorausrechnung (alle Strategien außer Strombörse)."""
    s = str(cfg.get("fp_strategie") or "regelung")
    hyst = float(cfg.get("fp_hyst") or 5)
    if s == "pv":
        return {"art": "pv", "grund": "Fahrplan PV: nur Überschuss"}
    if s == "waerme":
        soll = soll_um(cfg, t)
        return {"art": "temp", "soll": soll, "hyst": hyst, "pv_extra": True, "grund": f"Fahrplan Wärme: Puffer auf {soll:.0f} °C"}
    if s == "manuell":
        z = zeitfenster(cfg.get("fp_zeiten") or [], t)
        if z:
            fenster = f"{z['von']}–{z['bis']}"
            if z["art"] == "aus":
                return {"art": "aus", "grund": f"Fahrplan {fenster}: aus"}
            if z["art"] == "an":
                w = float(z.get("watt") or 0) or maxw
                return {"art": "fix", "watt": min(w, maxw), "grund": f"Fahrplan {fenster}: an mit {min(w, maxw):.0f} W"}
            return {"art": "temp", "soll": float(z["soll"]), "hyst": hyst, "grund": f"Fahrplan {fenster}: Puffer auf {float(z['soll']):.0f} °C"}
        aussen = str(cfg.get("fp_ausserhalb") or "regelung")
        if aussen == "aus":
            return {"art": "aus", "grund": "Fahrplan: außerhalb der Zeitfenster aus"}
        if aussen == "pv":
            return {"art": "pv", "grund": "Fahrplan: außerhalb der Zeitfenster nur PV"}
        return None
    return None


def stunde(t: datetime) -> datetime:
    return t.replace(minute=0, second=0, microsecond=0)


def boerse(
    sim: Callable[[Callable[[datetime], dict[str, Any] | None]], dict[str, Any]],
    stunden: list[datetime],
    cfg: dict[str, Any],
    preis: Callable[[datetime], float | None],
    festpreis: float,
    maxw: float,
    aus: float,
    minw: float = 1000.0,
    schritt: float = 500.0,
) -> tuple[dict[datetime, dict[str, Any]], dict[str, Any]]:
    """Netzstrom so billig wie möglich einplanen, ohne dass Puffer oben unter das Soll fällt.

    Vorgehen: Erst läuft alles nur mit PV (und in sehr günstigen Stunden voll). Dann wird für jede Unterschreitung
    die billigste Stunde davor gesucht – auch Stunden lange vorher, z. B. eine billige Nacht für den nächsten Tag –
    und dort Leistung in kleinen Schritten zugegeben (zuerst minw, dann je `schritt` W bis maxw). Kleinere Leistung
    über mehr Stunden ist effizienter (J/TH) und überheizt den Puffer weniger.
    """
    billig_ct = float(cfg.get("dyn_billig_ct") or 0)
    plan: dict[datetime, dict[str, Any]] = {}
    for h in stunden:
        p = preis(h)
        if p is not None and (p <= 0 or (billig_ct > 0 and p * 100 < billig_ct)):
            plan[h] = {"art": "netz", "watt": maxw, "grund": f"Fahrplan Börse: sehr günstig ({p * 100:.0f} ct)", "fest": True}
        else:
            plan[h] = {"art": "pv", "grund": "Fahrplan Börse: PV-Überschuss"}

    def pf(t: datetime) -> dict[str, Any] | None:
        return plan.get(stunde(t))

    r = sim(pf)
    for _ in range(400):
        st = r.get("stunden") or []
        gefunden = False
        for k, x in enumerate(st):
            t = datetime.fromisoformat(x["t"])
            if x["oben"] >= soll_um(cfg, t) - 0.05:
                continue
            kand = []
            for j in range(k + 1):
                h = stunde(datetime.fromisoformat(st[j]["t"]))
                e = plan.get(h, {})
                w = float(e.get("watt") or 0) if e.get("art") == "netz" else 0.0
                if e.get("fest") or w >= maxw or st[j]["unten"] >= aus - 2:
                    continue
                p = preis(h)
                kand.append(((p if p is not None else festpreis), w, -j, h))
            if not kand:
                continue
            p, w, _, h = min(kand)
            neu = min(maxw, max(minw, w + schritt) if w else minw)
            plan[h] = {"art": "netz", "watt": neu, "grund": f"Fahrplan Börse: günstige Stunde ({p * 100:.0f} ct)"}
            gefunden = True
            break
        if not gefunden:
            break
        r = sim(pf)
    return plan, r


def ueberschuss_vorgabe(cfg: dict[str, Any], t: datetime, maxw: float, preis: float | None, mining_ct: float) -> dict[str, Any] | None:
    """Vorgabe im Überschuss-Mining. Strombörse: Netzstrom nur, wenn er billiger ist als der Mining-Ertrag."""
    s = str(cfg.get("fp_strategie") or "regelung")
    if s == "manuell":
        return vorgabe(cfg, t, maxw)
    if s == "boerse":
        if preis is not None and mining_ct > 0 and preis * 100 < mining_ct:
            return {"art": "netz", "watt": maxw, "grund": f"Börse: Strom ({preis * 100:.0f} ct) billiger als Mining-Ertrag ({mining_ct:.0f} ct)"}
        return {"art": "pv", "grund": "Fahrplan Börse: PV-Überschuss"}
    return None  # regelung, pv, waerme → normale Überschuss-Regelung
