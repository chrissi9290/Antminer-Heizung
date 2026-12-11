"""Alltag: Wochen- und Monatsbrief (Push), Duschen-Zähler, Familien-Pinnwand, „Was kostet mich …?“,
Jahresrückblick und zeitlich begrenzte Gäste-Links.

Reine Rechen-Funktionen stehen oben (testbar), die Klasse Alltag hängt sie an den Controller.
"""

from __future__ import annotations

import secrets
import time
from datetime import datetime, timedelta
from typing import Any

# ------------------------------------------------------------------ reine Funktionen

WASSER_KWH_JE_L_K = 1.163 / 1000


def duschen(liter: float, oben: float | None, unten: float | None, kalt: float = 10.0, dusch_l: float = 40.0, dusch_t: float = 38.0, min_t: float = 42.0) -> dict[str, Any]:
    """Wie viele warme Duschen stecken noch im Puffer/Warmwasser?

    Nutzbar ist Wasser über min_t (Mittel aus oben/unten, linear geschichtet). Eine Dusche: dusch_l Liter bei dusch_t,
    gemischt aus Puffer-Wasser und Kaltwasser – Puffer-Anteil = (dusch_t − kalt) / (T_puffer − kalt)."""
    if oben is None and unten is None:
        return {"anzahl": None}
    o = oben if oben is not None else unten
    u = unten if unten is not None else oben
    assert o is not None and u is not None
    # Anteil des Speichers über min_t bei linearer Schichtung
    if o <= min_t:
        anteil, t_mittel = 0.0, o
    elif u >= min_t:
        anteil, t_mittel = 1.0, (o + u) / 2
    else:
        anteil = (o - min_t) / max(0.1, o - u)
        t_mittel = (o + min_t) / 2
    nutz_l = liter * anteil
    if nutz_l <= 0 or t_mittel <= dusch_t:
        return {"anzahl": 0, "liter_warm": 0, "temp": round(o, 1)}
    puffer_je_dusche = dusch_l * (dusch_t - kalt) / (t_mittel - kalt)
    n = int(nutz_l // puffer_je_dusche)
    return {"anzahl": n, "liter_warm": round(nutz_l), "temp": round(o, 1), "je_dusche_l": round(puffer_je_dusche, 1)}


def kosten_fenster(kwh: float, dauer_h: float, stunden: list[dict[str, Any]], ab: int = 0, einsp: float = 0.08) -> list[dict[str, Any]]:
    """Kosten eines Vorgangs (kwh über dauer_h) für jeden möglichen Start.

    stunden: [{"t": ISO, "preis": €/kWh, "ueberschuss_kwh": erwarteter PV-Überschuss}] stündlich, aufsteigend.
    Sonnenstrom kostet nur die entgangene Einspeisevergütung, der Rest den Strompreis."""
    n = max(1, int(round(dauer_h)))
    je = kwh / n
    out = []
    for i in range(ab, len(stunden) - n + 1):
        eur = 0.0
        sonne = 0.0
        for s in stunden[i:i + n]:
            pv = min(je, max(0.0, float(s.get("ueberschuss_kwh") or 0)))
            eur += pv * einsp + (je - pv) * float(s.get("preis") or 0)
            sonne += pv
        out.append({"t": stunden[i]["t"], "eur": round(eur, 3), "sonne_pct": round(sonne / kwh * 100) if kwh else 0})
    return out


def wochen_zahlen(tage: dict[str, dict[str, Any]], spar: dict[str, Any], von: str, bis: str) -> dict[str, float]:
    s = {"pv": 0.0, "bezug": 0.0, "einsp": 0.0, "laden": 0.0, "entladen": 0.0, "eur": 0.0, "miner_waerme": 0.0, "tage": 0}
    for d, t in tage.items():
        if not von <= d <= bis:
            continue
        w = t.get("t") or [sum(float(h[i]) for h in (t.get("h") or {}).values()) for i in range(5)]
        for i, k in enumerate(("pv", "bezug", "einsp", "laden", "entladen")):
            s[k] += float(w[i])
        s["miner_waerme"] += float((t.get("w") or {}).get("miner") or 0)
        s["tage"] += 1
    for d, t in (spar.get("tage") or {}).items():
        if von <= d <= bis:
            s["eur"] += float(t.get("gesamt") or 0)
    verbrauch = s["pv"] + s["bezug"] + s["entladen"] - s["einsp"] - s["laden"]
    s["autarkie"] = round(max(0.0, min(100.0, (1 - s["bezug"] / verbrauch) * 100))) if verbrauch > 0.1 else None
    return s


def brief_text(art: str, a: dict[str, Any], b: dict[str, Any] | None, extra: list[str]) -> tuple[str, str]:
    def de(x: float, n: int = 0) -> str:
        return f"{x:,.{n}f}".replace(",", "X").replace(".", ",").replace("X", ".")

    titel = f"📬 {'Wochenbrief' if art == 'woche' else 'Monatsbrief'}: {de(a['eur'], 2)} € gespart"
    teile = [f"☀️ {de(a['pv'])} kWh Sonne", f"🔌 {de(a['bezug'])} kWh aus dem Netz"]
    if a.get("autarkie") is not None:
        teile.append(f"🎯 {a['autarkie']} % autark")
    if a["miner_waerme"] >= 1:
        teile.append(f"⛏️ {de(a['miner_waerme'])} kWh Miner-Wärme")
    text = " · ".join(teile) + "."
    if b and b.get("tage"):
        diff = a["eur"] - b["eur"]
        text += f" {'Mehr' if diff >= 0 else 'Weniger'} gespart als {'letzte Woche' if art == 'woche' else 'im Vormonat'} ({'+' if diff >= 0 else '−'}{de(abs(diff), 2)} €)."
    if extra:
        text += " " + " ".join(extra)
    return titel, text


def rueckblick(tage: dict[str, dict[str, Any]], spar_tage: dict[str, Any], jahr: str) -> dict[str, Any]:
    """Jahresrückblick (bzw. „bisher“) aus der eigenen Aufzeichnung."""
    zeilen = []
    for d in sorted(tage):
        if not d.startswith(jahr):
            continue
        t = tage[d]
        w = t.get("t") or [sum(float(h[i]) for h in (t.get("h") or {}).values()) for i in range(5)]
        verbrauch = w[0] + w[1] + w[4] - w[2] - w[3]
        aut = (1 - w[1] / verbrauch) * 100 if verbrauch > 0.5 else None
        zeilen.append({"d": d, "pv": w[0], "bezug": w[1], "einsp": w[2], "aut": aut, "eur": float((spar_tage.get(d) or {}).get("gesamt") or 0),
                       "miner": float((t.get("w") or {}).get("miner") or 0)})
    if not zeilen:
        return {"jahr": jahr, "tage": 0}
    sonnig = max(zeilen, key=lambda z: z["pv"])
    best = max(zeilen, key=lambda z: z["eur"])
    # beste Woche (7 aufeinanderfolgende Aufzeichnungstage)
    woche = None
    for i in range(0, max(1, len(zeilen) - 6)):
        f = zeilen[i:i + 7]
        e = sum(z["eur"] for z in f)
        if woche is None or e > woche[0]:
            woche = (e, f[0]["d"], f[-1]["d"])
    autark_tage = sum(1 for z in zeilen if z["aut"] is not None and z["aut"] >= 99)
    monate: dict[str, dict[str, float]] = {}
    for z in zeilen:
        m = monate.setdefault(z["d"][:7], {"pv": 0.0, "bezug": 0.0, "eur": 0.0})
        m["pv"] += z["pv"]
        m["bezug"] += z["bezug"]
        m["eur"] += z["eur"]
    return {
        "jahr": jahr, "tage": len(zeilen), "von": zeilen[0]["d"], "bis": zeilen[-1]["d"],
        "pv": round(sum(z["pv"] for z in zeilen), 1), "bezug": round(sum(z["bezug"] for z in zeilen), 1), "einsp": round(sum(z["einsp"] for z in zeilen), 1),
        "eur": round(sum(z["eur"] for z in zeilen), 2), "miner_waerme": round(sum(z["miner"] for z in zeilen), 1),
        "sonnigster": {"d": sonnig["d"], "pv": round(sonnig["pv"], 1)},
        "bester_tag": {"d": best["d"], "eur": round(best["eur"], 2)},
        "beste_woche": {"von": woche[1], "bis": woche[2], "eur": round(woche[0], 2)} if woche else None,
        "autark_tage": autark_tage,
        "monate": {k: {a: round(b, 1) for a, b in v.items()} for k, v in sorted(monate.items())},
    }


# ------------------------------------------------------------------ Klasse


class Alltag:
    def __init__(self, c: Any) -> None:
        self.c = c
        self.pinnwand: list[dict[str, Any]] = []
        self.gaeste: dict[str, dict[str, Any]] = {}
        self._brief_woche = ""
        self._brief_monat = ""
        self._dusch_gemeldet = 0.0

    # ---- Speichern
    def laden(self, d: dict[str, Any] | None) -> None:
        d = d or {}
        self.pinnwand = [x for x in d.get("pinnwand") or [] if isinstance(x, dict) and x.get("text")][-50:]
        self.gaeste = {k: v for k, v in (d.get("gaeste") or {}).items() if isinstance(v, dict) and float(v.get("bis") or 0) > time.time()}
        self._brief_woche = str(d.get("brief_woche") or "")
        self._brief_monat = str(d.get("brief_monat") or "")

    def daten(self) -> dict[str, Any]:
        return {"pinnwand": self.pinnwand[-50:], "gaeste": self.gaeste, "brief_woche": self._brief_woche, "brief_monat": self._brief_monat}

    def cfg(self, k: str, d: Any = None) -> Any:
        try:
            v = self.c.cfg(k)
        except Exception:  # noqa: BLE001
            v = None
        return d if v is None else v

    # ---- Duschen
    def duschen(self) -> dict[str, Any]:
        c = self.c
        liter = float(self.cfg("ww_liter", 0) or 0) or float(self.cfg("puffer_liter", 1000) or 1000) / (2 if c.ent("puffer1_oben") else 1)
        if c.ent("ww_temp"):
            o, u = c.f("ww_temp"), c.f("ww_temp")
        elif c.ent("puffer1_oben"):
            o, u = c.f("puffer1_oben"), c.f("puffer1_unten")
        else:
            o, u = c.f("puffer_oben"), c.f("puffer_unten")
        r = duschen(liter, o, u, dusch_l=float(self.cfg("dusche_liter", 40) or 40), min_t=float(self.cfg("dusche_min_t", 42) or 42))
        r["liter_speicher"] = round(liter)
        return r

    # ---- Pinnwand
    def notiz(self, text: str, von: str, bis: str | None = None) -> None:
        self.pinnwand.append({"id": secrets.token_hex(4), "t": time.time(), "text": text.strip()[:200], "von": von[:40], "bis": bis or ""})
        self.pinnwand = self.pinnwand[-50:]

    def notiz_weg(self, nid: str) -> None:
        self.pinnwand = [x for x in self.pinnwand if x.get("id") != nid]

    def pinnwand_aktuell(self) -> list[dict[str, Any]]:
        heute = datetime.now().date().isoformat()
        self.pinnwand = [x for x in self.pinnwand if not x.get("bis") or x["bis"] >= heute]
        return list(reversed(self.pinnwand))

    # ---- Was kostet mich …?
    def stunden_vorschau(self) -> list[dict[str, Any]]:
        from homeassistant.util import dt as dt_util

        c = self.c
        jetzt = dt_util.now().replace(minute=0, second=0, microsecond=0)
        prog: dict[int, float] = {}
        try:
            for ts, w in c.prognose.stunden().items():
                prog[int(ts)] = float(w)
        except Exception:  # noqa: BLE001
            pass
        grund = float(self.cfg("grundlast_w", 400) or 400) / 1000
        out = []
        for i in range(36):
            t = jetzt + timedelta(hours=i)
            p = c.preis_um(t)
            if p is None:
                p = c.festpreis()
            haus = None
            try:
                haus = c.ki.haus_kw(t.weekday(), t.hour)
            except Exception:  # noqa: BLE001
                haus = None
            pv_kw = prog.get(int(t.timestamp()), 0.0) / 1000
            out.append({"t": t.isoformat(), "preis": round(float(p), 4), "ueberschuss_kwh": round(max(0.0, pv_kw - (haus if haus is not None else grund)), 3)})
        return out

    def was_kostet(self, kwh: float, dauer_h: float) -> dict[str, Any]:
        st = self.stunden_vorschau()
        einsp = float(self.cfg("einspeiseverguetung", 0.08) or 0.08)
        f = kosten_fenster(kwh, dauer_h, st, 0, einsp)
        if not f:
            return {"jetzt": None}
        bis_heute = [x for x in f if x["t"][:10] == f[0]["t"][:10]]
        beste = min(f, key=lambda x: x["eur"])
        beste_heute = min(bis_heute, key=lambda x: x["eur"]) if bis_heute else None
        return {"jetzt": f[0], "beste": beste, "beste_heute": beste_heute, "alle": f[:30], "dyn": bool(self.c.dyn_tarif())}

    # ---- Briefe
    def _zahlen(self, von: str, bis: str) -> dict[str, Any]:
        from .ersparnis import berechnen

        roh = self.c.flussbilanz.tage
        tage = {d: {**t, "w": (roh.get(d) or {}).get("w") or {}} for d, t in (self.c.flussbilanz.energie().get("tage") or {}).items()}
        spar = berechnen(roh, self.c._settings())
        return wochen_zahlen(tage, spar, von, bis)

    def brief(self, art: str, jetzt: datetime | None = None) -> tuple[str, str]:
        jetzt = jetzt or datetime.now()
        if art == "woche":
            bis = (jetzt - timedelta(days=1)).date() if jetzt.weekday() == 0 else jetzt.date()
            von = bis - timedelta(days=6)
            a = self._zahlen(von.isoformat(), bis.isoformat())
            b = self._zahlen((von - timedelta(days=7)).isoformat(), (bis - timedelta(days=7)).isoformat())
        else:
            erster = jetzt.date().replace(day=1)
            ende = erster - timedelta(days=1)
            von = ende.replace(day=1)
            a = self._zahlen(von.isoformat(), ende.isoformat())
            vor_ende = von - timedelta(days=1)
            b = self._zahlen(vor_ende.replace(day=1).isoformat(), vor_ende.isoformat())
        extra = []
        try:
            n = self.pinnwand_aktuell()
            if n:
                extra.append(f"📌 {len(n)} Notiz{'en' if len(n) > 1 else ''} an der Pinnwand.")
        except Exception:  # noqa: BLE001
            pass
        return brief_text(art, a, b, extra)

    def tick(self) -> None:
        """Einmal je Minute: Wochenbrief So 18 Uhr, Monatsbrief am 1. um 9 Uhr, Duschen-Hinweis."""
        jetzt = datetime.now()
        n = getattr(self.c, "notifier", None)
        if n is None:
            return
        kw = jetzt.strftime("%G-W%V")
        if float(self.cfg("brief_woche", 1) or 0) and jetzt.weekday() == 6 and jetzt.hour >= 18 and self._brief_woche != kw:
            self._brief_woche = kw
            titel, text = self.brief("woche", jetzt)
            n._send("brief_woche", titel, text, [], force=True)
            self.c.save()
        mo = jetzt.strftime("%Y-%m")
        if float(self.cfg("brief_monat", 1) or 0) and jetzt.day == 1 and jetzt.hour >= 9 and self._brief_monat != mo:
            self._brief_monat = mo
            titel, text = self.brief("monat", jetzt)
            n._send("brief_monat", titel, text, [], force=True)
            self.c.save()
        grenze = float(self.cfg("dusche_push_unter", 0) or 0)
        if grenze > 0 and 6 <= jetzt.hour < 22 and time.time() - self._dusch_gemeldet > 6 * 3600:
            d = self.duschen()
            if d.get("anzahl") is not None and d["anzahl"] < grenze:
                self._dusch_gemeldet = time.time()
                n._send("duschen", "🚿 Warmes Wasser wird knapp", f"Nur noch etwa {d['anzahl']} warme Dusche{'n' if d['anzahl'] != 1 else ''} ({d['temp']} °C oben).", [], force=True)

    # ---- Gäste-Links
    def gast_neu(self, name: str, tage: float, wlan_name: str = "", wlan_pw: str = "") -> dict[str, Any]:
        token = secrets.token_urlsafe(18)
        self.gaeste[token] = {"name": name[:40] or "Gast", "bis": time.time() + max(0.1, min(60.0, tage)) * 86400, "wlan_name": wlan_name[:64], "wlan_pw": wlan_pw[:64], "erstellt": time.time()}
        return {"token": token, **self.gaeste[token]}

    def gast_weg(self, token: str) -> None:
        self.gaeste.pop(token, None)

    def gast(self, token: str) -> dict[str, Any] | None:
        g = self.gaeste.get(token)
        if not g or float(g.get("bis") or 0) < time.time():
            return None
        return g
