"""Direktverbindung zum Miner – ohne hass-miner, über die Bibliothek pyasic.

pyasic wird beim ersten Verbinden nachinstalliert (dieselbe Version wie hass-miner),
damit die Integration auch ohne pyasic startet.
"""

from __future__ import annotations

import asyncio
import importlib
import logging
import time
from typing import Any

_LOGGER = logging.getLogger(__name__)

PYASIC_VERSION = "0.78.8"
POLL_S = 15
FEHLER_BIS_OFFLINE = 3


# --------------------------------------------------------------------------- pyasic laden
def _import_pyasic() -> Any:
    try:
        mod = importlib.import_module("pyasic")
        if hasattr(mod, "get_miner"):
            return mod
    except ImportError:
        pass
    return None


async def pyasic_laden(hass: Any) -> Any:
    """pyasic importieren, bei Bedarf installieren. Gibt das Modul zurück oder wirft RuntimeError."""
    mod = await hass.async_add_executor_job(_import_pyasic)
    if mod:
        return mod
    from homeassistant.util.package import install_package

    _LOGGER.info("Energiezentrale: installiere pyasic==%s", PYASIC_VERSION)
    ok = await hass.async_add_executor_job(install_package, f"pyasic=={PYASIC_VERSION}")
    if not ok:
        raise RuntimeError(f"pyasic {PYASIC_VERSION} konnte nicht installiert werden")
    importlib.invalidate_caches()
    mod = await hass.async_add_executor_job(_import_pyasic)
    if not mod:
        raise RuntimeError("pyasic ist installiert, lässt sich aber nicht laden")
    return mod


# --------------------------------------------------------------------------- Werte lesen
def _num(v: Any) -> float | None:
    if v is None:
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def ths(h: Any) -> float | None:
    """Hashrate in TH/s – egal ob pyasic sie als Zahl oder als Objekt mit Einheit liefert."""
    if h is None:
        return None
    for conv in ("into_unit", "into"):
        fn = getattr(h, conv, None)
        unit = getattr(h, "unit", None)
        if fn and unit is not None:
            th = getattr(type(unit), "TH", None)
            if th is not None:
                try:
                    r = fn(th)
                    v = _num(getattr(r, "value", r))
                    if v is not None:
                        return round(v, 3)
                except Exception:  # noqa: BLE001
                    pass
    v = _num(getattr(h, "value", h))
    if v is None:
        return None
    if v > 1e9:  # Rohwert in H/s
        v /= 1e12
    return round(v, 3)


def _attr(obj: Any, *names: str) -> Any:
    for n in names:
        v = getattr(obj, n, None)
        if v is not None:
            return v
    return None


def auswerten(d: Any) -> dict[str, Any]:
    """pyasic-MinerData in ein einfaches Wörterbuch übersetzen."""
    boards = []
    for b in list(getattr(d, "hashboards", None) or []):
        boards.append(
            {
                "slot": _attr(b, "slot", "position"),
                "temp": _num(_attr(b, "temp", "board_temperature")),
                "chip_temp": _num(_attr(b, "chip_temp", "outlet_chip_temperature", "inlet_chip_temperature")),
                "hashrate": ths(getattr(b, "hashrate", None)),
                "chips": _num(_attr(b, "chips", "working_chips")),
                "expected_chips": _num(getattr(b, "expected_chips", None)),
                "freq": _num(getattr(b, "frequency", None)),
                "volt": _num(getattr(b, "voltage", None)),
            }
        )
    boards.sort(key=lambda x: (x["slot"] is None, x["slot"] or 0))
    fans = [_num(getattr(f, "speed", None)) for f in list(getattr(d, "fans", None) or [])]
    pools = []
    for p in list(getattr(d, "pools", None) or []):
        pools.append(
            {
                "url": str(_attr(p, "url", "pool_url") or ""),
                "user": str(_attr(p, "user", "worker") or ""),
                "aktiv": bool(_attr(p, "active", "is_active")),
                "alive": bool(getattr(p, "alive", True)),
                "accepted": _num(_attr(p, "accepted", "accepted_shares")),
                "rejected": _num(_attr(p, "rejected", "rejected_shares")),
            }
        )
    chips_total = _num(getattr(d, "total_chips", None))
    eff = _num(_attr(d, "efficiency_fract", "efficiency"))
    temp_avg = _num(_attr(d, "temperature_avg", "temperature"))
    watt = _num(getattr(d, "wattage", None))
    hr = ths(getattr(d, "hashrate", None))
    if eff is None and watt and hr:
        eff = round(watt / hr, 2)
    return {
        "hostname": getattr(d, "hostname", None),
        "mac": getattr(d, "mac", None),
        "make": str(getattr(d, "make", "") or ""),
        "model": str(getattr(d, "model", "") or ""),
        "firmware": str(_attr(d, "fw_ver", "fw_version", "firmware") or ""),
        "is_mining": getattr(d, "is_mining", None),
        "hashrate": hr,
        "expected_hashrate": ths(getattr(d, "expected_hashrate", None)),
        "wattage": watt,
        "wattage_limit": _num(getattr(d, "wattage_limit", None)),
        "efficiency": eff,
        "temperature": temp_avg,
        "chips_total": chips_total,
        "pools": pools,
        "uptime": _num(getattr(d, "uptime", None)),
        "boards": boards,
        "fans": fans,
    }


# --------------------------------------------------------------------------- Client
class PyasicClient:
    """Miner über pyasic – dieselbe Technik wie hass-miner, für alle gängigen Firmwares.

    Gleiche Schnittstelle wie BraiinsClient, damit Entitäten und Seite beides nutzen können.
    """

    def __init__(self, hass: Any, ip: str, user: str = "", password: str = "", rpc_pw: str = "") -> None:
        self.hass = hass
        self.ip = ip.strip().replace("http://", "").replace("https://", "").rstrip("/")
        self.user = user
        self.password = password
        self.rpc_pw = rpc_pw
        self.miner: Any = None
        self._lock = asyncio.Lock()

    async def login(self) -> None:
        from .braiins import BraiinsError

        try:
            pa = await pyasic_laden(self.hass)
        except RuntimeError as err:
            raise BraiinsError(str(err)) from err
        try:
            miner = await asyncio.wait_for(pa.get_miner(self.ip), timeout=30)
        except Exception as err:  # noqa: BLE001
            raise BraiinsError(f"Miner unter {self.ip} nicht erreichbar ({err})") from err
        if miner is None:
            raise BraiinsError(f"Unter {self.ip} wurde kein Miner gefunden")
        api = getattr(miner, "rpc", None) or getattr(miner, "api", None)
        if api is not None and getattr(api, "pwd", None) is not None and self.rpc_pw:
            api.pwd = self.rpc_pw
        for iface, user, pw in ((getattr(miner, "web", None), self.user, self.password), (getattr(miner, "ssh", None), self.user, self.password)):
            if iface is None:
                continue
            if user and hasattr(iface, "username"):
                iface.username = user
            if pw and hasattr(iface, "pwd"):
                iface.pwd = pw
        self.miner = miner

    async def _m(self) -> Any:
        async with self._lock:
            if self.miner is None:
                await self.login()
        return self.miner

    async def abrufen(self) -> dict[str, Any]:
        from .braiins import BraiinsError

        m = await self._m()
        try:
            try:
                d = await asyncio.wait_for(m.get_data(), timeout=25)
            except Exception as err:  # noqa: BLE001 – VNish: ohne config noch einmal
                if "config" not in str(err).lower():
                    raise
                d = await asyncio.wait_for(m.get_data(exclude=["config"]), timeout=25)
        except Exception as err:  # noqa: BLE001
            self.miner = None
            raise BraiinsError(f"Miner {self.ip} antwortet nicht ({err})") from err
        res = umsetzen(auswerten(d), m)
        res.update(hersteller(m))
        if res.get("hersteller") in HINWEISE or res.get("firmware") in HINWEISE:
            res["hinweis"] = HINWEISE.get(res.get("firmware")) or HINWEISE.get(res.get("hersteller"))
        boards = res.get("boards") or []
        if boards and any(b.get("freq") is None or b.get("volt") is None for b in boards):
            await self._board_extra(m, boards)
        return res

    async def _board_extra(self, m: Any, boards: list[dict[str, Any]]) -> None:
        """Frequenz und Spannung je Board nachladen, wenn pyasic sie nicht liefert (Braiins OS)."""
        web = getattr(m, "web", None)
        fn = getattr(web, "get_hashboards", None)
        if fn is None:
            return
        try:
            raw = await asyncio.wait_for(fn(), timeout=10)
        except Exception as err:  # noqa: BLE001
            _LOGGER.debug("Energiezentrale: Board-Details von %s nicht lesbar: %s", self.ip, err)
            return
        liste = raw.get("hashboards") if isinstance(raw, dict) else raw
        if not isinstance(liste, list):
            return

        def tief(d: Any, namen: tuple[str, ...], feld: str) -> float | None:
            for n in namen:
                v = d.get(n) if isinstance(d, dict) else None
                if isinstance(v, dict):
                    v = v.get(feld)
                val = _num(v)
                if val is not None:
                    return val
            return None

        for i, b in enumerate(liste):
            if not isinstance(b, dict) or i >= len(boards):
                continue
            f = tief(b, ("current_frequency", "currentFrequency", "frequency"), "hertz")
            v = tief(b, ("current_voltage", "currentVoltage", "voltage"), "volt")
            if f is not None and boards[i].get("freq") is None:
                boards[i]["freq"] = round(f / 1e6, 1) if f > 1e5 else round(f, 1)
            if v is not None and boards[i].get("volt") is None:
                boards[i]["volt"] = round(v, 2)

    async def _cmd(self, name: str, *args: Any) -> None:
        from . import beobachten
        from .braiins import BraiinsError

        if beobachten.aktiv():
            beobachten.merken(f"Miner {self.ip}: {name}{' ' + ', '.join(map(str, args)) if args else ''}")
            return

        m = await self._m()
        fn = getattr(m, name, None)
        if fn is None:
            raise BraiinsError(f"Diese Firmware kann „{name}“ nicht")
        try:
            await fn(*args)
        except Exception as err:  # noqa: BLE001 – manche Firmware antwortet leer, führt aber aus
            if name in ("stop_mining", "resume_mining"):
                _LOGGER.warning("Energiezentrale: %s %s meldet: %s", self.ip, name, err)
                return
            raise BraiinsError(f"{name}: {err}") from err

    async def pause(self) -> None:
        await self._cmd("stop_mining")

    async def fortsetzen(self) -> None:
        await self._cmd("resume_mining")

    async def start(self) -> None:
        await self._cmd("resume_mining")

    async def stopp(self) -> None:
        await self._cmd("stop_mining")

    async def neustart(self) -> None:
        await self._cmd("restart_backend")

    async def reboot(self) -> None:
        await self._cmd("reboot")

    async def led(self, an: bool) -> None:
        await self._cmd("fault_light_on" if an else "fault_light_off")

    async def leistungsziel(self, watt: int) -> None:
        m = await self._m()
        h = hersteller(m)
        if h.get("hersteller") == "AvalonMiner":
            await self._avalon_modus(m, avalon_modus(h.get("modell", ""), watt))
            return
        if not getattr(m, "supports_set_power_limit", True):
            from .braiins import BraiinsError

            raise BraiinsError("Diese Firmware erlaubt kein Leistungsziel" + (f" – {HINWEISE[h['hersteller']]}" if h.get("hersteller") in HINWEISE else ""))
        await self._cmd("set_power_limit", int(watt))

    async def _avalon_modus(self, m: Any, modus: int) -> None:
        """Avalon: Arbeitsmodus über die cgminer-API (ascset 0,workmode,set,N)."""
        from . import beobachten
        from .braiins import BraiinsError

        if beobachten.aktiv():
            beobachten.merken(f"Miner {self.ip}: Avalon-Arbeitsmodus {['Eco', 'Standard', 'Super'][modus]}")
            return
        if getattr(self, "_avalon_zuletzt", None) == modus:
            return
        rpc = getattr(m, "rpc", None) or getattr(m, "api", None)
        if rpc is None or not hasattr(rpc, "send_command"):
            raise BraiinsError("Avalon: keine API-Verbindung für den Arbeitsmodus")
        try:
            await rpc.send_command("ascset", parameters=f"0,workmode,set,{modus}")
        except Exception as err:  # noqa: BLE001
            raise BraiinsError(f"Avalon-Arbeitsmodus: {err}") from err
        self._avalon_zuletzt = modus


# Avalon (Canaan) kennen kein Leistungsziel, nur Arbeitsmodi – ungefähre Leistung je Modus (W)
AVALON_MODI: dict[str, list[int]] = {
    "nano": [70, 100, 140],  # Nano 3/3S: Eco, Standard, Super
    "mini": [500, 650, 800],  # Mini 3
    "q": [1000, 1300, 1670],  # Avalon Q
}


def avalon_modus(modell: str, watt: float) -> int:
    """Arbeitsmodus (0 = Eco, 1 = Standard, 2 = Super), der am besten unter das Leistungsziel passt."""
    m = (modell or "").lower()
    stufen = next((v for k, v in AVALON_MODI.items() if k in m), AVALON_MODI["nano"])
    passend = [i for i, w in enumerate(stufen) if w <= watt + 5]
    return passend[-1] if passend else 0


def hersteller(miner: Any) -> dict[str, str]:
    """Hersteller und Firmware aus pyasic – für Anzeige und Sonderwege (Avalon-Modi, Whatsminer-API)."""
    if miner is None:
        return {}
    make = str(getattr(miner, "make", "") or "").replace("MinerMake.", "")
    fw = str(getattr(miner, "firmware", "") or "").replace("MinerFirmware.", "")
    modell = str(getattr(miner, "model", "") or getattr(miner, "raw_model", "") or "")
    cls = type(miner).__name__.lower()
    if not make:
        for k, n in (("whatsminer", "WhatsMiner"), ("btminer", "WhatsMiner"), ("avalon", "AvalonMiner"), ("antminer", "AntMiner"), ("iceriver", "IceRiver"), ("goldshell", "Goldshell"), ("auradine", "Auradine")):
            if k in cls:
                make = n
                break
    if not fw:
        for k, n in (("luxos", "LuxOS"), ("vnish", "VNish"), ("bos", "BraiinsOS"), ("epic", "ePIC"), ("marathon", "MaraFW"), ("hiveon", "Hiveon")):
            if k in cls:
                fw = n
                break
    norm = {"whatsminer": "WhatsMiner", "avalonminer": "AvalonMiner", "avalon": "AvalonMiner", "antminer": "AntMiner", "iceriver": "IceRiver", "goldshell": "Goldshell", "auradine": "Auradine", "bitaxe": "Bitaxe"}
    make = norm.get(make.lower().replace(" ", ""), make)
    fwn = {"luxos": "LuxOS", "vnish": "VNish", "braiinsos": "BraiinsOS", "bos": "BraiinsOS", "stock": "Stock", "epic": "ePIC", "marathon": "MaraFW", "hiveon": "Hiveon"}
    fw = fwn.get(fw.lower().replace(" ", "").replace("+", ""), fw)
    return {"hersteller": make or "unbekannt", "firmware": fw or "Stock", "modell": modell}


HINWEISE = {
    "WhatsMiner": "WhatsMiner: In der WhatsMiner-Tools-App bzw. Weboberfläche die API einschalten („API Switch“) und unter „RPC-Passwort“ das Admin-Passwort eintragen (Standard: admin). Leistungsziel nur mit API-Schreibrechten.",
    "AvalonMiner": "Avalon (Nano/Mini/Q): kein freies Leistungsziel – die Energiezentrale wählt den passenden Arbeitsmodus (Eco/Standard/Super).",
    "LuxOS": "LuxOS: Leistung über Profile – das Leistungsziel wird dem nächsten Profil zugeordnet.",
    "VNish": "VNish: Leistungsziel über die Autotune-Presets; ältere Versionen nur Start/Stopp.",
    "IceRiver": "IceRiver: nur Überwachung und Start/Stopp, kein Leistungsziel.",
}


def umsetzen(d: dict[str, Any], miner: Any = None) -> dict[str, Any]:
    """pyasic-Werte in dasselbe Format wie braiins.parse() bringen."""
    boards = []
    for b in d.get("boards") or []:
        boards.append(
            {
                "id": b.get("slot"),
                "an": True,
                "hashrate": b.get("hashrate"),
                "temp": b.get("temp"),
                "chip_temp": b.get("chip_temp"),
                "einlass": None,
                "auslass": None,
                "chips": b.get("chips"),
                "freq": b.get("freq"),
                "volt": b.get("volt"),
            }
        )
    temps = [x["temp"] for x in boards if x["temp"] is not None]
    pools = d.get("pools") or []
    aktiv = next((p for p in pools if p["aktiv"]), pools[0] if pools else None)
    acc = [p["accepted"] for p in pools if p.get("accepted") is not None]
    rej = [p["rejected"] for p in pools if p.get("rejected") is not None]
    chips_b = sum(x["chips"] for x in boards if x["chips"]) or None
    chip = [x["chip_temp"] for x in boards if x["chip_temp"] is not None]
    mining = d.get("is_mining")
    if mining is None:
        mining = (d.get("wattage") or 0) > 200 or (d.get("hashrate") or 0) > 1
    modell = " ".join(x for x in (d.get("make"), d.get("model")) if x) or None
    return {
        "online": True,
        "status_code": 2 if mining else 3,
        "status": "läuft" if mining else "pausiert",
        "mining": bool(mining),
        "leistung": d.get("wattage"),
        "hashrate": d.get("hashrate"),
        "effizienz": d.get("efficiency"),
        "board_temp": d.get("temperature") if d.get("temperature") is not None else (round(sum(temps) / len(temps), 1) if temps else None),
        "soll_hashrate": d.get("expected_hashrate"),
        "shares_ok": sum(acc) if acc else None,
        "shares_abgelehnt": sum(rej) if rej else None,
        "chip_temp_max": max(chip) if chip else None,
        "einlass": None,
        "auslass": None,
        "boards": boards,
        "chips": chips_b or d.get("chips_total"),
        "leistungsziel": d.get("wattage_limit"),
        "pt_min": None,
        "pt_max": None,
        "tuner": "–",
        "fehler": 0,
        "fehler_liste": [],
        "pools": [{k: p[k] for k in ("url", "user", "aktiv", "alive")} for p in pools],
        "pool": aktiv["url"] if aktiv else None,
        "locate": False,
        "modell": modell,
        "hostname": d.get("hostname"),
        "version": d.get("firmware") or None,
        "uptime_s": d.get("uptime"),
        "lueft": d.get("fans") or [],
        "kann_leistung": bool(getattr(miner, "supports_set_power_limit", True)) if miner is not None else True,
        "kann_aus": bool(getattr(miner, "supports_shutdown", True)) if miner is not None else True,
    }


async def netz_suchen(hass: Any, subnetz: str) -> list[dict[str, Any]]:
    """Miner im Subnetz finden (z. B. 192.168.1.0/24)."""
    pa = await pyasic_laden(hass)
    net_mod = importlib.import_module("pyasic.network")
    MN = getattr(net_mod, "MinerNetwork")
    if hasattr(MN, "from_subnet"):
        net = MN.from_subnet(subnetz)
    else:
        net = MN(subnetz)
    scan = getattr(net, "scan", None) or getattr(net, "scan_network_for_miners")
    miners = await asyncio.wait_for(scan(), timeout=120)
    out = []
    for m in miners or []:
        out.append({"ip": str(getattr(m, "ip", "")), "modell": " ".join(str(x) for x in (getattr(m, "make", ""), getattr(m, "model", "")) if x)})
    _ = pa
    return out
