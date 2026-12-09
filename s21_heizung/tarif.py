"""Dynamischer Strompreis: Preise aus gängigen Integrationen lesen und Stunden einordnen.

Unterstützt (über die Attribute des zugeordneten Sensors):
- Nord Pool (raw_today / raw_tomorrow: start, end, value)
- EPEX Spot (data: start_time, end_time, price_per_kwh | price_ct_per_kwh | price_eur_per_mwh)
- Energi Data Service (raw_today / raw_tomorrow: hour, price)
- Tibber über den Dienst tibber.get_prices (wird im Controller abgerufen)
- allgemein: jede Liste mit Zeit- und Preisfeld (forecast, prices, data …)
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Callable

ZEIT_KEYS = ("start", "start_time", "starts_at", "startsAt", "from", "hour", "time", "datetime", "begin")
PREIS_KEYS = ("value", "price", "price_per_kwh", "total", "price_eur_per_kwh", "price_ct_per_kwh", "price_eur_per_mwh", "marketprice", "preis")


def _num(v: Any) -> float | None:
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if f == f else None


def _liste(eintraege: Any, parse: Callable[[str], datetime | None]) -> list[tuple[datetime, float, str]]:
    out = []
    for e in eintraege if isinstance(eintraege, list) else []:
        if not isinstance(e, dict):
            continue
        t = None
        for k in ZEIT_KEYS:
            if e.get(k) is not None:
                t = e[k] if isinstance(e[k], datetime) else parse(str(e[k]))
                if t:
                    break
        if t is None:
            continue
        for k in PREIS_KEYS:
            v = _num(e.get(k))
            if v is not None:
                out.append((t, v, k))
                break
    return out


def nach_eur_kwh(werte: list[tuple[datetime, float, str]], einheit: str = "") -> list[tuple[datetime, float]]:
    """Alle Werte in €/kWh umrechnen. Einheit aus dem Feldnamen, der Sensor-Einheit oder der Größenordnung."""
    if not werte:
        return []
    u = (einheit or "").lower().replace(" ", "")
    feld = werte[0][2]
    if feld == "price_ct_per_kwh" or "ct" in u or "cent" in u or "öre" in u or "ore/" in u:
        f = 0.01
    elif feld == "price_eur_per_mwh" or "mwh" in u:
        f = 0.001
    else:
        mx = max(abs(v) for _, v, _ in werte)
        f = 0.001 if mx > 150 else 0.01 if mx > 3 else 1.0
    return [(t, round(v * f, 5)) for t, v, _ in werte]


def aus_attributen(attrs: dict[str, Any], parse: Callable[[str], datetime | None]) -> list[tuple[datetime, float]]:
    einheit = str(attrs.get("unit_of_measurement") or attrs.get("unit") or "")
    roh: list[tuple[datetime, float, str]] = []
    for key in ("raw_today", "raw_tomorrow"):
        roh += _liste(attrs.get(key), parse)
    if not roh:
        for key in ("data", "prices", "forecast", "prices_today", "prices_tomorrow", "today_prices", "tomorrow_prices", "price_forecast"):
            roh += _liste(attrs.get(key), parse)
    if not roh:
        for v in attrs.values():
            if isinstance(v, list) and v and isinstance(v[0], dict):
                roh = _liste(v, parse)
                if roh:
                    break
    return nach_eur_kwh(roh, einheit)


def je_stunde(werte: list[tuple[datetime, float]], lokal: Callable[[datetime], datetime]) -> dict[datetime, float]:
    """Viertelstunden-Preise zu Stundenmitteln zusammenfassen (Schlüssel: volle Stunde, lokal)."""
    summe: dict[datetime, list[float]] = {}
    for t, v in werte:
        h = lokal(t).replace(minute=0, second=0, microsecond=0)
        summe.setdefault(h, []).append(v)
    return {h: round(sum(v) / len(v), 5) for h, v in sorted(summe.items())}


def einordnen(preise: dict[datetime, float], billig_ct: float, billig_n: int, teuer_ct: float) -> dict[datetime, str]:
    """Jede Stunde als "billig", "teuer" oder "" einordnen.

    billig: Preis unter billig_ct (0 = aus) oder unter den billig_n günstigsten Stunden des Tages (0 = aus).
    teuer: Preis ab teuer_ct (0 = aus) – hat Vorrang vor den günstigsten Stunden.
    """
    out: dict[datetime, str] = {}
    guenstigste: set[datetime] = set()
    if billig_n > 0:
        tage: dict[Any, list[tuple[float, datetime]]] = {}
        for h, p in preise.items():
            tage.setdefault(h.date(), []).append((p, h))
        for liste in tage.values():
            guenstigste.update(h for _, h in sorted(liste)[: int(billig_n)])
    for h, p in preise.items():
        if teuer_ct > 0 and p * 100 >= teuer_ct:
            out[h] = "teuer"
        elif (billig_ct > 0 and p * 100 < billig_ct) or h in guenstigste:
            out[h] = "billig"
        else:
            out[h] = ""
    return out
