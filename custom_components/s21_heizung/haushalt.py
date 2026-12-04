"""Haushalt: Geräte-Planer, Zählerstände & Abschlag, Öl & Holz, Wartungskalender,
Warmwasser-Hygiene und Heizkreis-Messung."""

from __future__ import annotations

import re
import time
from datetime import date, datetime, timedelta, timezone
from typing import Any

import voluptuous as vol

MAX_GERAETE = 12
MAX_ZAEHLER = 12
MAX_WARTUNG = 40
ARTEN = ("strom", "wasser", "gas", "oel", "holz", "waerme", "sonstiges")
EINHEIT = {"strom": "kWh", "wasser": "m³", "gas": "m³", "oel": "l", "holz": "Ster", "waerme": "kWh", "sonstiges": ""}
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

    def laden(self, d: dict[str, Any] | None) -> None:
        d = d or {}
        self.plan = {k: v for k, v in (d.get("plan") or {}).items() if isinstance(v, dict)}
        self.ablesungen = {k: [a for a in v if isinstance(a, list)][-400:] for k, v in (d.get("ablesungen") or {}).items() if isinstance(v, list)}
        self.oel = dict(d.get("oel") or {})
        self.holz = dict(d.get("holz") or {})
        self.hyg = dict(d.get("hyg") or {})
        self.heiz = {**self.heiz, **(d.get("heiz") or {})}

    def daten(self) -> dict[str, Any]:
        return {"plan": self.plan, "ablesungen": self.ablesungen, "oel": self.oel, "holz": self.holz, "hyg": self.hyg, "heiz": self.heiz}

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
            e: dict[str, Any] = {**z, "ablesungen": abl[-24:], "anzahl": len(abl), "hoch": h}
            if h and z["preis"] > 0:
                kosten = h["jahr"] * z["preis"] + z["grund_jahr"]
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
        return out

    # ============================================================ Öl & Holz
    def oel_setzen(self, liter: float, getankt: float = 0.0) -> None:
        cfg = self.c._settings()
        tank = _f(cfg.get("oel_tank_l"), 0)
        if getankt > 0:
            self.oel["stand_l"] = min(tank or 1e9, _f(self.oel.get("stand_l"), 0) + getankt)
            self.oel.setdefault("tankungen", []).append([date.today().isoformat(), round(getankt, 0)])
            self.oel["tankungen"] = self.oel["tankungen"][-20:]
            self.oel["getankt_seit"] = _f(self.oel.get("getankt_seit"), 0) + getankt
        else:
            self.oel["stand_l"] = max(0.0, liter)
        self.oel["datum"] = date.today().isoformat()
        self._tank_gewarnt = False
        self.c.save()

    def oel_messen(self, messwert_cm: float, tag: date | None = None) -> dict[str, Any]:
        """Peilstab/Zollstock gemessen → Liter aus der Tankform. Verbrauch seit der letzten Messung wird verbucht."""
        from .oeltank import liter, oeltank_pruefen

        cfg = oeltank_pruefen(self.c._settings().get("oeltank") or {})
        r = liter(cfg, messwert_cm)
        tag = tag or date.today()
        mess = self.oel.setdefault("messungen", [])
        vorher = mess[-1] if mess else None
        verbrauch = None
        if vorher:
            getankt = _f(self.oel.get("getankt_seit"), 0)
            verbrauch = max(0.0, float(vorher[2]) + getankt - r["liter"])
            schaetzung = _f(self.oel.get("schaetzung_seit"), 0)
            monate = self.oel.setdefault("monate", {})
            if schaetzung > 0:
                # Brenner-Schätzung ist schon verbucht – nur die Abweichung in den aktuellen Monat
                m = tag.strftime("%Y-%m")
                monate[m] = round(max(0.0, monate.get(m, 0.0) + verbrauch - schaetzung), 2)
                self.oel["faktor"] = round(verbrauch / schaetzung, 3) if schaetzung >= 20 else self.oel.get("faktor")
            else:
                # gleichmäßig auf die Tage seit der letzten Messung verteilen
                d0 = date.fromisoformat(str(vorher[0])[:10])
                tage = max(1, (tag - d0).days)
                for i in range(tage):
                    m = (d0 + timedelta(days=i + 1)).strftime("%Y-%m")
                    monate[m] = round(monate.get(m, 0.0) + verbrauch / tage, 3)
        mess.append([tag.isoformat(), round(messwert_cm, 1), r["liter"], round(verbrauch, 0) if verbrauch is not None else None])
        self.oel["messungen"] = mess[-60:]
        self.oel["stand_l"] = r["liter"]
        self.oel["datum"] = tag.isoformat()
        self.oel["getankt_seit"] = 0.0
        self.oel["schaetzung_seit"] = 0.0
        self._tank_gewarnt = False
        self.c.save()
        return r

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
            if c.ent("oel_fuellstand"):
                v = c.f("oel_fuellstand")
                if v is not None:
                    unit = str(c.attr("oel_fuellstand", "unit_of_measurement") or "")
                    liter = v / 100 * _f(cfg.get("oel_tank_l"), 0) if unit == "%" else v
                    alt = self.oel.get("stand_l")
                    if isinstance(alt, (int, float)) and alt > liter:
                        m = self.oel.setdefault("monate", {})
                        m[monat] = round(m.get(monat, 0.0) + (alt - liter), 2)
                    self.oel["stand_l"] = liter
            elif 0 < dt_h < 0.1 and cfg.get("oel_aktiv") and c.labor._oel_an() and isinstance(self.oel.get("stand_l"), (int, float)):
                l = _f(cfg.get("oel_duese_lh"), 2) * dt_h
                self.oel["stand_l"] = max(0.0, self.oel["stand_l"] - l)
                self.oel["schaetzung_seit"] = _f(self.oel.get("schaetzung_seit"), 0) + l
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
                "monate": sorted((self.oel.get("monate") or {}).items())[-13:], "tankungen": (self.oel.get("tankungen") or [])[-5:],
                "datum": self.oel.get("datum"), "sensor": bool(self.c.ent("oel_fuellstand")),
                "messungen": (self.oel.get("messungen") or [])[-12:][::-1], "faktor": self.oel.get("faktor"),
                "tank": self._tank_info(cfg),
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
        for f in (self._zaehler_tick, self._vorrat_tick, self._wartung_tick, self._hyg_tick, self._heiz_tick, self.c.raeume.klima_tick):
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
