"""Kleine Miner (Lotto-/Solo-Miner wie Bitaxe, NerdQAxe, NerdMiner): bis zu 30 Stück.

Jeder kleine Miner hat:
- einen Schalter (z. B. Steckdose) zum Ein- und Ausschalten – ohne Schalter nur Anzeige,
- optional eine IP-Adresse (AxeOS-API von Bitaxe/NerdQAxe: Leistung, Hashrate, Temperatur, beste Difficulty),
- optional einen Leistungssensor, sonst zählt die Leistung laut API oder die eingetragene Nennleistung,
- einen Modus: frei (nicht steuern), aus, sonne (nur Überschuss), immer (rund um die Uhr).

Im Modus „sonne“ bekommen die kleinen Miner der Reihe nach Überschuss – je nach Einstellung
vor oder nach dem großen Miner, oder an ihrem Platz in der Rangfolge des Energiemanagers.
"""

from __future__ import annotations

import asyncio
import logging
import math
import re
import time
from typing import Any

import voluptuous as vol

_LOGGER = logging.getLogger(__name__)

MAX_KM = 30
MODI = ("frei", "aus", "sonne", "immer")
PROFILE = ("standard", "eco", "turbo", "getunt")
TUNE_BOOT_S = 150  # nach Neustart warten, bis die Hashrate stabil ist
TAKT_S = 30
ABRUF_S = 30
DIFF_S = 6 * 3600
SUFFIX = {"k": 1e3, "m": 1e6, "g": 1e9, "t": 1e12, "p": 1e15, "e": 1e18}
IP_RE = re.compile(r"^[A-Za-z0-9.\-:]{3,80}$")


def _id(s: Any) -> str:
    return re.sub(r"[^a-z0-9_]", "", str(s or "").lower())[:24]


def _f(v: Any, d: float) -> float:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return d
    return x if math.isfinite(x) else d


def diff_zahl(v: Any) -> float | None:
    """Difficulty aus AxeOS lesen: Zahl oder Text wie „4.29G“ / „812M“."""
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v) if math.isfinite(float(v)) else None
    m = re.match(r"^\s*([0-9]+(?:[.,][0-9]+)?)\s*([kKmMgGtTpPeE]?)", str(v))
    if not m:
        return None
    return float(m.group(1).replace(",", ".")) * SUFFIX.get(m.group(2).lower(), 1.0)


def km_pruefen(value: Any) -> dict[str, Any]:
    """Einstellung „km“ prüfen und bereinigen: {liste: [...]}."""
    if not isinstance(value, dict):
        raise vol.Invalid("Kleine Miner: Objekt erwartet")
    liste: list[dict[str, Any]] = []
    ids: set[str] = set()
    for v in value.get("liste") or []:
        if not isinstance(v, dict):
            continue
        kid = _id(v.get("id")) or f"k{len(liste) + 1}"
        while kid in ids:
            kid = f"{kid[:20]}_{len(liste) + 1}"
        ids.add(kid)
        ip = str(v.get("ip") or "").strip().removeprefix("http://").removeprefix("https://").strip("/")
        if ip and not IP_RE.match(ip):
            raise vol.Invalid(f"Kleiner Miner {v.get('name') or kid}: IP-Adresse ungültig")
        liste.append({
            "id": kid,
            "name": str(v.get("name") or f"Miner {len(liste) + 1}")[:40],
            "modus": v.get("modus") if v.get("modus") in MODI else "sonne",
            "schalter": str(v.get("schalter") or "")[:120],
            "leistung": str(v.get("leistung") or "")[:120],
            "ip": ip[:80],
            "watt": max(1.0, min(5000.0, _f(v.get("watt"), 20))),
            "hash_gh": max(0.0, _f(v.get("hash_gh"), 0)),
        })
        if len(liste) >= MAX_KM:
            break
    return {"liste": liste}


def zuteilen(budget: float, kandidaten: list[tuple[str, float, bool]], reserve: float, hyst: float) -> dict[str, bool]:
    """Überschuss der Reihe nach vergeben. kandidaten: (id, watt, läuft) in Rangfolge.

    Ein neuer Miner braucht watt + reserve, ein laufender bleibt bis watt − hyst.
    Wer nicht passt, wird übersprungen (ein kleinerer weiter hinten passt vielleicht noch).
    """
    rest = budget
    out: dict[str, bool] = {}
    for kid, watt, laeuft in kandidaten:
        braucht = watt - hyst if laeuft else watt + reserve
        if rest >= braucht and rest > 0:
            out[kid] = True
            rest -= watt
        else:
            out[kid] = False
    return out


def stufen_zuteilen(budget: float, kandidaten: list[tuple[str, float, str, float | None]], reserve: float, hyst: float) -> dict[str, str]:
    """Wie zuteilen(), aber mit Drossel-Stufe. kandidaten: (id, watt voll, jetzt „voll“/„drossel“/„aus“, watt gedrosselt oder None).

    Ergebnis je Miner: „voll“, „drossel“ oder „aus“. Wer schon läuft, bleibt bis zur Hysterese auf seiner Stufe.
    """
    rest = budget
    out: dict[str, str] = {}
    for kid, voll, jetzt, low in kandidaten:
        braucht_voll = voll - min(hyst, voll * 0.25) if jetzt == "voll" else voll + reserve
        braucht_low = (low - min(hyst, low * 0.25) if jetzt in ("voll", "drossel") else low + reserve) if low else None
        if rest >= braucht_voll and rest > 0:
            out[kid] = "voll"
            rest -= voll
        elif braucht_low is not None and rest >= braucht_low and rest > 0:
            out[kid] = "drossel"
            rest -= low or 0.0
        else:
            out[kid] = "aus"
    return out


def _naechste(opts: list[float], ziel: float, unten: bool = True) -> float | None:
    """Nächste erlaubte Option unter (unten=True) bzw. über dem Ziel."""
    if not opts:
        return None
    if unten:
        k = [o for o in opts if o <= ziel + 0.5]
        return max(k) if k else min(opts)
    k = [o for o in opts if o >= ziel - 0.5]
    return min(k) if k else max(opts)


def profil_werte(asic: dict[str, Any], profil: str, getunt: dict[str, Any] | None = None) -> tuple[float, float | None] | None:
    """(Takt MHz, Kernspannung mV oder None) für ein Profil – nur aus den Optionen, die der Miner selbst anbietet."""
    df = asic.get("f_default")
    fopts = asic.get("opts") or []
    vopts = asic.get("v_opts") or []
    dv = asic.get("v_default")
    if not df and fopts:
        df = fopts[len(fopts) // 2]
    if not df:
        return None
    if profil == "getunt":
        if getunt and getunt.get("f"):
            return float(getunt["f"]), getunt.get("v")
        profil = "standard"
    if profil == "standard":
        return df, dv
    if profil == "eco":
        f = _naechste(fopts, df * 0.8, True) if fopts else round(df * 0.8)
        v = _naechste(vopts, dv - 50, True) if (vopts and dv) else dv
        return f, v
    if profil == "turbo":
        f = _naechste(fopts, df * 1.15, True) if fopts else round(df * 1.15)
        f = max(f, df)
        v = _naechste(vopts, dv + 40, False) if (vopts and dv) else dv
        return f, v
    return df, dv


def tune_kandidaten(asic: dict[str, Any]) -> tuple[list[float], list[float | None]]:
    """Takt-Stufen (aufsteigend) und Spannungs-Stufen für den Auto-Tune."""
    df = asic.get("f_default") or (asic.get("opts") or [None])[len(asic.get("opts") or [0]) // 2]
    if not df:
        return [], [None]
    fopts = [o for o in (asic.get("opts") or []) if df * 0.7 <= o <= df * 1.25]
    if not fopts:
        fopts = sorted({round(df * x) for x in (0.8, 0.9, 1.0, 1.1, 1.2)})
    if len(fopts) > 7:
        schritt = (len(fopts) - 1) / 6
        fopts = sorted({fopts[round(i * schritt)] for i in range(7)})
    dv = asic.get("v_default")
    vopts = [v for v in (asic.get("v_opts") or []) if dv and dv - 100 <= v <= dv + 60]
    return sorted(fopts), (sorted(vopts) if vopts else [dv])


def pool_zerlegen(url: str) -> tuple[str, int] | None:
    """„stratum+tcp://solo.ckpool.org:3333“ → („solo.ckpool.org“, 3333)."""
    m = re.match(r"^\s*(?:stratum\+(?:tcp|ssl)://)?([A-Za-z0-9.\-]+):(\d{2,5})\s*$", str(url or ""))
    if not m:
        return None
    return m.group(1), int(m.group(2))


def worker_name(name: str) -> str:
    w = re.sub(r"[^a-z0-9]", "", str(name or "").lower())[:20]
    return w or "bitaxe"


def chance_tag(hash_gh: float, difficulty: float | None) -> float | None:
    """Wahrscheinlichkeit, an einem Tag einen Block zu finden (Solo)."""
    if not difficulty or hash_gh <= 0:
        return None
    return 1 - math.exp(-hash_gh * 1e9 * 86400 / (difficulty * 2**32))


class Kleinminer:
    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.z: dict[str, dict[str, Any]] = {}
        self.api: dict[str, dict[str, Any]] = {}
        self.best: dict[str, float] = {}
        self.bloecke: list[dict[str, Any]] = []
        self.difficulty: float | None = None
        self.budget: float | None = None
        self.quelle = ""
        self._last = -1e9
        self._abruf = -1e9
        self._diff_at = -1e9
        self._laeuft_abruf = False
        self.asic: dict[str, dict[str, Any]] = {}
        self.f_voll: dict[str, float] = {}
        self.stats: dict[str, dict[str, dict[str, float]]] = {}
        self.block_zahl: dict[str, int] = {}
        self._stat_t = 0.0
        self.profil: dict[str, str] = {}
        self.getunt: dict[str, dict[str, Any]] = {}
        self.tune: dict[str, dict[str, Any]] = {}

    # ------------------------------------------------------------ Speicher
    def laden(self, daten: dict[str, Any] | None) -> None:
        d = daten or {}
        self.best = {str(k): float(v) for k, v in (d.get("best") or {}).items() if isinstance(v, (int, float))}
        self.bloecke = list(d.get("bloecke") or [])[-10:]
        if isinstance(d.get("difficulty"), (int, float)):
            self.difficulty = float(d["difficulty"])
        self.f_voll = {str(k): float(v) for k, v in (d.get("f_voll") or {}).items() if isinstance(v, (int, float))}
        self.stats = {str(k): dict(v) for k, v in (d.get("stats") or {}).items() if isinstance(v, dict)}
        self.block_zahl = {str(k): int(v) for k, v in (d.get("block_zahl") or {}).items() if isinstance(v, (int, float))}
        self.profil = {str(k): str(v) for k, v in (d.get("profil") or {}).items() if v in PROFILE}
        self.getunt = {str(k): dict(v) for k, v in (d.get("getunt") or {}).items() if isinstance(v, dict)}
        # ein abgebrochener Tune (Neustart von HA) wird nicht fortgesetzt
        self.tune = {str(k): {**v, "status": "abgebrochen", "grund": "Home Assistant neu gestartet"} if v.get("status") == "laeuft" else dict(v) for k, v in (d.get("tune") or {}).items() if isinstance(v, dict)}

    def daten(self) -> dict[str, Any]:
        return {"best": self.best, "bloecke": self.bloecke[-10:], "difficulty": self.difficulty, "f_voll": self.f_voll, "stats": self.stats, "block_zahl": self.block_zahl,
                "profil": self.profil, "getunt": self.getunt, "tune": {k: {**v, "verlauf": v.get("verlauf", [])[-40:]} for k, v in self.tune.items()}}

    def cfg(self) -> dict[str, Any]:
        try:
            return km_pruefen(self.c._settings().get("km") or {})
        except vol.Invalid:
            return {"liste": []}

    def sofort(self) -> None:
        self._last = -1e9

    # ------------------------------------------------------------ Messen
    def _w(self, eid: str) -> float | None:
        if not eid:
            return None
        st = self.c.hass.states.get(eid)
        if not st or st.state in ("unavailable", "unknown", ""):
            return None
        try:
            v = float(st.state)
        except ValueError:
            return None
        if str(st.attributes.get("unit_of_measurement") or "").lower() == "kw":
            v *= 1000
        return v

    def pause_ok(self, m: dict[str, Any]) -> bool:
        """Ohne Schalter: AxeOS kann pausieren (ab ESP-Miner 2.14)."""
        a = self.api.get(m["id"]) or {}
        return bool(m.get("ip")) and bool(a.get("pause_ok"))

    def steuerbar(self, m: dict[str, Any]) -> bool:
        return bool(m.get("schalter")) or self.pause_ok(m)

    def stecker_an(self, m: dict[str, Any]) -> bool | None:
        if not m.get("schalter"):
            return None
        st = self.c.hass.states.get(m["schalter"])
        if not st or st.state in ("unavailable", "unknown"):
            return None
        return st.state == "on"

    def schalter_an(self, m: dict[str, Any]) -> bool | None:
        """Ist der Miner eingeschaltet? Schalter, sonst Pause-Zustand laut AxeOS."""
        an = self.stecker_an(m)
        if an is not None or m.get("schalter"):
            return an
        a = self.api.get(m["id"]) or {}
        if self.pause_ok(m) and a.get("ok"):
            return not a.get("paused")
        return None

    def laeuft(self, m: dict[str, Any]) -> bool:
        an = self.schalter_an(m)
        if an is not None:
            return an and not (self.api.get(m["id"]) or {}).get("paused")
        a = self.api.get(m["id"]) or {}
        return bool(a.get("ok")) and not a.get("paused")

    def ist(self, m: dict[str, Any]) -> float:
        """Was der kleine Miner gerade zieht: Sensor → API → Nennleistung."""
        w = self._w(m.get("leistung", ""))
        if w is not None:
            return max(0.0, w)
        if not self.laeuft(m):
            return 0.0
        a = self.api.get(m["id"]) or {}
        if a.get("ok") and a.get("power"):
            return float(a["power"]) * 1.08  # Netzteil-Verluste grob dazu
        return float(m["watt"])

    def hash_gh(self, m: dict[str, Any]) -> float:
        a = self.api.get(m["id"]) or {}
        if a.get("ok") and a.get("hash_gh") is not None:
            return float(a["hash_gh"])
        return float(m["hash_gh"]) if self.laeuft(m) else 0.0

    # ------------------------------------------------------------ AxeOS
    async def _abrufen_eins(self, session: Any, m: dict[str, Any]) -> None:
        import aiohttp

        alt = self.api.get(m["id"]) or {}
        try:
            async with asyncio.timeout(5):
                async with session.get(f"http://{m['ip']}/api/system/info") as r:
                    if r.status != 200:
                        raise aiohttp.ClientError(f"HTTP {r.status}")
                    d = await r.json(content_type=None)
        except (TimeoutError, aiohttp.ClientError, ValueError) as err:
            self.api[m["id"]] = {**alt, "ok": False, "fehler": str(err) or "nicht erreichbar"}
            return
        if not isinstance(d, dict):
            self.api[m["id"]] = {**alt, "ok": False, "fehler": "unerwartete Antwort"}
            return
        best = diff_zahl(d.get("bestDiff"))
        pools = d.get("pools") if isinstance(d.get("pools"), list) else []
        prim = next((p for p in pools if isinstance(p, dict) and p.get("id") == d.get("primaryPoolIndex", 0)), pools[0] if pools else {})
        pool_url = d.get("stratumURL") or next((v for k, v in (prim or {}).items() if "url" in k.lower()), "")
        pool_user = d.get("stratumUser") or next((v for k, v in (prim or {}).items() if "user" in k.lower()), "")
        pool_port = d.get("stratumPort") or next((v for k, v in (prim or {}).items() if "port" in k.lower()), None)
        if m["id"] not in self.asic:
            self.c.hass.async_create_task(self._asic_holen(session, m))
        bf = int(_f(d.get("blockFound"), 0))
        if bf > self.block_zahl.get(m["id"], bf if m["id"] not in self.block_zahl else 0):
            self.bloecke.append({"wann": time.time(), "miner": m["name"], "diff": best})
            self.c.notifier._send("km_block", "🎉 BLOCK GEFUNDEN!", f"{m['name']} meldet einen gefundenen Block! Sofort im Wallet prüfen.", [], force=True)
        if self.block_zahl.get(m["id"]) != bf:
            self.block_zahl[m["id"]] = bf
            self.c.save()
        freq = _f(d.get("frequency"), 0) or None
        self.api[m["id"]] = {
            "ok": True,
            "at": time.time(),
            "power": _f(d.get("power"), 0) or None,
            "hash_gh": _f(d.get("hashRate"), 0),
            "temp": _f(d.get("temp"), 0) or None,
            "vr_temp": _f(d.get("vrTemp"), 0) or None,
            "best": best,
            "best_session": diff_zahl(d.get("bestSessionDiff")),
            "shares": int(_f(d.get("sharesAccepted"), 0)),
            "abgelehnt": int(_f(d.get("sharesRejected"), 0)),
            "uptime_s": int(_f(d.get("uptimeSeconds"), 0)),
            "modell": str(d.get("ASICModel") or d.get("deviceModel") or "")[:24],
            "host": str(d.get("hostname") or "")[:40],
            "pool": str(pool_url or "")[:60],
            "pool_user": str(pool_user or "")[:120],
            "pool_port": int(_f(pool_port, 0)) or None,
            "pause_ok": "miningPaused" in d,
            "paused": bool(d.get("miningPaused")),
            "freq": freq,
            "volt": _f(d.get("coreVoltage"), 0) or None,
            "volt_ist": _f(d.get("coreVoltageActual"), 0) or None,
            "netz_diff": _f(d.get("networkDifficulty"), 0) or None,
            "version": str(d.get("version") or "")[:20],
            "fehler": None,
        }
        if best is not None and best > self.best.get(m["id"], 0):
            self.best[m["id"]] = best
            self.c.save()
            if self.difficulty and best >= self.difficulty and "blockFound" not in d:
                self.bloecke.append({"wann": time.time(), "miner": m["name"], "diff": best})
                self.c.notifier._send("km_block", "🎉 BLOCK GEFUNDEN?!", f"{m['name']} meldet eine Difficulty von {best:.3g} – höher als die Netzwerk-Difficulty. Sofort im Pool/Wallet prüfen!", [], force=True)
        lo = (self.asic.get(m["id"]) or {}).get("f_min")
        if freq and m["id"] not in self.f_voll and (not lo or freq > lo + 1):
            self.f_voll[m["id"]] = freq
            self.c.save()

    async def abrufen(self, liste: list[dict[str, Any]]) -> None:
        mit_ip = [m for m in liste if m.get("ip") and self.stecker_an(m) is not False]
        if not mit_ip or self._laeuft_abruf:
            return
        from homeassistant.helpers.aiohttp_client import async_get_clientsession

        self._laeuft_abruf = True
        try:
            session = async_get_clientsession(self.c.hass)
            await asyncio.gather(*(self._abrufen_eins(session, m) for m in mit_ip))
        finally:
            self._laeuft_abruf = False

    async def _asic_holen(self, session: Any, m: dict[str, Any]) -> None:
        self.asic[m["id"]] = {}
        try:
            async with asyncio.timeout(5):
                async with session.get(f"http://{m['ip']}/api/system/asic") as r:
                    d = await r.json(content_type=None) if r.status == 200 else {}
        except Exception:  # noqa: BLE001 – ältere Firmware ohne /asic
            d = {}
        opts = [float(x) for x in (d.get("frequencyOptions") or []) if isinstance(x, (int, float)) and x > 0]
        vopts = [float(x) for x in (d.get("voltageOptions") or []) if isinstance(x, (int, float)) and x > 0]
        self.asic[m["id"]] = {
            "f_min": min(opts) if opts else None, "f_default": _f(d.get("defaultFrequency"), 0) or None, "opts": sorted(opts),
            "v_opts": sorted(vopts), "v_default": _f(d.get("defaultVoltage"), 0) or None,
            "kerne": int(_f(d.get("smallCoreCount"), 0)) * max(1, int(_f(d.get("asicCount"), 1))) or None,
        }

    async def _api(self, m: dict[str, Any], methode: str, pfad: str, json: Any = None) -> bool:
        from homeassistant.helpers.aiohttp_client import async_get_clientsession

        try:
            async with asyncio.timeout(6):
                async with async_get_clientsession(self.c.hass).request(methode, f"http://{m['ip']}{pfad}", json=json) as r:
                    return r.status < 300
        except Exception:  # noqa: BLE001
            _LOGGER.debug("Kleine Miner: %s %s für %s fehlgeschlagen", methode, pfad, m.get("name"), exc_info=True)
            return False

    def stufe(self, m: dict[str, Any]) -> str:
        """Aktuelle Stufe: voll, drossel oder aus."""
        if not self.laeuft(m):
            return "aus"
        a = self.api.get(m["id"]) or {}
        lo = (self.asic.get(m["id"]) or {}).get("f_min")
        if lo and a.get("freq") and a["freq"] <= lo + 1 and self.f_voll.get(m["id"], 0) > lo + 1:
            return "drossel"
        return "voll"

    def watt_drossel(self, m: dict[str, Any]) -> float | None:
        """Leistung in der Drossel-Stufe (Takt ~ Leistung), None = nicht drosselbar."""
        lo = (self.asic.get(m["id"]) or {}).get("f_min")
        voll = self.f_voll.get(m["id"])
        if not m.get("ip") or not lo or not voll or voll <= lo + 1:
            return None
        return max(1.0, m["watt"] * lo / voll * 0.9)

    async def takt_setzen(self, m: dict[str, Any], stufe: str) -> bool:
        f = (self.asic.get(m["id"]) or {}).get("f_min") if stufe == "drossel" else self.f_voll.get(m["id"])
        if not f:
            return False
        ok = await self._api(m, "PATCH", "/api/system", {"frequency": int(f)})
        if ok:
            await self._api(m, "POST", "/api/system/restart")
            a = self.api.setdefault(m["id"], {})
            a["freq"] = f
            z = self.z.setdefault(m["id"], {})
            z["takt_at"] = time.monotonic()
        return ok

    # ------------------------------------------------------------ Profile (Eco / Standard / Turbo / Getunt)
    async def _takt_spannung(self, m: dict[str, Any], f: float, v: float | None) -> bool:
        daten: dict[str, Any] = {"frequency": int(round(f))}
        if v:
            daten["coreVoltage"] = int(round(v))
        ok = await self._api(m, "PATCH", "/api/system", daten)
        if ok:
            await self._api(m, "POST", "/api/system/restart")
            a = self.api.setdefault(m["id"], {})
            a["freq"] = f
            if v:
                a["volt"] = v
            self.z.setdefault(m["id"], {})["takt_at"] = time.monotonic()
        return ok

    async def profil_setzen(self, kid: str, profil: str) -> str | None:
        """Profil anwenden. Gibt einen Fehlertext zurück oder None."""
        m = next((x for x in self.cfg()["liste"] if x["id"] == kid), None)
        if not m or not m.get("ip"):
            return "Profile gehen nur mit IP-Adresse (AxeOS)."
        if profil not in PROFILE:
            return "Unbekanntes Profil"
        if (self.tune.get(kid) or {}).get("status") == "laeuft":
            return "Auto-Tune läuft – erst abbrechen."
        if profil == "getunt" and not self.getunt.get(kid):
            return "Noch kein Auto-Tune-Ergebnis."
        asic = self.asic.get(kid) or {}
        if not asic:
            from homeassistant.helpers.aiohttp_client import async_get_clientsession

            await self._asic_holen(async_get_clientsession(self.c.hass), m)
            asic = self.asic.get(kid) or {}
        werte = profil_werte(asic, profil, self.getunt.get(kid))
        if not werte:
            return "Der Miner meldet keine Takt-Optionen (AxeOS zu alt?)."
        f, v = werte
        if not await self._takt_spannung(m, f, v):
            return "Miner nicht erreichbar"
        self.profil[kid] = profil
        self.f_voll[kid] = f  # „voll“ = Takt des gewählten Profils (Drosselung geht davon aus)
        self.c.save()
        return None

    # ------------------------------------------------------------ Auto-Tune
    def tune_starten(self, kid: str, ziel: str) -> str | None:
        m = next((x for x in self.cfg()["liste"] if x["id"] == kid), None)
        if not m or not m.get("ip"):
            return "Auto-Tune geht nur mit IP-Adresse (AxeOS)."
        if any(t.get("status") == "laeuft" for t in self.tune.values()):
            return "Es läuft schon ein Auto-Tune – immer nur ein Miner gleichzeitig."
        asic = self.asic.get(kid) or {}
        freqs, volts = tune_kandidaten(asic)
        if not freqs:
            return "Der Miner meldet keine Takt-Optionen – Auto-Tune nicht möglich (AxeOS aktualisieren)."
        self.tune[kid] = {
            "status": "laeuft", "ziel": "hashrate" if ziel == "hashrate" else "effizienz", "start": time.time(),
            "freqs": freqs, "volts": volts, "fi": 0, "vi": 0, "phase": "setzen", "t": 0.0,
            "proben": [], "ergebnisse": [], "verlauf": [], "grund": "", "profil_vorher": self.profil.get(kid, "standard"),
            "schritte_max": len(freqs) * max(1, min(3, len(volts))),
        }
        self.c.save()
        return None

    async def tune_abbrechen(self, kid: str, grund: str = "abgebrochen") -> None:
        t = self.tune.get(kid)
        if not t or t.get("status") != "laeuft":
            return
        t["status"], t["grund"] = "abgebrochen", grund
        await self.profil_setzen(kid, t.get("profil_vorher") if t.get("profil_vorher") in ("standard", "eco", "getunt") else "standard")
        self.c.save()

    def _tune_bewerten(self, t: dict[str, Any], kid: str, f: float) -> dict[str, Any]:
        pr = t["proben"]
        n = len(pr)
        gh = sum(p["gh"] for p in pr) / n
        w = sum(p["w"] for p in pr) / n if all(p["w"] for p in pr) else None
        temp = max(p["temp"] or 0 for p in pr)
        vr = max(p["vr"] or 0 for p in pr)
        sh = max(1, pr[-1]["shares"] - pr[0]["shares"] + pr[-1]["rej"] - pr[0]["rej"])
        rej = (pr[-1]["rej"] - pr[0]["rej"]) / sh * 100
        kerne = (self.asic.get(kid) or {}).get("kerne")
        if kerne:
            soll = f * kerne / 1000
        else:
            basis = next((e for e in t["ergebnisse"] if e.get("stabil")), None)
            soll = basis["gh"] / basis["f"] * f if basis else gh
        quote = gh / soll * 100 if soll else 100
        stabil = quote >= _f(self.c.cfg("km_tune_min_pct"), 94) and rej <= 3.0
        return {"gh": round(gh, 1), "w": round(w, 2) if w else None, "jth": round(w / (gh / 1000), 2) if w and gh else None,
                "temp": round(temp, 1), "vr": round(vr, 1), "rej": round(rej, 2), "quote": round(quote, 1), "stabil": stabil}

    async def _tune_tick(self, m: dict[str, Any]) -> None:
        kid = m["id"]
        t = self.tune.get(kid)
        if not t or t.get("status") != "laeuft":
            return
        jetzt = time.monotonic()
        freqs, volts = t["freqs"], t["volts"]
        if t["fi"] >= len(freqs):
            await self._tune_fertig(m, t)
            return
        f = freqs[t["fi"]]
        v = volts[min(t["vi"], len(volts) - 1)]
        a = self.api.get(kid) or {}
        tmax = _f(self.c.cfg("km_tune_temp"), 65)
        vrmax = _f(self.c.cfg("km_tune_vr"), 80)
        if t["phase"] == "setzen":
            if not await self._takt_spannung(m, f, v):
                await self.tune_abbrechen(kid, "Miner nicht erreichbar")
                return
            t.update(phase="startet", t=jetzt, proben=[], grund=f"{f:.0f} MHz" + (f" / {v:.0f} mV" if v else ""))
            return
        if t["phase"] == "startet":
            if jetzt - t["t"] >= TUNE_BOOT_S and a.get("ok"):
                t.update(phase="misst", t=jetzt, proben=[])
            elif jetzt - t["t"] >= TUNE_BOOT_S + 240:
                await self._tune_schritt(m, t, f, v, {"stabil": False, "grund": "startet nicht mehr"})
            return
        # misst
        if not a.get("ok"):
            if jetzt - float(a.get("at") or 0) > 240:
                await self._tune_schritt(m, t, f, v, {"stabil": False, "grund": "abgestürzt"})
            return
        if (a.get("temp") or 0) >= tmax or (a.get("vr_temp") or 0) >= vrmax:
            await self._tune_schritt(m, t, f, v, {"stabil": False, "zu_heiss": True, "grund": f"zu heiß ({a.get('temp') or 0:.0f} °C / VR {a.get('vr_temp') or 0:.0f} °C)"})
            return
        if not t["proben"] or a.get("at") != t["proben"][-1].get("at"):
            t["proben"].append({"at": a.get("at"), "gh": a.get("hash_gh") or 0.0, "w": a.get("power"), "temp": a.get("temp"), "vr": a.get("vr_temp"), "shares": a.get("shares") or 0, "rej": a.get("abgelehnt") or 0})
        if jetzt - t["t"] >= _f(self.c.cfg("km_tune_min"), 10) * 60 and len(t["proben"]) >= 5:
            await self._tune_schritt(m, t, f, v, self._tune_bewerten(t, kid, f))

    async def _tune_schritt(self, m: dict[str, Any], t: dict[str, Any], f: float, v: float | None, erg: dict[str, Any]) -> None:
        erg = {"f": f, "v": v, **erg}
        t["ergebnisse"].append(erg)
        t["verlauf"].append(erg)
        if erg.get("zu_heiss"):
            await self._tune_fertig(m, t)  # höherer Takt würde nur heißer
            return
        if erg.get("stabil"):
            t["fi"] += 1  # nächster Takt, Spannung bleibt mindestens auf der stabilen Stufe
        else:
            t["vi"] += 1
            if t["vi"] >= len(t["volts"]) or t["volts"] == [None]:
                await self._tune_fertig(m, t)  # dieser Takt läuft mit keiner Spannung stabil
                return
        t["phase"] = "setzen"
        self.c.save()

    async def _tune_fertig(self, m: dict[str, Any], t: dict[str, Any]) -> None:
        kid = m["id"]
        ok = [e for e in t["ergebnisse"] if e.get("stabil") and e.get("gh")]
        if not ok:
            t["status"], t["grund"] = "abgebrochen", "keine stabile Einstellung gefunden"
            await self.profil_setzen(kid, "standard")
            self.c.save()
            return
        if t["ziel"] == "hashrate":
            best = max(ok, key=lambda e: e["gh"])
        else:
            best = min(ok, key=lambda e: e["jth"] if e.get("jth") else 1e9)
        self.getunt[kid] = {"f": best["f"], "v": best["v"], "gh": best["gh"], "w": best.get("w"), "jth": best.get("jth"), "ziel": t["ziel"], "datum": time.strftime("%Y-%m-%d")}
        t["status"], t["best"], t["grund"] = "fertig", best, ""
        await self.profil_setzen(kid, "getunt")
        self.c.notifier._send(
            "km_tune", f"🎯 Auto-Tune fertig: {m['name']}",
            f"{best['f']:.0f} MHz" + (f" / {best['v']:.0f} mV" if best.get("v") else "") + f" → {best['gh']:.0f} GH/s" + (f", {best['w']:.1f} W, {best['jth']:.1f} J/TH" if best.get("jth") else "") + ". Profil „Getunt“ ist aktiv.",
            [], force=True,
        )
        self.c.save()

    def tune_anzeige(self, kid: str) -> dict[str, Any] | None:
        t = self.tune.get(kid)
        if not t:
            return None
        n = len(t.get("ergebnisse") or [])
        rest_s = None
        if t.get("status") == "laeuft":
            pro = TUNE_BOOT_S + _f(self.c.cfg("km_tune_min"), 10) * 60
            rest_s = max(0, (t.get("schritte_max", n + 1) - n)) * pro
        return {"status": t.get("status"), "ziel": t.get("ziel"), "phase": t.get("phase"), "grund": t.get("grund"), "schritt": n + (1 if t.get("status") == "laeuft" else 0),
                "schritte_max": t.get("schritte_max"), "ergebnisse": (t.get("ergebnisse") or [])[-20:], "best": t.get("best"), "rest_min": round(rest_s / 60) if rest_s is not None else None}

    async def pool_setzen(self, m: dict[str, Any], host: str, port: int, user: str, passwort: str = "x") -> str | None:
        """Solo-Pool und Adresse in AxeOS eintragen (alte flache Felder oder neue Pool-Liste) und neu starten."""
        if not m.get("ip"):
            return "keine IP-Adresse"
        if getattr(self.c, "waechter", None):
            self.c.waechter.pool_wurde_gesetzt(m["id"])
        from homeassistant.helpers.aiohttp_client import async_get_clientsession

        try:
            async with asyncio.timeout(6):
                async with async_get_clientsession(self.c.hass).get(f"http://{m['ip']}/api/system/info") as r:
                    d = await r.json(content_type=None)
        except Exception as err:  # noqa: BLE001
            return f"nicht erreichbar ({err or 'Zeitüberschreitung'})"
        if not isinstance(d, dict):
            return "unerwartete Antwort"
        if "stratumURL" in d:
            body: dict[str, Any] = {"stratumURL": host, "stratumPort": port, "stratumUser": user, "stratumPassword": passwort}
        elif isinstance(d.get("pools"), list) and d["pools"]:
            pools = [dict(p) for p in d["pools"] if isinstance(p, dict)]
            idx = d.get("primaryPoolIndex", 0)
            p = next((x for x in pools if x.get("id") == idx), pools[0])
            treffer = 0
            for k in list(p):
                kl = k.lower()
                if "url" in kl:
                    p[k], treffer = host, treffer + 1
                elif "port" in kl:
                    p[k], treffer = port, treffer + 1
                elif "user" in kl:
                    p[k], treffer = user, treffer + 1
                elif "pass" in kl:
                    p[k] = passwort
            if treffer < 3:
                return "Pool-Felder der Firmware nicht erkannt – bitte in AxeOS eintragen"
            body = {"pools": pools}
        else:
            return "Pool-Einstellungen nicht gefunden – bitte in AxeOS eintragen"
        if not await self._api(m, "PATCH", "/api/system", body):
            return "Speichern abgelehnt"
        await self._api(m, "POST", "/api/system/restart")
        return None

    def pool_passt(self, m: dict[str, Any]) -> bool | None:
        """Läuft der Miner auf dem eingestellten Solo-Pool mit der eigenen Adresse? None = unbekannt."""
        a = self.api.get(m["id"]) or {}
        ziel = pool_zerlegen(str(self.c.cfg("solo_pool") or ""))
        adr = str(self.c.cfg("solo_adresse") or "").strip()
        if not a.get("ok") or not ziel or not adr or not a.get("pool"):
            return None
        host = str(a["pool"]).lower().split("://")[-1].split(":")[0]
        return host == ziel[0].lower() and str(a.get("pool_user") or "").startswith(adr)

    async def suchen(self, subnetz: str) -> list[dict[str, Any]]:
        """Bitaxe & Co. (AxeOS) im Heimnetz finden: /api/system/info mit ASICModel."""
        import ipaddress

        from homeassistant.helpers.aiohttp_client import async_get_clientsession

        netz = ipaddress.ip_network(subnetz, strict=False)
        if netz.num_addresses > 1024:
            raise ValueError("Netz zu groß – höchstens /22")
        session = async_get_clientsession(self.c.hass)
        sem = asyncio.Semaphore(48)
        bekannt = {m.get("ip") for m in self.cfg()["liste"]}
        gefunden: list[dict[str, Any]] = []

        async def probe(ip: str) -> None:
            async with sem:
                try:
                    async with asyncio.timeout(2):
                        async with session.get(f"http://{ip}/api/system/info") as r:
                            if r.status != 200:
                                return
                            d = await r.json(content_type=None)
                except Exception:  # noqa: BLE001
                    return
            if isinstance(d, dict) and ("ASICModel" in d or "hashRate" in d and "bestDiff" in d):
                gefunden.append({
                    "ip": ip, "host": str(d.get("hostname") or "")[:40], "modell": str(d.get("ASICModel") or d.get("deviceModel") or "")[:24],
                    "board": str(d.get("boardVersion") or "")[:12], "gh": round(_f(d.get("hashRate"), 0), 1), "w": round(_f(d.get("power"), 0), 1),
                    "bekannt": ip in bekannt,
                })

        await asyncio.gather(*(probe(str(h)) for h in netz.hosts()))
        return sorted(gefunden, key=lambda x: tuple(int(p) for p in x["ip"].split(".")))

    def statistik_zaehlen(self, liste: list[dict[str, Any]]) -> None:
        """Energie, Laufzeit und Shares je Miner und Monat aufsummieren (für die Statistik)."""
        from homeassistant.util import dt as dt_util

        jetzt = time.time()
        dt = jetzt - self._stat_t if self._stat_t else 0.0
        self._stat_t = jetzt
        if dt <= 0 or dt > 300:
            return
        monat = dt_util.now().strftime("%Y-%m")
        pv = self.c.f("pv")
        preis = self.c.aktueller_preis()
        for m in liste:
            if not self.laeuft(m):
                continue
            w = self.ist(m)
            kwh = w * dt / 3.6e6
            st = self.stats.setdefault(m["id"], {}).setdefault(monat, {"kwh": 0.0, "pv_kwh": 0.0, "h": 0.0, "eur": 0.0, "shares": 0.0})
            st["kwh"] = st.get("kwh", 0.0) + kwh
            st["h"] = st.get("h", 0.0) + dt / 3600
            aus_pv = m["modus"] == "sonne" or (pv is not None and pv > 0)
            if aus_pv:
                st["pv_kwh"] = st.get("pv_kwh", 0.0) + kwh
            else:
                st["eur"] = st.get("eur", 0.0) + kwh * preis
            a = self.api.get(m["id"]) or {}
            z = self.z.setdefault(m["id"], {})
            sh = a.get("shares")
            if a.get("ok") and sh is not None:
                if z.get("shares_alt") is not None and sh >= z["shares_alt"]:
                    st["shares"] = st.get("shares", 0.0) + (sh - z["shares_alt"])
                z["shares_alt"] = sh
        # nur die letzten 13 Monate behalten
        for kid in list(self.stats):
            for mo in sorted(self.stats[kid])[:-13]:
                self.stats[kid].pop(mo, None)

    async def difficulty_holen(self) -> None:
        from homeassistant.helpers.aiohttp_client import async_get_clientsession

        try:
            async with asyncio.timeout(10):
                async with async_get_clientsession(self.c.hass).get("https://mempool.space/api/v1/mining/hashrate/3d") as r:
                    d = await r.json(content_type=None)
            diff = _f((d or {}).get("currentDifficulty"), 0)
            if diff > 0:
                self.difficulty = diff
        except Exception:  # noqa: BLE001 – Anzeige, nicht wichtig
            _LOGGER.debug("Kleine Miner: Netzwerk-Difficulty nicht abrufbar", exc_info=True)

    async def neustart(self, kid: str) -> str | None:
        m = next((x for x in self.cfg()["liste"] if x["id"] == kid), None)
        if not m:
            return "Miner nicht gefunden."
        if m.get("ip"):
            from homeassistant.helpers.aiohttp_client import async_get_clientsession

            try:
                async with asyncio.timeout(6):
                    async with async_get_clientsession(self.c.hass).post(f"http://{m['ip']}/api/system/restart") as r:
                        if r.status < 300:
                            return None
            except Exception:  # noqa: BLE001
                pass
        if m.get("schalter"):
            await self._schalten(m, False)
            await asyncio.sleep(8)
            await self._schalten(m, True)
            return None
        return "Neustart geht nur mit IP-Adresse (AxeOS) oder Schalter."

    # ------------------------------------------------------------ Regeln
    def _budget(self, sonne: list[dict[str, Any]]) -> float | None:
        c = self.c
        if c.cfg("em_aktiv") and "kleinminer" in c.em.zuteilung:
            self.quelle = "Energiemanager"
            return c.em.zuteilung.get("kleinminer", 0.0)
        pv = c.f("pv")
        if pv is None:
            self.quelle = "kein PV-Sensor"
            return None
        if getattr(c, "ex2", None) and c.ex2.neg:
            self.quelle = "negativer Strompreis"
            pv += c.ex2.neg_bonus()
        eigene = sum(self.ist(m) for m in sonne)
        if int(_f(c.cfg("km_rang"), 0)) == 1:
            self.quelle = "vor dem großen Miner"
            return pv + eigene + max(0.0, c.total_power() or 0.0)
        self.quelle = "nach dem großen Miner"
        if c.running():
            ziel = float(c.ziel or 0)
            grenze = min(c.nv("max_watt"), c.profil_max() or c.nv("max_watt"))
            if ziel < grenze - 100:
                return eigene if pv > 0 else eigene + pv  # großer Miner nimmt noch auf – nichts Neues dazu
            return pv + eigene - 100
        return pv + eigene

    def em_wunsch(self) -> tuple[float, float, float, bool]:
        """Für den Energiemanager: (min, max, ist, läuft) der kleinen Miner im Modus „sonne“."""
        sonne = [m for m in self.cfg()["liste"] if m["modus"] == "sonne" and self.steuerbar(m)]
        if not sonne:
            return 0.0, 0.0, 0.0, False
        ist = sum(self.ist(m) for m in sonne)
        lo = min((self.watt_drossel(m) if self.c.cfg("km_drosseln") else None) or m["watt"] for m in sonne)
        return lo, sum(m["watt"] for m in sonne), ist, ist > 5

    async def _schalten(self, m: dict[str, Any], an: bool) -> None:
        eid = m.get("schalter")
        if not eid:
            if self.pause_ok(m) and await self._api(m, "POST", "/api/system/resume" if an else "/api/system/pause"):
                self.api.setdefault(m["id"], {})["paused"] = not an
            return
        dom = eid.split(".", 1)[0]
        if dom not in ("switch", "input_boolean", "light"):
            return
        await self.c.call(dom, "turn_on" if an else "turn_off", eid)

    async def tick(self) -> None:
        liste = self.cfg()["liste"]
        if not liste:
            return
        jetzt = time.monotonic()
        if jetzt - self._abruf >= ABRUF_S:
            self._abruf = jetzt
            self.c.hass.async_create_task(self.abrufen(liste))
        if jetzt - self._diff_at >= DIFF_S:
            self._diff_at = jetzt
            self.c.hass.async_create_task(self.difficulty_holen())
        self.statistik_zaehlen(liste)
        for m in liste:
            if (self.tune.get(m["id"]) or {}).get("status") == "laeuft":
                try:
                    await self._tune_tick(m)
                except Exception:  # noqa: BLE001
                    _LOGGER.warning("Auto-Tune %s fehlgeschlagen", m.get("name"), exc_info=True)
                    await self.tune_abbrechen(m["id"], "interner Fehler")
        if jetzt - self._last < TAKT_S:
            return
        self._last = jetzt
        await self.regeln(liste, jetzt)

    async def regeln(self, liste: list[dict[str, Any]], jetzt: float) -> None:
        cfg = self.c.cfg
        start_s = _f(cfg("km_start_s"), 120)
        stopp_s = _f(cfg("km_stopp_s"), 300)
        max_temp = _f(cfg("km_max_temp"), 75)
        reserve = _f(cfg("km_reserve_w"), 30)
        drosseln = bool(cfg("km_drosseln"))
        sonne = [m for m in liste if m["modus"] == "sonne" and self.steuerbar(m)]
        self.budget = self._budget(sonne)
        wunsch = stufen_zuteilen(
            self.budget or 0.0,
            [(m["id"], m["watt"], self.stufe(m), self.watt_drossel(m) if drosseln else None) for m in sonne],
            reserve,
            min(reserve, 20.0),
        )
        gestartet = 0
        for m in liste:
            z = self.z.setdefault(m["id"], {})
            an = self.schalter_an(m)
            a = self.api.get(m["id"]) or {}
            temp = float(a.get("temp") or 0)
            vr = float(a.get("vr_temp") or 0)
            if a.get("ok") and (temp >= max_temp or vr >= max_temp + 15) and self.steuerbar(m):
                z["heiss_bis"] = jetzt + 600
            heiss = jetzt < float(z.get("heiss_bis") or 0)
            if (self.tune.get(m["id"]) or {}).get("status") == "laeuft":
                z["grund"] = "🎯 Auto-Tune läuft"
                if an is False:
                    await self._schalten(m, True)
                continue
            if self.profil.get(m["id"]) == "turbo" and a.get("ok") and (temp >= _f(cfg("km_tune_temp"), 65) or vr >= _f(cfg("km_tune_vr"), 80)):
                if await self.profil_setzen(m["id"], "standard") is None:
                    self.c.notifier._send("km_turbo", f"🚀 {m['name']}: Turbo zu heiß", f"{temp:.0f} °C / VR {vr:.0f} °C – zurück auf Standard.", [], force=True)
            if m["modus"] == "frei" or not self.steuerbar(m):
                z["grund"] = "nicht gesteuert" if m["modus"] == "frei" else "nur Anzeige"
                continue
            ziel_stufe = "voll"
            if heiss:
                soll, z["grund"] = False, f"zu heiß ({temp:.0f} °C) – Pause"
            elif m["modus"] == "aus":
                soll, z["grund"] = False, "aus"
            elif m["modus"] == "immer":
                soll, z["grund"] = True, "läuft immer"
            else:
                w = wunsch.get(m["id"], "aus") if self.budget is not None else "aus"
                soll = w != "aus"
                ziel_stufe = w if soll else "voll"
                if soll:
                    z.pop("zuwenig_seit", None)
                    z.setdefault("genug_seit", jetzt)
                else:
                    z.pop("genug_seit", None)
                    z.setdefault("zuwenig_seit", jetzt)
                if soll and an is False and jetzt - z["genug_seit"] < start_s:
                    z["grund"] = f"Überschuss reicht – Start in {start_s - (jetzt - z['genug_seit']):.0f} s"
                    continue
                if not soll and an and jetzt - z["zuwenig_seit"] < stopp_s:
                    z["grund"] = f"zu wenig Überschuss – Stopp in {stopp_s - (jetzt - z['zuwenig_seit']):.0f} s"
                    continue
                z["grund"] = ("Überschuss – gedrosselt" if ziel_stufe == "drossel" else "Überschuss") if soll else ("wartet auf Überschuss" if self.budget is not None else "kein PV-Sensor")
            # Takt: gedrosselt nur im Modus Sonne, sonst wieder voll (höchstens alle 15 min umstellen)
            if an and a.get("ok") and m.get("ip"):
                jetzt_stufe = self.stufe(m)
                if not drosseln:
                    ziel_stufe = "voll"
                if soll and jetzt_stufe != ziel_stufe and jetzt - float(z.get("takt_at") or -1e9) >= 900:
                    if await self.takt_setzen(m, ziel_stufe):
                        z["grund"] += " – Takt wird umgestellt"
            if an is None:
                continue
            if soll and not an:
                if gestartet >= 3:  # nicht alle auf einmal
                    continue
                gestartet += 1
                await self._schalten(m, True)
                z["an_seit"] = jetzt
            elif not soll and an:
                await self._schalten(m, False)

    # ------------------------------------------------------------ Anzeige
    def anzeige(self) -> dict[str, Any]:
        liste = self.cfg()["liste"]
        if not liste:
            return {"anzahl": 0}
        out = []
        summe_w = summe_gh = 0.0
        for m in liste:
            a = self.api.get(m["id"]) or {}
            w = self.ist(m)
            gh = self.hash_gh(m)
            summe_w += w
            summe_gh += gh
            out.append({
                "id": m["id"], "name": m["name"], "modus": m["modus"], "an": self.schalter_an(m), "laeuft": self.laeuft(m),
                "w": round(w, 1), "gh": round(gh, 1), "temp": a.get("temp"), "best": self.best.get(m["id"]) or a.get("best"),
                "best_session": a.get("best_session"), "shares": a.get("shares"), "uptime_s": a.get("uptime_s"),
                "modell": a.get("modell"), "api": bool(m.get("ip")), "api_ok": a.get("ok"), "fehler": a.get("fehler"),
                "schalter": bool(m.get("schalter")), "steuerbar": self.steuerbar(m), "grund": (self.z.get(m["id"]) or {}).get("grund", ""),
                "stufe": self.stufe(m), "drosselbar": self.watt_drossel(m) is not None, "pool_ok": self.pool_passt(m),
                "pool": a.get("pool"), "bloecke": self.block_zahl.get(m["id"], 0),
                "profil": self.profil.get(m["id"], "standard"), "freq": a.get("freq"), "volt": a.get("volt"),
                "vr_temp": a.get("vr_temp"), "profile_ok": bool(m.get("ip")) and bool((self.asic.get(m["id"]) or {}).get("f_default") or (self.asic.get(m["id"]) or {}).get("opts")),
                "getunt": self.getunt.get(m["id"]), "tune": self.tune_anzeige(m["id"]),
                "jth": round(w / (gh / 1000), 1) if w and gh else None,
            })
        chance = chance_tag(summe_gh, self.difficulty)
        return {
            "anzahl": len(liste),
            "laufen": sum(1 for x in out if x["laeuft"]),
            "w": round(summe_w),
            "gh": round(summe_gh, 1),
            "budget": round(self.budget) if self.budget is not None else None,
            "quelle": self.quelle,
            "difficulty": self.difficulty,
            "chance_tag": chance,
            "jahre": (1 / (chance * 365)) if chance else None,
            "best": max([x["best"] or 0 for x in out] or [0]) or None,
            "bloecke": self.bloecke[-5:],
            "liste": out,
            "stats": self.statistik(liste),
        }

    def statistik(self, liste: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Je Miner: dieser Monat und letzte 12 Monate (kWh, davon PV, Kosten, Laufzeit, Shares) + beste Difficulty."""
        from homeassistant.util import dt as dt_util

        monat = dt_util.now().strftime("%Y-%m")
        out = []
        for m in liste:
            st = self.stats.get(m["id"], {})
            mo = st.get(monat, {})
            jahr = {k: sum(float(v.get(k, 0)) for v in st.values()) for k in ("kwh", "pv_kwh", "eur", "h", "shares")}
            out.append({
                "id": m["id"], "name": m["name"], "best": self.best.get(m["id"]), "bloecke": self.block_zahl.get(m["id"], 0),
                "monat": {k: round(float(mo.get(k, 0)), 4) for k in ("kwh", "pv_kwh", "eur", "h", "shares")},
                "jahr": {k: round(v, 4) for k, v in jahr.items()},
            })
        return out
