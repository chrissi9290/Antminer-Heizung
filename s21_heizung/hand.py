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
    "hk2_pumpe": "pumpe",
    "hk3_pumpe": "pumpe",
}
NAMEN = {
    "kuehlpumpe": "Kühlerpumpe Miner",
    "pumpe2": "Pumpe Wärmetauscher → Puffer",
    "pumpe_kuehler": "Notkühler-Pumpe",
    "zirkpumpe": "Heizkreispumpe",
    "kamin_pumpe": "Kamin-Pumpe",
    "ww_ventil": "Warmwasser-Ladeventil",
    "ventil": "Dreiwegeventil",
    "hk2_pumpe": "Heizkreis 2",
    "hk3_pumpe": "Heizkreis 3",
}
AKTIONEN = ("auto", "hand", "an", "aus", "puffer", "kessel", "alle_auto")
SCHALTBAR = ("switch", "input_boolean", "light", "fan", "cover")


ZAEHL_ROLLEN = ("kuehlpumpe", "pumpe2", "pumpe_kuehler", "zirkpumpe", "kamin_pumpe", "ww_ventil", "hk2_pumpe", "hk3_pumpe")


def ventil_pruefen(drin: bool | None, zirk_s: float, p_oben: float | None, vorlauf: float | None) -> str | None:
    """Passt die Temperatur zur Ventilstellung? drin = Heizkreis aus dem Puffer, zirk_s = Heizkreispumpe läuft seit … s.

    Steht das Ventil auf Puffer und die Pumpe läuft seit 15 min, muss der Vorlauf (Puffer → Kessel)
    fast so warm sein wie Puffer oben. Ist er viel kälter, kommt kein Pufferwasser an – Ventil hängt.
    """
    if drin is not True or zirk_s < 900 or p_oben is None or vorlauf is None or p_oben < 35:
        return None
    if vorlauf < p_oben - 12:
        return f"Ventil steht auf Puffer, aber der Vorlauf ist mit {vorlauf:.0f} °C viel kälter als Puffer oben ({p_oben:.0f} °C) – hängt das Dreiwegeventil?"
    return None


class Handbetrieb:
    def __init__(self, ctrl: Any, daten: dict[str, Any] | None = None) -> None:
        self.c = ctrl
        d = dict(daten or {})
        zaehler = d.pop("_zaehler", {}) if isinstance(d.get("_zaehler"), dict) else {}
        self.rollen: dict[str, dict[str, Any]] = {
            r: dict(v) for r, v in d.items() if r in ROLLEN and isinstance(v, dict)
        }
        self.zaehler: dict[str, dict[str, Any]] = {r: dict(v) for r, v in zaehler.items() if r in ZAEHL_ROLLEN and isinstance(v, dict)}
        self._zuletzt: dict[str, bool] = {}
        self._t = 0.0
        self._zirk_an_seit: float | None = None
        self.ventil_warnung: str | None = None
        self._ventil_soll: tuple[str, float] | None = None
        self._push_tag: dict[str, str] = {}
        self._gesichert = 0.0

    def daten(self) -> dict[str, Any]:
        return {**self.rollen, "_zaehler": self.zaehler}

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
        if ROLLEN[rolle] == "ventil":
            self._ventil_soll = (aktion, time.time())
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

    # ------------------------------------------------------------ Zähler & Prüfungen
    def zaehlen(self) -> None:
        """Im Takt der Regelung: Laufzeit und Starts je Pumpe zählen, Takten und Wartung melden."""
        from homeassistant.util import dt as dt_util

        jetzt = time.time()
        dt = jetzt - self._t if self._t else 0.0
        self._t = jetzt
        if dt > 120:  # Neustart oder Pause: Lücke nicht mitzählen
            dt = 0.0
        heute = dt_util.now().date().isoformat()
        for r in ZAEHL_ROLLEN:
            if not self.c.ent(r):
                continue
            st = self.c.s(r)
            if st in (None, "unavailable", "unknown"):
                continue
            an = self.c.on_or_pos(r)
            z = self.zaehler.setdefault(r, {"s": 0.0, "n": 0, "seit": heute, "tag": heute, "n_tag": 0, "s_wartung": 0.0})
            if z.get("tag") != heute:
                z["tag"], z["n_tag"] = heute, 0
            if an and self._zuletzt.get(r) is False:
                z["n"] = int(z.get("n", 0)) + 1
                z["n_tag"] = int(z.get("n_tag", 0)) + 1
            if an and self._zuletzt.get(r) is not None:
                z["s"] = float(z.get("s", 0)) + dt
                z["s_wartung"] = float(z.get("s_wartung", 0)) + dt
            self._zuletzt[r] = an
            takt = float(self.c.cfg("pumpe_takt_max") or 0)
            if takt > 0 and z["n_tag"] > takt and self._push_tag.get(f"takt_{r}") != heute:
                self._push_tag[f"takt_{r}"] = heute
                self.c.notifier._send(f"takt_{r}", "🔄 Pumpe taktet", f"{NAMEN.get(r, r)} ist heute schon {z['n_tag']}-mal angesprungen – Regelung oder Hysterese prüfen.", [], force=True)
            wart = float(self.c.cfg("pumpe_wartung_h") or 0)
            if wart > 0 and z["s_wartung"] >= wart * 3600 and not z.get("wartung_gemeldet"):
                z["wartung_gemeldet"] = True
                self.c.notifier._send(f"wartung_{r}", "🔧 Pumpe: Wartung fällig", f"{NAMEN.get(r, r)} hat {z['s_wartung'] / 3600:.0f} Betriebsstunden seit der letzten Wartung.", [], force=True)
        if jetzt - self._gesichert > 1800:
            self._gesichert = jetzt
            self.c.save()
        # Dreiwegeventil prüfen
        zirk = self.c.hk_pumpe()
        if zirk:
            self._zirk_an_seit = self._zirk_an_seit or jetzt
        else:
            self._zirk_an_seit = None
        p_oben = self.c.f("puffer1_oben") if self.c.ent("puffer1_oben") else self.c.f("puffer_oben")
        warnung = ventil_pruefen(self.puffer_im_system(), jetzt - self._zirk_an_seit if self._zirk_an_seit else 0.0, p_oben, self.c.f("oel_vorlauf"))
        if self._ventil_soll and jetzt - self._ventil_soll[1] > 180:
            ist = self.puffer_im_system()
            if ist is not None and ist != (self._ventil_soll[0] == "puffer"):
                warnung = f"Dreiwegeventil sollte auf {'Puffer' if self._ventil_soll[0] == 'puffer' else 'Kessel'} stehen, meldet aber nach 3 Minuten noch die andere Stellung – Stellmotor prüfen."
            self._ventil_soll = None if ist is not None else self._ventil_soll
        if warnung and warnung != self.ventil_warnung and self._push_tag.get("ventil") != heute:
            self._push_tag["ventil"] = heute
            self.c.notifier._send("ventil", "🔀 Dreiwegeventil prüfen", warnung, [], force=True)
        self.ventil_warnung = warnung

    def zaehler_reset(self, rolle: str) -> str | None:
        if rolle not in ZAEHL_ROLLEN:
            return "Unbekannte Pumpe"
        z = self.zaehler.setdefault(rolle, {"s": 0.0, "n": 0})
        from homeassistant.util import dt as dt_util

        z["s_wartung"] = 0.0
        z["wartung_gemeldet"] = False
        z["wartung_am"] = dt_util.now().date().isoformat()
        self.c.save()
        return None

    def zaehler_anzeige(self) -> dict[str, Any]:
        return {
            r: {
                "h": round(float(z.get("s", 0)) / 3600, 1),
                "starts": int(z.get("n", 0)),
                "heute": int(z.get("n_tag", 0)) if z.get("tag") == self._heute() else 0,
                "seit": z.get("seit"),
                "wartung_h": round(float(z.get("s_wartung", 0)) / 3600, 1),
                "wartung_am": z.get("wartung_am"),
            }
            for r, z in self.zaehler.items()
        }

    @staticmethod
    def _heute() -> str:
        from homeassistant.util import dt as dt_util

        return dt_util.now().date().isoformat()

    def status(self) -> dict[str, Any]:
        return {
            r: {"seit": v.get("seit"), "soll": v.get("soll"), "zwang": v.get("zwang")}
            for r, v in self.rollen.items()
        }
