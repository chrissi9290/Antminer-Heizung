"""Heiz-Strategie: Miner oder Wärmepumpe – wer bekommt den PV-Überschuss?

Die Wärmepumpe macht aus 1 kWh Strom COP × kWh Wärme (meist 3–5), der Miner nur ~0,9 kWh Wärme,
dafür aber Mining-Ertrag. Ziel: so viel Wärme wie möglich aus der Sonne, nichts verschenken
(einspeisen), und unterm Strich das meiste Geld. Gerechnet wird je Tag (heute, morgen, übermorgen)
mit PV-Prognose, Außentemperatur, Wärmebedarf des Hauses, COP der Wärmepumpe (gelernt oder
Datenblatt) und den Preisen.
"""

from __future__ import annotations

import logging
import time
from datetime import timedelta
from typing import Any

_LOGGER = logging.getLogger(__name__)

PLAN_S = 900
COP_MIN, COP_MAX = 1.2, 7.5
NAMEN = {"wp": "Wärmepumpe zuerst", "miner": "Miner zuerst", "beide": "Wärmepumpe + Miner", "aus": "–"}


def _de(x: float, n: int = 1) -> str:
    return f"{x:.{n}f}".replace(".", ",")


def _f(v: Any, d: float = 0.0) -> float:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return d
    return x if x == x else d


# ------------------------------------------------------------------ Modelle
def vl_faktor(aussen: float, vl: float, vl_ref: float) -> float:
    """Wie ändert sich der COP, wenn der Vorlauf statt vl_ref nun vl ist? (Carnot-Verhältnis, Gütegrad gleich)"""
    def carnot(v: float) -> float:
        return (v + 273.15) / max(5.0, v - aussen)

    return carnot(vl) / carnot(vl_ref)


def cop_datenblatt(aussen: float, vl: float, cop_a2: float, cop_a7: float) -> float:
    """COP aus zwei Datenblatt-Punkten (A2/W35, A7/W35), linear über die Außentemperatur,
    höherer Vorlauf nach dem Carnot-Verhältnis (≈ 2 % je Kelvin)."""
    steig = (cop_a7 - cop_a2) / 5.0
    # unter A2 fällt der COP flacher (Herstellerkurven), darüber wie zwischen A2 und A7
    c = cop_a2 + steig * (aussen - 2.0) * (0.5 if aussen < 2.0 else 1.0)
    c *= vl_faktor(aussen, vl, 35.0)
    return max(COP_MIN, min(COP_MAX, c))


def wp_waerme_kw(aussen: float, nenn_kw: float) -> float:
    """Wärmeleistung sinkt bei Kälte (≈ 2 % je K unter A2), steigt etwas bei Wärme."""
    return max(0.4, nenn_kw * max(0.5, min(1.3, 1 + 0.02 * (aussen - 2.0))))


def optimieren(s: float, h: float, a: float, c: float, m: float, w: float, f: float, mcap: float, wcap: float, nur: str | None = None) -> dict[str, float]:
    """Überschuss s (kWh Strom) aufteilen: x → Miner, y → Wärmepumpe, Rest e → Einspeisung.

    h  = Wärme, die heute aus der Sonne genutzt werden kann (kWh, Bedarf + Puffer)
    a  = Wärme je kWh Miner-Strom, c = COP der Wärmepumpe
    m  = Mining-Ertrag (ct/kWh Strom), w = Wert einer kWh Wärme (ct, was sie sonst kostet)
    f  = Einspeisevergütung (ct/kWh), mcap/wcap = was Miner/Wärmepumpe in der Sonnenzeit schaffen (kWh)
    Wert = w·Wärme + m·x + f·e – höchster Wert gewinnt (kleines LP, hier als Raster gerechnet).
    """
    s = max(0.0, s)
    best: dict[str, float] | None = None
    n = 60
    xmax = 0.0 if nur == "wp" else min(mcap, s)
    for i in range(n + 1):
        x = xmax * i / n
        # Wärmepumpe: höchstens bis die Wärme reicht, Kapazität und Rest-Überschuss
        ymax = 0.0 if nur == "miner" else max(0.0, min(wcap, s - x))
        kandidaten = {0.0, ymax, max(0.0, min(ymax, (h - a * x) / c if c > 0 else 0.0))}
        for y in kandidaten:
            waerme = min(h, a * x + c * y)
            e = max(0.0, s - x - y)
            wert = w * waerme + m * x + f * e
            if best is None or wert > best["wert"] + 1e-9:
                best = {"x": x, "y": y, "e": e, "waerme": waerme, "wert": wert}
    return best or {"x": 0.0, "y": 0.0, "e": s, "waerme": 0.0, "wert": f * s}


def art_von(x: float, y: float) -> str:
    if x < 0.05 and y < 0.05:
        return "aus"
    if x < 0.05:
        return "wp"
    if y < 0.05:
        return "miner"
    return "beide"


# ------------------------------------------------------------------ Steuerung + Anzeige
class Strategie:
    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.bins: dict[str, dict[str, float]] = {}  # Außentemp (5-K-Schritte) → n, cop, vl
        self.tage: dict[str, dict[str, float]] = {}  # Datum → el, th (kWh)
        self.plan: list[dict[str, Any]] = []
        self.kurve: list[dict[str, Any]] = []
        self.empf_kwh: float | None = None
        self._plan_at = -1e9
        self._t: float | None = None
        self._lauf_seit: float | None = None
        self._zaehler: dict[str, float] = {}
        self.cop_live: float | None = None
        self.th_live: float | None = None
        self.vorrang = "aus"
        self.grund = ""
        self.reserve = 0.0
        self._befehl_seit: float | None = None
        self._will_nicht_bis = 0.0
        self.soll_lauf = False
        self.will = False
        self.ueber = False
        self.netz_jetzt = False
        self.netz_stunden: list[Any] = []
        self.netz_ct: float | None = None
        self._soll_alt: float | None = None
        self.ww_status: dict[str, Any] = {}
        self._lauf_alt = False
        self._starts: list[float] = []
        self._takt_push = -1e9
        self._abtau = False
        self._abtau_starts: list[float] = []
        self._stoer_seit: dict[str, float] = {}
        self._cop_hist: list[tuple[float, float]] = []
        self._gemeldet: dict[str, float] = {}
        self.stoerungen: dict[str, str] = {}
        self.meldungen: list[dict[str, Any]] = []
        self.hkb: list[list[Any]] = []
        self._hkb_t = 0.0
        self._ov: dict[str, Any] = {}
        self._monat = ""
        self.vs: dict[str, Any] | None = None
        self._vs_gemeldet = ""
        self._vl_auto_at = -1e9
        self.p48: list[dict[str, Any]] = []
        self.p48_at = -1e9
        self._woche_cache: dict[str, Any] = {}
        self._woche_at = -1e9

    # ---------------------------------------------------------- Speicher
    def laden(self, d: dict[str, Any] | None) -> None:
        d = d or {}
        self.bins = {str(k): dict(v) for k, v in (d.get("bins") or {}).items() if isinstance(v, dict)}
        self.tage = {str(k): dict(v) for k, v in (d.get("tage") or {}).items() if isinstance(v, dict)}
        self.hkb = [list(x) for x in (d.get("hkb") or []) if isinstance(x, list) and len(x) >= 2][-600:]
        self.meldungen = [x for x in (d.get("meldungen") or []) if isinstance(x, dict)][:20]
        self._monat = str(d.get("monat") or "")

    def daten(self) -> dict[str, Any]:
        tage = dict(sorted(self.tage.items())[-430:])
        return {"bins": self.bins, "tage": tage, "hkb": self.hkb[-600:], "meldungen": self.meldungen[:20], "monat": self._monat}

    # ---------------------------------------------------------- Einstellungen
    def cfg(self, k: str, d: float = 0.0) -> float:
        if k in self._ov:
            return _f(self._ov[k], d)
        return _f(self.c.cfg(k), d)

    def aktiv(self) -> bool:
        return bool(self.c.cfg("wp_puffer")) and str(self.c.cfg("kessel") or "") != "wp"

    def puffer_rolle(self) -> str:
        """Fühler oben des Puffers, den die Wärmepumpe lädt (Einstellung „Wärmepumpe lädt Puffer …“)."""
        nr = int(self.cfg("wp_puffer_nr", 1))
        rolle = {1: "puffer1_oben", 2: "puffer_oben", 3: "puffer3_oben"}.get(nr, "puffer1_oben")
        if self.c.ent(rolle):
            return rolle
        return "puffer1_oben" if self.c.ent("puffer1_oben") else "puffer_oben"

    def puffer_liter(self) -> float:
        eigen = self.cfg("wp_puffer_liter", 0)
        if eigen > 0:
            return eigen
        gesamt = _f(self.c._settings().get("puffer_liter"), 1000)
        return gesamt / max(1, int(self.cfg("puffer_anzahl", 1)))

    def vl(self) -> float:
        return self.cfg("wp_vl_puffer", 45)

    # ---------------------------------------------------------- Messen
    def _w(self, rolle: str) -> float | None:
        v = self.c.f(rolle)
        if v is None:
            return None
        u = str(self.c.attr(rolle, "unit_of_measurement") or "").lower()
        return v * 1000 if u == "kw" else v

    def _kwh(self, rolle: str) -> float | None:
        v = self.c.f(rolle)
        if v is None:
            return None
        u = str(self.c.attr(rolle, "unit_of_measurement") or "").lower()
        return v / 1000 if u == "wh" else v * 1000 if u == "mwh" else v

    def el_w(self) -> float | None:
        return self._w("wp_leistung")

    def th_w(self) -> float | None:
        """Wärmeleistung der Wärmepumpe: Sensor, sonst Durchfluss × Spreizung."""
        v = self._w("wp_waerme")
        if v is not None:
            return max(0.0, v)
        q = self.c.f("wp_durchfluss")
        vl, rl = self.c.f("wp_vorlauf"), self.c.f("wp_ruecklauf")
        if q is None or vl is None or rl is None:
            return None
        u = str(self.c.attr("wp_durchfluss", "unit_of_measurement") or "").lower().replace(" ", "")
        lh = q * 1000 if "m³/h" in u or "m3/h" in u else q if "l/h" in u else q * 60  # Standard: l/min
        return max(0.0, lh * 1.163 * (vl - rl))

    def _an(self, rolle: str) -> bool | None:
        if not self.c.ent(rolle):
            return None
        st = self.c.s(rolle)
        if st in (None, "unavailable", "unknown"):
            return None
        return self.c.on_or_pos(rolle)

    def laeuft(self) -> bool | None:
        b = self._an("wp_betrieb")
        if b is not None:
            return bool(b)
        el = self.el_w()
        if el is not None:
            return el > max(150.0, self.cfg("wp_el_min_kw", 0.6) * 500)
        return None

    def messen(self) -> None:
        jetzt = time.monotonic()
        dt = 0.0 if self._t is None else min(120.0, jetzt - self._t)
        self._t = jetzt
        lauf = self.laeuft()
        el, th = self.el_w(), self.th_w()
        from homeassistant.util import dt as dt_util

        t = self.tage.setdefault(dt_util.now().date().isoformat(), {"el": 0.0, "th": 0.0})
        if lauf and not self._lauf_alt:
            self._starts = [x for x in self._starts if jetzt - x < 3600] + [jetzt]
            t["starts"] = t.get("starts", 0) + 1
        if not lauf and self._lauf_alt and self._lauf_seit:
            dauer = (jetzt - self._lauf_seit) / 60
            t["lauf_min"] = t.get("lauf_min", 0.0) + dauer
            if dauer < self.cfg("wp_takt_kurz_min", 10):
                t["kurz"] = t.get("kurz", 0) + 1
        self._lauf_alt = bool(lauf)
        if lauf:
            self._lauf_seit = self._lauf_seit or jetzt
        else:
            self._lauf_seit = None
        n_h = len([x for x in self._starts if jetzt - x < 3600])
        if self.cfg("wp_takt_max", 3) > 0 and n_h > self.cfg("wp_takt_max", 3) and jetzt - self._takt_push > 3 * 3600:
            self._takt_push = jetzt
            schnitt = t.get("lauf_min", 0.0) / max(1, t.get("starts", 1))
            self.c.notifier._send("wp_takt", "♨️ Wärmepumpe taktet", f"{n_h} Starts in der letzten Stunde (heute {t.get('starts', 0)}, Ø {schnitt:.0f} min Laufzeit). Häufiges Takten kostet COP und Verdichter – Puffer-Hysterese, Heizkurve oder Mindestlaufzeit prüfen.", [], force=True)
        self.th_live = th if lauf else None
        self.cop_live = round(th / el, 2) if lauf and el and th and el > 100 and 0.8 < th / el < 9 else None
        try:
            self._tageswerte(t, dt, el, th, lauf)
            self._abtau_stoerung(t, jetzt, dt, el, lauf)
        except Exception:  # noqa: BLE001
            _LOGGER.debug("Strategie: Tageswerte fehlgeschlagen", exc_info=True)
        # Energie: Zähler (genauer) oder Leistung × Zeit
        for rolle, key, w in (("wp_strom_kwh", "el", el), ("wp_waerme_kwh", "th", th)):
            z = self._kwh(rolle) if self.c.ent(rolle) else None
            if z is not None:
                alt = self._zaehler.get(rolle)
                if alt is not None and 0 <= z - alt < 50:
                    t[key] += z - alt
                self._zaehler[rolle] = z
            elif w is not None and dt > 0 and lauf:
                t[key] += w * dt / 3.6e6
        # COP lernen: nur im ruhigen Betrieb (10 min nach dem Start, kein Abtauen)
        aussen = self.c.aussen()
        if self.cop_live and not self._abtau and aussen is not None and self._lauf_seit and jetzt - self._lauf_seit >= 600:
            k = str(int(round(aussen / 5.0) * 5))
            b = self.bins.setdefault(k, {"n": 0.0, "cop": 0.0, "vl": 0.0})
            b["n"] += 1
            b["cop"] += self.cop_live
            b["vl"] += _f(self.c.f("wp_vorlauf"), self.vl())
            if b["n"] > 4000:
                for kk in b:
                    b[kk] *= 0.5

    def jaz_gemessen(self, tage: int | None = None) -> dict[str, float] | None:
        items = sorted(self.tage.items())
        if tage:
            items = items[-tage:]
        el = sum(v.get("el", 0) for _, v in items)
        th = sum(v.get("th", 0) for _, v in items)
        if el < 1 or th <= 0:
            return None
        return {"el": round(el, 1), "th": round(th, 1), "cop": round(th / el, 2)}

    # ---------------------------------------------------------- COP-Modell
    def cop(self, aussen: float, vl: float | None = None) -> tuple[float, str]:
        vl = self.vl() if vl is None else vl
        k = str(int(round(aussen / 5.0) * 5))
        b = None if self._ov.get("datenblatt") else self.bins.get(k)
        if b and b["n"] >= 40:
            cop = b["cop"] / b["n"]
            vl_b = b["vl"] / b["n"]
            return max(COP_MIN, min(COP_MAX, cop * vl_faktor(aussen, vl, vl_b))), "gemessen"
        return cop_datenblatt(aussen, vl, self.cfg("wp_cop_a2", 3.8), self.cfg("wp_cop_a7", 4.6)), "Datenblatt"

    def cop_kurve(self) -> list[dict[str, Any]]:
        out = []
        for t in range(-20, 26, 5):
            b = self.bins.get(str(t))
            out.append({
                "aussen": t,
                "datenblatt": round(cop_datenblatt(t, self.vl(), self.cfg("wp_cop_a2", 3.8), self.cfg("wp_cop_a7", 4.6)), 2),
                "gemessen": round(b["cop"] / b["n"], 2) if b and b["n"] >= 40 else None,
                "n_h": round(b["n"] * 15 / 3600, 1) if b else 0,
            })
        return out

    # ---------------------------------------------------------- Planen
    def _preise(self) -> dict[str, Any]:
        from .ersatz import waerme_preis

        cfg = self.c._settings()
        r = self.c.rent or {}
        w_eur, ersatz = waerme_preis(cfg)
        return {
            "a": _f(cfg.get("wasseranteil"), 90) / 100,
            "m": _f(r.get("mining_ct"), 0),
            "f": _f(cfg.get("einspeiseverguetung"), 0.08) * 100,
            "kessel_ct": w_eur * 100,
            "kessel": ersatz,
            "wp_tarif_ct": _f(cfg.get("wp_strompreis"), 0) * 100,
        }

    def _tag_daten(self, i: int) -> dict[str, Any]:
        from homeassistant.util import dt as dt_util

        c = self.c
        cfg = c._settings()
        jetzt = dt_util.now()
        d = jetzt.date() + timedelta(days=i)
        if i == 0 or not hasattr(self, "_woche_cache") or time.monotonic() - self._woche_at > 60:
            self._woche_cache = {e["datum"]: e for e in (c.woche("solar").get("tage") or [])}
            self._woche_at = time.monotonic()
        woche = self._woche_cache
        e = woche.get(d.isoformat(), {})
        aussen = c._tag_aussen(d)
        tmin, tmax = e.get("tmin"), e.get("tmax")
        t_tag = (_f(tmax) - 1) if tmax is not None else (aussen + 3 if aussen is not None else None)
        t_nacht = _f(tmin) if tmin is not None else (aussen - 3 if aussen is not None else None)
        sonne_h = c._tag_sonne_h(d)
        q, q_quelle = c._tag_waerme_kwh(aussen)
        pv = e.get("pv_kwh")
        if i == 0:
            pv = c.prog("heute") if c.prog("heute") is not None else pv
        elif i == 1 and c.prog("morgen") is not None:
            pv = c.prog("morgen")
        out = {"i": i, "datum": d.isoformat(), "aussen": aussen, "t_tag": t_tag, "t_nacht": t_nacht, "tmin": tmin, "tmax": tmax,
               "code": e.get("code"), "sonne_h": sonne_h, "q": q, "q_quelle": q_quelle, "pv": pv}
        grund_kw = _f(cfg.get("grundlast_w"), 400) / 1000
        ki = getattr(c, "ki", None)
        sf = ki.s_faktor() if ki is not None else 1.0

        def grund(von: float, stunden: float) -> float:
            """Hausverbrauch in der Sonnenzeit – gelernt je Wochentag/Stunde, sonst Grundlast."""
            summe, h = 0.0, von
            while stunden > 0.01:
                teil = min(1.0, stunden)
                kw = ki.haus_kw(d.weekday(), int(h) % 24) if ki is not None else None
                summe += (kw if kw is not None else grund_kw) * teil
                h += teil
                stunden -= teil
            return summe

        mitte = 12.5
        if i == 0:
            rest_h = max(0.0, 24 - jetzt.hour - jetzt.minute / 60)
            sonne_rest = max(0.0, min(sonne_h, 16.5 - jetzt.hour - jetzt.minute / 60))
            pv_rest = c.prog("rest")
            out.update(pv_rest=pv_rest, rest_h=rest_h, sonne_rest=sonne_rest)
            out["s"] = max(0.0, (_f(pv_rest) - grund(16.5 - sonne_rest, sonne_rest)) * sf) if pv_rest is not None else None
            out["s_tag"] = max(0.0, (_f(pv) - grund(mitte - sonne_h / 2, sonne_h)) * sf) if pv is not None else None
        else:
            out["s"] = out["s_tag"] = max(0.0, (_f(pv) - grund(mitte - sonne_h / 2, sonne_h)) * sf) if pv is not None else None
        out["s_faktor"] = sf
        return out

    def _rechnen(self, td: dict[str, Any], p: dict[str, Any], nur: str | None = None, s_override: float | None = None) -> dict[str, Any] | None:
        c = self.c
        cfg = c._settings()
        if td.get("q") is None or td.get("t_tag") is None:
            return None
        heute = td["i"] == 0
        s = td["s"] if s_override is None else s_override
        if s is None:
            return None
        sonne = td["sonne_rest"] if heute else td["sonne_h"]
        auto = _f(td.get("auto_kwh"), 0.0) if s_override is None else 0.0
        s = max(0.0, s - auto)
        q = td["q"] * (td["rest_h"] / 24 if heute else 1.0)
        liter = _f(self._ov["puffer_liter"], 1000) if "puffer_liter" in self._ov else self.puffer_liter()
        puffer_kwh = liter * 1.163 * max(5.0, c.nv("puffer_aus") - _f(cfg.get("puffer_min_nutz"), 35)) / 1000
        if heute:
            platz = c.puffer_platz_kwh()
            puffer_kwh = platz if platz is not None else puffer_kwh
        if self.c.cfg("wp_ueberladen"):
            puffer_kwh += liter * 1.163 * max(0.0, self.cfg("wp_ueberladen_max", 60) - self.cfg("wp_puffer_max", 55)) / 1000
        anteil_tag = sonne / max(1.0, td["rest_h"] if heute else 24.0)
        h = min(q, q * anteil_tag + puffer_kwh)
        cop_tag, cop_q = self.cop(td["t_tag"])
        wp_ok = td["t_tag"] >= self.cfg("wp_grenze_aussen", -20) and not self._ov.get("ohne_wp")
        wcap = (min(self.cfg("wp_el_max_kw", 2.5), wp_waerme_kw(td["t_tag"], self.cfg("wp_nenn_kw", 8)) / cop_tag) * sonne) if wp_ok else 0.0
        mcap = c.profil_max() * (self._ov["miner_anzahl"] if "miner_anzahl" in self._ov else (len(c.miners()) if c.hat_miner() else 0)) / 1000 * sonne
        # Wert einer kWh Wärme = was die Rest-Wärme sonst am günstigsten kostet
        netz_ct, _ = c._tag_preis_ct(c_date(td["datum"]))
        cop_nacht, _ = self.cop(td["t_nacht"] if td["t_nacht"] is not None else td["t_tag"] - 4)
        wp_netz_ct = (p["wp_tarif_ct"] or netz_ct) / cop_nacht
        billig = None
        if self.c.cfg("strat_netz_billig") and not p["wp_tarif_ct"]:
            n_h = int(max(1.0, td["q"] / max(1.0, cop_nacht * self.cfg("wp_el_max_kw", 2.5))) + 0.999)
            billig = self.billig_ct(c_date(td["datum"]), n_h)
            if billig is not None:
                wp_netz_ct = billig / cop_nacht
        miner_netz_ct = max(0.0, (netz_ct - p["m"]) / max(0.3, p["a"]))
        backups = [("Wärmepumpe (günstige Stunden)" if billig is not None else "Wärmepumpe (Netz)", wp_netz_ct)] if wp_ok else []
        if str(cfg.get("kessel") or "keiner") not in ("keiner", "", "wp") or cfg.get("oel_aktiv"):
            backups.append((p["kessel"], p["kessel_ct"]))
        if cfg.get("kamin_aktiv"):
            from .ersatz import _f as ef

            holz = _f(cfg.get("holzpreis_rm"), 0) / (ef(cfg, "holz_kwh_rm", 2100) * ef(cfg, "kamin_wirkungsgrad", 75) / 100) * 100
            if holz > 0:
                backups.append(("Holz", holz))
        backups.append(("Miner (Netz)", miner_netz_ct))
        b_name, w = min(backups, key=lambda x: x[1])
        bias = c.ki.bias() if getattr(c, "ki", None) is not None and s_override is None else 0.0
        o = optimieren(s, h, p["a"], cop_tag * (1 + bias), p["m"], w, p["f"], mcap, wcap, nur)
        if bias:
            # gelernte Vorliebe nur für die Entscheidung – Wärme und Geld mit dem echten COP rechnen
            o["waerme"] = min(h, p["a"] * o["x"] + cop_tag * o["y"])
            o["wert"] = w * o["waerme"] + p["m"] * o["x"] + p["f"] * o["e"]
        rest = max(0.0, q - o["waerme"])
        mining_eur = o["x"] * p["m"] / 100
        einsp_eur = o["e"] * p["f"] / 100
        rest_eur = rest * w / 100
        return {
            "s": round(s, 1), "h": round(h, 1), "q": round(q, 1),
            "x": round(o["x"], 1), "y": round(o["y"], 1), "e": round(o["e"], 1),
            "waerme_pv": round(o["waerme"], 1), "waerme_miner": round(min(o["waerme"], o["x"] * p["a"]), 1),
            "waerme_wp": round(max(0.0, o["waerme"] - min(o["waerme"], o["x"] * p["a"])), 1),
            "rest": round(rest, 1), "rest_quelle": b_name, "rest_ct": round(w, 1),
            "cop": round(cop_tag, 2), "cop_q": cop_q, "cop_nacht": round(cop_nacht, 2), "wp_ok": wp_ok,
            "mining_eur": round(mining_eur, 2), "einsp_eur": round(einsp_eur, 2), "rest_eur": round(rest_eur, 2),
            "netto_eur": round(mining_eur + einsp_eur - rest_eur, 2),
            "art": art_von(o["x"], o["y"]),
            "wp_kw": round(o["y"] / sonne, 2) if sonne > 0 else 0.0,
            "preise": {
                "wp_pv": round(p["f"] / cop_tag, 1), "miner_pv": round((p["f"] - p["m"]) / max(0.3, p["a"]), 1),
                "wp_netz": round(wp_netz_ct, 1), "miner_netz": round(miner_netz_ct, 1),
                "kessel": round(p["kessel_ct"], 1), "kessel_name": p["kessel"], "netz_ct": round(netz_ct, 1),
            },
        }

    def planen(self) -> None:
        if not self.aktiv():
            self.plan, self.kurve, self.empf_kwh = [], [], None
            return
        p = self._preise()
        plan = []
        auto_rest = self.auto_bedarf()
        for i in range(3):
            td = self._tag_daten(i)
            if auto_rest > 0 and td.get("s") is not None:
                td["auto_kwh"] = round(min(auto_rest, td["s"]), 1)
                auto_rest -= td["auto_kwh"]
            e: dict[str, Any] = {k: (round(v, 1) if isinstance(v, float) else v) for k, v in td.items()}
            try:
                opt = self._rechnen(td, p)
                if opt:
                    e["opt"] = opt
                    e["nur_wp"] = self._rechnen(td, p, "wp")
                    e["nur_miner"] = self._rechnen(td, p, "miner")
                    e["modus_art"] = self._art_tag(td, opt)
                else:
                    e["fehlt"] = "Außentemperatur oder PV-Prognose fehlt"
            except Exception:  # noqa: BLE001
                _LOGGER.warning("Strategie: Tag %s nicht berechenbar", td.get("datum"), exc_info=True)
                e["fehlt"] = "Rechenfehler"
            plan.append(e)
        self.plan = plan
        try:
            self._plan_merken(plan)
        except Exception:  # noqa: BLE001
            _LOGGER.debug("Strategie: Plan nicht gemerkt", exc_info=True)
        # Schwelle: ab welcher PV-Prognose lohnt der Miner? (Typischer Tag: morgen, sonst heute)
        basis = next((x for x in (plan[1:2] + plan[:1]) if x.get("opt")), None)
        self.kurve, self.empf_kwh = [], None
        if basis:
            td = self._tag_daten(basis["i"])
            td["i"] = 1  # immer als ganzen Tag rechnen
            grund_kw = _f(self.c._settings().get("grundlast_w"), 400) / 1000
            mx = max(30.0, (td.get("pv") or 0) * 1.5)
            schritte = 40
            for j in range(schritte + 1):
                pv = mx * j / schritte
                s = max(0.0, pv - grund_kw * td["sonne_h"])
                o = self._rechnen(td, p, s_override=s)
                w = self._rechnen(td, p, "wp", s_override=s)
                m = self._rechnen(td, p, "miner", s_override=s)
                if not o:
                    break
                self.kurve.append({"pv": round(pv, 1), "opt": o["netto_eur"], "wp": w["netto_eur"] if w else None, "miner": m["netto_eur"] if m else None, "x": o["x"], "y": o["y"]})
                if self.empf_kwh is None and o["x"] >= 0.3:
                    self.empf_kwh = round(pv, 1)

    def auto_bedarf(self) -> float:
        """kWh, die E-Autos aus dem Überschuss noch brauchen – nur Wallboxen, die im Energiemanager vor der Wärme stehen."""
        c = self.c
        if not c.cfg("em_aktiv") or not getattr(c, "em", None):
            return 0.0
        cfg = c.em.cfg()
        rang = cfg["rang"]
        grenze = min(rang.index(x) for x in ("miner", "waermepumpe") if x in rang) if any(x in rang for x in ("miner", "waermepumpe")) else len(rang)
        summe = 0.0
        for e in cfg["liste"]:
            if e["typ"] != "wallbox" or e["modus"] not in ("sonne", "sonne_min", "ziel") or e["id"] not in rang or rang.index(e["id"]) > grenze:
                continue
            z = c.em.zustand.get(e["id"], {})
            if z.get("verbunden") is False:
                continue
            soc = c.em._w(e.get("auto_soc", ""))
            if soc is not None:
                summe += max(0.0, (e["ziel_soc"] - soc) / 100 * e["auto_kwh"] / 0.9)
        return summe

    def autos(self) -> list[dict[str, Any]]:
        c = self.c
        if not getattr(c, "em", None):
            return []
        out = []
        d = c.em.daten()
        for e in d.get("liste", []):
            if e.get("typ") != "wallbox":
                continue
            z = c.em.zustand.get(e["id"], {})
            out.append({**e, "netz_stunden": z.get("netz_stunden") or [], "rang": d["rang"].index(e["id"]) if e["id"] in d["rang"] else None})
        return out

    def _art_tag(self, td: dict[str, Any], opt: dict[str, Any]) -> str:
        modus = str(self.c.cfg("strat_modus") or "auto")
        if modus in ("wp", "miner"):
            return modus
        if modus == "schwelle":
            pv = td.get("pv")
            if pv is None:
                return opt["art"]
            return "miner" if pv >= self.cfg("strat_schwelle_kwh", 8) else "wp"
        return opt["art"]

    # ---------------------------------------------------------- Netzstrom-Preise
    def stunden_preise(self, von: Any, bis: Any) -> list[tuple[Any, float]]:
        """Börsenpreise je Stunde (ct/kWh) zwischen von und bis – leer ohne dynamischen Tarif."""
        c = self.c
        if not (c.dyn_tarif() and c.preise):
            return []
        h: dict[Any, list[float]] = {}
        for k, v in c.preise.items():
            if not hasattr(k, "hour"):
                continue
            s = k.replace(minute=0, second=0, microsecond=0)
            if von <= s < bis:
                h.setdefault(s, []).append(float(v) * 100)
        return sorted((k, sum(v) / len(v)) for k, v in h.items())

    def billig_ct(self, datum: Any, n: int) -> float | None:
        """Ø der n günstigsten Stunden eines Tages (ct) – für die Rest-Wärme mit Netzstrom."""
        from datetime import datetime as _dt

        from homeassistant.util import dt as dt_util

        tz = dt_util.now().tzinfo
        von = _dt(datum.year, datum.month, datum.day, tzinfo=tz)
        liste = self.stunden_preise(von, von + timedelta(days=1))
        if len(liste) < 12 or n <= 0:
            return None
        w = sorted(v for _k, v in liste)[: max(1, n)]
        return sum(w) / len(w)

    def _netz_planen(self) -> None:
        """Welche Stunden (nächste 24 h) lädt die Wärmepumpe den Puffer mit Netzstrom vor?"""
        from homeassistant.util import dt as dt_util

        self.netz_stunden, self.netz_ct = [], None
        if not self.c.cfg("strat_netz_billig") or not self.plan:
            return
        jetzt = dt_util.now()
        von = jetzt.replace(minute=0, second=0, microsecond=0)
        liste = self.stunden_preise(von, von + timedelta(hours=24))
        if len(liste) < 6:
            return
        o0 = (self.plan[0].get("opt") or {})
        o1 = (self.plan[1].get("opt") or {}) if len(self.plan) > 1 else {}
        rest_h = 24 - jetzt.hour
        bedarf = _f(o0.get("rest")) + _f(o1.get("rest")) * max(0.0, 24 - rest_h) / 24
        vs = self.vorsorge()
        if vs:
            liter = self.puffer_liter()
            p = self.c.f(self.puffer_rolle())
            if p is not None:
                bedarf += max(0.0, vs["ziel"] - p) * liter * 1.163 / 1000
        if bedarf <= 0.5 or ("Wärmepumpe" not in str(o0.get("rest_quelle") or o1.get("rest_quelle") or "") and not vs):
            return
        cop_n = _f(o0.get("cop_nacht") or o1.get("cop_nacht"), 3)
        kwh_h = cop_n * self.cfg("wp_el_max_kw", 2.5)
        n = max(1, min(len(liste), int(bedarf / max(0.5, kwh_h) + 0.999)))
        beste = sorted(liste, key=lambda x: x[1])[:n]
        self.netz_stunden = sorted(k for k, _v in beste)
        self.netz_ct = round(sum(v for _k, v in beste) / len(beste), 1)

    def _in_netz_stunde(self) -> bool:
        from homeassistant.util import dt as dt_util

        if self.c.cfg("strat_netz_billig") and self.p48_netz_jetzt():
            return True
        h = dt_util.now().replace(minute=0, second=0, microsecond=0)
        return any(k == h for k in self.netz_stunden)

    # ---------------------------------------------------------- Regeln (jede Runde)
    def wp_da(self) -> bool:
        """Gibt es überhaupt eine Wärmepumpe mit Messwerten? (dann wird auch ohne Puffer-Strategie gemessen)"""
        c = self.c
        return bool(c.ent("wp_leistung") or c.ent("wp_betrieb") or c.ent("wp_strom_kwh") or c.ent("wp_waerme_kwh"))

    async def tick(self) -> None:
        if not self.aktiv():
            self.vorrang, self.grund, self.reserve, self.soll_lauf, self.will = "aus", "", 0.0, False, False
            # Messen (COP je Außentemperatur, Takten, Abtauen) und Heizkurve trotzdem – für alle Heizungsarten
            if self.wp_da():
                try:
                    self.messen()
                except Exception:  # noqa: BLE001
                    _LOGGER.debug("Strategie: Messen fehlgeschlagen", exc_info=True)
            try:
                self._hkb_sammeln()
            except Exception:  # noqa: BLE001
                _LOGGER.debug("Strategie: Heizkurve sammeln fehlgeschlagen", exc_info=True)
            return
        try:
            self.messen()
        except Exception:  # noqa: BLE001
            _LOGGER.debug("Strategie: Messen fehlgeschlagen", exc_info=True)
        jetzt = time.monotonic()
        if jetzt - self._plan_at >= PLAN_S:
            self._plan_at = jetzt
            try:
                self.planen()
                self._netz_planen()
                try:
                    self.plan48()
                except Exception:  # noqa: BLE001
                    _LOGGER.debug("Strategie: 48-h-Plan fehlgeschlagen", exc_info=True)
            except Exception:  # noqa: BLE001
                _LOGGER.warning("Strategie: Planung fehlgeschlagen", exc_info=True)
        try:
            await self._warmwasser()
        except Exception:  # noqa: BLE001
            _LOGGER.warning("Strategie: Warmwasser-Start fehlgeschlagen", exc_info=True)
        try:
            self._hkb_sammeln()
            self._monatsende()
        except Exception:  # noqa: BLE001
            _LOGGER.debug("Strategie: Berater/Bericht fehlgeschlagen", exc_info=True)
        self.vs = self.vorsorge()
        if self.vs and self.vs["datum"] != self._vs_gemeldet:
            self._vs_gemeldet = self.vs["datum"]
            self.c.notifier._send("wp_vorsorge", "❄️ Kälte-Vorsorge", f"{self.vs['grund']}: Der Puffer wird vorher bis {self.vs['ziel']:.0f} °C geladen – mit Sonne oder in günstigen Stunden.", [], force=True)
        if not self.c.cfg("strat_aktiv"):
            self.vorrang, self.reserve, self.soll_lauf, self.will, self.ueber = "aus", 0.0, False, False, False
            self.grund = "Strategie nur als Empfehlung (Steuerung aus)"
            await self._soll_temp(False)
            return
        heute = self.plan[0] if self.plan else {}
        art = heute.get("modus_art") or (heute.get("opt") or {}).get("art") or "miner"
        aussen = self.c.aussen()
        rolle = self.puffer_rolle()
        p = self.c.f(rolle)
        voll = p is not None and p >= self.cfg("wp_puffer_max", 55)
        el = self.el_w() or 0.0
        pv = self.c.f("pv") or 0.0
        frei = pv + max(0.0, self.c.total_power() or 0.0) + el  # was jetzt verteilt werden kann
        min_w = self.cfg("wp_el_min_kw", 0.6) * 1000
        em = bool(self.c.cfg("em_aktiv")) and "waermepumpe" in (getattr(self.c.em, "zuteilung", {}) or {})
        if em:
            frei = _f(self.c.em.zuteilung.get("waermepumpe"), 0.0)
        # Puffer als Speicher überladen: Puffer „voll“, aber noch Sonne übrig und die Wärmepumpe lohnt
        self.ueber = False
        if self.vs and p is not None and p < self.vs["ziel"] and (frei >= min_w or self._in_netz_stunde()):
            self.ueber = True  # Kälte-Vorsorge: Puffer vorher voll machen
        elif voll and art in ("wp", "beide") and self.c.cfg("wp_ueberladen") and p is not None and p < self.cfg("wp_ueberladen_max", 60) and frei >= min_w:
            pr = self._preise()
            cop_h = self.cop(aussen if aussen is not None else 5.0, self.cfg("wp_ueberladen_max", 60) + 3)[0]
            miner_wert = pr["a"] * pr["kessel_ct"] + pr["m"] if self.c.miners() else 0.0
            if cop_h >= 2.0 and cop_h * pr["kessel_ct"] >= miner_wert:
                self.ueber = True
        too_cold = aussen is not None and aussen < self.cfg("wp_grenze_aussen", -20)
        netz = False
        if too_cold:
            art, grund = "miner", f"zu kalt für die Wärmepumpe ({aussen:.0f} °C)"
        elif self.ueber and self.vs:
            grund = f"❄️ Kälte-Vorsorge: {self.vs['grund']} – Puffer bis {self.vs['ziel']:.0f} °C"
        elif self.ueber:
            grund = f"🔋 Puffer als Speicher überladen (bis {self.cfg('wp_ueberladen_max', 60):.0f} °C)"
        elif voll:
            art, grund = "miner", "Puffer voll"
        else:
            grund = NAMEN.get(art, art) + " (Plan für heute)"
            if self._in_netz_stunde():
                netz = True
                grund = f"💶 günstige Stunde ({self.netz_ct:.1f} ct) – Puffer mit Netzstrom laden" if self.netz_ct is not None else "💶 günstige Stunde"
        self.vorrang = art
        self.will = not too_cold and (self.ueber or (art in ("wp", "beide") and not voll))
        self.soll_lauf = netz or (self.will and frei >= min_w * (0.9 if em else 1.0))
        if self.soll_lauf and not netz:
            self._befehl_seit = self._befehl_seit or jetzt
            # Wärmepumpe springt nicht an (eigene Regelung, Sperrzeit …)? Dann bekommt der Miner den Überschuss.
            if el < min_w * 0.5 and jetzt - self._befehl_seit > self.cfg("wp_anlauf_min", 10) * 60:
                self._will_nicht_bis = jetzt + 1800
                self._befehl_seit = None
        else:
            self._befehl_seit = None
        if jetzt < self._will_nicht_bis and not netz:
            self.reserve = 0.0
            self.will = False
            grund += " – Wärmepumpe startet nicht, Miner übernimmt"
        elif self.soll_lauf and not em and not netz:
            self.reserve = max(0.0, min(self.ziel_w(), frei) - el)
        else:
            self.reserve = 0.0
        self.netz_jetzt = netz
        self.grund = grund
        await self._soll_temp(self.ueber)
        await self._wp_schalten(p)

    def ziel_w(self) -> float:
        """Wie viel Strom die Wärmepumpe aus dem Überschuss bekommen soll (W)."""
        ziel = self.cfg("wp_el_max_kw", 2.5) * 1000
        min_w = self.cfg("wp_el_min_kw", 0.6) * 1000
        if self.vorrang == "beide" and not self.ueber:
            opt = (self.plan[0].get("opt") or {}) if self.plan else {}
            ziel = max(min_w, min(ziel, _f(opt.get("wp_kw"), 1) * 1000))
        return ziel

    def em_wunsch(self) -> tuple[float, float, float, bool]:
        """Für den Energiemanager: (min, max, ist, läuft) in W."""
        if not self.aktiv() or not self.c.cfg("strat_aktiv") or not self.will:
            return 0.0, 0.0, 0.0, False
        el = self.el_w() or 0.0
        min_w = self.cfg("wp_el_min_kw", 0.6) * 1000
        return min_w, self.ziel_w(), el, el > min_w * 0.5

    def em_vor_miner(self) -> bool | None:
        """Für die Rangfolge im Energiemanager: Wärmepumpe vor dem Miner? None = Rangfolge wie eingestellt."""
        if not self.aktiv() or not self.c.cfg("strat_aktiv"):
            return None
        if str(self.c.cfg("strat_modus") or "auto") not in ("auto", "schwelle"):
            return None
        return self.vorrang in ("wp", "beide")

    async def _soll_temp(self, hoch: bool) -> None:
        """Überladen: Solltemperatur der Wärmepumpe anheben (optional) und danach zurücksetzen."""
        c = self.c
        eid = c.ent("wp_soll")
        if not eid:
            return
        dom = eid.split(".", 1)[0]
        st = c.hass.states.get(eid)
        if st is None:
            return
        if dom in ("climate", "water_heater"):
            ist = _f(st.attributes.get("temperature"), float("nan"))
        else:
            ist = _f(st.state, float("nan"))
        ziel = self.vs["ziel"] if (hoch and self.vs) else self.cfg("wp_ueberladen_max", 60)
        if not hoch and c.cfg("wp_vl_auto") and c.cfg("strat_aktiv"):
            noetig = self.vl_noetig()
            if noetig is not None:
                if self._soll_alt is None and ist == ist:
                    self._soll_alt = ist
                if ist == ist and abs(ist - noetig) < 1 or time.monotonic() - self._vl_auto_at < 1800:
                    return
                self._vl_auto_at = time.monotonic()
                hoch, ziel = True, noetig
        if hoch:
            if self._soll_alt is None and ist == ist and abs(ist - ziel) > 0.4:
                self._soll_alt = ist
            elif ist == ist and abs(ist - ziel) <= 0.4:
                return
            wert = ziel
        else:
            if self._soll_alt is None:
                return
            wert, self._soll_alt = self._soll_alt, None
        if dom in ("number", "input_number"):
            await c.dienst(dom, "set_value", {"entity_id": eid, "value": wert}, blocking=True)
        elif dom in ("climate", "water_heater"):
            await c.dienst(dom, "set_temperature", {"entity_id": eid, "temperature": wert}, blocking=True)

    async def _ausloesen(self, eid: str) -> None:
        dom = eid.split(".", 1)[0]
        svc = {"button": "press", "input_button": "press", "script": "turn_on"}.get(dom, "turn_on")
        await self.c.dienst(dom, svc, {"entity_id": eid}, blocking=True)

    def beste_ww_stunde(self) -> int:
        """Beste Stunde für Warmwasser: am meisten Sonne zwischen 10 und 16 Uhr (dann ist es auch am wärmsten)."""
        from homeassistant.util import dt as dt_util

        c = self.c
        st = c.prognose.stunden() if getattr(c, "prognose", None) and c.prognose.roh else {}
        d0 = dt_util.now().replace(hour=0, minute=0, second=0, microsecond=0)
        best, best_w = 13, -1.0
        for h in range(10, 17):
            w = _f(st.get(int((d0 + timedelta(hours=h)).timestamp())), -1)
            if w >= best_w - 1:  # bei Gleichstand die spätere (wärmere) Stunde
                best, best_w = h, max(w, best_w)
        return best

    async def _warmwasser(self) -> None:
        from homeassistant.util import dt as dt_util

        c = self.c
        jetzt = dt_util.now()
        tag = jetzt.date().isoformat()
        if self.ww_status.get("tag") != tag:
            self.ww_status = {"tag": tag, "stunde": self.beste_ww_stunde(), "ww": None, "legio": None}
        st = self.ww_status
        h = jetzt.hour
        if h < st["stunde"]:
            return
        legio_tag = int(self.cfg("wp_legio_tag", 7))
        if c.ent("wp_legionellen") and legio_tag == jetzt.weekday() and not st.get("legio"):
            await self._ausloesen(c.ent("wp_legionellen"))
            st["legio"] = f"{h:02d}:{jetzt.minute:02d}"
            c.notifier._send("wp_legio", "♨️ Legionellenschaltung gestartet", f"Zur sonnigsten Stunde ({h} Uhr) – mit möglichst viel eigenem Strom.", [], force=True)
        if not c.cfg("wp_ww_beste") or not c.ent("wp_ww_laden") or st.get("ww") or h > 16:
            return
        ww = c.f("ww_temp")
        if ww is not None and ww >= self.cfg("wp_ww_unter", 45):
            st["ww"] = "nicht nötig"
            return
        sonne = (c.f("pv") or 0) + max(0.0, c.total_power() or 0.0) >= self.cfg("wp_el_min_kw", 0.6) * 1000
        if not sonne and h < 16:
            return  # später noch mal versuchen
        await self._ausloesen(c.ent("wp_ww_laden"))
        st["ww"] = f"{h:02d}:{jetzt.minute:02d}"

    async def _wp_schalten(self, puffer_oben: float | None) -> None:
        art = str(self.c.cfg("wp_steuerung") or "sg")
        if hasattr(self.c, "oelwp_aktiv") and self.c.oelwp_aktiv():
            return  # Öl & Wärmepumpe (Puffer Mitte) schaltet die Wärmepumpe – nicht doppelt regeln
        if art == "schalter" and self.c.ent("wp_freigabe"):
            netz = puffer_oben is not None and puffer_oben < self.cfg("wp_netz_unter", 40)
            an = self.soll_lauf or netz
            ist = self._an("wp_freigabe")
            if ist is None or bool(ist) != an:
                await self.c.switch("wp_freigabe", an)

    def sg_ziel(self) -> int | None:
        """Für SG-Ready: 3 (Empfehlung), wenn die Strategie die Wärmepumpe will, sonst 2 – None = nicht zuständig."""
        if not self.aktiv() or not self.c.cfg("strat_aktiv") or str(self.c.cfg("wp_steuerung") or "sg") != "sg":
            return None
        if self.soll_lauf and self.ueber:
            return 4
        return 3 if self.soll_lauf and (self.netz_jetzt or time.monotonic() >= self._will_nicht_bis) else 2

    def reserve_w(self) -> float:
        return self.reserve if self.aktiv() and self.c.cfg("strat_aktiv") else 0.0

    # ================================================================ v3.11
    # ---------------------------------------------------------- Tageswerte (für Rückblick, Bericht, Simulation)
    def _tageswerte(self, t: dict[str, Any], dt: float, el: float | None, th: float | None, lauf: bool | None) -> None:
        if dt <= 0:
            return
        c = self.c
        h = dt / 3600
        pv = c.f("pv")
        miner = max(0.0, c.total_power() or 0.0)
        wp = max(0.0, el or 0.0) if lauf else 0.0
        verbrauch = miner + wp
        if pv is not None:
            ueb = pv + verbrauch
            anteil = max(0.0, min(1.0, ueb / verbrauch)) if verbrauch > 1 else 0.0
            t["einsp"] = t.get("einsp", 0.0) + max(0.0, pv) * h / 1000
            t["bezug"] = t.get("bezug", 0.0) + max(0.0, -pv) * h / 1000
            t["s_kwh"] = t.get("s_kwh", 0.0) + max(0.0, ueb) * h / 1000
        else:
            anteil = 0.0
        t["mi_kwh"] = t.get("mi_kwh", 0.0) + miner * h / 1000
        t["mi_pv"] = t.get("mi_pv", 0.0) + miner * anteil * h / 1000
        t["wp_pv_el"] = t.get("wp_pv_el", 0.0) + wp * anteil * h / 1000
        t["wp_pv_th"] = t.get("wp_pv_th", 0.0) + (max(0.0, th or 0.0) if lauf else 0.0) * anteil * h / 1000
        m_ct = _f((c.rent or {}).get("mining_ct"), 0.0)
        t["mining_eur"] = t.get("mining_eur", 0.0) + miner * h / 1000 * m_ct / 100
        if c.ent("pv_erzeugung"):
            t["pv_kwh"] = t.get("pv_kwh", 0.0) + max(0.0, c.f("pv_erzeugung") or 0.0) * h / 1000
        a = c.aussen()
        if a is not None:
            t["a_sum"] = t.get("a_sum", 0.0) + a * h
            t["a_h"] = t.get("a_h", 0.0) + h

    # ---------------------------------------------------------- Abtauen + Störungen
    def _abtau_stoerung(self, t: dict[str, Any], jetzt: float, dt: float, el: float | None, lauf: bool | None) -> None:
        c = self.c
        vl, rl = c.f("wp_vorlauf"), c.f("wp_ruecklauf")
        # Abtauen: Wärmepumpe läuft (oder gerade Betriebsmeldung), Vorlauf fällt unter den Rücklauf
        abtau = bool(lauf) and vl is not None and rl is not None and vl < rl - 0.5
        if abtau and not self._abtau:
            self._abtau_starts = [x for x in self._abtau_starts if jetzt - x < 3600] + [jetzt]
            t["abtau_n"] = t.get("abtau_n", 0) + 1
        if abtau and dt > 0:
            q = c.f("wp_durchfluss")
            entzug = 0.0
            if q is not None and vl is not None and rl is not None:
                u = str(c.attr("wp_durchfluss", "unit_of_measurement") or "").lower().replace(" ", "")
                lh = q * 1000 if "m³/h" in u or "m3/h" in u else q if "l/h" in u else q * 60
                entzug = lh * 1.163 * (rl - vl)
            t["abtau_kwh"] = t.get("abtau_kwh", 0.0) + (entzug + max(0.0, el or 0.0)) * dt / 3.6e6
            t["abtau_min"] = t.get("abtau_min", 0.0) + dt / 60
        self._abtau = abtau
        n_h = len([x for x in self._abtau_starts if jetzt - x < 3600])
        if n_h > self.cfg("wp_abtau_max", 3) > 0:
            self._melden("abtau", "❄️ Wärmepumpe taut auffällig oft ab", f"{n_h}× in der letzten Stunde (heute {t.get('abtau_n', 0)}×). Verdampfer vereist oder verschmutzt? Laub, Schnee, Luftweg und Kondensatablauf prüfen.")
        # Störungs-Früherkennung – nur im ruhigen Betrieb
        if not lauf or not self._lauf_seit or jetzt - self._lauf_seit < 900 or abtau or vl is None or rl is None:
            self._stoer_seit.clear()
            return
        sp = vl - rl
        checks = {
            "spreizung_gross": (sp > self.cfg("wp_spreizung_max", 10), f"Spreizung {_de(sp)} K – zu wenig Durchfluss? Filter/Schmutzfänger, Luft im System, Pumpe prüfen."),
            "spreizung_klein": (0 <= sp < 1.0 and (el or 0) > self.cfg("wp_el_min_kw", 0.6) * 800, f"Spreizung nur {_de(sp)} K bei voller Leistung – Fühler falsch platziert oder Wärme kommt nicht an?"),
            "vl_hoch": (vl > max(self.vl(), self.cfg("wp_ueberladen_max", 60) if self.ueber else 0) + 10, f"Vorlauf {vl:.0f} °C – deutlich über dem eingestellten Wert, schlecht für den COP."),
        }
        a = c.aussen()
        if a is not None and self.cop_live:
            b = self.bins.get(str(int(round(a / 5.0) * 5)))
            if b and b["n"] >= 200:
                soll = b["cop"] / b["n"] * vl_faktor(a, vl, b["vl"] / b["n"])
                self._cop_hist = [(x, y) for x, y in self._cop_hist if jetzt - x < 7200] + [(jetzt, self.cop_live / soll)]
                if len(self._cop_hist) >= 240:
                    r = sum(y for _x, y in self._cop_hist) / len(self._cop_hist)
                    checks["cop"] = (r < 0.8, f"COP seit 2 Stunden {100 - r * 100:.0f} % schlechter als sonst bei {a:.0f} °C – Verdampfer, Kältekreis oder Fühler prüfen.")
        for k, (schlecht, text) in checks.items():
            if schlecht:
                self._stoer_seit.setdefault(k, jetzt)
                if jetzt - self._stoer_seit[k] >= 1200:
                    self._melden(k, "♨️ Wärmepumpe: Auffälligkeit", text)
            else:
                self._stoer_seit.pop(k, None)
        self.stoerungen = {k: text for k, (schlecht, text) in checks.items() if schlecht and jetzt - self._stoer_seit.get(k, jetzt) >= 1200}

    def _melden(self, art: str, titel: str, text: str) -> None:
        jetzt = time.monotonic()
        if jetzt - self._gemeldet.get(art, -1e9) < 12 * 3600:
            return
        self._gemeldet[art] = jetzt
        self.meldungen = ([{"zeit": time.time(), "art": art, "text": text}] + self.meldungen)[:20]
        self.c.notifier._send(f"wp_{art}", titel, text, [], force=True)

    def monate(self) -> list[dict[str, Any]]:
        """Monatsbericht: Strom, Wärme, COP, Starts, kurze Läufe, Abtauungen."""
        m: dict[str, dict[str, float]] = {}
        for tag, v in self.tage.items():
            x = m.setdefault(tag[:7], {"el": 0.0, "th": 0.0, "starts": 0.0, "kurz": 0.0, "lauf_min": 0.0, "abtau_n": 0.0, "abtau_kwh": 0.0, "tage": 0.0})
            for k in ("el", "th", "starts", "kurz", "lauf_min", "abtau_n", "abtau_kwh"):
                x[k] += float(v.get(k, 0) or 0)
            x["tage"] += 1
        out = []
        for mon, x in sorted(m.items())[-13:]:
            out.append({"monat": mon, "el": round(x["el"], 1), "th": round(x["th"], 1), "cop": round(x["th"] / x["el"], 2) if x["el"] > 1 and x["th"] > 0 else None,
                        "starts_tag": round(x["starts"] / max(1, x["tage"]), 1), "lauf_min": round(x["lauf_min"] / max(1, x["starts"])) if x["starts"] else None,
                        "kurz_anteil": round(100 * x["kurz"] / x["starts"]) if x["starts"] else None, "abtau_n": int(x["abtau_n"]),
                        "abtau_kwh": round(x["abtau_kwh"], 1), "abtau_anteil": round(100 * x["abtau_kwh"] / x["th"], 1) if x["th"] > 1 else None})
        return out

    def takt(self) -> dict[str, Any]:
        """Takten: Starts je Stunde (jetzt) und je Tag, mittlere Laufzeit – mit Einschätzung."""
        from homeassistant.util import dt as dt_util

        heute = self.tage.get(dt_util.now().date().isoformat(), {})
        letzte = [v for _k, v in sorted(self.tage.items())[-7:]]
        starts = sum(float(v.get("starts", 0) or 0) for v in letzte)
        lauf = sum(float(v.get("lauf_min", 0) or 0) for v in letzte)
        kurz = sum(float(v.get("kurz", 0) or 0) for v in letzte)
        n_h = len([x for x in self._starts if time.monotonic() - x < 3600])
        mittel = lauf / starts if starts else None
        urteil, rat = "ok", ""
        if starts and (kurz / starts > 0.3 or (mittel is not None and mittel < 15)):
            urteil = "taktet"
            rat = ("Die Wärmepumpe geht zu oft an und aus. Hilft meist: Heizkurve etwas flacher (weniger Leistung nötig), Schalthysterese größer, "
                   "mehr Heizkreise offen lassen (Thermostate nicht zu), ggf. Puffer oder Mindestlaufzeit am Regler.")
        elif starts and starts / max(1, len(letzte)) > 24:
            urteil = "oft"
            rat = "Mehr als ein Start pro Stunde im Schnitt – beobachten; ideal sind wenige lange Läufe."
        return {"jetzt_h": n_h, "heute": int(heute.get("starts", 0) or 0), "starts_7t": int(starts), "lauf_min": round(mittel) if mittel else None,
                "kurz_anteil": round(100 * kurz / starts) if starts else None, "urteil": urteil, "rat": rat, "max_h": self.cfg("wp_takt_max", 3)}

    def gesundheit(self) -> dict[str, Any]:
        from homeassistant.util import dt as dt_util

        t = self.tage.get(dt_util.now().date().isoformat(), {})
        c = self.c
        vl, rl = c.f("wp_vorlauf"), c.f("wp_ruecklauf")
        return {
            "abtau_heute": int(t.get("abtau_n", 0)), "abtau_kwh": round(t.get("abtau_kwh", 0.0), 2), "abtau_min": round(t.get("abtau_min", 0.0)),
            "abtau_stunde": len([x for x in self._abtau_starts if time.monotonic() - x < 3600]), "abtau_jetzt": self._abtau,
            "spreizung": round(vl - rl, 1) if vl is not None and rl is not None and self.laeuft() else None,
            "probleme": list(self.stoerungen.values()), "meldungen": self.meldungen[:8],
            "kann": {"abtau": bool(c.ent("wp_vorlauf") and c.ent("wp_ruecklauf")), "cop": bool(self.bins)},
        }

    # ---------------------------------------------------------- Heizkurven-Berater
    def _hkb_sammeln(self) -> None:
        if time.time() - self._hkb_t < 1800:
            return
        c = self.c
        aussen = c.aussen()
        vl = next((c.f(r) for r in ("hk_vorlauf", "heiz_vorlauf") if c.ent(r) and c.f(r) is not None), None)
        if aussen is None or vl is None or aussen > 16 or c.hk_pumpe() is False:
            return
        abw = []
        r_mod = getattr(c, "raeume", None)
        if r_mod is not None:
            for r in r_mod.cfg()["liste"]:
                z = r_mod.z.get(r["id"]) or {}
                ist = r_mod.ist(r)
                if ist is None or z.get("soll") is None or r["modus"] == "aus" or r_mod.fenster_offen(r):
                    continue
                abw.append((round(ist - z["soll"], 2), r["name"]))
        self._hkb_t = time.time()
        p = [round(aussen, 1), round(vl, 1)]
        if abw:
            lo = min(abw)
            p += [lo[0], round(sum(x for x, _n in abw) / len(abw), 2), lo[1]]
        self.hkb = (self.hkb + [p])[-600:]

    def berater(self) -> dict[str, Any]:
        """Wie weit lässt sich der Vorlauf senken, ohne dass der kälteste Raum zu kalt wird?"""
        from .raeume import heizkurve, kurve_bei

        c = self.c
        punkte = [p for p in self.hkb if len(p) >= 2]
        mit_raum = [p for p in punkte if len(p) >= 5]
        heizk = str(c.cfg("hk1_typ") or c.cfg("heizkreis1") or "")
        k = 1.5 if "fu" in heizk.lower() or "fbh" in heizk.lower() else 2.5  # K Vorlauf je K Raum
        jetzt_kurve = heizkurve([[p[0], p[1]] for p in punkte])
        out: dict[str, Any] = {"n": len(punkte), "n_raum": len(mit_raum), "k": k, "kurve": jetzt_kurve, "bins": []}
        if not jetzt_kurve:
            out["hinweis"] = "Sammelt noch: alle 30 min ein Wert bei laufender Heizung (Außentemperatur, Heizkreis-Vorlauf, Räume). Nach ein paar Tagen mit verschiedenen Außentemperaturen gibt es eine Empfehlung."
            return out
        neu_punkte = []
        for lo in range(-15, 16, 5):
            b = [p for p in mit_raum if lo - 2.5 <= p[0] < lo + 2.5]
            vl_ist = kurve_bei(jetzt_kurve, lo)
            if len(b) < 4:
                out["bins"].append({"aussen": lo, "vl": round(vl_ist, 1), "vl_neu": None, "n": len(b)})
                continue
            kalt = sorted(p[2] for p in b)[len(b) // 4]  # unteres Viertel: auch an kühlen Tagen reicht es
            namen = [p[4] for p in b if p[2] <= kalt]
            delta = (kalt - 0.3) * k
            delta = max(-6.0, min(8.0, delta))
            vl_neu = vl_ist - delta
            neu_punkte += [[lo, vl_neu]] * 3
            out["bins"].append({"aussen": lo, "vl": round(vl_ist, 1), "vl_neu": round(vl_neu, 1), "n": len(b), "kalt": round(kalt, 1), "raum": max(set(namen), key=namen.count) if namen else ""})
        neu = heizkurve(neu_punkte) if len({p[0] for p in neu_punkte}) >= 2 else None
        out["kurve_neu"] = neu
        if neu:
            # Wirkung auf den COP bei typischen Heiztagen (−5 … +10 °C)
            gew = []
            for a in (-5, 0, 5, 10):
                alt_vl, neu_vl = kurve_bei(jetzt_kurve, a), kurve_bei(neu, a)
                gew.append(vl_faktor(a, neu_vl + 3, alt_vl + 3))
            out["cop_plus_pct"] = round((sum(gew) / len(gew) - 1) * 100, 1)
            jaz = self.jaz_gemessen(365)
            if jaz and out["cop_plus_pct"] > 0:
                preis = (self._preise()["wp_tarif_ct"] or c.aktueller_preis() * 100) / 100
                out["eur_jahr"] = round(jaz["el"] * 365 / max(1, len(self.tage)) * (1 - 1 / (1 + out["cop_plus_pct"] / 100)) * preis)
            out["steigung"] = (round(jetzt_kurve["b"], 2), round(neu["b"], 2))
        # Puffer nur so warm laden wie nötig
        ziel = self.vl_noetig()
        if ziel is not None:
            a = c.aussen() if c.aussen() is not None else 5.0
            out["puffer"] = {"noetig": ziel, "eingestellt": self.cfg("wp_vl_puffer", 45), "cop_plus_pct": round((vl_faktor(a, ziel, self.cfg("wp_vl_puffer", 45)) - 1) * 100, 1), "auto": bool(c.cfg("wp_vl_auto"))}
        return out

    def vl_noetig(self) -> float | None:
        """Vorlauf, den der Puffer heute mindestens braucht: Heizkurve beim kältesten Wert der nächsten 24 h + 3 K."""
        from .raeume import heizkurve, kurve_bei

        c = self.c
        k = heizkurve([[p[0], p[1]] for p in self.hkb if len(p) >= 2])
        if not k and getattr(c, "raeume", None):
            k = c.raeume.kurve()
        if not k:
            return None
        tmin = None
        if self.plan:
            werte = [x.get("tmin") for x in self.plan[:2] if x.get("tmin") is not None]
            tmin = min(werte) if werte else None
        if tmin is None:
            tmin = c.aussen()
        if tmin is None:
            return None
        return round(max(30.0, min(60.0, kurve_bei(k, tmin) + 3)), 0)

    # ---------------------------------------------------------- Kälte-Vorsorge
    def vorsorge(self) -> dict[str, Any] | None:
        if not self.c.cfg("kv_aktiv") or not self.plan:
            return None
        heute = self.plan[0]
        t0 = heute.get("tmin") if heute.get("tmin") is not None else heute.get("aussen")
        for x in self.plan[1:3]:
            tmin = x.get("tmin") if x.get("tmin") is not None else x.get("aussen")
            if tmin is None:
                continue
            sturm = x.get("code") in (65, 67, 75, 82, 86, 95, 96, 99)
            if tmin <= self.cfg("kv_grenze", -5) or (t0 is not None and t0 - tmin >= self.cfg("kv_sturz", 8)) or sturm:
                grund = f"{'Unwetter' if sturm else 'Kälte'} am {x['datum'][8:10]}.{x['datum'][5:7]}. ({tmin:.0f} °C)"
                return {"grund": grund, "ziel": self.cfg("kv_ziel", 60), "datum": x["datum"]}
        return None

    # ---------------------------------------------------------- Rückblick
    def _plan_merken(self, plan: list[dict[str, Any]]) -> None:
        def kurz(e: dict[str, Any]) -> dict[str, Any] | None:
            o = e.get("opt")
            if not o:
                return None
            return {"art": e.get("modus_art") or o["art"], "x": o["x"], "y": o["y"], "e": o["e"], "netto": o["netto_eur"], "q": o["q"], "h": o["h"], "s": o["s"],
                    "cop": o["cop"], "rest_ct": o["rest_ct"], "pv": e.get("pv"), "nur_wp": (e.get("nur_wp") or {}).get("netto_eur"), "nur_miner": (e.get("nur_miner") or {}).get("netto_eur"), "sf": e.get("s_faktor", 1.0)}
        if plan and plan[0].get("opt"):
            t = self.tage.setdefault(plan[0]["datum"], {"el": 0.0, "th": 0.0})
            t.setdefault("plan", kurz(plan[0]))
        if len(plan) > 1 and plan[1].get("opt"):
            self.tage.setdefault(plan[1]["datum"], {"el": 0.0, "th": 0.0})["plan_vortag"] = kurz(plan[1])

    def rueckblick(self, n: int = 30) -> dict[str, Any]:
        from homeassistant.util import dt as dt_util

        p = self._preise()
        heute = dt_util.now().date().isoformat()
        miner_kw = self.c.profil_max() * len(self.c.miners()) / 1000 if self.c.hat_miner() else 0.0
        tage = []
        for d, t in sorted(self.tage.items())[-n - 1:]:
            pl = t.get("plan_vortag") or t.get("plan")
            if not pl or t.get("a_h", 0) < 3:
                continue
            s = t.get("s_kwh", 0.0)
            q, w, cop = pl["q"], pl["rest_ct"], pl["cop"]
            if t.get("wp_pv_el", 0) > 0.3 and t.get("wp_pv_th", 0) > 0:
                cop = t["wp_pv_th"] / t["wp_pv_el"]
            waerme = t.get("mi_pv", 0.0) * p["a"] + t.get("wp_pv_th", 0.0)
            ist = (t.get("mi_pv", 0.0) * p["m"] + t.get("einsp", 0.0) * p["f"] - max(0.0, q - waerme) * w) / 100
            sonne = 8.0
            alt = {}
            for nur in ("wp", "miner", None):
                o = optimieren(s, pl["h"], p["a"], cop, p["m"], w, p["f"], miner_kw * sonne, self.cfg("wp_el_max_kw", 2.5) * sonne, nur)
                alt[nur or "best"] = round((o["x"] * p["m"] + o["e"] * p["f"] - max(0.0, q - o["waerme"]) * w) / 100, 2)
            tage.append({
                "datum": d, "heute": d == heute, "art": pl["art"], "plan_netto": pl["netto"], "plan_pv": pl.get("pv"), "pv": round(t["pv_kwh"], 1) if "pv_kwh" in t else None,
                "s": round(s, 1), "mi_pv": round(t.get("mi_pv", 0.0), 1), "wp_pv": round(t.get("wp_pv_el", 0.0), 1), "einsp": round(t.get("einsp", 0.0), 1),
                "waerme_pv": round(waerme, 1), "cop": round(cop, 2), "ist": round(ist, 2), "nur_wp": alt["wp"], "nur_miner": alt["miner"], "best": alt["best"],
                "aussen": round(t["a_sum"] / t["a_h"], 1) if t.get("a_h") else None,
            })
        fertig = [x for x in tage if not x["heute"]]

        def summe(k: str, liste: list[dict[str, Any]]) -> float:
            return round(sum(x[k] for x in liste), 2)

        zus = {}
        for k, liste in (("7", fertig[-7:]), ("30", fertig[-30:])):
            if liste:
                zus[k] = {"tage": len(liste), "ist": summe("ist", liste), "nur_wp": summe("nur_wp", liste), "nur_miner": summe("nur_miner", liste), "best": summe("best", liste)}
        return {"tage": list(reversed(tage)), "summe": zus}

    # ---------------------------------------------------------- Bericht (Monat / Jahr)
    def bericht(self, zeitraum: str) -> dict[str, Any]:
        p = self._preise()
        tage = {d: t for d, t in self.tage.items() if d.startswith(zeitraum)}
        s = {k: round(sum(_f(t.get(k)) for t in tage.values()), 2) for k in ("el", "th", "mi_kwh", "mi_pv", "wp_pv_el", "wp_pv_th", "einsp", "bezug", "mining_eur", "pv_kwh", "abtau_n", "abtau_kwh", "starts", "lauf_min", "kurz")}
        a_h = sum(_f(t.get("a_h")) for t in tage.values())
        s["aussen"] = round(sum(_f(t.get("a_sum")) for t in tage.values()) / a_h, 1) if a_h else None
        s["tage"] = len(tage)
        s["jaz"] = round(s["th"] / s["el"], 2) if s["el"] > 1 else None
        s["miner_waerme"] = round(s["mi_kwh"] * p["a"], 1)
        s["waerme"] = round(s["th"] + s["miner_waerme"], 1)
        s["waerme_pv"] = round(s["wp_pv_th"] + s["mi_pv"] * p["a"], 1)
        s["einsp_eur"] = round(s["einsp"] * p["f"] / 100, 2)
        # was die Wärme mit der Zusatzheizung gekostet hätte
        s["kessel_eur"] = round(s["waerme"] * p["kessel_ct"] / 100, 2)
        strom_ct = self.c.aktueller_preis() * 100
        s["netz_eur"] = round(((s["el"] - s["wp_pv_el"]) * (p["wp_tarif_ct"] or strom_ct) + (s["mi_kwh"] - s["mi_pv"]) * strom_ct) / 100, 2)
        s["ersparnis_eur"] = round(s["kessel_eur"] + s["mining_eur"] - s["netz_eur"] - (s["wp_pv_el"] + s["mi_pv"]) * p["f"] / 100, 2)
        # CO₂: Wärme statt Kessel (Öl ≈ 0,31 kg/kWh) minus Netzstrom (≈ 0,38 kg/kWh)
        netz_kwh = (s["el"] - s["wp_pv_el"]) + (s["mi_kwh"] - s["mi_pv"])
        s["co2_kg"] = round(s["waerme"] * 0.31 - netz_kwh * 0.38)
        s["kessel"] = p["kessel"]
        s["tage_liste"] = [{"datum": d, "th": round(_f(t.get("th")), 1), "el": round(_f(t.get("el")), 1), "mi": round(_f(t.get("mi_kwh")), 1), "einsp": round(_f(t.get("einsp")), 1),
                            "aussen": round(t["a_sum"] / t["a_h"], 1) if t.get("a_h") else None} for d, t in sorted(tage.items())]
        return s

    def _monatsende(self) -> None:
        from homeassistant.util import dt as dt_util

        m = dt_util.now().strftime("%Y-%m")
        if not self._monat:
            self._monat = m
            return
        if m != self._monat:
            alt, self._monat = self._monat, m
            b = self.bericht(alt)
            if b["tage"] >= 5:
                namen = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]
                titel = f"📄 Monatsbericht {namen[int(alt[5:7]) - 1]} {alt[:4]}"
                text = f"Wärme {b['waerme']:.0f} kWh ({b['waerme_pv']:.0f} kWh aus Sonne), JAZ {b['jaz'] or '–'}, Mining {b['mining_eur']:.2f} €, Ersparnis ≈ {b['ersparnis_eur']:.0f} €. Als PDF: Seite „Strategie“ › Bericht.".replace(".", ",", 0)
                self.c.notifier._send("wp_bericht", titel, text, [], force=True)

    def monate(self) -> list[str]:
        return sorted({d[:7] for d in self.tage}, reverse=True)

    # ---------------------------------------------------------- Was wäre, wenn
    async def simulation(self, v: dict[str, Any]) -> dict[str, Any]:
        tage, quelle = await self._sim_tage()
        if not tage:
            return {"fehler": "Noch keine Daten: Es braucht die Statistik von Außentemperatur und PV-Erzeugung (W) in Home Assistant oder ein paar Wochen eigene Messung."}
        p = self._preise()
        grund_kw = _f(self.c._settings().get("grundlast_w"), 400) / 1000
        sonne_m = [6, 7, 9, 11, 12, 13, 13, 12, 10, 8, 6, 5]

        def lauf(ov: dict[str, Any]) -> dict[str, float]:
            self._ov = ov
            pp = dict(p)
            if "einsp_ct" in ov:
                pp["f"] = ov["einsp_ct"]
            if "mining_ct" in ov:
                pp["m"] = ov["mining_ct"]
            sm = {"netto": 0.0, "mining": 0.0, "einsp": 0.0, "waerme_pv": 0.0, "rest": 0.0, "rest_eur": 0.0, "x": 0.0, "y": 0.0}
            try:
                for d, a, pv in tage:
                    sh = sonne_m[int(d[5:7]) - 1]
                    pv2 = pv * ov.get("pv_faktor", 1.0)
                    q = self.c._tag_waerme_kwh(a)[0]
                    if q is None:
                        continue
                    td = {"i": 1, "datum": d, "aussen": a, "t_tag": a + 3, "t_nacht": a - 3, "sonne_h": sh, "q": q, "pv": pv2, "s": max(0.0, pv2 - grund_kw * sh)}
                    o = self._rechnen(td, pp)
                    if not o:
                        continue
                    sm["netto"] += o["netto_eur"]
                    sm["mining"] += o["mining_eur"]
                    sm["einsp"] += o["e"]
                    sm["waerme_pv"] += o["waerme_pv"]
                    sm["rest"] += o["rest"]
                    sm["rest_eur"] += o["rest_eur"]
                    sm["x"] += o["x"]
                    sm["y"] += o["y"]
            finally:
                self._ov = {}
            return {k: round(x, 1) for k, x in sm.items()}

        basis = lauf({})
        var = lauf({k: x for k, x in v.items() if x is not None})
        diff = var["netto"] - basis["netto"]
        jahr = len(tage) >= 300  # nur ein ganzes Jahr lässt sich ehrlich hochrechnen (Sommer ≠ Winter)
        f = 365 / len(tage) if jahr else None
        return {"tage": len(tage), "quelle": quelle, "von": tage[0][0], "bis": tage[-1][0], "basis": basis, "variante": var,
                "diff": round(diff, 2), "diff_jahr": round(diff * f) if f else None, "invest": v.get("invest"),
                "amortisation": round(_f(v.get("invest")) / (diff * f), 1) if f and v.get("invest") and diff > 0 else None}

    async def _sim_tage(self) -> tuple[list[tuple[str, float, float]], str]:
        """Tage (Datum, Ø Außen, PV kWh) – aus der HA-Statistik (bis 1 Jahr), sonst aus den eigenen Messungen."""
        c = self.c
        ids = {r: c.ent(r) for r in ("aussentemp", "pv_erzeugung") if c.ent(r)}
        if len(ids) == 2:
            try:
                from homeassistant.components.recorder import get_instance
                from homeassistant.components.recorder.statistics import statistics_during_period
                from homeassistant.util import dt as dt_util

                start = dt_util.now() - timedelta(days=365)
                res = await get_instance(c.hass).async_add_executor_job(statistics_during_period, c.hass, start, None, set(ids.values()), "day", None, {"mean"})

                def tagwerte(eid: str) -> dict[str, float]:
                    out = {}
                    for row in res.get(eid) or []:
                        st = row.get("start")
                        if isinstance(st, (int, float)):
                            st = dt_util.as_local(dt_util.utc_from_timestamp(st))
                        if st is None or row.get("mean") is None:
                            continue
                        out[dt_util.as_local(st).date().isoformat()] = float(row["mean"])
                    return out

                aw, pw = tagwerte(ids["aussentemp"]), tagwerte(ids["pv_erzeugung"])
                faktor = 1000.0 if str(c.attr("pv_erzeugung", "unit_of_measurement") or "").lower() == "kw" else 1.0
                tage = [(d, aw[d], max(0.0, pw[d]) * faktor * 24 / 1000) for d in sorted(aw) if d in pw]
                if len(tage) >= 14:
                    return tage, "Home-Assistant-Statistik"
            except Exception:  # noqa: BLE001
                _LOGGER.info("Strategie: HA-Statistik nicht lesbar", exc_info=True)
        tage = [(d, t["a_sum"] / t["a_h"], t["pv_kwh"]) for d, t in sorted(self.tage.items()) if t.get("a_h", 0) >= 20 and "pv_kwh" in t]
        return tage, "eigene Messung"

    # ---------------------------------------------------------- 48-Stunden-Gesamtplan
    def plan48(self) -> dict[str, Any]:
        """Stündlicher Plan für alle Verbraucher (Akku, E-Auto, Wärmepumpe, Miner) über 48 h.

        Je Stunde: PV-Prognose, Preis, Außentemperatur → Überschuss in der Reihenfolge des
        Energiemanagers verteilen (Wärmepumpe/Miner wie die Tages-Strategie), Puffer als Wärmespeicher
        mitführen. Fehlt Wärme, lädt die Wärmepumpe in den günstigsten Stunden davor mit Netzstrom vor.
        """
        from datetime import datetime as _dt

        from homeassistant.util import dt as dt_util

        c = self.c
        cfg = c._settings()
        jetzt = dt_util.now()
        h0 = jetzt.replace(minute=0, second=0, microsecond=0)
        stunden = [h0 + timedelta(hours=i) for i in range(48)]
        # PV je Stunde (W → kWh)
        pv_st = c.prognose.stunden() if getattr(c, "prognose", None) is not None and c.prognose.roh else {}
        pv = [_f(pv_st.get(int(t.timestamp())), 0.0) / 1000 for t in stunden]
        if not pv_st:
            return {"fehlt": "Noch keine stündliche PV-Prognose."}
        # Preise
        dyn_liste = self.stunden_preise(h0, h0 + timedelta(hours=48))
        dyn = dict(dyn_liste)
        fest = c.aktueller_preis() * 100
        ki = getattr(c, "ki", None)
        preis, geschaetzt = [], []
        for t in stunden:
            if t in dyn:
                preis.append(dyn[t])
                geschaetzt.append(False)
                continue
            sch = ki.preis_schaetzung(t, dyn_liste[-24:]) if (ki is not None and dyn_liste) else None
            preis.append(sch if sch is not None else fest)
            geschaetzt.append(sch is not None)
        # Außentemperatur je Stunde aus Tages-Min/Max (Minimum ~6 Uhr, Maximum ~15 Uhr)
        tage = {x["datum"]: x for x in self.plan}
        import math

        def temp(t: Any) -> float:
            d = tage.get(t.date().isoformat()) or {}
            lo = d.get("tmin") if d.get("tmin") is not None else _f(d.get("aussen"), 5) - 3
            hi = d.get("tmax") if d.get("tmax") is not None else _f(d.get("aussen"), 5) + 3
            if 6 <= t.hour <= 15:
                return lo + (hi - lo) * (1 - math.cos(math.pi * (t.hour - 6) / 9)) / 2
            frac = ((t.hour - 15) % 24) / 15
            return hi - (hi - lo) * (1 - math.cos(math.pi * frac)) / 2

        aussen = [temp(t) for t in stunden]
        # Wärmebedarf je Stunde: Tagesbedarf nach Außentemperatur, kältere Stunden etwas mehr
        def bedarf(t: Any, a: float) -> float:
            d = tage.get(t.date().isoformat()) or {}
            q = d.get("q")
            if q is None:
                q = c._tag_waerme_kwh(a)[0] or 0.0
            mittel = _f(d.get("aussen"), a)
            return max(0.0, q / 24 * (1 + 0.04 * (mittel - a)))

        q_h = [bedarf(t, a) for t, a in zip(stunden, aussen)]
        grund_fest = _f(cfg.get("grundlast_w"), 400) / 1000
        pr = self._preise()
        a_m = pr["a"]
        # Puffer als Wärmespeicher (kWh oberhalb „nutzbar ab“)
        liter = self.puffer_liter() if self.aktiv() else _f(cfg.get("puffer_liter"), 1000)
        t_max = self.cfg("wp_ueberladen_max", 60) if c.cfg("wp_ueberladen") else self.cfg("wp_puffer_max", 55)
        t_min = _f(cfg.get("puffer_min_nutz"), 35)
        kap = max(1.0, liter * 1.163 * max(5.0, t_max - t_min) / 1000)
        p_ist = c.f(self.puffer_rolle()) if self.aktiv() else c.f("puffer_oben")
        soc_th = max(0.0, min(kap, (p_ist - t_min) / max(1.0, t_max - t_min) * kap)) if p_ist is not None else kap / 2
        # Akku
        akku_kap = _f(cfg.get("speicher_kwh"), 0) + _f(cfg.get("speicher2_kwh"), 0) + _f(cfg.get("speicher3_kwh"), 0) + _f(cfg.get("speicher4_kwh"), 0) + _f(cfg.get("speicher5_kwh"), 0)
        akku_max = _f(cfg.get("speicher_max_w"), 5000) / 1000 or 5.0
        soc = c.soc()
        akku = akku_kap * soc / 100 if (akku_kap > 0 and soc is not None) else None
        akku_min = akku_kap * _f(cfg.get("speicher_min_soc"), 10) / 100
        # E-Autos (Bedarf bis zur Abfahrt)
        autos = []
        for a in self.autos():
            if a.get("verbunden") is False or not a.get("fehlt_kwh"):
                continue
            ziel = jetzt.replace(hour=int(a.get("ziel_uhr", 7) or 7), minute=0, second=0, microsecond=0)
            if ziel <= jetzt:
                ziel += timedelta(days=1)
            autos.append({"id": a["id"], "name": a["name"], "rest": float(a["fehlt_kwh"]), "bis": ziel, "kw": a.get("max_a", 16) * 230 * a.get("phasen", 3) / 1000 * 0.9})
        # Reihenfolge
        rang = c.em.cfg()["rang"] if c.cfg("em_aktiv") and getattr(c, "em", None) else ["speicher", "miner", "waermepumpe", "kleinminer"]
        auto_ids = {a["id"] for a in autos}
        miner_kw = c.profil_max() * len(c.miners()) / 1000 if c.hat_miner() else 0.0
        wp_da = self.aktiv()
        wp_max, wp_min = self.cfg("wp_el_max_kw", 2.5), self.cfg("wp_el_min_kw", 0.6)
        rows = []
        for i, t in enumerate(stunden):
            tag = tage.get(t.date().isoformat()) or {}
            art = tag.get("modus_art") or (tag.get("opt") or {}).get("art") or "beide"
            gk = ki.haus_kw(t.weekday(), t.hour) if ki is not None else None
            grund = gk if gk is not None else grund_fest
            ueb = pv[i] - grund
            r = {"t": t.isoformat(), "h": t.hour, "pv": round(pv[i], 2), "preis": round(preis[i], 1), "geschaetzt": geschaetzt[i], "haus": round(grund, 2), "aussen": round(aussen[i], 1), "q": round(q_h[i], 2),
                 "akku": 0.0, "auto": 0.0, "wp": 0.0, "wp_netz": 0.0, "miner": 0.0, "einsp": 0.0, "bezug": 0.0}
            cop = self.cop(aussen[i])[0] if wp_da else 0.0
            platz = kap - soc_th + q_h[i]
            reihe: list[str] = []
            for rid in rang:
                if rid in ("miner", "waermepumpe") and wp_da:
                    if "miner" in reihe or "waermepumpe" in reihe:
                        continue
                    if str(c.cfg("strat_modus") or "auto") in ("auto", "schwelle") or "waermepumpe" not in rang or "miner" not in rang:
                        wp_zuerst = art in ("wp", "beide")
                    else:
                        wp_zuerst = rang.index("waermepumpe") < rang.index("miner")
                    reihe += ["waermepumpe", "miner"] if wp_zuerst else ["miner", "waermepumpe"]
                else:
                    reihe.append(rid)
            if "miner" not in reihe:
                reihe.append("miner")
            for rid in reihe:
                if ueb <= 0.01:
                    break
                if rid == "speicher" and akku is not None:
                    x = min(ueb, akku_max, akku_kap - akku)
                    akku += x * 0.95
                    r["akku"] += x
                    ueb -= x
                elif rid in auto_ids:
                    au = next(a for a in autos if a["id"] == rid)
                    if t < au["bis"] and au["rest"] > 0:
                        x = min(ueb, au["kw"], au["rest"] / 0.9)
                        if x >= 1.4:  # Mindestladestrom 6 A einphasig
                            au["rest"] -= x * 0.9
                            r["auto"] += x
                            ueb -= x
                elif rid == "waermepumpe" and wp_da and cop > 0 and aussen[i] >= self.cfg("wp_grenze_aussen", -20):
                    grenze = wp_max if art != "beide" else max(wp_min, min(wp_max, _f((tag.get("opt") or {}).get("wp_kw"), wp_max)))
                    x = min(ueb, grenze, max(0.0, platz) / cop)
                    if x >= wp_min * 0.9:
                        r["wp"] += x
                        platz -= x * cop
                        ueb -= x
                elif rid == "miner" and miner_kw > 0:
                    x = min(ueb, miner_kw, max(0.0, platz) / max(0.3, a_m))
                    if x >= miner_kw * 0.3:
                        r["miner"] += x
                        platz -= x * a_m
                        ueb -= x
            if ueb > 0:
                r["einsp"] = ueb
            else:
                fehlt = -ueb
                if akku is not None and akku > akku_min:
                    x = min(fehlt, akku_max, (akku - akku_min) * 0.95)
                    akku -= x / 0.95
                    r["akku"] -= x
                    fehlt -= x
                r["bezug"] = fehlt
            # Auto muss bis zur Abfahrt voll: im letzten möglichen günstigen Fenster aus dem Netz
            for au in autos:
                std_bis = (au["bis"] - t).total_seconds() / 3600
                if 0 < std_bis <= au["rest"] / max(0.5, au["kw"] * 0.9) + 0.01 and au["rest"] > 0:
                    x = min(au["kw"], au["rest"] / 0.9)
                    au["rest"] -= x * 0.9
                    r["auto"] += x
                    r["bezug"] += x
            soc_th += r["wp"] * cop + r["miner"] * a_m - q_h[i]
            r["fehlt_th"] = round(max(0.0, -soc_th), 2)
            soc_th = max(0.0, min(kap, soc_th))
            r["puffer"] = round(soc_th / kap * 100)
            r["akku_soc"] = round(akku / akku_kap * 100) if akku is not None and akku_kap else None
            r["cop"] = round(cop, 2)
            rows.append(r)
        # Rest-Wärme: in den günstigsten Stunden davor mit der Wärmepumpe (Netz) vorladen
        if wp_da:
            for j, r in enumerate(rows):
                fehlt = r["fehlt_th"]
                if fehlt <= 0:
                    continue
                kand = sorted(range(max(0, j - 23), j + 1), key=lambda k: rows[k]["preis"])
                for k in kand:
                    if fehlt <= 0:
                        break
                    frei = wp_max - rows[k]["wp"] - rows[k]["wp_netz"]
                    if frei < wp_min * 0.5 or rows[k]["cop"] <= 0:
                        continue
                    x = min(frei, fehlt / rows[k]["cop"])
                    rows[k]["wp_netz"] += x
                    rows[k]["bezug"] += x
                    fehlt -= x * rows[k]["cop"]
                r["fehlt_th"] = round(max(0.0, fehlt), 2)
            # Pufferverlauf neu rechnen
            soc_th = max(0.0, min(kap, (p_ist - t_min) / max(1.0, t_max - t_min) * kap)) if p_ist is not None else kap / 2
            for r in rows:
                soc_th = max(0.0, min(kap, soc_th + (r["wp"] + r["wp_netz"]) * r["cop"] + r["miner"] * a_m - r["q"]))
                r["puffer"] = round(soc_th / kap * 100)
        for r in rows:
            for k in ("akku", "auto", "wp", "wp_netz", "miner", "einsp", "bezug"):
                r[k] = round(r[k], 2)
        summe = {k: round(sum(r[k] for r in rows[:24]), 1) for k in ("pv", "akku", "auto", "wp", "wp_netz", "miner", "einsp", "bezug", "q", "fehlt_th")}
        summe["bezug_eur"] = round(sum(r["bezug"] * r["preis"] for r in rows[:24]) / 100, 2)
        summe["einsp_eur"] = round(summe["einsp"] * pr["f"] / 100, 2)
        summe["mining_eur"] = round(summe["miner"] * pr["m"] / 100, 2)
        self.p48 = rows
        self.p48_at = time.monotonic()
        return {"stunden": rows, "summe24": summe, "kap_kwh": round(kap, 1), "dyn": bool(dyn), "geschaetzt": any(geschaetzt), "haus_gelernt": round(ki.haus_bereit(), 2) if ki is not None else 0, "_": _dt.now().isoformat()}

    def _p48_anzeige(self) -> dict[str, Any]:
        try:
            return self.plan48()
        except Exception as err:  # noqa: BLE001
            _LOGGER.warning("Strategie: 48-h-Plan fehlgeschlagen", exc_info=True)
            return {"fehlt": f"Rechenfehler: {err}"}

    def p48_netz_jetzt(self) -> bool:
        """Sagt der 48-h-Plan für diese Stunde Netz-Laden der Wärmepumpe voraus?"""
        from homeassistant.util import dt as dt_util

        if not self.p48:
            return False
        h = dt_util.now().replace(minute=0, second=0, microsecond=0).isoformat()
        r = next((x for x in self.p48 if x["t"] == h), None)
        return bool(r and r["wp_netz"] >= self.cfg("wp_el_min_kw", 0.6) * 0.5)

    # ---------------------------------------------------------- Anzeige
    def live(self) -> dict[str, Any]:
        if not self.aktiv():
            return {}
        return {"vorrang": self.vorrang, "grund": self.grund, "reserve_w": round(self.reserve), "cop": self.cop_live, "ueber": self.ueber, "netz": self.netz_jetzt,
                "th_w": round(self.th_live) if self.th_live is not None else None, "laeuft": self.laeuft(), "soll": self.soll_lauf}

    def anzeige(self) -> dict[str, Any]:
        if self._plan_at < 0 or not self.plan:
            try:
                self.planen()
                self._plan_at = time.monotonic()
            except Exception:  # noqa: BLE001
                _LOGGER.warning("Strategie: Planung fehlgeschlagen", exc_info=True)
        c = self.c
        sensoren = {r: bool(c.ent(r)) for r in ("wp_leistung", "wp_waerme", "wp_durchfluss", "wp_vorlauf", "wp_ruecklauf", "wp_betrieb", "wp_strom_kwh", "wp_waerme_kwh", "aussentemp", "wp_sg1", "wp_freigabe")}
        jetzt_cop = None
        a = c.aussen()
        if a is not None:
            jetzt_cop = round(self.cop(a)[0], 2)
        return {
            "aktiv": self.aktiv(), "steuert": bool(c.cfg("strat_aktiv")),
            "plan": self.plan, "kurve": self.kurve, "empf_kwh": self.empf_kwh,
            "live": self.live(), "cop_kurve": self.cop_kurve(), "cop_modell_jetzt": jetzt_cop, "aussen": a,
            "jaz": {"7": self.jaz_gemessen(7), "30": self.jaz_gemessen(30), "365": self.jaz_gemessen(365)},
            "sensoren": sensoren, "preise": self._preise(),
            "miner_kw": round(c.profil_max() * len(c.miners()) / 1000, 2),
            "netz": {"an": bool(c.cfg("strat_netz_billig")), "dyn": bool(c.dyn_tarif() and c.preise), "stunden": [k.strftime("%H") for k in self.netz_stunden], "tage": [k.strftime("%d.%m.") for k in self.netz_stunden], "ct": self.netz_ct},
            "ueber": {"an": bool(c.cfg("wp_ueberladen")), "aktiv": self.ueber, "max": self.cfg("wp_ueberladen_max", 60), "soll": bool(c.ent("wp_soll"))},
            "ww": {"an": bool(c.cfg("wp_ww_beste")), "rolle": bool(c.ent("wp_ww_laden")), "legio_rolle": bool(c.ent("wp_legionellen")), "legio_tag": int(self.cfg("wp_legio_tag", 7)), "stunde": self.ww_status.get("stunde", self.beste_ww_stunde()), "ww": self.ww_status.get("ww"), "legio": self.ww_status.get("legio")},
            "takt": self.takt(),
            "gesundheit": self.gesundheit(),
            "berater": self.berater(),
            "vorsorge": {"an": bool(c.cfg("kv_aktiv")), "aktiv": self.vs, "grenze": self.cfg("kv_grenze", -5), "ziel": self.cfg("kv_ziel", 60)},
            "rueckblick": self.rueckblick(30),
            "monate": self.monate(),
            "p48": self._p48_anzeige(),
            "ki": c.ki.anzeige() if getattr(c, "ki", None) is not None else {},
            "hashmarkt": c.hashmarkt.anzeige() if getattr(c, "hashmarkt", None) is not None else {},
            "saison": c.saison.anzeige() if getattr(c, "saison", None) is not None else {},
            "autos": self.autos(),
            "em": {"aktiv": bool(c.cfg("em_aktiv")), "rang": c.em.cfg()["rang"] if getattr(c, "em", None) else []},
        }

    def takt(self) -> dict[str, Any]:
        from homeassistant.util import dt as dt_util

        t = self.tage.get(dt_util.now().date().isoformat(), {})
        jetzt = time.monotonic()
        starts = int(t.get("starts", 0))
        return {"heute": starts, "kurz": int(t.get("kurz", 0)), "lauf_min": round(t.get("lauf_min", 0.0) / starts) if starts else None,
                "stunde": len([x for x in self._starts if jetzt - x < 3600]), "max": self.cfg("wp_takt_max", 3)}


def c_date(iso: str) -> Any:
    from datetime import date

    return date.fromisoformat(iso)
