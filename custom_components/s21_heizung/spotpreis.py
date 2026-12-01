"""Börsenstrompreise (Day-Ahead) von energy-charts.info (Fraunhofer ISE, Daten: Bundesnetzagentur | SMARD.de, CC BY 4.0).

Wird nur für den Tarif-Rechner gebraucht. Abgeschlossene Monate werden gespeichert und nicht erneut geladen.
"""

from __future__ import annotations

import asyncio
import logging
from datetime import date
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.storage import Store

_LOGGER = logging.getLogger(__name__)
URL = "https://api.energy-charts.info/price"
QUELLE = "energy-charts.info (Fraunhofer ISE) · Bundesnetzagentur | SMARD.de · CC BY 4.0"


def je_stunde(unix: list[Any], preis: list[Any]) -> dict[int, float]:
    """Viertelstunden-Preise (€/MWh) zu Stundenmitteln, Schlüssel = Unix-Sekunden des Stundenbeginns."""
    summe: dict[int, list[float]] = {}
    for t, p in zip(unix or [], preis or []):
        if t is None or p is None:
            continue
        h = int(t) // 3600 * 3600
        summe.setdefault(h, []).append(float(p))
    return {h: round(sum(v) / len(v), 2) for h, v in summe.items()}


def monate(start: date, ende: date) -> list[tuple[date, date]]:
    out = []
    m = date(start.year, start.month, 1)
    while m <= ende:
        nx = date(m.year + (m.month == 12), m.month % 12 + 1, 1)
        out.append((max(m, start), min(ende, date.fromordinal(nx.toordinal() - 1))))
        m = nx
    return out


class Spotpreise:
    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        self._store = Store(hass, 1, "s21_heizung.spotpreise")
        self._cache: dict[str, dict[str, float]] | None = None
        self._lock = asyncio.Lock()

    async def laden(self, zone: str, start: date, ende: date) -> dict[str, Any]:
        async with self._lock:
            if self._cache is None:
                self._cache = (await self._store.async_load() or {}).get("monate") or {}
            heute = date.today()
            werte: dict[int, float] = {}
            fehler = None
            neu = False
            for von, bis in monate(start, ende):
                key = f"{zone}|{von.year}-{von.month:02d}"
                fertig = date(von.year + (von.month == 12), von.month % 12 + 1, 1) <= heute
                if key in self._cache and fertig:
                    werte.update({int(k): v for k, v in self._cache[key].items()})
                    continue
                try:
                    ses = async_get_clientsession(self.hass)
                    m0 = date(von.year, von.month, 1)
                    m1 = date.fromordinal(date(von.year + (von.month == 12), von.month % 12 + 1, 1).toordinal() - 1)
                    async with ses.get(URL, params={"bzn": zone, "start": m0.isoformat(), "end": min(m1, heute).isoformat()}, timeout=30) as r:
                        if r.status != 200:
                            raise RuntimeError(f"HTTP {r.status}")
                        js = await r.json(content_type=None)
                    stunden = je_stunde(js.get("unix_seconds") or [], js.get("price") or [])
                    werte.update(stunden)
                    if fertig:
                        self._cache[key] = {str(k): v for k, v in stunden.items()}
                        neu = True
                    await asyncio.sleep(1.5)  # freundlich zur öffentlichen Schnittstelle
                except Exception as err:  # noqa: BLE001
                    fehler = f"Börsenpreise nicht abrufbar ({err})"
                    _LOGGER.warning("Antminer Heizung: %s", fehler)
                    break
            if neu:
                self._store.async_delay_save(lambda: {"monate": self._cache}, 5)
        t0 = int(_ts(start))
        return {"preise": {str(k): v for k, v in sorted(werte.items()) if k >= t0 - 86400}, "fehler": fehler, "quelle": QUELLE, "einheit": "€/MWh"}


def _ts(d: date) -> float:
    from datetime import datetime, timezone

    return datetime(d.year, d.month, d.day, tzinfo=timezone.utc).timestamp()
