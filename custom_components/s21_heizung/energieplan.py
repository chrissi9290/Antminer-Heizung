"""Energieplan („eigene KI“): Hausspeicher, Wärmepumpe und Räume vorausschauend nach Preis und Sonne.

Rechnet Stunde für Stunde bis zum Ende der bekannten Strompreise (höchstens 48 h):
- Strompreis je Stunde (Börse; wo noch keine Preise da sind: gelernte Schätzung),
- PV je Stunde (eigene Prognose bzw. Tageswert verteilt),
- Hausverbrauch je Wochentag und Stunde (gelernt), geplanter Miner-Netzstrom,
- Wärmepumpe: Tagesverbrauch aus der Außentemperatur (gelernt), davon ein Teil verschiebbar.

1. Wärmepumpe: der verschiebbare Teil wandert aus teuren in günstige oder sonnige Stunden
   („anheben“ = SG-Ready-Empfehlung bzw. Räume etwas wärmer, „sperren“ = SG-Ready-Sperre bzw. Räume etwas kühler).
2. Hausspeicher: dynamische Programmierung über den Ladestand. Je Stunde eine von drei Betriebsarten:
   normal (Eigenverbrauch), halten (nicht entladen – für teurere Stunden aufheben), laden (aus dem Netz).
   Gesucht ist der Weg mit den geringsten Stromkosten über den ganzen Zeitraum (inkl. Verschleiß je kWh
   und dem Wert, den der Rest im Speicher am Ende noch hat).
3. Jede Stunde bekommt eine Begründung in Worten.

Gesteuert wird nur die aktuelle Stunde; alle 15 Minuten (und bei Abweichung) wird mit dem echten
Ladestand neu gerechnet. Handbetrieb und feste Zeitfenster haben immer Vorrang.
"""

from __future__ import annotations

import logging
import math
import time
from datetime import datetime, timedelta
from typing import Any, Callable

_LOGGER = logging.getLogger(__name__)

AKKU_AKTIONEN = ("normal", "halten", "laden")
WP_AKTIONEN = ("normal", "anheben", "sperren")
NAMEN = {
    "normal": "Normal", "halten": "Halten", "laden": "Laden",
    "anheben": "Anheben", "sperren": "Sperren", "auto": "Automatik",
}
STUFEN = 60  # Raster für den Ladestand


def _f(v: Any, d: float = 0.0) -> float:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return d
    return x if x == x else d


def _ct(eur: float | None) -> str:
    if eur is None:
        return "–"
    return f"{eur * 100:.1f}".replace(".", ",") + " ct"


def _kwh(x: float) -> str:
    return f"{x:.1f}".replace(".", ",") + " kWh"


def _lt(ts: float) -> datetime:
    """Zeitstempel → Ortszeit von Home Assistant."""
    try:
        from homeassistant.util import dt as dt_util

        return dt_util.as_local(dt_util.utc_from_timestamp(ts))
    except ImportError:  # Tests ohne Home Assistant
        return datetime.fromtimestamp(ts)


def _uhr(t: datetime) -> str:
    return t.strftime("%H")


def _spanne(a: datetime, b: datetime) -> str:
    """„17–21 Uhr“ (b = Beginn der letzten Stunde)."""
    ende = b + timedelta(hours=1)
    return f"{a.strftime('%H')}–{ende.strftime('%H')} Uhr"


def zeiten(ts: list[datetime]) -> str:
    """[17, 18, 19, 7, 8] → „07–09 und 17–20 Uhr“ (höchstens drei Spannen)."""
    ts = sorted(ts)
    spannen: list[list[datetime]] = []
    for t in ts:
        if spannen and t - spannen[-1][1] <= timedelta(hours=1):
            spannen[-1][1] = t
        else:
            spannen.append([t, t])
    teile = [f"{a.strftime('%H')}–{(b + timedelta(hours=1)).strftime('%H')}" for a, b in spannen[:3]]
    if not teile:
        return ""
    return (", ".join(teile[:-1]) + " und " + teile[-1] if len(teile) > 1 else teile[0]) + " Uhr"


# ------------------------------------------------------------------ Einstellungen prüfen
def fenster_pruefen(value: Any) -> list[dict[str, Any]]:
    """Feste Zeitfenster für Speicher und Wärmepumpe (Fahrplan)."""
    if not isinstance(value, list):
        raise ValueError("Zeitfenster: Liste erwartet")
    out = []
    for x in value[:30]:
        if not isinstance(x, dict):
            continue
        geraet = str(x.get("geraet") or "akku")
        if geraet not in ("akku", "wp"):
            continue
        aktion = str(x.get("aktion") or "")
        if aktion not in (AKKU_AKTIONEN if geraet == "akku" else WP_AKTIONEN):
            continue
        von, bis = str(x.get("von") or ""), str(x.get("bis") or "")
        try:
            for z in (von, bis):
                h, m = (int(p) for p in z.split(":"))
                if not (0 <= h <= 24 and 0 <= m < 60):
                    raise ValueError
        except ValueError:
            raise ValueError(f"Zeitfenster: Uhrzeit „{von}–{bis}“ ungültig (HH:MM)") from None
        tage = sorted({int(t) for t in (x.get("tage") if isinstance(x.get("tage"), list) else list(range(7))) if str(t).isdigit() and 0 <= int(t) <= 6})
        out.append({
            "geraet": geraet, "aktion": aktion, "von": von, "bis": bis, "tage": tage or list(range(7)),
            "soc": max(10.0, min(100.0, _f(x.get("soc"), 90))), "an": bool(x.get("an", True)),
            "name": str(x.get("name") or "")[:60],
        })
    return out


LASTEN_ARTEN = ("auto", "ww", "heizstab", "geraet")


def lasten_pruefen(value: Any) -> list[dict[str, Any]]:
    """Verbraucher mit Zeitfenster: E-Auto, Warmwasser, Heizstab, sonstige (Waschmaschine, Pool …)."""
    if not isinstance(value, list):
        raise ValueError("Verbraucher: Liste erwartet")
    out, ids = [], set()
    for x in value[:12]:
        if not isinstance(x, dict):
            continue
        art = str(x.get("art") or "geraet")
        if art not in LASTEN_ARTEN:
            continue
        for z in (x.get("bis") or "07:00", x.get("ab") or "00:00"):
            try:
                h, m = (int(p) for p in str(z).split(":"))
                assert 0 <= h <= 23 and 0 <= m < 60
            except (ValueError, AssertionError):
                raise ValueError(f"Verbraucher: Uhrzeit „{z}“ ungültig (HH:MM)") from None
        lid = "".join(c for c in str(x.get("id") or x.get("name") or art).lower() if c.isalnum() or c == "_")[:24] or art
        while lid in ids:
            lid += "2"
        ids.add(lid)
        tage = sorted({int(t) for t in (x.get("tage") if isinstance(x.get("tage"), list) else list(range(7))) if str(t).isdigit() and 0 <= int(t) <= 6})
        out.append({
            "id": lid, "art": art, "name": str(x.get("name") or {"auto": "E-Auto", "ww": "Warmwasser", "heizstab": "Heizstab", "geraet": "Gerät"}[art])[:40],
            "an": bool(x.get("an", True)), "kw": max(0.1, min(50.0, _f(x.get("kw"), 11 if art == "auto" else 2))),
            "kwh": max(0.0, min(200.0, _f(x.get("kwh"), 10 if art == "auto" else 4))),
            "bis": str(x.get("bis") or "07:00"), "ab": str(x.get("ab") or ""), "tage": tage or list(range(7)),
            "schalter": str(x.get("schalter") or "").strip()[:120], "soc_entitaet": str(x.get("soc_entitaet") or "").strip()[:120],
            "akku_kwh": max(0.0, min(200.0, _f(x.get("akku_kwh"), 60))), "ziel_soc": max(10.0, min(100.0, _f(x.get("ziel_soc"), 80))),
            "aus_hausakku": bool(x.get("aus_hausakku", art != "auto")),
            "legio_tag": int(_f(x.get("legio_tag"), -1)) if str(x.get("legio_tag", "")).lstrip("-").isdigit() else -1,
            "legio_kwh": max(0.0, min(20.0, _f(x.get("legio_kwh"), 2))),
        })
    return out


def naechste_frist(last: dict[str, Any], jetzt: datetime) -> tuple[datetime | None, datetime | None]:
    """Nächste Frist (bis) an einem erlaubten Tag und frühester Beginn (ab) davor."""
    h, m = (int(p) for p in last["bis"].split(":"))
    for d in range(0, 8):
        bis = (jetzt + timedelta(days=d)).replace(hour=h, minute=m, second=0, microsecond=0)
        if bis <= jetzt or bis.weekday() not in last["tage"]:
            continue
        ab = jetzt
        if last.get("ab"):
            ah, am = (int(p) for p in last["ab"].split(":"))
            a = bis.replace(hour=ah, minute=am)
            if a >= bis:
                a -= timedelta(days=1)
            ab = max(jetzt, a)
        return ab, bis
    return None, None


def _min(z: str) -> int:
    h, m = (int(p) for p in z.split(":"))
    return h * 60 + m


def fenster_um(fenster: list[dict[str, Any]], geraet: str, t: datetime) -> dict[str, Any] | None:
    """Welches feste Zeitfenster gilt zu Beginn der Stunde t? (über Mitternacht möglich)"""
    m = t.hour * 60 + t.minute
    for f in fenster:
        if not f.get("an", True) or f["geraet"] != geraet:
            continue
        a, b = _min(f["von"]), _min(f["bis"])
        if a == b:
            continue
        if a < b:
            if t.weekday() in f["tage"] and a <= m < b:
                return f
        else:  # über Mitternacht: Tag zählt ab Beginn
            if (t.weekday() in f["tage"] and m >= a) or ((t - timedelta(days=1)).weekday() in f["tage"] and m < b):
                return f
    return None


# ------------------------------------------------------------------ Verbraucher mit Zeitfenster (E-Auto, Warmwasser, Heizstab …)
def lasten_planen(stunden: list[dict[str, Any]], lasten: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Legt jeden Verbraucher in die günstigsten bzw. sonnigsten Stunden vor seiner Frist.

    Last: {id, name, kwh, kw, ab (datetime), bis (datetime), ohne_akku (bool)}. Vergleich „ohne Plan“: sofort ab „ab“."""
    info = []
    for s in stunden:
        s.setdefault("lasten", 0.0)
        s.setdefault("lasten0", 0.0)
        s.setdefault("lasten_ohne_akku", 0.0)
        s.setdefault("lasten0_ohne_akku", 0.0)
        s.setdefault("lasten_ids", [])
    for last in lasten:
        kwh = max(0.0, float(last.get("kwh") or 0))
        kw = max(0.1, float(last.get("kw") or 1))
        ab, bis = last.get("ab"), last.get("bis")
        idx = [i for i, s in enumerate(stunden) if (ab is None or s["t"] + timedelta(hours=1) > ab) and (bis is None or s["t"] < bis)]
        if kwh < 0.05 or not idx:
            info.append({"id": last["id"], "name": last.get("name", ""), "kwh": round(kwh, 1), "stunden": [], "grund": "nichts zu tun" if kwh < 0.05 else "keine Stunde im Zeitraum"})
            continue

        def platz(i: int) -> float:
            s = stunden[i]
            anteil = s["dauer"]
            if ab is not None and s["t"] < ab:
                anteil = min(anteil, max(0.0, (s["t"] + timedelta(hours=1) - ab).total_seconds() / 3600))
            return kw * anteil

        def kosten(i: int) -> float:
            s = stunden[i]
            ueb = s["pv"] - s["haus"] - s.get("wp0", 0.0) - s.get("miner", 0.0) - s["lasten"]
            return s["einsp"] if ueb >= kw * 0.5 * s["dauer"] else s["preis"]

        # Vergleich: sofort
        rest = kwh
        for i in idx:
            e = min(platz(i), rest)
            stunden[i]["lasten0"] += e
            if last.get("ohne_akku"):
                stunden[i]["lasten0_ohne_akku"] += e
            rest -= e
            if rest <= 1e-6:
                break
        # Plan: günstigste zuerst
        rest = kwh
        gewaehlt = []
        for i in sorted(idx, key=lambda i: (kosten(i), i)):
            e = min(platz(i), rest)
            if e <= 0:
                continue
            gewaehlt.append((i, e, kosten(i)))
            rest -= e
            if rest <= 1e-6:
                break
        for i, e, _k in gewaehlt:
            s = stunden[i]
            s["lasten"] += e
            if last.get("ohne_akku"):
                s["lasten_ohne_akku"] += e
            s["lasten_ids"].append(last["id"])
        geplant = sorted(i for i, _e, _k in gewaehlt)
        menge = sum(e for _i, e, _k in gewaehlt)
        schnitt = sum(e * k for _i, e, k in gewaehlt) / menge if menge else 0.0
        sofort = []
        r2 = kwh
        for i in idx:
            e = min(platz(i), r2)
            sofort.append((e, stunden[i]["preis"]))
            r2 -= e
            if r2 <= 1e-6:
                break
        m2 = sum(e for e, _p in sofort)
        schnitt0 = sum(e * pp for e, pp in sofort) / m2 if m2 else 0.0
        sonne = sum(e for i, e, k in gewaehlt if k == stunden[i]["einsp"])
        teile = [f"{zeiten([stunden[i]['t'] for i in geplant])}"]
        if sonne > 0.1:
            teile.append(f"{_kwh(sonne)} aus der Sonne")
        teile.append(f"Ø {_ct(schnitt)} statt {_ct(schnitt0)} sofort")
        if rest > 0.05:
            teile.append(f"⚠ {_kwh(rest)} passen nicht mehr bis {bis.strftime('%H:%M') if bis else 'zum Ende'}")
        info.append({"id": last["id"], "name": last.get("name", ""), "kwh": round(kwh, 1), "stunden": [stunden[i]["t"].isoformat() for i in geplant],
                     "ct": round(schnitt * 100, 1), "ct_sofort": round(schnitt0 * 100, 1), "fehlt_kwh": round(max(0.0, rest), 1), "grund": " · ".join(teile)})
    return info


# ------------------------------------------------------------------ Wärmepumpe
def wp_planen(stunden: list[dict[str, Any]], cfg: dict[str, Any]) -> None:
    """Verschiebt den flexiblen Teil des Wärmepumpen-Verbrauchs je Tag aus teuren in günstige/sonnige Stunden.

    Setzt je Stunde: wp (kWh geplant), wp_aktion, wp_grund. stunden[i]["wp0"] = Grundverbrauch ohne Plan.
    """
    anteil = max(0.0, min(0.8, _f(cfg.get("wp_verschieben"), 30) / 100))
    spread = _f(cfg.get("wp_spread_ct"), 4) / 100
    sperren = bool(cfg.get("wp_sperren"))
    boost_kw = max(0.3, _f(cfg.get("wp_boost_kw"), 1.5))
    verlust = 1.08  # vorgezogene Wärme geht zum Teil verloren
    for s in stunden:
        s["wp"] = s.get("wp0", 0.0)
        s["wp_aktion"] = "normal"
        s["wp_grund"] = ""
    if not cfg.get("wp_aktiv"):
        return
    tage: dict[str, list[int]] = {}
    for i, s in enumerate(stunden):
        tage.setdefault(s["t"].date().isoformat(), []).append(i)

    def kosten(i: int) -> float:
        s = stunden[i]
        ueb = s["pv"] - s["haus"] - s.get("miner", 0.0) - s["wp"] - s.get("lasten", 0.0)
        return s["einsp"] if ueb > 0.2 * s["dauer"] else s["preis"]

    for _tag, idx in tage.items():
        fest = {i: stunden[i]["fest_wp"] for i in idx if stunden[i].get("fest_wp")}
        frei = [i for i in idx if i not in fest]
        for i, a in fest.items():
            s = stunden[i]
            if a == "anheben":
                s["wp"] += boost_kw * s["dauer"]
            elif a == "sperren":
                s["wp"] = 0.0
            s["wp_aktion"] = a
            s["wp_grund"] = "fest eingeplant"
        budget = anteil * sum(stunden[i]["wp0"] for i in idx)
        if budget < 0.2 or len(frei) < 3:
            continue
        # Paare bilden: günstigste Stunde ⇄ teuerste Stunde, solange es sich lohnt
        for _ in range(48):
            if budget < 0.1:
                break
            billig = sorted((i for i in frei if stunden[i]["wp_aktion"] != "sperren" and stunden[i]["wp"] - stunden[i]["wp0"] < boost_kw * stunden[i]["dauer"] - 0.05), key=kosten)
            teuer = sorted((i for i in frei if stunden[i]["wp_aktion"] != "anheben" and stunden[i]["wp"] > 0.05), key=kosten, reverse=True)
            if not billig or not teuer:
                break
            b, t = billig[0], teuer[0]
            if b == t or kosten(t) - kosten(b) * verlust < spread:
                break
            sb, st = stunden[b], stunden[t]
            platz = boost_kw * sb["dauer"] - (sb["wp"] - sb["wp0"])
            weg_max = st["wp"] if sperren else max(0.0, st["wp"] - st["wp0"] * 0.4)
            menge = min(budget, platz / verlust, weg_max)
            if menge < 0.05:
                frei.remove(t if weg_max < 0.05 else b)
                if len(frei) < 2:
                    break
                continue
            sb["wp"] += menge * verlust
            st["wp"] -= menge
            budget -= menge
            sonne = sb["pv"] - sb["haus"] - sb.get("miner", 0.0) > 0.3 * sb["dauer"]
            sb["wp_aktion"] = "anheben"
            sb["wp_grund"] = (f"Sonnenstrom übrig – Haus und Wasser jetzt vorwärmen" if sonne else f"Strom günstig ({_ct(sb['preis'])}) – Wärme vorziehen") + f", spart später bei {_ct(st['preis'])}"
            st["wp_aktion"] = "sperren" if sperren and st["wp"] < 0.05 else "weniger"
            st["wp_grund"] = f"Strom teuer ({_ct(st['preis'])}) – das Haus zehrt von der vorgezogenen Wärme"
    for s in stunden:
        if s["wp_aktion"] == "weniger":
            if sperren and s["wp"] < 0.05:
                s["wp_aktion"] = "sperren"
            else:
                s["wp_aktion"] = "normal"
                s["wp_grund"] = "läuft von selbst weniger (Haus vorgewärmt)" if s["wp"] < s["wp0"] - 0.05 else ""


# ------------------------------------------------------------------ Speicher
def schritt(soc: float, aktion: str, pv: float, last: float, dauer: float, p: dict[str, float], ohne_akku: float = 0.0) -> tuple[float, float, float, float]:
    """Eine Stunde Speicher. Rückgabe: (neuer Ladestand kWh, Netzbezug kWh, Einspeisung kWh, entladen kWh).

    ohne_akku: Teil der Last, der nicht aus dem Hausspeicher kommen soll (E-Auto) – Sonne deckt erst das Haus, dann das Auto."""
    eta_l, eta_e = p["eta_l"], p["eta_e"]
    cmax, dmax = p["lade_kw"] * dauer, p["entlade_kw"] * dauer
    netto = pv - last
    bezug = einsp = ent = 0.0
    if aktion == "laden":
        ziel = max(soc, p["ziel"])
        ac = min(cmax, max(0.0, (ziel - soc) / eta_l))
        aus_pv = min(max(0.0, netto), ac)
        bezug = max(0.0, -netto) + (ac - aus_pv)
        rest = max(0.0, netto) - aus_pv
        soc += ac * eta_l
        # weiterer Sonnenstrom über das Ladeziel hinaus
        if rest > 0:
            c2 = min(cmax - ac, rest, max(0.0, (p["kap"] - soc) / eta_l))
            soc += c2 * eta_l
            rest -= c2
        einsp = rest
    elif netto >= 0:
        c = min(netto, cmax, max(0.0, (p["kap"] - soc) / eta_l))
        soc += c * eta_l
        einsp = netto - c
    else:
        bedarf = -netto
        haus_fehlt = max(0.0, (last - ohne_akku) - pv)
        if aktion == "normal":
            ent = min(haus_fehlt, bedarf, dmax, max(0.0, (soc - p["min"]) * eta_e))
            soc -= ent / eta_e
        bezug = bedarf - ent
    return min(p["kap"], max(0.0, soc)), bezug, einsp, ent


def akku_planen(stunden: list[dict[str, Any]], soc_kwh: float, p: dict[str, Any]) -> dict[str, Any]:
    """Dynamische Programmierung über Ladestand und vorige Betriebsart. Setzt je Stunde akku_aktion, soc (kWh), bezug, einsp, kosten.

    Ein kleiner Aufschlag je Wechsel der Betriebsart sorgt für ruhige Pläne (kein Laden–Halten–Laden im Stundentakt).
    """
    n = len(stunden)
    kap = max(0.5, p["kap"])
    stufen = STUFEN
    dx = kap / stufen
    wechsel = max(0.0, p.get("wechsel", 0.03))
    erlaubt_alle = ["normal", "halten", "laden"] if p.get("netzladen") else ["normal", "halten"]
    if not p.get("halten", True):
        erlaubt_alle = [a for a in erlaubt_alle if a != "halten"]
    A = list(AKKU_AKTIONEN)
    # Wert des Rests am Ende: das, was er später ersetzt (vorsichtig)
    preise = sorted(s["preis"] for s in stunden) or [0.3]
    median = preise[len(preise) // 2]
    end_wert = max(0.0, median * p["eta_e"] * 0.85 - p["verschleiss"])
    # V[t][vorige Aktion][Stufe]
    V = [[[0.0] * (stufen + 1) for _ in A] for _ in range(n + 1)]
    for k in range(len(A)):
        V[n][k] = [-(i * dx) * end_wert for i in range(stufen + 1)]

    def wert(t: int, k: int, s: float) -> float:
        x = max(0.0, min(stufen, s / dx))
        i = min(stufen - 1, int(x))
        a = x - i
        v = V[t][k]
        return v[i] * (1 - a) + v[i + 1] * a

    def erlaubt(t: int) -> list[str]:
        f = stunden[t].get("fest_akku")
        return [f] if f in AKKU_AKTIONEN else erlaubt_alle

    cache: dict[tuple[int, int, str], tuple[float, tuple[float, float, float, float]]] = {}

    def kosten(t: int, s: float, a: str, i: int | None = None) -> tuple[float, tuple[float, float, float, float]]:
        if i is not None and (t, i, a) in cache:
            return cache[(t, i, a)]
        h = stunden[t]
        last = h["haus"] + h["wp"] + h.get("miner", 0.0) + h.get("lasten", 0.0)
        pp = p
        if h.get("fest_akku") == "laden" and h.get("fest_soc") is not None:
            pp = dict(p)
            pp["ziel"] = h["fest_soc"] / 100 * kap
        r = schritt(s, a, h["pv"], last, h["dauer"], pp, h.get("lasten_ohne_akku", 0.0))
        einsp_preis = h["einsp"] if h["preis"] >= 0 else 0.0
        k = r[1] * h["preis"] - r[2] * einsp_preis + r[3] * p["verschleiss"]
        if i is not None:
            cache[(t, i, a)] = (k, r)
        return k, r

    for t in range(n - 1, -1, -1):
        akt = erlaubt(t)
        for i in range(stufen + 1):
            s = i * dx
            opts = []
            for a in akt:
                k, r = kosten(t, s, a, i)
                ka = A.index(a)
                opts.append((a, k + wert(t + 1, ka, r[0])))
            for kv, vor in enumerate(A):
                V[t][kv][i] = min(v + (wechsel if a != vor else 0.0) for a, v in opts)
    # vorwärts mit dem echten Ladestand
    s = max(0.0, min(kap, soc_kwh))
    vor = p.get("jetzt", "normal") if p.get("jetzt") in A else "normal"
    summe = 0.0
    for t in range(n):
        h = stunden[t]
        bester, best_v, best_r, best_k = "normal", math.inf, None, 0.0
        for a in erlaubt(t):
            k, r = kosten(t, s, a)
            v = k + wert(t + 1, A.index(a), r[0]) + (wechsel if a != vor else 0.0)
            if v < best_v - 1e-6:
                bester, best_v, best_r, best_k = a, v, r, k
        assert best_r is not None
        vor = bester
        if bester == "laden" and s >= (p["ziel"] if h.get("fest_soc") is None else h["fest_soc"] / 100 * kap) - 0.02 and not h.get("fest_akku"):
            bester = "halten"  # Ziel schon erreicht: wirkt wie Halten
        h["akku_aktion"] = bester
        h["soc_vor"] = s
        s = best_r[0]
        h["soc"] = s
        h["bezug"], h["einsp_kwh"], h["entladen"] = best_r[1], best_r[2], best_r[3]
        h["kosten"] = best_k
        summe += best_k
    return {"kosten": summe, "end_wert": end_wert, "soc_ende": s}


def ohne_plan(stunden: list[dict[str, Any]], soc_kwh: float, p: dict[str, Any]) -> float:
    """Vergleich: Speicher immer normal, Wärmepumpe wie gewohnt – was kostet das?"""
    s = soc_kwh
    summe = 0.0
    for h in stunden:
        s, bezug, einsp, ent = schritt(s, "normal", h["pv"], h["haus"] + h["wp0"] + h.get("miner", 0.0) + h.get("lasten0", 0.0), h["dauer"], p, h.get("lasten0_ohne_akku", 0.0))
        summe += bezug * h["preis"] - einsp * (h["einsp"] if h["preis"] >= 0 else 0.0) + ent * p["verschleiss"]
    return summe


def begruenden(stunden: list[dict[str, Any]], p: dict[str, Any]) -> None:
    """Je Stunde ein Satz, warum der Speicher so läuft."""
    n = len(stunden)
    kap = max(0.5, p["kap"])
    for t, h in enumerate(stunden):
        a = h["akku_aktion"]
        netto = h["pv"] - h["haus"] - h["wp"] - h.get("miner", 0.0) - h.get("lasten", 0.0)
        if h.get("fest_akku"):
            h["akku_grund"] = h.get("fest_grund") or "fest eingeplant"
            continue
        if a in ("laden", "halten"):
            # wofür? die nächsten Stunden, in denen entladen wird – bis die Sonne wieder lädt
            spaeter = []
            u0 = t + 1
            while u0 < n and stunden[u0]["akku_aktion"] == a:  # gleicher Block
                u0 += 1
            for u in range(u0, n):
                g = stunden[u]
                if g["akku_aktion"] == "laden" and a == "halten" and not spaeter:
                    continue  # wird gleich weiter geladen – der Grund kommt danach
                if g["akku_aktion"] == "laden" and spaeter:
                    break
                if g["entladen"] > 0.05:
                    spaeter.append(g)
                if g["pv"] - g["haus"] - g["wp"] > 0.5 and g["soc"] >= kap * 0.9:
                    break
            if spaeter:
                teuer = max(spaeter, key=lambda g: g["preis"])
                zeit = zeiten([g["t"] for g in spaeter if g["preis"] >= teuer["preis"] - 0.02])
                menge = sum(g["entladen"] for g in spaeter)
                if a == "laden":
                    pv_bis = sum(g["pv"] for g in stunden[t:t + 1 + len(spaeter)])
                    h["akku_grund"] = f"Netzstrom günstig ({_ct(h['preis'])}) – {_kwh(menge)} werden {zeit} gebraucht (bis {_ct(teuer['preis'])})" + (f"; die Sonne bringt bis dahin nur {_kwh(pv_bis)}" if pv_bis < menge else "")
                else:
                    h["akku_grund"] = f"Speicher aufheben für {zeit} – dort bis {_ct(teuer['preis'])} statt jetzt {_ct(h['preis'])}"
            else:
                h["akku_grund"] = "Netzstrom günstig – Speicher füllen" if a == "laden" else "Speicher aufheben – später teurer"
            if h["preis"] < 0:
                h["akku_grund"] = f"Negativer Strompreis ({_ct(h['preis'])}) – Laden bringt Geld"
        else:
            if netto > 0.05:
                h["akku_grund"] = "Sonne lädt den Speicher" if h["soc"] > h["soc_vor"] + 0.05 else "Speicher voll – Überschuss wird eingespeist"
            elif h["entladen"] > 0.05:
                h["akku_grund"] = "Speicher versorgt das Haus"
            elif h["soc_vor"] <= p["min"] + 0.05:
                h["akku_grund"] = "Speicher leer – Strom aus dem Netz"
            else:
                h["akku_grund"] = "Eigenverbrauch"


def bloecke(stunden: list[dict[str, Any]], key: str, grund: str) -> list[dict[str, Any]]:
    """Gleiche Aktionen hintereinander zusammenfassen (für die Liste „Was geplant ist“)."""
    out: list[dict[str, Any]] = []
    for h in stunden:
        a = h[key]
        if out and out[-1]["aktion"] == a and (a != "normal" or out[-1]["grund"] == h.get(grund, "")):
            b = out[-1]
            b["bis"] = (h["t"] + timedelta(hours=1)).isoformat()
            b["preis_max"] = max(b["preis_max"], h["preis"] * 100)
            b["preis_min"] = min(b["preis_min"], h["preis"] * 100)
            b["kwh"] += max(0.0, h.get("soc", 0) - h.get("soc_vor", 0)) if a == "laden" else 0
            b["soc_ende"] = h.get("soc_pct")
            continue
        out.append({
            "von": h["t"].isoformat(), "bis": (h["t"] + timedelta(hours=1)).isoformat(), "aktion": a,
            "grund": h.get(grund, ""), "preis_min": h["preis"] * 100, "preis_max": h["preis"] * 100,
            "kwh": max(0.0, h.get("soc", 0) - h.get("soc_vor", 0)) if a == "laden" else 0, "soc_ende": h.get("soc_pct"),
        })
    for b in out:
        b["preis_min"], b["preis_max"], b["kwh"] = round(b["preis_min"], 1), round(b["preis_max"], 1), round(b["kwh"], 1)
    return out


def planen(stunden: list[dict[str, Any]], soc_pct: float | None, cfg: dict[str, Any]) -> dict[str, Any]:
    """Gesamtplan. stunden: je Stunde {t, dauer, preis (€/kWh), einsp, pv, haus, wp0, miner, geschaetzt, fest_akku, fest_wp, fest_soc}."""
    if not stunden:
        return {"ok": False, "grund": "Keine Stunden zum Planen"}
    kap = max(0.0, _f(cfg.get("kap"), 0))
    p = {
        "kap": kap,
        "min": kap * max(0.0, min(90.0, _f(cfg.get("min_soc"), 10))) / 100,
        "ziel": kap * max(10.0, min(100.0, _f(cfg.get("ziel_soc"), 90))) / 100,
        "lade_kw": max(0.2, _f(cfg.get("lade_w"), 3000) / 1000),
        "entlade_kw": max(0.2, _f(cfg.get("entlade_w"), 5000) / 1000),
        "eta_l": math.sqrt(max(0.5, min(1.0, _f(cfg.get("wirkungsgrad"), 90) / 100))),
        "verschleiss": max(0.0, _f(cfg.get("verschleiss_ct"), 2) / 100),
        "netzladen": bool(cfg.get("netzladen", True)),
        "jetzt": cfg.get("jetzt"),
        "halten": bool(cfg.get("halten", True)),
    }
    p["eta_e"] = p["eta_l"]
    lasten_info = lasten_planen(stunden, cfg.get("lasten") or [])
    wp_planen(stunden, cfg)
    if kap > 0.2 and soc_pct is not None:
        soc_kwh = kap * max(0.0, min(100.0, soc_pct)) / 100
        res = akku_planen(stunden, soc_kwh, p)
        ohne = ohne_plan(stunden, soc_kwh, p)
        mit = res["kosten"]
        # fairer Vergleich: Unterschied im Rest-Ladestand am Ende mit dem Endwert bewerten
        s_ohne = soc_kwh
        for h in stunden:
            s_ohne = schritt(s_ohne, "normal", h["pv"], h["haus"] + h["wp0"] + h.get("miner", 0.0) + h.get("lasten0", 0.0), h["dauer"], p, h.get("lasten0_ohne_akku", 0.0))[0]
        mit -= (res["soc_ende"] - s_ohne) * res["end_wert"]
        begruenden(stunden, p)
    else:
        mit = ohne = 0.0
        s_kwh = 0.0
        for h in stunden:
            last = h["haus"] + h["wp"] + h.get("miner", 0.0) + h.get("lasten", 0.0)
            h["akku_aktion"] = "normal"
            h["akku_grund"] = "kein Speicher" if kap <= 0.2 else "Ladestand unbekannt"
            h["bezug"] = max(0.0, last - h["pv"])
            h["einsp_kwh"] = max(0.0, h["pv"] - last)
            h["entladen"] = 0.0
            h["soc"] = h["soc_vor"] = s_kwh
            einsp_preis = h["einsp"] if h["preis"] >= 0 else 0.0
            h["kosten"] = h["bezug"] * h["preis"] - h["einsp_kwh"] * einsp_preis
            mit += h["kosten"]
            last0 = h["haus"] + h["wp0"] + h.get("miner", 0.0) + h.get("lasten0", 0.0)
            ohne += max(0.0, last0 - h["pv"]) * h["preis"] - max(0.0, h["pv"] - last0) * einsp_preis
    for h in stunden:
        h["soc_pct"] = round(h["soc"] / kap * 100, 1) if kap > 0.2 and soc_pct is not None else None
    laden = [h for h in stunden if h["akku_aktion"] == "laden"]
    netz_laden = sum(min(max(0.0, h["soc"] - h["soc_vor"]), max(0.0, h["bezug"] - max(0.0, h["haus"] + h["wp"] + h.get("miner", 0.0) + h.get("lasten", 0.0) - h["pv"]))) for h in laden)
    out = {
        "ok": True,
        "kosten": round(mit, 2), "kosten_ohne": round(ohne, 2), "ersparnis": round(ohne - mit, 2),
        "netzladen_kwh": round(netz_laden, 1),
        "netzladen_ct": round(sum(h["preis"] for h in laden) / len(laden) * 100, 1) if laden else None,
        "bezug_kwh": round(sum(h["bezug"] for h in stunden), 1),
        "einsp_kwh": round(sum(h["einsp_kwh"] for h in stunden), 1),
        "pv_kwh": round(sum(h["pv"] for h in stunden), 1),
        "wp_verschoben_kwh": round(sum(max(0.0, h["wp"] - h["wp0"]) for h in stunden), 1),
        "stunden": [
            {
                "t": h["t"].isoformat(), "preis": round(h["preis"] * 100, 1), "geschaetzt": bool(h.get("geschaetzt")),
                "pv": round(h["pv"], 2), "haus": round(h["haus"], 2), "wp": round(h["wp"], 2), "wp0": round(h["wp0"], 2), "miner": round(h.get("miner", 0.0), 2),
                "akku": h["akku_aktion"], "akku_grund": h.get("akku_grund", ""), "soc": h["soc_pct"],
                "wp_aktion": h["wp_aktion"], "wp_grund": h.get("wp_grund", ""),
                "bezug": round(h["bezug"], 2), "einsp": round(h["einsp_kwh"], 2), "kosten": round(h["kosten"], 3),
                "fest": bool(h.get("fest_akku") or h.get("fest_wp")),
            }
            for h in stunden
        ],
        "akku_bloecke": bloecke(stunden, "akku_aktion", "akku_grund"),
        "wp_bloecke": [b for b in bloecke(stunden, "wp_aktion", "wp_grund") if b["aktion"] != "normal"],
        "lasten": lasten_info,
    }
    for h, o in zip(stunden, out["stunden"]):
        o["lasten"] = round(h.get("lasten", 0.0), 2)
        o["lasten_ids"] = h.get("lasten_ids", [])
    return out


# ------------------------------------------------------------------ Lernen: Wärmepumpe je Tag
def wp_regression(punkte: list[list[float]]) -> tuple[float, float] | None:
    """kWh/Tag = a + b·T (nur Heiztage). Rückgabe (a, b) oder None."""
    p = [x for x in punkte if x[1] > 0.3]
    if len(p) < 5:
        return None
    n = len(p)
    mx = sum(x[0] for x in p) / n
    my = sum(x[1] for x in p) / n
    sxx = sum((x[0] - mx) ** 2 for x in p)
    if sxx < 4:
        return None
    b = sum((x[0] - mx) * (x[1] - my) for x in p) / sxx
    if b > 0:
        return None
    return my - b * mx, b


# ------------------------------------------------------------------ Steuerung
class Energieplan:
    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.plan: dict[str, Any] = {}
        self.manuell: dict[str, dict[str, Any]] = {}
        self.wp_punkte: list[list[float]] = []  # [Außentemp Ø, kWh] je Tag
        self._wp_tag = {"tag": "", "kwh": 0.0, "temp": 0.0, "n": 0}
        self._at = -1e9
        self._mess_at = 0.0
        self._soc_plan: float | None = None
        self._gesendet: dict[str, Any] = {}
        self._gesendet_at = 0.0
        self.akku_jetzt = "normal"
        self.akku_jetzt_grund = ""
        self.wp_jetzt = "normal"
        self.wp_jetzt_grund = ""
        self.fehler = ""
        self.lasten_lauf: dict[str, dict[str, Any]] = {}  # je Verbraucher: Frist, schon erledigt (kWh), an?
        self.tage: dict[str, dict[str, float]] = {}  # Plan gegen Wirklichkeit je Tag
        self.haus_faktor = 1.0
        self.verlauf: list[list[float]] = []  # je Stunde [PV kWh, Haus kWh, Preis €/kWh] – Speicher-Rechner
        self._ist: dict[str, Any] = {}
        self._ist_at = 0.0

    # ---------------------------------------------- Speichern
    def laden(self, d: dict[str, Any] | None) -> None:
        d = d or {}
        self.manuell = {k: v for k, v in (d.get("manuell") or {}).items() if isinstance(v, dict) and _f(v.get("bis")) > time.time()}
        self.wp_punkte = [list(x) for x in (d.get("wp_punkte") or []) if isinstance(x, list) and len(x) == 2][-120:]
        self._wp_tag = d.get("wp_tag") or self._wp_tag
        self.lasten_lauf = d.get("lasten_lauf") or {}
        self.tage = d.get("tage") or {}
        self.haus_faktor = max(0.6, min(1.5, _f(d.get("haus_faktor"), 1.0)))
        self.verlauf = [x for x in (d.get("verlauf") or []) if isinstance(x, list) and len(x) == 3][-24 * 90:]

    def daten(self) -> dict[str, Any]:
        return {"manuell": self.manuell, "wp_punkte": self.wp_punkte[-120:], "wp_tag": self._wp_tag, "lasten_lauf": self.lasten_lauf,
                "tage": dict(sorted(self.tage.items())[-35:]), "haus_faktor": round(self.haus_faktor, 3),
                "verlauf": self.verlauf[-24 * 90:]}

    # ---------------------------------------------- Einstellungen
    def cfg(self, k: str, d: Any = 0.0) -> Any:
        v = self.c.cfg(k)
        return d if v is None or v == "" else v

    def aktiv(self) -> bool:
        return bool(_f(self.cfg("ep_aktiv"), 0))

    def laeuft(self) -> bool:
        """Aktiv, gerade etwas von Hand eingestellt oder Notstrom-Reserve nötig."""
        ns = getattr(self.c, "notstrom", None)
        return self.aktiv() or bool(self._man("akku") or self._man("wp")) or bool(ns and ns.aktiv()[0])

    def akku_art(self) -> str:
        return str(self.cfg("ep_akku_art", "keine") or "keine")

    def akku_steuerbar(self) -> bool:
        c, art = self.c, self.akku_art()
        if art == "direkt":
            return c.geraete.kann()["steuern"]
        if art == "schalter":
            return bool(c.ent("netzladen_schalter") or c.ent("akku_entladesperre"))
        if art == "select":
            return bool(c.ent("akku_modus"))
        if art == "reserve":
            return bool(c.ent("akku_reserve"))
        if art == "skripte":
            return bool(c.ent("akku_skript_normal") and (c.ent("akku_skript_halten") or c.ent("akku_skript_laden")))
        return False

    def kann_netzladen(self) -> bool:
        c, art = self.c, self.akku_art()
        if not _f(self.cfg("ep_netzladen", 1), 1):
            return False
        if art == "keine":
            return True  # nur Empfehlung
        if art == "direkt":
            return c.geraete.kann()["laden"]
        if art == "schalter":
            return bool(c.ent("netzladen_schalter"))
        if art == "select":
            return bool(str(self.cfg("ep_sel_laden", "") or ""))
        if art == "skripte":
            return bool(c.ent("akku_skript_laden"))
        return True  # Reserve hoch = laden

    def kann_halten(self) -> bool:
        c, art = self.c, self.akku_art()
        if art == "direkt":
            return c.geraete.kann()["halten"]
        if art == "schalter":
            return bool(c.ent("akku_entladesperre"))
        if art == "select":
            return bool(str(self.cfg("ep_sel_halten", "") or ""))
        if art == "skripte":
            return bool(c.ent("akku_skript_halten"))
        return True

    def hat_wp(self) -> bool:
        c = self.c
        return str(c.cfg("kessel") or "") == "wp" or bool(_f(c.cfg("wp_puffer"), 0)) or bool(c.ent("wp_leistung") or self.wp_sg())

    def wp_sg(self) -> bool:
        c = self.c
        return bool(c.ent("wp_sg1") or c.ent("wp_sg2")) or (bool(getattr(c, "geraete", None)) and c.geraete.hat_wp_sg())

    # ---------------------------------------------- Handbetrieb
    def manuell_setzen(self, geraet: str, modus: str, stunden: float, soc: float | None = None) -> None:
        if geraet not in ("akku", "wp"):
            raise ValueError("Gerät unbekannt")
        if modus == "auto":
            self.manuell.pop(geraet, None)
        else:
            if modus not in (AKKU_AKTIONEN if geraet == "akku" else WP_AKTIONEN):
                raise ValueError("Betriebsart unbekannt")
            h = max(0.25, min(48.0, stunden))
            self.manuell[geraet] = {"modus": modus, "bis": time.time() + h * 3600, "soc": max(10.0, min(100.0, soc if soc is not None else _f(self.cfg("ep_ziel_soc"), 90)))}
        self._at = -1e9  # sofort neu planen
        self.c.save()

    def _man(self, geraet: str) -> dict[str, Any] | None:
        m = self.manuell.get(geraet)
        if m and _f(m.get("bis")) > time.time():
            return m
        if m:
            self.manuell.pop(geraet, None)
        return None

    # ---------------------------------------------- Eingangsdaten
    def _wp_kwh_tag(self, temp: float | None) -> float:
        if not self.hat_wp() or temp is None:
            return 0.0
        grenze = _f(self.cfg("ep_wp_heizgrenze", 15), 15)
        reg = wp_regression(self.wp_punkte)
        if reg:
            a, b = reg
            return max(_f(self.cfg("ep_wp_ww_kwh", 2), 2), a + b * temp)
        k0 = _f(self.cfg("ep_wp_kwh_0grad", 20), 20)
        heiz = k0 * max(0.0, grenze - temp) / max(1.0, grenze)
        return heiz + _f(self.cfg("ep_wp_ww_kwh", 2), 2)

    def stunden_bauen(self, jetzt: datetime) -> tuple[list[dict[str, Any]], str]:
        """Eingangsdaten je Stunde. Rückgabe (stunden, Hinweis)."""
        from .fahrplan import pv_form, sonnenzeiten

        c = self.c
        h0 = jetzt.replace(minute=0, second=0, microsecond=0)
        dyn = c.dyn_tarif() and bool(c.preise)
        fest = float(c.cfg("strompreis") or 0.30)
        einsp = float(c.cfg("einspeiseverguetung") or 0.08)
        bekannt = sorted(t for t in c.preise if t >= h0) if dyn else []
        hinweis = ""
        if dyn and bekannt:
            ende = max(bekannt[-1] + timedelta(hours=1), h0 + timedelta(hours=24))
        else:
            ende = h0 + timedelta(hours=36)
            if not dyn:
                hinweis = "Fester Strompreis: geplant wird nur mit der Sonne."
        ende = min(ende, h0 + timedelta(hours=48))
        # PV je Stunde
        st_pv: dict[int, float] = {}
        if c.prognose is not None and c.prog_eigen():
            try:
                st_pv = c.prognose.stunden()
            except Exception:  # noqa: BLE001
                st_pv = {}
        tag_pv = {jetzt.date(): c.prog("rest"), (jetzt + timedelta(days=1)).date(): c.prog("morgen")}
        sonne = c._sonne() if hasattr(c, "_sonne") else {}
        fenster = self.cfg("ep_fenster", []) or []
        man_akku, man_wp = self._man("akku"), self._man("wp")
        tage_temp: dict[str, list[float]] = {}
        for t, v in getattr(c, "_wetter_h", []) or []:
            tage_temp.setdefault(t.date().isoformat(), []).append(v)
        miner = {}
        for s in (getattr(c, "fahrplan", {}) or {}).get("stunden") or []:
            try:
                miner[datetime.fromisoformat(s["t"]).replace(minute=0, second=0, microsecond=0)] = max(0.0, float(s.get("netz") or 0)) / 1000
            except (KeyError, ValueError, TypeError):
                pass
        grund_kw = float(c.cfg("grundlast_w") or 400) / 1000
        out = []
        t = h0
        geschaetzt_n = 0
        while t < ende:
            dauer = 1.0
            if t == h0:
                dauer = max(0.1, 1 - (jetzt.minute * 60 + jetzt.second) / 3600)
            p = c.preise.get(t) if dyn else fest
            if p is not None and hasattr(c, "m3_delta"):
                p = p + c.m3_delta(t)  # §14a Modul 3 auch bei festem Tarif / Preis-Sensor
            gesch = False
            if p is None:
                ct = c.ki.preis_schaetzung(t, [(k, c.preise[k] * 100) for k in bekannt[-24:]]) if hasattr(c, "ki") else None
                gesch = True
                geschaetzt_n += 1
                p = ct / 100 if ct is not None else (sum(c.preise[k] for k in bekannt) / len(bekannt) if bekannt else fest)
            # PV
            ts = int(t.timestamp())
            if st_pv:
                pv = st_pv.get(ts, 0.0) / 1000 * dauer
            else:
                tp = tag_pv.get(t.date())
                if tp is None:
                    pv = 0.0
                else:
                    tag = t.date().isoformat()
                    auf, unter = sonnenzeiten(t, *(sonne.get(tag) or (None, None)))
                    a = t.hour + (1 - dauer)
                    if t.date() == jetzt.date():
                        rest_anteil = pv_form(jetzt.hour + jetzt.minute / 60, 24, auf, unter)
                        pv = tp * pv_form(a, t.hour + 1, auf, unter) / rest_anteil if rest_anteil > 0.01 else 0.0
                    else:
                        pv = tp * pv_form(t.hour, t.hour + 1, auf, unter)
            haus_kw = c.ki.haus_kw(t.weekday(), t.hour) if hasattr(c, "ki") else None
            haus = (haus_kw if haus_kw is not None else grund_kw) * dauer * self.haus_faktor
            temps = tage_temp.get(t.date().isoformat())
            tt = sum(temps) / len(temps) if temps else c.aussen()
            wp0 = self._wp_kwh_tag(tt) / 24 * dauer
            if wp0 > 0 and temps:
                # nachts etwas mehr, mittags weniger (Außentemperatur der Stunde)
                th = c._temp_um(t) if hasattr(c, "_temp_um") else None
                if th is not None:
                    wp0 *= max(0.5, min(1.5, 1 + (tt - th) * 0.04))
            h = {"t": t, "dauer": dauer, "preis": float(p), "geschaetzt": gesch, "einsp": einsp, "pv": max(0.0, pv), "haus": haus, "wp0": wp0, "miner": miner.get(t, 0.0)}
            # Handbetrieb und feste Zeitfenster
            if man_akku and t.timestamp() < man_akku["bis"]:
                h["fest_akku"], h["fest_soc"], h["fest_grund"] = man_akku["modus"], man_akku.get("soc"), "von Hand"
            else:
                f = fenster_um(fenster, "akku", t)
                if f:
                    h["fest_akku"], h["fest_soc"], h["fest_grund"] = f["aktion"], f.get("soc"), f"Zeitfenster {f.get('name') or (f['von'] + '–' + f['bis'])}"
            if man_wp and t.timestamp() < man_wp["bis"]:
                h["fest_wp"] = man_wp["modus"]
            else:
                f = fenster_um(fenster, "wp", t)
                if f:
                    h["fest_wp"] = f["aktion"]
            out.append(h)
            t += timedelta(hours=1)
        if geschaetzt_n and dyn:
            hinweis = f"Preise ab {(bekannt[-1] + timedelta(hours=1)).strftime('%H')} Uhr geschätzt (gelerntes Muster) – die Börse veröffentlicht morgen ab etwa 13 Uhr."
        return out, hinweis

    # ---------------------------------------------- Planen
    def rechnen(self) -> None:
        from homeassistant.util import dt as dt_util

        c = self.c
        jetzt = dt_util.now()
        try:
            stunden, hinweis = self.stunden_bauen(jetzt)
            kap = c.speicher_kwh() if (c.ent("speicher_soc") or c.ent("speicher2_soc")) else 0.0
            cfg = {
                "kap": kap,
                "min_soc": self.cfg("ep_min_soc", 10), "ziel_soc": self.cfg("ep_ziel_soc", 90),
                "lade_w": self.cfg("ep_lade_w", 3000), "entlade_w": self.cfg("ep_entlade_w", 5000),
                "wirkungsgrad": self.cfg("ep_wirkungsgrad", 90), "verschleiss_ct": self.cfg("ep_verschleiss_ct", 2),
                "netzladen": self.kann_netzladen(), "halten": self.kann_halten(),
                "wp_aktiv": bool(_f(self.cfg("ep_wp", 0))) and self.hat_wp(),
                "wp_verschieben": self.cfg("ep_wp_verschieben", 30), "wp_spread_ct": self.cfg("ep_wp_spread_ct", 4),
                "wp_sperren": bool(_f(self.cfg("ep_wp_sperren", 0))) and self.wp_sg(),
                "wp_boost_kw": self.cfg("ep_wp_boost_kw", 1.5),
                "jetzt": self.akku_jetzt,
            }
            cfg["lasten"] = self._lasten(jetzt)
            ns = getattr(c, "notstrom", None)
            if ns and ns.aktiv()[0]:
                cfg["min_soc"] = max(_f(cfg["min_soc"], 10), ns.reserve())
            wg = self._wirkungsgrad_gemessen()
            if wg and _f(self.cfg("ep_wirkungsgrad_auto", 1), 1):
                cfg["wirkungsgrad"] = wg
            soc = c.soc()
            p = planen(stunden, soc, cfg)
            p["wirkungsgrad"] = {"wert": cfg["wirkungsgrad"], "gemessen": bool(wg and _f(self.cfg("ep_wirkungsgrad_auto", 1), 1))}
            p["haus_faktor"] = round(self.haus_faktor, 2)
            p["hinweis"] = hinweis
            p["berechnet"] = jetzt.isoformat()
            p["kap"] = round(kap, 1)
            p["soc_jetzt"] = round(soc, 1) if soc is not None else None
            p["dyn"] = c.dyn_tarif() and bool(c.preise)
            p["steuerung"] = {
                "akku": self.akku_steuerbar(), "akku_art": self.akku_art(), "netzladen": self.kann_netzladen(), "halten": self.kann_halten(),
                "wp": self.hat_wp() and bool(_f(self.cfg("ep_wp", 0))), "wp_sg": self.wp_sg(), "raeume": bool(_f(self.cfg("ep_raeume", 0))),
            }
            p["wp_gelernt"] = len(self.wp_punkte) if wp_regression(self.wp_punkte) else 0
            if ns:
                p["notstrom"] = ns.anzeige()
            p["autos"] = self._autos_planen(stunden, jetzt)
            self.plan = p
            self._soc_plan = (p["stunden"][0]["soc"] if p.get("stunden") else None)
            self.fehler = ""
        except Exception as err:  # noqa: BLE001
            _LOGGER.warning("Energieplan: Rechnen fehlgeschlagen", exc_info=True)
            self.fehler = f"{type(err).__name__}: {err}"
            self.plan = {"ok": False, "grund": self.fehler}

    # ---------------------------------------------- Bidirektionales Laden (Auto als Speicher)
    def _autos_planen(self, stunden: list[dict[str, Any]], jetzt: datetime) -> dict[str, Any]:
        from .geraete.bidi import auto_planen

        g = getattr(self.c, "geraete", None)
        if not g or not hasattr(g, "bidi"):
            return {}
        out = {}
        for x in g.bidi():
            cfg = dict(x.cfg)
            cfg["verschleiss_ct"] = _f(self.cfg("ep_verschleiss_ct", 2), 2) + 1
            soc = x.werte.get("soc")
            out[x.cfg["id"]] = {"name": x.cfg["name"], "soc": soc, "stunden": auto_planen(stunden, jetzt, None if soc is None else _f(soc), cfg)}
        return out

    def _autos_setzen(self) -> None:
        g = getattr(self.c, "geraete", None)
        if not g or not hasattr(g, "bidi"):
            return
        from homeassistant.util import dt as dt_util

        jetzt = dt_util.now()
        ns = getattr(self.c, "notstrom", None)
        warn, ng = ns.aktiv() if ns else (False, "")
        for x in g.bidi():
            aktion, grund = "normal", ""
            for st in ((self.plan.get("autos") or {}).get(x.cfg["id"]) or {}).get("stunden") or []:
                try:
                    t0 = datetime.fromisoformat(str(st.get("t")))
                except ValueError:
                    continue
                if t0 <= jetzt < t0 + timedelta(hours=1):
                    aktion, grund = st.get("aktion") or "normal", st.get("grund") or ""
                    break
            if warn:
                aktion, grund = "laden", f"{ng} – Auto voll halten"
            g.bidi_plan_setzen(x.cfg["id"], aktion, grund)

    # ---------------------------------------------- Verbraucher mit Zeitfenster
    def _lasten(self, jetzt: datetime) -> list[dict[str, Any]]:
        out = []
        for L in self.cfg("ep_lasten", []) or []:
            if not L.get("an", True):
                continue
            ab, bis = naechste_frist(L, jetzt)
            if bis is None:
                continue
            lauf = self.lasten_lauf.get(L["id"]) or {}
            if lauf.get("frist") != bis.isoformat():
                lauf = self.lasten_lauf[L["id"]] = {"frist": bis.isoformat(), "kwh": 0.0, "an": bool(lauf.get("an"))}
            if L["art"] == "auto":
                soc = None
                if L.get("soc_entitaet"):
                    st = self.c.hass.states.get(L["soc_entitaet"])
                    soc = _f(st.state, -1) if st is not None else -1
                    soc = soc if 0 <= soc <= 100 else None
                kwh = max(0.0, (L["ziel_soc"] - soc) / 100 * L["akku_kwh"]) / 0.9 if soc is not None else max(0.0, L["kwh"] - lauf["kwh"])
            else:
                kwh = L["kwh"] + (L["legio_kwh"] if L.get("legio_tag", -1) == bis.weekday() else 0.0)
                kwh = max(0.0, kwh - lauf["kwh"])
            out.append({"id": L["id"], "name": L["name"], "kwh": kwh, "kw": L["kw"], "ab": ab, "bis": bis, "ohne_akku": not L.get("aus_hausakku", True)})
        return out

    async def _lasten_schalten(self, dt_s: float) -> None:
        st = (self.plan.get("stunden") or [{}])[0]
        ids = set(st.get("lasten_ids") or [])
        for L in self.cfg("ep_lasten", []) or []:
            lauf = self.lasten_lauf.setdefault(L["id"], {"frist": "", "kwh": 0.0, "an": False})
            info = next((x for x in self.plan.get("lasten") or [] if x["id"] == L["id"]), None)
            soll = bool(L.get("an", True)) and L["id"] in ids and info is not None and info.get("kwh", 0) > 0.05
            if lauf.get("an") and 0 < dt_s < 600:
                lauf["kwh"] = lauf.get("kwh", 0.0) + L["kw"] * dt_s / 3600
            eid = L.get("schalter")
            if not eid or soll == bool(lauf.get("an")):
                continue
            dom = eid.split(".", 1)[0]
            try:
                if dom in ("switch", "input_boolean", "light"):
                    await self.c.dienst(dom, "turn_on" if soll else "turn_off", {"entity_id": eid}, blocking=True)
                elif soll and dom in ("script", "button", "input_button"):
                    await self.c.dienst(dom, "press" if dom != "script" else "turn_on", {"entity_id": eid}, blocking=False)
                lauf["an"] = soll
                _LOGGER.info("Energieplan: %s %s", L["name"], "an" if soll else "aus")
            except Exception:  # noqa: BLE001
                _LOGGER.warning("Energieplan: %s konnte nicht geschaltet werden", L["name"], exc_info=True)

    # ---------------------------------------------- Plan gegen Wirklichkeit
    def _wirkungsgrad_gemessen(self) -> float | None:
        try:
            werte = [x["wirkungsgrad"] for x in self.c.akku.anzeige(time.time()) if x.get("wirkungsgrad")]
        except Exception:  # noqa: BLE001
            return None
        return round(sum(werte) / len(werte), 1) if werte else None

    def _ist_messen(self, jetzt: datetime) -> None:
        """Echte Energieflüsse je Stunde aufsummieren und mit dem Plan dieser Stunde vergleichen."""
        try:
            f = self.c.fluss_daten()
        except Exception:  # noqa: BLE001
            return
        mono = time.monotonic()
        dt_s = mono - self._ist_at if self._ist_at else 0.0
        self._ist_at = mono
        stunde = jetzt.replace(minute=0, second=0, microsecond=0).isoformat()
        i = self._ist
        if i.get("h") != stunde:
            if i.get("h") and i.get("plan") and i.get("s", 0) > 2400:
                self._stunde_abschliessen(i)
            plan_h = next((x for x in (self.plan.get("stunden") or []) if x["t"] == stunde), None)
            i = self._ist = {"h": stunde, "plan": plan_h, "pv": 0.0, "haus": 0.0, "bezug": 0.0, "einsp": 0.0, "s": 0.0}
        if not 0 < dt_s < 600:
            return
        k = dt_s / 3600 / 1000
        netz = f.get("netz")
        i["pv"] += max(0.0, _f(f.get("pv"))) * k
        i["haus"] += max(0.0, _f(f.get("haus"))) * k
        if netz is not None:
            i["bezug"] += max(0.0, _f(netz)) * k
            i["einsp"] += max(0.0, -_f(netz)) * k
        i["s"] += dt_s

    def _stunde_abschliessen(self, i: dict[str, Any]) -> None:
        p = i["plan"]
        tag = i["h"][:10]
        d = self.tage.setdefault(tag, {"kosten_ist": 0.0, "kosten_plan": 0.0, "pv_ist": 0.0, "pv_plan": 0.0, "haus_ist": 0.0, "haus_plan": 0.0, "n": 0})
        preis = _f(p.get("preis")) / 100
        einsp = float(self.c.cfg("einspeiseverguetung") or 0.08) if preis >= 0 else 0.0
        anteil = min(1.0, i["s"] / 3600)
        d["kosten_ist"] += i["bezug"] * preis - i["einsp"] * einsp
        d["kosten_plan"] += _f(p.get("kosten"))
        d["pv_ist"] += i["pv"]
        d["pv_plan"] += _f(p.get("pv"))
        d["haus_ist"] += i["haus"] / max(0.3, anteil)
        d["haus_plan"] += _f(p.get("haus"))
        d["n"] += 1
        if anteil >= 0.8:  # für den Speicher-Rechner: echte Stundenwerte (PV, Haus, Preis)
            self.verlauf = (self.verlauf + [[round(i["pv"] / anteil, 3), round(i["haus"] / anteil, 3), round(preis, 4)]])[-24 * 90:]
        # Selbstkorrektur des Hausverbrauchs (langsam)
        if _f(p.get("haus")) > 0.05 and i["haus"] > 0:
            r = max(0.5, min(2.0, (i["haus"] / max(0.3, anteil)) / (_f(p.get("haus")) / max(0.01, self.haus_faktor))))
            self.haus_faktor = max(0.6, min(1.5, self.haus_faktor * 0.98 + r * 0.02))
        if len(self.tage) > 40:
            for k in sorted(self.tage)[:-35]:
                self.tage.pop(k, None)

    def speicher_rechner(self, preis_kwh_eur: float, extra: tuple[float, ...] | None = None) -> dict[str, Any]:
        from .speicherrechner import rechnen

        c = self.c
        kap = c.speicher_kwh() if (c.ent("speicher_soc") or c.ent("speicher2_soc")) else 0.0
        eta = (self._wirkungsgrad_gemessen() or _f(self.cfg("ep_wirkungsgrad", 90), 90)) / 100
        einsp = float(c.cfg("einspeiseverguetung") or 0.08)
        return rechnen(self.verlauf, kap, eta, preis_kwh_eur, einsp, bool(c.dyn_tarif() and c.preise), extra or (5.0, 10.0, 15.0))

    def kontrolle(self) -> dict[str, Any]:
        tage = []
        for tag, d in sorted(self.tage.items())[-14:]:
            if d.get("n", 0) < 12:
                continue
            tage.append({"tag": tag, **{k: round(v, 2) for k, v in d.items()}})
        pv_fehler = [abs(d["pv_ist"] - d["pv_plan"]) / max(1.0, d["pv_ist"]) for d in tage if d["pv_ist"] > 1]
        haus_fehler = [abs(d["haus_ist"] - d["haus_plan"]) / max(1.0, d["haus_ist"]) for d in tage if d["haus_ist"] > 1]
        return {
            "tage": tage, "haus_faktor": round(self.haus_faktor, 2), "wirkungsgrad": self._wirkungsgrad_gemessen(),
            "pv_treffer": round(100 - sum(pv_fehler) / len(pv_fehler) * 100) if pv_fehler else None,
            "haus_treffer": round(100 - sum(haus_fehler) / len(haus_fehler) * 100) if haus_fehler else None,
        }

    # ---------------------------------------------- Takt (jede Minute)
    async def tick(self) -> None:
        self._wp_messen()
        from homeassistant.util import dt as dt_util

        _jetzt = dt_util.now()
        dt_l = time.monotonic() - getattr(self, "_lasten_at", 0.0)
        self._lasten_at = time.monotonic()
        if self.aktiv():
            self._ist_messen(_jetzt)
        if not self.laeuft():
            if self._gesendet:
                await self._akku_setzen("normal", None, zwang=True)
                self._gesendet = {}
            self.plan = {}
            return
        soc = self.c.soc()
        neu = time.monotonic() - self._at > 900
        if self.plan.get("stunden"):
            try:
                t0 = datetime.fromisoformat(self.plan["stunden"][0]["t"])
                from homeassistant.util import dt as dt_util

                if dt_util.now() >= t0 + timedelta(hours=1):
                    neu = True
            except (ValueError, KeyError):
                neu = True
        if soc is not None and self._soc_plan is not None and abs(soc - self._soc_plan) > 10 and time.monotonic() - self._at > 120:
            neu = True
        if neu:
            self._at = time.monotonic()
            self.rechnen()
        st = (self.plan.get("stunden") or [{}])[0]
        # Speicher
        akku = st.get("akku") or "normal"
        grund = st.get("akku_grund") or ""
        m = self._man("akku")
        if m:
            akku, grund = m["modus"], "von Hand bis " + _lt(m["bis"]).strftime("%H:%M")
        ziel = None
        if akku == "laden":
            ziel = _f((m or {}).get("soc"), _f(self.cfg("ep_ziel_soc", 90), 90))
            from homeassistant.util import dt as dt_util

            f = fenster_um(self.cfg("ep_fenster", []) or [], "akku", dt_util.now())
            if not m and f:
                ziel = _f(f.get("soc"), ziel)
            if soc is not None and soc >= ziel:
                akku, grund = "halten", f"Ladeziel {ziel:.0f} % erreicht"
        ns = getattr(self.c, "notstrom", None)
        if ns and not m:
            an, ng = ns.aktiv()
            if an and soc is not None:
                res = ns.reserve()
                if soc < res - 0.5 and self.kann_netzladen():
                    akku, grund, ziel = "laden", f"{ng} – lädt auf {res:.0f} %", max(ziel or 0.0, res)
                elif soc <= res + 1 and akku == "normal" and self.kann_halten():
                    akku, grund = "halten", f"{ng} – hält {res:.0f} %"
        # Hausverstand steuert: Speicher-Aktion aus dem gemeinsamen 48-h-Plan
        hvj = self.c.hv_jetzt() if not m and hasattr(self.c, "hv_jetzt") else None
        if hvj is not None:
            akku, grund = hvj["akku"], "Hausverstand (gemeinsamer Plan)"
            ziel = float(hvj.get("soc_pct") or 100) if akku == "laden" else None
            if akku == "laden" and soc is not None and ziel is not None and soc >= ziel:
                akku, grund, ziel = "halten", "Hausverstand: Ziel erreicht", None
        # Negativer Strompreis: aus dem Netz voll laden – du bekommst Geld fürs Verbrauchen
        ex2 = getattr(self.c, "ex2", None)
        if not m and ex2 is not None and getattr(ex2, "neg", False) and _f(self.cfg("neg_netz_laden", 1), 1) and self.kann_netzladen() and (soc is None or soc < 99):
            akku, grund, ziel = "laden", "negativer Strompreis – lädt aus dem Netz", 100.0
        self.akku_jetzt, self.akku_jetzt_grund = akku, grund
        if self.akku_art() != "keine":
            await self._akku_setzen(akku, ziel)
        # Wärmepumpe (SG-Ready setzt waermequellen.wp_tick, Räume über raum_anpassen)
        wp = st.get("wp_aktion") or "normal"
        wg = st.get("wp_grund") or ""
        mw = self._man("wp")
        if mw:
            wp, wg = mw["modus"], "von Hand bis " + _lt(mw["bis"]).strftime("%H:%M")
        self.wp_jetzt, self.wp_jetzt_grund = wp, wg
        try:
            self._autos_setzen()
        except Exception:  # noqa: BLE001
            _LOGGER.debug("Energieplan: Autos nicht gesetzt", exc_info=True)
        if self.aktiv():
            await self._lasten_schalten(dt_l if getattr(self, "_lasten_alt", False) else 0.0)
            self._lasten_alt = True

    # ---------------------------------------------- Speicher schalten
    async def _akku_setzen(self, aktion: str, ziel: float | None, zwang: bool = False) -> None:
        c = self.c
        art = self.akku_art()
        if not zwang and self._gesendet.get("aktion") == aktion and self._gesendet.get("ziel") == ziel and time.monotonic() - self._gesendet_at < 3600:
            return
        try:
            if art == "direkt":
                c.geraete.speicher_setzen(aktion, ziel)
            elif art == "schalter":
                nl, sp = c.ent("netzladen_schalter"), c.ent("akku_entladesperre")
                if nl:
                    await self._an_aus(nl, aktion == "laden")
                if sp:
                    await self._an_aus(sp, aktion in ("halten", "laden"))
            elif art == "select":
                eid = c.ent("akku_modus")
                opt = str(self.cfg(f"ep_sel_{aktion}", "") or "") or str(self.cfg("ep_sel_normal", "") or "")
                if eid and opt:
                    dom = eid.split(".", 1)[0]
                    await c.dienst(dom, "select_option", {"entity_id": eid, "option": opt}, blocking=True)
            elif art == "reserve":
                eid = c.ent("akku_reserve")
                normal = _f(self.cfg("ep_reserve_normal", 10), 10)
                if aktion == "laden":
                    wert = ziel if ziel is not None else _f(self.cfg("ep_ziel_soc", 90), 90)
                elif aktion == "halten":
                    soc = c.soc()
                    wert = max(normal, round(soc)) if soc is not None else normal
                else:
                    wert = normal
                if eid:
                    dom = eid.split(".", 1)[0]
                    await c.dienst(dom, "set_value", {"entity_id": eid, "value": wert}, blocking=True)
                nl = c.ent("netzladen_schalter")
                if nl:
                    await self._an_aus(nl, aktion == "laden")
            elif art == "skripte":
                eid = c.ent(f"akku_skript_{aktion}") or (c.ent("akku_skript_halten") if aktion == "laden" else None)
                if eid and (self._gesendet.get("aktion") != aktion or zwang):
                    await c.dienst("script", "turn_on", {"entity_id": eid}, blocking=False)
            if self._gesendet.get("aktion") != aktion:
                _LOGGER.info("Energieplan: Speicher %s", NAMEN.get(aktion, aktion))
            self._gesendet = {"aktion": aktion, "ziel": ziel}
            self._gesendet_at = time.monotonic()
        except Exception:  # noqa: BLE001
            _LOGGER.warning("Energieplan: Speicher konnte nicht auf %s geschaltet werden", aktion, exc_info=True)
            self._gesendet_at = time.monotonic() - 3000  # in 10 min erneut versuchen

    async def _an_aus(self, eid: str, an: bool) -> None:
        dom = eid.split(".", 1)[0]
        if dom == "script":
            if an:
                await self.c.dienst("script", "turn_on", {"entity_id": eid}, blocking=False)
            return
        st = self.c.hass.states.get(eid)
        if st is not None and st.state == ("on" if an else "off"):
            return
        await self.c.dienst(dom, "turn_on" if an else "turn_off", {"entity_id": eid}, blocking=True)

    # ---------------------------------------------- Wärmepumpe: SG-Ready-Stufe
    def sg_ziel(self, strategie_aktiv: bool) -> tuple[int, str] | None:
        """SG-Ready-Stufe für jetzt oder None (Energieplan steuert die Wärmepumpe nicht)."""
        if not self.laeuft() or not self.wp_sg():
            return None
        hand = self._man("wp") is not None
        if not hand and (not self.aktiv() or not _f(self.cfg("ep_wp", 0)) or strategie_aktiv):
            return None
        a = self.wp_jetzt
        if a == "anheben":
            return 3, "Energieplan: " + (self.wp_jetzt_grund or "anheben")
        if a == "sperren":
            return 1, "Energieplan: " + (self.wp_jetzt_grund or "Sperre")
        return 2, "Energieplan: normal" + (f" – {self.wp_jetzt_grund}" if self.wp_jetzt_grund else "")

    # ---------------------------------------------- Räume
    def raum_anpassen(self, r: dict[str, Any], soll: float, grund: str, komfort: bool | None, jetzt: datetime) -> tuple[float, str]:
        if not self.laeuft() or not _f(self.cfg("ep_raeume", 0)) or r.get("modus") != "auto":
            return soll, grund
        liste = self.cfg("ep_raeume_liste", []) or []
        if liste and r.get("id") not in liste:
            return soll, grund
        a = self.wp_jetzt
        plus = _f(self.cfg("ep_raum_plus", 1.0), 1.0)
        minus = _f(self.cfg("ep_raum_minus", 0.5), 0.5)
        if a == "anheben":
            if komfort:
                return soll + plus, f"{grund} +{plus:.1f} K: Strom günstig/Sonne".replace(".", ",")
            from .raeume import naechster_start

            nx = naechster_start(r, jetzt, _f(self.cfg("ep_raum_vorlauf_h", 3), 3))
            if nx and nx[1] > soll:
                return nx[1], f"früher vorheizen für {nx[0].strftime('%H:%M')} – Strom günstig/Sonne"
        elif a == "sperren" and komfort and minus > 0:
            return soll - minus, f"{grund} −{minus:.1f} K: Strom teuer".replace(".", ",")
        return soll, grund

    # ---------------------------------------------- Wärmepumpe lernen (Tagesverbrauch je Außentemperatur)
    def _wp_messen(self) -> None:
        c = self.c
        if not c.ent("wp_leistung"):
            return
        jetzt = time.time()
        dt = jetzt - self._mess_at if self._mess_at else 0.0
        self._mess_at = jetzt
        if not 0 < dt < 600:
            return
        w = c.f("wp_leistung")
        if w is None:
            return
        if str(c.attr("wp_leistung", "unit_of_measurement") or "").lower() == "kw":
            w *= 1000
        from homeassistant.util import dt as dt_util

        tag = dt_util.now().date().isoformat()
        d = self._wp_tag
        if d.get("tag") != tag:
            if d.get("tag") and d.get("n", 0) > 600:  # mind. 10 h gemessen
                self.wp_punkte.append([round(d["temp"] / d["n"], 1), round(d["kwh"] * 24 * 3600 / max(1, d["n"] * 60), 2)])
                self.wp_punkte = self.wp_punkte[-120:]
            d = self._wp_tag = {"tag": tag, "kwh": 0.0, "temp": 0.0, "n": 0}
        a = c.aussen()
        d["kwh"] += max(0.0, w) / 1000 * dt / 3600
        if a is not None:
            d["temp"] += a
            d["n"] += 1

    # ---------------------------------------------- Anzeige
    def anzeige(self) -> dict[str, Any]:
        man = {}
        for g in ("akku", "wp"):
            m = self._man(g)
            if m:
                man[g] = {"modus": m["modus"], "bis": _lt(m["bis"]).isoformat(), "soc": m.get("soc")}
        return {
            "aktiv": self.aktiv(), "plan": self.plan, "manuell": man, "fehler": self.fehler,
            "jetzt": {"akku": self.akku_jetzt, "akku_grund": self.akku_jetzt_grund, "wp": self.wp_jetzt, "wp_grund": self.wp_jetzt_grund},
            "hat_wp": self.hat_wp(), "fenster": self.cfg("ep_fenster", []) or [],
            "lasten_cfg": self.cfg("ep_lasten", []) or [], "lasten_lauf": self.lasten_lauf, "kontrolle": self.kontrolle(),
            "geraete": self.c.geraete.anzeige() if getattr(self.c, "geraete", None) else {},
            "notstrom": self.c.notstrom.anzeige() if getattr(self.c, "notstrom", None) else {},
            "ausfall": self.c.ausfall.anzeige() if getattr(self.c, "ausfall", None) else {},
            "verlauf_tage": round(len(self.verlauf) / 24, 1),
        }

    def kurz(self) -> dict[str, Any]:
        if not self.laeuft():
            return {}
        return {"akku": self.akku_jetzt, "akku_grund": self.akku_jetzt_grund, "wp": self.wp_jetzt, "wp_grund": self.wp_jetzt_grund, "ersparnis": (self.plan or {}).get("ersparnis")}
