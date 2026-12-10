"""Nur beobachten: Die Hauszentrale rechnet und entscheidet wie immer, schaltet aber nichts.

Was sie getan hätte, landet in einer Liste (Panel › Check & Hilfe) – ideal für die ersten Tage.
"""

from __future__ import annotations

import logging
import time
from collections import deque
from typing import Any

_LOGGER = logging.getLogger(__name__)

STATE: dict[str, Any] = {"aktiv": False, "log": deque(maxlen=80), "bilanz": {}}

# Lesende Dienste dürfen immer – sie schalten nichts
LESEN = {("homeassistant", "update_entity"), ("weather", "get_forecasts"), ("calendar", "get_events")}
IMMER = {"notify", "persistent_notification", "tts", "logbook"}


def aktiv() -> bool:
    return bool(STATE["aktiv"]) and not STATE.get("sicherheit")


def merken(text: str) -> None:
    log: deque = STATE["log"]
    if log and log[0]["text"] == text:
        log[0]["anzahl"] += 1
        log[0]["zeit"] = time.time()
        return
    log.appendleft({"zeit": time.time(), "text": text[:300], "anzahl": 1})
    tag = time.strftime("%Y-%m-%d")
    b = STATE["bilanz"].setdefault(tag, {"aktionen": 0, "summe": 0.0, "n": 0})
    b["aktionen"] += 1
    _LOGGER.info("Hauszentrale (nur beobachten) würde: %s", text)


def blockiert(domain: str, service: str, daten: dict[str, Any] | None = None, return_response: bool = False) -> bool:
    """True = nicht ausführen (und gemerkt)."""
    if not aktiv() or return_response or domain in IMMER or (domain, service) in LESEN:
        return False
    ziel = (daten or {}).get("entity_id", "")
    rest = {k: v for k, v in (daten or {}).items() if k != "entity_id"}
    merken(f"{domain}.{service} {ziel}" + (f" {rest}" if rest else ""))
    return True


def liste() -> list[dict[str, Any]]:
    return list(STATE["log"])


def plan_merken(tag: str, ersparnis_eur: float | None) -> None:
    """Einmal je Stunde: was der Energieplan gegenüber „nichts tun“ für die nächsten Stunden einspart (Schätzung)."""
    if ersparnis_eur is None:
        return
    b = STATE["bilanz"].setdefault(tag, {"aktionen": 0, "summe": 0.0, "n": 0})
    b["summe"] += float(ersparnis_eur)
    b["n"] += 1


def bilanz() -> dict[str, Any]:
    """Simulationsmodus: je Tag geschätzte Ersparnis (Mittel der stündlichen Plan-Ersparnis für die nächsten 24 h)."""
    tage = {}
    for d, b in sorted(STATE["bilanz"].items())[-30:]:
        tage[d] = {"eur": round(b["summe"] / b["n"], 2) if b["n"] else None, "aktionen": b["aktionen"]}
    werte = [t["eur"] for t in tage.values() if t["eur"] is not None]
    return {"tage": tage, "summe": round(sum(werte), 2), "tage_n": len(werte), "aktionen": sum(t["aktionen"] for t in tage.values())}


def laden(d: dict[str, Any] | None) -> None:
    STATE["bilanz"] = {str(k): dict(v) for k, v in ((d or {}).get("bilanz") or {}).items() if isinstance(v, dict)}


def daten() -> dict[str, Any]:
    return {"bilanz": dict(sorted(STATE["bilanz"].items())[-60:])}
