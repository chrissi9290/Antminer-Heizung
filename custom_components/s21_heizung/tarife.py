"""Dynamische Stromtarife ohne andere Integration: Börsenpreis selbst holen und mit dem Anbieter-Aufschlag rechnen.

Quellen (kostenlos, ohne Konto):
- energy-charts.info (Fraunhofer ISE, Day-Ahead aller wichtigen Gebotszonen Europas, CC BY 4.0)
- aWATTar (Deutschland, Österreich)
Mit Zugangsschlüssel:
- Tibber (echte Endpreise des eigenen Vertrags)

Endpreis je Stunde (brutto) = Börsenpreis × (1 + MwSt) + Aufschlag (brutto, aus dem Vertrag: Netzentgelt, Abgaben, Marge)
                              + Netzentgelt-Abweichung nach Uhrzeit (§ 14a Modul 3), falls eingerichtet.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Any, Callable

_LOGGER = logging.getLogger(__name__)

URL_EC = "https://api.energy-charts.info/price"
URL_AWATTAR = {"DE": "https://api.awattar.de/v1/marketdata", "AT": "https://api.awattar.at/v1/marketdata"}
URL_TIBBER = "https://api.tibber.com/v1-beta/gql"

ZONEN = [
    ("DE-LU", "Deutschland / Luxemburg"), ("AT", "Österreich"), ("CH", "Schweiz"), ("NL", "Niederlande"), ("BE", "Belgien"),
    ("FR", "Frankreich"), ("DK1", "Dänemark West"), ("DK2", "Dänemark Ost"), ("PL", "Polen"), ("CZ", "Tschechien"),
    ("IT-North", "Italien Nord"), ("SE4", "Schweden Süd"), ("NO2", "Norwegen Süd"), ("SI", "Slowenien"), ("HU", "Ungarn"),
]

# Anbieter-Vorlagen: Quelle und Zone. Den Aufschlag trägt jeder aus seinem Vertrag ein (ändert sich laufend).
ANBIETER: list[dict[str, Any]] = [
    {"id": "tibber", "land": "DE", "name": "Tibber", "quelle": "tibber", "zone": "DE-LU", "hinweis": "Mit Zugangsschlüssel (developer.tibber.com) kommen die echten Endpreise – ohne Schlüssel Börse + Aufschlag."},
    {"id": "octopus", "land": "DE", "name": "Octopus Energy (dynamisch)", "quelle": "boerse", "zone": "DE-LU"},
    {"id": "rabot", "land": "DE", "name": "Rabot Energy", "quelle": "boerse", "zone": "DE-LU"},
    {"id": "ostrom", "land": "DE", "name": "Ostrom", "quelle": "boerse", "zone": "DE-LU"},
    {"id": "1komma5", "land": "DE", "name": "1KOMMA5° Dynamic Pulse", "quelle": "boerse", "zone": "DE-LU"},
    {"id": "awattar_de", "land": "DE", "name": "aWATTar HOURLY", "quelle": "awattar", "zone": "DE-LU"},
    {"id": "ews", "land": "DE", "name": "EWS Schönau Ökostrom Dynamisch", "quelle": "boerse", "zone": "DE-LU"},
    {"id": "lekker", "land": "DE", "name": "lekker Energie (dynamisch)", "quelle": "boerse", "zone": "DE-LU"},
    {"id": "spotty", "land": "DE", "name": "Spotty Energie", "quelle": "boerse", "zone": "DE-LU"},
    {"id": "stadtwerk", "land": "DE", "name": "Stadtwerk oder anderer Anbieter mit Börsenpreis", "quelle": "boerse", "zone": "DE-LU"},
    {"id": "awattar_at", "land": "AT", "name": "aWATTar HOURLY (Österreich)", "quelle": "awattar", "zone": "AT", "mwst": 20},
    {"id": "smartenergy", "land": "AT", "name": "smartENERGY smartCONTROL", "quelle": "boerse", "zone": "AT", "mwst": 20},
    {"id": "at_andere", "land": "AT", "name": "anderer Floater (Österreich)", "quelle": "boerse", "zone": "AT", "mwst": 20},
    {"id": "frank", "land": "NL", "name": "Frank Energie", "quelle": "boerse", "zone": "NL", "mwst": 21},
    {"id": "tibber_nl", "land": "NL", "name": "Tibber (Niederlande)", "quelle": "tibber", "zone": "NL", "mwst": 21},
    {"id": "zonneplan", "land": "NL", "name": "Zonneplan / ANWB / andere (dynamisch)", "quelle": "boerse", "zone": "NL", "mwst": 21},
    {"id": "engie_be", "land": "BE", "name": "Belgien: dynamischer Vertrag", "quelle": "boerse", "zone": "BE", "mwst": 6},
    {"id": "tibber_nordics", "land": "DK/SE/NO", "name": "Tibber (Skandinavien)", "quelle": "tibber", "zone": "SE4", "mwst": 25},
    {"id": "nordpool", "land": "DK/SE/NO", "name": "Spotpreis-Vertrag (Nord Pool)", "quelle": "boerse", "zone": "SE4", "mwst": 25},
    {"id": "pl", "land": "PL", "name": "Polen: dynamischer Vertrag (z. B. Pstryk)", "quelle": "boerse", "zone": "PL", "mwst": 23},
    {"id": "sensor", "land": "alle", "name": "eigener Preis-Sensor aus Home Assistant", "quelle": "sensor", "zone": "", "hinweis": "Für Tarife, die nicht am Börsenpreis hängen (z. B. Schweizer Netztarife, PVPC, PUN)."},
]


def _f(v: Any, d: float = 0.0) -> float:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return d
    return x if x == x else d


# ------------------------------------------------------------------ Antworten auswerten
def stundenmittel(paare: list[tuple[datetime, float]]) -> dict[datetime, float]:
    """Viertelstunden zu Stundenmitteln (Schlüssel: Stundenbeginn)."""
    summe: dict[datetime, list[float]] = {}
    for t, p in paare:
        summe.setdefault(t.replace(minute=0, second=0, microsecond=0), []).append(p)
    return {k: sum(v) / len(v) for k, v in summe.items()}


def lies_energy_charts(js: dict[str, Any], lokal: Callable[[datetime], datetime]) -> dict[datetime, float]:
    """€/MWh → €/kWh (netto)."""
    from datetime import timezone

    paare = []
    for t, p in zip(js.get("unix_seconds") or [], js.get("price") or []):
        if t is None or p is None:
            continue
        paare.append((lokal(datetime.fromtimestamp(int(t), tz=timezone.utc)), float(p) / 1000))
    return stundenmittel(paare)


def lies_awattar(js: dict[str, Any], lokal: Callable[[datetime], datetime]) -> dict[datetime, float]:
    from datetime import timezone

    paare = []
    for e in js.get("data") or []:
        try:
            paare.append((lokal(datetime.fromtimestamp(int(e["start_timestamp"]) / 1000, tz=timezone.utc)), float(e["marketprice"]) / 1000))
        except (KeyError, TypeError, ValueError):
            continue
    return stundenmittel(paare)


def lies_tibber(js: dict[str, Any], lokal: Callable[[datetime], datetime], parse: Callable[[str], datetime | None]) -> dict[datetime, float]:
    """Endpreise (brutto, €/kWh) aus der Tibber-Antwort."""
    homes = (((js.get("data") or {}).get("viewer") or {}).get("homes")) or []
    paare = []
    for h in homes[:1]:
        info = ((h.get("currentSubscription") or {}).get("priceInfo")) or {}
        for e in (info.get("today") or []) + (info.get("tomorrow") or []):
            t = parse(str(e.get("startsAt") or ""))
            if t is not None and e.get("total") is not None:
                paare.append((lokal(t), float(e["total"])))
    if not paare and js.get("errors"):
        raise RuntimeError("Tibber: " + "; ".join(str(x.get("message")) for x in js["errors"])[:200])
    return stundenmittel(paare)


# ------------------------------------------------------------------ § 14a Modul 3: Netzentgelt nach Uhrzeit
def m3_pruefen(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("Modul 3: Objekt erwartet")
    fenster = []
    for f in (value.get("fenster") or [])[:12]:
        if not isinstance(f, dict):
            continue
        stufe = str(f.get("stufe") or "")
        if stufe not in ("hoch", "niedrig"):
            continue
        for z in (f.get("von"), f.get("bis")):
            try:
                h, m = (int(x) for x in str(z).split(":"))
                assert 0 <= h <= 24 and 0 <= m < 60
            except (ValueError, AssertionError, TypeError):
                raise ValueError(f"Modul 3: Uhrzeit „{z}“ ungültig") from None
        q = sorted({int(x) for x in (f.get("quartale") or [1, 2, 3, 4]) if str(x) in ("1", "2", "3", "4")}) or [1, 2, 3, 4]
        fenster.append({"stufe": stufe, "von": str(f["von"]), "bis": str(f["bis"]), "quartale": q})
    return {
        "aktiv": bool(value.get("aktiv")),
        "standard_ct": max(0.0, min(50.0, _f(value.get("standard_ct"), 10))),
        "hoch_ct": max(0.0, min(80.0, _f(value.get("hoch_ct"), 15))),
        "niedrig_ct": max(0.0, min(50.0, _f(value.get("niedrig_ct"), 3))),
        "fenster": fenster,
    }


def m3_stufe(cfg: dict[str, Any], t: datetime) -> str:
    """„hoch“, „niedrig“ oder „standard“ für die Stunde t."""
    if not cfg or not cfg.get("aktiv"):
        return "standard"
    q = (t.month - 1) // 3 + 1
    m = t.hour * 60 + t.minute
    for f in cfg.get("fenster") or []:
        if q not in f["quartale"]:
            continue
        a = int(f["von"][:2]) * 60 + int(f["von"][3:5])
        b = int(f["bis"][:2]) * 60 + int(f["bis"][3:5])
        if (a <= m < b) if a < b else (m >= a or m < b):
            return f["stufe"]
    return "standard"


def m3_delta(cfg: dict[str, Any], t: datetime) -> float:
    """Abweichung des Netzentgelts gegenüber dem Standard in €/kWh (brutto)."""
    s = m3_stufe(cfg, t)
    if s == "standard":
        return 0.0
    return (_f(cfg.get(f"{s}_ct")) - _f(cfg.get("standard_ct"))) / 100


# ------------------------------------------------------------------ Endpreis
def endpreise(boerse: dict[datetime, float], cfg: dict[str, Any], schon_endpreis: bool = False) -> dict[datetime, float]:
    """Börsenpreis (netto €/kWh) → Endpreis brutto €/kWh."""
    mwst = _f(cfg.get("tarif_mwst_pct"), 19) / 100
    auf = _f(cfg.get("tarif_aufschlag_ct"), 19) / 100
    m3 = cfg.get("netz_m3") or {}
    out = {}
    for t, p in boerse.items():
        e = p if schon_endpreis else p * (1 + mwst) + auf
        out[t] = round(e + m3_delta(m3, t), 5)
    return out


# ------------------------------------------------------------------ Abrufen
async def abrufen(ses: Any, cfg: dict[str, Any], jetzt: datetime, lokal: Callable[[datetime], datetime], parse: Callable[[str], datetime | None]) -> tuple[dict[datetime, float], str]:
    """Holt Preise für heute und morgen. Rückgabe (Endpreise €/kWh, Quellenangabe)."""
    quelle = str(cfg.get("tarif_quelle") or "boerse")
    zone = str(cfg.get("tarif_zone") or "DE-LU")
    heute = jetzt.date()
    if quelle == "tibber" and str(cfg.get("tibber_token") or "").strip():
        q = "{viewer{homes{currentSubscription{priceInfo{today{total startsAt} tomorrow{total startsAt}}}}}}"
        async with ses.post(URL_TIBBER, json={"query": q}, headers={"Authorization": f"Bearer {str(cfg['tibber_token']).strip()}"}, timeout=20) as r:
            if r.status != 200:
                raise RuntimeError(f"Tibber antwortet mit HTTP {r.status}")
            js = await r.json(content_type=None)
        return endpreise(lies_tibber(js, lokal, parse), cfg, schon_endpreis=True), "Tibber (Endpreise deines Vertrags)"
    if quelle == "awattar" and zone in ("DE-LU", "AT"):
        land = "AT" if zone == "AT" else "DE"
        start = jetzt.replace(hour=0, minute=0, second=0, microsecond=0)
        params = {"start": int(start.timestamp() * 1000), "end": int((start + timedelta(days=2)).timestamp() * 1000)}
        async with ses.get(URL_AWATTAR[land], params=params, timeout=20) as r:
            if r.status != 200:
                raise RuntimeError(f"aWATTar antwortet mit HTTP {r.status}")
            js = await r.json(content_type=None)
        return endpreise(lies_awattar(js, lokal), cfg), "aWATTar (Börse) + dein Aufschlag"
    params = {"bzn": zone, "start": heute.isoformat(), "end": (heute + timedelta(days=1)).isoformat()}
    async with ses.get(URL_EC, params=params, timeout=20) as r:
        if r.status == 404:
            return {}, "energy-charts.info: noch keine Preise"
        if r.status != 200:
            raise RuntimeError(f"energy-charts.info antwortet mit HTTP {r.status}")
        js = await r.json(content_type=None)
    return endpreise(lies_energy_charts(js, lokal), cfg), f"Börse {zone} (energy-charts.info, Fraunhofer ISE, CC BY 4.0) + dein Aufschlag"
