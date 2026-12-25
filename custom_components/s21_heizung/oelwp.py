"""Öl & Wärmepumpe (Version 8.1): Freigabe der Ölheizung und Ein/Aus der Wärmepumpe nach Puffer Mitte.

Reine Entscheidungslogik ohne Home Assistant – der Controller liest die Werte, ruft `entscheiden` und schaltet.

Regeln (nur in „Automatik“; in „Hand“ wird nichts geschaltet):
1. Wärmepumpe EIN, wenn Puffer Mitte < „Wiedereinschalten unter“.
   AUS, wenn Puffer Mitte ≥ „Puffer-Soll“ (nach der Mindestlaufzeit)
   oder sofort, wenn Puffer Mitte ≥ „Sperre über Puffer Mitte“ oder Puffer unten / Rücklauf zur Wärmepumpe ≥ „Sperre über
   Puffer unten“ (die FoxAIR verträgt höchstens 60 °C – der Kamin kann den Puffer auf 80 °C laden).
2. Öl FREI, wenn Puffer Mitte < „Öl freigeben unter“ und die Wärmepumpe den Puffer nicht hält: es ist kälter als
   „Außen kalt“ (−5 °C), Puffer Mitte fällt trotz laufender Wärmepumpe (30 min), die Wärmepumpe ist gesperrt, gestört
   oder gar nicht vorhanden.
   GESPERRT, wenn Puffer Mitte ≥ „Öl sperren über“ – frühestens nach der Mindestzeit der Freigabe.
3. Frostschutz: Puffer Mitte < „Frostschutz“ → Öl immer frei, egal was sonst gilt.
4. Kein Messwert für Puffer Mitte → Öl frei (sicher), Wärmepumpe wird nicht neu gestartet.
5. Nach einem Neustart ist das Gedächtnis leer: Öl wird freigegeben und die Mindestzeit beginnt (sicherer Zustand).

Es wird ausschließlich die Freigabe (Shelly in T2) geschaltet – alle Sicherheitsfunktionen der Ölheizung bleiben in der
Ölheizung.
"""

from __future__ import annotations

from typing import Any

VORGABEN = {
    "ow_wp_soll": 50.0, "ow_wp_ein": 45.0, "ow_wp_sperre": 55.0, "ow_wp_max_unten": 55.0,
    "ow_oel_ein": 45.0, "ow_oel_aus": 50.0, "ow_frost": 35.0,
    "ow_wp_min": 20.0, "ow_oel_min": 30.0, "ow_heiss": 75.0,
    "ow_aussen_kalt": -5.0, "ow_fall_k": 1.0,
}
MELDE_PAUSE_S = 6 * 3600


def mitte_aus(puffer: list[dict[str, float | None]]) -> tuple[float | None, str]:
    """Puffer Mitte über alle Puffer: echte Mitte-Fühler, sonst (oben + unten) / 2 je Puffer. → (Wert, Herkunft)."""
    werte, art = [], set()
    for p in puffer:
        m, o, u = p.get("mitte"), p.get("oben"), p.get("unten")
        if m is not None:
            werte.append(float(m))
            art.add("Fühler")
        elif o is not None and u is not None:
            werte.append((float(o) + float(u)) / 2)
            art.add("aus oben/unten gemittelt")
    if not werte:
        return None, "kein Fühler"
    return round(sum(werte) / len(werte), 2), " + ".join(sorted(art))


def _w(werte: dict[str, Any], k: str) -> float:
    v = werte.get(k)
    try:
        return float(v) if v is not None else VORGABEN[k]
    except (TypeError, ValueError):
        return VORGABEN[k]


def entscheiden(z: dict[str, Any], werte: dict[str, Any], mem: dict[str, Any], jetzt: float) -> dict[str, Any]:
    """z: mitte, unten_max, oben_max, wp_ruecklauf, aussen, wp_an (bool|None = unbekannt/nicht vorhanden),
    wp_vorhanden, oel_frei (bool|None), oel_vorhanden.
    mem: wird verändert (Zeiten, Verlauf, Meldungen). → {"wp": bool|None, "oel": bool|None, "gruende": [...], "meldungen": [...]}"""
    w = lambda k: _w(werte, k)  # noqa: E731
    mitte = z.get("mitte")
    gr: list[str] = []
    meld: list[tuple[str, str, str]] = []
    erster = not mem.get("gestartet")
    mem["gestartet"] = True

    # Verlauf Puffer Mitte (für „fällt trotz laufender Wärmepumpe“), 40 min
    verlauf = [x for x in mem.get("verlauf", []) if jetzt - x[0] <= 2400]
    if mitte is not None:
        verlauf.append([jetzt, float(mitte), bool(z.get("wp_an"))])
    mem["verlauf"] = verlauf

    # Laufzeiten aus dem tatsächlichen Zustand nachführen (auch wenn von Hand geschaltet wurde)
    if z.get("wp_an") is True and mem.get("wp_seit") is None:
        mem["wp_seit"] = jetzt
    if z.get("wp_an") is False:
        mem["wp_seit"] = None
    if z.get("oel_frei") is True and mem.get("oel_seit") is None:
        mem["oel_seit"] = jetzt
    if z.get("oel_frei") is False:
        mem["oel_seit"] = None

    # ---------------- Wärmepumpe
    wp: bool | None = None
    wp_gesperrt = False
    if z.get("wp_vorhanden"):
        an = bool(z.get("wp_an"))
        lauf_min = (jetzt - mem["wp_seit"]) / 60 if mem.get("wp_seit") is not None else 0.0
        unten = max([x for x in (z.get("unten_max"), z.get("wp_ruecklauf")) if x is not None], default=None)
        if mitte is not None and mitte >= w("ow_wp_sperre"):
            wp_gesperrt = True
            gr.append(f"Wärmepumpe gesperrt: Puffer Mitte {mitte:.1f} °C ≥ {w('ow_wp_sperre'):.1f} °C")
        elif unten is not None and unten >= w("ow_wp_max_unten"):
            wp_gesperrt = True
            gr.append(f"Wärmepumpe gesperrt: Puffer unten/Rücklauf {unten:.1f} °C ≥ {w('ow_wp_max_unten'):.1f} °C (Schutz der Wärmepumpe)")
        if wp_gesperrt:
            wp = False
        elif mitte is None:
            wp = None
            gr.append("Puffer Mitte unbekannt – Wärmepumpe bleibt wie sie ist")
        elif an:
            if mitte >= w("ow_wp_soll"):
                if lauf_min >= w("ow_wp_min"):
                    wp = False
                    gr.append(f"Wärmepumpe aus: Puffer-Soll {w('ow_wp_soll'):.1f} °C erreicht")
                else:
                    wp = True
                    gr.append(f"Wärmepumpe läuft noch: Mindestlaufzeit ({lauf_min:.0f}/{w('ow_wp_min'):.0f} min)")
            else:
                wp = True
        else:
            if mitte < w("ow_wp_ein"):
                wp = True
                gr.append(f"Wärmepumpe ein: Puffer Mitte {mitte:.1f} °C < {w('ow_wp_ein'):.1f} °C")
            else:
                wp = False
        if wp is True and not an:
            mem["wp_seit"] = jetzt
        if wp is False:
            mem["wp_seit"] = None

    # ---------------- Wärmepumpe hält den Puffer nicht?
    haelt_nicht: list[str] = []
    if not z.get("wp_vorhanden"):
        haelt_nicht.append("keine Wärmepumpe")
    elif wp_gesperrt:
        haelt_nicht.append("Wärmepumpe gesperrt")
    elif z.get("wp_an") is None and z.get("wp_vorhanden"):
        haelt_nicht.append("Wärmepumpe nicht erreichbar")
    aussen = z.get("aussen")
    if aussen is not None and aussen < w("ow_aussen_kalt"):
        haelt_nicht.append(f"Außen {aussen:.1f} °C < {w('ow_aussen_kalt'):.0f} °C")
    lauf = [x for x in verlauf if jetzt - x[0] <= 1800]
    if len(lauf) >= 3 and lauf[-1][0] - lauf[0][0] >= 1500 and all(x[2] for x in lauf):
        fall = lauf[0][1] - lauf[-1][1]
        if fall >= w("ow_fall_k"):
            haelt_nicht.append(f"Puffer fällt trotz Wärmepumpe ({fall:.1f} K in 30 min)")

    # ---------------- Öl
    oel: bool | None = None
    if z.get("oel_vorhanden"):
        frei = bool(z.get("oel_frei"))
        frei_min = (jetzt - mem["oel_seit"]) / 60 if mem.get("oel_seit") is not None else 0.0
        if mitte is None:
            oel = True
            gr.append("Öl frei: Puffer Mitte unbekannt (sicherer Zustand)")
        elif mitte < w("ow_frost"):
            oel = True
            gr.append(f"Öl frei: Frostschutz – Puffer Mitte {mitte:.1f} °C < {w('ow_frost'):.1f} °C")
        elif erster:
            oel = True
            gr.append("Öl frei: Neustart – sicherer Zustand, bis die Automatik neu entscheidet")
        elif frei:
            if mitte >= w("ow_oel_aus"):
                if frei_min >= w("ow_oel_min"):
                    oel = False
                    gr.append(f"Öl gesperrt: Puffer Mitte {mitte:.1f} °C ≥ {w('ow_oel_aus'):.1f} °C")
                else:
                    oel = True
                    gr.append(f"Öl bleibt frei: Mindestzeit ({frei_min:.0f}/{w('ow_oel_min'):.0f} min)")
            else:
                oel = True
        else:
            if mitte < w("ow_oel_ein") and haelt_nicht:
                oel = True
                gr.append(f"Öl frei: Puffer Mitte {mitte:.1f} °C < {w('ow_oel_ein'):.1f} °C und " + ", ".join(haelt_nicht))
            else:
                oel = False
        if oel is True and not frei:
            mem["oel_seit"] = jetzt
            meld.append(("ow_oel", "🛢️ Öl freigegeben", gr[-1] if gr else "Öl freigegeben"))
        if oel is False:
            mem["oel_seit"] = None

    # ---------------- Meldungen (höchstens alle 6 h je Art)
    gesendet = mem.setdefault("gemeldet", {})
    oben = z.get("oben_max")
    if oben is not None and oben > w("ow_heiss") and jetzt - float(gesendet.get("ow_heiss", -1e12)) > MELDE_PAUSE_S:
        meld.append(("ow_heiss", "🔥 Puffer sehr heiß", f"Puffer oben {oben:.1f} °C (Meldegrenze {w('ow_heiss'):.0f} °C)."))
    if mitte is not None and mitte < w("ow_frost") and jetzt - float(gesendet.get("ow_kalt", -1e12)) > MELDE_PAUSE_S:
        meld.append(("ow_kalt", "🥶 Puffer kalt", f"Puffer Mitte {mitte:.1f} °C – unter {w('ow_frost'):.0f} °C. Öl ist freigegeben."))
    for art, _t, _x in meld:
        if art != "ow_oel":
            gesendet[art] = jetzt
    return {"wp": wp, "oel": oel, "gruende": gr, "meldungen": meld, "haelt_nicht": haelt_nicht, "wp_gesperrt": wp_gesperrt}
