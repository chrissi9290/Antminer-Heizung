"""„Lohnt sich ein (größerer) Speicher?“ – aus deinen echten Messwerten gerechnet.

Grundlage sind die stündlich gemessenen Werte des Energieplans (PV-Erzeugung, Hausverbrauch, Strompreis) der letzten
Wochen. Für jede Speichergröße wird Stunde für Stunde nachgerechnet, wie viel Strom du gekauft und eingespeist hättest:
Überschuss laden, bei Bedarf entladen (Eigenverbrauch). Bei dynamischem Tarif zusätzlich: in den günstigsten Nachtstunden
aus dem Netz nachladen, wenn der Tagespreis deutlich höher ist (vorsichtig gerechnet).

Hochgerechnet aufs Jahr ist das eine Schätzung: Die Messwochen bilden die Jahreszeit ab, in der sie liegen – im Winter
fällt der Nutzen eines größeren Speichers kleiner aus, im Sommer größer. Je länger die Hauszentrale misst, desto besser.
"""

from __future__ import annotations

from typing import Any


def _f(v: Any, d: float = 0.0) -> float:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return d
    return x if x == x else d


def simulieren(verlauf: list[list[float]], kap: float, eta: float = 0.9, lade_kw: float | None = None, min_pct: float = 10.0,
               arbitrage: bool = False, einsp: float = 0.08) -> dict[str, float]:
    """verlauf: je Stunde [pv_kWh, haus_kWh, preis_€/kWh]. Ergebnis: Kosten, Bezug, Einspeisung (kWh)."""
    if kap <= 0:
        kosten = bezug = ein = 0.0
        for pv, haus, preis in verlauf:
            netto = pv - haus
            if netto >= 0:
                ein += netto
                kosten -= netto * (einsp if preis >= 0 else 0.0)
            else:
                bezug += -netto
                kosten += -netto * preis
        return {"kosten": kosten, "bezug": bezug, "einsp": ein, "zyklen": 0.0}
    eta_l = eta ** 0.5
    pmax = lade_kw if lade_kw else max(2.5, kap * 0.5)
    mn = kap * min_pct / 100
    soc = kap * 0.5
    kosten = bezug = ein = durchsatz = 0.0
    # Tageskennzahlen für das Nachladen aus dem Netz
    tage = [verlauf[i:i + 24] for i in range(0, len(verlauf), 24)]
    for tag in tage:
        preise = [x[2] for x in tag]
        teuer = sorted(preise)[-6:] if len(preise) >= 12 else []
        guenstig = sorted(preise)[:4] if len(preise) >= 12 else []
        grenze_g = max(guenstig) if guenstig else -1e9
        mittel_teuer = sum(teuer) / len(teuer) if teuer else 0.0
        # Bedarf von jeder Stunde an bis die Sonne wieder reicht (dafür lohnt Nachladen, mehr nicht)
        bis_sonne = [0.0] * len(tag)
        for i in range(len(tag)):
            b = 0.0
            for p, h, _ in tag[i:]:
                if p >= h:
                    break
                b += h - p
            bis_sonne[i] = b
        for i, (pv, haus, preis) in enumerate(tag):
            netto = pv - haus
            if netto >= 0:
                lad = min(netto, pmax, (kap - soc) / eta_l)
                soc += lad * eta_l
                durchsatz += lad
                rest = netto - lad
                ein += rest
                kosten -= rest * (einsp if preis >= 0 else 0.0)
            else:
                bed = -netto
                ent = min(bed, pmax, max(0.0, (soc - mn) * eta_l))
                soc -= ent / eta_l
                bed -= ent
                bezug += bed
                kosten += bed * preis
            if arbitrage and guenstig and preis <= grenze_g and mittel_teuer - preis / eta > 0.06:
                fehlt = bis_sonne[i + 1] if i + 1 < len(tag) else 0.0
                nach = min(pmax, (kap - soc) / eta_l, max(0.0, fehlt - (soc - mn) * eta_l) / eta)
                if nach > 0.01:
                    soc += nach * eta_l
                    bezug += nach
                    kosten += nach * preis
    return {"kosten": kosten, "bezug": bezug, "einsp": ein, "zyklen": durchsatz / kap if kap else 0.0}


def rechnen(verlauf: list[list[float]], kap_jetzt: float, eta: float = 0.9, preis_kwh_eur: float = 450.0, einsp: float = 0.08,
            dynamisch: bool = False, extra: tuple[float, ...] = (5.0, 10.0, 15.0), lebensdauer_j: float = 15.0) -> dict[str, Any]:
    tage = len(verlauf) / 24
    if tage < 7:
        return {"ok": False, "tage": round(tage, 1), "grund": f"Noch zu wenig Messdaten ({tage:.0f} von mindestens 7 Tagen). Der Energieplan muss dafür eingeschaltet sein."}
    faktor = 365 / tage
    basis = simulieren(verlauf, kap_jetzt, eta, arbitrage=dynamisch, einsp=einsp)
    ohne = simulieren(verlauf, 0.0, eta, einsp=einsp)
    zeilen = []
    for plus in extra:
        r = simulieren(verlauf, kap_jetzt + plus, eta, arbitrage=dynamisch, einsp=einsp)
        ersparnis = (basis["kosten"] - r["kosten"]) * faktor
        invest = plus * preis_kwh_eur
        zeilen.append({
            "plus_kwh": plus, "kap": kap_jetzt + plus, "ersparnis_jahr": round(ersparnis, 0),
            "autarkie": round(100 * (1 - r["bezug"] / max(0.01, sum(h for _, h, _ in verlauf))), 0),
            "invest": round(invest, 0), "amortisation_j": round(invest / ersparnis, 1) if ersparnis > 1 else None,
            "lohnt": bool(ersparnis > 1 and invest / ersparnis < lebensdauer_j * 0.8),
            "zyklen_jahr": round(r["zyklen"] * faktor, 0),
        })
    haus = sum(h for _, h, _ in verlauf)
    return {
        "ok": True, "tage": round(tage, 1), "kap_jetzt": kap_jetzt, "dynamisch": dynamisch,
        "jetzt": {"kosten_jahr": round(basis["kosten"] * faktor, 0), "autarkie": round(100 * (1 - basis["bezug"] / max(0.01, haus)), 0),
                  "ersparnis_ggu_ohne": round((ohne["kosten"] - basis["kosten"]) * faktor, 0)},
        "zeilen": zeilen, "preis_kwh_eur": preis_kwh_eur, "lebensdauer_j": lebensdauer_j,
        "hinweis": "Hochgerechnet aus den gemessenen Tagen – die Jahreszeit der Messung prägt das Ergebnis." if tage < 300 else "",
    }
