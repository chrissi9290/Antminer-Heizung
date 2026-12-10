"""Räume & Heizkörperthermostate: Zeitpläne, Boost, Puffer-Sparmodus, Raumsensor-Korrektur, Lernen.

Je Raum:
- ein oder mehrere Thermostate (climate-Entitäten),
- optional ein Raumsensor (genauer als der Fühler am Heizkörper) und ein Fensterkontakt,
- Komfort-/Absenktemperatur und Zeitpläne (Tage + von/bis + Temperatur),
- Modus: auto (Zeitplan), manuell (feste Temperatur), aus.

Gelernt wird je Raum, wie schnell er sich aufheizt (K/h) – damit wird vor dem Zeitplan rechtzeitig
vorgeheizt. Dazu lernt die Integration die Heizkurve (Vorlauf, den die Räume bei einer Außentemperatur
brauchen) und kann daraus die Puffer-Solltemperatur ableiten.
"""

from __future__ import annotations

import math
import re
import time
from datetime import datetime, timedelta
from typing import Any

import voluptuous as vol

MAX_RAEUME = 24
MODI = ("auto", "manuell", "aus")
UHR = re.compile(r"^([01]?\d|2[0-4]):([0-5]\d)$")


def _id(s: Any) -> str:
    return re.sub(r"[^a-z0-9_]", "", str(s or "").lower())[:24]


def _f(v: Any, d: float) -> float:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return d
    return x if math.isfinite(x) else d


def _temp(v: Any, d: float) -> float:
    return round(min(30.0, max(5.0, _f(v, d))) * 2) / 2


def raeume_pruefen(value: Any) -> dict[str, Any]:
    """Einstellung „raeume“ prüfen und bereinigen: {liste: [...]}."""
    if not isinstance(value, dict):
        raise vol.Invalid("Räume: Objekt erwartet")
    liste: list[dict[str, Any]] = []
    ids: set[str] = set()
    for v in value.get("liste") or []:
        if not isinstance(v, dict):
            continue
        rid = _id(v.get("id")) or _id(v.get("name")) or f"r{len(liste) + 1}"
        while rid in ids:
            rid = f"{rid[:20]}_{len(liste) + 1}"
        ids.add(rid)
        thermo = [str(t).strip() for t in (v.get("thermostate") or []) if str(t).strip().startswith("climate.")][:6]
        plan = []
        for p in v.get("plan") or []:
            if not isinstance(p, dict):
                continue
            von, bis = str(p.get("von") or ""), str(p.get("bis") or "")
            if not UHR.match(von) or not UHR.match(bis):
                raise vol.Invalid(f"Raum {v.get('name') or rid}: Uhrzeit bitte als HH:MM")
            tage = sorted({int(t) for t in (p.get("tage") or []) if str(t).isdigit() and 0 <= int(t) <= 6})
            if not tage:
                continue
            plan.append({"tage": tage, "von": von, "bis": bis, "temp": _temp(p.get("temp"), 21)})
            if len(plan) >= 12:
                break
        liste.append({
            "id": rid,
            "name": str(v.get("name") or f"Raum {len(liste) + 1}")[:40],
            "thermostate": thermo,
            "sensor": str(v.get("sensor") or "")[:120],
            # False = Raumfühler nur messen & lernen, Thermostate bleiben unberührt
            "nachfuehren": bool(v.get("nachfuehren", True)),
            "fenster": str(v.get("fenster") or "")[:300],
            "feuchte": str(v.get("feuchte") or "")[:120],
            "co2": str(v.get("co2") or "")[:120],
            "eco": _temp(v.get("eco"), 18),
            "modus": v.get("modus") if v.get("modus") in MODI else "auto",
            "manuell": _temp(v.get("manuell"), 21),
            "plan": plan,
        })
        if len(liste) >= MAX_RAEUME:
            break
    return {"liste": liste}


def _minuten(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def plan_temp(raum: dict[str, Any], t: datetime) -> tuple[float, bool]:
    """Temperatur laut Zeitplan um t: (Soll, im Komfort-Fenster?). Fenster über Mitternacht zählen ab dem Starttag."""
    jetzt = t.hour * 60 + t.minute
    tag = t.weekday()
    gestern = (tag - 1) % 7
    best: float | None = None
    for p in raum.get("plan") or []:
        von, bis = _minuten(p["von"]), _minuten(p["bis"])
        if von < bis:
            drin = tag in p["tage"] and von <= jetzt < bis
        else:  # über Mitternacht
            drin = (tag in p["tage"] and jetzt >= von) or (gestern in p["tage"] and jetzt < bis)
        if drin:
            best = p["temp"] if best is None else max(best, p["temp"])
    if best is None:
        return float(raum.get("eco", 18)), False
    return float(best), True


def naechster_start(raum: dict[str, Any], t: datetime, max_h: float) -> tuple[datetime, float] | None:
    """Nächster Beginn eines Komfort-Fensters innerhalb von max_h Stunden: (Zeitpunkt, Temperatur)."""
    besten: tuple[datetime, float] | None = None
    for p in raum.get("plan") or []:
        h, m = (int(x) for x in p["von"].split(":"))
        for d in range(0, 2):
            tag = (t + timedelta(days=d)).replace(hour=min(h, 23), minute=m if h < 24 else 59, second=0, microsecond=0)
            if tag <= t or tag.weekday() not in p["tage"]:
                continue
            if (tag - t).total_seconds() > max_h * 3600:
                continue
            if besten is None or tag < besten[0]:
                besten = (tag, p["temp"])
    return besten


def ziel_mit_korrektur(soll: float, raum_ist: float | None, thermo_ist: float | None, an: bool) -> float:
    """Raumsensor-Korrektur: misst das Thermostat am Heizkörper mehr als der Raumsensor, höher einstellen."""
    if not an or raum_ist is None or thermo_ist is None:
        return soll
    off = max(-3.0, min(3.0, thermo_ist - raum_ist))
    return round(min(30.0, max(5.0, soll + off)) * 2) / 2


def heizkurve(punkte: list[list[float]]) -> dict[str, float] | None:
    """Lineare Heizkurve Vorlauf = a + b·Außen aus Messpunkten (mind. 6, über 4 K Außen-Spanne)."""
    if len(punkte) < 6:
        return None
    xs = [p[0] for p in punkte]
    ys = [p[1] for p in punkte]
    if max(xs) - min(xs) < 4:
        return None
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx <= 0:
        return None
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    a = my - b * mx
    b = min(0.0, b)  # Vorlauf steigt nie mit der Außentemperatur
    return {"a": round(a, 2), "b": round(b, 3), "n": n, "von": round(min(xs), 1), "bis": round(max(xs), 1)}


def kurve_bei(k: dict[str, float] | None, aussen: float | None) -> float | None:
    if not k or aussen is None:
        return None
    return k["a"] + k["b"] * aussen


class Raeume:
    """Läuft im Takt der Regelung, schaltet höchstens einmal je Minute."""

    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.boost: dict[str, dict[str, float]] = {}
        self.lern: dict[str, dict[str, Any]] = {}
        self.hk_punkte: list[list[float]] = []
        self.z: dict[str, dict[str, Any]] = {}
        self.spar = False
        self.voll = False
        self._fenster_ids: list[str] = []
        self._fenster_unsub: Any = None
        self._klima_seit: dict[str, float] = {}
        self._klima_push: dict[str, float] = {}
        self.abwesend = False
        self.abwesend_bis: float | None = None
        self._last = -1e9
        self._hk_t = 0.0
        self.hinweise: list[str] = []

    # ------------------------------------------------------------ Speicher
    def laden(self, d: dict[str, Any] | None) -> None:
        d = d or {}
        self.boost = {k: dict(v) for k, v in (d.get("boost") or {}).items() if isinstance(v, dict)}
        self.lern = {k: dict(v) for k, v in (d.get("lern") or {}).items() if isinstance(v, dict)}
        self.hk_punkte = [list(p) for p in (d.get("hk") or []) if isinstance(p, (list, tuple)) and len(p) == 2][-240:]
        self.spar = bool(d.get("spar"))
        self.voll = bool(d.get("voll"))
        self.abwesend = bool(d.get("abwesend"))
        self.abwesend_bis = d.get("abwesend_bis") if isinstance(d.get("abwesend_bis"), (int, float)) else None

    def daten(self) -> dict[str, Any]:
        return {"boost": self.boost, "lern": self.lern, "hk": self.hk_punkte[-240:], "spar": self.spar, "voll": self.voll, "abwesend": self.abwesend, "abwesend_bis": self.abwesend_bis}

    def cfg(self) -> dict[str, Any]:
        try:
            return raeume_pruefen(self.c._settings().get("raeume") or {})
        except vol.Invalid:
            return {"liste": []}

    def sofort(self) -> None:
        self._last = -1e9

    # ------------------------------------------------------------ Messen
    def _st(self, eid: str) -> Any:
        return self.c.hass.states.get(eid) if eid else None

    def _num(self, eid: str) -> float | None:
        st = self._st(eid)
        if not st or st.state in ("unavailable", "unknown", ""):
            return None
        try:
            return float(st.state)
        except ValueError:
            return None

    def thermo_ist(self, r: dict[str, Any]) -> float | None:
        werte = []
        for eid in r["thermostate"]:
            st = self._st(eid)
            v = st.attributes.get("current_temperature") if st else None
            if isinstance(v, (int, float)):
                werte.append(float(v))
        return sum(werte) / len(werte) if werte else None

    def ist(self, r: dict[str, Any]) -> float | None:
        v = self._num(r.get("sensor", ""))
        return v if v is not None else self.thermo_ist(r)

    def lern_ist(self, r: dict[str, Any]) -> float | None:
        """Temperatur fürs Lernen: ist ein Raumfühler eingetragen, nur dieser (nie das Thermostat als Ersatz)."""
        if str(r.get("sensor") or "").strip():
            return self._num(r["sensor"])
        return self.thermo_ist(r)

    def quelle(self, r: dict[str, Any]) -> str:
        if str(r.get("sensor") or "").strip():
            return "fuehler" if self._num(r["sensor"]) is not None else "fuehler_fehlt"
        return "thermostat" if self.thermo_ist(r) is not None else "keine"

    @staticmethod
    def fenster_ids(r: dict[str, Any]) -> list[str]:
        return [x.strip() for x in re.split(r"[,\s]+", str(r.get("fenster") or "")) if x.strip()][:6]

    def fenster_offen(self, r: dict[str, Any]) -> bool:
        """Ein Fenster/Tür des Raums offen (mit Verzögerung beim Öffnen, damit kurzes Öffnen nichts auslöst)."""
        offen = False
        for eid in self.fenster_ids(r):
            st = self._st(eid)
            if st and st.state in ("on", "open", "true"):
                verz = _f(self.c.cfg("r_fenster_verz_s"), 30)
                try:
                    seit = (time.time() - st.last_changed.timestamp()) if getattr(st, "last_changed", None) else 1e9
                except Exception:  # noqa: BLE001
                    seit = 1e9
                if seit >= verz:
                    offen = True
        if not offen:
            ho = getattr(self.c, "heizopt", None)
            if ho is not None:
                try:
                    offen = ho.fenster_virtuell(r["id"])
                except Exception:  # noqa: BLE001
                    offen = False
        return offen

    # ------------------------------------------------------------ Fensterkontakte live verfolgen
    def fenster_beobachten(self) -> None:
        """Bei Änderung eines Fensterkontakts sofort regeln (nach der Verzögerung) statt im Minutentakt."""
        ids = sorted({e for r in self.cfg()["liste"] for e in self.fenster_ids(r)})
        if ids == self._fenster_ids:
            return
        if self._fenster_unsub:
            self._fenster_unsub()
            self._fenster_unsub = None
        self._fenster_ids = ids
        if not ids:
            return
        try:
            from homeassistant.helpers.event import async_track_state_change_event
        except ImportError:
            return

        async def _spaeter(offen: bool) -> None:
            import asyncio

            if offen:
                await asyncio.sleep(_f(self.c.cfg("r_fenster_verz_s"), 30) + 1)
            self.sofort()
            await self.tick()
            self.c.publish()

        def _event(ev: Any) -> None:
            neu = ev.data.get("new_state")
            offen = bool(neu) and neu.state in ("on", "open", "true")
            self.c.hass.async_create_task(_spaeter(offen))

        self._fenster_unsub = async_track_state_change_event(self.c.hass, ids, _event)

    def heizt(self, r: dict[str, Any]) -> bool | None:
        """Laut Thermostat: hvac_action heating oder Ventilöffnung > 0."""
        da = False
        for eid in r["thermostate"]:
            st = self._st(eid)
            if not st:
                continue
            a = st.attributes.get("hvac_action")
            if a is not None:
                da = True
                if a == "heating":
                    return True
            for key in ("valve_position", "pi_heating_demand", "position"):
                v = st.attributes.get(key)
                if isinstance(v, (int, float)):
                    da = True
                    if v > 5:
                        return True
        return False if da else None

    def puffer_spar(self) -> bool:
        """Puffer zu kalt: alle Räume auf Spartemperatur, bis er wieder warm ist (mit Hysterese)."""
        cfg = self.c.cfg
        if not cfg("r_spar_aktiv"):
            self.spar = False
            return False
        rolle = "puffer1_oben" if self.c.ent("puffer1_oben") else "puffer_oben"
        p = self.c.f(rolle)
        if p is None:
            return self.spar
        unter = _f(cfg("r_spar_unter"), 35)
        hyst = _f(cfg("r_spar_hyst"), 3)
        if p < unter:
            self.spar = True
        elif p >= unter + hyst:
            self.spar = False
        return self.spar

    def puffer_voll(self) -> bool:
        """Puffer voll (in %): alle Räume auf eine höhere Temperatur, bis er wieder unter die Grenze fällt."""
        cfg = self.c.cfg
        if not cfg("r_voll_aktiv"):
            self.voll = False
            return False
        pct = self.c.puffer_pct()
        if pct is None:
            return self.voll
        grenze = _f(cfg("r_voll_pct"), 90)
        hyst = _f(cfg("r_voll_hyst"), 10)
        if pct >= grenze:
            self.voll = True
        elif pct < grenze - hyst:
            self.voll = False
        return self.voll

    def abwesend_aktiv(self) -> bool:
        if self.abwesend and self.abwesend_bis and time.time() >= self.abwesend_bis:
            self.abwesend, self.abwesend_bis = False, None
            self.c.save()
        return self.abwesend

    def abwesend_setzen(self, an: bool, bis: float | None = None) -> None:
        self.abwesend = bool(an)
        self.abwesend_bis = bis if an and bis else None
        if an:
            self.boost.clear()
        self.sofort()
        self.c.save()

    # ------------------------------------------------------------ Raumklima
    def _aussen_feuchte(self) -> tuple[float | None, float | None]:
        w = getattr(self.c, "wetter", None)
        cur = ((w and w.daten) or {}).get("current") or {}
        t = cur.get("temperature_2m")
        rh = cur.get("relative_humidity_2m")
        if t is None:
            t = self.c.aussen()
        return (float(t) if t is not None else None, float(rh) if rh is not None else None)

    def klima(self, r: dict[str, Any]) -> dict[str, Any] | None:
        """Feuchte, Taupunkt, Schimmelgefahr an der kältesten Wand und ob Lüften gerade hilft."""
        from .haushalt import abs_feuchte, taupunkt, wand_rh

        rh = self._num(r.get("feuchte", ""))
        co2 = self._num(r.get("co2", ""))
        if rh is None and co2 is None:
            return None
        t = self.ist(r)
        ta, rha = self._aussen_feuchte()
        out: dict[str, Any] = {"rh": rh, "co2": co2}
        if rh is not None and t is not None:
            out["taupunkt"] = round(taupunkt(t, rh), 1)
            out["abs"] = round(abs_feuchte(t, rh), 1)
            if ta is not None:
                w = wand_rh(t, rh, ta, _f(self.c.cfg("klima_frsi"), 0.7))
                out["wand_rh"] = round(w, 0)
                out["schimmel"] = "hoch" if w >= 80 else ("mittel" if w >= 70 else "gering")
            if ta is not None and rha is not None:
                out["lueften_hilft"] = abs_feuchte(ta, rha) < out["abs"] - 1.0
        grenze_rh = _f(self.c.cfg("klima_rh_max"), 65)
        grenze_co2 = _f(self.c.cfg("klima_co2_max"), 1200)
        gruende = []
        if co2 is not None and co2 >= grenze_co2:
            gruende.append("co2")
        if rh is not None and (rh >= grenze_rh or out.get("schimmel") == "hoch"):
            gruende.append("feuchte")
        out["lueften"] = bool(gruende) and (out.get("lueften_hilft", True) or "co2" in gruende)
        out["gruende"] = gruende
        return out

    def klima_tick(self) -> None:
        if not _f(self.c.cfg("klima_push"), 1):
            return
        jetzt = time.monotonic()
        for r in self.cfg()["liste"]:
            k = self.klima(r)
            if not k:
                continue
            key = r["id"]
            if k.get("lueften") and not self.fenster_offen(r):
                seit = self._klima_seit.setdefault(key, jetzt)
                if jetzt - seit >= 900 and jetzt - self._klima_push.get(key, -1e9) >= 3 * 3600:
                    self._klima_push[key] = jetzt
                    teile = []
                    if "co2" in k["gruende"]:
                        teile.append(f"CO₂ {k['co2']:.0f} ppm")
                    if "feuchte" in k["gruende"]:
                        teile.append(f"Luftfeuchte {k['rh']:.0f} %" + (f", an der kalten Wand ca. {k['wand_rh']:.0f} % – Schimmelgefahr" if k.get("schimmel") == "hoch" else ""))
                    n = getattr(self.c, "notifier", None)
                    if n:
                        n._send("klima", f"🪟 {r['name']} lüften", " · ".join(teile) + ". 5–10 Minuten Stoßlüften" + (" – draußen ist die Luft trockener." if k.get("lueften_hilft") else "."), [], force=True)
            else:
                self._klima_seit.pop(key, None)

    # ------------------------------------------------------------ Regeln
    def soll(self, r: dict[str, Any], jetzt: datetime, now_s: float) -> tuple[float | None, str]:
        """Solltemperatur und Grund. None = Thermostat aus."""
        cfg = self.c.cfg
        if r["modus"] == "aus":
            return None, "aus"
        if self.fenster_offen(r):
            ft = _f(cfg("r_fenster_temp"), 10)
            vermutet = not any((self._st(e) and self._st(e).state in ("on", "open", "true")) for e in self.fenster_ids(r))
            txt = "Fenster offen? (Temperatursturz" if vermutet else "Fenster offen ("
            return ft, (f"{txt}, {ft:.1f} °C)" if vermutet else f"{txt}{ft:.1f} °C)").replace(".0 °C", " °C").replace(".5 °C", ",5 °C")
        b = self.boost.get(r["id"])
        if b and b.get("bis", 0) > time.time():
            return float(b.get("temp") or 24), f"Boost bis {datetime.fromtimestamp(b['bis']).strftime('%H:%M')}"
        if b:
            self.boost.pop(r["id"], None)
        if r["modus"] == "aus":
            return None, "aus"
        if self.abwesend_aktiv():
            at = _f(cfg("r_abwesend_temp"), 16)
            bis = f" bis {datetime.fromtimestamp(self.abwesend_bis).strftime('%d.%m. %H:%M')}" if self.abwesend_bis else ""
            return at, f"Abwesend ({at:.1f} °C){bis}".replace(".0 °C", " °C").replace(".5 °C", ",5 °C")
        komfort: bool | None = None
        if r["modus"] == "manuell":
            soll, grund = r["manuell"], "manuell"
        else:
            soll, komfort = plan_temp(r, jetzt)
            grund = "Zeitplan" if komfort else "Absenkung"
            if not komfort and cfg("r_vorheizen") is not False and _f(cfg("r_vorheizen"), 1):
                nx = naechster_start(r, jetzt, _f(cfg("r_vorheiz_max_h"), 2))
                ist = self.ist(r)
                rate = _f((self.lern.get(r["id"]) or {}).get("rate"), 0)
                sp = getattr(self.c, "sparen", None)
                modell_h = None
                if sp is not None and nx and ist is not None and nx[1] > ist + 0.2:
                    try:
                        modell_h = sp.vorheiz_h(r, ist, nx[1], nx[0])
                    except Exception:  # noqa: BLE001
                        modell_h = None
                if nx and ist is not None and (rate > 0.1 or modell_h) and nx[1] > ist + 0.2:
                    braucht_h = modell_h if modell_h else (nx[1] - ist) / rate
                    if (nx[0] - jetzt).total_seconds() / 3600 <= braucht_h:
                        soll, grund = nx[1], f"vorheizen für {nx[0].strftime('%H:%M')}"
        ho = getattr(self.c, "heizopt", None)
        if ho is not None:
            try:
                soll, grund = ho.anpassen(r, soll, grund, komfort, jetzt)
            except Exception:  # noqa: BLE001
                pass
        ep = getattr(self.c, "eplan", None)
        if ep is not None and not self.abwesend_aktiv():
            try:
                soll, grund = ep.raum_anpassen(r, soll, grund, komfort, jetzt)
            except Exception:  # noqa: BLE001
                pass
        if self.spar:
            st = _f(cfg("r_spar_temp"), 18)
            if soll > st:
                soll, grund = st, f"Puffer zu kalt – Sparbetrieb ({st:.0f} °C)".replace(".", ",")
        elif self.voll:
            vt = _f(cfg("r_voll_temp"), 22)
            tag = not _f(cfg("r_voll_nur_tag"), 1) or 6 <= jetzt.hour < 22
            if tag and soll < vt:
                soll, grund = vt, f"Puffer voll – Wärme nutzen ({vt:.1f} °C)".replace(".0 °C", " °C").replace(".5 °C", ",5 °C")
        return soll, grund

    async def _setzen(self, eid: str, ziel: float | None, z: dict[str, Any]) -> None:
        st = self._st(eid)
        if not st or st.state == "unavailable":
            return
        modes = list(st.attributes.get("hvac_modes") or [])
        if ziel is None:
            if st.state != "off" and "off" in modes:
                await self.c.call("climate", "set_hvac_mode", eid, hvac_mode="off")
            return
        lo = _f(st.attributes.get("min_temp"), 5)
        hi = _f(st.attributes.get("max_temp"), 30)
        ziel = max(lo, min(hi, ziel))
        if st.state == "off" and "heat" in modes:
            await self.c.call("climate", "set_hvac_mode", eid, hvac_mode="heat")
        alt = st.attributes.get("temperature")
        if not isinstance(alt, (int, float)) or abs(float(alt) - ziel) >= 0.25:
            await self.c.call("climate", "set_temperature", eid, temperature=ziel)
            z["gesendet"] = ziel

    async def tick(self) -> None:
        if not self.c.cfg("raeume_aktiv"):
            return
        try:
            self.fenster_beobachten()
        except Exception:  # noqa: BLE001
            pass
        liste = self.cfg()["liste"]
        if not liste:
            return
        now_s = time.monotonic()
        if now_s - self._last < 60:
            return
        self._last = now_s
        from homeassistant.util import dt as dt_util

        jetzt = dt_util.now()
        self.puffer_spar()
        self.puffer_voll()
        korrektur = bool(_f(self.c.cfg("r_korrektur"), 1))
        for r in liste:
            z = self.z.setdefault(r["id"], {})
            soll, grund = self.soll(r, jetzt, now_s)
            z["soll"], z["grund"] = soll, grund
            ist = self.ist(r)
            th = self.thermo_ist(r)
            if soll is None or grund.startswith("Fenster offen"):
                ziel = soll  # Fenster: genau die Fenster-Temperatur, ohne Raumsensor-Korrektur
            else:
                ziel = ziel_mit_korrektur(soll, self._num(r.get("sensor", "")), th, korrektur and bool(r.get("sensor")) and r.get("nachfuehren", True))
            z["ziel"] = ziel
            for eid in r["thermostate"]:
                try:
                    await self._setzen(eid, ziel, z)
                except Exception:  # noqa: BLE001 – ein Thermostat darf die anderen nicht blockieren
                    pass
            self._lernen(r, z, soll, self.lern_ist(r), now_s)
        self._heizkurve_lernen(liste)
        self._hinweise(liste)

    # ------------------------------------------------------------ Lernen
    def _lernen(self, r: dict[str, Any], z: dict[str, Any], soll: float | None, ist: float | None, now_s: float) -> None:
        """Aufheizrate (K/h): von Beginn einer Heizphase bis Soll erreicht oder max. 3 h."""
        if ist is None or soll is None:
            z.pop("phase", None)
            return
        ph = z.get("phase")
        if ph is None and soll - ist >= 0.8 and not self.spar:
            z["phase"] = {"t": now_s, "ist": ist, "soll": soll}
            return
        if ph is None:
            return
        dauer_h = (now_s - ph["t"]) / 3600
        fertig = ist >= ph["soll"] - 0.2 or dauer_h >= 3 or soll < ph["soll"] - 0.5
        if not fertig:
            if dauer_h >= 3 and ist < ph["soll"] - 1:
                z["traege"] = True
            return
        delta = ist - ph["ist"]
        z.pop("phase", None)
        if dauer_h >= 0.25 and delta >= 0.3:
            rate = delta / dauer_h
            le = self.lern.setdefault(r["id"], {"rate": rate, "n": 0})
            le["rate"] = round(rate if le.get("n", 0) == 0 else 0.7 * float(le["rate"]) + 0.3 * rate, 2)
            le["n"] = int(le.get("n", 0)) + 1
            z["traege"] = ist < ph["soll"] - 1
            self.c.save()

    def _heizkurve_lernen(self, liste: list[dict[str, Any]]) -> None:
        """Punkt (Außen, Vorlauf) merken, wenn alle Räume ihr Soll halten und der Heizkreis läuft (höchstens alle 30 min)."""
        if time.time() - self._hk_t < 1800:
            return
        aussen = self.c.aussen()
        vl = next((self.c.f(r) for r in ("hk_vorlauf", "oel_vorlauf", "puffer1_oben", "puffer_oben") if self.c.ent(r) and self.c.f(r) is not None), None)
        if aussen is None or vl is None or self.c.hk_pumpe() is False or aussen > 16:
            return
        im_soll = []
        for r in liste:
            z = self.z.get(r["id"]) or {}
            ist = self.ist(r)
            if z.get("soll") is None or ist is None or r["modus"] == "aus":
                continue
            im_soll.append(abs(ist - z["soll"]) <= 0.4)
        if not im_soll or not all(im_soll):
            return
        self._hk_t = time.time()
        self.hk_punkte.append([round(aussen, 1), round(vl, 1)])
        self.hk_punkte = self.hk_punkte[-240:]
        self.c.save()

    def kurve(self) -> dict[str, float] | None:
        return heizkurve(self.hk_punkte)

    def puffer_soll(self) -> float | None:
        """Aus der Heizkurve: Puffer oben soll mindestens Vorlauf + 3 K haben (30 … 70 °C)."""
        v = kurve_bei(self.kurve(), self.c.aussen())
        return None if v is None else round(max(30.0, min(70.0, v + 3)), 1)

    def _hinweise(self, liste: list[dict[str, Any]]) -> None:
        out = []
        for r in liste:
            z = self.z.get(r["id"]) or {}
            ist = self.ist(r)
            if z.get("traege"):
                out.append(f"{r['name']} erreicht sein Soll nur langsam oder gar nicht – Thermostat, Ventil oder Heizkörpergröße prüfen.")
            if ist is not None and z.get("soll") is not None and ist > z["soll"] + 1.5 and not self.fenster_offen(r):
                z["warm_seit"] = z.get("warm_seit") or time.monotonic()
                if time.monotonic() - z["warm_seit"] > 3600:
                    out.append(f"{r['name']} ist seit über einer Stunde {ist - z['soll']:.1f} K wärmer als gewünscht – Thermostat oder Raumsensor-Korrektur prüfen.".replace(".", ",", 1))
            else:
                z.pop("warm_seit", None)
            if r["thermostate"] and all((self._st(e) is None or self._st(e).state == "unavailable") for e in r["thermostate"]):
                out.append(f"{r['name']}: Thermostat nicht erreichbar (Batterie?).")
        self.hinweise = out

    # ------------------------------------------------------------ Bedienen
    def boost_setzen(self, rid: str, minuten: float, temp: float) -> None:
        self.boost[rid] = {"bis": time.time() + max(5.0, min(720.0, minuten)) * 60, "temp": _temp(temp, 24)}
        self.sofort()
        self.c.save()

    def boost_aus(self, rid: str) -> None:
        self.boost.pop(rid, None)
        self.sofort()
        self.c.save()

    # ------------------------------------------------------------ Anzeige
    def anzeige(self) -> dict[str, Any]:
        liste = self.cfg()["liste"]
        if not liste:
            return {"anzahl": 0, "aktiv": bool(self.c.cfg("raeume_aktiv")), "abwesend": self.abwesend_aktiv()}
        out = []
        for r in liste:
            z = self.z.get(r["id"]) or {}
            le = self.lern.get(r["id"]) or {}
            b = self.boost.get(r["id"])
            th = [self._st(e) for e in r["thermostate"]]
            out.append({
                "id": r["id"], "name": r["name"], "modus": r["modus"], "ist": self.ist(r), "soll": z.get("soll"), "ziel": z.get("ziel"),
                "grund": z.get("grund", ""), "fenster": self.fenster_offen(r), "heizt": self.heizt(r),
                "fenster_vermutet": bool(not self.fenster_ids(r) and getattr(self.c, "heizopt", None) is not None and self.c.heizopt.fenster_virtuell(r["id"])),
                "boost_bis": b.get("bis") if b and b.get("bis", 0) > time.time() else None,
                "manuell": r["manuell"], "eco": r["eco"], "plan": r["plan"],
                "rate": le.get("rate"), "lern_n": le.get("n", 0), "klima": self.klima(r),
                "offline": bool(th) and all(s is None or s.state == "unavailable" for s in th),
                "batterie": min([s.attributes.get("battery") or s.attributes.get("battery_level") for s in th if s and isinstance(s.attributes.get("battery") or s.attributes.get("battery_level"), (int, float))] or [None]) if th else None,
            })
        k = self.kurve()
        return {
            "anzahl": len(liste),
            "aktiv": bool(self.c.cfg("raeume_aktiv")),
            "spar": self.spar,
            "voll": self.voll,
            "puffer_pct": self.c.puffer_pct(),
            "abwesend": self.abwesend_aktiv(),
            "abwesend_bis": self.abwesend_bis,
            "liste": out,
            "hinweise": self.hinweise,
            "heizkurve": {**k, "punkte": self.hk_punkte[-120:], "puffer_soll": self.puffer_soll()} if k else {"punkte": self.hk_punkte[-120:], "n": len(self.hk_punkte)},
        }
