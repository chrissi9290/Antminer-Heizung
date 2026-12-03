"""Direkte Verbindung zu Braiins OS+ über die lokale REST-API (/api/v1).

Endpunkte und Datenpfade wie in der Braiins-OS+-Weboberfläche (öffentliche API v1).
Start/Stopp läuft über Pause/Fortsetzen, das Leistungsziel über den Tuner.
"""

from __future__ import annotations

import asyncio
import logging
import time
from typing import Any

import aiohttp

_LOGGER = logging.getLogger(__name__)

TIMEOUT = 10
TUNER = {0: "unbekannt", 1: "aus", 2: "stabil", 3: "tunt", 4: "Fehler", 5: "laufend", 6: "Vorheizen"}
# Miner-Status laut API: als Zahl oder Text
STATUS_TEXT = {
    0: "unbekannt",
    1: "nicht gestartet",
    2: "läuft",
    3: "pausiert",
    4: "ausgesetzt",
    5: "eingeschränkt",
}
STATUS_NAMES = {
    "MINER_STATUS_UNSPECIFIED": 0,
    "MINER_STATUS_NOT_STARTED": 1,
    "MINER_STATUS_NORMAL": 2,
    "MINER_STATUS_PAUSED": 3,
    "MINER_STATUS_SUSPENDED": 4,
    "MINER_STATUS_RESTRICTED": 5,
}


class BraiinsError(Exception):
    """Fehler beim Zugriff auf den Miner."""


class BraiinsAuthError(BraiinsError):
    """Benutzer oder Passwort falsch."""


def _g(d: Any, *keys: str, default: Any = None) -> Any:
    for k in keys:
        if not isinstance(d, dict):
            return default
        d = d.get(k)
    return default if d is None else d


def _num(v: Any) -> float | None:
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _status_code(details: dict[str, Any]) -> int | None:
    s = details.get("status")
    if isinstance(s, (int, float)):
        return int(s)
    if isinstance(s, str):
        if s.isdigit():
            return int(s)
        return STATUS_NAMES.get(s.upper())
    return None


FEHLER_ART = [
    (("fan", "cooling"), "Lüfter / Kühlung", "Lüfter oder Pumpe prüfen, Kühlkreis entlüften."),
    (("overheat", "temperature", "too hot", "temp"), "Überhitzung", "Wasserdurchfluss und Vorlauftemperatur prüfen."),
    (("psu", "power supply", "voltage"), "Netzteil / Spannung", "Netzteil, Stecker und Netzspannung prüfen."),
    (("hashboard", "chain", "board", "asic", "chip"), "Hashboard", "Board-Stecker prüfen; bleibt es, Miner neu starten."),
    (("pool", "stratum", "connection", "network", "dns"), "Pool / Netzwerk", "Internet und Pool-Adresse prüfen."),
    (("tuner", "tuning", "autotun"), "Autotuning", "Tuner läuft neu ein – meist ohne Eingriff erledigt."),
]


def tuner_text(v: Any) -> str:
    if isinstance(v, int):
        return TUNER.get(v, "–")
    t = str(v or "").lower()
    for k, txt in (("stable", "stabil"), ("tuning", "tunt"), ("error", "Fehler"), ("disabled", "aus"), ("preheat", "Vorheizen"), ("running", "laufend")):
        if k in t:
            return txt
    return "–" if not t else str(v)


def fehler_klartext(liste: Any) -> list[dict[str, Any]]:
    """Fehler der Braiins API in verständliche Einträge umsetzen."""
    out = []
    for e in liste if isinstance(liste, list) else []:
        if not isinstance(e, dict):
            continue
        msg = str(e.get("message") or "")
        codes = [c for c in e.get("error_codes") or [] if isinstance(c, dict)]
        teile = [str(c.get("name")) + (f" {c.get('index')}" if c.get("index") is not None else "") for c in e.get("components") or [] if isinstance(c, dict) and c.get("name")]
        text = " ".join([msg] + [str(c.get("reason") or "") for c in codes]).lower()
        art, rat = "Meldung", ""
        for keys, a, r in FEHLER_ART:
            if any(k in text for k in keys):
                art, rat = a, r
                break
        hint = next((str(c.get("hint")) for c in codes if c.get("hint")), "")
        out.append(
            {
                "wann": e.get("timestamp"),
                "art": art,
                "text": msg or next((str(c.get("reason")) for c in codes if c.get("reason")), "Unbekannter Fehler"),
                "teile": teile,
                "code": next((c.get("code") for c in codes if c.get("code") is not None), None),
                "rat": rat or hint,
                "hinweis": hint if hint and hint != (rat or hint) else "",
            }
        )
    return out


def parse(raw: dict[str, Any]) -> dict[str, Any]:
    """Rohdaten der Endpunkte in die Werte umsetzen, die die Heizung braucht."""
    details = raw.get("details") or {}
    stats = raw.get("stats") or {}
    cons = raw.get("constraints") or {}
    boards_raw = raw.get("hashboards") or []
    cooling = raw.get("cooling") or {}
    power = _num(_g(stats, "power_stats", "approximated_consumption", "watt"))
    eff = _num(_g(stats, "power_stats", "efficiency", "joule_per_terahash"))
    boards = []
    for b in boards_raw:
        if not isinstance(b, dict):
            continue
        ghs = _num(_g(b, "stats", "real_hashrate", "last_5s", "gigahash_per_second"))
        boards.append(
            {
                "id": b.get("id"),
                "an": bool(b.get("enabled", True)),
                "hashrate": round(ghs / 1000, 2) if ghs is not None else None,
                "temp": _num(_g(b, "board_temp", "degree_c")),
                "chip_temp": _num(_g(b, "highest_chip_temp", "temperature", "degree_c")) or _num(_g(b, "highest_chip_temp", "degree_c")),
                "einlass": _num(_g(b, "lowest_inlet_temp", "degree_c")) or _num(_g(b, "lowest_water_inlet_temp", "degree_c")),
                "auslass": _num(_g(b, "highest_outlet_temp", "degree_c")) or _num(_g(b, "highest_water_outlet_temp", "degree_c")),
                "chips": _num(b.get("chips_count")),
                "freq": (_num(_g(b, "current_frequency", "hertz")) or 0) / 1e6 or None,
                "volt": _num(_g(b, "current_voltage", "volt")),
            }
        )
    hs_boards = [x["hashrate"] for x in boards if x["hashrate"] is not None]
    hashrate = round(sum(hs_boards), 2) if hs_boards else None
    code = _status_code(details)
    if code is None:
        laeuft = (power or 0) > 200 or (hashrate or 0) > 1
        code = 2 if laeuft else 3
    temps = [x["temp"] for x in boards if x["temp"] is not None and x["an"]]
    chip = [x["chip_temp"] for x in boards if x["chip_temp"] is not None]
    pools = []
    for grp in raw.get("pools") or []:
        for p in (grp.get("pools") or []) if isinstance(grp, dict) else []:
            if isinstance(p, dict):
                pools.append(
                    {
                        "url": p.get("url"),
                        "user": p.get("user"),
                        "gruppe": grp.get("name"),
                        "aktiv": bool(p.get("active")),
                        "alive": bool(p.get("alive", True)),
                        "best": _g(p, "stats", "best_share_str") or _num(_g(p, "stats", "best_share")),
                    }
                )
    pt = raw.get("power_target")
    if pt is None:
        pt = _num(_g(raw.get("mode") or {}, "tunermode", "target", "powertarget", "power_target", "watt"))
    version = raw.get("version") or {}
    return {
        "online": True,
        "status_code": code,
        "status": STATUS_TEXT.get(code, str(code)),
        "mining": code == 2,
        "leistung": power,
        "hashrate": hashrate,
        "effizienz": eff if eff else (round(power / hashrate, 2) if power and hashrate else None),
        "board_temp": round(sum(temps) / len(temps), 1) if temps else None,
        "chip_temp_max": max(chip) if chip else None,
        "einlass": min([x["einlass"] for x in boards if x["einlass"] is not None], default=None),
        "auslass": max([x["auslass"] for x in boards if x["auslass"] is not None], default=None),
        "boards": boards,
        "chips": sum(x["chips"] for x in boards if x["chips"]) or None,
        "leistungsziel": pt,
        "pt_min": _num(_g(cons, "tuner_constraints", "power_target", "min", "watt")),
        "pt_max": _num(_g(cons, "tuner_constraints", "power_target", "max", "watt")),
        "tuner": tuner_text(_g(raw.get("tuner_state") or {}, "overall_tuner_state")),
        "fehler": len(_g(raw.get("errors") or {}, "errors", default=[]) or []),
        "fehler_liste": fehler_klartext(_g(raw.get("errors") or {}, "errors", default=[]) or [])[:8],
        "pools": pools,
        "pool": next((p["url"] for p in pools if p["aktiv"]), None),
        "locate": bool(raw.get("locate")),
        "modell": _g(details, "miner_identity", "miner_model") or _g(details, "miner_identity", "name") or details.get("hostname"),
        "hostname": details.get("hostname"),
        "version": f"{version.get('major')}.{version.get('minor')}.{version.get('patch')}" if version.get("major") is not None else _g(details, "bos_version", "current"),
        "uptime_s": _num(details.get("bosminer_uptime_s")) or _num(details.get("system_uptime_s")),
        "lueft": [ _num(f.get("rpm")) for f in cooling.get("fans") or [] if isinstance(f, dict)],
        "soll_hashrate": round(_num(_g(stats, "miner_stats", "nominal_hashrate", "gigahash_per_second")) / 1000, 2) if _num(_g(stats, "miner_stats", "nominal_hashrate", "gigahash_per_second")) else None,
        "shares_ok": _num(_g(stats, "pool_stats", "accepted_shares")),
        "shares_abgelehnt": _num(_g(stats, "pool_stats", "rejected_shares")),
    }


class BraiinsClient:
    """Ein Miner mit Braiins OS+. Hält das Token und erneuert es selbst."""

    def __init__(self, session: aiohttp.ClientSession, ip: str, user: str, password: str) -> None:
        self.session = session
        self.ip = ip.strip().replace("http://", "").replace("https://", "").rstrip("/")
        self.user = user
        self.password = password
        self.base = f"http://{self.ip}/api/v1"
        self._token: str | None = None
        self._expires = 0.0
        self._lock = asyncio.Lock()

    async def login(self) -> None:
        try:
            async with asyncio.timeout(TIMEOUT):
                async with self.session.post(f"{self.base}/auth/login", json={"username": self.user, "password": self.password}) as r:
                    if r.status in (401, 403):
                        raise BraiinsAuthError("Benutzer oder Passwort falsch")
                    r.raise_for_status()
                    data = await r.json(content_type=None)
        except BraiinsError:
            raise
        except (TimeoutError, aiohttp.ClientError) as err:
            raise BraiinsError(f"Miner unter {self.ip} nicht erreichbar ({err})") from err
        token = data.get("token") if isinstance(data, dict) else None
        if not token:
            raise BraiinsError("Anmeldung ohne Token – ist das Braiins OS+?")
        self._token = token
        self._expires = time.time() + float(data.get("timeout_s", 3600)) - 60

    async def _auth(self) -> dict[str, str]:
        async with self._lock:
            if not self._token or time.time() > self._expires:
                await self.login()
        return {"Authorization": self._token or ""}

    async def _req(self, method: str, path: str, data: Any = None, retry: bool = True) -> Any:
        try:
            from . import beobachten
        except ImportError:
            beobachten = None
        if beobachten is not None and method.upper() != "GET" and beobachten.aktiv():
            beobachten.merken(f"Miner {self.base.split('//')[-1]}: {method} {path}" + (f" {data}" if data else ""))
            return {}
        headers = await self._auth()
        try:
            async with asyncio.timeout(TIMEOUT):
                async with self.session.request(method, f"{self.base}/{path}", headers=headers, json=data) as r:
                    if r.status == 401 and retry:
                        self._token = None
                        return await self._req(method, path, data, retry=False)
                    if r.status >= 400:
                        raise BraiinsError(f"{method.upper()} {path}: HTTP {r.status}")
                    if r.content_type == "application/json":
                        return await r.json()
                    txt = await r.text()
                    return txt or None
        except BraiinsError:
            raise
        except (TimeoutError, aiohttp.ClientError) as err:
            raise BraiinsError(f"{method.upper()} {path}: {err}") from err

    async def _get(self, path: str) -> Any:
        try:
            return await self._req("get", path)
        except BraiinsAuthError:
            raise
        except BraiinsError as err:
            _LOGGER.debug("Braiins %s: %s", self.ip, err)
            return None

    async def abrufen(self) -> dict[str, Any]:
        keys = ["version", "details", "constraints", "hashboards", "stats", "errors", "mode", "tuner_state", "pools", "locate", "cooling"]
        paths = ["version/", "miner/details", "configuration/constraints", "miner/hw/hashboards", "miner/stats", "miner/errors", "performance/mode", "performance/tuner-state", "pools/", "actions/locate", "cooling/state"]
        res = await asyncio.gather(*(self._get(p) for p in paths))
        raw = dict(zip(keys, res))
        if raw["stats"] is None and raw["details"] is None and raw["hashboards"] is None:
            raise BraiinsError(f"Miner {self.ip} antwortet nicht")
        hb = raw.get("hashboards")
        raw["hashboards"] = hb.get("hashboards") if isinstance(hb, dict) else hb
        return parse(raw)

    # ---------------------------------------------------------------- Befehle
    async def pause(self) -> None:
        await self._req("put", "actions/pause")

    async def fortsetzen(self) -> None:
        await self._req("put", "actions/resume")

    async def start(self) -> None:
        await self._req("put", "actions/start")

    async def stopp(self) -> None:
        await self._req("put", "actions/stop")

    async def neustart(self) -> None:
        await self._req("put", "actions/restart")

    async def reboot(self) -> None:
        await self._req("put", "actions/reboot")

    async def led(self, an: bool) -> None:
        await self._req("put", "actions/locate", an)

    async def pools_lesen(self) -> Any:
        return await self._req("get", "pools/")

    async def pools_setzen(self, gruppen: list[dict[str, Any]]) -> None:
        await self._req("put", "pools/batch", gruppen)

    async def leistungsziel(self, watt: int) -> None:
        await self._req("put", "performance/power-target", {"watt": int(watt)})
