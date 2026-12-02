"""Extras: Fühler-Check, Update-Hinweis, Stromfresser-Finder, Tagesbericht, Urlaubsmodus."""

from __future__ import annotations

import random
import re
import statistics
import time
from datetime import date, datetime, timedelta
from typing import Any

from .const import DOMAIN, GROUPS, VERSION

REPO = "chrissi9290/Antminer-Heizung"


def _f(v: Any, d: float) -> float:
    try:
        x = float(v)
        return d if x != x else x
    except (TypeError, ValueError):
        return d


def _num(st: Any) -> float | None:
    if st is None or st.state in ("unknown", "unavailable", "", None):
        return None
    try:
        return float(st.state)
    except (TypeError, ValueError):
        return None


def version_tuple(v: str) -> tuple[int, ...]:
    return tuple(int(x) for x in re.findall(r"\d+", str(v))[:3]) or (0,)


LABEL = {k: de for grp in GROUPS.values() for (k, _d, _dom, de, _en) in grp}

# Paare (warm, kalt, Bedingung, Text)
PAARE = [
    ("puffer_oben", "puffer_unten", None, 3.0, 1800, "Puffer oben ist dauerhaft kälter als unten – Fühler vertauscht?"),
    ("puffer1_oben", "puffer1_unten", None, 3.0, 1800, "Puffer 1 oben ist dauerhaft kälter als unten – Fühler vertauscht?"),
    ("wasser1", "wasser2", "miner", 1.0, 600, "Miner-Rücklauf (warm) ist kälter als der Zulauf – „Wasser Miner 1/2“ vertauscht?"),
    ("kamin_heiss", "kamin_kalt", "kamin", 2.0, 900, "Kamin heiß ist kälter als kalt – Fühler vertauscht?"),
    ("heiz_vorlauf", "heiz_ruecklauf", "zirk", 2.0, 900, "Heizung Vorlauf ist kälter als der Rücklauf – Fühler vertauscht?"),
]


# ================================================================ Fühler-Check
class Fuehlercheck:
    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.zustand: dict[str, tuple[float, float]] = {}  # rolle → (wert, seit wann gleich)
        self.weg: dict[str, float] = {}
        self.paar_seit: dict[str, float] = {}
        self.probleme: dict[str, dict[str, Any]] = {}
        self._gemeldet: dict[str, str] = {}
        self._last = -1e9

    def _melden(self, key: str, rolle: str, text: str, art: str) -> None:
        alt = self.probleme.get(key)
        self.probleme[key] = {"rolle": rolle, "name": LABEL.get(rolle, rolle), "text": text, "art": art, "seit": (alt or {}).get("seit") or time.time()}
        heute = date.today().isoformat()
        if self._gemeldet.get(key) == heute or not _f(self.c.cfg("fuehler_push"), 1):
            return
        self._gemeldet[key] = heute
        n = getattr(self.c, "notifier", None)
        if n:
            n._send("fuehler", f"🌡️ Fühler-Check: {LABEL.get(rolle, rolle)}", text, [], force=True)

    def tick(self) -> None:
        c = self.c
        if not _f(c.cfg("fuehler_check"), 1):
            self.probleme.clear()
            return
        mono = time.monotonic()
        if mono - self._last < 60:
            return
        self._last = mono
        weg_min = _f(c.cfg("fuehler_weg_min"), 15) * 60
        frier_h = _f(c.cfg("fuehler_frier_h"), 12) * 3600
        aktiv: set[str] = set()
        for rolle in LABEL:
            eid = c.ent(rolle)
            if not eid or not eid.startswith("sensor."):
                continue
            st = c.hass.states.get(eid)
            unit = str((st.attributes.get("unit_of_measurement") if st else "") or "")
            # nicht erreichbar
            if st is None or st.state in ("unavailable", "unknown"):
                seit = self.weg.setdefault(rolle, mono)
                if mono - seit >= weg_min:
                    key = f"weg_{rolle}"
                    aktiv.add(key)
                    self._melden(key, rolle, f"{eid} ist seit {int((mono - seit) / 60)} min nicht erreichbar.", "weg")
                continue
            self.weg.pop(rolle, None)
            v = _num(st)
            if v is None:
                continue
            # Einheit
            if unit in ("°F", "F"):
                key = f"einheit_{rolle}"
                aktiv.add(key)
                self._melden(key, rolle, f"{eid} liefert °F – bitte in Home Assistant auf °C umstellen.", "einheit")
            if unit in ("°C", "C"):
                if v < -40 or v > 120:
                    key = f"bereich_{rolle}"
                    aktiv.add(key)
                    self._melden(key, rolle, f"{eid} zeigt {v:.1f} °C – unplausibel (Kabelbruch/Kurzschluss?).", "bereich")
                alt = self.zustand.get(rolle)
                if alt is None or abs(alt[0] - v) > 0.001:
                    self.zustand[rolle] = (v, mono)
                elif mono - alt[1] >= frier_h:
                    key = f"frier_{rolle}"
                    aktiv.add(key)
                    self._melden(key, rolle, f"{eid} steht seit {int((mono - alt[1]) / 3600)} h exakt auf {v:.1f} °C – eingefroren oder hängt der Sensor?", "eingefroren")
        # Paare
        for warm, kalt, bed, tol, dauer, text in PAARE:
            if not (c.ent(warm) and c.ent(kalt)):
                continue
            a, b = c.f(warm), c.f(kalt)
            if a is None or b is None:
                continue
            ok_bed = True
            if bed == "miner":
                ok_bed = c.total_power() > 800
            elif bed == "kamin":
                ok_bed = c.kamin_an()
            elif bed == "zirk":
                ok_bed = c.s("zirkpumpe") == "on" if c.ent("zirkpumpe") else True
            key = f"paar_{warm}"
            if ok_bed and a < b - tol:
                seit = self.paar_seit.setdefault(key, mono)
                if mono - seit >= dauer:
                    aktiv.add(key)
                    self._melden(key, warm, text + f" ({a:.1f} °C gegen {b:.1f} °C)", "vertauscht")
            else:
                self.paar_seit.pop(key, None)
        # Netz-Sensor ohne Einheit
        if c.ent("netz"):
            st = c.hass.states.get(c.ent("netz"))
            if st and _num(st) is not None and not st.attributes.get("unit_of_measurement"):
                aktiv.add("einheit_netz")
                self._melden("einheit_netz", "netz", "Der Netz-/PV-Sensor hat keine Einheit – W oder kW ist nicht erkennbar.", "einheit")
        for k in list(self.probleme):
            if k not in aktiv:
                self.probleme.pop(k)

    def anzeige(self) -> list[dict[str, Any]]:
        return sorted(self.probleme.values(), key=lambda x: x["seit"])


# ================================================================ Update-Hinweis
class UpdateCheck:
    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.neu: dict[str, Any] | None = None
        self._zeit = 0.0

    async def abrufen(self, zwingend: bool = False) -> None:
        if not _f(self.c.cfg("update_check"), 1):
            self.neu = None
            return
        if not zwingend and time.time() - self._zeit < 6 * 3600:
            return
        self._zeit = time.time()
        from homeassistant.helpers.aiohttp_client import async_get_clientsession

        try:
            s = async_get_clientsession(self.c.hass)
            async with s.get(f"https://api.github.com/repos/{REPO}/releases/latest", headers={"Accept": "application/vnd.github+json", "User-Agent": "energiezentrale"}, timeout=20) as r:
                if r.status != 200:
                    return
                d = await r.json()
        except Exception:  # noqa: BLE001
            return
        tag = str(d.get("tag_name") or "")
        if version_tuple(tag) > version_tuple(VERSION):
            self.neu = {"version": tag.lstrip("vV"), "name": str(d.get("name") or tag)[:80], "text": str(d.get("body") or "")[:4000], "url": d.get("html_url"), "datum": (d.get("published_at") or "")[:10]}
        else:
            self.neu = None


# ================================================================ Stromfresser
class Stromfresser:
    """Grundlast in der Nacht (1–5 Uhr) und welche Steckdosen/Geräte dann Strom ziehen."""

    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.verlauf: list[list[Any]] = []  # [datum, grundlast W]
        self.geraete: dict[str, float] = {}  # entity → Ø W in der letzten Nacht
        self.geraete_alt: dict[str, float] = {}
        self._proben: list[float] = []
        self._geraet_proben: dict[str, list[float]] = {}
        self._nacht = ""
        self._last = -1e9

    def laden(self, d: dict[str, Any] | None) -> None:
        d = d or {}
        self.verlauf = [x for x in d.get("verlauf") or [] if isinstance(x, list)][-90:]
        self.geraete = {k: float(v) for k, v in (d.get("geraete") or {}).items()}
        self.geraete_alt = {k: float(v) for k, v in (d.get("geraete_alt") or {}).items()}

    def daten(self) -> dict[str, Any]:
        return {"verlauf": self.verlauf, "geraete": self.geraete, "geraete_alt": self.geraete_alt}

    def haus_w(self) -> float | None:
        c = self.c
        if c.ent("haus_verbrauch"):
            v = c.f("haus_verbrauch")
            if v is not None:
                unit = str(c.attr("haus_verbrauch", "unit_of_measurement") or "")
                return v * 1000 if unit == "kW" else v
        pv = c.f("pv")
        if pv is None:
            return None
        erz = c.f("pv_erzeugung") if c.ent("pv_erzeugung") else 0.0
        return max(0.0, (erz or 0.0) - pv)

    def _eigene(self) -> set[str]:
        c = self.c
        try:
            return {v for v in c._entities().values() if isinstance(v, str)}
        except Exception:  # noqa: BLE001
            return set()

    def tick(self) -> None:
        c = self.c
        if not _f(c.cfg("stromfresser_aktiv"), 1):
            return
        mono = time.monotonic()
        if mono - self._last < 60:
            return
        self._last = mono
        jetzt = datetime.now()
        if 1 <= jetzt.hour < 5:
            self._nacht = date.today().isoformat()
            h = self.haus_w()
            if h is not None:
                # bekannte Großverbraucher abziehen: Miner
                self._proben.append(max(0.0, h - c.total_power()))
            eigene = self._eigene()
            for st in c.hass.states.async_all("sensor"):
                a = st.attributes
                if a.get("device_class") != "power" or a.get("unit_of_measurement") not in ("W", "kW"):
                    continue
                eid = st.entity_id
                if eid.startswith("sensor.s21_heizung") or eid.startswith("sensor.energiezentrale") or eid in eigene:
                    continue
                if re.search(r"(netz|grid|pv|solar|inverter|wechselrichter|batter|akku|speicher|haus|house|total|gesamt|bezug|einspeis|phase|l1|l2|l3|zaehler|meter)", eid):
                    continue
                v = _num(st)
                if v is None:
                    continue
                self._geraet_proben.setdefault(eid, []).append(v * 1000 if a.get("unit_of_measurement") == "kW" else v)
            return
        if self._nacht and jetzt.hour >= 5 and self._proben:
            self._abschliessen()

    def _abschliessen(self) -> None:
        tag = self._nacht
        werte = sorted(self._proben)
        grund = statistics.median(werte[: max(1, len(werte) // 2)]) if werte else None  # untere Hälfte: Ruhephasen
        self._proben = []
        self._nacht = ""
        if grund is None:
            return
        self.verlauf = [x for x in self.verlauf if x[0] != tag] + [[tag, round(grund)]]
        self.verlauf = self.verlauf[-90:]
        self.geraete_alt = self.geraete
        self.geraete = {e: round(sum(v) / len(v), 1) for e, v in self._geraet_proben.items() if v and sum(v) / len(v) >= 0.5}
        self._geraet_proben = {}
        self.c.save()
        # Anstieg?
        vor = [x[1] for x in self.verlauf[-15:-1]]
        if len(vor) >= 5 and _f(self.c.cfg("stromfresser_push"), 1):
            m = statistics.median(vor)
            if grund > m + max(50.0, m * 0.2):
                plus = sorted(((e, w - self.geraete_alt.get(e, 0.0)) for e, w in self.geraete.items()), key=lambda x: -x[1])[:3]
                wer = ", ".join(f"{self._name(e)} +{d:.0f} W" for e, d in plus if d > 10)
                n = getattr(self.c, "notifier", None)
                if n:
                    n._send("stromfresser", "🔌 Grundlast gestiegen", f"Heute Nacht {grund:.0f} W statt sonst {m:.0f} W (+{(grund - m) * 8.76 * self._preis():.0f} €/Jahr)." + (f" Auffällig: {wer}." if wer else ""), [], force=True)

    def _preis(self) -> float:
        try:
            return float(self.c.festpreis())
        except Exception:  # noqa: BLE001
            return 0.30

    def _name(self, eid: str) -> str:
        st = self.c.hass.states.get(eid)
        return str((st.attributes.get("friendly_name") if st else None) or eid)

    def anzeige(self) -> dict[str, Any]:
        p = self._preis()
        g = self.verlauf[-1][1] if self.verlauf else None
        liste = sorted(self.geraete.items(), key=lambda x: -x[1])[:15]
        return {
            "aktiv": bool(_f(self.c.cfg("stromfresser_aktiv"), 1)),
            "grundlast": g,
            "kosten_jahr": round(g * 8.76 * p) if g is not None else None,
            "verlauf": self.verlauf[-30:],
            "geraete": [{"id": e, "name": self._name(e), "w": w, "kosten_jahr": round(w * 8.76 * p), "plus": round(w - self.geraete_alt[e], 1) if e in self.geraete_alt else None} for e, w in liste],
            "haus_sensor": bool(self.c.ent("haus_verbrauch")),
            "speicher": bool(_f(self.c.cfg("hat_speicher"), 0)),
        }


# ================================================================ Tagesbericht
class Tagesbericht:
    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self._gesendet = ""

    def text(self) -> tuple[str, str]:
        c = self.c
        teile: list[str] = []
        try:
            t = c.labor.tag or {}
            if t.get("strom", 0) > 0.05 or t.get("sats", 0) > 0:
                pv_q = (t.get("pv", 0) / t["strom"] * 100) if t.get("strom") else 0
                sats = f"{t.get('sats', 0):,.0f}".replace(",", ".")
                eur = f"{t.get('eur', 0):.2f}".replace(".", ",")
                kwh = f"{t.get('strom', 0):.1f}".replace(".", ",")
                teile.append(f"⛏️ Mining: {sats} sats ({eur} €), {kwh} kWh, davon {pv_q:.0f} % Sonne")
        except Exception:  # noqa: BLE001
            pass
        try:
            km = c.km.anzeige() if hasattr(c, "km") else None
            if km and km.get("liste"):
                laufen = sum(1 for m in km["liste"] if m.get("laeuft"))
                teile.append(f"🎰 Kleine Miner: {laufen} von {len(km['liste'])} laufen")
        except Exception:  # noqa: BLE001
            pass
        try:
            ph, pm = c.prog("heute"), c.prog("morgen")
            if pm is not None:
                teile.append(f"☀️ PV morgen ca. {pm:.0f} kWh" + (f" (heute {ph:.0f})" if ph is not None else ""))
        except Exception:  # noqa: BLE001
            pass
        try:
            pct = c.puffer_pct()
            if pct is not None and not c.ueberschuss():
                waerme = (c.labor.tag or {}).get("kwh", 0)
                oel = (c.labor.tag or {}).get("oel")
                teile.append(f"🔥 Puffer {pct:.0f} %, Miner-Wärme heute {waerme:.0f} kWh" + (" – Öl lief heute" if oel else " – ölfrei 👍" if c.cfg("oel_aktiv") else ""))
        except Exception:  # noqa: BLE001
            pass
        try:
            day = ((c.wetter.daten or {}).get("daily") or {}) if getattr(c, "wetter", None) else {}
            if len(day.get("time") or []) > 1:
                code = int(day["weather_code"][1])
                txt = "☀️" if code <= 1 else "⛅" if code <= 3 else "🌫️" if code <= 48 else "🌧️" if code <= 67 else "❄️" if code <= 77 else "🌦️" if code <= 82 else "🌨️" if code <= 86 else "⛈️"
                teile.append(f"⛅ Morgen {day['temperature_2m_min'][1]:.0f}…{day['temperature_2m_max'][1]:.0f} °C {txt}".rstrip())
        except Exception:  # noqa: BLE001
            pass
        try:
            morgen = [t for t in c.muell.anzeige() if t.get("tage") == 1]
            if morgen:
                teile.append("🗑️ Morgen: " + ", ".join(str(t.get("name") or t.get("art") or "") for t in morgen))
        except Exception:  # noqa: BLE001
            pass
        try:
            w = [x for x in c.haushalt.wartung_anzeige() if x["in_tagen"] is not None and x["in_tagen"] <= 3]
            if w:
                teile.append("🔧 " + ", ".join(x["name"] for x in w[:3]))
            v = c.haushalt.vorrat_anzeige()["oel"]
            if v.get("aktiv") and v.get("pct") is not None:
                teile.append(f"🛢️ Öl {v['pct']:.0f} %" + (f", reicht bis {v['reicht']}" if v.get("reicht") else ""))
        except Exception:  # noqa: BLE001
            pass
        try:
            warn = [m["titel"] for m in c.waechter.anzeige()["meldungen"]] + [f"Fühler: {p['name']}" for p in c.fuehler.anzeige()]
            if warn:
                teile.append("⚠️ " + "; ".join(warn[:3]))
        except Exception:  # noqa: BLE001
            pass
        try:
            if c.urlaub.aktiv:
                teile.append("🏝️ Urlaubsmodus aktiv")
        except Exception:  # noqa: BLE001
            pass
        return f"📋 Tagesbericht {date.today().strftime('%d.%m.')}", "\n".join(teile) or "Alles ruhig heute."

    def tick(self) -> None:
        c = self.c
        an = _f(c.cfg("bericht_aktiv"), 0) or (getattr(c, "urlaub", None) and c.urlaub.aktiv and _f(c.cfg("urlaub_bericht"), 1))
        if not an:
            return
        jetzt = datetime.now()
        heute = date.today().isoformat()
        if self._gesendet == heute or jetzt.hour != int(_f(c.cfg("bericht_uhr"), 20)) or jetzt.minute < int(_f(c.cfg("bericht_min"), 0)):
            return
        self._gesendet = heute
        self.senden()

    def senden(self) -> bool:
        titel, text = self.text()
        n = getattr(self.c, "notifier", None)
        return bool(n and n._send("bericht", titel, text, [], force=True))


# ================================================================ Urlaubsmodus
class Urlaub:
    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.aktiv = False
        self.bis: float | None = None
        self.seit: float | None = None
        self._licht: dict[str, float] = {}  # entity → aus um (ts)
        self._last = -1e9

    def laden(self, d: dict[str, Any] | None) -> None:
        d = d or {}
        self.aktiv = bool(d.get("aktiv"))
        self.bis = d.get("bis") if isinstance(d.get("bis"), (int, float)) else None
        self.seit = d.get("seit") if isinstance(d.get("seit"), (int, float)) else None

    def daten(self) -> dict[str, Any]:
        return {"aktiv": self.aktiv, "bis": self.bis, "seit": self.seit}

    def setzen(self, an: bool, bis: float | None = None) -> None:
        self.aktiv = bool(an)
        self.bis = bis if an else None
        self.seit = time.time() if an else None
        try:
            self.c.raeume.abwesend_setzen(an, bis if an else None)
        except Exception:  # noqa: BLE001
            pass
        if not an:
            self.c.hass.async_create_task(self._alle_aus())
        self.c.save()

    def lichter(self) -> list[str]:
        return [x.strip() for x in re.split(r"[,\s]+", str(self.c.cfg("urlaub_lichter") or "")) if x.strip().startswith(("light.", "switch."))][:12]

    def ww_soll(self, normal: float) -> float:
        if self.aktiv:
            return _f(self.c.cfg("urlaub_ww"), 0)
        return normal

    async def _schalten(self, eid: str, an: bool) -> None:
        dom = eid.split(".")[0]
        try:
            await self.c.hass.services.async_call(dom, "turn_on" if an else "turn_off", {"entity_id": eid}, blocking=False)
        except Exception:  # noqa: BLE001
            pass

    async def _alle_aus(self) -> None:
        for eid in list(self._licht):
            await self._schalten(eid, False)
        self._licht.clear()

    async def tick(self) -> None:
        if self.aktiv and self.bis and time.time() >= self.bis:
            self.setzen(False)
            n = getattr(self.c, "notifier", None)
            if n:
                n._send("urlaub", "🏝️ Urlaubsmodus beendet", "Willkommen zurück – Räume und Warmwasser laufen wieder normal.", [], force=True)
            return
        if not self.aktiv:
            return
        mono = time.monotonic()
        if mono - self._last < 60:
            return
        self._last = mono
        # Anwesenheit simulieren: abends zufällig 1–2 Lichter für 20–90 min
        lichter = self.lichter()
        if not lichter:
            return
        jetzt = time.time()
        for eid, aus in list(self._licht.items()):
            if jetzt >= aus:
                await self._schalten(eid, False)
                self._licht.pop(eid)
        h = datetime.now().hour
        ab = self._dunkel_ab()
        if not (ab <= h < int(_f(self.c.cfg("urlaub_sim_bis"), 23))):
            if self._licht:
                await self._alle_aus()
            return
        if len(self._licht) < 2 and random.random() < 0.08:
            frei = [e for e in lichter if e not in self._licht]
            if frei:
                eid = random.choice(frei)
                self._licht[eid] = jetzt + random.randint(20, 90) * 60
                await self._schalten(eid, True)

    def _dunkel_ab(self) -> int:
        try:
            day = ((self.c.wetter.daten or {}).get("daily") or {})
            un = day["sunset"][0]
            return int(un[11:13])
        except Exception:  # noqa: BLE001
            return 17

    def anzeige(self) -> dict[str, Any]:
        return {"aktiv": self.aktiv, "bis": self.bis, "seit": self.seit, "lichter": self.lichter(), "an": list(self._licht)}


def bericht_anonym(daten: Any) -> Any:
    """Diagnose für Tester: IP-Adressen, Bitcoin-Adressen, E-Mails, Koordinaten und Namen unkenntlich machen."""
    ip = re.compile(r"\b(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})\b")
    btc = re.compile(r"\b(bc1[0-9a-z]{20,}|[13][a-km-zA-HJ-NP-Z1-9]{25,34})\b")
    mail = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
    geheim = re.compile(r"(passw|token|secret|adresse|address|worker|user|notify|lat|lon|ort|ical|kalender|stratum|url)", re.I)

    def text(s: str) -> str:
        s = ip.sub(lambda m: f"{m.group(1)}.{m.group(2)}.x.x", s)
        s = btc.sub("bc1…", s)
        return mail.sub("…@…", s)

    def geh(x: Any, schluessel: str = "") -> Any:
        if isinstance(x, dict):
            return {k: ("***" if geheim.search(str(k)) and x[k] not in (None, "", 0, [], {}) and not isinstance(x[k], (dict, list)) else geh(v, str(k))) for k, v in x.items()}
        if isinstance(x, list):
            return [geh(v, schluessel) for v in x]
        if isinstance(x, str):
            return text(x)
        return x

    return geh(daten)
