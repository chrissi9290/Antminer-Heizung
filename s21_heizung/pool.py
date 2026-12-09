"""Braiins Pool: echte tägliche Auszahlungen (für Pool-Vergleich und Steuer-Liste).

API: https://pool.braiins.com/accounts/rewards/json/btc?from=YYYY-MM-DD&to=YYYY-MM-DD
Header: Pool-Auth-Token (Zugangsprofil in den Braiins-Pool-Einstellungen anlegen, nur Lesen).
"""

from __future__ import annotations

import logging
import asyncio
import time
from datetime import datetime, timedelta, timezone
from typing import Any

_LOGGER = logging.getLogger(__name__)
URL = "https://pool.braiins.com/accounts/rewards/json/btc"
URL_PROFIL = "https://pool.braiins.com/accounts/profile/json/btc/"


def profil_auswerten(daten: Any) -> dict[str, Any]:
    """Profil: Hashrate laut Pool (in TH/s), Guthaben und heutige Gutschrift in sats."""
    b = (daten or {}).get("btc") or {}
    einheit = str(b.get("hash_rate_unit") or "Gh/s").lower()
    faktor = {"h/s": 1e-12, "kh/s": 1e-9, "mh/s": 1e-6, "gh/s": 1e-3, "th/s": 1.0, "ph/s": 1e3, "eh/s": 1e6}.get(einheit, 1e-3)

    def ths(k: str) -> float | None:
        try:
            return round(float(b[k]) * faktor, 2)
        except (KeyError, TypeError, ValueError):
            return None

    def sats(k: str) -> int | None:
        try:
            return int(round(float(b[k]) * 1e8))
        except (KeyError, TypeError, ValueError):
            return None

    return {
        "user": (daten or {}).get("username"),
        "ths_5m": ths("hash_rate_5m"),
        "ths_60m": ths("hash_rate_60m"),
        "ths_24h": ths("hash_rate_24h"),
        "ths_gestern": ths("hash_rate_yesterday"),
        "heute_sats": sats("today_reward"),
        "geschaetzt_sats": sats("estimated_reward"),
        "guthaben_sats": sats("current_balance"),
        "gesamt_sats": sats("all_time_reward"),
        "worker_ok": b.get("ok_workers"),
        "worker_aus": b.get("off_workers"),
    }


def auswerten(daten: Any) -> dict[str, int]:
    """Antwort der API in {Datum (UTC, YYYY-MM-DD): sats} umsetzen."""
    out: dict[str, int] = {}
    for r in ((daten or {}).get("btc") or {}).get("daily_rewards") or []:
        try:
            d = datetime.fromtimestamp(int(r["date"]), tz=timezone.utc).date().isoformat()
            out[d] = int(round(float(r.get("total_reward") or 0) * 1e8))
        except (KeyError, TypeError, ValueError):
            continue
    return out


class BraiinsPool:
    def __init__(self, hass: Any, daten: dict[str, Any] | None = None) -> None:
        self.hass = hass
        d = daten or {}
        self.tage: dict[str, int] = {k: int(v) for k, v in (d.get("tage") or {}).items()}
        self.fehler: str | None = None
        self.stand: str | None = d.get("stand")
        self._last = -1e9
        self._last_profil = -1e9
        self.profil: dict[str, Any] = dict(d.get("profil") or {})

    async def _get(self, session: Any, url: str, params: Any, kopf: dict[str, str]) -> Any:
        try:
            async with session.get(url, params=params, headers=kopf, timeout=20) as r:
                if r.status in (401, 403):
                    self.fehler = f"Token abgelehnt (HTTP {r.status}) – Zugangsprofil mit Leserechten anlegen und Token neu kopieren"
                    return None
                if r.status == 429:
                    self.fehler = "Zu viele Anfragen – Braiins Pool bremst kurz, nächster Versuch automatisch"
                    return None
                r.raise_for_status()
                return await r.json(content_type=None)
        except Exception as err:  # noqa: BLE001
            self.fehler = f"Braiins Pool nicht erreichbar: {err}"
            _LOGGER.debug("Braiins Pool: %s", err)
            return None

    def daten(self) -> dict[str, Any]:
        return {"tage": dict(sorted(self.tage.items())[-800:]), "stand": self.stand, "profil": self.profil}

    async def abrufen(self, token: str, sofort: bool = False) -> bool:
        """Höchstens alle 6 Stunden (API erlaubt ca. 1 Anfrage je 5 s). True, wenn sich etwas geändert hat."""
        if not token:
            self.fehler = None
            return False
        jetzt = time.monotonic()
        from homeassistant.helpers.aiohttp_client import async_get_clientsession

        session = async_get_clientsession(self.hass)
        kopf = {"Pool-Auth-Token": token.strip()}
        geaendert = False
        if sofort or jetzt - self._last_profil > 600:
            self._last_profil = jetzt
            p = await self._get(session, URL_PROFIL, None, kopf)
            if p is None:
                return False
            self.profil = profil_auswerten(p)
            self.fehler = None
            self.stand = datetime.now(timezone.utc).isoformat()
            geaendert = True
        if not sofort and jetzt - self._last < 6 * 3600:
            return geaendert
        self._last = jetzt
        if geaendert:
            await asyncio.sleep(5)  # Braiins erlaubt etwa eine Anfrage je 5 s
        heute = datetime.now(timezone.utc).date()
        params = {"from": (heute - timedelta(days=89)).isoformat(), "to": heute.isoformat()}
        daten = await self._get(session, URL, params, kopf)
        if daten is None:
            return geaendert
        neu = auswerten(daten)
        self.fehler = None
        self.stand = datetime.now(timezone.utc).isoformat()
        alt = dict(self.tage)
        self.tage.update(neu)
        return geaendert or alt != self.tage
