"""Saison-Assistent: Zum Beginn und Ende der Heizsaison passende Umstellungen vorschlagen – je mit „Übernehmen“."""

from __future__ import annotations

import logging
import time
from typing import Any

_LOGGER = logging.getLogger(__name__)


def _vorschlaege(c: Any, richtung: str) -> list[dict[str, Any]]:
    """richtung: 'winter' (Heizsaison beginnt) oder 'sommer'. Nur was sich wirklich ändern würde."""
    s = c._settings()
    out: list[dict[str, Any]] = []

    def setz(vid: str, text: str, **werte: Any) -> None:
        if any(float(s.get(k) or 0) != float(v) for k, v in werte.items()):
            out.append({"id": vid, "text": text, "settings": werte})

    st = c.hass.states.get("select.s21_heizung_anwendung")
    anw = st.state if st else None
    if richtung == "winter":
        if anw and "berschuss" in str(anw) and c.hat_puffer():
            out.append({"id": "anwendung", "text": "Anwendung auf „Heizung“ umstellen – der Miner heizt wieder den Puffer.", "select": ["select.s21_heizung_anwendung", "Heizung"]})
        setz("frost", "Frostschutz einschalten (Pumpen laufen bei Frost kurz an).", frost_aktiv=1)
        if s.get("kamin_aktiv"):
            setz("kamin", "Kamin-Assistent und Kamin-Tipp einschalten.", kamin_assist=1, kamin_tipp=1)
        if s.get("wp_puffer"):
            setz("kv", "Kälte-Vorsorge einschalten (Puffer vor Frost laden).", kv_aktiv=1)
            if not s.get("strat_aktiv"):
                out.append({"id": "strat", "text": "Strategie Miner/Wärmepumpe steuern lassen – in der Heizsaison bringt sie am meisten.", "settings": {"strat_aktiv": 1}})
        if s.get("raeume"):
            setz("raeume", "Räume: Sparbetrieb bei wenig Puffer einschalten.", r_spar_aktiv=1)
        out.append({"id": "pruefen", "text": "Heizkreis entlüften, Thermostat-Batterien prüfen, Heizkurve im Heizkurven-Berater ansehen.", "nur_hinweis": True})
    else:
        if anw and "eizung" in str(anw) and c.ent("pumpe_kuehler"):
            out.append({"id": "anwendung", "text": "Anwendung auf „Überschuss-Mining“ umstellen – im Sommer geht die Abwärme über den Kühler.", "select": ["select.s21_heizung_anwendung", "Überschuss-Mining"]})
        setz("frost", "Frostschutz ausschalten.", frost_aktiv=0)
        if s.get("kamin_aktiv"):
            setz("kamin", "Kamin-Assistent und Kamin-Tipp ausschalten.", kamin_assist=0, kamin_tipp=0)
        if s.get("wp_puffer"):
            setz("kv", "Kälte-Vorsorge ausschalten.", kv_aktiv=0)
            setz("ww", "Warmwasser der Wärmepumpe zur sonnigsten Stunde laden.", wp_ww_beste=1)
        if (s.get("km") or {}).get("liste"):
            setz("km", "Kleine Miner: Profil folgt dem Überschuss (viel Sonne → Turbo).", km_auto_profil=1)
        out.append({"id": "pruefen", "text": "Heizkreispumpe in den Sommerbetrieb, Miner-Filter und Kühler reinigen, Pool-/Lüfter-Check.", "nur_hinweis": True})
    return out


class Saison:
    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.richtung: str | None = None
        self.offen: list[dict[str, Any]] = []
        self.erledigt: set[str] = set()
        self._zuletzt = ""
        self._at = -1e9
        self.grund = ""

    def laden(self, d: dict[str, Any] | None) -> None:
        d = d or {}
        self._zuletzt = str(d.get("zuletzt") or "")
        self.erledigt = set(d.get("erledigt") or [])

    def daten(self) -> dict[str, Any]:
        return {"zuletzt": self._zuletzt, "erledigt": sorted(self.erledigt)[-50:]}

    def _richtung_jetzt(self) -> tuple[str | None, str]:
        """Steht ein Wechsel an? Aus der erkannten Saison und der Wetter-Prognose der nächsten Tage."""
        c = self.c
        grenze = float(c.cfg("heizgrenze") or 15)
        saison = getattr(c.ex2, "saison", "") if getattr(c, "ex2", None) else ""
        tage = [x for x in (getattr(c.strat, "plan", []) or [])[1:3] if x.get("aussen") is not None]
        mittel = sum(x["aussen"] for x in tage) / len(tage) if tage else None
        if saison == "sommer" and mittel is not None and mittel < grenze - 2:
            return "winter", f"Die nächsten Tage im Mittel {mittel:.0f} °C – unter der Heizgrenze ({grenze:.0f} °C)."
        if saison == "winter" and mittel is not None and mittel > grenze + 2:
            return "sommer", f"Die nächsten Tage im Mittel {mittel:.0f} °C – über der Heizgrenze ({grenze:.0f} °C)."
        if saison in ("winter", "sommer") and self._zuletzt and self._zuletzt.split(":")[0] != saison:
            return saison, f"Saison hat auf {'Heizsaison' if saison == 'winter' else 'Sommer'} gewechselt."
        return None, ""

    def tick(self) -> None:
        if not self.c.cfg("saison_assistent"):
            self.offen = []
            return
        if time.monotonic() - self._at < 3600:
            return
        self._at = time.monotonic()
        from homeassistant.util import dt as dt_util

        richtung, grund = self._richtung_jetzt()
        if not richtung:
            return
        schluessel = f"{richtung}:{dt_util.now().year}"
        vs = [v for v in _vorschlaege(self.c, richtung) if f"{schluessel}:{v['id']}" not in self.erledigt]
        self.richtung, self.grund = richtung, grund
        self.offen = [{**v, "key": f"{schluessel}:{v['id']}"} for v in vs]
        if self._zuletzt != schluessel and any(not v.get("nur_hinweis") for v in self.offen):
            self._zuletzt = schluessel
            titel = "🍂 Heizsaison beginnt" if richtung == "winter" else "🌱 Heizsaison endet"
            self.c.notifier._send("saison", titel, f"{grund} {len(self.offen)} Vorschläge zum Umstellen – Panel › Strategie › Saison.", [], force=True)
            self.c.save()

    async def anwenden(self, key: str, uebernehmen: bool) -> None:
        v = next((x for x in self.offen if x["key"] == key), None)
        if v is None:
            return
        if uebernehmen:
            if v.get("settings"):
                await self.c.einstellungen_setzen(v["settings"])
            if v.get("select"):
                eid, opt = v["select"]
                await self.c.hass.services.async_call("select", "select_option", {"entity_id": eid, "option": opt}, blocking=True)
        self.erledigt.add(key)
        self.offen = [x for x in self.offen if x["key"] != key]
        self.c.save()

    def anzeige(self) -> dict[str, Any]:
        return {"an": bool(self.c.cfg("saison_assistent")), "richtung": self.richtung, "grund": self.grund, "offen": self.offen, "saison": getattr(self.c.ex2, "saison", "")}
