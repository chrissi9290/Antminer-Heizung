"""Bitcoin-Ertrag aus der gemessenen Hashrate und Gewinn pro Stunde."""

from __future__ import annotations

import logging
import time
from typing import Any

_LOGGER = logging.getLogger(__name__)

MEMPOOL = "https://mempool.space/api/v1"
REFRESH_S = 1800  # Netzwerkdaten alle 30 min
RETRY_S = 300
BLOCK_REWARD_FALLBACK = 3.125  # BTC je Block ohne Gebühren (seit April 2024)

HASH_UNITS = {"h/s": 1.0, "kh/s": 1e3, "mh/s": 1e6, "gh/s": 1e9, "th/s": 1e12, "ph/s": 1e15, "eh/s": 1e18}


def hashrate_hs(value: float | None, unit: str | None) -> float:
    """Hashrate in H/s; ohne Einheit wird TH/s angenommen (hass-miner)."""
    if value is None or value <= 0:
        return 0.0
    return value * HASH_UNITS.get((unit or "TH/s").strip().lower(), 1e12)


def berechne(
    hs: float,
    miner_w: float,
    pv: float | None,
    netz: dict[str, float] | None,
    strompreis: float,
    pool_gebuehr: float,
    kurs: float | None = None,
) -> dict[str, Any]:
    """Ertrag und Gewinn pro Stunde.

    - ertrag: € pro Stunde aus der Hashrate (abzüglich Pool-Gebühr)
    - gewinn: Ertrag minus Stromkosten nur für den Netzbezug des Miners (PV-Überschuss zählt nicht)
    pv ist der PV-Überschuss in W: positiv = Einspeisung, negativ = Netzbezug.
    """
    eur = kurs if kurs and kurs > 0 else (netz or {}).get("eur")
    diff = (netz or {}).get("diff")
    reward = (netz or {}).get("reward") or BLOCK_REWARD_FALLBACK
    miner_w = max(0.0, miner_w or 0.0)
    netzanteil = miner_w if pv is None else min(miner_w, max(0.0, -pv))
    kosten = netzanteil / 1000 * strompreis
    out: dict[str, Any] = {
        "netzanteil_w": round(netzanteil),
        "pv_anteil_w": round(miner_w - netzanteil),
        "stromkosten_h": round(kosten, 4),
        "btc_kurs": round(eur, 2) if eur else None,
        "difficulty": diff,
        "belohnung_btc": round(reward, 5),
        "hashrate_ths": round(hs / 1e12, 2),
    }
    if not (eur and diff and diff > 0):
        out.update(ertrag=None, gewinn=None, sats_h=None)
        return out
    btc_h = hs * 3600 / (diff * 2**32) * reward * (1 - pool_gebuehr / 100)
    ertrag = btc_h * eur
    out.update(ertrag=round(ertrag, 4), gewinn=round(ertrag - kosten, 4), sats_h=round(btc_h * 1e8, 1))
    return out


class Netzwerk:
    """Holt Kurs, Schwierigkeit und mittlere Blockbelohnung (inkl. Gebühren) von mempool.space."""

    def __init__(self, hass: Any) -> None:
        self.hass = hass
        self.daten: dict[str, float] | None = None
        self._next = 0.0

    async def aktualisieren(self) -> None:
        if time.monotonic() < self._next:
            return
        self._next = time.monotonic() + RETRY_S
        from homeassistant.helpers.aiohttp_client import async_get_clientsession

        session = async_get_clientsession(self.hass)
        try:
            async def get(path: str) -> Any:
                async with session.get(f"{MEMPOOL}/{path}", timeout=20) as resp:
                    resp.raise_for_status()
                    return await resp.json()

            preise = await get("prices")
            hr = await get("mining/hashrate/3d")
            daten = {"eur": float(preise["EUR"]), "diff": float(hr["currentDifficulty"])}
            try:
                rs = await get("mining/reward-stats/144")
                daten["reward"] = int(rs["totalReward"]) / 144 / 1e8
            except Exception:  # noqa: BLE001 – Gebühren sind optional
                daten["reward"] = BLOCK_REWARD_FALLBACK
            try:
                da = await get("difficulty-adjustment")
                daten["anpassung"] = {
                    "aenderung_pct": float(da.get("difficultyChange") or 0),
                    "fortschritt_pct": float(da.get("progressPercent") or 0),
                    "rest_bloecke": int(da.get("remainingBlocks") or 0),
                    "datum_ms": int(da.get("estimatedRetargetDate") or 0),
                }
                async with session.get(MEMPOOL.replace("/v1", "") + "/blocks/tip/height", timeout=20) as resp:
                    resp.raise_for_status()
                    daten["hoehe"] = int((await resp.text()).strip())
            except Exception:  # noqa: BLE001 – Vorschau ist optional
                pass
            if daten["eur"] > 0 and daten["diff"] > 0:
                self.daten = daten
                self._next = time.monotonic() + REFRESH_S
        except Exception as err:  # noqa: BLE001
            _LOGGER.info("Energiezentrale: Bitcoin-Daten nicht erreichbar (%s)", err)


def rentabel(
    netz: dict[str, float] | None,
    kurs: float | None,
    pool_gebuehr: float,
    jth: float,
    waerme_eur_kwh: float,
    waerme_anteil: float,
) -> dict[str, Any]:
    """Ab welchem Strompreis lohnt sich Mining mit Netzstrom?

    - mining_ct: Bitcoin-Ertrag je kWh Strom (bei jth J/TH)
    - waerme_ct: Wert der Wärme je kWh Strom (ersetzt Öl bzw. Holz)
    - grenze_ct: mit Wärmebedarf (Ertrag + Wärme) – solange der Strompreis darunter liegt, ist Netzstrom günstiger als Öl/Holz
    - grenze_kuehler_ct: ohne Wärmebedarf (nur Ertrag)
    """
    eur = kurs if kurs and kurs > 0 else (netz or {}).get("eur")
    diff = (netz or {}).get("diff")
    reward = (netz or {}).get("reward") or BLOCK_REWARD_FALLBACK
    if not (eur and diff and diff > 0 and jth > 0):
        return {}
    ths_je_kw = 1000.0 / jth
    btc_kwh = ths_je_kw * 1e12 * 3600 / (diff * 2**32) * reward * (1 - pool_gebuehr / 100)
    mining = btc_kwh * eur
    waerme = waerme_eur_kwh * waerme_anteil
    hashprice = ths_je_kw and (btc_kwh * eur * 24 / ths_je_kw)  # € je TH/s und Tag
    return {
        "jth": round(jth, 2),
        "mining_ct": round(mining * 100, 2),
        "waerme_ct": round(waerme * 100, 2),
        "grenze_ct": round((mining + waerme) * 100, 2),
        "grenze_kuehler_ct": round(mining * 100, 2),
        "hashprice_eur": round(hashprice, 4),
        "sats_kwh": round(btc_kwh * 1e8, 1),
    }


HALVING_INTERVALL = 210_000


def vorschau(r: dict[str, Any], netz: dict[str, Any] | None, jetzt_ms: float) -> dict[str, Any]:
    """Wie verschieben sich Ertrag und Grenze bei der nächsten Difficulty-Anpassung und beim Halving?"""
    netz = netz or {}
    out: dict[str, Any] = {}
    mining = float(r.get("mining_ct") or 0)
    waerme = float(r.get("waerme_ct") or 0)
    if not mining:
        return out
    a = netz.get("anpassung") or {}
    if a and a.get("datum_ms"):
        aend = float(a.get("aenderung_pct") or 0)
        neu = mining / (1 + aend / 100) if aend > -99 else mining
        out["anpassung"] = {
            "aenderung_pct": round(aend, 2),
            "tage": round(max(0.0, (a["datum_ms"] - jetzt_ms) / 86_400_000), 1),
            "rest_bloecke": a.get("rest_bloecke"),
            "mining_ct": round(neu, 2),
            "grenze_ct": round(neu + waerme, 2),
        }
    h = netz.get("hoehe")
    if isinstance(h, int) and h > 0:
        epoche = h // HALVING_INTERVALL
        naechste = (epoche + 1) * HALVING_INTERVALL
        subsidy = 50 / 2**epoche
        reward = float(netz.get("reward") or subsidy)
        faktor = max(0.0, reward - subsidy / 2) / reward if reward > 0 else 0.5
        neu = mining * faktor
        out["halving"] = {
            "block": naechste,
            "bloecke": naechste - h,
            "tage": round((naechste - h) * 10 / 1440, 0),
            "subsidy_btc": subsidy / 2,
            "mining_ct": round(neu, 2),
            "grenze_ct": round(neu + waerme, 2),
        }
    return out
