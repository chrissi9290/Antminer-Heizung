"""Hashrate verkaufen statt selbst minen? Vergleich mit dem NiceHash-Marktpreis (SHA-256).

Öffentliche NiceHash-Schnittstelle, kein Konto nötig. Verglichen wird, was 1 TH/s am Tag bringt:
selbst minen (Hashprice aus Kurs, Difficulty, Pool-Gebühr) gegen „verkaufen“ (NiceHash zahlt, abzüglich Gebühr).
Umgestellt wird nichts automatisch – nur Anzeige und auf Wunsch eine Push-Nachricht.
"""

from __future__ import annotations

import asyncio
import logging
import time
from typing import Any

_LOGGER = logging.getLogger(__name__)

URL_PREIS = "https://api2.nicehash.com/main/api/v2/public/simplemultialgo/info"
URL_ALGO = "https://api2.nicehash.com/main/api/v2/mining/algorithms"
ALGO = ("SHA256ASICBOOST", "SHA256")
GEBUEHR = 0.02  # NiceHash-Gebühr für Verkäufer (ca.)
ABRUF_S = 3600


def _de(x: float) -> str:
    return f"{x:.1f}".replace(".", ",")


def btc_je_th_tag(paying: Any, market_factor: Any) -> float | None:
    """NiceHash „paying“ (BTC je Markteinheit und Tag) → BTC je TH/s und Tag."""
    try:
        p, mf = float(paying), float(market_factor)
    except (TypeError, ValueError):
        return None
    if p <= 0 or mf <= 0:
        return None
    return p / (mf / 1e12)


class Hashmarkt:
    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.daten: dict[str, Any] = {}
        self._at = -1e9
        self._besser_seit: float | None = None
        self._gemeldet = -1e9

    async def tick(self) -> None:
        if not self.c.cfg("hashmarkt"):
            return
        if time.monotonic() - self._at < ABRUF_S:
            return
        self._at = time.monotonic()
        try:
            await self._abrufen()
        except Exception as err:  # noqa: BLE001
            _LOGGER.info("Hashmarkt: NiceHash nicht erreichbar (%s)", err)
            self.daten = {**self.daten, "fehler": "NiceHash nicht erreichbar"}
            return
        self._vergleichen()

    async def _abrufen(self) -> None:
        from homeassistant.helpers.aiohttp_client import async_get_clientsession

        s = async_get_clientsession(self.c.hass)
        async with asyncio.timeout(15):
            async with s.get(URL_PREIS) as r:
                preis = await r.json(content_type=None)
            async with s.get(URL_ALGO) as r:
                algo = await r.json(content_type=None)
        p = {a.get("algorithm"): a for a in (preis or {}).get("miningAlgorithms", []) if isinstance(a, dict)}
        m = {a.get("algorithm"): a for a in (algo or {}).get("miningAlgorithms", []) if isinstance(a, dict)}
        name = next((n for n in ALGO if n in p and n in m), None)
        if not name:
            raise ValueError("SHA-256 nicht in der Antwort")
        btc = btc_je_th_tag(p[name].get("paying"), m[name].get("marketFactor"))
        self.daten = {"algo": name, "btc_th_tag": btc, "zeit": time.time(), "einheit": m[name].get("displayMarketFactor")}

    def _vergleichen(self) -> None:
        r = self.c.rent or {}
        kurs = (getattr(self.c, "netzwerk", None) and self.c.netzwerk.daten or {}).get("eur") or self.c.f("btc_kurs")
        btc = self.daten.get("btc_th_tag")
        if not (btc and kurs and r.get("hashprice_eur")):
            return
        verkauf = btc * float(kurs) * (1 - GEBUEHR)
        eigen = float(r["hashprice_eur"])
        verh = verkauf / eigen if eigen > 0 else None
        if verh is None or not (0.2 < verh < 5):
            self.daten.update(verkauf_eur=round(verkauf, 4), eigen_eur=round(eigen, 4), unplausibel=True)
            return
        jth = float(r.get("jth") or 16)
        th_je_kwh = 1000 / jth / 24  # TH·Tag je kWh
        self.daten.update(
            verkauf_eur=round(verkauf, 4), eigen_eur=round(eigen, 4), pct=round((verh - 1) * 100, 1), unplausibel=False,
            verkauf_ct_kwh=round(verkauf * th_je_kwh * 100, 2), eigen_ct_kwh=round(eigen * th_je_kwh * 100, 2),
        )
        grenze = float(self.c.cfg("hashmarkt_push_pct") or 15)
        jetzt = time.monotonic()
        if self.daten["pct"] >= grenze:
            self._besser_seit = self._besser_seit or jetzt
            if jetzt - self._besser_seit >= 6 * 3600 and jetzt - self._gemeldet > 3 * 86400:
                self._gemeldet = jetzt
                self.c.notifier._send("hashmarkt", "💱 Hashrate verkaufen lohnt gerade mehr", f"NiceHash zahlt seit Stunden rund {self.daten['pct']:.0f} % mehr je TH/s als eigenes Mining ({_de(self.daten['verkauf_ct_kwh'])} statt {_de(self.daten['eigen_ct_kwh'])} ct je kWh). Umstellen: Pool auf NiceHash (stratum+tcp://sha256asicboost.auto.nicehash.com:9200, Benutzer = deine BTC-Adresse).", [], force=True)
        else:
            self._besser_seit = None

    def anzeige(self) -> dict[str, Any]:
        return {**self.daten, "an": bool(self.c.cfg("hashmarkt")), "gebuehr_pct": GEBUEHR * 100}
