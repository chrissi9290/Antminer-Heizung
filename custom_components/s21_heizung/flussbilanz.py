"""Energiefluss-Rückblick: Wohin ging der Strom, woher kam die Wärme? (Tag/Woche/Monat/Jahr)

Jede Minute wird die Momentaufnahme des Energieflusses aufintegriert. Strom aus PV, Akku und Netz
wird anteilig auf die Verbraucher verteilt (jeder bekommt denselben Sonnen-, Akku- und Netzanteil);
Einspeisung kommt aus PV, Akku-Laden zählt als Verbraucher.
Wärme: Miner (Strom × Wasseranteil), Wärmepumpe (Strom + Umweltwärme).
"""

from __future__ import annotations

import time
from datetime import date, timedelta
from typing import Any

QUELLEN = ("pv", "akku", "v2h", "netz")
SENKEN = ("haus", "miner", "wp", "auto", "km", "akku_laden", "einsp")
TAKT_S = 60


def verteilen(f: dict[str, Any], haus_ersatz: float | None = None) -> tuple[dict[str, float], bool]:
    """Momentaufnahme (W) → Flüsse „quelle>senke“ (W). Zweites Ergebnis: PV geschätzt."""
    netz = float(f.get("netz") or 0)
    akku = float(f.get("akku") or 0)
    bezug, einsp = max(0.0, netz), max(0.0, -netz)
    laden, entladen = max(0.0, akku), max(0.0, -akku)
    v = {k: max(0.0, float(f.get(k) or 0)) for k in ("miner", "wp", "auto", "km")}
    geschaetzt = False
    pv = f.get("pv")
    haus = f.get("haus")
    if pv is None:
        # ohne Erzeugungssensor: Haus aus gelerntem Profil, PV als Rest
        geschaetzt = True
        haus = haus_ersatz if haus_ersatz is not None else 0.0
        pv = max(0.0, haus + sum(v.values()) + laden + einsp - bezug - entladen)
    v["haus"] = max(0.0, float(haus or 0))
    v["akku_laden"] = laden
    pv = max(0.0, float(pv))
    verbrauch = sum(v.values())
    pv_eigen = max(0.0, pv - einsp)
    out: dict[str, float] = {}
    if einsp > 0:
        out["pv>einsp"] = min(einsp, pv) if pv else einsp
    if verbrauch > 0:
        # Akku-Laden zuerst aus PV, dann anteilig
        rest = dict(v)
        if laden > 0 and pv_eigen > 0:
            x = min(laden, pv_eigen)
            out["pv>akku_laden"] = x
            rest["akku_laden"] -= x
            pv_eigen -= x
        r_sum = sum(rest.values())
        if r_sum > 0:
            anteile = {"pv": min(pv_eigen, r_sum), "akku": 0.0, "v2h": 0.0, "netz": 0.0}
            offen = r_sum - anteile["pv"]
            anteile["akku"] = min(entladen, offen)
            offen -= anteile["akku"]
            # Auto gibt per bidirektionalem Laden ans Haus ab (eigene Quelle, nicht Netz)
            anteile["v2h"] = min(max(0.0, float(f.get("v2h") or 0)), offen)
            offen -= anteile["v2h"]
            anteile["netz"] = max(0.0, offen)
            for q, menge in anteile.items():
                if menge <= 0:
                    continue
                for s, w in rest.items():
                    if w > 0:
                        out[f"{q}>{s}"] = out.get(f"{q}>{s}", 0.0) + menge * w / r_sum
    return out, geschaetzt


class Flussbilanz:
    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.tage: dict[str, dict[str, Any]] = {}
        self._t: float | None = None

    def laden(self, d: dict[str, Any] | None) -> None:
        d = d or {}
        self.tage = {str(k): dict(v) for k, v in (d.get("tage") or {}).items() if isinstance(v, dict)}

    def daten(self) -> dict[str, Any]:
        tage = dict(sorted(self.tage.items())[-400:])
        return {"tage": {k: {**v, "s": {a: round(b, 3) for a, b in v.get("s", {}).items()}, "w": {a: round(b, 3) for a, b in v.get("w", {}).items()}} for k, v in tage.items()}}

    def zuruecksetzen(self) -> None:
        self.tage = {}

    def tick(self) -> None:
        jetzt = time.monotonic()
        if self._t is not None and jetzt - self._t < TAKT_S:
            return
        dt = min(180.0, jetzt - self._t) if self._t is not None else 0.0
        self._t = jetzt
        if dt <= 0:
            return
        from homeassistant.util import dt as dt_util

        c = self.c
        f = c.fluss_daten() if hasattr(c, "fluss_daten") else {}
        if not f or f.get("netz") is None:
            return
        t = dt_util.now()
        haus = None
        if f.get("pv") is None and getattr(c, "ki", None) is not None:
            k = c.ki.haus_kw(t.weekday(), t.hour)
            haus = k * 1000 if k is not None else float(c.cfg("grundlast_w") or 400)
        flows, gesch = verteilen(f, haus)
        h = dt / 3600
        tag = self.tage.setdefault(t.date().isoformat(), {"s": {}, "w": {}, "min": 0})
        for k, w in flows.items():
            tag["s"][k] = tag["s"].get(k, 0.0) + w / 1000 * h
        mi_th = float(f.get("miner_th") or 0)
        wp_el, wp_th = float(f.get("wp") or 0), float(f.get("wp_th") or 0)
        if mi_th > 0:
            tag["w"]["miner"] = tag["w"].get("miner", 0.0) + mi_th / 1000 * h
            tag["w"]["miner_verlust"] = tag["w"].get("miner_verlust", 0.0) + max(0.0, float(f.get("miner") or 0) - mi_th) / 1000 * h
        if wp_th > 0:
            tag["w"]["wp_strom"] = tag["w"].get("wp_strom", 0.0) + min(wp_el, wp_th) / 1000 * h
            tag["w"]["wp_umwelt"] = tag["w"].get("wp_umwelt", 0.0) + max(0.0, wp_th - wp_el) / 1000 * h
        tag["min"] = tag.get("min", 0) + dt / 60
        # je Stunde die Grundgrößen (kWh) – für die Solar-Seite (eigene Aufzeichnung statt Energie-Dashboard)
        netz = float(f.get("netz") or 0)
        akku = float(f.get("akku") or 0)
        std = tag.setdefault("h", {}).setdefault(str(t.hour), [0.0, 0.0, 0.0, 0.0, 0.0])
        for i, w in enumerate((max(0.0, float(f.get("pv") or 0)), max(0.0, netz), max(0.0, -netz), max(0.0, akku), max(0.0, -akku))):
            std[i] = round(std[i] + w / 1000 * h, 5)
        if gesch:
            tag["pv_geschaetzt"] = True

    def energie(self) -> dict[str, Any]:
        """Eigene Aufzeichnung: je Tag und Stunde PV, Bezug, Einspeisung, Akku laden, Akku entladen (kWh)."""
        out: dict[str, Any] = {}
        for d, v in sorted(self.tage.items()):
            h = v.get("h") or {}
            if h:
                out[d] = {"h": h}
            else:  # Tage vor 7.0.6: nur aus den Flüssen
                s = v.get("s", {})
                out[d] = {"t": [round(x, 4) for x in (
                    sum(x for k, x in s.items() if k.startswith("pv>")),
                    sum(x for k, x in s.items() if k.startswith("netz>")),
                    sum(x for k, x in s.items() if k.endswith(">einsp")),
                    sum(x for k, x in s.items() if k.endswith(">akku_laden")),
                    sum(x for k, x in s.items() if k.startswith("akku>")))]}
        return {"tage": out, "erster_tag": min(self.tage) if self.tage else None}

    def zeitraum(self, art: str, ab: str | None = None) -> dict[str, Any]:
        from homeassistant.util import dt as dt_util

        heute = dt_util.now().date()
        try:
            ende = date.fromisoformat(ab) if ab else heute
        except ValueError:
            ende = heute
        if art == "tag":
            von, bis = ende, ende
        elif art == "woche":
            von, bis = ende - timedelta(days=6), ende
        elif art == "monat":
            von, bis = ende.replace(day=1), ende
        else:
            von, bis = ende.replace(month=1, day=1), ende
        s: dict[str, float] = {}
        w: dict[str, float] = {}
        n, gesch, minuten = 0, False, 0.0
        for d, v in self.tage.items():
            if von.isoformat() <= d <= bis.isoformat():
                n += 1
                minuten += float(v.get("min") or 0)
                gesch = gesch or bool(v.get("pv_geschaetzt"))
                for k, x in v.get("s", {}).items():
                    s[k] = s.get(k, 0.0) + x
                for k, x in v.get("w", {}).items():
                    w[k] = w.get(k, 0.0) + x
        quellen = {q: round(sum(x for k, x in s.items() if k.startswith(q + ">")), 2) for q in QUELLEN}
        senken = {z: round(sum(x for k, x in s.items() if k.endswith(">" + z)), 2) for z in SENKEN}
        pv = quellen["pv"] or 0.0
        eigen = pv - senken.get("einsp", 0.0)
        verbrauch = sum(v for k, v in senken.items() if k not in ("einsp", "akku_laden"))
        return {
            "art": art, "von": von.isoformat(), "bis": bis.isoformat(), "tage": n, "stunden": round(minuten / 60, 1),
            "fluesse": {k: round(v, 2) for k, v in s.items() if v >= 0.005},
            "waerme": {k: round(v, 2) for k, v in w.items() if v >= 0.005},
            "quellen": quellen, "senken": senken, "pv_geschaetzt": gesch,
            "eigenverbrauch_pct": round(eigen / pv * 100) if pv > 0.1 else None,
            "autarkie_pct": round((verbrauch - quellen.get("netz", 0.0)) / verbrauch * 100) if verbrauch > 0.1 else None,
            "erster_tag": min(self.tage) if self.tage else None,
        }
