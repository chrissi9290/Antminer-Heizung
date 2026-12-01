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

    # ------------------------------------------------------------ Speicher
    def laden(self, daten: dict[str, Any] | None) -> None:
        d = daten or {}
        self.best = {str(k): float(v) for k, v in (d.get("best") or {}).items() if isinstance(v, (int, float))}
        self.bloecke = list(d.get("bloecke") or [])[-10:]
        if isinstance(d.get("difficulty"), (int, float)):
            self.difficulty = float(d["difficulty"])

    def daten(self) -> dict[str, Any]:
        return {"best": self.best, "bloecke": self.bloecke[-10:], "difficulty": self.difficulty}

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

    def schalter_an(self, m: dict[str, Any]) -> bool | None:
        if not m.get("schalter"):
            return None
        st = self.c.hass.states.get(m["schalter"])
        if not st or st.state in ("unavailable", "unknown"):
            return None
        return st.state == "on"

    def laeuft(self, m: dict[str, Any]) -> bool:
        an = self.schalter_an(m)
        if an is not None:
            return an
        a = self.api.get(m["id"]) or {}
        return bool(a.get("ok"))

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
            "pool": str(d.get("stratumURL") or "")[:60],
            "version": str(d.get("version") or "")[:20],
            "fehler": None,
        }
        if best is not None and best > self.best.get(m["id"], 0):
            self.best[m["id"]] = best
            self.c.save()
            if self.difficulty and best >= self.difficulty:
                self.bloecke.append({"wann": time.time(), "miner": m["name"], "diff": best})
                self.c.notifier._send("km_block", "🎉 BLOCK GEFUNDEN?!", f"{m['name']} meldet eine Difficulty von {best:.3g} – höher als die Netzwerk-Difficulty. Sofort im Pool/Wallet prüfen!", [], force=True)

    async def abrufen(self, liste: list[dict[str, Any]]) -> None:
        mit_ip = [m for m in liste if m.get("ip") and self.schalter_an(m) is not False]
        if not mit_ip or self._laeuft_abruf:
            return
        from homeassistant.helpers.aiohttp_client import async_get_clientsession

        self._laeuft_abruf = True
        try:
            session = async_get_clientsession(self.c.hass)
            await asyncio.gather(*(self._abrufen_eins(session, m) for m in mit_ip))
        finally:
            self._laeuft_abruf = False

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
        sonne = [m for m in self.cfg()["liste"] if m["modus"] == "sonne" and m.get("schalter")]
        if not sonne:
            return 0.0, 0.0, 0.0, False
        ist = sum(self.ist(m) for m in sonne)
        return min(m["watt"] for m in sonne), sum(m["watt"] for m in sonne), ist, ist > 5

    async def _schalten(self, m: dict[str, Any], an: bool) -> None:
        eid = m.get("schalter")
        if not eid:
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
        sonne = [m for m in liste if m["modus"] == "sonne" and m.get("schalter")]
        self.budget = self._budget(sonne)
        wunsch = zuteilen(self.budget or 0.0, [(m["id"], m["watt"], self.laeuft(m)) for m in sonne], reserve, min(reserve, 20.0))
        gestartet = 0
        for m in liste:
            z = self.z.setdefault(m["id"], {})
            an = self.schalter_an(m)
            a = self.api.get(m["id"]) or {}
            temp = float(a.get("temp") or 0)
            vr = float(a.get("vr_temp") or 0)
            if a.get("ok") and (temp >= max_temp or vr >= max_temp + 15) and m.get("schalter"):
                z["heiss_bis"] = jetzt + 600
            heiss = jetzt < float(z.get("heiss_bis") or 0)
            if m["modus"] == "frei" or not m.get("schalter"):
                z["grund"] = "nur Anzeige" if not m.get("schalter") else "nicht gesteuert"
                continue
            if heiss:
                soll, z["grund"] = False, f"zu heiß ({temp:.0f} °C) – Pause"
            elif m["modus"] == "aus":
                soll, z["grund"] = False, "aus"
            elif m["modus"] == "immer":
                soll, z["grund"] = True, "läuft immer"
            else:
                soll = wunsch.get(m["id"], False)
                if self.budget is None:
                    soll = False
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
                z["grund"] = "Überschuss" if soll else ("wartet auf Überschuss" if self.budget is not None else "kein PV-Sensor")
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
                "schalter": bool(m.get("schalter")), "grund": (self.z.get(m["id"]) or {}).get("grund", ""),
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
        }
