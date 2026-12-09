"""Weitere Wärmequellen und Schutz: Wärmepumpe (SG-Ready), Solarthermie, Frostschutz.

SG-Ready (zwei Schaltkontakte der Wärmepumpe):
    1 = Sperre      (Kontakt 1 an, 2 aus)
    2 = Normal      (aus, aus)
    3 = Empfehlung  (aus, an)   – PV-Überschuss: Wärmepumpe darf mehr laufen
    4 = Anlaufbefehl (an, an)
"""

from __future__ import annotations

import time
from typing import Any

SG = {1: (True, False), 2: (False, False), 3: (False, True), 4: (True, True)}


def _f(v: Any, d: float = 0.0) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return d


def wp_lohnt(jaz: float, waerme_ct: float, mining_ct: float) -> bool:
    """Was bringt eine kWh Überschuss mehr? Wärmepumpe: JAZ × Wärmewert; Miner: Wärmewert + Mining-Ertrag."""
    return jaz * waerme_ct > waerme_ct + mining_ct


def sg_stufe(vorrang: str, ueberschuss_w: float, ab_w: float, puffer_voll: bool, lohnt: bool, gesperrt: bool) -> int:
    if gesperrt:
        return 1
    if puffer_voll or ueberschuss_w < ab_w:
        return 2
    if vorrang == "miner":
        return 2
    if vorrang == "wp" or lohnt:
        return 3
    return 2


class Waermequellen:
    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.sg = 2
        self.sg_grund = ""
        self._sg_at = -1e9
        self._frost_an: float | None = None
        self._frost_last = -1e9
        self.frost = ""
        self.ww_sonne_status: dict[str, Any] = {}
        self._wws_an = False
        self._wws_ueber: float | None = None
        self._wws_unter: float | None = None
        self._wws_tag = ""
        self._frost_push = ""

    # ------------------------------------------------------------ Wärmepumpe SG-Ready
    async def _sg_setzen(self, ziel: int) -> None:
        """Stufe über die zwei Relais (falls zugeordnet) und an direkt angebundene Wärmepumpen (Modbus) geben."""
        c = self.c
        if c.ent("wp_sg1") or c.ent("wp_sg2"):
            k1, k2 = SG[ziel]
            await c.switch("wp_sg1", k1)
            await c.switch("wp_sg2", k2)
        if getattr(c, "geraete", None):
            c.geraete.wp_sg_setzen(ziel)

    async def wp_tick(self) -> None:
        c = self.c
        strat = c.strat.sg_ziel() if getattr(c, "strat", None) else None
        ep = c.eplan.sg_ziel(strat is not None) if getattr(c, "eplan", None) else None
        direkt = bool(getattr(c, "geraete", None)) and c.geraete.hat_wp_sg()
        if (not c.cfg("wp_sg_aktiv") and strat is None and ep is None) or not (c.ent("wp_sg1") or c.ent("wp_sg2") or direkt):
            self.sg_grund = ""
            return
        if ep is not None:
            gesperrt = ((bool(c.cfg("wp_sg_p14a")) and c.p14a_gedimmt()) or c.ausfall_wp_gesperrt())
            ziel = 1 if gesperrt else ep[0]
            halte = _f(c.cfg("wp_halte_min"), 15) * 60
            hand = c.eplan._man("wp") is not None
            if ziel != self.sg and time.monotonic() - self._sg_at < halte and ziel != 1 and not hand:
                return
            if ziel != self.sg or time.monotonic() - self._sg_at > 3600:
                await self._sg_setzen(ziel)
                self.sg = ziel
                self._sg_at = time.monotonic()
            self.sg_grund = "Sperre (§14a)" if gesperrt else ep[1]
            return
        if strat is not None:
            gesperrt = ((bool(c.cfg("wp_sg_p14a")) and c.p14a_gedimmt()) or c.ausfall_wp_gesperrt())
            ziel = 1 if gesperrt else strat
            halte = _f(c.cfg("wp_halte_min"), 15) * 60
            if ziel != self.sg and time.monotonic() - self._sg_at < halte and ziel != 1:
                return
            if ziel != self.sg or time.monotonic() - self._sg_at > 3600:
                await self._sg_setzen(ziel)
                self.sg = ziel
                self._sg_at = time.monotonic()
            self.sg_grund = "Sperre (§14a)" if ziel == 1 else ("Strategie: Wärmepumpe nutzt den Überschuss" if ziel == 3 else "Strategie: " + (c.strat.grund or "Normal"))
            return
        pv = c.f("pv")
        ueb = (pv or 0) + (max(0.0, c.total_power() or 0) if str(c.cfg("wp_vorrang") or "auto") != "miner" else 0)
        rolle = "puffer1_oben" if c.ent("puffer1_oben") else "puffer_oben"
        p = c.f(rolle)
        voll = p is not None and p >= _f(c.cfg("wp_puffer_max"), 55)
        rent = c.rent or {}
        lohnt = wp_lohnt(_f(c.cfg("wp_jaz"), 3.5), _f(rent.get("waerme_ct"), 10), _f(rent.get("mining_ct"), 8))
        ziel = sg_stufe(str(c.cfg("wp_vorrang") or "auto"), ueb, _f(c.cfg("wp_sg_ab_w"), 1500), voll, lohnt, ((bool(c.cfg("wp_sg_p14a")) and c.p14a_gedimmt()) or c.ausfall_wp_gesperrt()))
        halte = _f(c.cfg("wp_halte_min"), 15) * 60
        if ziel != self.sg and time.monotonic() - self._sg_at < halte and ziel != 1:
            return
        if ziel != self.sg or time.monotonic() - self._sg_at > 3600:
            await self._sg_setzen(ziel)
            self.sg = ziel
            self._sg_at = time.monotonic()
        self.sg_grund = {
            1: "Sperre (§14a)",
            2: "Normal" + (" – Puffer voll" if voll else " – Miner nutzt den Überschuss" if ueb >= _f(c.cfg("wp_sg_ab_w"), 1500) else ""),
            3: f"PV-Überschuss – Wärmepumpe darf mehr ({'lohnt mehr als Mining' if lohnt else 'Vorrang Wärmepumpe'})",
            4: "Anlaufbefehl",
        }[ziel]

    # ------------------------------------------------------------ Solarthermie
    def st_platz_k(self) -> float:
        """Vormittags bei viel Sonne Platz im Puffer lassen: Abschalttemperatur des Miners um … K senken."""
        c = self.c
        if not c.cfg("st_aktiv") or not c.ent("st_kollektor"):
            return 0.0
        from homeassistant.util import dt as dt_util

        jetzt = dt_util.now()
        if jetzt.hour >= int(_f(c.cfg("st_platz_bis"), 12)):
            return 0.0
        prog = c.prog("heute") if hasattr(c, "prog") else None
        if prog is None or prog < _f(c.cfg("st_prognose_kwh"), 15):
            return 0.0
        return _f(c.cfg("st_platz_k"), 5)

    def st_anzeige(self) -> dict[str, Any]:
        c = self.c
        if not c.ent("st_kollektor"):
            return {}
        return {"kollektor": c.f("st_kollektor"), "pumpe": c.on_or_pos("st_pumpe") if c.ent("st_pumpe") else None, "platz_k": self.st_platz_k()}

    # ------------------------------------------------------------ Frostschutz
    # ------------------------------------------------------------ Warmwasser mit Sonnenstrom
    async def ww_sonne_tick(self) -> None:
        """Mittags mit PV-Überschuss das Warmwasser höher laden – über einen Heizstab-Schalter oder den
        Warmwasser-Knopf der Wärmepumpe. Abends muss dann kein Netzstrom fürs Warmwasser her."""
        c = self.c
        if not c.cfg("ww_sonne_aktiv"):
            if self._wws_an:
                await self._wws_schalten(False)
            self.ww_sonne_status = {}
            return
        from homeassistant.util import dt as dt_util

        jetzt = dt_util.now()
        ww = c.f("ww_temp")
        ueb = c.f("pv")  # + Einspeisung / − Bezug
        ziel = _f(c.cfg("ww_sonne_ziel"), 55)
        ab = _f(c.cfg("ww_sonne_ab_w"), 1500)
        von, bis = _f(c.cfg("ww_sonne_von"), 10), _f(c.cfg("ww_sonne_bis"), 16)
        im_fenster = von <= jetzt.hour + jetzt.minute / 60 < bis
        schalter = str(c.cfg("ww_sonne_schalter") or "").strip()
        wp_knopf = c.ent("wp_ww_laden")
        art = "schalter" if schalter else "wp" if wp_knopf else ""
        mono = time.monotonic()
        st: dict[str, Any] = {"aktiv": True, "art": art, "ww": ww, "ziel": ziel, "ueb": ueb, "an": self._wws_an}
        if not art:
            st["hinweis"] = "Heizstab-Schalter eintragen oder „Wärmepumpe Warmwasser einmal laden“ zuordnen."
        elif ww is None:
            st["hinweis"] = "Warmwasser-Temperatur zuordnen."
        if not art or ww is None:
            self.ww_sonne_status = st
            return
        # eigene Last zählt zum Überschuss dazu, solange der Heizstab läuft
        eigen = _f(c.cfg("ww_sonne_leistung_w"), 0) if self._wws_an and art == "schalter" else 0.0
        frei = (ueb or 0.0) + eigen
        if frei >= ab:
            self._wws_unter = None
            self._wws_ueber = self._wws_ueber or mono
        else:
            self._wws_ueber = None
            self._wws_unter = self._wws_unter or mono
        if art == "schalter":
            soll = self._wws_an
            if not im_fenster or ww >= ziel:
                soll = False
            elif not self._wws_an and self._wws_ueber and mono - self._wws_ueber >= 120 and ww < ziel - 2:
                soll = True
            elif self._wws_an and self._wws_unter and mono - self._wws_unter >= 180:
                soll = False
            if soll != self._wws_an:
                await self._wws_schalten(soll)
            st["grund"] = ("lädt mit Sonnenstrom" if self._wws_an else f"warm genug ({ww:.0f} °C)" if ww >= ziel else
                           "wartet auf Überschuss" if im_fenster else f"nur {von:.0f}–{bis:.0f} Uhr")
        else:
            tag = jetzt.date().isoformat()
            if im_fenster and self._wws_tag != tag and ww < ziel - 5 and self._wws_ueber and mono - self._wws_ueber >= 300:
                eid = c.ent("wp_ww_laden")
                dom = eid.split(".")[0]
                svc = "turn_on" if dom in ("switch", "input_boolean", "script") else "press"
                await c.dienst(dom, svc, {"entity_id": eid})
                self._wws_tag = tag
                st["grund"] = "Wärmepumpe lädt Warmwasser mit Sonnenstrom"
            else:
                st["grund"] = "heute schon geladen" if self._wws_tag == tag else f"warm genug ({ww:.0f} °C)" if ww >= ziel - 5 else "wartet auf Überschuss" if im_fenster else f"nur {von:.0f}–{bis:.0f} Uhr"
        st["an"] = self._wws_an
        self.ww_sonne_status = st

    async def _wws_schalten(self, an: bool) -> None:
        c = self.c
        eid = str(c.cfg("ww_sonne_schalter") or "").strip()
        if eid and "." in eid:
            await c.dienst(eid.split(".")[0], "turn_on" if an else "turn_off", {"entity_id": eid})
        self._wws_an = an

    async def frost_tick(self) -> None:
        """Bei Frost den Notkühler-Kreis regelmäßig kurz umwälzen, wenn er sonst steht."""
        c = self.c
        if not c.cfg("frost_aktiv") or not c.ent("pumpe_kuehler"):
            self.frost = ""
            return
        aussen = c.aussen()
        grenze = _f(c.cfg("frost_temp"), 3)
        jetzt = time.monotonic()
        if self._frost_an is not None:
            if jetzt - self._frost_an >= _f(c.cfg("frost_lauf_min"), 3) * 60:
                self._frost_an = None
                if "pumpe_kuehler" not in c.pumps() or not c.running():
                    await c.switch("pumpe_kuehler", False)
            return
        if aussen is None or aussen > grenze:
            self.frost = ""
            return
        self.frost = f"Frostschutz aktiv ({aussen:.0f} °C außen)".replace(".", ",")
        if c.s("pumpe_kuehler") == "on":
            self._frost_last = jetzt
            return
        if jetzt - self._frost_last >= _f(c.cfg("frost_intervall_min"), 60) * 60:
            self._frost_last = jetzt
            self._frost_an = jetzt
            await c.switch("pumpe_kuehler", True)
            from homeassistant.util import dt as dt_util

            tag = dt_util.now().date().isoformat()
            if self._frost_push != tag:
                self._frost_push = tag
                c.notifier._send("frost", "❄️ Frostschutz", f"{aussen:.0f} °C außen – der Notkühler-Kreis wird jetzt regelmäßig kurz umgewälzt.".replace(".", ","), [], force=False)
