"""Fahrplan für heute und morgen: Stunde für Stunde durchrechnen, was die Regelung tun wird.

Rein und testbar. Nutzt dieselbe Entscheidung wie die Automatik (controller.decide), füttert sie aber
mit vorhergesagten Werten: PV aus der Tages-Prognose (über den Tag verteilt), Außentemperatur aus der
Wettervorhersage und die gelernte Abkühlung des Puffers.
"""

from __future__ import annotations

import math
from datetime import datetime, timedelta
from typing import Any, Callable

# Tageslänge in Stunden je Monat (etwa 48° Nord) – Ersatz, wenn sun.sun fehlt
TAGESLAENGE = [8.7, 10.0, 11.8, 13.5, 15.0, 15.9, 15.5, 14.2, 12.4, 10.6, 9.0, 8.3]
RATE_ERSATZ = 0.8  # K/h, solange die Abkühlung noch nicht gelernt ist


def sonnenzeiten(tag: datetime, auf: float | None = None, unter: float | None = None) -> tuple[float, float]:
    """Sonnenauf- und -untergang als Stunde des Tages (lokal)."""
    if auf is not None and unter is not None and 3 <= auf < unter <= 23:
        return auf, unter
    laenge = TAGESLAENGE[tag.month - 1]
    mitte = 12.5 if tag.utcoffset() is None or (tag.utcoffset() or timedelta()).total_seconds() <= 3600 else 13.5
    return mitte - laenge / 2, mitte + laenge / 2


def pv_form(h0: float, h1: float, auf: float, unter: float) -> float:
    """Anteil der Tages-PV zwischen Stunde h0 und h1 (Sinusbogen von Auf- bis Untergang)."""
    a, b = max(h0, auf), min(h1, unter)
    if b <= a:
        return 0.0
    L = unter - auf
    # Integral von sin(pi*(h-auf)/L) / (2L/pi)
    return (math.cos(math.pi * (a - auf) / L) - math.cos(math.pi * (b - auf) / L)) / 2


def simulieren(
    jetzt: datetime,
    decide: Callable[[dict[str, Any], bool, bool], dict[str, Any]],
    inp: dict[str, Any],
    heizbedarf: bool,
    pv_rest: float | None,
    pv_morgen: float | None,
    temps: Callable[[datetime], float | None],
    rate: Callable[[float | None], float | None],
    cap_wh_k: float,
    grundlast: float,
    leer: float,
    waerme_anteil: float = 0.9,
    sonne: dict[str, tuple[float, float]] | None = None,
    preis: Callable[[datetime], float | None] | None = None,
    preis_modus: Callable[[datetime], str] | None = None,
    festpreis: float = 0.0,
    plan: Callable[[datetime], dict[str, Any] | None] | None = None,
    soll: Callable[[datetime], float | None] | None = None,
) -> dict[str, Any]:
    """Bis Mitternacht morgen in Stundenschritten rechnen."""
    sonne = sonne or {}
    heute = jetzt.date()
    ende = datetime.combine(heute + timedelta(days=2), datetime.min.time(), tzinfo=jetzt.tzinfo)
    zeiten = {}
    for d in (0, 1):
        tag = jetzt + timedelta(days=d)
        zeiten[(heute + timedelta(days=d)).isoformat()] = sonnenzeiten(tag, *sonne.get((heute + timedelta(days=d)).isoformat(), (None, None)))

    h_jetzt = jetzt.hour + jetzt.minute / 60
    auf0, unter0 = zeiten[heute.isoformat()]
    rest_anteil = pv_form(h_jetzt, 24, auf0, unter0)

    oben, unten = inp.get("oben"), inp.get("unten")
    if oben is None and unten is None:
        if not inp.get("kuehler"):
            return {"ok": False, "grund": "Puffer-Temperaturen fehlen"}
        oben = unten = 0.0  # Überschuss-Mining ohne Puffer: Temperaturen spielen keine Rolle
    oben = oben if oben is not None else unten
    unten = unten if unten is not None else oben
    wmax = inp["wmax"]
    hb = heizbedarf
    gelernt = rate(None) is not None
    stunden: list[dict[str, Any]] = []
    voll_um = kamin_ab = None
    summe: dict[str, dict[str, float]] = {}
    t = jetzt
    erst = True
    while t < ende:
        naechste = min(ende, (t + timedelta(hours=1)).replace(minute=0, second=0, microsecond=0))
        dauer = (naechste - t).total_seconds() / 3600
        tag = t.date().isoformat()
        auf, unter = zeiten.get(tag, (8.0, 16.0))
        h0 = t.hour + t.minute / 60
        h1 = h0 + dauer
        if tag == heute.isoformat():
            anteil = pv_form(h0, h1, auf, unter) / rest_anteil if rest_anteil > 0 else 0.0
            pv_kwh = (pv_rest or 0.0) * anteil
            rest_ab = (pv_rest or 0.0) * (pv_form(h0, 24, auf, unter) / rest_anteil if rest_anteil > 0 else 0)
        else:
            pv_kwh = (pv_morgen or 0.0) * pv_form(h0, h1, auf, unter)
            rest_ab = (pv_morgen or 0.0) * pv_form(h0, 24, auf, unter)
        pv_w = pv_kwh * 1000 / dauer if dauer > 0 else 0.0
        aussen = temps(t)
        i = dict(inp)
        i.update(
            {
                "oben": oben,
                "unten": unten,
                "pv": pv_w - grundlast if pv_rest is not None or tag != heute.isoformat() else None,
                "miner_w": 0.0,
                "prognose": rest_ab,
                "w1": min(wmax - 3, max(oben, unten) + 3),
                "w2": min(wmax - 3, max(oben, unten) + 3),
                "ww_aktiv": False,
                "speicher_aktiv": False,
            }
        )
        p_h = preis(t) if preis else None
        i["preis"] = p_h
        i["preis_modus"] = preis_modus(t) if preis_modus else ""
        vg = plan(t) if plan else None
        i["plan"] = vg
        if not erst:
            i["kamin_an"] = False
            i["vorheizen"] = False
        if pv_morgen is None and tag != heute.isoformat():
            i["pv"] = -grundlast
        d = decide(i, hb, False)
        hb = d["heizbedarf"]
        w = float(d["watt"])
        if i.get("kuehler"):
            zu = 0.0
        else:
            zu = w * waerme_anteil * dauer / cap_wh_k if cap_wh_k > 0 else 0.0
        r = rate(aussen)
        ab = (r if r is not None else RATE_ERSATZ) * dauer
        oben = min(wmax, oben + zu - ab)
        unten = min(wmax, unten + zu - ab)
        netz = max(0.0, w - max(0.0, pv_w - grundlast))
        s = summe.setdefault(tag, {"miner_kwh": 0.0, "netz_kwh": 0.0, "pv_kwh": 0.0, "stunden": 0.0, "netz_eur": 0.0})
        s["miner_kwh"] += w * dauer / 1000
        s["netz_kwh"] += netz * dauer / 1000
        s["netz_eur"] += netz * dauer / 1000 * (p_h if p_h is not None else festpreis)
        s["pv_kwh"] += pv_kwh
        if w > 0:
            s["stunden"] += dauer
        if voll_um is None and not i.get("kuehler") and str(d.get("grund", "")).startswith("Puffer voll"):
            voll_um = t.isoformat()
        if kamin_ab is None and not i.get("kuehler") and oben < leer:
            kamin_ab = t.isoformat()
        stunden.append(
            {
                "t": t.isoformat(),
                "w": int(w),
                "pv": int(max(0.0, pv_w)),
                "netz": int(netz),
                "oben": round(oben, 1),
                "unten": round(unten, 1),
                "aussen": round(aussen, 1) if aussen is not None else None,
                "grund": d.get("grund", ""),
                "preis": round(p_h * 100, 1) if p_h is not None else None,
                "klasse": i["preis_modus"] if not vg else ("billig" if vg.get("art") == "netz" else ""),
                "plan": (vg or {}).get("art") or "",
                "soll": round(soll(t), 1) if soll and soll(t) is not None else ((vg or {}).get("soll")),
            }
        )
        t = naechste
        erst = False
    return {
        "ok": True,
        "stunden": stunden,
        "voll_um": voll_um,
        "kamin_ab": kamin_ab,
        "tage": {k: {a: round(b, 2) for a, b in v.items()} for k, v in summe.items()},
        "gelernt": gelernt,
        "pv_fehlt": pv_rest is None and pv_morgen is None,
        "dyn": preis is not None,
        "berechnet": jetzt.isoformat(),
    }
