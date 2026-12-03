"""Energiemanager: PV-Überschuss nach einer frei wählbaren Rangfolge verteilen.

Rangfolge z. B. Speicher → E-Auto → Miner → Heizstab. Die Integration steuert:
- Schalter (fester Verbrauch, an/aus),
- regelbare Verbraucher (Zahl-Entität in W oder %),
- Wallboxen (Ladestrom in A, Start/Stopp, Modi Aus / Nur Sonne / Sonne + Minimum / Sofort / Ziel).
Der Hausspeicher wird nicht gesteuert – er bekommt nur seinen Platz in der Reihenfolge.
Der Miner bekommt seinen Anteil als „PV-Zuteilung“ an die normale Regelung.
"""

from __future__ import annotations

import math
import re
import time
from datetime import datetime, timedelta
from typing import Any

import voluptuous as vol

TYPEN = ("schalter", "regelbar", "wallbox")
MODI = ("aus", "sonne", "sonne_min", "sofort", "ziel", "an")
VOLT = 230.0
HYST_W = 150.0
FESTE = ("speicher", "miner", "waermepumpe", "kleinminer")


def _id(s: Any) -> str:
    return re.sub(r"[^a-z0-9_]", "", str(s or "").lower())[:24]


def _f(v: Any, d: float) -> float:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return d
    return x if math.isfinite(x) else d


def em_pruefen(value: Any) -> dict[str, Any]:
    """Einstellung „em“ prüfen und bereinigen: {liste: [...], rang: [...]}."""
    if not isinstance(value, dict):
        raise vol.Invalid("Energiemanager: Objekt erwartet")
    liste = []
    ids = set()
    for v in value.get("liste") or []:
        if not isinstance(v, dict):
            continue
        vid = _id(v.get("id")) or f"v{len(liste) + 1}"
        if vid in ids or vid in FESTE:
            vid = f"{vid}_{len(liste) + 1}"
        ids.add(vid)
        typ = v.get("typ") if v.get("typ") in TYPEN else "schalter"
        modus = v.get("modus") if v.get("modus") in MODI else "sonne"
        e = {
            "id": vid,
            "name": str(v.get("name") or vid)[:40],
            "typ": typ,
            "modus": modus,
            "schalter": str(v.get("schalter") or "")[:120],
            "zahl": str(v.get("zahl") or "")[:120],
            "leistung": str(v.get("leistung") or "")[:120],
            "verbunden": str(v.get("verbunden") or "")[:120],
            "auto_soc": str(v.get("auto_soc") or "")[:120],
            "watt": max(0.0, _f(v.get("watt"), 2000)),
            "min_w": max(0.0, _f(v.get("min_w"), 500)),
            "max_w": max(0.0, _f(v.get("max_w"), 3000)),
            "prozent": 1.0 if v.get("prozent") else 0.0,
            "phasen": 3.0 if _f(v.get("phasen"), 3) >= 2 else 1.0,
            "min_a": min(32.0, max(1.0, _f(v.get("min_a"), 6))),
            "max_a": min(63.0, max(1.0, _f(v.get("max_a"), 16))),
            "auto_kwh": max(1.0, _f(v.get("auto_kwh"), 60)),
            "ziel_soc": min(100.0, max(0.0, _f(v.get("ziel_soc"), 80))),
            "ziel_uhr": min(23.0, max(0.0, _f(v.get("ziel_uhr"), 7))),
            "min_lauf_min": max(0.0, _f(v.get("min_lauf_min"), 10)),
            "start_s": max(0.0, _f(v.get("start_s"), 120)),
            "stopp_s": max(0.0, _f(v.get("stopp_s"), 300)),
        }
        if e["max_a"] < e["min_a"]:
            e["max_a"] = e["min_a"]
        if e["max_w"] < e["min_w"]:
            e["max_w"] = e["min_w"]
        liste.append(e)
        if len(liste) >= 8:
            break
    rang = [r for r in (_id(x) for x in value.get("rang") or []) if r in FESTE or r in ids]
    for r in [*FESTE, *(e["id"] for e in liste)]:
        if r not in rang:
            if r == "waermepumpe" and "miner" in rang:
                rang.insert(rang.index("miner") + 1, r)  # neu dazugekommen: direkt hinter den Miner
            else:
                rang.append(r)
    return {"liste": liste, "rang": list(dict.fromkeys(rang))}


def wunsch(e: dict[str, Any], laeuft: bool, ziel_eilt: bool, verbunden: bool | None) -> tuple[float, float, float]:
    """(fest, min, max) in W: fest wird auch aus dem Netz genommen, min..max nur aus Überschuss."""
    modus = e["modus"]
    if modus == "aus" or verbunden is False:
        return 0.0, 0.0, 0.0
    if e["typ"] == "wallbox":
        lo = e["min_a"] * VOLT * e["phasen"]
        hi = e["max_a"] * VOLT * e["phasen"]
    elif e["typ"] == "regelbar":
        lo, hi = e["min_w"], e["max_w"]
    else:
        lo = hi = e["watt"]
    if modus in ("sofort", "an") or (modus == "ziel" and ziel_eilt):
        return hi, lo, hi
    if modus == "sonne_min" and e["typ"] == "wallbox":
        return lo, lo, hi
    return 0.0, lo, hi


def verteilen(verfuegbar: float, eintraege: list[dict[str, Any]]) -> dict[str, float]:
    """Überschuss der Reihe nach verteilen.

    eintraege: [{id, fest, min, max, laeuft, stufe(bool: nur min oder nichts)}] in Rangfolge.
    verfuegbar: Einspeisung + was alle verteilbaren Verbraucher gerade selbst ziehen (W).
    """
    rest = verfuegbar - sum(e.get("fest", 0.0) for e in eintraege)
    out: dict[str, float] = {}
    for e in eintraege:
        fest = e.get("fest", 0.0)
        lo, hi = e.get("min", 0.0), e.get("max", 0.0)
        if hi <= 0:
            out[e["id"]] = fest
            continue
        frei = max(0.0, rest)
        if fest >= hi:
            out[e["id"]] = fest
            continue
        if fest > 0:  # Mindestteil schon gesichert, Rest aus Überschuss
            extra = min(hi - fest, frei)
            out[e["id"]] = fest + (extra if not e.get("stufe") else 0.0)
            rest -= out[e["id"]] - fest
            continue
        schwelle = lo - (HYST_W if e.get("laeuft") else 0.0)
        if frei >= schwelle and frei > 0:
            z = hi if e.get("stufe") else min(hi, max(lo, frei))
            out[e["id"]] = z
            rest -= z
        else:
            out[e["id"]] = 0.0
    return out


def ziel_billig(e: dict[str, Any], fehlt: float, jetzt: datetime, preise_fn: Any) -> tuple[bool, list[Any]]:
    """Ziel-Laden mit dynamischem Tarif: in den günstigsten Stunden vor der Uhrzeit laden.
    (lädt jetzt?, gewählte Stunden) – ohne Preise ([] → normales Ziel-Laden)."""
    if preise_fn is None:
        return False, []
    ziel = jetzt.replace(hour=int(e["ziel_uhr"]), minute=0, second=0, microsecond=0)
    if ziel <= jetzt:
        ziel += timedelta(days=1)
    von = jetzt.replace(minute=0, second=0, microsecond=0)
    liste = preise_fn(von, ziel)
    if not liste:
        return False, []
    kw = e["max_a"] * VOLT * e["phasen"] / 1000 * 0.9
    n = min(len(liste), int(fehlt / max(0.1, kw) + 0.999))
    beste = sorted(sorted(liste, key=lambda x: x[1])[:n])
    gewaehlt = [k for k, _v in beste]
    return von in gewaehlt, gewaehlt


def ziel_eilt(e: dict[str, Any], soc: float | None, jetzt: datetime) -> tuple[bool, float]:
    """Ziel-Laden: reicht die Zeit bis zur Uhrzeit nur noch mit voller Leistung? (eilt, fehlende kWh)"""
    if soc is None:
        return False, 0.0
    fehlt = max(0.0, (e["ziel_soc"] - soc) / 100 * e["auto_kwh"])
    if fehlt <= 0.05:
        return False, 0.0
    ziel = jetzt.replace(hour=int(e["ziel_uhr"]), minute=0, second=0, microsecond=0)
    if ziel <= jetzt:
        ziel += timedelta(days=1)
    stunden = (ziel - jetzt).total_seconds() / 3600
    kw = e["max_a"] * VOLT * e["phasen"] / 1000 * 0.9
    return fehlt / max(0.1, kw) + 0.5 >= stunden, fehlt


class Energiemanager:
    """Läuft im Takt der Regelung (alle 15 s), schaltet höchstens alle 30 s."""

    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.zustand: dict[str, dict[str, Any]] = {}
        self.zuteilung: dict[str, float] = {}
        self.miner_w: float | None = None
        self.verfuegbar: float | None = None
        self.rang_jetzt: list[str] = []
        self._last = 0.0

    def cfg(self) -> dict[str, Any]:
        em = self.c._settings().get("em")
        try:
            return em_pruefen(em if isinstance(em, dict) else {})
        except vol.Invalid:
            return {"liste": [], "rang": list(FESTE)}

    def aktiv(self) -> bool:
        return bool(self.c.cfg("em_aktiv"))

    # ------------------------------------------------------------ Messwerte
    def _w(self, eid: str) -> float | None:
        if not eid:
            return None
        st = self.c.hass.states.get(eid)
        if not st or st.state in ("unavailable", "unknown", ""):
            return None
        try:
            v = float(st.state)
        except ValueError:
            return None
        if str(st.attributes.get("unit_of_measurement") or "").lower() == "kw":
            v *= 1000
        return v

    def _an(self, eid: str) -> bool | None:
        if not eid:
            return None
        st = self.c.hass.states.get(eid)
        if not st or st.state in ("unavailable", "unknown"):
            return None
        if st.state in ("on", "home", "connected", "charging", "true", "plugged", "ready", "Charging", "Connected"):
            return True
        try:
            return float(st.state) > 0
        except ValueError:
            return st.state not in ("off", "not_home", "disconnected", "false", "unplugged", "Disconnected", "idle", "available")

    def ist(self, e: dict[str, Any]) -> float:
        """Was der Verbraucher gerade zieht (Sensor, sonst Schätzung)."""
        w = self._w(e.get("leistung", ""))
        if w is not None:
            return max(0.0, w)
        z = self.zustand.get(e["id"], {})
        if not z.get("an"):
            return 0.0
        return float(z.get("gesetzt_w") or 0.0)

    # ------------------------------------------------------------ Rechnen
    def berechnen(self) -> dict[str, Any]:
        cfg = self.cfg()
        c = self.c
        pv = c.f("pv")  # + Einspeisung / − Bezug
        if pv is None:
            return {}
        if getattr(c, "ex2", None):
            pv += c.ex2.neg_bonus()  # negativer Strompreis: alles hochfahren
        liste = {e["id"]: e for e in cfg["liste"]}
        from homeassistant.util import dt as dt_util

        jetzt = dt_util.now()
        eintraege = []
        summe_ist = 0.0
        akku = c.akku_w()
        soc = c.soc()
        rang = list(cfg["rang"])
        strat = getattr(c, "strat", None)
        vor = strat.em_vor_miner() if strat is not None else None
        if vor is not None and "miner" in rang and "waermepumpe" in rang:
            # Strategie entscheidet je Tag, ob die Wärmepumpe vor oder nach dem Miner kommt
            rang.remove("waermepumpe")
            i = rang.index("miner")
            rang.insert(i if vor else i + 1, "waermepumpe")
        self.rang_jetzt = rang
        for rid in rang:
            if rid == "waermepumpe":
                if strat is None:
                    continue
                lo, hi, ist, laeuft = strat.em_wunsch()
                if hi <= 0:
                    continue
                summe_ist += ist
                eintraege.append({"id": "waermepumpe", "fest": 0.0, "min": lo, "max": hi, "laeuft": laeuft})
            elif rid == "speicher":
                if not any(c.ent(r) for r, _l, _k in c.SPEICHER):
                    continue
                laden = max(0.0, akku or 0.0)
                voll = soc is not None and soc >= 99
                hi = 0.0 if voll else float(c.cfg("speicher_max_w") or 5000)
                summe_ist += laden
                eintraege.append({"id": "speicher", "fest": 0.0, "min": 0.0, "max": hi, "laeuft": laden > 50})
            elif rid == "miner":
                mw = max(0.0, c.total_power() or 0.0)
                summe_ist += mw
                will = bool(getattr(c, "miner_will", True))
                eintraege.append({"id": "miner", "fest": 0.0, "min": float(c.nv("min_watt") or 800) if will else 0.0, "max": float(c.nv("max_watt") or 3500) if will else 0.0, "laeuft": mw > 200})
            elif rid == "kleinminer":
                km = getattr(c, "km", None)
                if km is None:
                    continue
                lo, hi, ist, laeuft = km.em_wunsch()
                if hi <= 0:
                    continue
                summe_ist += ist
                eintraege.append({"id": "kleinminer", "fest": 0.0, "min": lo, "max": hi, "laeuft": laeuft})
            elif rid in liste:
                e = liste[rid]
                z = self.zustand.setdefault(rid, {})
                ist = self.ist(e)
                summe_ist += ist
                verb = self._an(e.get("verbunden", "")) if e["typ"] == "wallbox" else None
                eilt, fehlt = (False, 0.0)
                if e["modus"] == "ziel":
                    eilt, fehlt = ziel_eilt(e, self._w(e.get("auto_soc", "")), jetzt)
                    z["netz_stunden"] = []
                    if fehlt > 0.05 and self.c.cfg("em_ziel_billig"):
                        eilt2, stunden = ziel_billig(e, fehlt, jetzt, strat.stunden_preise if strat is not None else None)
                        if stunden:
                            z["netz_stunden"] = [k.strftime("%H") for k in stunden]
                            eilt = eilt or eilt2
                z["eilt"], z["fehlt_kwh"], z["verbunden"] = eilt, fehlt, verb
                fest, lo, hi = wunsch(e, bool(z.get("an")), eilt, verb)
                eintraege.append({"id": rid, "fest": fest, "min": lo, "max": hi, "laeuft": bool(z.get("an")), "stufe": e["typ"] == "schalter"})
        self.verfuegbar = pv + summe_ist
        self.zuteilung = verteilen(self.verfuegbar, eintraege)
        self.miner_w = self.zuteilung.get("miner")
        return self.zuteilung

    # ------------------------------------------------------------ Schalten
    async def tick(self) -> None:
        if not self.c.cfg("em_aktiv"):
            self.miner_w = None
            return
        self.berechnen()
        jetzt = time.monotonic()
        if jetzt - self._last < 30:
            return
        self._last = jetzt
        for e in self.cfg()["liste"]:
            try:
                await self._anwenden(e, self.zuteilung.get(e["id"], 0.0), jetzt)
            except Exception:  # noqa: BLE001 – ein Verbraucher darf die anderen nicht blockieren
                import logging

                logging.getLogger(__name__).warning("Energiemanager: %s konnte nicht geschaltet werden", e.get("name"), exc_info=True)

    async def _anwenden(self, e: dict[str, Any], soll: float, jetzt: float) -> None:
        z = self.zustand.setdefault(e["id"], {})
        an = bool(z.get("an")) if "an" in z else bool(self._an(e.get("schalter", "")))
        z["an"] = an
        fest, lo, _hi = wunsch(e, an, bool(z.get("eilt")), z.get("verbunden"))
        genug = soll >= lo > 0 or fest > 0
        if genug:
            z.pop("zuwenig_seit", None)
            z.setdefault("genug_seit", jetzt)
        else:
            z.pop("genug_seit", None)
            z.setdefault("zuwenig_seit", jetzt)
        sofort = fest > 0 or e["modus"] in ("sofort", "an")
        if not an and genug and (sofort or jetzt - z["genug_seit"] >= e["start_s"]):
            await self._ein(e, soll, z, jetzt)
        elif an and not genug:
            lief = jetzt - float(z.get("an_seit") or 0)
            if e["modus"] == "aus" or z.get("verbunden") is False or (jetzt - z["zuwenig_seit"] >= e["stopp_s"] and lief >= e["min_lauf_min"] * 60):
                await self._aus(e, z)
        elif an:
            await self._stellen(e, soll, z, jetzt)

    async def _ein(self, e: dict[str, Any], soll: float, z: dict[str, Any], jetzt: float) -> None:
        await self._stellen(e, soll, z, jetzt, erzwingen=True)
        if e.get("schalter"):
            await self._dienst(e["schalter"], True)
        z["an"], z["an_seit"] = True, jetzt

    async def _aus(self, e: dict[str, Any], z: dict[str, Any]) -> None:
        if e.get("schalter"):
            await self._dienst(e["schalter"], False)
        elif e["typ"] == "regelbar" and e.get("zahl"):
            await self._zahl(e["zahl"], 0)
        z["an"], z["gesetzt_w"] = False, 0.0

    async def _stellen(self, e: dict[str, Any], soll: float, z: dict[str, Any], jetzt: float, erzwingen: bool = False) -> None:
        if e["typ"] == "schalter":
            z["gesetzt_w"] = e["watt"]
            return
        if not e.get("zahl"):
            z["gesetzt_w"] = soll
            return
        if e["typ"] == "wallbox":
            amp = max(e["min_a"], min(e["max_a"], math.floor(soll / (VOLT * e["phasen"]))))
            if erzwingen or abs(amp - float(z.get("amp") or 0)) >= 1:
                await self._zahl(e["zahl"], amp)
                z["amp"] = amp
            z["gesetzt_w"] = amp * VOLT * e["phasen"]
            return
        w = max(e["min_w"], min(e["max_w"], soll))
        wert = round(w / e["max_w"] * 100) if e.get("prozent") and e["max_w"] > 0 else round(w / 50) * 50
        if erzwingen or abs(wert - float(z.get("wert") or -1e9)) >= (2 if e.get("prozent") else 100):
            await self._zahl(e["zahl"], wert)
            z["wert"] = wert
        z["gesetzt_w"] = w

    async def _dienst(self, eid: str, an: bool) -> None:
        dom = eid.split(".", 1)[0]
        if dom in ("switch", "input_boolean", "light", "fan", "climate", "water_heater"):
            await self.c.dienst(dom, "turn_on" if an else "turn_off", {"entity_id": eid}, blocking=True)
        elif dom in ("script", "button", "input_button"):
            if an:
                await self.c.dienst(dom, "press" if dom != "script" else "turn_on", {"entity_id": eid}, blocking=True)
        elif dom == "select":
            st = self.c.hass.states.get(eid)
            opts = list((st.attributes.get("options") if st else None) or [])
            worte = ("on", "an", "ein", "start", "laden", "charge") if an else ("off", "aus", "stop", "stopp", "pause")
            ziel = next((o for o in opts if str(o).lower() in worte), None)
            if ziel:
                await self.c.dienst("select", "select_option", {"entity_id": eid, "option": ziel}, blocking=True)

    async def _zahl(self, eid: str, wert: float) -> None:
        dom = eid.split(".", 1)[0]
        if dom in ("number", "input_number"):
            await self.c.dienst(dom, "set_value", {"entity_id": eid, "value": wert}, blocking=True)

    # ------------------------------------------------------------ Anzeige
    def daten(self) -> dict[str, Any]:
        cfg = self.cfg()
        liste = []
        for e in cfg["liste"]:
            z = self.zustand.get(e["id"], {})
            soc = self._w(e.get("auto_soc", ""))
            liste.append({
                "id": e["id"], "name": e["name"], "typ": e["typ"], "modus": e["modus"],
                "an": bool(z.get("an")), "ist_w": round(self.ist(e)), "zuteilung_w": round(self.zuteilung.get(e["id"], 0.0)),
                "amp": z.get("amp"), "verbunden": z.get("verbunden"), "auto_soc": soc, "eilt": bool(z.get("eilt")),
                "fehlt_kwh": round(float(z.get("fehlt_kwh") or 0), 1), "netz_stunden": z.get("netz_stunden") or [],
            })
        return {
            "aktiv": bool(self.c.cfg("em_aktiv")),
            "rang": cfg["rang"],
            "rang_jetzt": self.rang_jetzt or cfg["rang"],
            "verfuegbar_w": round(self.verfuegbar) if self.verfuegbar is not None else None,
            "miner_w": round(self.miner_w) if self.miner_w is not None else None,
            "speicher_w": round(self.zuteilung.get("speicher", 0.0)),
            "wp_w": round(self.zuteilung["waermepumpe"]) if "waermepumpe" in self.zuteilung else None,
            "liste": liste,
        }
