"""Lern-Bericht: was die Hauszentrale über das Haus gelernt hat – in Klartext, mit Tipps.

Jeder Punkt: {bereich, titel, wert, text, tipp?, sicher (0–1, wie belastbar)}. Alles defensiv: fehlt ein Baustein
oder ist noch nichts gelernt, fehlt nur dieser Punkt.
"""

from __future__ import annotations

from statistics import median
from typing import Any


def _de(x: float, n: int = 1) -> str:
    return f"{x:,.{n}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _sicher(n: float, voll: float) -> float:
    return round(max(0.0, min(1.0, n / voll)), 2)


def speicher_wirkungsgrad(tage: dict[str, dict[str, Any]]) -> tuple[float | None, float, float]:
    """Aus der Energiebilanz: entladen / geladen über alle Tage (Ladestand-Schwankung mittelt sich heraus)."""
    laden = entladen = 0.0
    for t in tage.values():
        w = t.get("t") or [sum(float(h[i]) for h in (t.get("h") or {}).values()) for i in range(5)]
        laden += float(w[3])
        entladen += float(w[4])
    if laden < 20:
        return None, laden, entladen
    return entladen / laden, laden, entladen


def prognose_treue(tage: dict[str, dict[str, Any]], prog_tage: dict[str, float]) -> tuple[float | None, int]:
    """Mittlere Abweichung gemessene PV ↔ Prognose (in %), nur Tage mit beidem."""
    paare = []
    for d, t in tage.items():
        p = prog_tage.get(d)
        if not p or p < 1:
            continue
        w = t.get("t") or [sum(float(h[i]) for h in (t.get("h") or {}).values()) for i in range(5)]
        paare.append((float(w[0]) - p) / p * 100)
    if len(paare) < 3:
        return None, len(paare)
    return median(paare), len(paare)


def bericht(c: Any) -> dict[str, Any]:
    punkte: list[dict[str, Any]] = []

    def neu(bereich: str, titel: str, wert: str, text: str, sicher: float, tipp: str = "") -> None:
        punkte.append({"bereich": bereich, "titel": titel, "wert": wert, "text": text, "tipp": tipp, "sicher": sicher})

    preis = 0.3
    try:
        preis = float(c.cfg("strompreis") or 0.3)
    except Exception:  # noqa: BLE001
        pass
    # ---- Grundlast
    try:
        g = c.effizienz.grundlast.anzeige(preis)
        if g.get("w") is not None:
            trend = g.get("trend_w")
            neu("Strom", "Grundlast nachts", f"{g['w']} W",
                f"Das Haus braucht nachts ohne große Verbraucher rund {g['w']} W – {_de(g['kwh_jahr'], 0)} kWh bzw. {_de(g['eur_jahr'], 0)} € im Jahr ({g.get('urteil', '')})."
                + (f" Gegenüber vor 2 Wochen {'+' if trend > 0 else ''}{trend} W." if trend else ""),
                _sicher(g.get("n", 0), 14),
                "Die größten Dauerverbraucher stehen unter 📈 Effizienz › Dauerverbraucher." if g["w"] >= 160 else "")
    except Exception:  # noqa: BLE001
        pass
    # ---- Puffer-Abkühlung
    try:
        a = None
        aussen = c.aussen() if hasattr(c, "aussen") else None
        rate, n = c.lern.rate(aussen)
        if rate is not None:
            a = rate
            liter = float(c.cfg("puffer_liter") or 1000)
            kw = liter * 1.163 * rate / 1000
            neu("Wärme", "Puffer kühlt ab", f"{_de(rate, 2)} K/h",
                f"Ohne Wärmezufuhr verliert der Puffer bei der jetzigen Außentemperatur etwa {_de(rate, 2)} K pro Stunde – das sind rund {_de(kw, 2)} kW Wärme, die ins Haus (und durch die Hülle) gehen.",
                _sicher(n, 6),
                "Hoher Wert? Nachts ohne Heizbedarf prüfen, ob der Puffer selbst Wärme verliert (Isolierung, Schwerkraftzirkulation, Rückschlagventile)." if rate > 1.5 else "")
        del a
    except Exception:  # noqa: BLE001
        pass
    # ---- Wärmebedarf des Hauses
    try:
        m = c.haus.modell
        if m:
            def bei(t: float) -> float:
                return max(0.0, m["a"] + m["b"] * t)
            neu("Wärme", "Wärmebedarf des Hauses", f"{_de(bei(0), 0)} kWh/Tag bei 0 °C",
                f"Gelernt aus {len(c.haus.punkte)} Tagen: bei −10 °C etwa {_de(bei(-10), 0)} kWh, bei 0 °C {_de(bei(0), 0)} kWh, bei +10 °C {_de(bei(10), 0)} kWh Wärme am Tag. "
                f"Heizgrenze ungefähr bei {_de(-m['a'] / m['b'], 0) if m.get('b') else '–'} °C.",
                _sicher(len(c.haus.punkte), 30),
                "")
    except Exception:  # noqa: BLE001
        pass
    # ---- Heizkurve
    try:
        b = c.strat.berater()
        if b.get("n", 0) >= 10:
            txt = f"{b['n']} Messpunkte Vorlauf ↔ Außentemperatur" + (f", davon {b['n_raum']} mit Raumtemperaturen." if b.get("n_raum") else ".")
            tipp = ""
            if b.get("senken_k") or b.get("vorschlag"):
                tipp = "Der Heizkurven-Berater (📈 Effizienz) schlägt eine niedrigere Kurve vor – jedes Grad weniger Vorlauf spart bei der Wärmepumpe rund 2–3 %."
            neu("Wärme", "Heizkurve", "gelernt", txt + " Die Hauszentrale passt den Vorlauf automatisch an, wenn „Vorlauf optimieren“ an ist.", _sicher(b["n"], 60), tipp)
    except Exception:  # noqa: BLE001
        pass
    # ---- Wärmetauscher
    try:
        w = c.wtcheck.bewertung()
        if w:
            neu("Miner", "Wärmetauscher Miner → Puffer", f"{_de(w['ua_jetzt'], 0)} W/K",
                f"Übertragung aktuell {_de(w['ua_jetzt'], 0)} W/K" + (f", {_de(w['verlust_pct'], 0)} % weniger als im Neuzustand." if w.get("verlust_pct") is not None else "."),
                0.8, "Reinigen/Spülen lohnt sich jetzt." if w.get("stufe") == "reinigen" else "")
    except Exception:  # noqa: BLE001
        pass
    # ---- Speicher-Wirkungsgrad & PV-Prognose (eigene Aufzeichnung)
    tage = {}
    try:
        tage = c.flussbilanz.energie().get("tage") or {}
        wg, lad, ent = speicher_wirkungsgrad(tage)
        if wg is not None:
            neu("Strom", "Speicher-Wirkungsgrad", f"{_de(wg * 100, 0)} %",
                f"Seit dem Nullstart {_de(lad, 0)} kWh geladen und {_de(ent, 0)} kWh entladen – von 1 kWh Sonnenstrom kommen rund {_de(wg * 100, 0)} % wieder heraus.",
                _sicher(lad, 150),
                "Unter 80 %? Eigenverbrauch des Speichers (Standby, Heizung im Winter) prüfen oder ihn nachts nicht leer laufen lassen." if wg < 0.8 else "")
    except Exception:  # noqa: BLE001
        pass
    try:
        prog_tage = {}
        pc = getattr(c, "pvcheck", None)
        for t in (getattr(pc, "tage", None) or []):
            if t.get("d") and t.get("prog"):
                prog_tage[str(t["d"])] = float(t["prog"])
        abw, n = prognose_treue(tage, prog_tage)
        if abw is not None:
            neu("Strom", "PV-Prognose", f"{'+' if abw >= 0 else ''}{_de(abw, 0)} %",
                f"Über {n} Tage lag die gemessene PV im Mittel {_de(abs(abw), 0)} % {'über' if abw >= 0 else 'unter'} der Prognose. Die Hauszentrale korrigiert das automatisch je Stunde.",
                _sicher(n, 21), "")
        else:
            f = c.prognose.anzeige(__import__("datetime").datetime.now()).get("faktor") if getattr(c, "prognose", None) else None
            if f:
                neu("Strom", "PV-Prognose", f"Faktor {_de(f, 2)}", f"Die Prognose wird mit dem gelernten Faktor {_de(f, 2)} an deine Anlage angepasst.", 0.5, "")
    except Exception:  # noqa: BLE001
        pass
    # ---- Fenster-Erkennung
    try:
        ex = getattr(c.heizopt, "_fenster_extra", {}) or {}
        if ex:
            namen = {r["id"]: r["name"] for r in c.raeume.cfg().get("liste", [])}
            neu("Räume", "Fenster-Erkennung angepasst", f"{len(ex)} Räume",
                "Nach „War nicht offen“ ist die Erkennung hier unempfindlicher: " + ", ".join(f"{namen.get(k, k)} +{_de(v, 1)} K" for k, v in ex.items()) + ".",
                1.0, "Häufig falsch? Einen Fensterkontakt nachrüsten – dann gibt es keine Vermutungen mehr.")
    except Exception:  # noqa: BLE001
        pass
    punkte.sort(key=lambda p: ("Strom", "Wärme", "Miner", "Räume").index(p["bereich"]) if p["bereich"] in ("Strom", "Wärme", "Miner", "Räume") else 9)
    return {"punkte": punkte, "seit": min(tage) if tage else None}
