"""Solo-Lotto: Miner per Klick auf einen Solo-Pool stellen und wieder zurück (Braiins OS+ API)."""

from __future__ import annotations

import logging
import re
from typing import Any

from homeassistant.util import dt as dt_util

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

TAGE = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]
ADRESSE = re.compile(r"^(bc1[0-9a-z]{20,80}|[13][1-9A-HJ-NP-Za-km-z]{25,34}|tb1[0-9a-z]{20,80})$")


def adresse_ok(a: str) -> bool:
    return bool(ADRESSE.match((a or "").strip()))


def fuer_put(gruppen: Any, passwort: str) -> list[dict[str, Any]]:
    """Pool-Gruppen aus GET /pools/ in die Form für PUT /pools/batch bringen."""
    out = []
    for g in gruppen if isinstance(gruppen, list) else []:
        if not isinstance(g, dict):
            continue
        pools = []
        for p in g.get("pools") or []:
            if not isinstance(p, dict) or not p.get("url"):
                continue
            q = {"url": p["url"], "user": p.get("user") or "", "password": p.get("password") or passwort or "x", "enabled": bool(p.get("enabled", True))}
            if p.get("uid"):
                q["uid"] = p["uid"]
            pools.append(q)
        if not pools:
            continue
        grp: dict[str, Any] = {"name": g.get("name") or "Pools", "pools": pools}
        strat = g.get("load_balance_strategy") or g.get("strategy")
        if isinstance(strat, dict) and strat:
            grp["load_balance_strategy"] = strat
        if g.get("uid"):
            grp["uid"] = g["uid"]
        out.append(grp)
    return out


def solo_gruppe(url: str, adresse: str, worker: str) -> list[dict[str, Any]]:
    user = adresse.strip() + (f".{worker}" if worker else "")
    return [{"name": "Solo-Lotto", "pools": [{"url": url.strip(), "user": user, "password": "x", "enabled": True}]}]


def ist_lotto_tag(tag_einstellung: Any, wochentag: int) -> bool:
    """tag_einstellung: 0 = aus, 1 = Montag … 7 = Sonntag; wochentag wie datetime.weekday()."""
    try:
        t = int(float(tag_einstellung or 0))
    except (TypeError, ValueError):
        return False
    return 1 <= t <= 7 and t - 1 == wochentag


class Lotto:
    def __init__(self, ctrl: Any, daten: dict[str, Any] | None = None) -> None:
        self.c = ctrl
        d = daten or {}
        self.aktiv: dict[str, dict[str, Any]] = dict(d.get("aktiv") or {})
        self.verlauf: list[dict[str, Any]] = list(d.get("verlauf") or [])[-20:]
        self.fehler: str | None = None
        self._last = -1e9
        self._aus_heute: str | None = d.get("aus_heute")

    def daten(self) -> dict[str, Any]:
        return {"aktiv": self.aktiv, "verlauf": self.verlauf[-20:], "aus_heute": self._aus_heute}

    def _client(self, nr: str) -> Any:
        conn = self.c.hass.data.get(DOMAIN, {}).get("braiins", {}).get(str(nr))
        return conn["client"] if conn else None

    def _conns(self) -> list[str]:
        return sorted(self.c.hass.data.get(DOMAIN, {}).get("braiins", {}).keys())

    async def an(self, nr: str, auto: bool = False) -> str | None:
        nr = str(nr)
        cfg = self.c._settings()
        url = str(cfg.get("solo_pool") or "").strip()
        adr = str(cfg.get("solo_adresse") or "").strip()
        if not url.startswith("stratum"):
            return "Bitte in den Einstellungen einen Solo-Pool eintragen (stratum+tcp://…)."
        if not adresse_ok(adr):
            return "Bitte in den Einstellungen deine Bitcoin-Adresse für den Gewinn eintragen."
        if nr in self.aktiv:
            return None
        c = self._client(nr)
        if c is None:
            return f"Miner {nr} ist nicht direkt verbunden."
        if not hasattr(c, "pools_setzen"):
            return "Pool-Wechsel geht nur mit der Braiins-OS+-Verbindung (Einstellungen → Miner verbinden → Braiins API)."
        try:
            alt = await c.pools_lesen()
            gesichert = fuer_put(alt, str(cfg.get("pool_passwort") or "x"))
            if not gesichert:
                return "Die bisherigen Pools ließen sich nicht lesen – zur Sicherheit nichts geändert."
            await c.pools_setzen(solo_gruppe(url, adr, str(cfg.get("solo_worker") or "antminer")))
        except Exception as err:  # noqa: BLE001
            return f"Umstellen fehlgeschlagen: {err}"
        self.aktiv[nr] = {"seit": dt_util.now().isoformat(), "gesichert": gesichert, "auto": auto, "pool": url}
        self._log(nr, "Solo an" + (" (Lotto-Tag)" if auto else ""))
        self.c.save()
        return None

    async def aus(self, nr: str, manuell: bool = True) -> str | None:
        nr = str(nr)
        a = self.aktiv.get(nr)
        if not a:
            return None
        c = self._client(nr)
        if c is None or not hasattr(c, "pools_setzen"):
            return f"Miner {nr} ist nicht über die Braiins API verbunden – Pools bitte in der Miner-Oberfläche zurückstellen."
        try:
            await c.pools_setzen(a["gesichert"])
        except Exception as err:  # noqa: BLE001
            self.fehler = f"Zurückstellen fehlgeschlagen: {err}"
            return self.fehler
        self.aktiv.pop(nr, None)
        self.fehler = None
        if manuell and a.get("auto"):
            self._aus_heute = dt_util.now().date().isoformat()
        self._log(nr, "zurück zum Pool")
        self.c.save()
        return None

    def _log(self, nr: str, was: str) -> None:
        self.verlauf.append({"wann": dt_util.now().strftime("%d.%m. %H:%M"), "miner": nr, "was": was})
        self.verlauf = self.verlauf[-20:]

    async def tick(self) -> None:
        """Alle 5 min: Lotto-Tag beginnen oder beenden, hängendes Zurückstellen wiederholen."""
        import time

        now = time.monotonic()
        if now - self._last < 300:
            return
        self._last = now
        jetzt = dt_util.now()
        heute = jetzt.date().isoformat()
        tag = ist_lotto_tag(self.c.cfg("lotto_tag"), jetzt.weekday())
        for nr in self._conns():
            a = self.aktiv.get(nr)
            if a and a.get("auto") and not tag:
                await self.aus(nr, manuell=False)
            elif not a and tag and self._aus_heute != heute:
                err = await self.an(nr, auto=True)
                if err:
                    self.fehler = err

    def status(self) -> dict[str, Any]:
        tag = self.c.cfg("lotto_tag")
        try:
            t = int(float(tag or 0))
        except (TypeError, ValueError):
            t = 0
        return {
            "aktiv": {k: {"seit": v.get("seit"), "auto": v.get("auto"), "pool": v.get("pool")} for k, v in self.aktiv.items()},
            "tag": TAGE[t - 1] if 1 <= t <= 7 else None,
            "fehler": self.fehler,
            "verlauf": self.verlauf[-5:],
        }
