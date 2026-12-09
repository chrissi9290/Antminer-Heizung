"""Hauszentrale: Räume (aus den Home-Assistant-Bereichen), Licht & Geräte, Szenen, Anwesenheit.

Räume werden nicht doppelt gepflegt: Was in Home Assistant einem Bereich zugeordnet ist (direkt oder
über das Gerät), erscheint im passenden Raum. Geschaltet wird über die normalen HA-Dienste.

Anwesenheit – aus dem, was Home Assistant schon hat:
- Personen (person.*) bzw. Geräte-Tracker (Handy über Companion-App, Router, …),
- Türkontakte (Haustür auf/zu),
- Stromverbrauch (Hausverbrauch deutlich über dem gelernten Normalwert = Aktivität).
Daraus: zuhause / abwesend / urlaub / schlaf – mit Aktionen beim Gehen und Kommen.
"""

from __future__ import annotations

import logging
import random
import re
import time
from typing import Any

import voluptuous as vol

_LOGGER = logging.getLogger(__name__)

DOMAINS_SCHALTBAR = ("light", "switch", "fan", "cover", "media_player", "lock", "climate", "input_boolean", "scene", "script", "vacuum", "valve", "humidifier", "water_heater", "button")
DOMAINS_ANZEIGE = ("sensor", "binary_sensor", "camera")
SENSOR_KLASSEN = ("temperature", "humidity", "power", "illuminance", "carbon_dioxide", "battery")
BIN_KLASSEN = ("door", "window", "garage_door", "motion", "occupancy", "presence", "opening", "smoke", "moisture", "gas", "lock", "vibration")
MODI = ("auto", "zuhause", "abwesend", "urlaub")
MAX_SZENEN = 40
MAX_RAEUME = 40
UHR = re.compile(r"^([01]?\d|2[0-3]):([0-5]\d)$")
EID = re.compile(r"^[a-z_]+\.[a-z0-9_]+$")


def _eids(v: Any, max_n: int = 200) -> list[str]:
    out: list[str] = []
    for x in v if isinstance(v, (list, tuple)) else []:
        s = str(x or "").strip().lower()
        if EID.match(s) and s not in out:
            out.append(s)
    return out[:max_n]


def _f(v: Any, d: float) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return d


def _uhr(v: Any, d: str) -> str:
    s = str(v or "").strip()
    return s if UHR.match(s) else d


def haus_pruefen(val: Any) -> dict[str, Any]:
    """Konfiguration der Hauszentrale prüfen und normalisieren."""
    if not isinstance(val, dict):
        raise vol.Invalid("haus muss ein Objekt sein")
    a = val.get("aktionen") if isinstance(val.get("aktionen"), dict) else {}
    szenen = []
    for s in (val.get("szenen") or [])[:MAX_SZENEN]:
        if not isinstance(s, dict) or not str(s.get("name") or "").strip():
            continue
        schritte = []
        for x in (s.get("schritte") or [])[:80]:
            if not isinstance(x, dict) or not EID.match(str(x.get("e") or "")):
                continue
            st = {"e": str(x["e"]), "an": bool(x.get("an"))}
            if x.get("hell") is not None:
                st["hell"] = max(1, min(100, int(_f(x.get("hell"), 100))))
            if x.get("pos") is not None:
                st["pos"] = max(0, min(100, int(_f(x.get("pos"), 0))))
            schritte.append(st)
        sid = re.sub(r"[^a-z0-9_]", "", str(s.get("id") or s.get("name")).lower().replace(" ", "_"))[:30] or f"s{len(szenen)}"
        szenen.append({"id": sid, "name": str(s["name"]).strip()[:40], "icon": str(s.get("icon") or "✨")[:4], "raum": str(s.get("raum") or "")[:60], "schritte": schritte})
    raeume_eigen = []
    for r in (val.get("raeume_eigen") or [])[:MAX_RAEUME]:
        if not isinstance(r, dict) or not str(r.get("name") or "").strip():
            continue
        rid = re.sub(r"[^a-z0-9_]", "", str(r.get("id") or r.get("name")).lower().replace(" ", "_"))[:30] or f"r{len(raeume_eigen)}"
        while any(x["id"] == rid for x in raeume_eigen):
            rid += "_2"
        b = r.get("bewegung") if isinstance(r.get("bewegung"), dict) else {}
        raeume_eigen.append({
            "id": rid, "name": str(r["name"]).strip()[:40], "icon": str(r.get("icon") or "")[:4],
            "geraete": _eids(r.get("geraete"), 60),
            "bewegung": {
                "aktiv": bool(b.get("aktiv", False)), "sensoren": _eids(b.get("sensoren"), 10), "lichter": _eids(b.get("lichter"), 10),
                "aus_min": max(1, min(120, int(_f(b.get("aus_min"), 3)))), "tag_hell": max(1, min(100, int(_f(b.get("tag_hell"), 100)))),
                "nacht_hell": max(1, min(100, int(_f(b.get("nacht_hell"), 20)))), "nur_dunkel": bool(b.get("nur_dunkel", True)),
                "lux": _eids(b.get("lux"), 1), "lux_max": max(0, min(2000, int(_f(b.get("lux_max"), 30)))),
            },
        })
    personen_eigen = []
    for p in (val.get("personen_eigen") or [])[:20]:
        if not isinstance(p, dict) or not str(p.get("name") or "").strip():
            continue
        pid = re.sub(r"[^a-z0-9_]", "", str(p.get("id") or p.get("name")).lower().replace(" ", "_"))[:30] or f"p{len(personen_eigen)}"
        while any(x["id"] == pid for x in personen_eigen):
            pid += "_2"
        personen_eigen.append({
            "id": pid, "name": str(p["name"]).strip()[:30], "typ": "kind" if p.get("typ") == "kind" else "erwachsen",
            "tracker": _eids(p.get("tracker"), 6), "heim_push": bool(p.get("heim_push", p.get("typ") == "kind")),
            "weg_push": bool(p.get("weg_push", False)), "sperr": _uhr(p.get("sperr"), "") if p.get("sperr") else "",
            "sperr_tage": [int(x) for x in (p.get("sperr_tage") or [0, 1, 2, 3, 4, 5, 6]) if str(x).isdigit() and 0 <= int(x) <= 6],
        })
    return {
        "aktiv": bool(val.get("aktiv", True)),
        "raeume_eigen": raeume_eigen,
        "personen_eigen": personen_eigen,
        "personen": _eids(val.get("personen"), 20),
        "tueren": _eids(val.get("tueren"), 20),
        "strom": bool(val.get("strom", True)),
        "weg_min": max(1, min(120, int(_f(val.get("weg_min"), 10)))),
        "urlaub_h": max(6, min(240, int(_f(val.get("urlaub_h"), 24)))),
        "schlaf_von": _uhr(val.get("schlaf_von"), "23:00"),
        "schlaf_bis": _uhr(val.get("schlaf_bis"), "06:30"),
        "versteckt": [str(x)[:60] for x in (val.get("versteckt") or [])][:100],
        "favoriten": _eids(val.get("favoriten"), 30),
        "aktionen": {
            "licht_aus": bool(a.get("licht_aus", True)),
            "geraete_aus": _eids(a.get("geraete_aus"), 60),
            "heizung_sparen": bool(a.get("heizung_sparen", True)),
            "miner_frei": bool(a.get("miner_frei", True)),
            "kommen_licht": _eids(a.get("kommen_licht"), 20),
            "simulation": bool(a.get("simulation", False)),
            "sim_lichter": _eids(a.get("sim_lichter"), 20),
            "push": bool(a.get("push", True)),
            "schlaf_licht_aus": bool(a.get("schlaf_licht_aus", False)),
        },
        "szenen": szenen,
    }


def _in_zeit(von: str, bis: str, h: float) -> bool:
    a = int(von[:2]) + int(von[3:]) / 60
    b = int(bis[:2]) + int(bis[3:]) / 60
    return (a <= h < b) if a < b else (h >= a or h < b)


class Haus:
    """Räume, Licht, Szenen und Anwesenheit. tick() läuft im Regeltakt (15 s)."""

    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.modus = "auto"  # Vorgabe: auto oder fest
        self.modus_bis: float | None = None
        self.zustand = "zuhause"  # erkannt: zuhause / abwesend / urlaub / schlaf
        self.seit = time.time()
        self.weg_seit: float | None = None
        self.ereignisse: list[dict[str, Any]] = []
        self.wir_sparen = False
        self.tuer_zuletzt: float | None = None
        self.aktiv_zuletzt: float | None = None
        self._tuer_zust: dict[str, str] = {}
        self._pers_zust: dict[str, str] = {}
        self._sim_naechst = 0.0
        self._sim_an: set[str] = set()
        self._at = -1e9
        self.grund = ""
        self._g: Any = None
        self.pers_log: dict[str, list[list[Any]]] = {}
        self._sperr_gemeldet: dict[str, str] = {}
        self._bew_unsub: Any = None
        self._bew_abo: tuple[str, ...] = ()
        self.bew_zuletzt: dict[str, float] = {}
        self.bew_an: dict[str, list[str]] = {}

    @property
    def g(self) -> Any:
        """Geräte-Adapter (heute Home Assistant)."""
        if self._g is None:
            from .adapter import HAAdapter

            self._g = HAAdapter(self.c.hass, getattr(self.c, "dienst", None))
        return self._g

    # ------------------------------------------------------------ Speicher
    def laden(self, d: dict[str, Any] | None) -> None:
        d = d or {}
        self.modus = d.get("modus") if d.get("modus") in MODI else "auto"
        self.modus_bis = d.get("modus_bis") if isinstance(d.get("modus_bis"), (int, float)) else None
        self.zustand = d.get("zustand") if d.get("zustand") in ("zuhause", "abwesend", "urlaub", "schlaf") else "zuhause"
        self.seit = float(d.get("seit") or time.time())
        self.weg_seit = d.get("weg_seit") if isinstance(d.get("weg_seit"), (int, float)) else None
        self.wir_sparen = bool(d.get("wir_sparen"))
        self.ereignisse = [e for e in (d.get("ereignisse") or []) if isinstance(e, dict)][-200:]
        self.pers_log = {str(k): [list(x) for x in v if isinstance(x, (list, tuple)) and len(x) == 2][-400:] for k, v in (d.get("pers_log") or {}).items() if isinstance(v, list)}
        self._sperr_gemeldet = dict(d.get("sperr_gemeldet") or {})

    def daten(self) -> dict[str, Any]:
        return {"modus": self.modus, "modus_bis": self.modus_bis, "zustand": self.zustand, "seit": self.seit, "weg_seit": self.weg_seit,
                "wir_sparen": self.wir_sparen, "ereignisse": self.ereignisse[-200:], "pers_log": self._pers_log_kurz(), "sperr_gemeldet": self._sperr_gemeldet}

    def _pers_log_kurz(self) -> dict[str, list[list[Any]]]:
        grenze = time.time() - 35 * 86400
        return {k: [x for x in v if x[0] >= grenze][-400:] for k, v in self.pers_log.items()}

    def cfg(self) -> dict[str, Any]:
        try:
            return haus_pruefen(self.c._settings().get("haus") or {})
        except vol.Invalid:
            return haus_pruefen({})

    def _ereignis(self, art: str, text: str, **extra: Any) -> None:
        self.ereignisse = (self.ereignisse + [{"t": time.time(), "art": art, "text": text, **extra}])[-200:]

    # ------------------------------------------------------------ Räume aus HA-Bereichen
    def raeume(self) -> list[dict[str, Any]]:
        """Eigene Räume der Hauszentrale – oder, solange keine angelegt sind, die Bereiche aus Home Assistant."""
        eigen = self.cfg()["raeume_eigen"]
        if eigen:
            out = []
            for r in eigen:
                ents = []
                for gid in r["geraete"]:
                    z = self.g.zustand(gid)
                    ents.append({"id": gid, "dom": gid.split(".")[0], "klasse": z.klasse if z else None})
                out.append({"id": r["id"], "name": r["name"], "icon": r["icon"], "bild": None, "entities": ents, "quelle": "eigen", "bewegung": r["bewegung"]})
            return out
        return self._raeume_ha()

    def import_ha(self) -> list[dict[str, Any]]:
        """Räume aus Home Assistant als Vorschlag für die eigene Raumliste (einmalig übernehmen)."""
        out = []
        for r in self._raeume_ha():
            if r["id"] == "_ohne":
                continue
            out.append({"id": r["id"], "name": r["name"], "icon": "", "geraete": [e["id"] for e in r["entities"]]})
        return out

    def _raeume_ha(self) -> list[dict[str, Any]]:
        from homeassistant.helpers import area_registry as ar
        from homeassistant.helpers import device_registry as dr
        from homeassistant.helpers import entity_registry as er

        hass = self.c.hass
        areg, dreg, ereg = ar.async_get(hass), dr.async_get(hass), er.async_get(hass)
        versteckt = set(self.cfg()["versteckt"])
        bereiche: dict[str, dict[str, Any]] = {}
        for a in areg.async_list_areas():
            bereiche[a.id] = {"id": a.id, "name": a.name, "icon": a.icon or "", "bild": getattr(a, "picture", None), "entities": []}
        ohne: list[dict[str, Any]] = []
        gesehen: set[str] = set()
        for e in ereg.entities.values():
            if e.disabled_by or e.hidden_by or e.entity_category is not None or e.platform == "s21_heizung":
                continue
            dom = e.entity_id.split(".")[0]
            if dom not in DOMAINS_SCHALTBAR + DOMAINS_ANZEIGE:
                continue
            st = hass.states.get(e.entity_id)
            klasse = (st.attributes.get("device_class") if st else None) or e.device_class or e.original_device_class
            if dom == "sensor" and klasse not in SENSOR_KLASSEN:
                continue
            if dom == "binary_sensor" and klasse not in BIN_KLASSEN:
                continue
            area = e.area_id
            if not area and e.device_id:
                dev = dreg.async_get(e.device_id)
                area = dev.area_id if dev else None
            eintrag = {"id": e.entity_id, "dom": dom, "klasse": klasse}
            gesehen.add(e.entity_id)
            if area and area in bereiche:
                bereiche[area]["entities"].append(eintrag)
            elif dom in ("light", "switch", "fan", "cover", "lock", "camera", "media_player", "climate"):
                ohne.append(eintrag)
        # Entitäten ohne Registry-Eintrag (z. B. YAML-Lichter)
        for st in hass.states.async_all(("light", "switch", "camera")):
            if st.entity_id not in gesehen and not st.entity_id.startswith(("switch.s21_heizung", "switch.energiezentrale")):
                ohne.append({"id": st.entity_id, "dom": st.domain, "klasse": st.attributes.get("device_class")})
        out = [b for b in bereiche.values() if b["entities"] and b["id"] not in versteckt]
        out.sort(key=lambda b: b["name"].lower())
        if ohne and "_ohne" not in versteckt:
            out.append({"id": "_ohne", "name": "Ohne Raum", "icon": "", "bild": None, "entities": ohne})
        return out

    def _alle_bereiche(self) -> list[dict[str, str]]:
        try:
            from homeassistant.helpers import area_registry as ar

            out = [{"id": a.id, "name": a.name} for a in ar.async_get(self.c.hass).async_list_areas()]
        except Exception:  # noqa: BLE001
            out = []
        return sorted(out, key=lambda x: x["name"].lower()) + [{"id": "_ohne", "name": "Ohne Raum"}]

    def alle(self, dom: str) -> list[str]:
        return [e["id"] for r in self.raeume() for e in r["entities"] if e["dom"] == dom]

    # ------------------------------------------------------------ Schalten
    async def _dienst(self, dom: str, dienst: str, eids: list[str], **daten: Any) -> None:
        if not eids:
            return
        await self.c.dienst(dom, dienst, {"entity_id": eids, **daten}, blocking=False)

    async def schalten(self, eids: list[str], an: bool) -> None:
        """Gemischte Entitäten an/aus – je Domain der passende Dienst."""
        nach: dict[str, list[str]] = {}
        for e in eids:
            nach.setdefault(e.split(".")[0], []).append(e)
        for dom, liste in nach.items():
            if dom in ("light", "switch", "fan", "input_boolean", "humidifier"):
                await self._dienst(dom, "turn_on" if an else "turn_off", liste)
            elif dom == "media_player":
                await self._dienst(dom, "turn_on" if an else "turn_off", liste)
            elif dom == "cover":
                await self._dienst(dom, "open_cover" if an else "close_cover", liste)
            elif dom == "lock":
                await self._dienst(dom, "unlock" if an else "lock", liste)
            elif dom == "climate" and not an:
                await self._dienst(dom, "turn_off", liste)
            elif dom in ("scene", "script") and an:
                await self._dienst(dom, "turn_on", liste)

    async def szene(self, sid: str) -> str:
        cfg = self.cfg()
        if sid.startswith("_aus:"):
            raum = sid[5:]
            r = next((x for x in self.raeume() if x["id"] == raum), None)
            if r:
                await self.schalten([e["id"] for e in r["entities"] if e["dom"] in ("light", "switch", "fan", "media_player")], False)
                self._ereignis("szene", f"{r['name']}: alles aus")
                return f"{r['name']}: alles aus"
            return ""
        if sid == "_alles_aus":
            await self.schalten(self.alle("light"), False)
            self._ereignis("szene", "Ganzes Haus: Licht aus")
            return "Ganzes Haus: Licht aus"
        s = next((x for x in cfg["szenen"] if x["id"] == sid), None)
        if s is None:
            raise ValueError("Szene unbekannt")
        for x in s["schritte"]:
            dom = x["e"].split(".")[0]
            if dom == "light" and x["an"] and x.get("hell"):
                await self._dienst("light", "turn_on", [x["e"]], brightness_pct=x["hell"])
            elif dom == "cover" and x.get("pos") is not None:
                await self._dienst("cover", "set_cover_position", [x["e"]], position=x["pos"])
            else:
                await self.schalten([x["e"]], x["an"])
        self._ereignis("szene", f"Szene „{s['name']}“")
        self.c.save()
        return s["name"]

    def szene_aus_jetzt(self, name: str, raum: str | None) -> dict[str, Any]:
        """Szene aus dem aktuellen Zustand der Lichter/Schalter (eines Raums oder des Hauses)."""
        hass = self.c.hass
        rs = [r for r in self.raeume() if not raum or r["id"] == raum]
        schritte = []
        for r in rs:
            for e in r["entities"]:
                if e["dom"] not in ("light", "switch", "fan", "cover"):
                    continue
                st = hass.states.get(e["id"])
                if not st or st.state in ("unavailable", "unknown"):
                    continue
                x: dict[str, Any] = {"e": e["id"], "an": st.state in ("on", "open")}
                if e["dom"] == "light" and st.state == "on" and st.attributes.get("brightness"):
                    x["hell"] = max(1, round(int(st.attributes["brightness"]) / 255 * 100))
                if e["dom"] == "cover" and st.attributes.get("current_position") is not None:
                    x["pos"] = int(st.attributes["current_position"])
                schritte.append(x)
        return {"name": name, "icon": "✨", "raum": raum or "", "schritte": schritte}

    # ------------------------------------------------------------ Anwesenheit
    def personen(self) -> list[dict[str, Any]]:
        eigen = self.cfg()["personen_eigen"]
        if eigen:
            from .adapter import ist_zuhause

            out = []
            for p in eigen:
                zs = [self.g.zustand(t) for t in p["tracker"]]
                zs = [z for z in zs if z is not None]
                da = any(ist_zuhause(z) for z in zs)
                ort = "home" if da else next((z.wert for z in zs if z.wert not in ("not_home", "off", "unknown", "unavailable")), "not_home")
                seit = max([z.seit for z in zs if z.seit] or [None]) if zs else None
                out.append({"id": p["id"], "name": p["name"], "zustand": "home" if da else ort, "zuhause": da, "bild": None, "seit": seit,
                            "quelle": ", ".join(z.name for z in zs) or "kein Handy zugeordnet", "typ": p["typ"], "eigen": True})
            return out
        hass = self.c.hass
        ids = self.cfg()["personen"] or [s.entity_id for s in hass.states.async_all("person")]
        out = []
        for eid in ids:
            st = hass.states.get(eid)
            if st is None:
                continue
            zust = st.state
            out.append({"id": eid, "name": st.attributes.get("friendly_name") or eid.split(".")[1], "zustand": zust,
                        "zuhause": zust == "home", "bild": st.attributes.get("entity_picture"), "seit": st.last_changed.timestamp() if st.last_changed else None,
                        "quelle": st.attributes.get("source")})
        return out

    def tueren(self) -> list[str]:
        hass = self.c.hass
        ids = self.cfg()["tueren"]
        if ids:
            return ids
        return [s.entity_id for s in hass.states.async_all("binary_sensor") if s.attributes.get("device_class") in ("door", "garage_door")
                and any(w in (s.attributes.get("friendly_name") or s.entity_id).lower() for w in ("haust", "eingang", "front", "wohnungst", "garage", "terrasse", "keller"))]

    def _strom_aktiv(self) -> bool | None:
        """Hausverbrauch deutlich über dem gelernten Normalwert dieser Stunde? None = unbekannt."""
        c = self.c
        try:
            f = c.fluss_daten()
        except Exception:  # noqa: BLE001
            return None
        haus = f.get("haus")
        if haus is None or not (f.get("hat") or {}).get("pv", True) and (c.prog("jetzt") or 0) > 30:
            return None
        from homeassistant.util import dt as dt_util

        t = dt_util.now()
        normal = c.ki.haus_kw(t.weekday(), t.hour) if getattr(c, "ki", None) else None
        nacht = min([v for z in (c.ki.haus_profil() if getattr(c, "ki", None) else []) for v in z if v is not None] or [0.25])
        grenze = max(nacht * 1000 + 350, (normal or 0) * 1000 * 0.9)
        return float(haus) > grenze

    def _erkennen(self, cfg: dict[str, Any], jetzt: float) -> tuple[str, str]:
        pers = self.personen()
        hat_pers = bool(pers)
        da = [p for p in pers if p["zuhause"]]
        strom = self._strom_aktiv() if cfg["strom"] else None
        if strom:
            self.aktiv_zuletzt = jetzt
        from homeassistant.util import dt as dt_util

        n = dt_util.now()
        h = n.hour + n.minute / 60
        if hat_pers:
            if da:
                self.weg_seit = None
                if _in_zeit(cfg["schlaf_von"], cfg["schlaf_bis"], h) and not strom:
                    return "schlaf", f"{', '.join(p['name'] for p in da)} zu Hause, Schlafenszeit"
                return "zuhause", f"{', '.join(p['name'] for p in da)} zu Hause"
            self.weg_seit = self.weg_seit or jetzt
            # Haustür nach dem Gehen zu → sofort; sonst Wartezeit
            warten = cfg["weg_min"] * 60
            if self.tuer_zuletzt and self.tuer_zuletzt >= self.weg_seit - 600:
                warten = min(warten, 120)
            if jetzt - self.weg_seit < warten:
                return self.zustand if self.zustand != "urlaub" else "abwesend", "alle Handys weg – kurz abwarten"
            if strom and self.aktiv_zuletzt and jetzt - (self.tuer_zuletzt or 0) > 1800:
                self._hinweis_strom = True
            if jetzt - self.weg_seit >= cfg["urlaub_h"] * 3600:
                return "urlaub", f"seit {int((jetzt - self.weg_seit) / 3600)} h niemand zu Hause"
            return "abwesend", "alle Handys außer Haus"
        # Ohne Personen: Tür + Strom
        letzte = max(self.tuer_zuletzt or 0, self.aktiv_zuletzt or 0)
        if not letzte:
            return "zuhause", "keine Personen eingerichtet – nimmt „zu Hause“ an"
        ruhig = jetzt - letzte
        if ruhig < cfg["weg_min"] * 60 * 3:
            if _in_zeit(cfg["schlaf_von"], cfg["schlaf_bis"], h) and not strom:
                return "schlaf", "Schlafenszeit"
            return "zuhause", "Aktivität im Haus (Tür/Stromverbrauch)"
        if _in_zeit(cfg["schlaf_von"], cfg["schlaf_bis"], h):
            return "schlaf", "Schlafenszeit, alles ruhig"
        if self.tuer_zuletzt and self.tuer_zuletzt >= (self.aktiv_zuletzt or 0) - 300:
            if ruhig >= cfg["urlaub_h"] * 3600:
                return "urlaub", "lange keine Aktivität"
            return "abwesend", "Haustür, danach keine Aktivität"
        return "zuhause", "ruhig, aber kein Gehen erkannt"

    def abwesend(self) -> bool:
        return self.zustand in ("abwesend", "urlaub")

    def _tuer_pruefen(self, jetzt: float) -> list[str]:
        geoeffnet = []
        for eid in self.tueren():
            st = self.c.hass.states.get(eid)
            if st is None:
                continue
            alt = self._tuer_zust.get(eid)
            self._tuer_zust[eid] = st.state
            if alt == "off" and st.state == "on":
                self.tuer_zuletzt = jetzt
                name = st.attributes.get("friendly_name") or eid
                geoeffnet.append(name)
                self._ereignis("tuer", f"{name} geöffnet", e=eid)
        return geoeffnet

    def _personen_pruefen(self) -> None:
        cfg_p = {p["id"]: p for p in self.cfg()["personen_eigen"]}
        jetzt = time.time()
        for p in self.personen():
            alt = self._pers_zust.get(p["id"])
            self._pers_zust[p["id"]] = p["zustand"]
            if alt is None or alt == p["zustand"]:
                continue
            einst = cfg_p.get(p["id"], {})
            if p["zustand"] == "home":
                self._ereignis("kommt", f"{p['name']} ist nach Hause gekommen", e=p["id"])
                self.pers_log.setdefault(p["id"], []).append([jetzt, "kommt"])
                if einst.get("heim_push") and self.c.notifier:
                    self.c.notifier._send(f"familie_{p['id']}", f"👋 {p['name']} ist zu Hause", f"Angekommen um {self._uhrzeit()}.", [], force=True)
            elif alt == "home":
                self._ereignis("geht", f"{p['name']} hat das Haus verlassen", e=p["id"])
                self.pers_log.setdefault(p["id"], []).append([jetzt, "geht"])
                if einst.get("weg_push") and self.c.notifier:
                    self.c.notifier._send(f"familie_{p['id']}", f"🚶 {p['name']} ist losgegangen", f"Um {self._uhrzeit()}.", [], force=True)

    def _uhrzeit(self) -> str:
        from homeassistant.util import dt as dt_util

        return dt_util.now().strftime("%H:%M")

    def _sperrstunde(self) -> None:
        """Familie: Ist jemand zur eingestellten Uhrzeit noch nicht zu Hause → einmal am Tag Push."""
        from homeassistant.util import dt as dt_util

        n = dt_util.now()
        h = n.hour + n.minute / 60
        heute = n.date().isoformat()
        da = {p["id"]: p["zuhause"] for p in self.personen()}
        for p in self.cfg()["personen_eigen"]:
            if not p["sperr"] or n.weekday() not in p["sperr_tage"]:
                continue
            soll = int(p["sperr"][:2]) + int(p["sperr"][3:]) / 60
            if not (soll <= h < soll + 3) or self._sperr_gemeldet.get(p["id"]) == heute:
                continue
            if da.get(p["id"]):
                continue
            self._sperr_gemeldet[p["id"]] = heute
            self._ereignis("familie", f"{p['name']} ist um {p['sperr']} noch nicht zu Hause", e=p["id"])
            if self.c.notifier:
                self.c.notifier._send(f"familie_{p['id']}", f"🕙 {p['name']} ist noch nicht zu Hause", f"Vereinbart war {p['sperr']} Uhr.", [], force=True)
            self.c.save()

    def wochenuebersicht(self) -> list[dict[str, Any]]:
        """Je Person die letzten 7 Tage: Stunden zu Hause, erstes Gehen, letztes Kommen."""
        from datetime import datetime, timedelta

        from homeassistant.util import dt as dt_util

        jetzt = dt_util.now()
        tz = jetzt.tzinfo
        out = []
        for p in self.personen():
            log = sorted(self.pers_log.get(p["id"], []))
            tage = []
            for i in range(6, -1, -1):
                tag = (jetzt - timedelta(days=i)).date()
                von = datetime(tag.year, tag.month, tag.day, tzinfo=tz).timestamp()
                bis = min(von + 86400, jetzt.timestamp())
                # Zustand am Tagesanfang: letzter Eintrag davor
                vorher = [x for x in log if x[0] < von]
                spaeter = [x for x in log if x[0] >= von]
                zuhause = (vorher[-1][1] == "kommt") if vorher else (spaeter[0][1] == "geht") if spaeter else bool(p["zuhause"])
                t0, summe = von, 0.0
                geht = kommt = None
                for t, art in [x for x in log if von <= x[0] < bis]:
                    if zuhause:
                        summe += t - t0
                    zuhause, t0 = art == "kommt", t
                    if art == "geht" and geht is None:
                        geht = t
                    if art == "kommt":
                        kommt = t
                if zuhause:
                    summe += bis - t0
                tage.append({"datum": tag.isoformat(), "h": round(summe / 3600, 1), "geht": geht, "kommt": kommt})
            out.append({"id": p["id"], "name": p["name"], "typ": p.get("typ", "erwachsen"), "tage": tage})
        return out

    # ------------------------------------------------------------ Bewegungslicht
    def _bew_raeume(self) -> list[dict[str, Any]]:
        return [r for r in self.cfg()["raeume_eigen"] if r["bewegung"]["aktiv"] and r["bewegung"]["sensoren"] and r["bewegung"]["lichter"]]

    def _bew_abonnieren(self) -> None:
        ids = tuple(sorted({s for r in self._bew_raeume() for s in r["bewegung"]["sensoren"]}))
        if ids == self._bew_abo:
            return
        self.stop()
        self._bew_abo = ids
        if ids:
            self._bew_unsub = self.g.beobachten(list(ids), self._bewegung)

    def stop(self) -> None:
        if self._bew_unsub:
            self._bew_unsub()
            self._bew_unsub = None
        self._bew_abo = ()

    def _bewegung(self, gid: str, neu: Any, alt: Any) -> None:
        if neu is None or neu.wert != "on":
            return
        self.c.hass.async_create_task(self.bewegung(gid))

    def _hell_genug(self, b: dict[str, Any]) -> bool:
        if not b["nur_dunkel"]:
            return False
        if b["lux"]:
            z = self.g.zustand(b["lux"][0])
            try:
                return z is not None and float(z.wert) > b["lux_max"]
            except (TypeError, ValueError):
                return False
        return not self._dunkel()

    async def bewegung(self, gid: str) -> None:
        from homeassistant.util import dt as dt_util

        jetzt = time.time()
        cfg = self.cfg()
        n = dt_util.now()
        nacht = _in_zeit(cfg["schlaf_von"], cfg["schlaf_bis"], n.hour + n.minute / 60)
        for r in self._bew_raeume():
            b = r["bewegung"]
            if gid not in b["sensoren"]:
                continue
            self.bew_zuletzt[r["id"]] = jetzt
            if self.abwesend():
                continue  # niemand zu Hause → Überwachung, nicht Licht
            if self._hell_genug(b):
                continue
            aus = [x for x in b["lichter"] if (z := self.g.zustand(x)) is not None and z.wert == "off"]
            if not aus:
                continue
            hell = b["nacht_hell"] if nacht else b["tag_hell"]
            for x in aus:
                if x.startswith("light."):
                    await self.g.schalten("light", "turn_on", [x], brightness_pct=hell)
                else:
                    await self.schalten([x], True)
            self.bew_an[r["id"]] = sorted(set(self.bew_an.get(r["id"], [])) | set(aus))

    async def _bew_aus(self) -> None:
        jetzt = time.time()
        for r in self._bew_raeume():
            an = self.bew_an.get(r["id"])
            if not an:
                continue
            b = r["bewegung"]
            noch = any((z := self.g.zustand(s)) is not None and z.wert == "on" for s in b["sensoren"])
            if noch:
                self.bew_zuletzt[r["id"]] = jetzt
                continue
            if jetzt - self.bew_zuletzt.get(r["id"], 0) >= b["aus_min"] * 60:
                await self.schalten(an, False)
                self.bew_an.pop(r["id"], None)

    async def tick(self) -> None:
        cfg = self.cfg()
        if not cfg["aktiv"] or not self.c.modul("haus"):
            return
        jetzt = time.time()
        self._tuer_pruefen(jetzt)
        try:
            self._bew_abonnieren()
            await self._bew_aus()
        except Exception:  # noqa: BLE001
            _LOGGER.debug("Bewegungslicht: Fehler", exc_info=True)
        if time.monotonic() - self._at < 30:
            return
        try:
            self._sperrstunde()
        except Exception:  # noqa: BLE001
            _LOGGER.debug("Familie: Fehler", exc_info=True)
        self._at = time.monotonic()
        self._personen_pruefen()
        if self.modus != "auto" and self.modus_bis and jetzt >= self.modus_bis:
            self.modus, self.modus_bis = "auto", None
            self._ereignis("modus", "Vorgabe abgelaufen – wieder automatisch")
        if self.modus == "auto":
            neu, grund = self._erkennen(cfg, jetzt)
        else:
            neu, grund = self.modus, "von Hand eingestellt"
        self.grund = grund
        if neu != self.zustand:
            alt = self.zustand
            self.zustand, self.seit = neu, jetzt
            await self._wechsel(alt, neu, cfg)
            self.c.save()
        await self._simulation(cfg, jetzt)

    async def _wechsel(self, alt: str, neu: str, cfg: dict[str, Any]) -> None:
        a = cfg["aktionen"]
        weg_alt, weg_neu = alt in ("abwesend", "urlaub"), neu in ("abwesend", "urlaub")
        text = {"zuhause": "🏠 Jemand ist zu Hause", "abwesend": "🚪 Alle sind weg", "urlaub": "🧳 Urlaub erkannt", "schlaf": "🌙 Nachtruhe"}[neu]
        getan: list[str] = []
        if weg_neu and not weg_alt:
            if a["licht_aus"]:
                await self.schalten(self.alle("light"), False)
                getan.append("Licht aus")
            if a["geraete_aus"]:
                await self.schalten(a["geraete_aus"], False)
                getan.append(f"{len(a['geraete_aus'])} {'Gerät' if len(a['geraete_aus']) == 1 else 'Geräte'} aus")
            if a["heizung_sparen"] and getattr(self.c, "raeume", None) is not None and not self.c.raeume.abwesend_aktiv():
                self.c.raeume.abwesend_setzen(True)
                self.wir_sparen = True
                getan.append("Heizung spart")
            if a["miner_frei"] and self.c.cfg("leise_aktiv"):
                getan.append("Miner ohne Leise-Modus")
        elif weg_alt and not weg_neu:
            if self.wir_sparen and getattr(self.c, "raeume", None) is not None:
                self.c.raeume.abwesend_setzen(False)
                self.wir_sparen = False
                getan.append("Heizung wieder normal")
            if a["kommen_licht"] and self._dunkel():
                await self.schalten(a["kommen_licht"], True)
                getan.append("Licht zur Begrüßung")
            if self._sim_an:
                await self.schalten(list(self._sim_an), False)
                self._sim_an = set()
        if neu == "schlaf" and a["schlaf_licht_aus"]:
            await self.schalten(self.alle("light"), False)
            getan.append("Licht aus")
        self._ereignis("zustand", text + (f" – {', '.join(getan)}" if getan else ""), zustand=neu)
        if a["push"] and (weg_neu != weg_alt) and self.c.notifier:
            self.c.notifier._send("haus", text, ", ".join(getan) or self.grund, [], force=True)

    def _dunkel(self) -> bool:
        st = self.c.hass.states.get("sun.sun")
        return st is None or st.state == "below_horizon"

    async def _simulation(self, cfg: dict[str, Any], jetzt: float) -> None:
        """Urlaub/abwesend: abends zufällig Lichter an und aus, damit das Haus bewohnt aussieht."""
        a = cfg["aktionen"]
        if not a["simulation"] or not self.abwesend():
            return
        from homeassistant.util import dt as dt_util

        n = dt_util.now()
        h = n.hour + n.minute / 60
        lichter = a["sim_lichter"] or self.alle("light")[:6]
        if not lichter:
            return
        if not (self._dunkel() and h < 23.25):
            if self._sim_an:
                await self.schalten(list(self._sim_an), False)
                self._ereignis("sim", "Anwesenheits-Simulation: Lichter aus")
                self._sim_an = set()
            return
        if jetzt < self._sim_naechst:
            return
        self._sim_naechst = jetzt + random.randint(15, 50) * 60
        e = random.choice(lichter)
        an = e not in self._sim_an
        await self.schalten([e], an)
        (self._sim_an.add if an else self._sim_an.discard)(e)

    def modus_setzen(self, modus: str, stunden: float | None = None) -> None:
        if modus not in MODI:
            raise ValueError("Modus unbekannt")
        self.modus = modus
        self.modus_bis = time.time() + stunden * 3600 if modus != "auto" and stunden else None
        self._at = -1e9
        self._ereignis("modus", {"auto": "Anwesenheit wieder automatisch", "zuhause": "Von Hand: zu Hause", "abwesend": "Von Hand: abwesend", "urlaub": "Von Hand: Urlaub"}[modus])
        self.c.save()

    def miner_frei(self) -> bool:
        """Niemand zu Hause → Leise-Modus darf aus (Miner stört niemanden)."""
        return self.abwesend() and self.cfg()["aktionen"]["miner_frei"]

    # ------------------------------------------------------------ Anzeige
    def anzeige(self) -> dict[str, Any]:
        cfg = self.cfg()
        return {
            "aktiv": cfg["aktiv"], "modus": self.modus, "modus_bis": self.modus_bis, "zustand": self.zustand, "seit": self.seit,
            "grund": self.grund, "personen": self.personen(), "tueren": self.tueren(), "raeume": self.raeume(),
            "ereignisse": self.ereignisse[-60:][::-1], "strom_aktiv": self._strom_aktiv() if cfg["strom"] else None,
            "tuer_zuletzt": self.tuer_zuletzt, "cfg": cfg, "raeume_alle": self._alle_bereiche(),
            "woche": self.wochenuebersicht(), "quelle_raeume": "eigen" if cfg["raeume_eigen"] else "ha",
            "quelle_personen": "eigen" if cfg["personen_eigen"] else "ha", "bew_an": self.bew_an, "adapter": self.g.name, "dunkel": self._dunkel(), "heizung_spart": bool(self.wir_sparen),
        }
