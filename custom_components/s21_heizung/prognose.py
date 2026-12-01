"""Eigene PV-Prognose – ohne andere Integration.

Zwei Wege:
- „openmeteo“: Einstrahlung auf die geneigte Modulfläche direkt von Open-Meteo (kostenlos, ohne Konto,
  Daten CC BY 4.0) für bis zu zwei Dachflächen.
- „wetter“: nur mit der Wetter-Entität von Home Assistant (Bewölkung je Stunde) und einem eigenen
  Sonnenstands-/Klarhimmelmodell.
Beides wird mit der echten Erzeugung der letzten 30 Tage je Tagesstunde nachkalibriert (lernt Verschattung,
Ausrichtungsfehler, Schnee usw.).
"""

from __future__ import annotations

import logging
import math
import time
from datetime import datetime, timedelta, timezone
from typing import Any

_LOGGER = logging.getLogger(__name__)
URL = "https://api.open-meteo.com/v1/forecast"
QUELLE_OM = "Open-Meteo.com (CC BY 4.0)"


def _lokal(ts: float) -> datetime:
    try:
        from homeassistant.util import dt as dt_util

        return dt_util.as_local(datetime.fromtimestamp(ts, timezone.utc))
    except Exception:  # noqa: BLE001 – Tests ohne Home Assistant
        return datetime.fromtimestamp(ts)


# ---------------------------------------------------------------- Physik
def sonnenstand(t: datetime, lat: float, lon: float) -> tuple[float, float]:
    """(Höhe, Azimut) in Grad; Azimut 0 = Süd, −90 = Ost, +90 = West (NOAA-Näherung)."""
    t = t.astimezone(timezone.utc)
    doy = t.timetuple().tm_yday
    h = t.hour + t.minute / 60 + t.second / 3600
    g = 2 * math.pi / 365 * (doy - 1 + (h - 12) / 24)
    decl = 0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g) + 0.000907 * math.sin(2 * g) - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g)
    eqt = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g) - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
    tst = h * 60 + eqt + 4 * lon
    ha = math.radians(tst / 4 - 180)
    la = math.radians(lat)
    cosz = math.sin(la) * math.sin(decl) + math.cos(la) * math.cos(decl) * math.cos(ha)
    cosz = max(-1.0, min(1.0, cosz))
    z = math.acos(cosz)
    hoehe = 90 - math.degrees(z)
    az = math.degrees(math.atan2(math.sin(ha), math.cos(ha) * math.sin(la) - math.tan(decl) * math.cos(la)))
    return hoehe, az


def poa_klar(hoehe: float, az: float, neigung: float, ausrichtung: float, bewoelkung: float | None = None) -> float:
    """Einstrahlung auf die Modulfläche (W/m²) bei klarem Himmel, optional mit Bewölkung (0–100 %)."""
    if hoehe <= 0:
        return 0.0
    cosz = math.sin(math.radians(hoehe))
    ghi = 1098 * cosz * math.exp(-0.057 / max(cosz, 0.01))  # Haurwitz
    if bewoelkung is not None:
        c = max(0.0, min(1.0, bewoelkung / 100))
        ghi *= 1 - 0.75 * c**3.4  # Kasten & Czeplak
        anteil_diffus = 0.15 + 0.75 * c
    else:
        anteil_diffus = 0.15
    dhi = ghi * anteil_diffus
    dni = (ghi - dhi) / max(cosz, 0.05)
    b, a = math.radians(neigung), math.radians(ausrichtung)
    zen, saz = math.radians(90 - hoehe), math.radians(az)
    cos_aoi = math.cos(zen) * math.cos(b) + math.sin(zen) * math.sin(b) * math.cos(saz - a)
    return max(0.0, dni * max(0.0, cos_aoi) + dhi * (1 + math.cos(b)) / 2 + ghi * 0.2 * (1 - math.cos(b)) / 2)


def leistung_w(poa: float, kwp: float, temp: float | None, verlust_pct: float) -> float:
    """Gleichstrom → Wechselstrom grob: kWp × Einstrahlung/1000 × Temperatur × Verluste."""
    if poa <= 0 or kwp <= 0:
        return 0.0
    t_zelle = (temp if temp is not None else 15.0) + poa / 800 * 25
    temp_f = max(0.75, 1 - 0.004 * (t_zelle - 25))
    return kwp * 1000 * poa / 1000 * temp_f * (1 - verlust_pct / 100)


# ---------------------------------------------------------------- Lernen
def kappen(je_flaeche: list[tuple[dict[str, float], dict[int, float]]], wr_max: dict[int, float]) -> dict[int, float]:
    """Dachflächen je Wechselrichter zusammenzählen, dort begrenzen, dann alles summieren."""
    je_wr: dict[int, dict[int, float]] = {}
    for f, reihe in je_flaeche:
        wr = int(f.get("wr") or 1)
        ziel = je_wr.setdefault(wr, {})
        for t, w in reihe.items():
            ziel[t] = ziel.get(t, 0.0) + w
    summe: dict[int, float] = {}
    for wr, reihe in je_wr.items():
        grenze = float(wr_max.get(wr) or 0)
        for t, w in reihe.items():
            summe[t] = summe.get(t, 0.0) + (min(w, grenze) if grenze > 0 else w)
    return summe


def faktoren(lern: dict[str, list[list[float]]]) -> tuple[dict[int, float], float, int]:
    """Korrektur je Tagesstunde aus [fc_wh, ist_wh]-Paaren. Rückgabe (je Stunde, gesamt, Tage)."""
    alle_fc = alle_ist = 0.0
    tage = set()
    roh: dict[int, tuple[float, float, int]] = {}
    for h, paare in lern.items():
        fc = sum(p[1] for p in paare if p[1] > 50)
        ist = sum(p[2] for p in paare if p[1] > 50)
        n = sum(1 for p in paare if p[1] > 50)
        tage.update(p[0] for p in paare)
        roh[int(h)] = (fc, ist, n)
        alle_fc += fc
        alle_ist += ist
    gesamt = max(0.3, min(1.6, alle_ist / alle_fc)) if alle_fc > 2000 else 1.0
    out = {}
    for h, (fc, ist, n) in roh.items():
        f = max(0.3, min(1.6, ist / fc)) if fc > 200 else gesamt
        w = n / (n + 5)
        out[h] = w * f + (1 - w) * gesamt
    return out, gesamt, len(tage)


class Prognose:
    """Hält die Stundenprognose (Wh je Stundenbeginn, UTC) und lernt aus der echten Erzeugung."""

    def __init__(self, data: dict[str, Any] | None) -> None:
        d = data or {}
        self.roh: dict[int, float] = {int(k): v for k, v in (d.get("roh") or {}).items()}  # Unix-s Stundenbeginn → Wh
        self.lern: dict[str, list[list[float]]] = d.get("lern") or {}
        self.stand: float = float(d.get("stand") or 0)
        self.fehler: str | None = None
        self.quelle = d.get("quelle") or ""
        self._stunde_t: int | None = None
        self._stunde_ist = 0.0
        self._last_mono = 0.0
        self._abdeckung = 0.0
        self.geaendert = False

    def daten(self) -> dict[str, Any]:
        jetzt = time.time()
        return {"roh": {str(k): v for k, v in self.roh.items() if k > jetzt - 2 * 86400}, "lern": self.lern, "stand": self.stand, "quelle": self.quelle}

    # -------------------------------------------- Abrufen
    async def abrufen_openmeteo(self, hass: Any, lat: float, lon: float, flaechen: list[dict[str, float]], verlust: float, wr_max: dict[int, float]) -> None:
        from homeassistant.helpers.aiohttp_client import async_get_clientsession

        ses = async_get_clientsession(hass)
        je_flaeche: list[tuple[dict[str, float], dict[int, float]]] = []
        for f in flaechen:
            reihe: dict[int, float] = {}
            params = {
                "latitude": round(lat, 4), "longitude": round(lon, 4),
                "hourly": "global_tilted_irradiance,temperature_2m",
                "tilt": round(f["neigung"]), "azimuth": round(f["ausrichtung"]),
                "forecast_days": 3, "past_days": 1, "timezone": "UTC", "timeformat": "unixtime",
            }
            async with ses.get(URL, params=params, timeout=30) as r:
                if r.status != 200:
                    raise RuntimeError(f"Open-Meteo HTTP {r.status}")
                js = await r.json(content_type=None)
            h = js.get("hourly") or {}
            for t, gti, temp in zip(h.get("time") or [], h.get("global_tilted_irradiance") or [], h.get("temperature_2m") or []):
                if t is None or gti is None:
                    continue
                start = int(t) - 3600  # Strahlung = Mittel der vorangehenden Stunde
                reihe[start] = leistung_w(float(gti), f["kwp"], temp, verlust)
            je_flaeche.append((f, reihe))
        summe = kappen(je_flaeche, wr_max)
        self.roh = {k: round(v, 1) for k, v in summe.items()}
        self.quelle = QUELLE_OM
        self.stand = time.time()
        self.fehler = None
        self.geaendert = True

    async def abrufen_wetter(self, hass: Any, wetter: str, lat: float, lon: float, flaechen: list[dict[str, float]], verlust: float, wr_max: dict[int, float]) -> None:
        res = await hass.services.async_call("weather", "get_forecasts", {"entity_id": wetter, "type": "hourly"}, blocking=True, return_response=True)
        liste = ((res or {}).get(wetter) or {}).get("forecast") or []
        je_flaeche: list[tuple[dict[str, float], dict[int, float]]] = [(f, {}) for f in flaechen]
        for p in liste:
            try:
                t0 = datetime.fromisoformat(str(p.get("datetime")).replace("Z", "+00:00"))
            except ValueError:
                continue
            cc = p.get("cloud_coverage")
            temp = p.get("temperature")
            start = int(t0.timestamp()) // 3600 * 3600
            for m in (10, 30, 50):  # drei Stützpunkte je Stunde
                ho, az = sonnenstand(datetime.fromtimestamp(start + m * 60, timezone.utc), lat, lon)
                for f, reihe in je_flaeche:
                    reihe[start] = reihe.get(start, 0.0) + leistung_w(poa_klar(ho, az, f["neigung"], f["ausrichtung"], cc if cc is not None else 50), f["kwp"], temp, verlust) / 3
        summe = kappen(je_flaeche, wr_max)
        if not summe:
            raise RuntimeError("Wetter-Entität liefert keine Stundenvorhersage")
        # bereits vergangene Stunden von heute behalten
        heute0 = int(time.time()) // 86400 * 86400 - 86400
        self.roh = {**{k: v for k, v in self.roh.items() if k >= heute0 and k not in summe}, **{k: round(v, 1) for k, v in summe.items()}}
        self.quelle = f"Wetter-Entität {wetter} + eigenes Sonnenmodell"
        self.stand = time.time()
        self.fehler = None
        self.geaendert = True

    # -------------------------------------------- Lernen aus der echten Erzeugung
    def messen(self, pv_w: float | None, mono: float, lernen: bool) -> None:
        """Alle 15 s mit der aktuellen PV-Leistung aufrufen."""
        jetzt = int(time.time())
        stunde = jetzt // 3600 * 3600
        sek = min(120.0, mono - self._last_mono) if self._last_mono else 0.0
        self._last_mono = mono
        if self._stunde_t is None:
            self._stunde_t = stunde
        if stunde != self._stunde_t:
            fc = self.roh.get(self._stunde_t)
            voll = self._stunde_ist > 0 or (fc or 0) > 0
            if lernen and fc is not None and voll and self._abdeckung > 3000:
                h_lokal = str(_lokal(self._stunde_t).hour)
                tag = self._stunde_t // 86400
                paare = [p for p in self.lern.get(h_lokal, []) if p[0] > tag - 30]
                paare.append([tag, round(fc, 1), round(self._stunde_ist, 1)])
                self.lern[h_lokal] = paare
                self.geaendert = True
            self._stunde_t = stunde
            self._stunde_ist = 0.0
            self._abdeckung = 0.0
        if pv_w is not None and sek > 0:
            self._stunde_ist += max(0.0, pv_w) * sek / 3600
            self._abdeckung += sek

    # -------------------------------------------- Auswerten
    def stunden(self, korrigiert: bool = True) -> dict[int, float]:
        if not korrigiert:
            return dict(self.roh)
        f, g, _n = faktoren(self.lern)
        return {k: round(v * f.get(_lokal(k).hour, g), 1) for k, v in self.roh.items()}

    def werte(self, jetzt: datetime, korrigiert: bool = True) -> dict[str, float | None]:
        st = self.stunden(korrigiert)
        if not st:
            return {"heute": None, "rest": None, "morgen": None, "jetzt": None}
        d0 = jetzt.replace(hour=0, minute=0, second=0, microsecond=0)
        t0, t1, t2 = d0.timestamp(), (d0 + timedelta(days=1)).timestamp(), (d0 + timedelta(days=2)).timestamp()
        h = int(jetzt.timestamp()) // 3600 * 3600
        anteil = 1 - (jetzt.minute * 60 + jetzt.second) / 3600
        heute = sum(v for k, v in st.items() if t0 <= k < t1) / 1000
        rest = (sum(v for k, v in st.items() if h < k < t1) + st.get(h, 0.0) * anteil) / 1000
        morgen = sum(v for k, v in st.items() if t1 <= k < t2) / 1000
        return {"heute": round(heute, 2), "rest": round(rest, 2), "morgen": round(morgen, 2), "jetzt": round(st.get(h, 0.0))}

    def anzeige(self, jetzt: datetime) -> dict[str, Any]:
        f, g, n = faktoren(self.lern)
        roh = self.werte(jetzt, korrigiert=False)
        return {
            **self.werte(jetzt),
            "heute_roh": roh["heute"],
            "stunden": {str(k * 1000): v for k, v in sorted(self.stunden().items()) if k > jetzt.timestamp() - 86400 * 1.2},
            "faktor": round(g, 2),
            "faktoren": {str(h): round(v, 2) for h, v in sorted(f.items())},
            "lern_tage": n,
            "quelle": self.quelle,
            "stand": datetime.fromtimestamp(self.stand, timezone.utc).isoformat() if self.stand else None,
            "fehler": self.fehler,
        }
