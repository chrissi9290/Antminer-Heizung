"""Shelly, Tasmota und ESPHome direkt im Netz – ohne Umweg über eine andere Integration.

Jedes Gerät liefert Werte (Leistung, Zählerstand, Temperatur …) und hat ggf. Schaltausgänge.
- Shelly Gen2+ (Plus/Pro/Gen3/Gen4): RPC über HTTP (Shelly.GetStatus, Switch.Set)
- Shelly Gen1: /status, /relay/<n>?turn=on|off
- Tasmota: /cm?cmnd=Status 10 (Sensoren), Power<n>
- ESPHome mit „web_server“: GET /sensor/<id>, POST /switch/<id>/turn_on|turn_off
"""

from __future__ import annotations

import json
from typing import Any
from urllib.parse import quote


def _f(v: Any) -> float | None:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if x == x else None


async def _json(u: Any, url: str, methode: str = "GET", daten: Any = None, auth: tuple[str, str] | None = None) -> Any:
    s = u.http()
    kw: dict[str, Any] = {"timeout": 6}
    if auth and auth[1]:
        import aiohttp

        kw["auth"] = aiohttp.BasicAuth(auth[0] or "admin", auth[1])
    if daten is not None:
        kw["json"] = daten
    async with s.request(methode, url, **kw) as r:
        if r.status == 401:
            raise RuntimeError("Passwort nötig oder falsch")
        if r.status >= 400:
            raise RuntimeError(f"HTTP {r.status}")
        text = await r.text()
        try:
            return json.loads(text) if text else {}
        except ValueError:
            return {"_text": text}


class Klein:
    def __init__(self, cfg: dict[str, Any], umgebung: Any) -> None:
        self.cfg = cfg
        self.u = umgebung
        self.host = str(cfg.get("host") or "").strip()
        self.auth = (str(cfg.get("benutzer") or "admin"), str(cfg.get("passwort") or ""))

    async def lesen(self) -> dict[str, Any]:
        """{"werte": {name: (wert, einheit)}, "schalter": {nr: bool}}"""
        raise NotImplementedError

    async def schalten(self, nr: str, an: bool) -> None:
        raise NotImplementedError


class Shelly(Klein):
    gen: int | None = None

    async def _gen(self) -> int:
        if self.gen is None:
            info = await _json(self.u, f"http://{self.host}/shelly")
            self.gen = int(info.get("gen") or 1)
        return self.gen

    async def lesen(self) -> dict[str, Any]:
        werte: dict[str, tuple[float, str]] = {}
        schalter: dict[str, bool] = {}
        if await self._gen() >= 2:
            st = await _json(self.u, f"http://{self.host}/rpc/Shelly.GetStatus", auth=self.auth)
            netz = 0.0
            netz_da = False
            for k, v in st.items():
                if not isinstance(v, dict):
                    continue
                typ, _, nr = k.partition(":")
                if typ == "switch":
                    schalter[nr] = bool(v.get("output"))
                    if _f(v.get("apower")) is not None:
                        werte[f"leistung_{nr}"] = (_f(v["apower"]), "W")
                    if isinstance(v.get("aenergy"), dict) and _f(v["aenergy"].get("total")) is not None:
                        werte[f"energie_{nr}"] = (_f(v["aenergy"]["total"]) / 1000, "kWh")
                elif typ == "em" and _f(v.get("total_act_power")) is not None:
                    netz += _f(v["total_act_power"])
                    netz_da = True
                elif typ == "em1" and _f(v.get("act_power")) is not None:
                    werte[f"leistung_{nr}"] = (_f(v["act_power"]), "W")
                elif typ == "pm1" and _f(v.get("apower")) is not None:
                    werte[f"leistung_{nr}"] = (_f(v["apower"]), "W")
                elif typ == "temperature" and _f(v.get("tC")) is not None:
                    werte[f"temperatur_{nr}"] = (_f(v["tC"]), "°C")
                elif typ == "emdata" and _f(v.get("total_act")) is not None:
                    werte["bezug_kwh"] = (_f(v["total_act"]) / 1000, "kWh")
                    if _f(v.get("total_act_ret")) is not None:
                        werte["einspeisung_kwh"] = (_f(v["total_act_ret"]) / 1000, "kWh")
            if netz_da:
                werte["netz"] = (netz, "W")
        else:
            st = await _json(self.u, f"http://{self.host}/status", auth=self.auth)
            for i, r in enumerate(st.get("relays") or []):
                schalter[str(i)] = bool(r.get("ison"))
            for i, m in enumerate(st.get("meters") or []):
                if _f(m.get("power")) is not None:
                    werte[f"leistung_{i}"] = (_f(m["power"]), "W")
            em = st.get("emeters") or []
            if em:
                werte["netz"] = (sum(_f(e.get("power")) or 0.0 for e in em), "W")
            for i, t in enumerate((st.get("ext_temperature") or {}).values()):
                if _f(t.get("tC")) is not None:
                    werte[f"temperatur_{i}"] = (_f(t["tC"]), "°C")
        return {"werte": werte, "schalter": schalter}

    async def schalten(self, nr: str, an: bool) -> None:
        if await self._gen() >= 2:
            await _json(self.u, f"http://{self.host}/rpc/Switch.Set?id={int(nr)}&on={'true' if an else 'false'}", auth=self.auth)
        else:
            await _json(self.u, f"http://{self.host}/relay/{int(nr)}?turn={'on' if an else 'off'}", auth=self.auth)


class Tasmota(Klein):
    async def _cmd(self, cmd: str) -> Any:
        pw = f"&user={quote(self.auth[0])}&password={quote(self.auth[1])}" if self.auth[1] else ""
        return await _json(self.u, f"http://{self.host}/cm?cmnd={quote(cmd)}{pw}")

    async def lesen(self) -> dict[str, Any]:
        werte: dict[str, tuple[float, str]] = {}
        schalter: dict[str, bool] = {}
        st = await self._cmd("Status 10")
        sns = (st.get("StatusSNS") or {}) if isinstance(st, dict) else {}
        for name, block in sns.items():
            if not isinstance(block, dict):
                continue
            for k, v in block.items():
                x = _f(v)
                if x is None:
                    continue
                key = f"{name}_{k}".lower()
                einheit = "W" if k.lower() in ("power", "power_curr") else "kWh" if k.lower() in ("total", "total_in", "total_out", "today") else "°C" if k.lower() == "temperature" else "%" if k.lower() == "humidity" else ""
                werte[key] = (x, einheit)
                if k.lower() == "power_curr":
                    werte["netz"] = (x, "W")
        pw = await self._cmd("Power0")
        if isinstance(pw, dict):
            for k, v in pw.items():
                if k.upper().startswith("POWER"):
                    nr = k[5:] or "1"
                    schalter[nr] = str(v).upper() == "ON"
        return {"werte": werte, "schalter": schalter}

    async def schalten(self, nr: str, an: bool) -> None:
        await self._cmd(f"Power{nr} {'On' if an else 'Off'}")


class ESPHome(Klein):
    """ESPHome mit Komponente „web_server“. cfg["sensoren"] / cfg["schalter"]: Objekt-IDs, mit Komma getrennt."""

    def _ids(self, key: str) -> list[str]:
        return [x.strip() for x in str(self.cfg.get(key) or "").split(",") if x.strip()]

    async def lesen(self) -> dict[str, Any]:
        werte: dict[str, tuple[float, str]] = {}
        schalter: dict[str, bool] = {}
        for sid in self._ids("sensoren"):
            d = await _json(self.u, f"http://{self.host}/sensor/{quote(sid)}", auth=self.auth)
            if _f(d.get("value")) is not None:
                teile = str(d.get("state") or "").split()
                werte[sid] = (_f(d["value"]), teile[1] if len(teile) > 1 else "")
        for sid in self._ids("schalter"):
            d = await _json(self.u, f"http://{self.host}/switch/{quote(sid)}", auth=self.auth)
            schalter[sid] = str(d.get("state") or "").upper() == "ON" or d.get("value") is True
        return {"werte": werte, "schalter": schalter}

    async def schalten(self, nr: str, an: bool) -> None:
        await _json(self.u, f"http://{self.host}/switch/{quote(nr)}/{'turn_on' if an else 'turn_off'}", methode="POST", auth=self.auth)


KLEIN: dict[str, type[Klein]] = {"shelly": Shelly, "tasmota": Tasmota, "esphome": ESPHome}
