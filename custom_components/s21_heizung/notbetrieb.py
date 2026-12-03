"""Notbetrieb bei Sensor-Ausfall: nicht einfach abschalten, sondern mit einer sicheren Ersatzregel weiterlaufen.

- PV-Überschuss fehlt  → Ersatz aus PV-Prognose (jetzt) minus gelerntem Hausverbrauch, mit Sicherheitsabschlag;
                          Miner höchstens mit Mindestleistung.
- Puffer unten fehlt   → aus Puffer oben minus gelernter Schichtung (oder umgekehrt).
- Beide Puffer fehlen  → aus dem Miner-Rücklauf (Wasser 1), solange der Miner läuft; sonst kein Start.
- Wasser-Fühler fehlen → keine Ersatzregel: ohne Überhitzungsschutz läuft der Miner nicht (Sicherheit geht vor).
Kommen die Sensoren zurück, geht es automatisch normal weiter. Push beim Ein- und Austritt.
"""

from __future__ import annotations

import logging
import time
from typing import Any

_LOGGER = logging.getLogger(__name__)

WARTE_S = 120  # so lange muss ein Wert fehlen, bevor der Notbetrieb greift
ABSCHLAG = 0.6  # nur 60 % der Prognose ansetzen


class Notbetrieb:
    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.schichtung = 6.0  # K oben − unten, gelernt
        self._fehlt_seit: dict[str, float] = {}
        self.aktiv: dict[str, str] = {}  # Größe → Beschreibung der Ersatzregel
        self._gemeldet: set[str] = set()
        self.seit: float | None = None
        self.verlauf: list[dict[str, Any]] = []

    def laden(self, d: dict[str, Any] | None) -> None:
        d = d or {}
        try:
            self.schichtung = float(d.get("schichtung") or 6.0)
        except (TypeError, ValueError):
            pass
        self.verlauf = list(d.get("verlauf") or [])[-20:]

    def daten(self) -> dict[str, Any]:
        return {"schichtung": round(self.schichtung, 2), "verlauf": self.verlauf[-20:]}

    def _fehlt(self, key: str, fehlt: bool, jetzt: float) -> bool:
        """True, wenn der Wert seit WARTE_S fehlt."""
        if not fehlt:
            self._fehlt_seit.pop(key, None)
            return False
        self._fehlt_seit.setdefault(key, jetzt)
        return jetzt - self._fehlt_seit[key] >= WARTE_S

    def anpassen(self, i: dict[str, Any]) -> dict[str, Any]:
        c = self.c
        if not c.cfg("notbetrieb"):
            self._wechsel({})
            return i
        jetzt = time.monotonic()
        neu: dict[str, str] = {}
        i = dict(i)

        # Schichtung lernen, solange beide Fühler da sind
        if i.get("oben") is not None and i.get("unten") is not None:
            d = float(i["oben"]) - float(i["unten"])
            if -2 < d < 25:
                self.schichtung += (d - self.schichtung) * 0.002

        # ---- PV-Überschuss
        if c.ent("pv") and self._fehlt("pv", i.get("pv") is None, jetzt):
            prog = c.prog("jetzt")
            haus = None
            try:
                from homeassistant.util import dt as dt_util

                t = dt_util.now()
                haus = c.ki.haus_kw(t.weekday(), t.hour) if getattr(c, "ki", None) else None
            except Exception:  # noqa: BLE001
                pass
            grund = float(haus * 1000) if haus is not None else float(c.cfg("grundlast_w") or 400)
            if prog is not None:
                ersatz = max(0.0, (float(prog) - grund) * ABSCHLAG)
                i["pv"] = ersatz
                i["maxw"] = min(float(i.get("maxw") or 0), float(i.get("minw") or 0)) or i.get("maxw")
                neu["pv"] = f"PV-Überschuss fehlt → Ersatz aus Prognose ({ersatz:.0f} W, 60 %), Miner höchstens Mindestleistung"
            else:
                i["pv"] = 0.0
                neu["pv"] = "PV-Überschuss und Prognose fehlen → kein PV-Betrieb"

        # ---- Puffer
        f_oben = c.ent("puffer_oben") and self._fehlt("oben", i.get("oben") is None, jetzt)
        f_unten = c.ent("puffer_unten") and self._fehlt("unten", i.get("unten") is None, jetzt)
        if f_unten and not f_oben and i.get("oben") is not None:
            i["unten"] = float(i["oben"]) - self.schichtung
            neu["unten"] = f"Puffer unten fehlt → geschätzt aus oben − {self.schichtung:.1f} K"
        elif f_oben and not f_unten and i.get("unten") is not None:
            i["oben"] = float(i["unten"]) + self.schichtung
            neu["oben"] = f"Puffer oben fehlt → geschätzt aus unten + {self.schichtung:.1f} K"
        elif f_oben and f_unten:
            w1 = i.get("w1")
            if w1 is not None and c.running():
                i["unten"] = float(w1)
                i["oben"] = float(w1) + self.schichtung
                i["maxw"] = min(float(i.get("maxw") or 0), float(i.get("minw") or 0)) or i.get("maxw")
                neu["puffer"] = "Beide Puffer-Fühler fehlen → Miner-Rücklauf als Ersatz, nur Mindestleistung"
            else:
                i["unten"] = None
                neu["puffer"] = "Beide Puffer-Fühler fehlen → Miner startet nicht neu (kein Ersatzwert)"

        # ---- Wasser: keine Ersatzregel
        if c.ent("wasser2") and self._fehlt("w2", i.get("w2") is None, jetzt) and i.get("w1") is None:
            neu["wasser"] = "Wasser-Fühler fehlen → Miner aus (Überhitzungsschutz geht vor)"
            i["maxw"] = 0.0

        self._wechsel(neu)
        return i

    def _wechsel(self, neu: dict[str, str]) -> None:
        c = self.c
        alt = set(self.aktiv)
        self.aktiv = neu
        if neu and not alt:
            self.seit = time.time()
        if not neu:
            self.seit = None
        dazu = set(neu) - alt
        weg = alt - set(neu)
        if dazu:
            text = " · ".join(neu[k] for k in sorted(dazu))
            self.verlauf = (self.verlauf + [{"t": time.time(), "art": "ein", "text": text}])[-20:]
            if c.notifier and not (dazu <= self._gemeldet):
                c.notifier._send("notbetrieb", "🛟 Notbetrieb", f"{text}. Läuft mit Ersatzregel weiter – bitte Sensor prüfen.", [], force=True)
                self._gemeldet |= dazu
            c.save()
        if weg and not neu:
            self.verlauf = (self.verlauf + [{"t": time.time(), "art": "aus", "text": "Sensoren wieder da – normaler Betrieb"}])[-20:]
            if c.notifier and self._gemeldet:
                c.notifier._send("notbetrieb", "✅ Notbetrieb beendet", "Alle Sensoren liefern wieder Werte – normaler Betrieb.", [], force=True)
            self._gemeldet = set()
            c.save()

    def anzeige(self) -> dict[str, Any]:
        return {"an": bool(self.c.cfg("notbetrieb")), "aktiv": self.aktiv, "seit": self.seit, "schichtung": round(self.schichtung, 1), "verlauf": self.verlauf[-10:]}
