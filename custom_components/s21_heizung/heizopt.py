"""Heizungs-Optimierer – auch ohne Miner nutzbar.

- Vorlauf so niedrig wie möglich (aus Ventilöffnung und erreichter Raumtemperatur)
- Takt-Analyse mit Ursachen, JAZ-/Abtau-Bewertung
- Haus als Wärmespeicher (vorheizen bei Sonne, billigem Strom oder der wärmsten Stunde)
- Hydraulischer Abgleich: Hinweise je Raum
- Heizen nach Anwesenheit (Räume nur warm, wenn ihre Personen da sind)
- Fenster-offen-Erkennung ohne Kontakt (Temperatursturz)
- Experiment: lohnt die Nachtabsenkung? (Woche mit / Woche ohne, normiert auf Gradtage)
- Gebäude-Steckbrief (Wärmeverlust W/K, Heizlast, Dimensionierung, Sanierung, Wärmepreise)
- Komfort- und Kostenbericht je Raum
Eingehängt in die Raumregelung (raeume.py: soll() und fenster_offen()).
"""

from __future__ import annotations

import logging
import math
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

# Monatsmittel der Außentemperatur eines typischen Jahres in Deutschland (°C, DWD-Klimamittel 1991–2020, gerundet)
TYPJAHR = (0.9, 1.6, 4.9, 9.0, 13.1, 16.4, 18.3, 17.9, 14.0, 9.5, 5.0, 1.9)
MONATSTAGE = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
SANIERUNG = (("Dach/oberste Geschossdecke dämmen", 0.15), ("Neue Fenster (3-fach)", 0.12), ("Fassade dämmen", 0.25), ("Kellerdecke dämmen", 0.07))
VENTIL_ATTR = ("valve_position", "pi_heating_demand", "heating_demand", "valve", "position", "load_estimate")


def _f(v: Any, d: float | None = 0.0) -> float | None:
    try:
        x = float(v)
        return x if math.isfinite(x) else d
    except (TypeError, ValueError):
        return d


def _de(x: float, n: int = 1) -> str:
    """Zahl mit deutschem Komma."""
    return f"{x:.{n}f}".replace(".", ",")


def _dg(x: float) -> str:
    return f"{x:g}".replace(".", ",")


def heizopt_pruefen(val: Any) -> dict[str, Any]:
    if not isinstance(val, dict):
        raise vol.Invalid("heizopt muss ein Objekt sein")
    pr = {}
    for rid, pers in (val.get("praesenz") or {}).items() if isinstance(val.get("praesenz"), dict) else []:
        liste = [str(p)[:40] for p in (pers or []) if str(p).strip()][:10]
        if liste:
            pr[str(rid)[:40]] = liste
    return {
        "vl_auto": bool(val.get("vl_auto", False)),
        "vl_entity": str(val.get("vl_entity") or "")[:120],
        "vl_schritt": max(0.5, min(3.0, _f(val.get("vl_schritt"), 1.0))),
        "vl_min": _f(val.get("vl_min"), None),
        "vl_max": _f(val.get("vl_max"), None),
        "speicher": bool(val.get("speicher", False)),
        "speicher_plus": max(0.2, min(2.0, _f(val.get("speicher_plus"), 0.5))),
        "speicher_pv_w": max(0.0, min(20000.0, _f(val.get("speicher_pv_w"), 1500.0))),
        "praesenz": pr,
        "fenster_auto": bool(val.get("fenster_auto", True)),
        "fenster_abfall": max(0.3, min(3.0, _f(val.get("fenster_abfall"), 0.8))),
        "fenster_min": max(5, min(60, int(_f(val.get("fenster_min"), 15)))),
        "normtemp": max(-25.0, min(0.0, _f(val.get("normtemp"), -12.0))),
        "innen": max(15.0, min(24.0, _f(val.get("innen"), 20.0))),
        "zaehler": str(val.get("zaehler") or "")[:120],
        "zaehler_faktor": max(0.001, min(100.0, _f(val.get("zaehler_faktor"), 1.0))),
        "bericht": bool(val.get("bericht", True)),
    }


class Heizopt:
    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.tage: dict[str, dict[str, Any]] = {}
        self.fenster_v: dict[str, float] = {}
        self._temp_hist: dict[str, list[tuple[float, float]]] = {}
        self._fenster_tief: dict[str, float] = {}
        self._fenster_pause: dict[str, float] = {}
        self._fenster_extra: dict[str, float] = {}  # gelernt je Raum (K), aus „war nicht offen“
        self.exp: dict[str, Any] = {}
        self.vl: dict[str, Any] = {"verlauf": []}
        self._bericht_monat = ""
        self._at = -1e9
        self._zaehler_alt: tuple[float, float] | None = None
        self.hinweise: list[dict[str, Any]] = []

    # ------------------------------------------------------------ Speicher
    def laden(self, d: dict[str, Any] | None) -> None:
        d = d or {}
        self.tage = {str(k): dict(v) for k, v in (d.get("tage") or {}).items() if isinstance(v, dict)}
        self.exp = dict(d.get("exp") or {})
        self.vl = dict(d.get("vl") or {"verlauf": []})
        self._bericht_monat = str(d.get("bericht_monat") or "")
        self._fenster_extra = {str(k): float(v) for k, v in (d.get("fenster_extra") or {}).items() if isinstance(v, (int, float))}

    def daten(self) -> dict[str, Any]:
        tage = dict(sorted(self.tage.items())[-400:])
        # Raum-Statistik nur 62 Tage aufheben
        grenze = (date.today() - timedelta(days=62)).isoformat()
        for k, v in tage.items():
            if k < grenze:
                v.pop("raum", None)
        return {"tage": tage, "exp": self.exp, "vl": {**self.vl, "verlauf": (self.vl.get("verlauf") or [])[-30:]}, "bericht_monat": self._bericht_monat, "fenster_extra": self._fenster_extra}

    def cfg(self) -> dict[str, Any]:
        try:
            return heizopt_pruefen(self.c._settings().get("heizopt") or {})
        except vol.Invalid:
            return heizopt_pruefen({})

    def _raeume(self) -> list[dict[str, Any]]:
        r = getattr(self.c, "raeume", None)
        if r is None:
            return []
        try:
            return r.cfg()["liste"]
        except Exception:  # noqa: BLE001
            return []

    def _st(self, eid: str) -> Any:
        return self.c.hass.states.get(eid) if eid else None

    # ------------------------------------------------------------ Messen je Raum
    def ventil(self, r: dict[str, Any]) -> float | None:
        """Ventilöffnung 0–100 % aus den Thermostaten (Attribut) – sonst 100 bei „heizt“, 0 sonst."""
        werte = []
        for eid in r.get("thermostate") or []:
            st = self._st(eid)
            if st is None or st.state in ("unavailable", "unknown"):
                continue
            v = next((_f(st.attributes.get(a), None) for a in VENTIL_ATTR if st.attributes.get(a) is not None), None)
            if v is None:
                act = st.attributes.get("hvac_action")
                if act is None:
                    continue
                v = 100.0 if act == "heating" else 0.0
            werte.append(max(0.0, min(100.0, v)))
        return sum(werte) / len(werte) if werte else None

    def _ist_soll(self, r: dict[str, Any]) -> tuple[float | None, float | None]:
        rr = self.c.raeume
        ist = rr.lern_ist(r)
        soll = None
        for eid in r.get("thermostate") or []:
            st = self._st(eid)
            if st is not None and st.attributes.get("temperature") is not None:
                soll = _f(st.attributes.get("temperature"), None)
                break
        return ist, soll

    def tick(self) -> None:
        jetzt = time.time()
        self._fenster_pruefen(jetzt)
        if time.monotonic() - self._at < 60:
            return
        dt_min = min(5.0, (time.monotonic() - self._at) / 60) if self._at > 0 else 1.0
        self._at = time.monotonic()
        from homeassistant.util import dt as dt_util

        n = dt_util.now()
        tag = self.tage.setdefault(n.date().isoformat(), {})
        a = self.c.aussen()
        if a is not None:
            tag["a_sum"] = tag.get("a_sum", 0.0) + a * dt_min
            tag["a_min"] = tag.get("a_min", 0.0) + dt_min
        self._zaehler(tag)
        raum = tag.setdefault("raum", {})
        for r in self._raeume():
            if r.get("modus") == "aus":
                continue
            ist, soll = self._ist_soll(r)
            v = self.ventil(r)
            x = raum.setdefault(r["id"], {})
            if ist is not None:
                x["ist"] = x.get("ist", 0.0) + ist * dt_min
                x["n"] = x.get("n", 0.0) + dt_min
            if soll is not None and ist is not None:
                x["soll"] = x.get("soll", 0.0) + soll * dt_min
                x["ns"] = x.get("ns", 0.0) + dt_min
                if ist < soll - 1.0:
                    x["kalt"] = x.get("kalt", 0.0) + dt_min
                elif ist > soll + 1.0:
                    x["warm"] = x.get("warm", 0.0) + dt_min
                if soll >= 19.0:  # Komfortzeit: wird die Temperatur erreicht?
                    x["komf"] = x.get("komf", 0.0) + dt_min
                    if ist >= soll - 0.5:
                        x["erreicht"] = x.get("erreicht", 0.0) + dt_min
            if v is not None:
                x["v"] = x.get("v", 0.0) + v * dt_min
                x["nv"] = x.get("nv", 0.0) + dt_min
                if v > 5:
                    x["heiz"] = x.get("heiz", 0.0) + dt_min
        self._experiment(n)
        self._vorlauf_auto(n)
        self._monatsbericht(n)

    def _zaehler(self, tag: dict[str, Any]) -> None:
        """Wärme-/Gaszähler (optional): Tagesverbrauch in kWh."""
        cfg = self.cfg()
        if not cfg["zaehler"]:
            return
        st = self._st(cfg["zaehler"])
        v = _f(st.state, None) if st else None
        if v is None:
            return
        if self._zaehler_alt is not None and v >= self._zaehler_alt[0] and v - self._zaehler_alt[0] < 500:
            tag["kwh_z"] = round(tag.get("kwh_z", 0.0) + (v - self._zaehler_alt[0]) * cfg["zaehler_faktor"], 3)
        self._zaehler_alt = (v, time.time())

    # ------------------------------------------------------------ 8 Fenster ohne Kontakt
    def _fenster_pruefen(self, jetzt: float) -> None:
        """Fenster ohne Kontakt: nur bei einem echten, gleichmäßigen Temperatursturz.

        Früher reichte „höchster Wert der letzten 6 min − jetzt ≥ Schwelle“ – dadurch lösten Messsprünge, ein kurzer
        Ausreißer nach oben oder das Abkühlen des Thermostat-Fühlers nach dem Schließen des Ventils aus. Jetzt:
        - Vergleich mit dem Median vor 3–6 min (ein einzelner Ausreißer zählt nicht),
        - mindestens 3 Messwerte über ≥ 3 min, der Abfall verteilt sich (kein einzelner Sprung ≥ 70 %),
        - nur wenn es draußen mindestens 5 K kälter ist als drinnen,
        - ohne Raumfühler (nur Thermostat-Temperatur) +0,5 K Schwelle, und nicht, solange der Raum über dem Soll lag,
        - je Raum gelernt: jedes „war nicht offen“ macht die Erkennung dort 0,3 K unempfindlicher,
        - endet von selbst, sobald die Temperatur wieder um 0,3 K steigt (Fenster zu – oder war gar nicht offen).
        """
        cfg = self.cfg()
        if not cfg["fenster_auto"]:
            self.fenster_v.clear()
            return
        try:
            aussen = self.c.aussen()
        except Exception:  # noqa: BLE001
            aussen = None
        for r in self._raeume():
            rid = r["id"]
            if r.get("fenster"):
                self.fenster_v.pop(rid, None)
                continue  # echter Kontakt vorhanden
            ist = self.c.raeume.lern_ist(r)
            if ist is None:
                continue
            h = [x for x in self._temp_hist.get(rid, []) if jetzt - x[0] <= 420]
            if not h or abs(h[-1][1] - ist) >= 0.05 or jetzt - h[-1][0] >= 60:
                h.append((jetzt, ist))
            self._temp_hist[rid] = h
            # läuft gerade eine Vermutung: endet, sobald es wieder wärmer wird
            if self.fenster_v.get(rid, 0) > jetzt:
                tief = min(ist, self._fenster_tief.get(rid, ist))
                self._fenster_tief[rid] = tief
                if ist - tief >= 0.3:
                    self.fenster_v.pop(rid, None)
                continue
            self._fenster_tief.pop(rid, None)
            if jetzt < self._fenster_pause.get(rid, 0):
                continue
            alt = sorted(x[1] for x in h if 180 <= jetzt - x[0] <= 360)
            if len(h) < 3 or not alt or jetzt - h[0][0] < 180:
                continue
            vorher = alt[len(alt) // 2]
            abfall = vorher - ist
            schwelle = cfg["fenster_abfall"] + float(self._fenster_extra.get(rid, 0.0))
            quelle = self.c.raeume.quelle(r) if hasattr(self.c.raeume, "quelle") else "fuehler"
            if quelle != "fuehler":
                schwelle += 0.5
                _ist, soll = self._ist_soll(r)
                if soll is not None and vorher > soll + 0.3:
                    continue  # Thermostat-Fühler kühlt nach dem Schließen ab – kein Fenster
            if abfall < schwelle:
                continue
            if aussen is not None and aussen > ist - 5:
                continue  # draußen kaum kälter – ein offenes Fenster würde nicht so schnell abkühlen
            neu = [x[1] for x in h if jetzt - x[0] <= 360]
            schritte = [max(0.0, a - b) for a, b in zip(neu, neu[1:])]
            if not schritte or max(schritte) >= 0.7 * abfall:
                continue  # ein einzelner Sprung: Messfehler oder Fühlerwechsel
            self.fenster_v[rid] = jetzt + cfg["fenster_min"] * 60
            self._fenster_tief[rid] = ist
            ereignisse = _ere()

            ereignisse.merken("heizung", f"{r['name']}: Fenster offen? (vermutet)", f"{_de(vorher)} → {_de(ist)} °C in wenigen Minuten", "fenster_vermutet")
            self._hinweis("fenster", f"{r['name']}: Temperatur fällt schnell ({_de(vorher)} → {_de(ist)} °C) – Fenster offen? Heizung {cfg['fenster_min']} min aus.")

    def fenster_nicht_offen(self, rid: str) -> None:
        """Rückmeldung „war nicht offen“: sofort beenden, 2 h Ruhe in dem Raum und dort künftig 0,3 K unempfindlicher."""
        self.fenster_v.pop(rid, None)
        self._fenster_tief.pop(rid, None)
        self._fenster_pause[rid] = time.time() + 2 * 3600
        self._fenster_extra[rid] = round(min(1.5, float(self._fenster_extra.get(rid, 0.0)) + 0.3), 2)
        self.c.save()

    def fenster_virtuell(self, rid: str) -> bool:
        return self.fenster_v.get(rid, 0) > time.time()

    def _hinweis(self, art: str, text: str) -> None:
        self.hinweise = ([{"t": time.time(), "art": art, "text": text}] + self.hinweise)[:30]
        if art != "fenster":
            ereignisse = _ere()

            ereignisse.merken("heizung", text, art)

    # ------------------------------------------------------------ Hook in die Raumregelung
    def anpassen(self, r: dict[str, Any], soll: float, grund: str, komfort: bool | None, jetzt: datetime) -> tuple[float, str]:
        cfg = self.cfg()
        # Kalender (Urlaub, Gäste, Homeoffice …)
        kal = getattr(self.c, "kalender", None)
        if kal is not None:
            try:
                komfort_temp = max([p["temp"] for p in r.get("plan") or []] or [soll])
                soll2, grund2 = kal.anpassen(r, soll, grund, komfort_temp)
                if grund2 != grund:
                    return soll2, grund2
            except Exception:  # noqa: BLE001
                pass
        # 9 Experiment „ohne Nachtabsenkung“
        if self.exp.get("aktiv") and self.exp.get("phase") == "ohne" and komfort is False and r.get("modus") == "auto":
            k = max([p["temp"] for p in r.get("plan") or []] or [soll])
            if k > soll:
                soll, grund = k, "Test: Woche ohne Nachtabsenkung"
        # 7 Heizen nach Anwesenheit
        pers = cfg["praesenz"].get(r["id"])
        if pers and r.get("modus") == "auto":
            z = getattr(self.c, "zentrale", None)
            if z is not None:
                da = {p["id"] for p in z.personen() if p["zuhause"]}
                namen = {p["id"]: p["name"] for p in z.personen()}
                if not da.intersection(pers):
                    eco = float(r.get("eco") or 18)
                    if soll > eco:
                        return eco, f"niemand da ({', '.join(namen.get(p, p) for p in pers)}) – {eco:.0f} °C".replace(".", ",")
        # Sonnengewinn (gelernt)
        sp = getattr(self.c, "sparen", None)
        if sp is not None:
            try:
                soll, grund = sp.anpassen(r, soll, grund, komfort, jetzt)
            except Exception:  # noqa: BLE001
                pass
        # 5 Haus als Wärmespeicher
        if cfg["speicher"] and r.get("modus") == "auto" and soll >= float(r.get("eco") or 18):
            plus, warum = self.speicher_plus(cfg)
            if plus > 0:
                soll, grund = soll + plus, f"{grund} +{_de(plus)} K Wärme speichern ({warum})"
        return soll, grund

    def speicher_plus(self, cfg: dict[str, Any] | None = None) -> tuple[float, str]:
        """Jetzt etwas vorheizen? Bei PV-Überschuss, sehr günstigem Strom (Wärmepumpe) oder zur wärmsten Stunde."""
        cfg = cfg or self.cfg()
        c = self.c
        from homeassistant.util import dt as dt_util

        n = dt_util.now()
        if not (8 <= n.hour < 18):
            return 0.0, ""
        hk = getattr(c, "haus", None)
        a = c.aussen()
        if hk is not None and a is not None and (hk.kwh_tag(a) or 1) <= 0:
            return 0.0, ""  # über der Heizgrenze
        ueb = c.f("pv") if c.ent("pv") else None
        if ueb is not None and ueb >= cfg["speicher_pv_w"]:
            return cfg["speicher_plus"], "Sonne"
        wp = str(c.cfg("kessel") or "") == "wp" or bool(c.cfg("wp_puffer"))
        if wp and c.preise:
            heute = sorted((t, p) for t, p in c.preise.items() if t.date() == n.date())
            if len(heute) >= 12:
                jetzt_p = next((p for t, p in heute if t <= n < t + timedelta(hours=1)), None)
                billig = sorted(p for _t, p in heute)[: max(3, len(heute) // 6)]
                if jetzt_p is not None and jetzt_p <= billig[-1]:
                    return cfg["speicher_plus"], "günstiger Strom"
        if wp and 12 <= n.hour < 16:
            try:
                plan = (getattr(c.strat, "plan", None) or [{}])[0]
                if a is not None and plan.get("tmax") is not None and a >= float(plan["tmax"]) - 1.5:
                    return cfg["speicher_plus"], "wärmste Stunde – bester COP"
            except Exception:  # noqa: BLE001
                pass
        return 0.0, ""

    # ------------------------------------------------------------ Auswertungen
    def _raum_stat(self, tage: int = 3) -> dict[str, dict[str, float]]:
        out: dict[str, dict[str, float]] = {}
        for d in sorted(self.tage)[-tage:]:
            for rid, x in (self.tage[d].get("raum") or {}).items():
                y = out.setdefault(rid, {})
                for k, v in x.items():
                    y[k] = y.get(k, 0.0) + float(v)
        return out

    def vorlauf(self) -> dict[str, Any]:
        """2: Kann der Vorlauf runter? Aus Ventilöffnung und erreichter Komforttemperatur der letzten 3 Tage."""
        st = self._raum_stat(3)
        namen = {r["id"]: r["name"] for r in self._raeume()}
        raeume = []
        for rid, x in st.items():
            if rid not in namen or x.get("komf", 0) < 120:
                continue
            ventil = x["v"] / x["nv"] if x.get("nv") else None
            erreicht = x.get("erreicht", 0.0) / x["komf"] * 100
            raeume.append({"id": rid, "name": namen[rid], "ventil": round(ventil) if ventil is not None else None, "erreicht": round(erreicht)})
        if len(raeume) < 1:
            return {"ok": False, "grund": "Noch zu wenig Daten – nach 1–3 Tagen mit Räumen und Thermostaten gibt es eine Empfehlung.", "raeume": []}
        mit_v = [r for r in raeume if r["ventil"] is not None]
        kalt = [r for r in raeume if r["erreicht"] < 85]
        kalt_offen = [r for r in kalt if r["ventil"] is None or r["ventil"] >= 80]
        max_v = max((r["ventil"] for r in mit_v), default=None)
        if kalt_offen and ((len(kalt_offen) >= 2 and len(kalt_offen) * 2 >= len(raeume)) or len(raeume) == 1):
            emp, text = +1, f"Mehrere Räume werden trotz offener Ventile nicht warm ({', '.join(r['name'] for r in kalt_offen)}) – Vorlauf etwas höher."
        elif kalt_offen:
            emp, text = 0, f"Nur {', '.join(r['name'] for r in kalt_offen)} wird nicht warm, obwohl das Ventil offen ist – eher ein Abgleich-Thema als die Heizkurve (siehe Abgleich)."
        elif max_v is not None and max_v < 65 and not kalt:
            emp, text = -1, f"Alle Räume werden warm und kein Ventil ist mehr als {max_v:.0f} % offen – der Vorlauf kann runter. Jedes Grad weniger spart bei der Wärmepumpe etwa 2–3 %."
        elif max_v is None and not kalt:
            emp, text = 0, "Alle Räume werden warm. Die Thermostate melden keine Ventilöffnung – für eine Empfehlung „runter“ fehlt die Angabe."
        else:
            emp, text = 0, "Passt: Der am stärksten geöffnete Raum braucht den Vorlauf gerade so."
        return {"ok": True, "empfehlung": emp, "text": text, "raeume": sorted(raeume, key=lambda r: -(r["ventil"] or 0)), "auto": self.cfg()["vl_auto"], "verlauf": (self.vl.get("verlauf") or [])[-10:]}

    def _vorlauf_auto(self, n: datetime) -> None:
        cfg = self.cfg()
        if not cfg["vl_auto"] or not cfg["vl_entity"] or n.hour != 14:
            return
        if time.time() - float(self.vl.get("zuletzt") or 0) < 48 * 3600:
            return
        v = self.vorlauf()
        if not v.get("ok") or not v.get("empfehlung"):
            return
        alt = self.vl_basis()
        if alt is None:
            return
        neu = alt + v["empfehlung"] * cfg["vl_schritt"]
        lo, hi = self._vl_grenzen()
        neu = max(lo, min(hi, neu))
        if neu == alt:
            return
        self.vl["zuletzt"] = time.time()
        self.vl.setdefault("verlauf", []).append({"t": time.time(), "alt": alt, "neu": neu, "grund": v["text"]})
        self.vl_schreiben(basis=neu)
        self._hinweis("vorlauf", f"Heizkurve {_dg(alt)} → {_dg(neu)}: {v['text']}")
        if self.c.notifier:
            self.c.notifier._send("vorlauf", "📉 Heizkurve angepasst" if neu < alt else "📈 Heizkurve angepasst", f"{_dg(alt)} → {_dg(neu)}. {v['text']}", [], force=True)

    def _vl_ist(self) -> float | None:
        cfg = self.cfg()
        st = self._st(cfg["vl_entity"])
        if st is None:
            return None
        dom = cfg["vl_entity"].split(".")[0]
        return _f(st.attributes.get("temperature") if dom in ("climate", "water_heater") else st.state, None)

    def _vl_grenzen(self) -> tuple[float, float]:
        cfg = self.cfg()
        st = self._st(cfg["vl_entity"])
        a = st.attributes if st is not None else {}
        lo = cfg["vl_min"] if cfg["vl_min"] is not None else _f(a.get("min"), _f(a.get("min_temp"), -100))
        hi = cfg["vl_max"] if cfg["vl_max"] is not None else _f(a.get("max"), _f(a.get("max_temp"), 100))
        return float(lo), float(hi)

    def vl_basis(self) -> float | None:
        """Grundwert der Heizkurve ohne Wetter-Vorsteuerung (beim ersten Mal = jetziger Wert)."""
        if self.vl.get("basis") is None:
            ist = self._vl_ist()
            if ist is None:
                return None
            self.vl["basis"] = ist - float(self.vl.get("offset") or 0.0)
        return float(self.vl["basis"])

    def vl_schreiben(self, basis: float | None = None, offset: float | None = None) -> bool:
        """Heizkurven-Wert = Grundwert + Vorsteuerung schreiben (gemeinsam für Optimierer und Wetter-Vorsteuerung)."""
        cfg = self.cfg()
        if not cfg["vl_entity"]:
            return False
        b = self.vl_basis() if basis is None else basis
        if b is None:
            return False
        self.vl["basis"] = b
        if offset is not None:
            self.vl["offset"] = offset
        lo, hi = self._vl_grenzen()
        ziel = max(lo, min(hi, b + float(self.vl.get("offset") or 0.0)))
        ist = self._vl_ist()
        if ist is None or abs(ist - ziel) >= 0.05:
            self.c.hass.async_create_task(self._setzen(cfg["vl_entity"], ziel))
        self.c.save()
        return True

    async def _setzen(self, eid: str, wert: float) -> None:
        dom = eid.split(".")[0]
        if dom in ("climate", "water_heater"):
            await self.c.dienst(dom, "set_temperature", {"entity_id": eid, "temperature": wert}, blocking=False)
        else:
            await self.c.dienst(dom, "set_value", {"entity_id": eid, "value": wert}, blocking=False)

    def abgleich(self) -> dict[str, Any]:
        """6: Hinweise zum hydraulischen Abgleich aus Aufheizrate, Ventilöffnung und erreichter Temperatur."""
        st = self._raum_stat(7)
        lern = getattr(self.c.raeume, "lern", {}) or {}
        zeilen = []
        for r in self._raeume():
            x = st.get(r["id"], {})
            rate = _f((lern.get(r["id"]) or {}).get("rate"), None)
            ventil = x["v"] / x["nv"] if x.get("nv") else None
            erreicht = x.get("erreicht", 0.0) / x["komf"] * 100 if x.get("komf", 0) >= 120 else None
            zeilen.append({"id": r["id"], "name": r["name"], "rate": round(rate, 2) if rate else None, "ventil": round(ventil) if ventil is not None else None, "erreicht": round(erreicht) if erreicht is not None else None})
        raten = sorted(z["rate"] for z in zeilen if z["rate"])
        median = raten[len(raten) // 2] if raten else None
        for z in zeilen:
            z["urteil"], z["rat"] = "ok", ""
            if (z["erreicht"] is not None and z["erreicht"] < 85 and (z["ventil"] is None or z["ventil"] >= 75)) or (median and z["rate"] and z["rate"] < median * 0.55 and (z["ventil"] or 100) >= 70):
                z["urteil"], z["rat"] = "zu wenig", "Ventil-Voreinstellung 1–2 Stufen höher (bzw. Rücklaufverschraubung weiter auf). Heizkörper entlüften."
            elif median and z["rate"] and z["rate"] > median * 1.7 and z["ventil"] is not None and z["ventil"] < 35:
                z["urteil"], z["rat"] = "zu viel", "Ventil-Voreinstellung 1 Stufe niedriger – dann bekommen die anderen Räume mehr."
            elif z["rate"] is None and z["erreicht"] is None:
                z["urteil"] = "?"
        n_ok = sum(1 for z in zeilen if z["urteil"] in ("zu wenig", "zu viel"))
        return {"raeume": zeilen, "median": median, "text": "Kein Raum fällt auf." if not n_ok else f"{n_ok} Räume weichen deutlich ab – mit dem Abgleich kann die Heizkurve danach meist runter."}

    def takt(self) -> list[dict[str, str]]:
        """3: Warum taktet die Wärmepumpe? Ursachen aus Starts, Laufzeiten, Außentemperatur, Ventilen, Puffer."""
        s = getattr(self.c, "strat", None)
        if s is None or not getattr(s, "tage", None):
            return []
        tage = [t for _d, t in sorted(s.tage.items())[-7:] if t.get("starts")]
        if not tage:
            return []
        starts = sum(t.get("starts", 0) for t in tage) / len(tage)
        lauf = sum(_f(t.get("lauf_min")) for t in tage) / max(1, sum(t.get("starts", 0) for t in tage))
        kurz = sum(t.get("kurz", 0) for t in tage) / len(tage)
        a = [t["a_sum"] / t["a_h"] for t in tage if t.get("a_h")]
        aussen = sum(a) / len(a) if a else None
        out = []
        if starts <= 12 and lauf >= 20:
            return [{"art": "ok", "titel": f"Kein Takten: Ø {starts:.0f} Starts am Tag, {lauf:.0f} min je Lauf", "text": "So soll es sein."}]
        out.append({"art": "warn", "titel": f"Ø {starts:.0f} Starts am Tag, nur {lauf:.0f} min je Lauf ({kurz:.0f} kurze)".replace(".", ","), "text": "Ziel: höchstens 3 Starts je Stunde, Läufe von mindestens 20–30 Minuten."})
        if aussen is not None and aussen > 5:
            out.append({"art": "ursache", "titel": f"Mild draußen (Ø {aussen:.0f} °C)", "text": "Die Wärmepumpe ist in der Übergangszeit größer als der Bedarf – Heizkurve senken und Laufzeit verlängern (Hysterese/Schaltdifferenz größer, Sperrzeit nach dem Abschalten länger)."})
        st = self._raum_stat(3)
        v = [x["v"] / x["nv"] for x in st.values() if x.get("nv")]
        if v and sum(1 for y in v if y < 25) >= max(1, len(v) * 0.6):
            out.append({"art": "ursache", "titel": "Die meisten Thermostate sind fast zu", "text": "Zu wenig Abnahme: Die Wärme kommt nicht weg. 1–2 große Räume ganz ohne Raumregelung (Ventil offen, Referenzraum) lassen oder den Vorlauf senken – dann regeln die Thermostate weniger ab."})
        if self.vorlauf().get("empfehlung") == -1:
            out.append({"art": "ursache", "titel": "Vorlauf höher als nötig", "text": "Die Räume werden schnell warm, die Thermostate schließen, die Wärmepumpe schaltet ab. Heizkurve senken (siehe „Vorlauf“)."})
        if self.c.cfg("wp_puffer") and float(self.c.cfg("puffer_liter") or 0) < 150:
            out.append({"art": "ursache", "titel": "Kleiner Puffer", "text": "Unter ~150 l reicht das Volumen oft nicht für lange Läufe – Schaltdifferenz am Puffer vergrößern."})
        if len(out) == 1:
            out.append({"art": "ursache", "titel": "Ursache unklar", "text": "Schaltdifferenz/Hysterese und Mindestlaufzeit an der Wärmepumpe prüfen; Warmwasser-Ladungen zählen auch als Start."})
        return out

    def jaz(self) -> dict[str, Any]:
        """4: JAZ und COP gegen die Erwartung, Abtau-Anteil, schleichende Verschlechterung."""
        s = getattr(self.c, "strat", None)
        if s is None or not getattr(s, "tage", None):
            return {"ok": False}
        out: dict[str, Any] = {"ok": True, "punkte": []}
        for z in ("30", "365"):
            j = s.jaz_gemessen(int(z))
            out[f"jaz_{z}"] = j["cop"] if j else None
        kurve = s.cop_kurve()
        abw = []
        for k in kurve:
            if k.get("gemessen") and k.get("datenblatt"):
                pct = (k["gemessen"] / k["datenblatt"] - 1) * 100
                abw.append(pct)
                out["punkte"].append({"aussen": k["aussen"], "gemessen": k["gemessen"], "erwartet": k["datenblatt"], "pct": round(pct)})
        out["abweichung_pct"] = round(sum(abw) / len(abw)) if abw else None
        t30 = [t for _d, t in sorted(s.tage.items())[-30:]]
        el = sum(_f(t.get("el")) for t in t30)
        ab = sum(_f(t.get("abtau_kwh")) for t in t30)
        out["abtau_pct"] = round(ab / el * 100, 1) if el > 5 else None
        # Verschlechterung: letzte 14 Tage gegen die 14 davor, je °C normiert über das COP-Modell
        alt, neu = [], []
        for i, (_d, t) in enumerate(sorted(s.tage.items())[-28:]):
            if _f(t.get("el")) > 1 and t.get("a_h"):
                a = t["a_sum"] / t["a_h"]
                erw = s.cop(a)[0]
                (alt if i < 14 else neu).append((_f(t.get("th")) / _f(t.get("el"))) / erw)
        if len(alt) >= 5 and len(neu) >= 5:
            out["trend_pct"] = round((sum(neu) / len(neu) / (sum(alt) / len(alt)) - 1) * 100)
        bew = []
        if out["abweichung_pct"] is not None and out["abweichung_pct"] < -15:
            bew.append(f"Der COP liegt {abs(out['abweichung_pct'])} % unter dem Datenblatt – Vorlauf zu hoch, Takten oder Abtauen kosten Effizienz.")
        if out.get("abtau_pct") is not None and out["abtau_pct"] > 12:
            bew.append(f"Abtauen braucht {out['abtau_pct']:.0f} % des Stroms – Verdampfer frei? Laub, Schnee, Kondensatablauf prüfen.")
        if out.get("trend_pct") is not None and out["trend_pct"] < -8:
            bew.append(f"Die Effizienz ist in zwei Wochen um {abs(out['trend_pct'])} % gesunken (temperaturbereinigt) – Filter/Schmutzfänger, Verdampfer, Kältekreis prüfen lassen.")
        out["bewertung"] = bew or ["Effizienz unauffällig."]
        return out

    # ------------------------------------------------------------ 9 Experiment Nachtabsenkung
    def experiment_starten(self) -> None:
        from homeassistant.util import dt as dt_util

        heute = dt_util.now().date()
        self.exp = {"aktiv": True, "start": heute.isoformat(), "phase": "mit", "wechsel": (heute + timedelta(days=7)).isoformat(), "woche": 1, "tage": {}}
        self.c.save()

    def experiment_stoppen(self) -> None:
        self.exp = {**self.exp, "aktiv": False, "abgebrochen": True}
        self.c.save()

    def _tag_energie(self, d: str) -> float | None:
        t = self.tage.get(d, {})
        if t.get("kwh_z") is not None:
            return float(t["kwh_z"])
        s = getattr(self.c, "strat", None)
        st = (s.tage.get(d) if s is not None and getattr(s, "tage", None) else None) or {}
        if _f(st.get("th")) > 0:
            return _f(st.get("th"))
        return None

    def _experiment(self, n: datetime) -> None:
        e = self.exp
        if not e.get("aktiv"):
            return
        gestern = (n.date() - timedelta(days=1)).isoformat()
        if gestern >= e["start"] and gestern not in e["tage"]:
            t = self.tage.get(gestern, {})
            a = t["a_sum"] / t["a_min"] if t.get("a_min", 0) > 600 else None
            kwh = self._tag_energie(gestern)
            ph = "mit" if ((date.fromisoformat(gestern) - date.fromisoformat(e["start"])).days // 7) % 2 == 0 else "ohne"
            e["tage"][gestern] = {"phase": ph, "kwh": kwh, "gt": max(0.0, 18 - a) if a is not None else None}
        tage_seit = (n.date() - date.fromisoformat(e["start"])).days
        e["phase"] = "mit" if (tage_seit // 7) % 2 == 0 else "ohne"
        e["woche"] = tage_seit // 7 + 1
        if tage_seit >= 28:
            e["aktiv"] = False
            e["ergebnis"] = self.experiment_ergebnis()
            if self.c.notifier and e["ergebnis"].get("ok"):
                self.c.notifier._send("experiment", "🌡️ Ergebnis: Nachtabsenkung", e["ergebnis"]["text"], [], force=True)
            self.c.save()

    def experiment_ergebnis(self) -> dict[str, Any]:
        e = self.exp
        werte: dict[str, list[tuple[float, float]]] = {"mit": [], "ohne": []}
        for t in (e.get("tage") or {}).values():
            if t.get("kwh") and t.get("gt") and t["gt"] >= 3:
                werte[t["phase"]].append((t["kwh"], t["gt"]))
        if len(werte["mit"]) < 4 or len(werte["ohne"]) < 4:
            return {"ok": False, "text": f"Zu wenig vergleichbare Heiztage (mit {len(werte['mit'])}, ohne {len(werte['ohne'])} – je 4 nötig). Es braucht einen Wärme-/Gaszähler oder Wärmepumpen-Daten."}
        mit = sum(k for k, _ in werte["mit"]) / sum(g for _, g in werte["mit"])
        ohne = sum(k for k, _ in werte["ohne"]) / sum(g for _, g in werte["ohne"])
        pct = (ohne / mit - 1) * 100
        jahr_gt = sum(max(0.0, 18 - t) * d for t, d in zip(TYPJAHR, MONATSTAGE))
        from .ersatz import waerme_preis

        preis, _n = waerme_preis(self.c._settings())
        eur = (ohne - mit) * jahr_gt * preis
        if pct > 2:
            text = f"Die Nachtabsenkung lohnt sich: ohne sie {pct:.0f} % mehr Wärme je Gradtag – rund {eur:.0f} € im Jahr. Absenkung beibehalten."
        elif pct < -2:
            text = f"Die Nachtabsenkung kostet sogar: mit ihr {abs(pct):.0f} % mehr Wärme je Gradtag (rund {abs(eur):.0f} € im Jahr). Durchheizen ist bei dir günstiger – Absenkung höchstens 1 K."
        else:
            text = f"Kaum Unterschied ({pct:+.0f} %). Absenkung bringt bei dir fast nichts – für den Komfort ruhig weglassen oder nur 1 K."
        return {"ok": True, "mit": round(mit, 3), "ohne": round(ohne, 3), "pct": round(pct, 1), "eur_jahr": round(eur), "text": text.replace(".", ",", 0),
                "n_mit": len(werte["mit"]), "n_ohne": len(werte["ohne"])}

    # ------------------------------------------------------------ 11 Gebäude-Steckbrief
    def _tagespunkte(self) -> tuple[list[tuple[float, float]], str]:
        pts: list[tuple[float, float]] = []
        quelle = ""
        for d, t in self.tage.items():
            if t.get("kwh_z") is not None and t.get("a_min", 0) > 1200:
                pts.append((t["a_sum"] / t["a_min"], float(t["kwh_z"])))
        if len(pts) >= 10:
            return pts, "Wärme-/Gaszähler"
        s = getattr(self.c, "strat", None)
        if s is not None and getattr(s, "tage", None):
            pts = [(t["a_sum"] / t["a_h"], _f(t.get("th"))) for _d, t in s.tage.items() if t.get("a_h", 0) >= 20 and _f(t.get("th")) > 0]
            quelle = "Wärmepumpe (Wärmemenge)"
        if len(pts) >= 10:
            return pts, quelle
        hk = getattr(self.c, "haus", None)
        if hk is not None and getattr(hk, "punkte", None):
            pts = [(float(p[0]), float(p[1])) for p in hk.punkte if p[1] is not None]
            quelle = "Puffer-Messung (Hauswärme)"
        return pts, quelle

    def steckbrief(self) -> dict[str, Any]:
        cfg = self.cfg()
        pts, quelle = self._tagespunkte()
        pts = [(a, k) for a, k in pts if a < 14 and k > 0]
        if len(pts) < 10:
            return {"ok": False, "grund": f"Noch zu wenig Heiztage mit Messung ({len(pts)} von 10). Am schnellsten mit einem Wärme- oder Gaszähler (unten eintragen).", "n": len(pts)}
        n = len(pts)
        mt = sum(a for a, _ in pts) / n
        mk = sum(k for _, k in pts) / n
        sxx = sum((a - mt) ** 2 for a, _ in pts)
        if sxx < 8:
            return {"ok": False, "grund": "Die Tage waren alle ähnlich warm – für den Wärmeverlust braucht es kältere und mildere Tage.", "n": n}
        b = sum((a - mt) * (k - mk) for a, k in pts) / sxx
        if b >= -0.2:
            return {"ok": False, "grund": "Der Verbrauch hängt (noch) kaum von der Außentemperatur ab – Warmwasser oder Kamin überdecken das Signal.", "n": n}
        a0 = mk - b * mt
        h_wk = -b * 1000 / 24  # W/K
        grenze = -a0 / b
        heizlast = h_wk * (cfg["innen"] - cfg["normtemp"]) / 1000
        jahr = sum(max(0.0, a0 + b * t) * d for t, d in zip(TYPJAHR, MONATSTAGE))
        flaeche = _f(self.c.cfg("wohnflaeche"), 0) or None
        s = self.c._settings()
        from .ersatz import waerme_preis

        jaz = None
        st = getattr(self.c, "strat", None)
        if st is not None and getattr(st, "tage", None):
            j = st.jaz_gemessen(365)
            jaz = j["cop"] if j else None
        jaz = jaz or _f(s.get("wp_jaz"), 3.5)
        preise = [
            {"art": "♨️ Wärmepumpe", "ct": _f(s.get("wp_strompreis"), 0.28) / jaz * 100, "hinweis": f"JAZ {jaz:.1f}".replace(".", ",")},
            {"art": "🔥 Gas", "ct": _f(s.get("gaspreis"), 0.12) / (_f(s.get("gas_wirkungsgrad"), 95) / 100) * 100},
            {"art": "🛢️ Öl", "ct": _f(s.get("oelpreis"), 1.6) / (_f(s.get("oel_kwh_liter"), 10) * _f(s.get("kesselwirkungsgrad"), 85) / 100) * 100},
            {"art": "🪵 Pellets", "ct": _f(s.get("pelletpreis"), 0.35) / (_f(s.get("pellet_kwh_kg"), 4.8) * _f(s.get("pellet_wirkungsgrad"), 90) / 100) * 100},
        ]
        for p in preise:
            p["ct"] = round(p["ct"], 1)
            p["eur_jahr"] = round(jahr * p["ct"] / 100)
        eigen, eigen_name = waerme_preis(s)
        san = [{"was": w, "pct": round(p * 100), "kwh": round(jahr * p), "eur": round(jahr * p * eigen)} for w, p in SANIERUNG]
        wp_kw = _f(s.get("wp_nenn_kw"), 0) if (str(s.get("kessel") or "") == "wp" or s.get("wp_puffer")) else 0
        dim = None
        if wp_kw:
            r = wp_kw / heizlast if heizlast > 0 else None
            dim = {"wp_kw": wp_kw, "verhaeltnis": round(r, 2) if r else None,
                   "text": "passt" if r and 0.8 <= r <= 1.4 else ("eher zu groß – taktet in der Übergangszeit" if r and r > 1.4 else "eher knapp – an kalten Tagen hilft der Heizstab/Zusatzheizung")}
        return {
            "ok": True, "n": n, "quelle": quelle, "h_wk": round(h_wk), "heizgrenze": round(grenze, 1), "heizlast_kw": round(heizlast, 1),
            "normtemp": cfg["normtemp"], "innen": cfg["innen"], "jahr_kwh": round(jahr), "kwh_m2": round(jahr / flaeche) if flaeche else None,
            "punkte": [[round(a, 1), round(k, 1)] for a, k in pts[-120:]], "gerade": {"a": round(a0, 2), "b": round(b, 3)},
            "preise": preise, "eigen": {"name": eigen_name, "ct": round(eigen * 100, 1), "eur_jahr": round(jahr * eigen)}, "sanierung": san, "dimension": dim,
        }

    # ------------------------------------------------------------ 12 Komfort & Kosten je Raum
    def raum_bericht(self, monat: str | None = None) -> dict[str, Any]:
        from homeassistant.util import dt as dt_util

        monat = monat or dt_util.now().strftime("%Y-%m")
        summe: dict[str, dict[str, float]] = {}
        for d, t in self.tage.items():
            if not d.startswith(monat):
                continue
            for rid, x in (t.get("raum") or {}).items():
                y = summe.setdefault(rid, {})
                for k, v in x.items():
                    y[k] = y.get(k, 0.0) + float(v)
        namen = {r["id"]: r["name"] for r in self._raeume()}
        st = self.steckbrief()
        from .ersatz import waerme_preis

        preis, _n = waerme_preis(self.c._settings())
        jahr_eur = st["eigen"]["eur_jahr"] if st.get("ok") else None
        heiz_ges = sum(x.get("heiz", 0.0) for x in summe.values()) or 1
        zeilen = []
        for rid, x in summe.items():
            if rid not in namen or not x.get("n"):
                continue
            anteil = x.get("heiz", 0.0) / heiz_ges
            zeilen.append({
                "id": rid, "name": namen[rid], "ist": round(x["ist"] / x["n"], 1), "soll": round(x["soll"] / x["ns"], 1) if x.get("ns") else None,
                "kalt_h": round(x.get("kalt", 0.0) / 60, 1), "warm_h": round(x.get("warm", 0.0) / 60, 1), "heiz_h": round(x.get("heiz", 0.0) / 60, 1),
                "anteil_pct": round(anteil * 100), "eur_grad_jahr": round(jahr_eur * 0.06 * anteil) if jahr_eur else None,
            })
        zeilen.sort(key=lambda z: -z["anteil_pct"])
        return {"monat": monat, "raeume": zeilen, "preis_ct": round(preis * 100, 1), "hinweis": "1 K mehr Raumtemperatur ≈ 6 % mehr Heizenergie; verteilt nach Heizzeit der Räume."}

    def _monatsbericht(self, n: datetime) -> None:
        if not self.cfg()["bericht"] or n.day != 1 or n.hour < 9:
            return
        vormonat = (n.replace(day=1) - timedelta(days=1)).strftime("%Y-%m")
        if self._bericht_monat == vormonat:
            return
        self._bericht_monat = vormonat
        b = self.raum_bericht(vormonat)
        if b["raeume"] and self.c.notifier:
            kalt = [z for z in b["raeume"] if z["kalt_h"] >= 10]
            warm = [z for z in b["raeume"] if z["warm_h"] >= 20]
            teile = [f"{z['name']} Ø {z['ist']:.1f} °C".replace(".", ",") for z in b["raeume"][:4]]
            if kalt:
                teile.append("zu kalt: " + ", ".join(f"{z['name']} {z['kalt_h']:.0f} h" for z in kalt))
            if warm:
                teile.append("zu warm: " + ", ".join(f"{z['name']} {z['warm_h']:.0f} h" for z in warm))
            self.c.notifier._send("raumbericht", f"🌡️ Räume im {vormonat}", " · ".join(teile) + " – Details: Seite „Räume“ › Optimierung.", [], force=True)
        self.c.save()

    def anzeige(self) -> dict[str, Any]:
        def sicher(f: Any) -> Any:
            try:
                return f()
            except Exception:  # noqa: BLE001
                _LOGGER.debug("Heizopt: Anzeige-Teil fehlgeschlagen", exc_info=True)
                return None

        return {
            "cfg": self.cfg(), "vorlauf": sicher(self.vorlauf), "abgleich": sicher(self.abgleich), "takt": sicher(self.takt), "jaz": sicher(self.jaz),
            "speicher_jetzt": sicher(lambda: self.speicher_plus()[1]), "fenster": {k: v for k, v in self.fenster_v.items() if v > time.time()},
            "exp": {**self.exp, "ergebnis_live": sicher(self.experiment_ergebnis) if self.exp.get("tage") else None},
            "steckbrief": sicher(self.steckbrief), "bericht": sicher(self.raum_bericht), "hinweise": self.hinweise[:15],
            "raeume": [{"id": r["id"], "name": r["name"], "fenster_kontakt": bool(r.get("fenster"))} for r in self._raeume()],
            "hat_wp": str(self.c.cfg("kessel") or "") == "wp" or bool(self.c.cfg("wp_puffer")),
        }
