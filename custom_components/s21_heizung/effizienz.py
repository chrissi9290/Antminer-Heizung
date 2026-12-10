"""Seite „📈 Effizienz“: Autarkie-Ziel, Dauerverbraucher, PV-Gesundheit, Wärmepumpe (Heizkurve, Takten, Abtauen, COP je
Monat) und „Was wäre wenn?“ – alles aus den eigenen Messwerten.

Dauerverbraucher: Zwischen 1 und 5 Uhr wird jede Minute der Hausverbrauch (ohne Miner, Wärmepumpe, Auto, Speicher) und
die Leistung jedes direkt verbundenen Zählers/Steckers notiert. Am Morgen bleibt je Nacht ein Wert: der untere Teil der
Messungen (so stören kurze Spitzen wie der Kühlschrank-Kompressor nicht). Das ist die Grundlast – sie läuft 8 760 h im Jahr.
"""

from __future__ import annotations

import time
from datetime import datetime, timedelta
from statistics import median
from typing import Any

# typische Monatsmittel der Außentemperatur in Deutschland (DWD 1991–2020, gerundet) – für Jahres-Hochrechnungen
MONATS_TEMP = [0.9, 1.6, 4.6, 8.9, 13.0, 16.2, 18.2, 17.9, 14.0, 9.6, 5.1, 1.9]
MONATS_TAGE = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]


def _f(v: Any, d: float = 0.0) -> float:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return d
    return x if x == x else d


def grundlast_wert(werte: list[float]) -> float | None:
    """Grundlast einer Nacht: Median der unteren 40 % (Spitzen fallen raus)."""
    w = sorted(x for x in werte if x is not None and x >= 0)
    if len(w) < 20:
        return None
    return round(median(w[: max(5, int(len(w) * 0.4))]), 1)


class Grundlast:
    def __init__(self) -> None:
        self.naechte: list[list[Any]] = []  # [datum, W]
        self.geraete: dict[str, list[list[Any]]] = {}  # Name → [[datum, W], …]
        self._lauf: dict[str, list[float]] = {}
        self._nacht = ""

    def laden(self, d: dict[str, Any] | None) -> None:
        d = d or {}
        self.naechte = [x for x in d.get("naechte") or [] if isinstance(x, list) and len(x) == 2][-60:]
        self.geraete = {k: [x for x in v if isinstance(x, list) and len(x) == 2][-60:] for k, v in (d.get("geraete") or {}).items() if isinstance(v, list)}

    def daten(self) -> dict[str, Any]:
        return {"naechte": self.naechte[-60:], "geraete": {k: v[-60:] for k, v in self.geraete.items()}}

    def tick(self, jetzt: datetime, haus_w: float | None, geraete_w: dict[str, float]) -> None:
        nacht = jetzt.date().isoformat()
        if 1 <= jetzt.hour < 5:
            if self._nacht != nacht:
                self._lauf, self._nacht = {}, nacht
            if haus_w is not None:
                self._lauf.setdefault("_haus", []).append(haus_w)
            for k, v in geraete_w.items():
                self._lauf.setdefault(k, []).append(v)
        elif self._nacht and jetzt.hour >= 5:
            self.abschliessen()

    def abschliessen(self) -> None:
        if not self._nacht:
            return
        for k, werte in self._lauf.items():
            g = grundlast_wert(werte)
            if g is None:
                continue
            if k == "_haus":
                self.naechte = [x for x in self.naechte if x[0] != self._nacht][-59:] + [[self._nacht, g]]
            else:
                self.geraete[k] = [x for x in self.geraete.get(k, []) if x[0] != self._nacht][-59:] + [[self._nacht, g]]
        self._lauf, self._nacht = {}, ""

    def anzeige(self, preis_eur: float) -> dict[str, Any]:
        letzte = [w for _d, w in self.naechte[-14:]]
        out: dict[str, Any] = {"naechte": self.naechte[-30:], "n": len(self.naechte)}
        if letzte:
            w = median(letzte)
            out.update(w=round(w), kwh_jahr=round(w * 8.76), eur_jahr=round(w * 8.76 * preis_eur))
            # Einschätzung: 1–2 Personen ~ 60–120 W, Familie ~ 100–200 W
            out["urteil"] = "niedrig" if w < 80 else "normal" if w < 160 else "hoch" if w < 300 else "sehr hoch"
            if len(self.naechte) >= 14:
                alt = median([w2 for _d, w2 in self.naechte[-28:-14]]) if len(self.naechte) >= 28 else None
                if alt:
                    out["trend_w"] = round(w - alt)
        geraete = []
        for k, v in self.geraete.items():
            ww = [x for _d, x in v[-14:]]
            if not ww:
                continue
            m = median(ww)
            if m < 1:
                continue
            geraete.append({"name": k, "w": round(m, 1), "eur_jahr": round(m * 8.76 * preis_eur)})
        out["geraete"] = sorted(geraete, key=lambda x: -x["w"])[:15]
        return out


def autarkie_ziel(bilanz: Any, ziel_pct: float) -> dict[str, Any]:
    """Stand gegenüber dem Autarkie-Ziel – heute, Monat, Jahr – und wer am meisten Netzstrom zieht."""
    out: dict[str, Any] = {"ziel": ziel_pct}
    for art in ("tag", "monat", "jahr"):
        try:
            z = bilanz.zeitraum(art)
        except Exception:  # noqa: BLE001
            continue
        out[art] = {"autarkie": z.get("autarkie_pct"), "eigen": z.get("eigenverbrauch_pct"), "netz_kwh": round(_f((z.get("quellen") or {}).get("netz")), 1),
                    "tage": z.get("tage")}
        if art == "monat":
            # Netzstrom je Verbraucher (aus den aufgeteilten Flüssen „netz>…“)
            fl = z.get("fluesse") or {}
            namen = {"haus": "🏠 Haus", "miner": "⛏️ Miner", "wp": "♨️ Wärmepumpe", "auto": "🚗 E-Auto", "km": "🎰 kleine Miner", "akku_laden": "🔋 Speicher laden"}
            netz = sorted(((namen.get(k.split(">")[1], k.split(">")[1]), v) for k, v in fl.items() if k.startswith("netz>") and v > 0.05), key=lambda x: -x[1])
            out["netz_verbraucher"] = [{"name": n, "kwh": round(v, 1)} for n, v in netz[:6]]
    j = out.get("jahr", {}).get("autarkie")
    if j is not None and ziel_pct:
        out["erreicht"] = j >= ziel_pct
        out["fehlt_pct"] = round(max(0.0, ziel_pct - j), 1)
    return out


def was_waere(verlauf: list[list[float]], kap: float, eta: float, einsp: float, fest_ct: float, plus_kwp: float, kwp_jetzt: float,
              heiz_kwh_jahr: float | None, oel_ct: float | None, cop: Any, wp_strom_ct: float) -> dict[str, Any]:
    """Szenarien aus den gemessenen Stundenwerten (verlauf: [pv, haus, preis]) – aufs Jahr hochgerechnet."""
    from .speicherrechner import simulieren

    tage = len(verlauf) / 24
    out: dict[str, Any] = {"tage": round(tage, 1)}
    if tage >= 7:
        f = 365 / tage
        basis = simulieren(verlauf, kap, eta, einsp=einsp)
        out["basis_eur"] = round(basis["kosten"] * f)
        # mehr PV
        if plus_kwp > 0 and kwp_jetzt > 0:
            mehr = [[p * (kwp_jetzt + plus_kwp) / kwp_jetzt, h, pr] for p, h, pr in verlauf]
            m = simulieren(mehr, kap, eta, einsp=einsp)
            out["pv"] = {"plus_kwp": plus_kwp, "ersparnis_eur": round((basis["kosten"] - m["kosten"]) * f), "mehr_kwh": round(sum(p for p, _h, _x in verlauf) * plus_kwp / kwp_jetzt * f)}
        # dynamischer Tarif statt fest (bzw. umgekehrt): gleicher Verbrauch, andere Preise
        preise = [x[2] for x in verlauf]
        if preise and max(preise) - min(preise) > 0.03:
            fest = [[p, h, fest_ct / 100] for p, h, _x in verlauf]
            a = simulieren(fest, kap, eta, einsp=einsp)
            d = simulieren(verlauf, kap, eta, einsp=einsp, arbitrage=kap > 0)
            out["tarif"] = {"fest_eur": round(a["kosten"] * f), "dyn_eur": round(d["kosten"] * f), "vorteil_dyn_eur": round((a["kosten"] - d["kosten"]) * f)}
    # Wärmepumpe statt Öl: Jahreswärmebedarf über typische Monatstemperaturen
    if heiz_kwh_jahr and oel_ct and cop:
        el = 0.0
        for t, n in zip(MONATS_TEMP, MONATS_TAGE):
            anteil = max(0.0, 15 - t) * n
            el_t = anteil
            el += el_t / max(1.5, cop(t))
        summe = sum(max(0.0, 15 - t) * n for t, n in zip(MONATS_TEMP, MONATS_TAGE))
        jaz = summe / el if el else 3.0
        wp_eur = heiz_kwh_jahr / jaz * wp_strom_ct / 100
        oel_eur = heiz_kwh_jahr * oel_ct / 100
        out["wp"] = {"waerme_kwh": round(heiz_kwh_jahr), "jaz": round(jaz, 2), "strom_kwh": round(heiz_kwh_jahr / jaz), "wp_eur": round(wp_eur), "oel_eur": round(oel_eur),
                     "ersparnis_eur": round(oel_eur - wp_eur)}
    return out


def heizbedarf_jahr(kwh_tag: Any) -> float | None:
    """Jahreswärmebedarf aus dem gelernten Bedarf je Außentemperatur (kWh/Tag bei t)."""
    s = 0.0
    for t, n in zip(MONATS_TEMP, MONATS_TAGE):
        k = kwh_tag(t)
        if k is None:
            return None
        s += max(0.0, k) * n
    return s if s > 0 else None


class Zaehler:
    """Zählerstände Bezug/Einspeisung (kWh, vom Lesekopf) – ein Wert je Tag, für den Einspeise-Check."""

    def __init__(self) -> None:
        self.tage: dict[str, list[float | None]] = {}

    def laden(self, d: Any) -> None:
        self.tage = {k: v for k, v in (d or {}).items() if isinstance(v, list) and len(v) == 2}

    def daten(self) -> dict[str, Any]:
        return dict(sorted(self.tage.items())[-400:])

    def tick(self, tag: str, bezug: float | None, einsp: float | None) -> None:
        if tag not in self.tage and (bezug is not None or einsp is not None):
            self.tage[tag] = [bezug, einsp]

    def zeitraum(self, von: str, bis: str) -> dict[str, float | None]:
        t = sorted((k, v) for k, v in self.tage.items() if von <= k <= bis)
        if len(t) < 2:
            return {"bezug": None, "einsp": None, "tage": 0}
        a, b = t[0][1], t[-1][1]
        n = (datetime.fromisoformat(t[-1][0]) - datetime.fromisoformat(t[0][0])).days
        dif = lambda i: round(b[i] - a[i], 1) if a[i] is not None and b[i] is not None and b[i] >= a[i] else None  # noqa: E731
        return {"bezug": dif(0), "einsp": dif(1), "tage": n}


def einspeise_check(bilanz: Any, zaehler: Zaehler, verguetung: float, strompreis: float) -> dict[str, Any]:
    """Einspeisung und Bezug: von der Hauszentrale gerechnet vs. Zählerstand (Lesekopf) – plus Geld."""
    from homeassistant.util import dt as dt_util

    heute = dt_util.now().date()
    out: dict[str, Any] = {"verguetung_ct": round(verguetung * 100, 2)}
    for art, von in (("monat", heute.replace(day=1)), ("jahr", heute.replace(month=1, day=1))):
        z = bilanz.zeitraum(art) if bilanz is not None else {}
        hz_e = _f((z.get("senken") or {}).get("einsp"))
        hz_b = _f((z.get("quellen") or {}).get("netz"))
        m = zaehler.zeitraum(von.isoformat(), heute.isoformat())
        e = {"hz_einsp": round(hz_e, 1), "hz_bezug": round(hz_b, 1), "z_einsp": m["einsp"], "z_bezug": m["bezug"], "z_tage": m["tage"],
             "eur_einsp": round((m["einsp"] if m["einsp"] is not None else hz_e) * verguetung, 2),
             "eur_bezug": round((m["bezug"] if m["bezug"] is not None else hz_b) * strompreis, 2)}
        if m["einsp"] is not None and m["einsp"] > 5 and hz_e > 0:
            e["abw_einsp_pct"] = round((hz_e - m["einsp"]) / m["einsp"] * 100, 1)
        if m["bezug"] is not None and m["bezug"] > 5 and hz_b > 0:
            e["abw_bezug_pct"] = round((hz_b - m["bezug"]) / m["bezug"] * 100, 1)
        out[art] = e
    j = out.get("jahr", {})
    out["warn"] = bool(abs(_f(j.get("abw_einsp_pct"))) > 10 or abs(_f(j.get("abw_bezug_pct"))) > 10)
    return out


def tarif_kosten(bezug_kwh: float, profil: list[float], spot_h: list[float] | None, t: dict[str, Any], mwst: float) -> dict[str, Any]:
    """Jahreskosten eines Tarifs. profil: Anteil des Netzbezugs je Stunde (24 Werte, Summe 1); spot_h: Börsenpreis je Stunde €/kWh netto."""
    grund = _f(t.get("grund_eur_monat")) * 12
    if t.get("art") == "dynamisch":
        if not spot_h:
            return {**t, "eur": None, "hinweis": "Börsenpreise nicht abrufbar"}
        mittel = sum(p * s for p, s in zip(profil, spot_h))  # €/kWh netto, gewichtet mit deinem Verbrauch
        ct = mittel * (1 + mwst / 100) * 100 + _f(t.get("aufschlag_ct"))
        return {**t, "eur": round(bezug_kwh * ct / 100 + grund), "ct_mittel": round(ct, 2)}
    ct = _f(t.get("ct"))
    return {**t, "eur": round(bezug_kwh * ct / 100 + grund), "ct_mittel": round(ct, 2)}


class Effizienz:
    def __init__(self, c: Any) -> None:
        self.c = c
        self.grundlast = Grundlast()
        self.zaehler = Zaehler()
        self._at = 0.0
        self._spot: tuple[float, list[float]] | None = None
        self._brief_tag = ""

    def tick(self) -> None:
        if time.monotonic() - self._at < 55:
            return
        self._at = time.monotonic()
        from homeassistant.util import dt as dt_util

        c = self.c
        try:
            haus = (c.fluss_daten() or {}).get("haus")
        except Exception:  # noqa: BLE001
            haus = None
        gw: dict[str, float] = {}
        g = getattr(c, "geraete", None)
        if g is not None:
            for x in g.geraete.values():
                if x.art != "klein" or x.fehler:
                    continue
                for k, (v, einheit) in x.werte.items():
                    if einheit == "W" and isinstance(v, (int, float)) and v >= 0 and "netz" not in k:
                        gw[f"{x.cfg['name']} {k}" if len(x.werte) > 1 else x.cfg["name"]] = float(v)
        self.grundlast.tick(dt_util.now(), haus, gw)
        b = c.f("netz_bezug_kwh") if c.ent("netz_bezug_kwh") else None
        e = c.f("netz_einsp_kwh") if c.ent("netz_einsp_kwh") else None
        self.zaehler.tick(dt_util.now().date().isoformat(), b, e)
        self._briefing_push(dt_util.now())

    def anzeige(self) -> dict[str, Any]:
        c = self.c
        preis = c.festpreis() if hasattr(c, "festpreis") else 0.3
        out: dict[str, Any] = {"grundlast": self.grundlast.anzeige(preis)}
        if getattr(c, "wtcheck", None) is not None:
            try:
                out["wt"] = c.wtcheck.anzeige()
            except Exception:  # noqa: BLE001
                pass
        if getattr(c, "flussbilanz", None):
            out["autarkie"] = autarkie_ziel(c.flussbilanz, _f(c.cfg("autarkie_ziel"), 0))
        if getattr(c, "pvcheck", None):
            try:
                out["pv"] = c.pvcheck.anzeige(float(c.cfg("pv_check_grenze") or 65))
            except Exception:  # noqa: BLE001
                pass
        st = getattr(c, "strat", None)
        if st is not None and (st.wp_da() if hasattr(st, "wp_da") else False):
            wp: dict[str, Any] = {}
            for name, fn in (("takt", "takt"), ("monate", "monate"), ("berater", "berater"), ("cop_kurve", "cop_kurve")):
                try:
                    wp[name] = getattr(st, fn)()
                except Exception:  # noqa: BLE001
                    pass
            try:
                wp["jaz"] = st.jaz_gemessen(30)
            except Exception:  # noqa: BLE001
                pass
            out["wp"] = wp
        elif st is not None:
            try:
                out["heizkurve"] = st.berater()
            except Exception:  # noqa: BLE001
                pass
        out["ww_sonne"] = getattr(getattr(c, "wq", None), "ww_sonne_status", {}) or {}
        try:
            out["einspeisung"] = einspeise_check(getattr(c, "flussbilanz", None), self.zaehler, float(c.cfg("einspeiseverguetung") or 0.08), c.festpreis())
            out["einspeisung"]["zaehler"] = bool(c.ent("netz_bezug_kwh") or c.ent("netz_einsp_kwh"))
        except Exception:  # noqa: BLE001
            pass
        sp = getattr(c, "sparen", None)
        if sp is not None:
            try:
                k = sp.kosten()
                out["abrechnung"] = {x: k.get(x) for x in ("summe_strom", "summe_heiz", "abschlag_jahr", "differenz", "jahr_von", "jahr_bis", "waerme", "strom_tag")}
            except Exception:  # noqa: BLE001
                pass
        ho = getattr(c, "heizopt", None)
        if ho is not None:
            try:
                out["abgleich"] = ho.abgleich()
            except Exception:  # noqa: BLE001
                pass
        return out

    # ------------------------------------------------------------ Tarif-Vergleich
    def _bezug_jahr(self) -> tuple[float | None, str]:
        c = self.c
        from homeassistant.util import dt as dt_util

        heute = dt_util.now().date()
        z = self.zaehler.zeitraum((heute.replace(year=heute.year - 1)).isoformat(), heute.isoformat())
        if z["bezug"] is not None and z["tage"] >= 14:
            return z["bezug"] * 365 / z["tage"], f"Zählerstand ({z['tage']} Tage hochgerechnet)"
        bil = getattr(c, "flussbilanz", None)
        if bil is not None:
            j = bil.zeitraum("jahr")
            n = _f(j.get("tage"))
            if n >= 7:
                return _f((j.get("quellen") or {}).get("netz")) * 365 / n, f"Energiebilanz ({n:.0f} Tage hochgerechnet)"
        v = c.eplan.verlauf
        if len(v) >= 24 * 7:
            netz = sum(max(0.0, h - p) for p, h, _x in v)
            return netz * 365 / (len(v) / 24), "gemessene Stunden (ohne Speicher gerechnet)"
        return None, ""

    def _eigen_profil(self, idx: int) -> tuple[list[float] | None, float, int]:
        """Stundenprofil aus der eigenen Energiefluss-Aufzeichnung (idx 1 = Netzbezug, 2 = Einspeisung):
        Anteile je Uhrzeit, Summe kWh, Anzahl Tage mit Stundenwerten."""
        bil = getattr(self.c, "flussbilanz", None)
        if bil is None:
            return None, 0.0, 0
        prof = [0.0] * 24
        tage = 0
        for _d, t in (bil.energie().get("tage") or {}).items():
            h = t.get("h")
            if not h:
                continue
            tage += 1
            for k, w in h.items():
                try:
                    prof[int(k)] += float(w[idx])
                except (ValueError, IndexError, TypeError):
                    pass
        summe = sum(prof)
        if tage < 3 or summe <= 0:
            return None, summe, tage
        return [x / summe for x in prof], summe, tage

    def _profil(self) -> list[float]:
        eigen, _s, _n = self._eigen_profil(1)
        if eigen:
            return eigen
        v = self.c.eplan.verlauf
        prof = [0.0] * 24
        if len(v) >= 24 * 3:
            for i, (p, h, _x) in enumerate(v):
                prof[i % 24] += max(0.0, h - p)
        if sum(prof) <= 0:
            # Standardlastprofil Haushalt (grob): morgens und abends mehr
            prof = [2, 1.6, 1.5, 1.5, 1.6, 2.2, 3.6, 4.6, 4.4, 4.2, 4.1, 4.3, 4.6, 4.4, 4.0, 3.9, 4.2, 5.3, 6.4, 6.6, 6.0, 5.2, 4.1, 3.0]
        sm = sum(prof)
        return [x / sm for x in prof]

    async def _spot_stunden(self) -> list[float] | None:
        """Börsenpreis je Uhrzeit (Mittel der letzten 28 Tage, €/kWh netto) – energy-charts.info."""
        if self._spot and time.time() - self._spot[0] < 6 * 3600:
            return self._spot[1]
        c = self.c
        from homeassistant.helpers.aiohttp_client import async_get_clientsession
        from homeassistant.util import dt as dt_util

        from .tarife import URL_EC, lies_energy_charts

        heute = dt_util.now().date()
        try:
            ses = async_get_clientsession(c.hass)
            params = {"bzn": str(c.cfg("tarif_zone") or "DE-LU"), "start": (heute - timedelta(days=28)).isoformat(), "end": heute.isoformat()}
            async with ses.get(URL_EC, params=params, timeout=25) as r:
                if r.status != 200:
                    return None
                js = await r.json(content_type=None)
            werte = lies_energy_charts(js, dt_util.as_local)
        except Exception:  # noqa: BLE001
            return None
        je: list[list[float]] = [[] for _ in range(24)]
        for t, p in werte.items():
            je[t.hour].append(p)
        if not all(je):
            return None
        out = [sum(x) / len(x) for x in je]
        self._spot = (time.time(), out)
        return out

    async def tarif_vergleich(self) -> dict[str, Any]:
        c = self.c
        bezug, quelle = self._bezug_jahr()
        if not bezug:
            return {"ok": False, "grund": "Noch kein Jahresverbrauch bekannt – Netz-Zähler zuordnen (oder Energieplan ein paar Tage laufen lassen)."}
        tarife = list(c.cfg("tarif_vergleich") or [])
        if not tarife:
            tarife = [
                {"name": "Mein Tarif (Festpreis)", "art": "fest", "ct": round(c.festpreis() * 100, 2), "grund_eur_monat": _f(c.cfg("tarif_grund_fest"), 12)},
                {"name": "Dynamischer Tarif (Beispiel)", "art": "dynamisch", "aufschlag_ct": 18.0, "grund_eur_monat": 10.0},
            ]
        spot = await self._spot_stunden() if any(t.get("art") == "dynamisch" for t in tarife) else None
        mwst = _f(c.cfg("tarif_mwst_pct"), 19)
        prof = self._profil()
        zeilen = [tarif_kosten(bezug, prof, spot, t, mwst) for t in tarife]
        guenstig = min((z for z in zeilen if z.get("eur") is not None), key=lambda z: z["eur"], default=None)
        _p, _s, profil_tage = self._eigen_profil(1)
        # Einspeisung: feste Vergütung gegen Börsenwert zu den Stunden, in denen du wirklich einspeist
        einsp = None
        ep_prof, ep_kwh, ep_tage = self._eigen_profil(2)
        if ep_prof and ep_tage:
            if spot is None:
                spot = await self._spot_stunden()
            jahr = ep_kwh * 365 / ep_tage
            verg = _f(c.cfg("einspeiseverguetung"), 0.08)
            einsp = {"kwh_jahr": round(jahr), "tage": ep_tage, "fest_ct": round(verg * 100, 2), "fest_eur": round(jahr * verg)}
            if spot:
                markt = sum(p * s for p, s in zip(ep_prof, spot))
                einsp.update({"markt_ct": round(markt * 100, 2), "markt_eur": round(jahr * markt), "spot_tag_ct": round(sum(spot) / 24 * 100, 2)})
        return {"ok": True, "bezug_kwh": round(bezug), "quelle": quelle, "zeilen": zeilen, "guenstigste": guenstig["name"] if guenstig else None,
                "profil": "eigene Stundenwerte" + (f" ({profil_tage} Tage)" if profil_tage else "") if _p else "geschätztes Profil", "einspeisung": einsp,
                "spot_mittel_ct": round(sum(p * s for p, s in zip(prof, spot)) * 100, 2) if spot else None,
                "hinweis": "Dynamisch: Börsenpreis der letzten 4 Wochen je Uhrzeit, gewichtet mit deinem Verbrauchsprofil – ohne dass du Verbraucher verschiebst. Mit Energieplan und Speicher wird es meist günstiger."}

    # ------------------------------------------------------------ Morgen-Briefing
    def briefing(self) -> dict[str, Any]:
        c = self.c
        from homeassistant.util import dt as dt_util

        jetzt = dt_util.now()
        punkte: list[dict[str, str]] = []
        out: dict[str, Any] = {"datum": jetzt.date().isoformat()}
        try:
            temps = [t for d, t in (c._wetter_h or []) if d.date() == jetzt.date() and t is not None]
            if temps:
                out["wetter"] = {"min": round(min(temps), 1), "max": round(max(temps), 1)}
        except Exception:  # noqa: BLE001
            pass
        try:
            pv = c.prog("heute")
            if pv is not None:
                out["pv_kwh"] = round(pv, 1)
        except Exception:  # noqa: BLE001
            pass
        try:
            heute = {t: p for t, p in (c.preise or {}).items() if hasattr(t, "date") and t.date() == jetzt.date()}
            if len(heute) >= 12:
                billig = sorted(heute.items(), key=lambda x: x[1])[:3]
                teuer = max(heute.items(), key=lambda x: x[1])
                out["preise"] = {"billig": [[t.strftime("%H"), round(p * 100, 1)] for t, p in sorted(billig)], "teuer": [teuer[0].strftime("%H"), round(teuer[1] * 100, 1)],
                                 "mittel": round(sum(heute.values()) / len(heute) * 100, 1)}
        except Exception:  # noqa: BLE001
            pass
        try:
            bl = [b for b in ((c.eplan.plan or {}).get("akku_bloecke") or []) if b.get("aktion") != "normal" and str(b.get("von", ""))[:10] == jetzt.date().isoformat()]
            out["plan"] = [{"von": b["von"][11:16], "bis": b["bis"][11:16], "aktion": b["aktion"], "grund": b.get("grund", "")} for b in bl[:4]]
        except Exception:  # noqa: BLE001
            pass
        try:
            b = c.haushalt.oel_bestellen()
            if b and b["in_tagen"] <= 7:
                punkte.append({"ic": "🛢️", "t": "Heizöl bestellen" + (" – jetzt" if b["in_tagen"] <= 0 else f" in {b['in_tagen']} Tagen")})
        except Exception:  # noqa: BLE001
            pass
        try:
            for w in c.haushalt.wartung_anzeige()[:5]:
                if w.get("in_tagen") is not None and w["in_tagen"] <= 3:
                    punkte.append({"ic": "🔧", "t": f"{w['name']}: {'fällig' if w['in_tagen'] >= 0 else 'überfällig'}"})
        except Exception:  # noqa: BLE001
            pass
        try:
            n = c.notstrom.anzeige()
            if n.get("aktiv"):
                punkte.append({"ic": "⛈️", "t": n.get("grund") or "Notstrom-Reserve aktiv"})
        except Exception:  # noqa: BLE001
            pass
        try:
            t = c.strat.takt() if getattr(c, "strat", None) and c.strat.wp_da() else {}
            if t.get("urteil") == "taktet":
                punkte.append({"ic": "🔁", "t": "Wärmepumpe taktet – siehe Effizienz"})
        except Exception:  # noqa: BLE001
            pass
        try:
            pv = (self.anzeige().get("pv") or {})
            if pv.get("status") == "warn":
                punkte.append({"ic": "☀️", "t": pv.get("text") or "PV liefert weniger als üblich"})
        except Exception:  # noqa: BLE001
            pass
        out["punkte"] = punkte
        # ein Satz zum Tag
        satz = []
        if out.get("pv_kwh") is not None:
            satz.append("sonniger Tag ☀️" if out["pv_kwh"] >= 15 else "etwas Sonne 🌤️" if out["pv_kwh"] >= 4 else "wenig Sonne ☁️")
        if out.get("preise"):
            satz.append(f"Strom am günstigsten um {', '.join(h for h, _p in out['preise']['billig'])} Uhr")
        out["satz"] = " · ".join(satz)
        return out

    def _briefing_push(self, jetzt: datetime) -> None:
        c = self.c
        if not _f(c.cfg("briefing_push"), 0):
            return
        tag = jetzt.date().isoformat()
        if self._brief_tag == tag or jetzt.hour != int(_f(c.cfg("briefing_uhr"), 7)):
            return
        self._brief_tag = tag
        b = self.briefing()
        teile = []
        if b.get("wetter"):
            teile.append(f"{b['wetter']['min']:.0f}–{b['wetter']['max']:.0f} °C")
        if b.get("pv_kwh") is not None:
            teile.append(f"PV ca. {b['pv_kwh']:.0f} kWh")
        if b.get("preise"):
            teile.append(f"günstig um {', '.join(h for h, _p in b['preise']['billig'])} Uhr")
        teile += [p["t"] for p in b.get("punkte") or []]
        if getattr(c, "notifier", None):
            try:
                c.notifier._send("briefing", "☀️ Guten Morgen", " · ".join(teile) or "Alles ruhig.", [])
            except Exception:  # noqa: BLE001
                pass

    def was_waere(self, plus_kwp: float) -> dict[str, Any]:
        c = self.c
        ep = c.eplan
        kap = c.speicher_kwh() if (c.ent("speicher_soc") or c.ent("speicher2_soc")) else 0.0
        eta = (ep._wirkungsgrad_gemessen() or _f(c.cfg("ep_wirkungsgrad"), 90)) / 100
        einsp = float(c.cfg("einspeiseverguetung") or 0.08)
        kwp = 0.0
        for n in range(1, int(_f(c.cfg("pv_anlagen"), 1)) + 1):
            kwp += _f(c.cfg(f"a{n}_kwp1"), 0) + (_f(c.cfg(f"a{n}_kwp2"), 0) if _f(c.cfg(f"a{n}_richtungen"), 1) >= 2 else 0)
        kwp = kwp or _f(c.cfg("pv_kwp"), 0)
        heiz = None
        try:
            heiz = heizbedarf_jahr(c.haus.kwh_tag)
        except Exception:  # noqa: BLE001
            heiz = None
        from .heizkosten import kosten

        cfg = c._heiz_cfg() if hasattr(c, "_heiz_cfg") else {}
        oel = kosten(cfg, ["oel"], 30, 5, None)[0]["ct"] if cfg else None
        if str(c.cfg("kessel") or "") == "gas":
            oel = kosten(cfg, ["gas"], 30, 5, None)[0]["ct"]
        st = getattr(c, "strat", None)
        cop = (lambda t: st.cop(t)[0]) if st is not None else (lambda t: max(1.8, 3.8 + 0.16 * (t - 2)))
        wp_ct = _f(c.cfg("wp_strompreis"), 0) * 100 or c.festpreis() * 100
        r = was_waere(ep.verlauf, kap, eta, einsp, c.festpreis() * 100, plus_kwp, kwp, heiz, oel, cop, wp_ct)
        r["kwp"] = kwp
        r["kap"] = kap
        r["hat_wp"] = bool(ep.hat_wp())
        return r

