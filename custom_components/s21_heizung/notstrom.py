"""Notstrom-Reserve bei Unwetter: Bei einer amtlichen Wetterwarnung (Deutscher Wetterdienst) hält die Hauszentrale den
Hausspeicher auf einem Mindest-Ladestand – damit bei einem Stromausfall genug für die Notstromversorgung da ist.

Quelle: die freie Bright-Sky-Schnittstelle (api.brightsky.dev), die die DWD-Warnungen für einen Ort liefert – ohne Konto.
Nur sinnvoll, wenn dein Speicher eine Notstrom-/Ersatzstrom-Funktion hat.

Wirkung im Energieplan: Mindest-Ladestand = Reserve; liegt der Speicher darunter, wird er (wenn erlaubt) zuerst aufgeladen.
"""

from __future__ import annotations

import logging
import time
from datetime import datetime, timedelta, timezone
from typing import Any

_LOGGER = logging.getLogger(__name__)

STUFEN = {"minor": 1, "moderate": 2, "severe": 3, "extreme": 4}
STUFE_TEXT = {"minor": "Wetterwarnung", "moderate": "markante Warnung", "severe": "Unwetterwarnung", "extreme": "extreme Unwetterwarnung"}
# Warnungen, die mit Stromausfall nichts zu tun haben (Hitze, UV, Nebel, Frost …), lassen wir weg
OHNE = ("hitze", "uv", "nebel", "frost", "glätte", "glaette", "tauwetter")


def _f(v: Any, d: float = 0.0) -> float:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return d
    return x if x == x else d


def warnungen_pruefen(alerts: list[dict[str, Any]], ab_stufe: str, jetzt: datetime, vorlauf_h: float = 6.0) -> list[dict[str, Any]]:
    """Passende Warnungen: Stufe hoch genug, beginnt innerhalb des Vorlaufs und ist noch nicht vorbei."""
    grenze = STUFEN.get(ab_stufe, 3)
    out = []
    for a in alerts or []:
        if STUFEN.get(str(a.get("severity") or "").lower(), 0) < grenze:
            continue
        ereignis = str(a.get("event_de") or a.get("event_en") or "")
        if any(w in ereignis.lower() for w in OHNE):
            continue
        try:
            beginn = datetime.fromisoformat(str(a.get("onset") or a.get("effective")))
            ende = datetime.fromisoformat(str(a.get("expires"))) if a.get("expires") else beginn + timedelta(hours=12)
        except ValueError:
            continue
        if ende <= jetzt or beginn > jetzt + timedelta(hours=vorlauf_h):
            continue
        out.append({"ereignis": ereignis or "Wetterwarnung", "titel": str(a.get("headline_de") or ereignis), "stufe": str(a.get("severity") or "").lower(),
                    "von": beginn.isoformat(), "bis": ende.isoformat()})
    return out


class Notstrom:
    def __init__(self, c: Any) -> None:
        self.c = c
        self.warnungen: list[dict[str, Any]] = []
        self.hand_bis = 0.0
        self._at = -1e9
        self.fehler = ""
        self.ort = ""

    def cfg(self, k: str, d: Any = 0.0) -> Any:
        v = self.c.cfg(k)
        return d if v is None or v == "" else v

    def eingeschaltet(self) -> bool:
        return bool(_f(self.cfg("notstrom_aktiv", 0)))

    def reserve(self) -> float:
        return max(10.0, min(100.0, _f(self.cfg("notstrom_soc", 50), 50)))

    def aktiv(self) -> tuple[bool, str]:
        if self.hand_bis > time.time():
            return True, "Notstrom-Reserve von Hand"
        if not self.eingeschaltet() or not self.warnungen:
            return False, ""
        w = self.warnungen[0]
        return True, f"Notstrom-Reserve: {w['ereignis']}"

    def hand(self, stunden: float) -> None:
        self.hand_bis = time.time() + max(0.0, min(72.0, stunden)) * 3600 if stunden > 0 else 0.0
        if hasattr(self.c, "eplan"):
            self.c.eplan._at = -1e9

    async def tick(self) -> None:
        if not self.eingeschaltet():
            self.warnungen = []
            return
        if time.monotonic() - self._at < 900:
            return
        self._at = time.monotonic()
        hass = self.c.hass
        lat, lon = hass.config.latitude, hass.config.longitude
        try:
            from homeassistant.helpers.aiohttp_client import async_get_clientsession

            s = async_get_clientsession(hass)
            async with s.get("https://api.brightsky.dev/alerts", params={"lat": f"{lat:.4f}", "lon": f"{lon:.4f}"}, timeout=15) as r:
                if r.status != 200:
                    raise RuntimeError(f"HTTP {r.status}")
                d = await r.json()
        except Exception as err:  # noqa: BLE001
            self.fehler = f"Wetterwarnungen nicht abrufbar ({err})"
            _LOGGER.debug("Notstrom: Abruf fehlgeschlagen", exc_info=True)
            return
        self.fehler = ""
        loc = d.get("location") or {}
        self.ort = str(loc.get("name") or loc.get("district") or "")
        vorher = bool(self.warnungen)
        self.warnungen = warnungen_pruefen(d.get("alerts") or [], str(self.cfg("notstrom_stufe", "severe")), datetime.now(timezone.utc),
                                           _f(self.cfg("notstrom_vorlauf_h", 6), 6))
        if bool(self.warnungen) != vorher and hasattr(self.c, "eplan"):
            self.c.eplan._at = -1e9  # sofort neu planen
            if self.warnungen and getattr(self.c, "notifier", None):
                try:
                    self.c.notifier._send("notstrom", "⛈️ Notstrom-Reserve aktiv", f"{self.warnungen[0]['titel']} – der Speicher hält jetzt mindestens {self.reserve():.0f} %.", [])
                except Exception:  # noqa: BLE001
                    pass

    def anzeige(self) -> dict[str, Any]:
        an, grund = self.aktiv()
        return {"ein": self.eingeschaltet(), "aktiv": an, "grund": grund, "reserve": self.reserve(), "warnungen": self.warnungen[:5],
                "hand_bis": self.hand_bis if self.hand_bis > time.time() else 0, "fehler": self.fehler, "ort": self.ort}
