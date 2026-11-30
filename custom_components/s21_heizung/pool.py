"""Braiins Pool: echte tägliche Auszahlungen (für Pool-Vergleich und Steuer-Liste).

API: https://pool.braiins.com/accounts/rewards/json/btc?from=YYYY-MM-DD&to=YYYY-MM-DD
Header: Pool-Auth-Token (Zugangsprofil in den Braiins-Pool-Einstellungen anlegen, nur Lesen).
"""

from __future__ import annotations

import logging
import time
from datetime import datetime, timedelta, timezone
from typing import Any

_LOGGER = logging.getLogger(__name__)
URL = "https://pool.braiins.com/accounts/rewards/json/btc"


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

    def daten(self) -> dict[str, Any]:
        return {"tage": dict(sorted(self.tage.items())[-800:]), "stand": self.stand}

    async def abrufen(self, token: str, sofort: bool = False) -> bool:
        """Höchstens alle 6 Stunden (API erlaubt ca. 1 Anfrage je 5 s). True, wenn sich etwas geändert hat."""
        if not token:
            self.fehler = None
            return False
        if not sofort and time.monotonic() - self._last < 6 * 3600:
            return False
        self._last = time.monotonic()
        from homeassistant.helpers.aiohttp_client import async_get_clientsession

        heute = datetime.now(timezone.utc).date()
        params = {"from": (heute - timedelta(days=89)).isoformat(), "to": heute.isoformat()}
        try:
            session = async_get_clientsession(self.hass)
            async with session.get(URL, params=params, headers={"Pool-Auth-Token": token.strip()}, timeout=20) as r:
                if r.status in (401, 403):
                    self.fehler = "Token ungültig oder ohne Leserechte"
                    return False
                r.raise_for_status()
                neu = auswerten(await r.json(content_type=None))
        except Exception as err:  # noqa: BLE001
            self.fehler = f"Braiins Pool nicht erreichbar: {err}"
            _LOGGER.debug("Braiins Pool: %s", err)
            return False
        self.fehler = None
        self.stand = datetime.now(timezone.utc).isoformat()
        alt = dict(self.tage)
        self.tage.update(neu)
        return alt != self.tage
