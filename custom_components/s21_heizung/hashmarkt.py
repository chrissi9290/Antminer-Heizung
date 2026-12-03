"""Hashrate verkaufen statt selbst minen? Vergleich mit dem NiceHash-Marktpreis (SHA-256).

Öffentliche NiceHash-Schnittstelle, kein Konto nötig. Verglichen wird, was 1 TH/s am Tag bringt:
selbst minen (Hashprice aus Kurs, Difficulty, Blockbelohnung, Pool-Gebühr) gegen „verkaufen“ (NiceHash zahlt, abzüglich Gebühr).
Umgestellt wird nichts automatisch – nur Anzeige und auf Wunsch eine Push-Nachricht.

NiceHash „paying“ (simplemultialgo/info): BTC je H/s und Tag × 1e8 – also BTC/Tag = paying × Hashrate[H/s] ÷ 1e8.
Für 1 TH/s: paying × 1e12 ÷ 1e8 = paying × 1e4.
"""

from __future__ import annotations

import asyncio
import logging
import time
from typing import Any

_LOGGER = logging.getLogger(__name__)

URL_PREIS = "https://api2.nicehash.com/main/api/v2/public/simplemultialgo/info"
ALGO = ("SHA256ASICBOOST", "SHA256")
ABRUF_S = 3600
STRATUM = "stratum+tcp://sha256asicboost.auto.nicehash.com:9200"


def _de(x: float, n: int = 1) -> str:
    return f"{x:.{n}f}".replace(".", ",")


def btc_je_th_tag(paying: Any) -> float | None:
    """NiceHash „paying“ → BTC je TH/s und Tag."""
    try:
        p = float(paying)
    except (TypeError, ValueError):
        return None
    if p <= 0:
        return None
    return p * 1e4


def eigener_hashprice(netz: dict[str, Any] | None, kurs: float | None, pool_gebuehr: float) -> float | None:
    """€ je TH/s und Tag beim eigenen Mining (unabhängig vom J/TH)."""
    netz = netz or {}
    diff, eur = netz.get("diff"), kurs or netz.get("eur")
    reward = netz.get("reward") or 3.125
    if not (diff and eur):
        return None
    btc = 1e12 * 86400 / (float(diff) * 2**32) * float(reward) * (1 - pool_gebuehr / 100)
    return btc * float(eur)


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
            self._vergleichen()
            return
        self._at = time.monotonic()
        manuell = float(self.c.cfg("hashmarkt_btc_ph") or 0)
        if manuell > 0:
            self.daten = {"algo": "eigene Eingabe", "btc_th_tag": manuell / 1000, "zeit": time.time(), "quelle": "manuell"}
        else:
            try:
                await self._abrufen()
            except Exception as err:  # noqa: BLE001
                _LOGGER.info("Hashmarkt: NiceHash nicht erreichbar (%s)", err)
                self.daten = {**self.daten, "fehler": f"NiceHash nicht erreichbar ({type(err).__name__})", "zeit_fehler": time.time()}
        self._vergleichen()

    async def _abrufen(self) -> None:
        from homeassistant.helpers.aiohttp_client import async_get_clientsession

        s = async_get_clientsession(self.c.hass)
        async with asyncio.timeout(20):
            async with s.get(URL_PREIS) as r:
                r.raise_for_status()
                preis = await r.json(content_type=None)
        p = {a.get("algorithm"): a for a in (preis or {}).get("miningAlgorithms", []) if isinstance(a, dict)}
        name = next((n for n in ALGO if n in p and btc_je_th_tag(p[n].get("paying"))), None)
        if not name:
            raise ValueError("SHA-256 nicht in der Antwort")
        self.daten = {"algo": name, "btc_th_tag": btc_je_th_tag(p[name].get("paying")), "zeit": time.time(), "quelle": "nicehash"}

    # ------------------------------------------------------------------
    def _eingaben(self) -> dict[str, Any]:
        c = self.c
        netz = getattr(c, "netzwerk", None) and c.netzwerk.daten or {}
        kurs = c.f("btc_kurs") if c.ent("btc_kurs") else None
        kurs = kurs or netz.get("eur")
        r = c.rent or {}
        jth = float(c.cfg("hashmarkt_jth") or 0) or float(r.get("jth") or 0) or 16.0
        th = float(c.cfg("hashmarkt_th") or 0)
        if not th:
            try:
                from .ertrag import hashrate_hs

                th = sum(hashrate_hs(c.f(m["hashrate"]), c.attr(m["hashrate"], "unit_of_measurement")) for m in c.miners()) / 1e12
            except Exception:  # noqa: BLE001
                th = 0.0
        eigen = float(r["hashprice_eur"]) if r.get("hashprice_eur") else eigener_hashprice(netz, kurs, float(c.cfg("pool_gebuehr") or 0))
        return {"kurs": kurs, "jth": jth, "th": th, "eigen": eigen, "netz": bool(netz.get("diff"))}

    def _vergleichen(self) -> None:
        e = self._eingaben()
        gebuehr = float(self.c.cfg("hashmarkt_gebuehr") if self.c.cfg("hashmarkt_gebuehr") is not None else 2.0)
        btc = self.daten.get("btc_th_tag")
        fehlt = []
        if not btc:
            fehlt.append("NiceHash-Preis" + (f" – {self.daten['fehler']}" if self.daten.get("fehler") else ""))
        if not e["kurs"]:
            fehlt.append("Bitcoin-Kurs (mempool.space nicht erreichbar oder Sensor „BTC-Kurs“ zuordnen)")
        if not e["eigen"]:
            fehlt.append("eigener Hashprice (Difficulty von mempool.space fehlt)")
        self.daten.update(fehlt=fehlt, jth=round(e["jth"], 1), th=round(e["th"], 1), kurs=e["kurs"], gebuehr_pct=gebuehr)
        if fehlt:
            for k in ("verkauf_eur", "eigen_eur", "pct", "verkauf_ct_kwh", "eigen_ct_kwh", "verkauf_tag", "eigen_tag"):
                self.daten.pop(k, None)
            return
        verkauf = btc * float(e["kurs"]) * (1 - gebuehr / 100)
        eigen = float(e["eigen"])
        verh = verkauf / eigen
        th_tag_je_kwh = 1000 / e["jth"] / 24  # TH·Tag je kWh
        self.daten.update(
            verkauf_eur=round(verkauf, 4), eigen_eur=round(eigen, 4), pct=round((verh - 1) * 100, 1),
            unplausibel=not (0.2 < verh < 5),
            verkauf_ct_kwh=round(verkauf * th_tag_je_kwh * 100, 2), eigen_ct_kwh=round(eigen * th_tag_je_kwh * 100, 2),
            verkauf_btc_ph=round(btc * 1000, 6),
        )
        if e["th"] > 0:
            self.daten.update(verkauf_tag=round(verkauf * e["th"], 2), eigen_tag=round(eigen * e["th"], 2))
        if self.daten["unplausibel"]:
            self._besser_seit = None
            return
        grenze = float(self.c.cfg("hashmarkt_push_pct") or 15)
        jetzt = time.monotonic()
        if self.daten["pct"] >= grenze:
            self._besser_seit = self._besser_seit or jetzt
            if jetzt - self._besser_seit >= 6 * 3600 and jetzt - self._gemeldet > 3 * 86400:
                self._gemeldet = jetzt
                self.c.notifier._send(
                    "hashmarkt", "💱 Hashrate verkaufen lohnt gerade mehr",
                    f"NiceHash zahlt seit Stunden rund {self.daten['pct']:.0f} % mehr je TH/s als eigenes Mining ({_de(self.daten['verkauf_ct_kwh'])} statt {_de(self.daten['eigen_ct_kwh'])} ct je kWh). Umstellen: Pool auf NiceHash ({STRATUM}, Benutzer = deine BTC-Adresse).",
                    [], force=True,
                )
        else:
            self._besser_seit = None

    def anzeige(self) -> dict[str, Any]:
        try:
            self._vergleichen()
        except Exception:  # noqa: BLE001
            _LOGGER.debug("Hashmarkt: Vergleich fehlgeschlagen", exc_info=True)
        return {**self.daten, "an": bool(self.c.cfg("hashmarkt")), "stratum": STRATUM,
                "einst": {k: self.c.cfg(k) for k in ("hashmarkt_th", "hashmarkt_jth", "hashmarkt_gebuehr", "hashmarkt_btc_ph", "hashmarkt_push_pct")}}
