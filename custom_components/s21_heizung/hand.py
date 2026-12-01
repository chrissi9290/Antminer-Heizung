"""Handbetrieb je Pumpe und Ventil: Die Regelung lässt Geräte in „Hand“ in Ruhe.

Sicherheit geht immer vor: Notaus schaltet Pumpen auch im Handbetrieb ein und Miner aus,
die Warmwasser-Höchsttemperatur schließt das Ladeventil auch im Handbetrieb.
"""

from __future__ import annotations

import time
from typing import Any

# Rolle → Art (pumpe / ventil)
ROLLEN: dict[str, str] = {
    "kuehlpumpe": "pumpe",
    "pumpe2": "pumpe",
    "pumpe_kuehler": "pumpe",
    "zirkpumpe": "pumpe",
    "kamin_pumpe": "pumpe",
    "ww_ventil": "pumpe",
    "ventil": "ventil",
}
AKTIONEN = ("auto", "hand", "an", "aus", "puffer", "kessel", "alle_auto")
SCHALTBAR = ("switch", "input_boolean", "light", "fan", "cover")


class Handbetrieb:
    def __init__(self, ctrl: Any, daten: dict[str, Any] | None = None) -> None:
        self.c = ctrl
        self.rollen: dict[str, dict[str, Any]] = {
            r: dict(v) for r, v in (daten or {}).items() if r in ROLLEN and isinstance(v, dict)
        }

    def daten(self) -> dict[str, Any]:
        return self.rollen

    def aktiv(self, rolle: str) -> bool:
        return rolle in self.rollen

    def schaltbar(self, rolle: str) -> bool:
        eid = self.c.ent(rolle)
        return bool(eid) and eid.split(".", 1)[0] in SCHALTBAR

    def puffer_im_system(self) -> bool | None:
        """Dreiwegeventil: Heizkreis aus dem Puffer? (wie auf der Anlage-Seite)"""
        eid = self.c.ent("ventil")
        st = self.c.s("ventil")
        if not eid or st in (None, "unavailable", "unknown"):
            return None
        drin = st == "closed" if eid.startswith("cover.") else st == "on"
        return (not drin) if self.c.cfg("ventil_invert") else drin

    async def _schalten(self, rolle: str, an: bool) -> None:
        eid = self.c.ent(rolle)
        if not eid:
            return
        dom = eid.split(".", 1)[0]
        if dom == "cover":
            await self.c.call("cover", "open_cover" if an else "close_cover", eid)
        else:
            await self.c.call(dom, "turn_on" if an else "turn_off", eid)

    async def setzen(self, rolle: str, aktion: str) -> str | None:
        """Gibt eine Fehlermeldung zurück oder None."""
        if aktion == "alle_auto":
            for r in list(self.rollen):
                await self.setzen(r, "auto")
            return None
        if rolle not in ROLLEN:
            return f"Unbekanntes Gerät: {rolle}"
        if not self.c.ent(rolle):
            return "Gerät ist nicht zugeordnet (✎ Sensoren)."
        if aktion == "auto":
            if self.rollen.pop(rolle, None) is not None:
                self.c.next_auto = 0  # Regelung übernimmt sofort wieder
                await self.c.hand_beendet(rolle)
                self.c.save()
            return None
        if not self.schaltbar(rolle):
            return "Dieses Gerät ist nur ein Messwert und lässt sich nicht schalten."
        eintrag = self.rollen.setdefault(rolle, {"seit": time.time()})
        if aktion == "hand":
            self.c.save()
            return None
        if ROLLEN[rolle] == "ventil" and aktion in ("puffer", "kessel"):
            drin = aktion == "puffer"
            if self.c.cfg("ventil_invert"):
                drin = not drin
            # cover: geschlossen = Puffer im System, switch: an = Puffer im System
            an = (not drin) if self.c.ent(rolle).startswith("cover.") else drin
        elif aktion in ("an", "aus"):
            an = aktion == "an"
        else:
            return f"Aktion {aktion} passt nicht zu diesem Gerät."
        if (
            rolle == self.c.main_pump()
            and not an
            and self.c.running()
        ):
            return "Der Miner läuft noch – erst den Miner stoppen, dann die Pumpe ausschalten."
        await self._schalten(rolle, an)
        eintrag["soll"] = aktion
        eintrag["seit"] = eintrag.get("seit") or time.time()
        self.c.save()
        return None

    def zwang(self, rolle: str, an: bool) -> None:
        """Sicherheit hat ein Gerät im Handbetrieb umgeschaltet: merken."""
        if rolle in self.rollen:
            self.rollen[rolle]["soll"] = "an" if an else "aus"
            self.rollen[rolle]["zwang"] = time.time()

    async def tick(self) -> None:
        """Handbetrieb nach der eingestellten Zeit automatisch beenden (0 = nie)."""
        try:
            h = float(self.c.cfg("hand_zurueck_h") or 0)
        except (TypeError, ValueError):
            h = 0
        if h <= 0 or not self.rollen:
            return
        jetzt = time.time()
        for r, v in list(self.rollen.items()):
            if jetzt - float(v.get("seit") or jetzt) >= h * 3600:
                await self.setzen(r, "auto")

    def status(self) -> dict[str, Any]:
        return {
            r: {"seit": v.get("seit"), "soll": v.get("soll"), "zwang": v.get("zwang")}
            for r, v in self.rollen.items()
        }
