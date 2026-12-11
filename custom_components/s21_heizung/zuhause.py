"""Zuhause: Wetterbericht (Open-Meteo + DWD-Warnungen über Bright Sky), Müllkalender, Sats-Spardose.

Alles ohne andere Integration. Der Müllkalender nutzt zusätzlich die Kalender der Integration
„Waste Collection Schedule“, wenn sie installiert ist, oder einen iCal-Link der Gemeinde.
"""

from __future__ import annotations

import asyncio
import logging
import re
import time
from datetime import date, datetime, timedelta
from typing import Any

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

# ---------------------------------------------------------------- Wetter
WETTER_URL = (
    "https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
    "&current=temperature_2m,apparent_temperature,relative_humidity_2m,precipitation,weather_code,cloud_cover,"
    "wind_speed_10m,wind_gusts_10m,wind_direction_10m,pressure_msl,is_day"
    "&hourly=temperature_2m,apparent_temperature,precipitation_probability,precipitation,weather_code,wind_speed_10m,cloud_cover,shortwave_radiation,is_day"
    "&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max,sunrise,sunset,"
    "uv_index_max,wind_speed_10m_max,wind_gusts_10m_max,sunshine_duration,shortwave_radiation_sum"
    "&timezone=auto&forecast_days=10&wind_speed_unit=kmh"
)
GEO_URL = "https://geocoding-api.open-meteo.com/v1/search?name={q}&count=8&language=de&format=json"
WARN_URL = "https://api.brightsky.dev/alerts?lat={lat}&lon={lon}"


def _f(v: Any, d: float = 0.0) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return d


class Wetter:
    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.daten: dict[str, Any] = {}
        self.warnungen: list[dict[str, Any]] = []
        self.fehler: str | None = None
        self._at = -1e9
        self._ort_key = ""
        self._gemeldet: set[str] = set()

    def ort(self) -> tuple[float, float, str]:
        lat = _f(self.c.cfg("wetter_lat"), 0)
        lon = _f(self.c.cfg("wetter_lon"), 0)
        name = str(self.c.cfg("wetter_ort") or "")
        if not lat and not lon:
            lat, lon = float(self.c.hass.config.latitude or 0), float(self.c.hass.config.longitude or 0)
            name = name or (self.c.hass.config.location_name or "Zuhause")
        return lat, lon, name

    async def abrufen(self, sofort: bool = False) -> None:
        lat, lon, name = self.ort()
        key = f"{lat:.3f},{lon:.3f}"
        if not sofort and key == self._ort_key and time.monotonic() - self._at < 1800:
            return
        self._at = time.monotonic()
        self._ort_key = key
        from homeassistant.helpers.aiohttp_client import async_get_clientsession

        s = async_get_clientsession(self.c.hass)
        try:
            async with asyncio.timeout(20):
                async with s.get(WETTER_URL.format(lat=lat, lon=lon)) as r:
                    if r.status != 200:
                        raise RuntimeError(f"HTTP {r.status}")
                    d = await r.json(content_type=None)
            self.daten = {**d, "ort": name, "lat": lat, "lon": lon, "abgerufen": time.time()}
            self.fehler = None
        except Exception as err:  # noqa: BLE001
            self.fehler = f"Wetterdaten nicht abrufbar ({err or 'Zeitüberschreitung'})"
            _LOGGER.debug("Wetter: Abruf fehlgeschlagen", exc_info=True)
        try:
            async with asyncio.timeout(15):
                async with s.get(WARN_URL.format(lat=lat, lon=lon)) as r:
                    w = await r.json(content_type=None) if r.status == 200 else {}
            self.warnungen = [
                {
                    "titel": a.get("headline_de") or a.get("headline_en") or a.get("event_de") or "",
                    "text": (a.get("description_de") or a.get("description_en") or "")[:600],
                    "stufe": a.get("severity") or "",
                    "von": a.get("onset"),
                    "bis": a.get("expires"),
                    "art": a.get("event_de") or a.get("event_en") or "",
                    "id": str(a.get("id") or a.get("alert_id") or ""),
                }
                for a in (w.get("alerts") or [])
                if isinstance(a, dict)
            ][:10]
        except Exception:  # noqa: BLE001 – Warnungen gibt es nur für Deutschland
            self.warnungen = []
        if self.c.cfg("wetter_push"):
            await self._wetter_aktionen()

    async def _wetter_aktionen(self) -> None:
        """Warnung → Push mit passenden Tipps; je nach Einstellung Rollläden bei Sturm hoch / bei Hitze zu."""
        from datetime import datetime

        from .wetteraktion import planen

        cfg = {k: self.c.cfg(k) for k in ("wetter_aktion_ab", "wetter_sturm_hoch", "wetter_hitze_zu")}
        neu = planen(self.warnungen, cfg, self._gemeldet)
        bekannt = {m["id"] for m in neu}
        # unbekannte Warnungsarten ab „Unwetter“ weiter wie bisher melden
        for a in self.warnungen:
            if a["id"] and a["id"] not in self._gemeldet and a["id"] not in bekannt and a["stufe"] in ("severe", "extreme"):
                self._gemeldet.add(a["id"])
                self.c.notifier._send("unwetter", f"⚠️ {a['titel']}", a["text"][:250], [], force=True)
        tag = 9 <= datetime.now().hour < 19
        for m in neu:
            self._gemeldet.add(m["id"])
            for eid in m["auf"]:
                await self.c.dienst("cover", "open_cover", {"entity_id": eid}, blocking=False)
            if m["zu"] and tag:
                for eid in m["zu"]:
                    await self.c.dienst("cover", "close_cover", {"entity_id": eid}, blocking=False)
            text = m["text"] if (not m["zu"] or tag) else m["text"].replace("Rollläden schließen", "Rollläden morgen früh schließen")
            self.c.notifier._send(f"wetter_{m['art']}", m["titel"], text[:300], [], force=True)
            ereignisse = _ere()

            ereignisse.merken("wetter", m["titel"], text, "wetter_aktion")
            self.aktionen_log = ([{"t": time.time(), "titel": m["titel"], "text": text}] + list(getattr(self, "aktionen_log", [])))[:10]

    async def suchen(self, q: str) -> list[dict[str, Any]]:
        from urllib.parse import quote

        from homeassistant.helpers.aiohttp_client import async_get_clientsession

        async with asyncio.timeout(10):
            async with async_get_clientsession(self.c.hass).get(GEO_URL.format(q=quote(q.strip()))) as r:
                d = await r.json(content_type=None)
        return [
            {
                "name": x.get("name"),
                "region": ", ".join(str(v) for v in (x.get("admin1"), x.get("country")) if v),
                "lat": x.get("latitude"),
                "lon": x.get("longitude"),
                "plz": (x.get("postcodes") or [""])[0],
            }
            for x in (d.get("results") or [])
        ]

    def kurz(self) -> dict[str, Any]:
        """Kleine Zusammenfassung für die Status-Attribute (Karte, Übersicht)."""
        cur = (self.daten or {}).get("current") or {}
        day = (self.daten or {}).get("daily") or {}
        if not cur:
            return {"fehler": self.fehler}
        return {
            "ort": self.daten.get("ort"),
            "temp": cur.get("temperature_2m"),
            "code": cur.get("weather_code"),
            "tag": cur.get("is_day"),
            "max": (day.get("temperature_2m_max") or [None])[0],
            "min": (day.get("temperature_2m_min") or [None])[0],
            "regen": (day.get("precipitation_probability_max") or [None])[0],
            "warnungen": len(self.warnungen),
        }


# ---------------------------------------------------------------- Müll
ARTEN = [
    ("bio", "🟤", "#8d6e63", ("bio", "kompost", "grün", "gruen", "organic")),
    ("papier", "🔵", "#1e88e5", ("papier", "pappe", "blau", "paper", "ppk")),
    ("gelb", "🟡", "#fdd835", ("gelb", "wertstoff", "verpackung", "leichtverp", "lvp", "plastic")),
    ("glas", "🟢", "#43a047", ("glas", "glass")),
    ("sperr", "🛋️", "#8e24aa", ("sperr", "bulky")),
    ("schad", "☣️", "#e53935", ("schadstoff", "sonder", "problem", "hazard")),
    ("baum", "🎄", "#2e7d32", ("weihnacht", "tannen", "baum", "christbaum")),
    ("rest", "⚫", "#546e7a", ("rest", "haus", "grau", "schwarz", "general", "residual")),
]


def art_von(name: str) -> tuple[str, str, str]:
    n = (name or "").lower()
    for art, icon, farbe, worte in ARTEN:
        if any(w in n for w in worte):
            return art, icon, farbe
    return "sonst", "🗑️", "#78909c"


def _ics_datum(wert: str) -> date | None:
    m = re.match(r"(\d{4})(\d{2})(\d{2})", wert.strip())
    if not m:
        return None
    try:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def ics_lesen(text: str, von: date, bis: date) -> list[tuple[date, str]]:
    """Einfacher iCal-Leser für Abfallkalender: VEVENT mit DTSTART, SUMMARY, optional RRULE (DAILY/WEEKLY/MONTHLY)."""
    text = re.sub(r"\r?\n[ \t]", "", text)  # gefaltete Zeilen
    out: list[tuple[date, str]] = []
    for block in re.findall(r"BEGIN:VEVENT(.*?)END:VEVENT", text, re.S):
        felder: dict[str, str] = {}
        exdates: set[date] = set()
        for zeile in block.splitlines():
            if ":" not in zeile:
                continue
            k, v = zeile.split(":", 1)
            name = k.split(";", 1)[0].upper()
            if name == "EXDATE":
                for x in v.split(","):
                    d = _ics_datum(x)
                    if d:
                        exdates.add(d)
            else:
                felder.setdefault(name, v.strip())
        start = _ics_datum(felder.get("DTSTART", ""))
        titel = felder.get("SUMMARY", "").replace("\\,", ",").replace("\\n", " ").strip()
        if not start or not titel:
            continue
        rule = felder.get("RRULE", "")
        if not rule:
            if von <= start <= bis:
                out.append((start, titel))
            continue
        teile = dict(p.split("=", 1) for p in rule.split(";") if "=" in p)
        freq = teile.get("FREQ", "")
        intervall = max(1, int(teile.get("INTERVAL", "1") or 1))
        anzahl = int(teile.get("COUNT", "0") or 0)
        ende = _ics_datum(teile.get("UNTIL", "")) or bis
        d, n = start, 0
        while d <= min(ende, bis) and n < 2000:
            n += 1
            if d >= von and d not in exdates:
                out.append((d, titel))
            if anzahl and n >= anzahl:
                break
            if freq == "DAILY":
                d += timedelta(days=intervall)
            elif freq == "WEEKLY":
                d += timedelta(weeks=intervall)
            elif freq == "MONTHLY":
                mo = d.month - 1 + intervall
                try:
                    d = d.replace(year=d.year + mo // 12, month=mo % 12 + 1)
                except ValueError:
                    break
            elif freq == "YEARLY":
                try:
                    d = d.replace(year=d.year + intervall)
                except ValueError:
                    break
            else:
                break
    return sorted(out)


class Muell:
    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.termine: list[dict[str, Any]] = []
        self.quelle = ""
        self.fehler: str | None = None
        self._at = -1e9
        self._push_tag = ""

    def kalender(self) -> list[str]:
        """Eingetragene Kalender, sonst automatisch die der Waste-Collection-Schedule-Integration."""
        eigene = [x.strip() for x in str(self.c.cfg("muell_kalender") or "").split(",") if x.strip().startswith("calendar.")]
        if eigene:
            return eigene
        try:
            from homeassistant.helpers import entity_registry as er

            reg = er.async_get(self.c.hass)
            return sorted(e.entity_id for e in reg.entities.values() if e.platform == "waste_collection_schedule" and e.domain == "calendar")
        except Exception:  # noqa: BLE001
            return []

    async def abrufen(self, sofort: bool = False) -> None:
        if not sofort and time.monotonic() - self._at < 3 * 3600:
            return
        self._at = time.monotonic()
        from homeassistant.util import dt as dt_util

        heute = dt_util.now().date()
        bis = heute + timedelta(days=90)
        gefunden: list[tuple[date, str]] = []
        quellen = []
        fehler = []
        kal = self.kalender()
        if kal and self.c.hass.services.has_service("calendar", "get_events"):
            try:
                start = dt_util.start_of_local_day()
                resp = await self.c.dienst(
                    "calendar", "get_events",
                    {"entity_id": kal, "start_date_time": start.isoformat(), "end_date_time": (start + timedelta(days=90)).isoformat()},
                    blocking=True, return_response=True,
                )
                for _eid, inhalt in (resp or {}).items():
                    for ev in (inhalt or {}).get("events") or []:
                        d = _ics_datum(str(ev.get("start") or "").replace("-", ""))
                        if d:
                            gefunden.append((d, str(ev.get("summary") or "")))
                quellen.append("Kalender " + ", ".join(kal))
            except Exception as err:  # noqa: BLE001
                fehler.append(f"Kalender: {err}")
        url = str(self.c.cfg("muell_ical") or "").strip()
        if url.startswith("http"):
            from homeassistant.helpers.aiohttp_client import async_get_clientsession

            try:
                async with asyncio.timeout(20):
                    async with async_get_clientsession(self.c.hass).get(url) as r:
                        if r.status != 200:
                            raise RuntimeError(f"HTTP {r.status}")
                        text = await r.text()
                gefunden += ics_lesen(text, heute, bis)
                quellen.append("iCal-Link")
            except Exception as err:  # noqa: BLE001
                fehler.append(f"iCal: {err or 'nicht abrufbar'}")
        uniq = sorted({(d, t.strip()) for d, t in gefunden if t.strip()})
        self.termine = []
        for d, t in uniq:
            art, icon, farbe = art_von(t)
            self.termine.append({"datum": d.isoformat(), "name": t, "art": art, "icon": icon, "farbe": farbe, "tage": (d - heute).days})
        self.quelle = " + ".join(quellen)
        self.fehler = "; ".join(fehler) or (None if quellen else "Keine Quelle: Waste Collection Schedule installieren oder iCal-Link eintragen.")

    def tick_push(self) -> None:
        """Am Vorabend zur eingestellten Uhrzeit erinnern."""
        if not self.c.cfg("muell_push"):
            return
        from homeassistant.util import dt as dt_util

        jetzt = dt_util.now()
        if jetzt.hour < int(_f(self.c.cfg("muell_push_uhr"), 18)):
            return
        tag = jetzt.date().isoformat()
        if self._push_tag == tag:
            return
        morgen = (jetzt.date() + timedelta(days=1)).isoformat()
        arten = [f"{t['icon']} {t['name']}" for t in self.termine if t["datum"] == morgen]
        self._push_tag = tag
        if arten:
            self.c.notifier._send("muell", "🗑️ Morgen wird abgeholt", ", ".join(arten) + " – Tonne heute rausstellen.", [], force=True)

    def anzeige(self) -> list[dict[str, Any]]:
        from homeassistant.util import dt as dt_util

        heute = dt_util.now().date()
        out = []
        for t in self.termine:
            d = date.fromisoformat(t["datum"])
            if d >= heute:
                out.append({**t, "tage": (d - heute).days})
        return out


# ---------------------------------------------------------------- Sats-Spardose
class Spardose:
    """Bitcoin-Adressen nur lesend über mempool.space beobachten."""

    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.stand: dict[str, Any] = {}
        self.fehler: str | None = None
        self._at = -1e9

    def adressen(self) -> list[str]:
        from .lotto import adresse_ok

        return [a.strip() for a in str(self.c.cfg("spar_adressen") or "").split(",") if adresse_ok(a.strip())][:10]

    async def abrufen(self, sofort: bool = False) -> None:
        adr = self.adressen()
        if not adr:
            self.stand, self.fehler = {}, None
            return
        if not sofort and time.monotonic() - self._at < 900:
            return
        self._at = time.monotonic()
        from homeassistant.helpers.aiohttp_client import async_get_clientsession

        s = async_get_clientsession(self.c.hass)
        summe, unbest = 0, 0
        eingang: list[dict[str, Any]] = []
        try:
            for a in adr:
                async with asyncio.timeout(15):
                    async with s.get(f"https://mempool.space/api/address/{a}") as r:
                        d = await r.json(content_type=None)
                cs, ms = d.get("chain_stats") or {}, d.get("mempool_stats") or {}
                summe += int(cs.get("funded_txo_sum", 0)) - int(cs.get("spent_txo_sum", 0))
                unbest += int(ms.get("funded_txo_sum", 0)) - int(ms.get("spent_txo_sum", 0))
                async with asyncio.timeout(15):
                    async with s.get(f"https://mempool.space/api/address/{a}/txs") as r:
                        txs = await r.json(content_type=None)
                for tx in (txs or [])[:25]:
                    wert = sum(int(o.get("value", 0)) for o in tx.get("vout") or [] if o.get("scriptpubkey_address") == a)
                    weg = sum(int((i.get("prevout") or {}).get("value", 0)) for i in tx.get("vin") or [] if (i.get("prevout") or {}).get("scriptpubkey_address") == a)
                    if wert - weg > 0:
                        st = tx.get("status") or {}
                        eingang.append({"sats": wert - weg, "zeit": st.get("block_time"), "bestaetigt": bool(st.get("confirmed")), "txid": tx.get("txid", "")[:16]})
                await asyncio.sleep(0.3)
            eingang.sort(key=lambda x: x["zeit"] or 9e12, reverse=True)
            alt = self.stand.get("sats")
            self.stand = {"sats": summe, "unbestaetigt": unbest, "eingang": eingang[:15], "abgerufen": time.time()}
            self.fehler = None
            if alt is not None and summe > alt and self.c.cfg("spar_push"):
                self.c.notifier._send("spardose", "🐷 Neue Sats angekommen", f"+{summe - alt:,} sats – jetzt {summe:,} sats in der Spardose.".replace(",", "."), [], force=True)
        except Exception as err:  # noqa: BLE001
            self.fehler = f"mempool.space nicht erreichbar ({err or 'Zeitüberschreitung'})"

    def anzeige(self) -> dict[str, Any]:
        if not self.adressen():
            return {}
        return {**self.stand, "ziel": _f(self.c.cfg("spar_ziel_sats"), 0), "fehler": self.fehler, "adressen": len(self.adressen())}
