"""Haushalt: Geräte-Planer, Zählerstände & Abschlag, Öl & Holz, Wartungskalender,
Warmwasser-Hygiene und Heizkreis-Messung."""

from __future__ import annotations

import re
import time
from statistics import median
from datetime import date, datetime, timedelta, timezone
from typing import Any

import voluptuous as vol

MAX_GERAETE = 12
MAX_ZAEHLER = 12
MAX_WARTUNG = 40
ARTEN = ("strom", "wp", "wasser", "gas", "oel", "holz", "waerme", "sonstiges")
EINHEIT = {"strom": "kWh", "wp": "kWh", "wasser": "m³", "gas": "m³", "oel": "l", "holz": "Ster", "waerme": "kWh", "sonstiges": ""}
# kWh je Einheit (Gas: Brennwert × Zustandszahl laut Rechnung, typisch 10–11)
KWH_JE = {"strom": 1.0, "wp": 1.0, "wasser": 0.0, "gas": 10.5, "oel": 10.0, "holz": 1400.0, "waerme": 1.0, "sonstiges": 0.0}
GRADTAGE_JAHR = 3400.0  # Deutschland, 20/15 – bis eigene Werte da sind
DATUM = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# Vorschläge für den Wartungskalender (Name, Intervall in Tagen)
WARTUNG_VORSCHLAG = [
    ("Schornsteinfeger / Kehrung", 365),
    ("Ölbrenner warten (Filter, Düse)", 365),
    ("Heizkörper entlüften", 365),
    ("Rauchmelder testen", 365),
    ("Kühlflüssigkeit / Filter Hydro-Miner prüfen", 180),
    ("Anlagendruck Heizung prüfen", 90),
    ("Kamin-Sichtscheibe & Dichtungen prüfen", 365),
    ("Sicherheitsventile anlüften", 365),
]


def _id(v: Any) -> str:
    s = re.sub(r"[^a-z0-9_]", "_", str(v or "").strip().lower())
    return s.strip("_")[:24]


def _f(v: Any, d: float, lo: float | None = None, hi: float | None = None) -> float:
    try:
        x = float(v)
    except (TypeError, ValueError):
        x = d
    if x != x:  # NaN
        x = d
    if lo is not None:
        x = max(lo, x)
    if hi is not None:
        x = min(hi, x)
    return x


def _datum(v: Any) -> str:
    s = str(v or "").strip()[:10]
    return s if DATUM.match(s) else ""


def _eindeutig(basis: str, ids: set[str], n: int) -> str:
    i = basis or f"x{n}"
    while i in ids:
        i = f"{i[:18]}_{n}"
    ids.add(i)
    return i


def haushalt_pruefen(value: Any) -> dict[str, Any]:
    """Einstellung „haushalt“ prüfen: {geraete: [...], zaehler: [...], wartung: [...]}."""
    if not isinstance(value, dict):
        raise vol.Invalid("Haushalt: Objekt erwartet")
    out: dict[str, list[dict[str, Any]]] = {"geraete": [], "zaehler": [], "wartung": []}
    ids: set[str] = set()
    for n, g in enumerate(value.get("geraete") or [], 1):
        if not isinstance(g, dict) or not str(g.get("name") or "").strip():
            continue
        out["geraete"].append({
            "id": _eindeutig(_id(g.get("id")) or _id(g.get("name")), ids, n),
            "name": str(g["name"]).strip()[:40],
            "schalter": str(g.get("schalter") or "").strip()[:120],
            "bereit": str(g.get("bereit") or "").strip()[:120],
            "leistung": _f(g.get("leistung"), 800, 10, 11000),
            "dauer": _f(g.get("dauer"), 2, 0.25, 24),
            "frist": _f(g.get("frist"), 12, 1, 48),
            "auto": bool(g.get("auto")),
            "hinweis": bool(g.get("hinweis", True)),
        })
        if len(out["geraete"]) >= MAX_GERAETE:
            break
    for n, z in enumerate(value.get("zaehler") or [], 1):
        if not isinstance(z, dict) or not str(z.get("name") or "").strip():
            continue
        art = z.get("art") if z.get("art") in ARTEN else "sonstiges"
        out["zaehler"].append({
            "id": _eindeutig(_id(z.get("id")) or _id(z.get("name")), ids, n),
            "name": str(z["name"]).strip()[:40],
            "art": art,
            "einheit": str(z.get("einheit") or EINHEIT[art])[:8],
            "sensor": str(z.get("sensor") or "").strip()[:120],
            "preis": _f(z.get("preis"), 0, 0, 1000),
            "grund_jahr": _f(z.get("grund_jahr"), 0, 0, 100000),
            "abschlag": _f(z.get("abschlag"), 0, 0, 100000),
            "start": _datum(z.get("start")),
            "kwh_je": _f(z.get("kwh_je"), KWH_JE[art], 0, 100000) if z.get("kwh_je") not in (None, "") else KWH_JE[art],
            "preis_basis": "kwh" if z.get("preis_basis") == "kwh" else "einheit",
            "waerme_zaehler": str(z.get("waerme_zaehler") or "")[:40],
        })
        if len(out["zaehler"]) >= MAX_ZAEHLER:
            break
    for n, w in enumerate(value.get("wartung") or [], 1):
        if not isinstance(w, dict) or not str(w.get("name") or "").strip():
            continue
        out["wartung"].append({
            "id": _eindeutig(_id(w.get("id")) or _id(w.get("name")), ids, n),
            "name": str(w["name"]).strip()[:60],
            "tage": int(_f(w.get("tage"), 365, 1, 3650)),
            "zuletzt": _datum(w.get("zuletzt")),
            "notiz": str(w.get("notiz") or "")[:200],
        })
        if len(out["wartung"]) >= MAX_WARTUNG:
            break
    return out


# ---------------------------------------------------------------- Rechenhilfen
def bester_start(stunden: list[tuple[float, float, float]], dauer_h: float, leistung_w: float, frist_ts: float, jetzt: float) -> tuple[float, float, float] | None:
    """Günstigster Start für ein Gerät.

    stunden: Liste (Stundenbeginn ts, freie PV-Leistung W, Netzpreis ct/kWh) – lückenlos, aufsteigend.
    Gibt (Start-ts, Kosten ct, Sonnenanteil 0..1) zurück. Start in 15-min-Schritten.
    """
    if not stunden:
        return None
    einsp_ct = stunden[0][3] if len(stunden[0]) > 3 else 0.0  # type: ignore[misc]
    best: tuple[float, float, float] | None = None
    t = jetzt
    while t + dauer_h * 3600 <= frist_ts + 1:
        kosten = 0.0
        pv_kwh = 0.0
        ges = 0.0
        ok = True
        x = t
        ende = t + dauer_h * 3600
        while x < ende - 1:
            h0 = x // 3600 * 3600
            schritt = min(ende, h0 + 3600) - x
            row = next((s for s in stunden if s[0] == h0), None)
            if row is None:
                ok = False
                break
            kwh = leistung_w / 1000 * schritt / 3600
            pv = min(kwh, max(0.0, row[1]) / 1000 * schritt / 3600)
            kosten += pv * einsp_ct + (kwh - pv) * row[2]
            pv_kwh += pv
            ges += kwh
            x += schritt
        if ok and (best is None or kosten < best[1] - 0.05):
            best = (t, kosten, pv_kwh / ges if ges else 0.0)
        t += 900
    return best


def hochrechnen(ablesungen: list[list[Any]], start: str, heute: date) -> dict[str, Any] | None:
    """Verbrauch seit Abrechnungsbeginn und Hochrechnung auf 12 Monate."""
    p = sorted((a for a in ablesungen if isinstance(a, list) and len(a) >= 2 and _datum(a[0])), key=lambda a: a[0])
    if len(p) < 2:
        return None
    s = date.fromisoformat(start) if start else date.fromisoformat(p[0][0])
    vor = [a for a in p if a[0] <= s.isoformat()]
    basis = vor[-1] if vor else p[0]
    letzte = p[-1]
    d0, d1 = date.fromisoformat(basis[0]), date.fromisoformat(letzte[0])
    tage = (d1 - d0).days
    if tage < 7:
        return None
    verbrauch = float(letzte[1]) - float(basis[1])
    if verbrauch < 0:
        return None
    jahr = verbrauch / tage * 365
    return {"seit": basis[0], "bis": letzte[0], "tage": tage, "verbrauch": round(verbrauch, 2), "jahr": round(jahr, 1)}


def taupunkt(t: float, rh: float) -> float:
    import math

    a, b = 17.62, 243.12
    g = math.log(max(1.0, rh) / 100) + a * t / (b + t)
    return b * g / (a - g)


def abs_feuchte(t: float, rh: float) -> float:
    """g/m³"""
    import math

    ps = 6.112 * math.exp(17.62 * t / (243.12 + t))
    return 216.7 * (rh / 100 * ps) / (273.15 + t)


def wand_rh(t_innen: float, rh: float, t_aussen: float, frsi: float = 0.7) -> float:
    """Relative Feuchte an der kältesten Wandstelle (Temperaturfaktor fRsi, 0,7 = Mindestwärmeschutz)."""
    import math

    t_wand = t_aussen + frsi * (t_innen - t_aussen)
    ps_i = 6.112 * math.exp(17.62 * t_innen / (243.12 + t_innen))
    ps_w = 6.112 * math.exp(17.62 * t_wand / (243.12 + t_wand))
    return min(100.0, rh * ps_i / ps_w)


# ---------------------------------------------------------------- Haushalt
class Haushalt:
    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.plan: dict[str, dict[str, Any]] = {}
        self.ablesungen: dict[str, list[list[Any]]] = {}
        self.oel: dict[str, Any] = {}  # stand_l, datum, monate{YYYY-MM: l}
        self.holz: dict[str, Any] = {}  # ster, datum, monate{YYYY-MM: ster}, kamin_kwh
        self.hyg: dict[str, Any] = {}  # letzte, aktiv, log[]
        self.heiz: dict[str, Any] = {"tag": "", "kwh": 0.0, "h": 0.0, "h_mess": 0.0}
        self._hinweis_tag: dict[str, str] = {}
        self._ueb_seit: dict[str, float] = {}
        self._bereit_alt: dict[str, str] = {}
        self._wartung_tag = ""
        self._oel_mono: float | None = None
        self._heiz_mono: float | None = None
        self._hyg_erreicht: float | None = None
        self._tank_gewarnt = False
        self._oel_werte: list[tuple[float, float, float | None]] = []  # (Zeit, Liter, cm) – Sensor-Werte, für den Tageswert
        self._bestell_gewarnt = ""
        self.temps: dict[str, float] = {}  # Tagesmittel Außentemperatur JJJJ-MM-TT → °C (für Gradtage)
        self._temp_heute: list[Any] = ["", 0.0, 0]
        self._temps_geladen = False

    def laden(self, d: dict[str, Any] | None) -> None:
        d = d or {}
        self.plan = {k: v for k, v in (d.get("plan") or {}).items() if isinstance(v, dict)}
        self.ablesungen = {k: [a for a in v if isinstance(a, list)][-400:] for k, v in (d.get("ablesungen") or {}).items() if isinstance(v, list)}
        self.oel = dict(d.get("oel") or {})
        self.holz = dict(d.get("holz") or {})
        self.hyg = dict(d.get("hyg") or {})
        self.heiz = {**self.heiz, **(d.get("heiz") or {})}
        self.temps = {k: float(v) for k, v in (d.get("temps") or {}).items() if isinstance(v, (int, float))}

    def daten(self) -> dict[str, Any]:
        return {"plan": self.plan, "ablesungen": self.ablesungen, "oel": self.oel, "holz": self.holz, "hyg": self.hyg, "heiz": self.heiz,
                "temps": dict(sorted(self.temps.items())[-800:])}

    # ============================================================ Außentemperatur je Tag (Gradtage)
    def _temp_tick(self) -> None:
        t = self.c.aussen() if hasattr(self.c, "aussen") else None
        heute = date.today().isoformat()
        if self._temp_heute[0] != heute:
            if self._temp_heute[0] and self._temp_heute[2] >= 20:
                self.temps[self._temp_heute[0]] = round(self._temp_heute[1] / self._temp_heute[2], 2)
                if len(self.temps) > 820:
                    self.temps = dict(sorted(self.temps.items())[-800:])
            self._temp_heute = [heute, 0.0, 0]
        if isinstance(t, (int, float)):
            self._temp_heute[1] += float(t)
            self._temp_heute[2] += 1

    async def temps_nachladen(self) -> int:
        """Fehlende Tage aus der Langzeit-Statistik von Home Assistant holen (einmalig nach dem Start)."""
        eid = self.c.ent("aussentemp") if hasattr(self.c, "ent") else None
        if not eid:
            return 0
        try:
            from homeassistant.components.recorder import get_instance
            from homeassistant.components.recorder.statistics import statistics_during_period
            from homeassistant.util import dt as dt_util

            start = dt_util.now() - timedelta(days=800)
            res = await get_instance(self.c.hass).async_add_executor_job(statistics_during_period, self.c.hass, start, None, {eid}, "day", None, {"mean"})
        except Exception:  # noqa: BLE001
            return 0
        n = 0
        for p in (res or {}).get(eid, []):
            st = p.get("start")
            m = p.get("mean")
            if st is None or m is None:
                continue
            from homeassistant.util import dt as dt_util2

            tag = (dt_util2.as_local(dt_util2.utc_from_timestamp(st)) if isinstance(st, (int, float)) else dt_util2.as_local(st)).date().isoformat()
            if tag not in self.temps:
                self.temps[tag] = round(float(m), 2)
                n += 1
        if n:
            self.c.save()
        return n

    def gradtage_jahr(self) -> float:
        """Gradtage eines Jahres aus den eigenen Werten (wenn ein Jahr da ist), sonst typischer Wert."""
        from .verbrauch import gradtag

        letzte = sorted(self.temps.items())[-365:]
        if len(letzte) >= 330:
            return sum(gradtag(t) or 0.0 for _d, t in letzte) * 365 / len(letzte)
        return GRADTAGE_JAHR

    def cfg(self) -> dict[str, Any]:
        try:
            return haushalt_pruefen(self.c.cfg("haushalt") or {})
        except vol.Invalid:
            return {"geraete": [], "zaehler": [], "wartung": []}

    def _push(self, kind: str, titel: str, text: str) -> None:
        n = getattr(self.c, "notifier", None)
        if n:
            n._send(kind, titel, text, [], force=True)

    # ============================================================ Geräte-Planer
    def _stunden(self, bis_ts: float) -> list[tuple[float, float, float, float]]:
        """(Stundenbeginn, freie PV W, Netzpreis ct, Einspeisevergütung ct) bis zur Frist."""
        c = self.c
        cfg = c._settings()
        einsp = _f(cfg.get("einspeiseverguetung"), 0.08) * 100
        grund = _f(cfg.get("grundlast_w"), 400)
        pv = c.prognose.stunden() if getattr(c, "prognose", None) and c.prognose.roh else {}
        jetzt = time.time()
        h = int(jetzt) // 3600 * 3600
        out = []
        while h <= bis_ts:
            fc = pv.get(h)
            frei = max(0.0, (fc or 0.0) - grund)
            if h == int(jetzt) // 3600 * 3600:
                ueb = c.f("pv")
                if ueb is not None:
                    frei = max(frei, ueb + (c.total_power() if not c.kuehler() else 0.0))
            p = None
            if c.dyn_tarif():
                from homeassistant.util import dt as dt_util

                p = c.preis_um(dt_util.as_local(datetime.fromtimestamp(h, timezone.utc)))
            preis = (p if p is not None else c.aktueller_preis()) * 100
            out.append((float(h), frei, preis, einsp))
            h += 3600
        return out

    def bereit(self, gid: str) -> dict[str, Any] | None:
        g = next((x for x in self.cfg()["geraete"] if x["id"] == gid), None)
        if not g:
            return None
        jetzt = time.time()
        frist = jetzt + g["frist"] * 3600
        st = self._stunden(frist)
        best = bester_start(st, g["dauer"], g["leistung"], frist, jetzt)
        sofort = bester_start(st, g["dauer"], g["leistung"], jetzt + g["dauer"] * 3600, jetzt)
        if not best:
            best = (jetzt, sofort[1] if sofort else 0.0, sofort[2] if sofort else 0.0)
        p = {
            "status": "geplant",
            "bereit": jetzt,
            "start": best[0],
            "kosten_ct": round(best[1], 1),
            "sonne": round(best[2], 2),
            "ersparnis_ct": round(max(0.0, (sofort[1] if sofort else best[1]) - best[1]), 1),
        }
        self.plan[gid] = p
        self.c.save()
        return p

    def abbrechen(self, gid: str) -> None:
        self.plan.pop(gid, None)
        self.c.save()

    async def _geraete_tick(self) -> None:
        c = self.c
        jetzt = time.time()
        for g in self.cfg()["geraete"]:
            gid = g["id"]
            # „Bereit“-Entität (z. B. Tür zu + Taste) startet die Planung
            if g["bereit"]:
                s = c.hass.states.get(g["bereit"])
                st = s.state if s else ""
                if st == "on" and self._bereit_alt.get(gid) not in (None, "on") and gid not in self.plan:
                    self.bereit(gid)
                self._bereit_alt[gid] = st
            p = self.plan.get(gid)
            if p and p.get("status") == "geplant" and jetzt >= p["start"]:
                p["status"] = "laeuft"
                p["seit"] = jetzt
                if g["auto"] and g["schalter"]:
                    dom = g["schalter"].split(".")[0]
                    try:
                        await c.dienst(dom if dom in ("switch", "input_boolean", "button") else "homeassistant", "press" if dom == "button" else "turn_on", {"entity_id": g["schalter"]}, blocking=False)
                    except Exception:  # noqa: BLE001
                        pass
                    self._push("geraet", f"▶ {g['name']} gestartet", f"Sonnenanteil ca. {p['sonne'] * 100:.0f} %, Kosten ca. {p['kosten_ct'] / 100:.2f} €.")
                else:
                    self._push("geraet", f"▶ Jetzt {g['name']} starten", f"Jetzt ist der günstigste Zeitpunkt (Sonnenanteil ca. {p['sonne'] * 100:.0f} %).")
                c.save()
            elif p and p.get("status") == "laeuft" and jetzt >= p.get("seit", jetzt) + g["dauer"] * 3600:
                p["status"] = "fertig"
                p["ende"] = jetzt
                c.save()
            elif p and p.get("status") == "fertig" and jetzt - p.get("ende", jetzt) > 6 * 3600:
                self.plan.pop(gid, None)
                c.save()
            # Hinweis „genug Sonne“ ohne Planung
            if g["hinweis"] and gid not in self.plan:
                ueb = c.f("pv")
                frei = (ueb or 0.0) + (c.total_power() if not c.kuehler() else 0.0)
                tag = date.today().isoformat()
                if frei >= g["leistung"] and 9 <= datetime.now().hour < 17:
                    self._ueb_seit.setdefault(gid, jetzt)
                    if jetzt - self._ueb_seit[gid] >= 900 and self._hinweis_tag.get(gid) != tag:
                        self._hinweis_tag[gid] = tag
                        self._push("geraet", f"☀️ Genug Sonne für {g['name']}", f"Gerade {frei:.0f} W Überschuss – {g['name']} ({g['leistung']:.0f} W) läuft jetzt mit Sonnenstrom.")
                else:
                    self._ueb_seit.pop(gid, None)

    # ============================================================ Zähler
    def ablesung(self, zid: str, datum: str, wert: float) -> None:
        liste = [a for a in self.ablesungen.get(zid, []) if a[0] != datum]
        liste.append([datum, round(float(wert), 3)])
        self.ablesungen[zid] = sorted(liste, key=lambda a: a[0])[-400:]
        self.c.save()

    def ablesung_loeschen(self, zid: str, datum: str) -> None:
        self.ablesungen[zid] = [a for a in self.ablesungen.get(zid, []) if a[0] != datum]
        self.c.save()

    def _zaehler_tick(self) -> None:
        heute = date.today().isoformat()
        for z in self.cfg()["zaehler"]:
            if not z["sensor"]:
                continue
            s = self.c.hass.states.get(z["sensor"])
            try:
                v = float(s.state) if s else None
            except (TypeError, ValueError):
                v = None
            if v is None:
                continue
            liste = self.ablesungen.get(z["id"], [])
            if not liste or liste[-1][0] != heute:
                self.ablesung(z["id"], heute, v)
            elif abs(liste[-1][1] - v) > 1e-9:
                liste[-1][1] = round(v, 3)

    def zaehler_anzeige(self) -> list[dict[str, Any]]:
        out = []
        heute = date.today()
        for z in self.cfg()["zaehler"]:
            abl = self.ablesungen.get(z["id"], [])
            h = hochrechnen(abl, z["start"], heute)
            e: dict[str, Any] = {**z, "ablesungen": abl[-120:], "anzahl": len(abl), "hoch": h}
            # Stand kleiner als davor: Tippfehler oder Zählertausch – zeigen, damit man es prüfen kann
            e["unstimmig"] = [b[0] for a, b in zip(abl, abl[1:]) if float(b[1]) < float(a[1])]
            preis_einheit = z["preis"] * (z["kwh_je"] if z["preis_basis"] == "kwh" and z["kwh_je"] > 0 else 1.0)
            e["preis_einheit"] = round(preis_einheit, 4)
            try:
                from .verbrauch import auswerten, perioden_aus_ablesungen

                e["auswertung"] = auswerten(perioden_aus_ablesungen(abl), preis=preis_einheit, kwh_je=z["kwh_je"] if z["einheit"].lower() != "kwh" else 0.0,
                                            temps=self.temps, heute=heute, gradtage_jahr=self.gradtage_jahr() if z["art"] in ("gas", "oel", "wp", "waerme", "holz") else None)
            except Exception:  # noqa: BLE001
                e["auswertung"] = None
            if h and e["auswertung"] and e["auswertung"]["kennzahlen"].get("jahr_hoch"):
                # Hochrechnung aus der Auswertung (letzte 12 Monate bzw. Grundlast + Gradtage) statt „Ø × 365“
                h = {**h, "jahr": e["auswertung"]["kennzahlen"]["jahr_hoch"]}
                e["hoch"] = h
            if h and z["preis"] > 0:
                kosten = h["jahr"] * preis_einheit + z["grund_jahr"]
                e["kosten_jahr"] = round(kosten, 2)
                if z["abschlag"] > 0:
                    e["abschlag_jahr"] = round(z["abschlag"] * 12, 2)
                    e["differenz"] = round(z["abschlag"] * 12 - kosten, 2)  # + = Guthaben
                    e["abschlag_passend"] = round(kosten / 12, 0)
            # Verbrauch je Monat (aus den Ablesungen)
            mon: dict[str, float] = {}
            for a, b in zip(abl, abl[1:]):
                d = (date.fromisoformat(b[0]) - date.fromisoformat(a[0])).days
                if d <= 0 or b[1] < a[1]:
                    continue
                je_tag = (b[1] - a[1]) / d
                for i in range(d):
                    m = (date.fromisoformat(a[0]) + timedelta(days=i)).strftime("%Y-%m")
                    mon[m] = mon.get(m, 0.0) + je_tag
            e["monate"] = [[m, round(v, 2)] for m, v in sorted(mon.items())[-13:]]
            out.append(e)
        # Wärmepumpe: Jahresarbeitszahl je Monat, wenn ein Wärmemengenzähler zugeordnet ist
        nach_id = {e["id"]: e for e in out} | {e["name"].strip().lower(): e for e in out}
        for e in out:
            w = nach_id.get((e.get("waerme_zaehler") or "").strip().lower()) or nach_id.get(e.get("waerme_zaehler") or "")
            if e["art"] == "wp" and w and e.get("auswertung") and w.get("auswertung"):
                wm = {m["monat"]: m["menge"] for m in w["auswertung"]["monate"]}
                for m in e["auswertung"]["monate"]:
                    if m["menge"] > 1 and m["monat"] in wm:
                        m["jaz"] = round(wm[m["monat"]] / m["menge"], 2)
                sw = sum(wm.get(m["monat"], 0) for m in e["auswertung"]["monate"][-12:] if m["monat"] in wm)
                ss = sum(m["menge"] for m in e["auswertung"]["monate"][-12:] if m["monat"] in wm)
                if ss > 10:
                    e["auswertung"]["kennzahlen"]["jaz"] = round(sw / ss, 2)
        return out

    # ============================================================ Öl & Holz
    def oel_setzen(self, liter: float, getankt: float = 0.0, tag: date | None = None) -> None:
        """„＋ getankt“ (mit Datum) oder „Stand setzen“ in Litern (zählt wie eine Messung) – auch nachträglich."""
        tag = tag or date.today()
        if getankt > 0:
            self.oel.setdefault("tankungen", []).append([tag.isoformat(), round(getankt, 0)])
            if len(self.oel.get("messungen") or []) == 0:
                tank = _f(self.c._settings().get("oel_tank_l"), 0)
                self.oel["stand_l"] = min(tank or 1e9, _f(self.oel.get("stand_l"), 0) + getankt)
                self.oel["datum"] = date.today().isoformat()
        else:
            self._oel_messung(tag, None, max(0.0, liter))
            return
        self._oel_neu()
        self.c.save()

    def oel_messen(self, messwert_cm: float, tag: date | None = None) -> dict[str, Any]:
        """Peilstab/Zollstock gemessen → Liter aus der Tankform – auch für ein vergangenes Datum."""
        from .oeltank import liter, oeltank_pruefen

        cfg = oeltank_pruefen(self.c._settings().get("oeltank") or {})
        r = liter(cfg, messwert_cm)
        self._oel_messung(tag or date.today(), round(messwert_cm, 1), r["liter"])
        return r

    def _oel_messung(self, tag: date, cm: float | None, liter_jetzt: float) -> None:
        d = tag.isoformat()
        mess = [m for m in (self.oel.get("messungen") or []) if str(m[0])[:10] != d]
        mess.append([d, cm, round(float(liter_jetzt), 0), None])
        self.oel["messungen"] = mess
        self._oel_neu()
        self._tank_gewarnt = False
        self.c.save()

    def oel_loeschen(self, art: str, datum: str) -> None:
        """Eine Messung oder Tankung wieder entfernen (z. B. falsches Datum)."""
        key = "tankungen" if art == "tankung" else "messungen"
        liste = self.oel.get(key) or []
        for i in range(len(liste) - 1, -1, -1):
            if str(liste[i][0])[:10] == datum[:10]:
                liste.pop(i)
                break
        self.oel[key] = liste
        self._oel_neu()
        self.c.save()

    def _oel_neu(self) -> None:
        """Alles neu durchrechnen: Verbrauch zwischen den Messungen, Monate, Stand, Brenner-Faktor.
        Dadurch dürfen Messungen und Tankungen in beliebiger Reihenfolge und nachträglich eingetragen werden.
        Eine Tankung am selben Tag wie eine Messung zählt vor dieser Messung (erst tanken, dann messen)."""
        def gut(x: Any) -> bool:
            return isinstance(x, (list, tuple)) and len(x) >= 2 and _datum(str(x[0])[:10]) != ""
        mess = sorted(([str(m[0])[:10], m[1] if len(m) > 1 else None, float(m[2] if len(m) > 2 else m[1])] for m in (self.oel.get("messungen") or []) if gut(m) and len(m) >= 3), key=lambda m: m[0])
        tank = sorted(([str(t[0])[:10], float(t[1])] for t in (self.oel.get("tankungen") or []) if gut(t)), key=lambda t: t[0])
        sch: dict[str, float] = {k: float(v) for k, v in (self.oel.get("schaetz_tage") or {}).items()}
        out: list[list[Any]] = []
        mon_mess: dict[str, float] = {}
        faktor = self.oel.get("faktor")
        for m in mess:
            v = None
            if out:
                a = out[-1]
                getankt = sum(l for d, l in tank if a[0] < d <= m[0])
                v = max(0.0, float(a[2]) + getankt - m[2])
                d0, d1 = date.fromisoformat(a[0]), date.fromisoformat(m[0])
                n = max(1, (d1 - d0).days)
                for i in range(n):
                    k = (d0 + timedelta(days=i + 1)).strftime("%Y-%m")
                    mon_mess[k] = mon_mess.get(k, 0.0) + v / n
                s_sum = sum(l for d, l in sch.items() if a[0] < d <= m[0])
                if s_sum >= 20:
                    faktor = round(v / s_sum, 3)
            out.append([m[0], m[1], round(m[2], 0), round(v, 0) if v is not None else None])
        self.oel["messungen"] = out[-200:]
        self.oel["tankungen"] = [[d, round(l, 0)] for d, l in tank][-80:]
        if faktor is not None:
            self.oel["faktor"] = faktor
        if not out:
            return
        letzte = out[-1]
        nach = [l for d, l in sch.items() if d > letzte[0]]
        # Monate: vor der ersten Messung bleibt die alte Schätzung, danach Messungen, nach der letzten Messung die Brenner-Schätzung
        alt = self.oel.get("monate") or {}
        erste_m = out[0][0][:7]
        monate = {k: v for k, v in alt.items() if k < erste_m} if len(out) >= 2 else dict(alt)
        for k, v in mon_mess.items():
            monate[k] = round(v, 2)
        for d, l in sch.items():
            if d > letzte[0]:
                k = d[:7]
                monate[k] = round(monate.get(k, 0.0) + l, 3)
        self.oel["monate"] = monate
        tank_l = _f(self.c._settings().get("oel_tank_l"), 0)
        stand = float(letzte[2]) + sum(l for d, l in tank if d > letzte[0]) - sum(nach)
        self.oel["stand_l"] = max(0.0, min(tank_l or 1e9, stand))
        self.oel["datum"] = letzte[0]
        self.oel["getankt_seit"] = sum(l for d, l in tank if d > letzte[0])
        self.oel["schaetzung_seit"] = sum(nach)

    def holz_setzen(self, ster: float, dazu: float = 0.0) -> None:
        if dazu:
            self.holz["ster"] = max(0.0, _f(self.holz.get("ster"), 0) + dazu)
        else:
            self.holz["ster"] = max(0.0, ster)
        self.holz["datum"] = date.today().isoformat()
        self.c.save()

    def _vorrat_tick(self) -> None:
        c = self.c
        cfg = c._settings()
        mono = time.monotonic()
        dt_h = (mono - self._oel_mono) / 3600 if self._oel_mono is not None else 0.0
        self._oel_mono = mono
        monat = date.today().strftime("%Y-%m")
        # Öl: Füllstandsensor oder Brennerlaufzeit × Düse
        if _f(cfg.get("oel_tank_l"), 0) > 0:
            if c.ent("oel_fuellstand") or c.ent("oel_abstand"):
                self._oel_sensor(cfg)
            elif 0 < dt_h < 0.1 and cfg.get("oel_aktiv") and c.labor._oel_an() and isinstance(self.oel.get("stand_l"), (int, float)):
                l = _f(cfg.get("oel_duese_lh"), 2) * dt_h
                self.oel["stand_l"] = max(0.0, self.oel["stand_l"] - l)
                self.oel["schaetzung_seit"] = _f(self.oel.get("schaetzung_seit"), 0) + l
                st_ = self.oel.setdefault("schaetz_tage", {})
                heute_ = date.today().isoformat()
                st_[heute_] = round(st_.get(heute_, 0.0) + l, 4)
                if len(st_) > 420:
                    self.oel["schaetz_tage"] = dict(sorted(st_.items())[-400:])
                m = self.oel.setdefault("monate", {})
                m[monat] = round(m.get(monat, 0.0) + l, 3)
            st = self.oel.get("stand_l")
            if isinstance(st, (int, float)):
                pct = st / _f(cfg.get("oel_tank_l"), 1) * 100
                if pct < _f(cfg.get("oel_warn_pct"), 20) and not self._tank_gewarnt:
                    self._tank_gewarnt = True
                    r = self.oel_reicht()
                    self._push("vorrat", "🛢️ Heizöl wird knapp", f"Noch ca. {st:.0f} l ({pct:.0f} %)" + (f", reicht etwa bis {r}." if r else "."))
        # Holz: Kamin-Wärmemenge → Ster
        if _f(cfg.get("holz_aktiv"), 0) and c.ent("kamin_waerme") and isinstance(self.holz.get("ster"), (int, float)):
            kwh = c.f("kamin_waerme")
            alt = self.holz.get("kamin_kwh")
            if kwh is not None:
                if isinstance(alt, (int, float)) and kwh > alt:
                    ster = (kwh - alt) / _f(cfg.get("holz_kwh_ster"), 1400, 100, 5000)
                    self.holz["ster"] = max(0.0, self.holz["ster"] - ster)
                    m = self.holz.setdefault("monate", {})
                    m[monat] = round(m.get(monat, 0.0) + ster, 4)
                self.holz["kamin_kwh"] = kwh

    # ------------------------------------------------------------ Füllstand-Sensor (Ultraschall, Liter oder %)
    def _oel_sensor_liter(self, cfg: dict[str, Any]) -> tuple[float | None, float | None]:
        """Aktueller Sensorwert in Litern (und cm, wenn ein Abstands-Sensor dran ist)."""
        c = self.c
        if c.ent("oel_abstand"):
            v = c.f("oel_abstand")
            if v is None or v <= 0:
                return None, None
            unit = str(c.attr("oel_abstand", "unit_of_measurement") or "cm").lower()
            cm = v * 100 if unit == "m" else v / 10 if unit == "mm" else v
            cm -= _f(cfg.get("oel_sensor_offset_cm"), 0)
            from .oeltank import liter, oeltank_pruefen

            try:
                t = oeltank_pruefen(cfg.get("oeltank") or {})
            except vol.Invalid:
                return None, None
            t["messart"] = "abstand"
            return float(liter(t, cm)["liter"]), round(cm, 1)
        v = c.f("oel_fuellstand")
        if v is None:
            return None, None
        unit = str(c.attr("oel_fuellstand", "unit_of_measurement") or "")
        return (v / 100 * _f(cfg.get("oel_tank_l"), 0) if unit == "%" else v), None

    def _oel_sensor(self, cfg: dict[str, Any]) -> None:
        """Sensor liefert laufend – gerechnet wird mit EINEM ruhigen Wert pro Tag (Median der letzten Stunde zur
        Messzeit, nachts, wenn der Brenner selten läuft). So stören Messrauschen, Schaum und Temperatur nicht.
        Steigt der Stand deutlich, war das eine Tankung – sie wird automatisch eingetragen."""
        liter_jetzt, cm = self._oel_sensor_liter(cfg)
        if liter_jetzt is None:
            return
        jetzt = time.time()
        self._oel_werte = [w for w in self._oel_werte if jetzt - w[0] < 3 * 3600][-400:] + [(jetzt, liter_jetzt, cm)]
        letzte_h = [w for w in self._oel_werte if jetzt - w[0] < 3600]
        glatt = median(w[1] for w in letzte_h)
        self.oel["stand_l"] = round(glatt, 0)
        self.oel["sensor_l"] = round(liter_jetzt, 0)
        if cm is not None:
            self.oel["sensor_cm"] = cm
        heute = date.today().isoformat()
        stunde = int(_f(cfg.get("oel_mess_stunde"), 4, 0, 23))
        if datetime.now().hour < stunde or self.oel.get("sensor_tag") == heute or len(letzte_h) < 5:
            return
        tank = _f(cfg.get("oel_tank_l"), 0)
        mess = self.oel.get("messungen") or []
        vorher = float(mess[-1][2]) if mess else None
        if vorher is not None and glatt > vorher + max(50.0, tank * 0.03):
            # Tankung erkannt: getankte Menge = Anstieg + was seit der letzten Messung verbraucht wurde (geschätzt)
            je = self._je_tag(self.oel.get("monate") or {}) or 0.0
            tage = max(0, (date.today() - date.fromisoformat(str(mess[-1][0])[:10])).days)
            getankt = round(glatt - vorher + je * tage, 0)
            self.oel.setdefault("tankungen", []).append([heute, getankt])
            self._push("vorrat", "🛢️ Tankung erkannt", f"Der Füllstand ist gestiegen – eingetragen: ca. {getankt:.0f} l. Falls die Menge laut Lieferschein anders ist, unter Haushalt › Öl korrigieren.")
        cm_med = median([w[2] for w in letzte_h if w[2] is not None]) if any(w[2] is not None for w in letzte_h) else None
        self.oel["sensor_tag"] = heute
        self._oel_messung(date.today(), round(cm_med, 1) if cm_med is not None else None, round(glatt, 0))

    def oel_verbrauch(self, tage: int) -> float | None:
        """Ø Liter je Tag in den letzten … Tagen (aus den Messungen, Tankungen herausgerechnet)."""
        mess = [m for m in (self.oel.get("messungen") or []) if len(m) >= 4]
        if len(mess) < 2:
            return None
        grenze = (date.today() - timedelta(days=tage)).isoformat()
        teil = [m for m in mess if str(m[0])[:10] >= grenze]
        if len(teil) < 2:
            return None
        verbr = sum(float(m[3] or 0) for m in teil[1:])
        n = (date.fromisoformat(str(teil[-1][0])[:10]) - date.fromisoformat(str(teil[0][0])[:10])).days
        return round(verbr / n, 1) if n >= 1 else None

    def oel_bestellen(self) -> dict[str, Any] | None:
        """Wann sollte man bestellen? Stand – Mindestmenge, geteilt durch den Verbrauch je Tag, minus Lieferzeit."""
        cfg = self.c._settings()
        st = self.oel.get("stand_l")
        tank = _f(cfg.get("oel_tank_l"), 0)
        je = self.oel_verbrauch(30) or self._je_tag(self.oel.get("monate") or {})
        if not isinstance(st, (int, float)) or not tank or not je or je <= 0.05:
            return None
        rest = max(_f(cfg.get("oel_bestell_l"), 0), tank * _f(cfg.get("oel_warn_pct"), 20) / 100)
        tage_bis_rest = (st - rest) / je
        vorlauf = _f(cfg.get("oel_bestell_tage"), 21)
        bestellen = date.today() + timedelta(days=max(0, int(tage_bis_rest - vorlauf)))
        return {"rest_l": round(rest), "je_tag": round(je, 1), "bestellen_am": bestellen.isoformat(), "in_tagen": max(0, int(tage_bis_rest - vorlauf)),
                "menge_l": round(tank * 0.95 - max(rest, st - je * vorlauf)), "leer_am": (date.today() + timedelta(days=int(st / je))).isoformat()}

    def _bestell_tick(self) -> None:
        b = self.oel_bestellen()
        if not b or b["in_tagen"] > 0:
            return
        monat = date.today().strftime("%Y-%m")
        if self._bestell_gewarnt == monat or self.oel.get("bestell_push") == monat:
            return
        self._bestell_gewarnt = monat
        self.oel["bestell_push"] = monat
        self._push("vorrat", "🛢️ Heizöl bestellen", f"Bei ca. {b['je_tag']:.0f} l/Tag ist in etwa {_f(self.c._settings().get('oel_bestell_tage'), 21):.0f} Tagen die Reserve erreicht – jetzt bestellen (ca. {b['menge_l']:.0f} l passen rein).")

    def _je_tag(self, monate: dict[str, float]) -> float | None:
        if not monate:
            return None
        letzte = sorted(monate.items())[-3:]
        tage = 0
        summe = 0.0
        heute = date.today()
        for m, v in letzte:
            j, mo = map(int, m.split("-"))
            ende = (date(j + (mo == 12), mo % 12 + 1, 1) - timedelta(days=1)).day
            tage += heute.day if (j, mo) == (heute.year, heute.month) else ende
            summe += v
        return summe / tage if tage >= 14 else None

    def oel_reicht(self) -> str | None:
        st = self.oel.get("stand_l")
        j = self._je_tag(self.oel.get("monate") or {})
        if not isinstance(st, (int, float)) or not j or j <= 0.05:
            return None
        return (date.today() + timedelta(days=int(st / j))).strftime("%d.%m.%Y")

    def _oel_auswertung(self, cfg: dict[str, Any]) -> dict[str, Any] | None:
        from .verbrauch import auswerten, perioden_aus_messungen

        try:
            return auswerten(perioden_aus_messungen(self.oel.get("messungen") or []), preis=_f(cfg.get("oelpreis"), 1.0), kwh_je=10.0,
                             temps=self.temps, gradtage_jahr=self.gradtage_jahr())
        except Exception:  # noqa: BLE001
            return None

    def _tank_info(self, cfg: dict[str, Any]) -> dict[str, Any] | None:
        from .oeltank import hoehe_max, oeltank_pruefen, voll_je

        try:
            t = oeltank_pruefen(cfg.get("oeltank") or {})
        except vol.Invalid:
            return None
        return {**t, "hmax": hoehe_max(t), "voll_je": round(voll_je(t), 0)}

    def vorrat_anzeige(self) -> dict[str, Any]:
        cfg = self.c._settings()
        tank = _f(cfg.get("oel_tank_l"), 0)
        st = self.oel.get("stand_l")
        oel_tag = self._je_tag(self.oel.get("monate") or {})
        holz_tag = self._je_tag(self.holz.get("monate") or {})
        hs = self.holz.get("ster")
        return {
            "oel": {
                "aktiv": tank > 0, "tank_l": tank, "stand_l": round(st, 0) if isinstance(st, (int, float)) else None,
                "pct": round(st / tank * 100, 0) if tank and isinstance(st, (int, float)) else None,
                "je_monat": round(oel_tag * 30.4, 0) if oel_tag else None, "reicht": self.oel_reicht(),
                "monate": sorted((self.oel.get("monate") or {}).items())[-13:], "tankungen": (self.oel.get("tankungen") or [])[-40:][::-1],
                "datum": self.oel.get("datum"), "sensor": bool(self.c.ent("oel_fuellstand") or self.c.ent("oel_abstand")),
                "sensor_cm": self.oel.get("sensor_cm"), "sensor_l": self.oel.get("sensor_l"), "sensor_tag": self.oel.get("sensor_tag"),
                "je_tag_7": self.oel_verbrauch(7), "je_tag_30": self.oel_verbrauch(30), "bestellen": self.oel_bestellen(),
                "messungen": (self.oel.get("messungen") or [])[-60:][::-1], "faktor": self.oel.get("faktor"),
                "tank": self._tank_info(cfg),
                "auswertung": self._oel_auswertung(cfg),
                "kosten_monat": round(oel_tag * 30.4 * _f(cfg.get("oelpreis"), 1.0), 0) if oel_tag else None,
            },
            "holz": {
                "aktiv": bool(_f(cfg.get("holz_aktiv"), 0)), "ster": round(hs, 2) if isinstance(hs, (int, float)) else None,
                "je_monat": round(holz_tag * 30.4, 2) if holz_tag else None,
                "reicht": (date.today() + timedelta(days=int(hs / holz_tag))).strftime("%d.%m.%Y") if holz_tag and isinstance(hs, (int, float)) and holz_tag > 0.001 else None,
                "monate": sorted((self.holz.get("monate") or {}).items())[-13:], "zaehler": bool(self.c.ent("kamin_waerme")),
                "datum": self.holz.get("datum"),
            },
        }

    # ============================================================ Wartung
    def wartung_anzeige(self) -> list[dict[str, Any]]:
        heute = date.today()
        out = []
        for w in self.cfg()["wartung"]:
            faellig = (date.fromisoformat(w["zuletzt"]) + timedelta(days=w["tage"])) if w["zuletzt"] else None
            out.append({**w, "faellig": faellig.isoformat() if faellig else None, "in_tagen": (faellig - heute).days if faellig else None})
        out.sort(key=lambda x: (x["in_tagen"] is None, x["in_tagen"] if x["in_tagen"] is not None else 0))
        return out

    def _wartung_tick(self) -> None:
        heute = date.today().isoformat()
        if self._wartung_tag == heute or datetime.now().hour < 9:
            return
        self._wartung_tag = heute
        if not _f(self.c.cfg("wartung_push"), 1):
            return
        faellig = [w for w in self.wartung_anzeige() if w["in_tagen"] is not None and w["in_tagen"] in (7, 0, -7, -30)]
        for w in faellig:
            t = w["in_tagen"]
            self._push("wartung", f"🔧 {w['name']}", "ist heute fällig." if t == 0 else (f"ist in {t} Tagen fällig." if t > 0 else f"ist seit {-t} Tagen überfällig."))

    # ============================================================ Warmwasser-Hygiene
    def ww_soll(self, normal: float) -> float:
        """Soll-Temperatur Warmwasser: während der Hygiene-Ladung die Hygiene-Temperatur."""
        if self.hyg.get("aktiv"):
            return max(normal, _f(self.c.cfg("ww_hyg_temp"), 60))
        return normal

    def _hyg_tick(self) -> None:
        c = self.c
        cfg = c._settings()
        if not _f(cfg.get("ww_hyg_aktiv"), 0) or not c.ent("ww_temp") or (getattr(c, "urlaub", None) and c.urlaub.aktiv):
            self.hyg["aktiv"] = False
            return
        jetzt = datetime.now()
        temp = c.f("ww_temp")
        ziel = _f(cfg.get("ww_hyg_temp"), 60)
        tage = int(_f(cfg.get("ww_hyg_tage"), 7, 1, 30))
        letzte = self.hyg.get("letzte")
        faellig = not letzte or (date.today() - date.fromisoformat(letzte)).days >= tage
        if self.hyg.get("aktiv"):
            if temp is not None and temp >= ziel - 0.5:
                self._hyg_erreicht = self._hyg_erreicht or time.monotonic()
                if time.monotonic() - self._hyg_erreicht >= _f(cfg.get("ww_hyg_min"), 15) * 60:
                    self.hyg.update(aktiv=False, letzte=date.today().isoformat())
                    log = self.hyg.setdefault("log", [])
                    log.append({"datum": date.today().isoformat(), "uhr": jetzt.strftime("%H:%M"), "temp": round(temp, 1), "sonne": bool((c.f("pv") or 0) > 0)})
                    self.hyg["log"] = log[-30:]
                    self._hyg_erreicht = None
                    c.save()
            else:
                self._hyg_erreicht = None
            if jetzt.hour >= int(_f(cfg.get("ww_hyg_bis"), 18)) and self.hyg.get("aktiv"):
                self.hyg["aktiv"] = False  # morgen weiter versuchen
                c.save()
            return
        if not faellig or not (int(_f(cfg.get("ww_hyg_ab"), 10)) <= jetzt.hour < int(_f(cfg.get("ww_hyg_bis"), 18))):
            if letzte and (date.today() - date.fromisoformat(letzte)).days >= tage + 3 and not self.hyg.get("gewarnt") == date.today().isoformat() and jetzt.hour == 19:
                self.hyg["gewarnt"] = date.today().isoformat()
                self._push("hygiene", "🚿 Warmwasser-Hygiene überfällig", f"Seit {(date.today() - date.fromisoformat(letzte)).days} Tagen nicht auf {ziel:.0f} °C – Sonne hat nicht gereicht. Bitte einmal von Hand aufheizen.")
            return
        # starten: bei Sonne oder spätestens 3 h vor Fensterende
        sonne = (c.f("pv") or 0) + (c.total_power() if not c.kuehler() else 0) > 1000
        spaet = jetzt.hour >= int(_f(cfg.get("ww_hyg_bis"), 18)) - 3
        if sonne or (spaet and not _f(cfg.get("ww_hyg_nur_sonne"), 0)):
            self.hyg["aktiv"] = True
            self.hyg["start"] = jetzt.isoformat(timespec="minutes")
            c.save()

    def hyg_jetzt(self) -> None:
        self.hyg["aktiv"] = True
        self.hyg["start"] = datetime.now().isoformat(timespec="minutes")
        self.c.save()

    def hyg_anzeige(self) -> dict[str, Any]:
        cfg = self.c._settings()
        letzte = self.hyg.get("letzte")
        tage = int(_f(cfg.get("ww_hyg_tage"), 7, 1, 30))
        return {
            "aktiv": bool(_f(cfg.get("ww_hyg_aktiv"), 0)), "laeuft": bool(self.hyg.get("aktiv")), "letzte": letzte,
            "naechste": (date.fromisoformat(letzte) + timedelta(days=tage)).isoformat() if letzte else None,
            "log": list(reversed(self.hyg.get("log") or []))[:10], "temp": self.c.f("ww_temp") if self.c.ent("ww_temp") else None,
            "ziel": _f(cfg.get("ww_hyg_temp"), 60),
        }

    # ============================================================ Heizkreis
    def heizkreis(self) -> dict[str, Any]:
        """Vorlauf, Rücklauf, Spreizung und – mit Durchfluss – Wärmeleistung zu den Heizkörpern."""
        c = self.c
        puffer = c.handb.puffer_im_system() if hasattr(c, "handb") else None
        vl = c.f("heiz_vorlauf") if c.ent("heiz_vorlauf") else None
        if vl is None and puffer and c.ent("puffer_heiz_vorlauf"):
            vl = c.f("puffer_heiz_vorlauf")
        rl = c.f("heiz_ruecklauf") if c.ent("heiz_ruecklauf") else None
        if rl is None and puffer and c.ent("oel_ruecklauf"):
            rl = c.f("oel_ruecklauf")  # Ventil auf Puffer: Rücklauf Heizung = Heizkörper → Puffer
        pumpe = c.s("zirkpumpe") == "on" if c.ent("zirkpumpe") else None
        fluss = None
        if c.ent("heiz_durchfluss"):
            v = c.f("heiz_durchfluss")
            if v is not None:
                unit = str(c.attr("heiz_durchfluss", "unit_of_measurement") or "").lower()
                fluss = v * 60 if "min" in unit else (v * 1000 if "m³" in unit or "m3" in unit else v)
        elif _f(c.cfg("heiz_durchfluss_lh"), 0) > 0 and pumpe:
            fluss = _f(c.cfg("heiz_durchfluss_lh"), 0)
        kw = None
        if vl is not None and rl is not None and fluss is not None and pumpe is not False:
            kw = max(0.0, fluss * 1.163 * (vl - rl) / 1000)
        return {
            "vorlauf": vl, "ruecklauf": rl, "spreizung": round(vl - rl, 1) if vl is not None and rl is not None else None,
            "puffer_vorlauf": c.f("puffer_heiz_vorlauf") if c.ent("puffer_heiz_vorlauf") else None,
            "pumpe": pumpe, "fluss_lh": round(fluss, 0) if fluss is not None else None,
            "kw": round(kw, 2) if kw is not None else None, "quelle": "puffer" if puffer else ("kessel" if puffer is False else None),
            "heute_kwh": round(self.heiz.get("kwh", 0.0), 1) if self.heiz.get("tag") == date.today().isoformat() else 0.0,
            "gestern_kwh": self.heiz.get("gestern_kwh"),
        }

    def heiz_kw(self) -> float | None:
        """Gemessene Heizleistung oder None (für das Lernen des Wärmebedarfs)."""
        return self.heizkreis().get("kw")

    def _heiz_tick(self) -> None:
        mono = time.monotonic()
        dt_h = (mono - self._heiz_mono) / 3600 if self._heiz_mono is not None else 0.0
        self._heiz_mono = mono
        heute = date.today().isoformat()
        if self.heiz.get("tag") != heute:
            if self.heiz.get("tag") and self.heiz.get("h_mess", 0) >= 22:
                self.heiz["gestern_kwh"] = round(self.heiz.get("kwh", 0.0), 1)
            self.heiz.update(tag=heute, kwh=0.0, h=0.0, h_mess=0.0)
        if not 0 < dt_h < 0.1:
            return
        kw = self.heiz_kw()
        self.heiz["h"] = self.heiz.get("h", 0.0) + dt_h
        if kw is not None:
            self.heiz["kwh"] = self.heiz.get("kwh", 0.0) + kw * dt_h
            self.heiz["h_mess"] = self.heiz.get("h_mess", 0.0) + dt_h

    # ============================================================ Takt
    async def tick(self) -> None:
        if not self._temps_geladen:
            self._temps_geladen = True
            try:
                await self.temps_nachladen()
            except Exception:  # noqa: BLE001
                pass
        for f in (self._temp_tick, self._zaehler_tick, self._vorrat_tick, self._bestell_tick, self._wartung_tick, self._hyg_tick, self._heiz_tick, self.c.raeume.klima_tick):
            try:
                f()
            except Exception:  # noqa: BLE001
                pass
        try:
            await self._geraete_tick()
        except Exception:  # noqa: BLE001
            pass

    def anzeige(self) -> dict[str, Any]:
        jetzt = time.time()
        geraete = []
        for g in self.cfg()["geraete"]:
            p = self.plan.get(g["id"])
            geraete.append({**g, "plan": {**p, "in_min": round((p["start"] - jetzt) / 60)} if p else None})
        return {
            "geraete": geraete,
            "zaehler": self.zaehler_anzeige(),
            "vorrat": self.vorrat_anzeige(),
            "wartung": self.wartung_anzeige(),
            "hygiene": self.hyg_anzeige(),
            "heizkreis": self.heizkreis(),
            "vorschlaege": [{"name": n, "tage": t} for n, t in WARTUNG_VORSCHLAG],
            "strom": self.c.strom.anzeige() if hasattr(self.c, "strom") else None,
            "urlaub": self.c.urlaub.anzeige() if hasattr(self.c, "urlaub") else None,
        }
