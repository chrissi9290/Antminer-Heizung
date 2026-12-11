"""Sparen mit Lernen: Raum-Wärmemodell, Sonnengewinn, Wetter-Vorsteuerung, Zeitplan-Vorschläge,
Warmwasser nach Gewohnheit, Geräte zur besten Zeit, Energiekosten-Prognose.

1 Raum-Wärmemodell: je Raum dT/dt = −k·(Tinnen − Taußen) + g·Heizen + s·Sonne (rekursive kleinste Quadrate).
  → Vorheizen auf die Minute (mit Wetterprognose), wie tief eine Absenkung überhaupt fällt.
2 Sonnengewinn: s je Raum. Kommt Sonne, heizen Sonnenräume vormittags weniger.
3 Wetter-Vorsteuerung: Heizkurve folgt der Prognose der nächsten Stunden (träges Haus).
4 Zeitpläne vorschlagen: gelernte Nutzung (Bewegung) je Raum/Wochentag/Stunde → Komfortzeiten.
5 Warmwasser nach Gewohnheit: gelernte Zapfzeiten → Laden kurz vorher, Zirkulation nur dann.
8 Geräte zur besten Zeit: Startzeit mit Sonne/billigem Strom, auf Wunsch Stromfreigabe per Steckdose.
12 Energiekosten-Prognose: Monat/Abrechnungsjahr hochgerechnet, gegen Abschläge, Vorjahr wetterbereinigt.
"""

from __future__ import annotations

import logging
import math
import re
import time
from datetime import date, datetime, timedelta
from typing import Any

import voluptuous as vol

_LOGGER = logging.getLogger(__name__)


def _ere():  # Ereignis-Zeitleiste; in Tests ohne Paket ein stiller Ersatz
    try:
        from . import ereignisse

        return ereignisse
    except ImportError:
        try:
            import ereignisse  # type: ignore[no-redef]

            return ereignisse
        except ImportError:
            import types as _t

            return _t.SimpleNamespace(merken=lambda *a, **k: None, ausgeloest=lambda *a, **k: None, daten=lambda: {}, laden=lambda d: None)
EID = re.compile(r"^[a-z_]+\.[a-z0-9_]+$")
UHR = re.compile(r"^([01]?\d|2[0-3]):([0-5]\d)$")
TYPJAHR = (0.9, 1.6, 4.9, 9.0, 13.1, 16.4, 18.3, 17.9, 14.0, 9.5, 5.0, 1.9)
TAGE = ("Mo", "Di", "Mi", "Do", "Fr", "Sa", "So")


def _f(v: Any, d: float | None = 0.0) -> float | None:
    try:
        x = float(v)
        return x if math.isfinite(x) else d
    except (TypeError, ValueError):
        return d


def _de(x: float, n: int = 1) -> str:
    return f"{x:.{n}f}".replace(".", ",")


def _eids(v: Any, n: int = 20) -> list[str]:
    out: list[str] = []
    for x in v if isinstance(v, (list, tuple)) else []:
        s = str(x or "").strip().lower()
        if EID.match(s) and s not in out:
            out.append(s)
    return out[:n]


def sparen_pruefen(val: Any) -> dict[str, Any]:
    if not isinstance(val, dict):
        raise vol.Invalid("sparen muss ein Objekt sein")
    geraete = []
    for g in (val.get("geraete") or [])[:12]:
        if not isinstance(g, dict) or not str(g.get("name") or "").strip():
            continue
        gid = re.sub(r"[^a-z0-9_]", "", str(g.get("id") or g.get("name")).lower().replace(" ", "_"))[:24] or f"g{len(geraete)}"
        while any(x["id"] == gid for x in geraete):
            gid += "_2"
        geraete.append({
            "id": gid, "name": str(g["name"]).strip()[:30], "icon": str(g.get("icon") or "🧺")[:4],
            "steckdose": (_eids([g.get("steckdose")], 1) or [""])[0], "leistung": (_eids([g.get("leistung")], 1) or [""])[0],
            "kwh": max(0.05, min(20.0, _f(g.get("kwh"), 1.0))), "dauer_h": max(0.25, min(12.0, _f(g.get("dauer_h"), 2.0))),
            "bis": str(g.get("bis")) if UHR.match(str(g.get("bis") or "")) else "18:00",
            "auto": bool(g.get("auto", False)),
            # 7.2: Start abfangen (Gerät wird eingeschaltet → Steckdose aus → zur besten Zeit wieder an) und „fertig“ immer melden
            "abfangen": bool(g.get("abfangen", False)),
            "fertig_push": bool(g.get("fertig_push", True)),
            "an_w": max(3.0, min(500.0, _f(g.get("an_w"), 20.0))),
        })
    nutzung = {}
    for rid, ids in (val.get("nutzung") or {}).items() if isinstance(val.get("nutzung"), dict) else []:
        e = _eids(ids, 6)
        if e:
            nutzung[str(rid)[:40]] = e
    return {
        "modell": bool(val.get("modell", True)),
        "sonne": bool(val.get("sonne", True)),
        "sonne_minus": max(0.2, min(2.0, _f(val.get("sonne_minus"), 0.5))),
        "vs_aktiv": bool(val.get("vs_aktiv", False)),
        "vs_faktor": max(0.05, min(2.0, _f(val.get("vs_faktor"), 0.3))),
        "vs_max": max(0.5, min(5.0, _f(val.get("vs_max"), 2.0))),
        "vs_stunden": max(0.0, min(24.0, _f(val.get("vs_stunden"), 0.0))),  # 0 = aus dem Raummodell
        "nutzung": nutzung,
        "ww_lernen": bool(val.get("ww_lernen", True)),
        "ww_laden_auto": bool(val.get("ww_laden_auto", False)),
        "ww_min": max(35.0, min(65.0, _f(val.get("ww_min"), 45.0))),
        "ww_vorlauf_min": max(15, min(180, int(_f(val.get("ww_vorlauf_min"), 60)))),
        "ww_zirk": (_eids([val.get("ww_zirk")], 1) or [""])[0],
        "ww_zirk_auto": bool(val.get("ww_zirk_auto", False)),
        "geraete": geraete,
        "abschlag_strom": max(0.0, _f(val.get("abschlag_strom"), 0.0)),
        "abschlag_heiz": max(0.0, _f(val.get("abschlag_heiz"), 0.0)),
        "grund_strom": max(0.0, _f(val.get("grund_strom"), 0.0)),
        "grund_heiz": max(0.0, _f(val.get("grund_heiz"), 0.0)),
        "abrechnung_monat": max(1, min(12, int(_f(val.get("abrechnung_monat"), 1)))),
        "wp_eigener_zaehler": bool(val.get("wp_eigener_zaehler", False)),
        "kosten_push": bool(val.get("kosten_push", True)),
    }


class Sparen:
    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.modell: dict[str, dict[str, Any]] = {}  # rid → {P, th, n}
        self._prev: dict[str, tuple[float, float, float, float, float]] = {}  # rid → (t, Tin, Tout, h, sonne)
        self.nutzung: dict[str, dict[str, list[float]]] = {}  # rid → "wd:h" → [aktiv_min, gesamt_min]
        self.ww: dict[str, Any] = {"zapf": {}, "n": 0}
        self._ww_hist: list[tuple[float, float]] = []
        self._ww_getriggert: dict[str, str] = {}
        self.jobs: dict[str, dict[str, Any]] = {}
        self.laeufe: dict[str, dict[str, Any]] = {}  # Geräte, die ohne Planung laufen (für „fertig“)
        self._abbruch: dict[str, float] = {}
        self.ersparnis: list[dict[str, Any]] = []
        self._kosten_monat = ""
        self._at = -1e9
        self._at5 = -1e9
        self.vs_offset = 0.0
        self.vs_info = ""

    # ------------------------------------------------------------ Speicher
    def laden(self, d: dict[str, Any] | None) -> None:
        d = d or {}
        self.modell = {k: dict(v) for k, v in (d.get("modell") or {}).items() if isinstance(v, dict)}
        self.nutzung = {k: dict(v) for k, v in (d.get("nutzung") or {}).items() if isinstance(v, dict)}
        self.ww = dict(d.get("ww") or {"zapf": {}, "n": 0})
        self.jobs = {k: dict(v) for k, v in (d.get("jobs") or {}).items() if isinstance(v, dict)}
        self.ersparnis = list(d.get("ersparnis") or [])[-200:]
        self._kosten_monat = str(d.get("kosten_monat") or "")
        self.vs_offset = float(d.get("vs_offset") or 0.0)

    def daten(self) -> dict[str, Any]:
        return {"modell": self.modell, "nutzung": self.nutzung, "ww": self.ww, "jobs": self.jobs, "ersparnis": self.ersparnis[-200:],
                "kosten_monat": self._kosten_monat, "vs_offset": self.vs_offset}

    def zuruecksetzen(self) -> None:
        self.modell, self.nutzung, self.ww = {}, {}, {"zapf": {}, "n": 0}

    def cfg(self) -> dict[str, Any]:
        try:
            return sparen_pruefen(self.c._settings().get("sparen") or {})
        except vol.Invalid:
            return sparen_pruefen({})

    def _raeume(self) -> list[dict[str, Any]]:
        try:
            return self.c.raeume.cfg()["liste"]
        except Exception:  # noqa: BLE001
            return []

    def _st(self, eid: str) -> Any:
        return self.c.hass.states.get(eid) if eid else None

    def _jetzt(self) -> datetime:
        from homeassistant.util import dt as dt_util

        return dt_util.now()

    # ------------------------------------------------------------ Wetter (stündlich)
    def _wetter_stunden(self) -> list[tuple[datetime, float | None, float | None]]:
        """(lokale Stunde ohne Zeitzone, Außentemperatur, Globalstrahlung W/m²)."""
        w = getattr(self.c, "wetter", None)
        d = (w.daten if w is not None else {}) or {}
        h = d.get("hourly") or {}
        out = []
        for i, t in enumerate(h.get("time") or []):
            try:
                ts = datetime.fromisoformat(str(t))
            except ValueError:
                continue
            ta = (h.get("temperature_2m") or [None] * (i + 1))[i]
            sw = (h.get("shortwave_radiation") or [None] * (i + 1))[i]
            out.append((ts.replace(tzinfo=None), _f(ta, None), _f(sw, None)))
        return out

    def _sonne_jetzt(self) -> float:
        n = self._jetzt().replace(tzinfo=None, minute=0, second=0, microsecond=0)
        for t, _ta, sw in self._wetter_stunden():
            if t == n and sw is not None:
                return sw
        return 0.0

    def _prognose(self, stunden: float) -> tuple[float | None, float | None]:
        """Mittlere Außentemperatur und Strahlung der nächsten Stunden."""
        n = self._jetzt().replace(tzinfo=None)
        bis = n + timedelta(hours=stunden)
        w = [(ta, sw) for t, ta, sw in self._wetter_stunden() if n - timedelta(hours=1) < t <= bis]
        ta = [x for x, _ in w if x is not None]
        sw = [y for _, y in w if y is not None]
        return (sum(ta) / len(ta) if ta else None, sum(sw) / len(sw) if sw else None)

    # ------------------------------------------------------------ 1+2 Raum-Wärmemodell
    @staticmethod
    def _rls(m: dict[str, Any], x: list[float], y: float, lam: float = 0.9995) -> None:
        P = m.get("P") or [[100.0 if i == j else 0.0 for j in range(3)] for i in range(3)]
        th = m.get("th") or [0.05, 1.0, 0.5]
        Px = [sum(P[i][j] * x[j] for j in range(3)) for i in range(3)]
        den = lam + sum(x[i] * Px[i] for i in range(3))
        K = [p / den for p in Px]
        e = y - sum(th[i] * x[i] for i in range(3))
        th = [th[i] + K[i] * e for i in range(3)]
        P = [[(P[i][j] - K[i] * Px[j]) / lam for j in range(3)] for i in range(3)]
        th[0] = max(0.003, min(0.6, th[0]))
        th[1] = max(0.0, min(8.0, th[1]))
        th[2] = max(0.0, min(5.0, th[2]))
        m["P"], m["th"], m["n"] = P, th, int(m.get("n", 0)) + 1
        m["fehler"] = round(0.98 * float(m.get("fehler") or abs(e)) + 0.02 * abs(e), 4)

    def _modell_lernen(self, jetzt: float) -> None:
        a = self.c.aussen()
        if a is None:
            return
        sonne = self._sonne_jetzt()
        ho = getattr(self.c, "heizopt", None)
        for r in self._raeume():
            ist = self.c.raeume.lern_ist(r)
            if ist is None:
                continue
            h = None
            if ho is not None:
                v = ho.ventil(r)
                h = v / 100 if v is not None else None
            if h is None:
                continue
            fenster = self.c.raeume.fenster_offen(r)
            p = self._prev.get(r["id"])
            self._prev[r["id"]] = (jetzt, ist, a, h, sonne)
            if p is None or fenster:
                continue
            dt_h = (jetzt - p[0]) / 3600
            if not (0.05 <= dt_h <= 0.3):
                continue
            y = (ist - p[1]) / dt_h
            if abs(y) > 6:
                continue
            x = [-(p[1] - p[2]), p[3], p[4] / 1000]
            self._rls(self.modell.setdefault(r["id"], {}), x, y)

    def modell_von(self, rid: str) -> dict[str, float] | None:
        m = self.modell.get(rid)
        if not m or m.get("n", 0) < 200 or not self.cfg()["modell"]:
            return None
        k, g, s = m["th"]
        return {"k": k, "g": g, "s": s, "tau_h": 1 / k if k > 0 else None, "n": m["n"], "fehler": m.get("fehler")}

    def vorheiz_h(self, r: dict[str, Any], ist: float, ziel: float, um: datetime) -> float | None:
        """Wie viele Stunden vor „um“ muss geheizt werden? Simuliert mit Prognose. None = kein Modell."""
        m = self.modell_von(r["id"])
        if not m or m["g"] <= 0.05:
            return None
        wetter = {t: (ta, sw) for t, ta, sw in self._wetter_stunden()}
        a0 = self.c.aussen() or 0.0
        T, schritt = ist, 0.1
        stunden = 0.0
        start = um.replace(tzinfo=None) - timedelta(hours=6)
        # rückwärts schwierig → vorwärts ab „jetzt“ simulieren, bis Ziel erreicht
        t = self._jetzt().replace(tzinfo=None)
        while T < ziel - 0.1 and stunden < 8:
            ta, sw = wetter.get(t.replace(minute=0, second=0, microsecond=0), (a0, 0.0))
            ta = a0 if ta is None else ta
            sw = 0.0 if sw is None else sw
            T += (-m["k"] * (T - ta) + m["g"] * 1.0 + m["s"] * sw / 1000) * schritt
            stunden += schritt
            t += timedelta(hours=schritt)
        del start
        return stunden if T >= ziel - 0.1 else 8.0

    def absenkung(self, r: dict[str, Any], stunden: float = 8.0) -> float | None:
        """Wie weit kühlt der Raum ohne Heizen in „stunden“ ab (ab jetziger Temperatur, mittlere Nachttemperatur)?"""
        m = self.modell_von(r["id"])
        ist = self.c.raeume.lern_ist(r)
        if not m or ist is None:
            return None
        ta, _ = self._prognose(12)
        ta = self.c.aussen() if ta is None else ta
        if ta is None:
            return None
        k = m["k"]
        return ta + (ist - ta) * math.exp(-k * stunden)

    def sonne_minus(self, r: dict[str, Any], jetzt: datetime) -> tuple[float, str]:
        """2: Sonnenraum und es kommt Sonne → vormittags etwas weniger heizen."""
        cfg = self.cfg()
        if not cfg["sonne"] or not (6 <= jetzt.hour < 12):
            return 0.0, ""
        m = self.modell_von(r["id"])
        if not m:
            return 0.0, ""
        _ta, sw = self._prognose(5)
        if sw is None or sw < 250:
            return 0.0, ""
        gewinn = m["s"] * sw / 1000  # K/h durch Sonne
        if gewinn < 0.3:
            return 0.0, ""
        return cfg["sonne_minus"], f"Sonne kommt (+{_de(gewinn)} K/h)"

    # ------------------------------------------------------------ 3 Wetter-Vorsteuerung
    def _vs_stunden(self) -> float:
        cfg = self.cfg()
        if cfg["vs_stunden"]:
            return cfg["vs_stunden"]
        taus = [m["tau_h"] for r in self._raeume() if (m := self.modell_von(r["id"])) and m.get("tau_h")]
        tau = sorted(taus)[len(taus) // 2] if taus else 20.0
        return max(3.0, min(12.0, tau * 0.25))

    def vorsteuerung(self) -> tuple[float, str]:
        cfg = self.cfg()
        a = self.c.aussen()
        if not cfg["vs_aktiv"] or a is None:
            return 0.0, ""
        h = self._vs_stunden()
        ta, _ = self._prognose(h)
        if ta is None:
            return 0.0, "keine Wetterprognose"
        diff = ta - a
        off = max(-cfg["vs_max"], min(cfg["vs_max"], -cfg["vs_faktor"] * diff))
        off = round(off * 2) / 2
        txt = f"in den nächsten {h:.0f} h Ø {_de(ta)} °C statt jetzt {_de(a)} °C"
        return off, txt

    def _vs_anwenden(self) -> None:
        cfg = self.cfg()
        ho = getattr(self.c, "heizopt", None)
        if ho is None:
            return
        off, txt = self.vorsteuerung() if cfg["vs_aktiv"] else (0.0, "")
        self.vs_info = txt
        if off == self.vs_offset:
            return
        if ho.vl_schreiben(offset=off):
            self.vs_offset = off
            ho._hinweis("vorsteuerung", f"Wetter-Vorsteuerung: Heizkurve {off:+.1f}".replace(".", ",") + (f" ({txt})" if txt else ""))

    # ------------------------------------------------------------ 4 Nutzung lernen → Zeitpläne
    def _nutzungs_sensoren(self, r: dict[str, Any]) -> list[str]:
        cfg = self.cfg()
        if r["id"] in cfg["nutzung"]:
            return cfg["nutzung"][r["id"]]
        z = getattr(self.c, "zentrale", None)
        if z is None:
            return []
        out = []
        try:
            for zr in z.raeume():
                if zr["name"].strip().lower() == r["name"].strip().lower():
                    out += [e["id"] for e in zr["entities"] if e["dom"] == "binary_sensor" and e.get("klasse") in ("motion", "occupancy", "presence")]
                    out += list((zr.get("bewegung") or {}).get("sensoren") or [])
        except Exception:  # noqa: BLE001
            return []
        return sorted(set(out))

    def _nutzung_lernen(self, n: datetime, dt_min: float) -> None:
        key = f"{n.weekday()}:{n.hour}"
        jetzt = time.time()
        for r in self._raeume():
            sens = self._nutzungs_sensoren(r)
            if not sens:
                continue
            aktiv = False
            for s in sens:
                st = self._st(s)
                if st is None:
                    continue
                if st.state == "on":
                    aktiv = True
                else:
                    try:
                        if jetzt - st.last_changed.timestamp() < 600:
                            aktiv = True
                    except Exception:  # noqa: BLE001
                        pass
            z = self.nutzung.setdefault(r["id"], {}).setdefault(key, [0.0, 0.0])
            z[0] += dt_min if aktiv else 0.0
            z[1] += dt_min
            if z[1] > 600:  # gleitend: alte Wochen verblassen
                z[0] *= 0.5
                z[1] *= 0.5

    def zeitplan_vorschlag(self, r: dict[str, Any]) -> dict[str, Any] | None:
        nz = self.nutzung.get(r["id"]) or {}
        gesamt = sum(v[1] for v in nz.values())
        if gesamt < 14 * 24 * 60 * 0.9:
            return {"ok": False, "tage": round(gesamt / 1440, 1)}
        temp = max([p["temp"] for p in r.get("plan") or []] or [21.0])
        fenster: dict[int, list[tuple[int, int]]] = {}
        for wd in range(7):
            stunden = [h for h in range(24) if (v := nz.get(f"{wd}:{h}")) and v[1] >= 30 and v[0] / v[1] >= 0.2]
            bloecke: list[list[int]] = []
            for h in stunden:
                if bloecke and h - bloecke[-1][1] <= 2:
                    bloecke[-1][1] = h
                else:
                    bloecke.append([h, h])
            fenster[wd] = [(a, b + 1) for a, b in bloecke]
        gruppen: dict[tuple, list[int]] = {}
        for wd, f in fenster.items():
            if f:
                gruppen.setdefault(tuple(f), []).append(wd)
        plan = []
        for f, tage in gruppen.items():
            for a, b in f:
                plan.append({"tage": tage, "von": f"{max(0, a - 1) if a > 0 else 0:02d}:30" if a > 0 else "00:00", "bis": f"{min(b, 24):02d}:00" if b < 24 else "23:59", "temp": temp})
        def stunden_woche(pl: list[dict[str, Any]]) -> float:
            s = 0.0
            for p in pl:
                a = int(p["von"][:2]) + int(p["von"][3:]) / 60
                b = int(p["bis"][:2]) + int(p["bis"][3:]) / 60
                s += ((b - a) if b > a else (24 - a + b)) * len(p["tage"])
            return s
        alt_h, neu_h = stunden_woche(r.get("plan") or []), stunden_woche(plan)
        text = []
        for f, tage in gruppen.items():
            text.append(f"{_tage_txt(tage)}: " + ", ".join(f"{a:02d}–{b:02d} Uhr" for a, b in f))
        eur = None
        try:
            sb = self.c.heizopt.steckbrief()
            if sb.get("ok"):
                anteil = 1 / max(1, len(self._raeume()))
                eur = round(sb["eigen"]["eur_jahr"] * anteil * 0.06 * max(0.0, temp - float(r.get("eco") or 18)) * (alt_h - neu_h) / 168)
        except Exception:  # noqa: BLE001
            pass
        return {"ok": True, "plan": plan, "alt_h": round(alt_h), "neu_h": round(neu_h), "text": text, "eur_jahr": eur, "temp": temp}

    # ------------------------------------------------------------ 5 Warmwasser nach Gewohnheit
    def _ww_lernen(self, n: datetime) -> None:
        cfg = self.cfg()
        if not cfg["ww_lernen"] or not self.c.ent("ww_temp"):
            return
        t = self.c.f("ww_temp")
        if t is None:
            return
        jetzt = time.time()
        self._ww_hist = [x for x in self._ww_hist if jetzt - x[0] <= 900] + [(jetzt, t)]
        hoch = max(x[1] for x in self._ww_hist)
        if hoch - t >= 1.5 and jetzt - float(self.ww.get("letzt") or 0) > 1200:
            self.ww["letzt"] = jetzt
            key = f"{n.weekday()}:{n.hour}"
            z = self.ww.setdefault("zapf", {})
            z[key] = round(float(z.get(key, 0.0)) * 0.9 + 1.0, 3)
            self.ww["n"] = int(self.ww.get("n", 0)) + 1
            self._ww_hist = [(jetzt, t)]
        # Tageszähler für die Normierung (jede Stunde einmal leicht verblassen)
        if n.minute == 0 and self.ww.get("_h") != n.hour:
            self.ww["_h"] = n.hour
            key = f"{n.weekday()}:{n.hour}"
            z = self.ww.setdefault("zapf", {})
            if key in z:
                z[key] = round(z[key] * 0.97, 3)

    def ww_profil(self) -> list[list[float]]:
        z = self.ww.get("zapf") or {}
        return [[round(float(z.get(f"{wd}:{h}", 0.0)), 2) for h in range(24)] for wd in range(7)]

    def ww_fenster(self, wd: int) -> list[tuple[int, int]]:
        prof = self.ww_profil()[wd]
        mx = max(prof) if prof else 0
        if mx < 0.8:
            return []
        stunden = [h for h, v in enumerate(prof) if v >= max(0.6, mx * 0.35)]
        bl: list[list[int]] = []
        for h in stunden:
            if bl and h - bl[-1][1] <= 1:
                bl[-1][1] = h
            else:
                bl.append([h, h])
        return [(a, b + 1) for a, b in bl]

    async def _ww_steuern(self, n: datetime) -> None:
        cfg = self.cfg()
        if int(self.ww.get("n", 0)) < 20:
            return
        kal = getattr(self.c, "kalender", None)
        if kal is not None and kal.ww_pausiert():
            return  # Urlaub laut Kalender: kein Warmwasser vorladen
        fenster = self.ww_fenster(n.weekday())
        h = n.hour + n.minute / 60
        # Laden kurz vor dem nächsten Zapf-Fenster
        if cfg["ww_laden_auto"] and self.c.ent("wp_ww_laden") and self.c.ent("ww_temp"):
            t = self.c.f("ww_temp")
            for a, _b in fenster:
                start = a - cfg["ww_vorlauf_min"] / 60
                key = f"{n.date().isoformat()}:{a}"
                if start <= h < a and t is not None and t < cfg["ww_min"] and self._ww_getriggert.get("k") != key:
                    self._ww_getriggert["k"] = key
                    rolle = self.c.ent("wp_ww_laden")
                    dom = rolle.split(".")[0]
                    dienst = {"button": "press", "input_button": "press", "script": "turn_on"}.get(dom, "turn_on")
                    await self.c.dienst(dom, dienst, {"entity_id": rolle}, blocking=False)
                    self.c.heizopt._hinweis("ww", f"Warmwasser geladen für {a:02d} Uhr (gelernte Duschzeit, {_de(t)} °C)")
        # Zirkulation nur in Zapf-Fenstern (±15 min)
        if cfg["ww_zirk_auto"] and cfg["ww_zirk"]:
            soll = any(a - 0.25 <= h < b + 0.25 for a, b in fenster)
            st = self._st(cfg["ww_zirk"])
            if st is not None and (st.state == "on") != soll:
                dom = cfg["ww_zirk"].split(".")[0]
                await self.c.dienst(dom, "turn_on" if soll else "turn_off", {"entity_id": cfg["ww_zirk"]}, blocking=False)

    def ww_anzeige(self) -> dict[str, Any]:
        n = self._jetzt()
        return {"profil": self.ww_profil(), "n": int(self.ww.get("n", 0)), "heute": [f"{a:02d}–{b:02d}" for a, b in self.ww_fenster(n.weekday())],
                "woche": {TAGE[wd]: [f"{a:02d}–{b:02d}" for a, b in self.ww_fenster(wd)] for wd in range(7)},
                "kann_laden": bool(self.c.ent("wp_ww_laden")), "hat_fuehler": bool(self.c.ent("ww_temp"))}

    # ------------------------------------------------------------ 8 Geräte zur besten Zeit
    def _preis(self, t: datetime) -> float:
        p = self.c.preise or {}
        for k, v in p.items():
            if k <= t < k + timedelta(hours=1):
                return float(v)
        return float(self.c.cfg("strompreis") or 0.3)

    def _ueberschuss_w(self, t: datetime) -> float:
        prog = self.c.prognose.stunden() if getattr(self.c, "prognose", None) else {}
        pv = float(prog.get(int(t.timestamp()) // 3600 * 3600, 0.0))
        ki = getattr(self.c, "ki", None)
        haus = ki.haus_kw(t.weekday(), t.hour) if ki is not None else None
        haus_w = haus * 1000 if haus is not None else float(self.c.cfg("grundlast_w") or 400)
        return max(0.0, pv - haus_w)

    def kosten_ab(self, g: dict[str, Any], start: datetime) -> float:
        kw = g["kwh"] / g["dauer_h"]
        einsp = float(self.c.cfg("einspeiseverguetung") or 0.08)
        t, rest, eur = start, g["dauer_h"], 0.0
        while rest > 1e-6:
            dh = min(0.25, rest)
            ueb = self._ueberschuss_w(t) / 1000
            pv = min(kw, ueb)
            eur += ((kw - pv) * self._preis(t) + pv * einsp) * dh
            t += timedelta(hours=dh)
            rest -= dh
        return eur

    def beste_zeit(self, g: dict[str, Any], ab: datetime | None = None) -> dict[str, Any]:
        n = ab or self._jetzt()
        n = n.replace(second=0, microsecond=0)
        n += timedelta(minutes=(15 - n.minute % 15) % 15)
        bh, bm = int(g["bis"][:2]), int(g["bis"][3:])
        ende = n.replace(hour=bh, minute=bm)
        if ende - timedelta(hours=g["dauer_h"]) < n:
            ende += timedelta(days=1)
        letzter = ende - timedelta(hours=g["dauer_h"])
        jetzt_eur = self.kosten_ab(g, n)
        best_t, best_eur = n, jetzt_eur
        t = n
        while t <= letzter:
            e = self.kosten_ab(g, t)
            if e < best_eur - 0.005:
                best_t, best_eur = t, e
            t += timedelta(minutes=15)
        warum = "Sonne" if self._ueberschuss_w(best_t) > 300 else ("günstiger Strom" if self._preis(best_t) < self._preis(n) - 0.01 else "")
        return {"start": best_t.isoformat(), "start_txt": best_t.strftime("%H:%M") + (" (morgen)" if best_t.date() > n.date() else ""), "eur": round(best_eur, 2),
                "jetzt_eur": round(jetzt_eur, 2), "spart": round(max(0.0, jetzt_eur - best_eur), 2), "warum": warum, "fertig": (best_t + timedelta(hours=g["dauer_h"])).strftime("%H:%M")}

    async def bereit(self, gid: str) -> dict[str, Any]:
        g = next((x for x in self.cfg()["geraete"] if x["id"] == gid), None)
        if g is None:
            raise ValueError("Gerät unbekannt")
        b = self.beste_zeit(g)
        job = {"t": time.time(), "start": b["start"], "spart": b["spart"], "status": "wartet", "auto": bool(g["auto"] and g["steckdose"])}
        if job["auto"] and b["spart"] >= 0.01:
            await self.c.dienst(g["steckdose"].split(".")[0], "turn_off", {"entity_id": g["steckdose"]}, blocking=False)
        elif job["auto"]:
            job["status"] = "läuft"  # lohnt nicht zu warten → gleich los
            job["gestartet"] = time.time()
        self.jobs[gid] = job
        self.c.save()
        return {**b, "auto": job["auto"]}

    async def abbrechen(self, gid: str) -> None:
        self._abbruch[gid] = time.time()  # nach Abbruch 30 min nicht erneut abfangen
        job = self.jobs.pop(gid, None)
        g = next((x for x in self.cfg()["geraete"] if x["id"] == gid), None)
        if job and g and job.get("auto") and job.get("status") == "wartet":
            await self.c.dienst(g["steckdose"].split(".")[0], "turn_on", {"entity_id": g["steckdose"]}, blocking=False)
        self.c.save()

    async def _beobachten(self) -> None:
        """Geräte mit Leistungsmessung: Start erkennen (ggf. abfangen) und „fertig“ melden – auch ohne Planung."""
        jetzt = time.time()
        for g in self.cfg()["geraete"]:
            gid = g["id"]
            if not g["leistung"] or gid in self.jobs:
                self.laeufe.pop(gid, None)
                continue
            st = self._st(g["leistung"])
            w = _f(st.state, None) if st else None
            if w is None:
                continue
            lauf = self.laeufe.get(gid)
            if w > g["an_w"]:
                if lauf is None:
                    if g["abfangen"] and g["steckdose"] and jetzt - self._abbruch.get(gid, 0) > 1800 and await self._abfangen(g):
                        continue
                    lauf = self.laeufe[gid] = {"seit": jetzt, "t": jetzt, "kwh": 0.0, "still": None}
                lauf["still"] = None
            elif lauf is not None:
                lauf["still"] = lauf.get("still") or jetzt
            if lauf is None:
                continue
            lauf["kwh"] += max(0.0, w) * min(300.0, jetzt - lauf["t"]) / 3.6e6
            lauf["t"] = jetzt
            if lauf.get("still") and jetzt - lauf["still"] > 600:
                self.laeufe.pop(gid, None)
                dauer = (lauf["still"] - lauf["seit"]) / 3600
                if dauer >= 0.1:
                    ereignisse = _ere()

                    ereignisse.merken("haushalt", f"{g['name']} fertig ({_de(lauf['kwh'], 1)} kWh)", "Leistung 10 min unter der Schwelle", "geraet_fertig")
                if g["fertig_push"] and dauer >= 0.1 and self.c.notifier:
                    self.c.notifier._send(f"geraet_{gid}", f"✅ {g['name']} ist fertig", f"Lief {int(dauer)}:{int(dauer * 60 % 60):02d} h, ca. {_de(lauf['kwh'], 1)} kWh.", [], force=True)
        for gid in [k for k in self.laeufe if k not in {x["id"] for x in self.cfg()["geraete"]}]:
            self.laeufe.pop(gid, None)

    async def _abfangen(self, g: dict[str, Any]) -> bool:
        """Gerät wurde gerade gestartet: lohnt Warten (≥ 5 ct, ≥ 15 min später), Steckdose aus und zur besten Zeit an."""
        try:
            b = self.beste_zeit(g)
        except Exception:  # noqa: BLE001
            return False
        start = datetime.fromisoformat(b["start"])
        if b["spart"] < 0.05 or (start - self._jetzt()).total_seconds() < 900:
            return False
        await self.c.dienst(g["steckdose"].split(".")[0], "turn_off", {"entity_id": g["steckdose"]}, blocking=False)
        self.jobs[g["id"]] = {"t": time.time(), "start": b["start"], "spart": b["spart"], "status": "wartet", "auto": True, "abgefangen": True}
        ereignisse = _ere()

        ereignisse.merken("haushalt", f"{g['name']}: Start abgefangen, wartet bis {b['start_txt']}", b.get("warum") or "", "start_abfangen")
        if self.c.notifier:
            self.c.notifier._send(f"geraet_{g['id']}", f"⏸ {g['name']} wartet bis {b['start_txt']}",
                                  f"{b['warum'] or 'Günstiger'} – spart rund {_de(b['spart'], 2)} €, fertig ca. {b['fertig']}. Sofort starten: in der Hauszentrale „Abbrechen“.", [], force=True)
        self.c.save()
        return True

    async def _jobs(self) -> None:
        jetzt = self._jetzt()
        geraete = {x["id"]: x for x in self.cfg()["geraete"]}
        for gid, job in list(self.jobs.items()):
            g = geraete.get(gid)
            if g is None:
                self.jobs.pop(gid, None)
                continue
            if job["status"] == "wartet" and jetzt >= datetime.fromisoformat(job["start"]):
                job["status"] = "läuft"
                job["gestartet"] = time.time()
                if job.get("auto"):
                    await self.c.dienst(g["steckdose"].split(".")[0], "turn_on", {"entity_id": g["steckdose"]}, blocking=False)
                if self.c.notifier:
                    self.c.notifier._send(f"geraet_{gid}", f"{g['icon']} {g['name']} " + ("startet jetzt" if job.get("auto") else "– jetzt starten"),
                                          f"Günstigste Zeit erreicht – spart rund {_de(job['spart'], 2)} €.", [], force=True)
                self.ersparnis.append({"t": time.time(), "art": "geraet", "was": g["name"], "eur": job["spart"]})
                self.c.save()
            elif job["status"] == "läuft":
                fertig = False
                if g["leistung"]:
                    st = self._st(g["leistung"])
                    w = _f(st.state, None) if st else None
                    if w is not None:
                        if w > 20:
                            job["lief"] = True
                            job["still"] = None
                        elif job.get("lief"):
                            job["still"] = job.get("still") or time.time()
                            fertig = time.time() - job["still"] > 600
                if time.time() - job.get("gestartet", time.time()) > (g["dauer_h"] + 3) * 3600:
                    fertig = True
                if fertig:
                    if g["leistung"] and job.get("lief") and self.c.notifier:
                        self.c.notifier._send(f"geraet_{gid}", f"✅ {g['name']} ist fertig", "", [], force=True)
                    self.jobs.pop(gid, None)
                    self.c.save()

    def geraete_anzeige(self) -> list[dict[str, Any]]:
        out = []
        for g in self.cfg()["geraete"]:
            try:
                b = self.beste_zeit(g)
            except Exception:  # noqa: BLE001
                b = {}
            out.append({**g, "beste": b, "job": self.jobs.get(g["id"])})
        return out

    # ------------------------------------------------------------ 12 Energiekosten-Prognose
    def _strom_tag(self, d: str) -> float | None:
        fb = getattr(self.c, "flussbilanz", None)
        t = (fb.tage.get(d) if fb is not None else None) or {}
        s = t.get("s") or {}
        if not s or float(t.get("min") or 0) < 600:
            return None
        return sum(v for k, v in s.items() if k.startswith("netz>"))

    def _wp_el_tag(self, d: str) -> float:
        st = getattr(self.c, "strat", None)
        return _f(((st.tage.get(d) if st is not None and getattr(st, "tage", None) else None) or {}).get("el"), 0.0)

    def kosten(self) -> dict[str, Any]:
        from .ersatz import waerme_preis

        cfg = self.cfg()
        s = self.c._settings()
        n = self._jetzt()
        heute = n.date()
        strompreis = float(s.get("strompreis") or 0.3)
        wp = str(s.get("kessel") or "") == "wp" or bool(s.get("wp_puffer"))
        wp_preis = float(s.get("wp_strompreis") or strompreis)
        w_preis, w_name = waerme_preis(s)
        ho = getattr(self.c, "heizopt", None)
        sb = ho.steckbrief() if ho is not None else {"ok": False}
        # Strom/Tag aus den letzten 14 Tagen
        letzte = [x for d in range(1, 15) if (x := self._strom_tag((heute - timedelta(days=d)).isoformat())) is not None]
        strom_tag = sum(letzte) / len(letzte) if letzte else None

        def heiz_kwh_tag(temp: float) -> float | None:
            if sb.get("ok"):
                g = sb["gerade"]
                return max(0.0, g["a"] + g["b"] * temp)
            hk = getattr(self.c, "haus", None)
            return hk.kwh_tag(temp) if hk is not None else None

        def monat(y: int, m: int) -> dict[str, Any]:
            tage_m = (date(y + (m == 12), m % 12 + 1, 1) - date(y, m, 1)).days
            st_ist = st_n = 0.0
            hz_ist, hz_n = 0.0, 0
            wp_el = 0.0
            for i in range(tage_m):
                d = date(y, m, 1) + timedelta(days=i)
                if d >= heute:
                    break
                x = self._strom_tag(d.isoformat())
                if x is not None:
                    st_ist += x
                    st_n += 1
                wp_el += self._wp_el_tag(d.isoformat())
                e = ho._tag_energie(d.isoformat()) if ho is not None else None
                if e is not None:
                    hz_ist += e
                    hz_n += 1
            vergangen = max(0, min(tage_m, (heute - date(y, m, 1)).days))
            rest = tage_m - vergangen
            # Prognose für die restlichen Tage
            ta, _ = self._prognose(7 * 24) if rest and (y, m) == (heute.year, heute.month) else (None, None)
            temp = ta if ta is not None else TYPJAHR[m - 1]
            st_rest = (strom_tag or 0.0) * (rest + (vergangen - st_n))
            hk = heiz_kwh_tag(temp)
            hz_rest = (hk or 0.0) * (rest + (vergangen - hz_n))
            strom_kwh = st_ist + st_rest
            heiz_kwh = hz_ist + hz_rest
            if wp:
                wp_kwh = heiz_kwh / max(1.5, _f(s.get("wp_jaz"), 3.5)) if hz_n == 0 else (wp_el or heiz_kwh / max(1.5, _f(s.get("wp_jaz"), 3.5)))
                if cfg["wp_eigener_zaehler"]:
                    strom_kwh = max(0.0, strom_kwh - wp_kwh)
                    heiz_eur = wp_kwh * wp_preis + cfg["grund_heiz"]
                else:
                    heiz_eur = 0.0  # steckt im Hausstrom
            else:
                heiz_eur = heiz_kwh * w_preis + cfg["grund_heiz"]
            strom_eur = strom_kwh * strompreis + cfg["grund_strom"]
            return {"monat": f"{y}-{m:02d}", "strom_kwh": round(strom_kwh), "heiz_kwh": round(heiz_kwh), "strom_eur": round(strom_eur, 2), "heiz_eur": round(heiz_eur, 2),
                    "gemessen_pct": round(100 * vergangen / tage_m) if (st_n or hz_n) else 0, "aussen": round(temp, 1)}

        akt = monat(heute.year, heute.month)
        # Abrechnungsjahr
        start_m = cfg["abrechnung_monat"]
        jahr0 = heute.year if heute.month >= start_m else heute.year - 1
        monate = []
        for i in range(12):
            m = (start_m - 1 + i) % 12 + 1
            y = jahr0 + ((start_m - 1 + i) // 12)
            monate.append(monat(y, m))
        summe_strom = sum(x["strom_eur"] for x in monate)
        summe_heiz = sum(x["heiz_eur"] for x in monate)
        abschlag = (cfg["abschlag_strom"] + cfg["abschlag_heiz"]) * 12
        diff = abschlag - (summe_strom + summe_heiz) if abschlag else None
        # Vorjahr gleicher Monat, wetterbereinigt (wenn vorhanden)
        vj = None
        vj_m = monat(heute.year - 1, heute.month)
        if vj_m["gemessen_pct"] > 50 and akt["gemessen_pct"] > 0:
            gt_jetzt = max(1.0, 18 - akt["aussen"])
            gt_vj = max(1.0, 18 - vj_m["aussen"])
            vj = {"strom_kwh": vj_m["strom_kwh"], "heiz_kwh_bereinigt": round(vj_m["heiz_kwh"] * gt_jetzt / gt_vj)}
        return {
            "monat": akt, "jahr": monate, "jahr_von": monate[0]["monat"], "jahr_bis": monate[-1]["monat"],
            "summe_strom": round(summe_strom), "summe_heiz": round(summe_heiz), "abschlag_jahr": round(abschlag), "differenz": round(diff) if diff is not None else None,
            "strom_tag": round(strom_tag, 1) if strom_tag is not None else None, "heiz_quelle": sb.get("quelle") if sb.get("ok") else ("Hauswärme" if getattr(self.c, "haus", None) and self.c.haus.modell else None),
            "waerme": w_name, "wp": wp, "vorjahr": vj, "cfg": {k: cfg[k] for k in ("abschlag_strom", "abschlag_heiz", "grund_strom", "grund_heiz", "abrechnung_monat", "wp_eigener_zaehler", "kosten_push")},
        }

    def _kosten_push(self, n: datetime) -> None:
        cfg = self.cfg()
        if not cfg["kosten_push"] or n.day != 2 or n.hour < 9 or self._kosten_monat == n.strftime("%Y-%m"):
            return
        self._kosten_monat = n.strftime("%Y-%m")
        k = self.kosten()
        if k["differenz"] is not None and k["differenz"] < -50 and self.c.notifier:
            self.c.notifier._send("kosten", "💶 Nachzahlung droht", f"Hochgerechnet {k['summe_strom'] + k['summe_heiz']} € im Abrechnungsjahr, Abschläge {k['abschlag_jahr']} € – rund {-k['differenz']} € Nachzahlung. Abschlag erhöhen oder sparen (Seite „Heizung optimieren“).", [], force=True)
        self.c.save()

    # ------------------------------------------------------------ Hook in die Raumregelung (über heizopt)
    def anpassen(self, r: dict[str, Any], soll: float, grund: str, komfort: bool | None, jetzt: datetime) -> tuple[float, str]:
        if r.get("modus") != "auto" or not komfort:
            return soll, grund
        minus, warum = self.sonne_minus(r, jetzt)
        if minus > 0:
            return soll - minus, f"{grund} −{_de(minus)} K: {warum}"
        return soll, grund

    # ------------------------------------------------------------ Takt
    async def tick(self) -> None:
        jetzt = time.time()
        n = self._jetzt()
        if time.monotonic() - self._at >= 60:
            dt_min = min(5.0, (time.monotonic() - self._at) / 60) if self._at > 0 else 1.0
            self._at = time.monotonic()
            self._nutzung_lernen(n, dt_min)
            self._ww_lernen(n)
            await self._jobs()
            try:
                await self._beobachten()
            except Exception:  # noqa: BLE001
                _LOGGER.debug("Geräte beobachten: Fehler", exc_info=True)
            try:
                await self._ww_steuern(n)
            except Exception:  # noqa: BLE001
                _LOGGER.debug("Warmwasser-Steuerung: Fehler", exc_info=True)
        if time.monotonic() - self._at5 >= 300:
            self._at5 = time.monotonic()
            self._modell_lernen(jetzt)
            self._vs_anwenden()
            self._kosten_push(n)

    def anzeige(self) -> dict[str, Any]:
        def sicher(f: Any) -> Any:
            try:
                return f()
            except Exception:  # noqa: BLE001
                _LOGGER.debug("Sparen: Anzeige-Teil fehlgeschlagen", exc_info=True)
                return None

        n = self._jetzt()
        raeume = []
        for r in self._raeume():
            m = self.modell_von(r["id"])
            mm = self.modell.get(r["id"]) or {}
            ab = sicher(lambda r=r: self.absenkung(r))
            eco = float(r.get("eco") or 18)
            raeume.append({
                "id": r["id"], "name": r["name"], "n": int(mm.get("n", 0)), "bereit": m is not None,
                "tau_h": round(m["tau_h"], 1) if m and m.get("tau_h") else None, "heiz_kh": round(m["g"], 2) if m else None,
                "sonne_kh": round(m["s"] * 600 / 1000, 2) if m else None, "fehler": m.get("fehler") if m else None,
                "nacht_min": round(ab, 1) if ab is not None else None, "eco": eco,
                "absenk_hinweis": (f"kühlt in 8 h nur auf {_de(ab)} °C – Absenkung unter {_de(ab)} °C bringt nichts" if ab is not None and ab > eco + 0.3 else None),
                "sensoren": self._nutzungs_sensoren(r), "vorschlag": sicher(lambda r=r: self.zeitplan_vorschlag(r)),
                "plan": r.get("plan") or [],
                "fuehler": r.get("sensor") or "", "nachfuehren": bool(r.get("nachfuehren", True)), "thermostate": len(r.get("thermostate") or []),
                "quelle": sicher(lambda r=r: self.c.raeume.quelle(r)), "temp": sicher(lambda r=r: self.c.raeume.lern_ist(r)),
            })
        vs = sicher(self.vorsteuerung) or (0.0, "")
        return {
            "cfg": self.cfg(), "raeume": raeume, "vorsteuerung": {"offset": self.vs_offset, "soll": vs[0], "text": vs[1] or self.vs_info, "stunden": sicher(self._vs_stunden)},
            "ww": sicher(self.ww_anzeige), "geraete": sicher(self.geraete_anzeige), "kosten": sicher(self.kosten),
            "ersparnis_geraete": round(sum(float(x.get("eur") or 0) for x in self.ersparnis if x.get("art") == "geraet"), 2),
            "jetzt": n.isoformat(),
        }


def _tage_txt(tage: list[int]) -> str:
    t = sorted(tage)
    if t == [0, 1, 2, 3, 4]:
        return "Mo–Fr"
    if t == [5, 6]:
        return "Sa–So"
    if t == list(range(7)):
        return "täglich"
    if len(t) > 2 and t == list(range(t[0], t[-1] + 1)):
        return f"{TAGE[t[0]]}–{TAGE[t[-1]]}"
    return ", ".join(TAGE[x] for x in t)
