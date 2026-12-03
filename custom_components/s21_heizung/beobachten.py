"""Nur beobachten: Die Energiezentrale rechnet und entscheidet wie immer, schaltet aber nichts.

Was sie getan hätte, landet in einer Liste (Panel › Check & Hilfe) – ideal für die ersten Tage.
"""

from __future__ import annotations

import logging
import time
from collections import deque
from typing import Any

_LOGGER = logging.getLogger(__name__)

STATE: dict[str, Any] = {"aktiv": False, "log": deque(maxlen=80)}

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
    _LOGGER.info("Energiezentrale (nur beobachten) würde: %s", text)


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
