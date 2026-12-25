"""Regelung der Antminer-Heizung: Hand/Automatik, mehrere Miner, Pumpen-Ablauf, Notaus, Warmwasser, Vorheizen, Ertrag, Lernen."""

from __future__ import annotations

import asyncio
import logging
import time
from datetime import datetime, timedelta, timezone
from typing import Any, Callable

from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_interval
from homeassistant.util import dt as dt_util

from .const import ANWENDUNG_ENTITY_ID, DOMAIN, MAX_MINER, MODUS_OPTIONS, NUMBER_ENTITY, NUMBERS, SIGNAL_UPDATE, STORE_KEY
from .ertrag import Netzwerk, berechne, hashrate_hs
from .lernen import Abkuehlung
from .labor import Labor, auto_profil, profil_watt

_LOGGER = logging.getLogger(__name__)


def _ere():  # Ereignis-Zeitleiste; in Tests ohne Paket ein stiller Ersatz
    try:
        from . import ereignisse

        return ereignisse
    except ImportError:
        try:
            import ereignisse  # type: ignore[no-redef]

            return ereignisse
        except ImportError:
            import types as _t

            return _t.SimpleNamespace(merken=lambda *a, **k: None, ausgeloest=lambda *a, **k: None, daten=lambda: {}, laden=lambda d: None)
OFF = ("unavailable", "unknown")
TICK = timedelta(seconds=15)


def _num(value: Any) -> float | None:
    try:
        v = float(value)
    except (TypeError, ValueError):
        return None
    return v if v == v else None  # NaN ausschließen


# --------------------------------------------------------------------------- Entscheidung (rein, testbar)
def decide(i: dict[str, Any], prev_hb: bool, prev_ww: bool) -> dict[str, Any]:
    """Zielleistung für den Automatikbetrieb berechnen.

    Erwartete Schlüssel in i: oben, unten, w1, w2, pv, miner_w, minw, maxw, aus, ein, vor_unter, vor_w,
    wmax, modus, kuehler, prognose, schwelle, ww_aktiv, ww_moeglich, ww_temp, ww_soll, ww_hyst,
    vorheizen, vorheiz_plus.
    """
    plan = i.get("plan") or {}
    art = plan.get("art")
    aus_max = i["aus"]
    if art == "temp":
        soll = min(float(plan.get("soll") or i["aus"]), i["wmax"] - 8)
        i = {**i, "aus": soll, "ein": soll - float(plan.get("hyst") or 5), "modus": "Nur Wärme", "preis_modus": "", "vorheizen": False}
    elif art:
        i = {**i, "preis_modus": "", "vorheizen": False}
    kuehler = bool(i.get("kuehler"))
    aus = i["aus"]
    if i.get("vorheizen") and not kuehler:
        aus = min(aus + i.get("vorheiz_plus", 0), i["wmax"] - 8)
    unten = i.get("unten")
    oben = i.get("oben")

    # Heizbedarf Puffer mit Hysterese
    hb = prev_hb
    if unten is None:
        hb = False
    elif unten >= aus:
        hb = False
    elif art == "temp":
        # Soll gilt oben: nachladen, wenn oben unter Soll − Hysterese, laden bis unten das Soll erreicht
        if oben is not None and oben <= i["ein"]:
            hb = True
    elif unten <= i["ein"]:
        hb = True

    # Warmwasser-Vorrang mit Hysterese
    ww = prev_ww
    if not (i.get("ww_aktiv") and i.get("ww_moeglich")) or kuehler or i.get("ww_temp") is None:
        ww = False
    elif i["ww_temp"] >= i["ww_soll"]:
        ww = False
    elif i["ww_temp"] <= i["ww_soll"] - i.get("ww_hyst", 5):
        ww = True

    out = {"watt": 0, "grund": "", "heizbedarf": hb, "ww": ww, "aus_eff": aus}
    ueb = bool(i.get("ueberschuss"))
    if not i.get("luft"):
        w = [x for x in (i.get("w1"), i.get("w2")) if x is not None]
        if len(w) < 2 or (not kuehler and not ww and unten is None):
            out["grund"] = "Sensorfehler"
            return out
        if max(w) >= i["wmax"]:
            out["grund"] = "Wasser zu heiß"
            return out
    pm = i.get("preis_modus") or ""
    preis = i.get("preis")
    ct = f" ({preis * 100:.0f} ct)" if preis is not None else ""
    billig_laden = pm == "billig" and not kuehler and unten is not None and unten < aus - 2
    if art == "aus":
        out["grund"] = plan.get("grund") or "Fahrplan: aus"
        return out
    plan_laden = art in ("pv", "netz", "fix") and not kuehler and unten is not None and unten < aus - 2
    pv_extra = (
        art == "temp" and plan.get("pv_extra") and not kuehler and not hb and unten is not None and unten < aus_max - 2
    )
    if pv_extra:
        aus = aus_max
    if not kuehler and not hb and not ww and not billig_laden and not plan_laden and not pv_extra:
        if art == "temp":
            out["grund"] = f"Puffer-Soll {aus:.0f} °C erreicht"
            return out
        out["grund"] = "Puffer voll" + (" und Warmwasser warm" if i.get("ww_aktiv") and i.get("ww_moeglich") else "")
        return out

    if i.get("kamin_stop") and i.get("kamin_an") and not kuehler:
        out["grund"] = "Kamin läuft – Miner pausiert"
        return out
    if i.get("ohne_puffer") and not kuehler and i.get("hk_pumpe") is False:
        out["grund"] = "Heizkreispumpe aus – keine Wärmeabnahme"
        return out

    out["bedarf"] = True
    cap = i["maxw"]
    if not kuehler and not ww and unten is not None and unten > aus - 5:
        cap = i["minw"] + (aus - unten) / 5 * (i["maxw"] - i["minw"])
    pv = i.get("pv")
    pvw = (max(0.0, i.get("miner_w") or 0) + pv - 100) if pv is not None else 0
    speicher_wartet = False
    if i.get("pv_zuteilung") is not None and pv is not None:
        pvw = i["pv_zuteilung"] - 100  # Energiemanager: Anteil des Miners nach der Rangfolge
    elif i.get("speicher_aktiv"):
        akku = i.get("akku_w")
        if not i.get("speicher_ok"):
            pvw, speicher_wartet = 0, True
        elif akku is not None and (akku < 0 or i.get("speicher_umleiten")):
            pvw += akku  # Entladen zieht ab, Laden über dem Mindest-SOC darf an den Miner
    netz_max = i.get("netz_max") or 0
    if netz_max > 0 and pv is not None:
        cap = min(cap, max(0.0, i.get("miner_w") or 0) + pv + netz_max)
    gedrosselt = False
    if i.get("drossel") and i.get("drossel_temp") is not None:
        from .ersatz import drossel

        d_cap = drossel(cap, i["minw"], i["drossel_temp"], i.get("drossel_ab", 60), i.get("drossel_bis", 66))
        gedrosselt = d_cap < cap - 1
        cap = d_cap
    p14a = i.get("p14a_w")
    if p14a is not None and p14a < cap:
        cap = p14a
    raum_heiss = False
    rd = i.get("raum_drossel")
    if rd:
        from .ersatz import drossel

        r_cap = 0.0 if rd[0] >= rd[2] + 3 else (drossel(cap, i["minw"], rd[0], rd[1], rd[2]) if rd[0] > rd[1] else cap)
        raum_heiss = r_cap < cap - 1
        cap = min(cap, r_cap)
    vorrang = not kuehler and oben is not None and oben < i["vor_unter"]
    prog = i.get("prognose")
    sonne = i.get("schwelle", 0) > 0 and prog is not None and prog >= i["schwelle"]
    modus = i.get("modus") or MODUS_OPTIONS[1]

    if ueb and i.get("einspeise_lohnt") and pm != "billig" and art not in ("fix", "netz"):
        out["grund"] = f"Einspeisen lohnt mehr ({i.get('einspeise_ct', 0):.1f} ct > {i.get('mining_ct', 0):.1f} ct Mining)".replace(".", ",")
        return out
    if art == "fix":
        z, g = max(float(plan.get("watt") or 0), i["minw"]), plan.get("grund") or "Fahrplan: an"
    elif art == "pv" or pv_extra:
        z, g = pvw, plan.get("grund") if art == "pv" else "Fahrplan Wärme: Soll erreicht, PV-Überschuss lädt weiter"
    elif art == "netz":
        z, g = max(0.0, pvw) + float(plan.get("watt") or 0), plan.get("grund") or "Fahrplan: Netzstrom eingeplant"
    elif art == "temp" and not kuehler:
        z, g = cap, plan.get("grund") or f"Fahrplan: Puffer auf {aus:.0f} °C"
    elif ueb and pm == "billig":
        z, g = cap, f"Günstiger Strom{ct}"
    elif ueb:
        z, g = pvw, "PV-Überschuss"
    elif kuehler:
        z, g = pvw, "Kühlerbetrieb, nur PV"
    elif pm == "teuer" and not ww:
        z, g = pvw, f"Strom teuer{ct} – nur PV"
    elif billig_laden or (pm == "billig" and hb):
        z, g = cap, f"Günstiger Strom{ct}"
    elif modus == "Nur Wärme":
        z, g = cap, "Nur Wärme"
    elif modus == "PV + Wärmevorrang" and vorrang and not sonne:
        z = max(pvw, i["vor_w"])
        g = "Wärmevorrang" if pvw < i["vor_w"] else "PV-Überschuss"
    elif modus == "PV + Wärmevorrang" and vorrang and sonne:
        z, g = pvw, f"PV-Überschuss, Vorrang ausgesetzt (Prognose {prog:.0f} kWh)"
    else:
        z, g = pvw, "PV-Überschuss"
    sweet = i.get("sweet_w") or 0
    effizient = False
    if i.get("effizienz") and sweet > 0 and z > pvw and art != "fix":
        z2 = max(pvw, min(z, max(sweet, i["minw"])))
        effizient = z2 < z
        z = z2
    z = min(z, cap)
    if z < i["minw"]:
        if pv_extra:
            out["grund"] = f"Puffer-Soll {i['aus']:.0f} °C erreicht"
        elif speicher_wartet:
            soc = i.get("soc")
            out["grund"] = "Hausspeicher lädt zuerst" + (f" ({soc:.0f} %)" if soc is not None else "")
        elif p14a is not None and cap < i["minw"]:
            out["grund"] = "§14a: Netzbetreiber dimmt"
        elif netz_max > 0 and cap < i["minw"]:
            out["grund"] = "Netzbezug-Grenze erreicht"
        elif pm == "teuer":
            out["grund"] = f"Strom teuer{ct} – warte auf PV oder günstige Stunde"
        elif vorrang and sonne and modus == "PV + Wärmevorrang":
            out["grund"] = f"Warte auf Sonne (Prognose {prog:.0f} kWh)"
        else:
            out["grund"] = "Zu wenig PV" + (" (Kühlerbetrieb)" if kuehler and not ueb else "")
        return out
    out["watt"] = int(z // 100 * 100)
    extra = []
    if ww:
        extra.append("Warmwasser")
    if cap < i["maxw"]:
        extra.append("Puffer fast voll")
    if i.get("vorheizen") and not kuehler:
        extra.append("Vorheizen")
    if effizient:
        extra.append("Sweet Spot")
    if i.get("wolken"):
        extra.append("Wolken – stabil gehalten")
    if i.get("abregel"):
        extra.append("Einspeisegrenze – Abregelung genutzt")
    if i.get("negativ"):
        extra.append("negativer Strompreis")
    if raum_heiss:
        extra.append("Aufstellraum warm – gedrosselt")
    if i.get("akku_spaeter"):
        extra.append("Akku lädt später")
    if netz_max > 0 and z >= cap - 1 and cap < i["maxw"]:
        extra.append("Netzgrenze")
    if gedrosselt and z >= cap - 1:
        extra.append(f"gedrosselt bei {i['drossel_temp']:.0f} °C")
    if p14a is not None and z >= cap - 1:
        extra.append("§14a gedimmt")
    out["grund"] = g + (f" ({', '.join(extra)})" if extra else "")
    return out


def stufen(total: float, anzahl: int, minw: float, maxw: float, aktiv: int, hyst: float) -> list[int]:
    """Wie plan(), aber ohne Flattern: Laufende Miner bleiben an, solange die Leistung für alle
    mindestens minw + hyst/aktiv reicht. Zuschalten erst, wenn die laufenden am Anschlag sind."""
    p = plan(total, anzahl, minw, maxw)
    k = sum(1 for w in p if w > 0)
    if 0 < k < aktiv <= anzahl and total >= aktiv * minw + hyst:
        per = int(min(maxw, total / aktiv) // 100 * 100)
        return [per] * aktiv + [0] * (anzahl - aktiv)
    return p


def plan(total: float, anzahl: int, minw: float, maxw: float) -> list[int]:
    """Gesamtleistung auf die Miner verteilen: so wenige wie nötig, alle gleich stark, in 100-W-Schritten."""
    if anzahl < 1 or total < minw:
        return [0] * max(anzahl, 0)
    k = min(anzahl, max(1, int(-(-total // maxw))))  # aufrunden
    while k > 1 and total / k < minw:
        k -= 1
    per = int(min(maxw, max(minw, total / k)) // 100 * 100)
    return [per] * k + [0] * (anzahl - k)


# --------------------------------------------------------------------------- Regler

def _eur_kwh(v: Any) -> float:
    """Festpreis plausibel in €/kWh: 30 (Cent) → 0,30; 0,003 (zu klein) → 0,30."""
    try:
        v = float(v or 0)
    except (TypeError, ValueError):
        return 0.0
    if v >= 1.5:
        return v / 100
    if 0 < v < 0.03:
        return v * 100
    return v


ERE_NAMEN = {
    "turn_on": "an", "turn_off": "aus", "set_temperature": "Temperatur", "set_value": "Wert", "select_option": "Auswahl",
    "set_hvac_mode": "Modus", "open_cover": "auf", "close_cover": "zu", "set_cover_position": "Position", "press": "gedrückt",
}


def _ereignis_dienst(hass: Any, domain: str, service: str, daten: dict[str, Any]) -> None:
    """Zeitleiste: jeder schaltende Dienstaufruf, lesbar („Pumpe Puffer 2: an“, „Bad: Temperatur 21 °C“)."""
    ereignisse = _ere()

    if domain in ("notify", "persistent_notification", "logbook", "recorder", "system_log"):
        return
    eids = daten.get("entity_id")
    eids = [eids] if isinstance(eids, str) else list(eids or [])
    namen = []
    for e in eids[:3]:
        st = hass.states.get(e) if hasattr(hass, "states") else None
        namen.append(str((st.attributes.get("friendly_name") if st else None) or e))
    wert = next((daten[k] for k in ("temperature", "value", "option", "hvac_mode", "position", "preset_mode") if k in daten), None)
    txt = f"{', '.join(namen) or domain}: {ERE_NAMEN.get(service, service)}" + (f" {wert}" if wert is not None else "")
    ereignisse.merken("schalten", txt, f"{domain}.{service}")


def _ere_daten() -> dict[str, Any]:
    ereignisse = _ere()

    return ereignisse.daten()


def _beob_daten() -> dict[str, Any]:
    from . import beobachten

    return beobachten.daten()


class Controller:
    """Läuft in Home Assistant und steuert Pumpen und Miner."""

    def __init__(
        self,
        hass: HomeAssistant,
        entities: Callable[[], dict[str, str]],
        settings: Callable[[], dict[str, Any]],
        notifier: Any,
    ) -> None:
        self.hass = hass
        self._entities = entities
        self._settings = settings
        self.notifier = notifier
        self.phase = "aus"  # aus, vorlauf, laeuft, nachlauf, notaus
        self.ziel = 0
        self.grund = "Startet …"
        self.status = "Startet …"
        self.heizbedarf = False
        self.ww = False
        self.vorheizen = False
        self.vorheiz_grund = ""
        self.notaus: str | None = None
        self.notaus_at = 0.0
        self.next_auto = 0.0
        self._task: asyncio.Task | None = None
        self._unsubs: list[Callable] = []
        self._sensor_bad_since: float | None = None
        self._pump_bad_since: float | None = None
        self._last_weather = 0.0
        self._last_suggest_check = 0.0
        self._pv_high_since: float | None = None
        self._mode_changed_at = 0.0
        self._last_suggest: dict[str, float] = {}
        self.netzwerk = Netzwerk(hass)
        self.ertrag: dict[str, Any] = {}
        self.lern = Abkuehlung()
        self.reicht: dict[str, Any] = {}
        self._store: Any = None
        self.speicher_ok = True
        self._netz_over_since: float | None = None
        self.test: Any = None
        self.labor = Labor(self)
        self._labor_saved = 0.0
        self.test_ergebnis: dict[str, Any] = {}
        self.fahrplan: dict[str, Any] = {}
        self._fahrplan_at = -1e9
        self._wetter_h: list[tuple[Any, float]] = []
        self._wetter_at = -1e9
        self.lotto: Any = None
        self.plan_stunden: dict[Any, dict[str, Any]] = {}
        self._pv_hist: list[tuple[float, float]] = []
        self.wolken = False
        self.abregel = False
        self._rang: list[str] = []
        self._rang_at = -1e9
        self.pool: Any = None
        self._jb_jahr = 0
        self._kamin_tipp_tag = ""
        from .energiemanager import Energiemanager

        self.em = Energiemanager(self)
        from .hand import Handbetrieb

        self.handb = Handbetrieb(self)
        from .kleinminer import Kleinminer

        self.km = Kleinminer(self)
        from .raeume import Raeume
        from .waermequellen import Waermequellen
        from .zuhause import Muell, Spardose, Wetter

        self.pv_platz: dict[str, Any] = {}
        from .kamin import KaminAssistent

        self.kamin = KaminAssistent(self)
        from .waechter import Waechter

        self.waechter = Waechter(self)
        from .haushalt import Haushalt

        self.haushalt = Haushalt(self)
        from .extras import Fuehlercheck, Stromfresser, Tagesbericht, UpdateCheck, Urlaub

        self.fuehler = Fuehlercheck(self)
        self.update = UpdateCheck(self)
        self.strom = Stromfresser(self)
        self.bericht = Tagesbericht(self)
        self.urlaub = Urlaub(self)
        from .extras2 import Extras2

        self.ex2 = Extras2(self)
        self.raeume = Raeume(self)
        self.wetter = Wetter(self)
        self.muell = Muell(self)
        self.spardose = Spardose(self)
        self.wq = Waermequellen(self)
        from .strategie import Strategie

        self.strat = Strategie(self)
        from .ki import Lernen
        from .hashmarkt import Hashmarkt
        from .saison import Saison
        from .vorschau import Vorschau
        from .notbetrieb import Notbetrieb
        from .flussbilanz import Flussbilanz
        from .ziele import Ziele
        from .haus import Haus
        from .ueberwachung import Wache
        from .notfall import Notfall
        from .heizopt import Heizopt
        from .sparen import Sparen
        from .akku import AkkuGesundheit
        from .kalender import Kalender
        from .archiv import Archiv

        self.ki = Lernen(self)
        from .geraete.manager import GeraeteManager, ha_umgebung

        def _netz_w() -> float | None:
            v = self.f("pv")  # + Einspeisung / − Bezug
            return -v if v is not None else None

        def _darf() -> bool:
            from . import beobachten

            return not beobachten.STATE.get("aktiv")

        self.geraete = GeraeteManager(ha_umgebung(hass, _netz_w, _darf))
        self.geraete.u.akku_soc = self.soc
        self.geraete.u.akku_lade_w = lambda: max(0.0, self.akku_w() or 0.0)
        from .energieplan import Energieplan

        self.eplan = Energieplan(self)
        from .notstrom import Notstrom

        self.notstrom = Notstrom(self)
        from .stromausfall import Stromausfall

        self.ausfall = Stromausfall(self)
        from .wtcheck import WtCheck

        self.wtcheck = WtCheck(self)
        from .effizienz import Effizienz

        self.effizienz = Effizienz(self)
        self.hashmarkt = Hashmarkt(self)
        self.saison = Saison(self)
        self.vorschau = Vorschau(self)
        self.notbetrieb = Notbetrieb(self)
        self.flussbilanz = Flussbilanz(self)
        self.ziele = Ziele(self)
        self.zentrale = Haus(self)
        self.wache = Wache(self)
        self.notfall = Notfall(self)
        self.heizopt = Heizopt(self)
        self.sparen = Sparen(self)
        self.akku = AkkuGesundheit(self)
        self.kalender = Kalender(self)
        self.archiv = Archiv(self)
        self._archiv_putz = -1e9
        self._wache_putz = -1e9
        self._ziele_at = -1e9
        self.warum_daten: dict[str, Any] = {}
        self.miner_will = True
        self.netzladen: dict[str, Any] = {}
        self._netzladen_an: bool | None = None
        self.pvcheck = None
        self._pvcheck_t = 0.0
        self.prognose = None
        self._prog_abruf = 0.0
        self._p14a_war = False
        self.spitze: dict[str, Any] = {}
        self.hv: dict[str, Any] = {}
        self.hv_diag: dict[str, Any] = {}
        self.ow_mem: dict[str, Any] = {}  # bewusst nicht gespeichert: nach Neustart sicherer Zustand (Öl frei)
        self.ow_status: dict[str, Any] = {}
        from .alltag import Alltag
        from .minergesundheit import MinerGesundheit

        self.alltag = Alltag(self)
        self.mgesund = MinerGesundheit()
        self._gestoppt_at = -1e9
        from .hauswaerme import Hauswaerme

        self.haus = Hauswaerme()
        self._haus_last: float | None = None
        self.rent: dict[str, Any] = {}
        self.heizvgl: dict[str, Any] = {}
        self._plan_key = ""
        self.preise: dict[Any, float] = {}
        self.preis_klasse: dict[Any, str] = {}
        self._preise_at = -1e9
        self._preise_quelle = ""
        self._preise_fehler = ""

    # ---------------------------------------------------------------- Lesen
    def ent(self, role: str) -> str | None:
        e = self._entities()
        if role in ("puffer_oben", "puffer_unten") and not self.hat_puffer():
            # Ohne Puffer: Vorlauf/Rücklauf des Heizkreises übernehmen die Rolle von Puffer oben/unten
            ersatz = {"puffer_oben": ("hk_vorlauf", "oel_vorlauf"), "puffer_unten": ("hk_ruecklauf", "oel_ruecklauf")}[role]
            return next((e.get(r) for r in ersatz if e.get(r)), None)
        return e.get(role)

    def hat_puffer(self) -> bool:
        try:
            return bool(float(self._settings().get("hat_puffer", 1)))
        except (TypeError, ValueError):
            return True

    def ausfall_wp_gesperrt(self) -> bool:
        a = getattr(self, "ausfall", None)
        return bool(a is not None and a.aktiv and float(self.cfg("ausfall_wp_sperren") if self.cfg("ausfall_wp_sperren") is not None else 1))

    def p14a_gedimmt(self) -> bool:
        cfg = self._settings()
        if not cfg.get("p14a_aktiv") or not self._entities().get("p14a_signal"):
            return False
        st = self.s("p14a_signal")
        if st in (None, "unavailable", "unknown"):
            return False
        an = self.on_or_pos("p14a_signal")
        return (not an) if cfg.get("p14a_invert") else an

    def hk_pumpe(self) -> bool | None:
        """Heizkreispumpe läuft? None = nicht zugeordnet."""
        if not self._entities().get("zirkpumpe"):
            return None
        st = self.s("zirkpumpe")
        if st in (None, "unavailable", "unknown"):
            return None
        return self.on_or_pos("zirkpumpe")

    def s(self, role: str) -> str | None:
        eid = self.ent(role)
        st = self.hass.states.get(eid) if eid else None
        return st.state if st else None

    PV_ROLLEN = ("pv_erzeugung", "pv2_erzeugung", "pv3_erzeugung", "pv4_erzeugung", "pv5_erzeugung")

    def f(self, role: str) -> float | None:
        v = _num(self.s(role))
        if v is not None and v < 0 and role in self.PV_ROLLEN:
            # PV kann nichts verbrauchen: negativ meldet z. B. ein Hybrid-Wechselrichter, der aus dem Netz den Akku lädt
            self._pv_negativ = (role, v, self.ent(role))
            return 0.0
        if v is not None and role in self.PV_ROLLEN and getattr(self, "_pv_negativ", None) and self._pv_negativ[0] == role:
            self._pv_negativ = None
        return v

    def nv(self, key: str) -> float:
        st = self.hass.states.get(NUMBER_ENTITY.format(key))
        v = _num(st.state) if st else None
        return v if v is not None else float(NUMBERS[key][1])

    def cfg(self, key: str) -> Any:
        return self._settings().get(key)

    async def einstellungen_setzen(self, werte: dict[str, Any]) -> None:
        """Einzelne Einstellungen ändern (z. B. aus dem Saison-Assistenten)."""
        entries = self.hass.config_entries.async_entries("s21_heizung")
        if not entries:
            return
        entry = entries[0]
        stored = {k: v for k, v in entry.options.items() if k != "_settings"} or dict(entry.data)
        neu = {**entry.options.get("_settings", {}), **werte}
        self.hass.config_entries.async_update_entry(entry, options={**stored, "_settings": neu})

    def mode(self) -> str:
        return self.s("steuerung") or "Hand"

    def ueberschuss(self) -> bool:
        st = self.hass.states.get(ANWENDUNG_ENTITY_ID)
        return bool(st and st.state == "Überschuss-Mining")

    def luft(self) -> bool:
        """Luftgekühlte Miner: kein Wasserkreis, keine Pumpen (nur im Überschuss-Mining)."""
        return self.ueberschuss() and str(self.cfg("kuehlung") or "hydro") == "luft"

    def kuehler(self) -> bool:
        """Wärme wird nicht genutzt: Kühlerbetrieb oder Überschuss-Mining."""
        return self.ueberschuss() or self.s("betriebsart") == "Kühler"

    def attr(self, role: str, name: str) -> Any:
        eid = self.ent(role)
        st = self.hass.states.get(eid) if eid else None
        return st.attributes.get(name) if st else None

    def on_or_pos(self, role: str) -> bool:
        st = self.s(role)
        v = _num(st)
        if v is not None:
            return v > 0
        return st in ("on", "open", "heat", "true")

    def kamin_an(self) -> bool:
        if not self.ent("kamin_pumpe") and not self.ent("kamin_temp") and not self.ent("kamin_heiss"):
            return False
        kt, kh, kk = self.f("kamin_temp"), self.f("kamin_heiss"), self.f("kamin_kalt")
        if self.ent("kamin_pumpe") and self.on_or_pos("kamin_pumpe"):
            return True
        if kt is not None and kt >= float(self.cfg("kamin_an_temp") or 45):
            return True
        return kh is not None and kk is not None and kh > kk + 3 and kh > 40

    SPEICHER = (("speicher_soc", "speicher_leistung", "speicher_kwh"), ("speicher2_soc", "speicher2_leistung", "speicher2_kwh"), ("speicher3_soc", "speicher3_leistung", "speicher3_kwh"),
                ("speicher4_soc", "speicher4_leistung", "speicher4_kwh"), ("speicher5_soc", "speicher5_leistung", "speicher5_kwh"))

    def akku_w(self) -> float | None:
        """Summe der Ladeleistung aller Speicher (W, Laden positiv)."""
        summe, da = 0.0, False
        for i, (_soc, rolle, _kwh) in enumerate(self.SPEICHER):
            v = self.f(rolle)
            if v is None:
                continue
            unit = (self.attr(rolle, "unit_of_measurement") or "W").lower()
            if unit == "kw":
                v *= 1000
            # je Speicher einstellbar: 1 = Sensor meldet Laden negativ (positiv = Abgabe ins Haus)
            summe += -v if self.cfg("speicher_vorzeichen" if i == 0 else f"speicher{i + 1}_vorzeichen") else v
            da = True
        return summe if da else None

    def soc(self) -> float | None:
        """Gemeinsamer Ladestand aller Speicher, gewichtet nach nutzbarer Kapazität."""
        summe, kap = 0.0, 0.0
        for rolle, _l, kwh_key in self.SPEICHER:
            v = self.f(rolle)
            if v is None:
                continue
            k = self._kap(rolle, kwh_key)
            summe += max(0.0, min(100.0, v)) * k
            kap += k
        return summe / kap if kap else None

    def _kap(self, soc_rolle: str, kwh_key: str) -> float:
        """Nutzbare kWh eines Speicher-Platzes: bei einem Gerät der Hauszentrale dessen Kapazität, sonst die Einstellung."""
        eid = str(self.ent(soc_rolle) or "")
        g = getattr(self, "geraete", None)
        if eid.startswith("sensor.hauszentrale_") and g is not None:
            x = g.geraete.get(eid[len("sensor.hauszentrale_"):].rsplit("_soc", 1)[0])
            if x is not None and float(x.cfg.get("kap_kwh") or 0) > 0:
                return float(x.cfg["kap_kwh"])
        return float(self.cfg(kwh_key) or 10)

    def speicher_kwh(self) -> float:
        return sum(self._kap(soc, kwh) for soc, _l, kwh in self.SPEICHER if self.ent(soc)) or float(self.cfg("speicher_kwh") or 10)

    def update_speicher(self) -> None:
        soc = self.soc()
        lo = float(self.cfg("speicher_min_soc") or 80)
        if soc is None:
            self.speicher_ok = True
        elif soc >= lo:
            self.speicher_ok = True
        elif soc < lo - float(self.cfg("speicher_hyst") or 5):
            self.speicher_ok = False

    # ---------------------------------------------------------------- Miner
    def miners(self) -> list[dict[str, str]]:
        """Alle eingerichteten Miner: Rollen für Schalter, Leistungsziel, Leistung, Hashrate, Wasser."""
        try:
            n = int(float(self.cfg("miner_anzahl") or 1))
        except (TypeError, ValueError):
            n = 1
        n = max(1, min(MAX_MINER, n))
        out = [{"nr": "1", "switch": "miner_switch", "limit": "power_limit", "leistung": "leistung", "hashrate": "hashrate"}]
        for k in range(2, n + 1):
            if self.ent(f"m{k}_switch"):
                out.append({"nr": str(k), "switch": f"m{k}_switch", "limit": f"m{k}_power_limit", "leistung": f"m{k}_leistung", "hashrate": f"m{k}_hashrate", "wasser": f"m{k}_wasser"})
        return out

    def miner_power(self, m: dict[str, str]) -> float:
        v = self.f(m["leistung"]) if self.ent(m["leistung"]) else None
        if v is not None:
            return max(0.0, v)
        return (self.f(m["limit"]) or 0.0) if self.s(m["switch"]) == "on" else 0.0

    def total_power(self) -> float:
        return sum(self.miner_power(m) for m in self.miners())

    def running(self) -> bool:
        return any(self.s(m["switch"]) == "on" for m in self.miners()) or self.total_power() > 200

    def water_temps(self) -> list[float | None]:
        """Pflicht-Fühler im Kühlkreis plus optionale Fühler weiterer Miner."""
        w = [self.f("wasser1"), self.f("wasser2")]
        w += [self.f(m["wasser"]) for m in self.miners() if m.get("wasser") and self.ent(m["wasser"])]
        return w

    def plan(self, total: float) -> list[int]:
        return plan(total, len(self.miners()), self.nv("min_watt"), min(self.nv("max_watt"), self.profil_max() or self.nv("max_watt")))

    def reihenfolge(self) -> list[dict[str, str]]:
        """Miner in Startreihenfolge: effizientester zuerst (stündlich neu bewertet), sonst wie eingerichtet."""
        ms = self.miners()
        if len(ms) < 2 or not self.cfg("rang_effizienz"):
            return ms
        if time.monotonic() - self._rang_at > 3600 or len(self._rang) != len(ms):
            self._rang_at = time.monotonic()

            def eff(m: dict[str, str]) -> float:
                rolle = "efficiency" if m["nr"] == "1" else f"m{m['nr']}_efficiency"
                v = self.f(rolle) if self.ent(rolle) else None
                return v if v and 5 < v < 80 else 999.0

            self._rang = [m["nr"] for m in sorted(ms, key=lambda m: (eff(m), int(m["nr"])))]
        nach = {m["nr"]: m for m in ms}
        return [nach[n] for n in self._rang if n in nach] + [m for m in ms if m["nr"] not in self._rang]

    async def apply_plan(self, total: float, stagger: bool = False) -> None:
        """Leistungsziele setzen und Miner ein-/ausschalten. Beim Start nacheinander mit Abstand."""
        started = False
        verteilung = self.plan(total)
        if self.ueberschuss():
            aktiv = sum(1 for m in self.miners() if self.s(m["switch"]) == "on")
            verteilung = stufen(total, len(self.miners()), self.nv("min_watt"), min(self.nv("max_watt"), self.profil_max() or self.nv("max_watt")), aktiv, float(self.cfg("ueb_stufe_hyst_w") or 0))
        for m, w in zip(self.reihenfolge(), verteilung):
            if w > 0:
                cur = self.f(m["limit"])
                if self.ent(m["limit"]) and (cur is None or abs(cur - w) >= 100 or self.s(m["switch"]) != "on"):
                    await self.call("number", "set_value", self.ent(m["limit"]), value=w)
                if self.s(m["switch"]) != "on":
                    if stagger and started:
                        await asyncio.sleep(float(self.cfg("miner_abstand_s") or 0))
                    await self.switch(m["switch"], True)
                    started = True
            elif self.s(m["switch"]) == "on":
                await self.switch(m["switch"], False)

    async def all_miners_off(self) -> None:
        for m in self.miners():
            await self.switch(m["switch"], False)

    # ---------------------------------------------------------------- Lebenszyklus
    @callback
    def start(self) -> None:
        self.stop()
        self.phase = "laeuft" if self.running() else "aus"
        self._unsubs.append(async_track_time_interval(self.hass, self._tick, TICK))
        watch = [self.ent(r) for r in ("wasser1", "wasser2", "miner_vl", "kuehlpumpe", "ww_temp") if self.ent(r)]
        watch += [self.ent(m["wasser"]) for m in self.miners() if m.get("wasser") and self.ent(m["wasser"])]
        if watch:
            self._unsubs.append(async_track_state_change_event(self.hass, watch, self._on_safety_change))
        self.next_auto = 0
        self.hass.async_create_task(self._tick(None))
        if hasattr(self.hass, "async_create_background_task"):
            self.geraete.starten(lambda coro: self.hass.async_create_background_task(coro, "hauszentrale_geraete"))
        else:
            self.geraete.starten(self.hass.async_create_task)

    @callback
    def stop(self) -> None:
        for teil in (self.wache, self.notfall, self.zentrale):
            try:
                teil.stop()
            except Exception:  # noqa: BLE001
                pass
        while self._unsubs:
            self._unsubs.pop()()
        if self._task and not self._task.done():
            self._task.cancel()
        self._task = None
        if getattr(self, "geraete", None) is not None:
            self.hass.async_create_task(self.geraete.stoppen())

    @callback
    def _on_safety_change(self, _event: Event) -> None:
        self.hass.async_create_task(self._safety_and_publish())

    async def _safety_and_publish(self) -> None:
        await self.safety()
        self.publish()

    async def _tick(self, _now: Any) -> None:
        from . import beobachten

        beobachten.STATE["aktiv"] = bool(self.cfg("beobachten"))
        try:
            beobachten.STATE["sicherheit"] = True  # Sicherheitsabschaltungen gelten immer – auch beim Beobachten
            try:
                await self.safety()
                self._pv_merken()
                await self.netz_guard()
                await self.p14a_guard()
                self.spitze_pruefen()
                if time.monotonic() - getattr(self, "_alltag_at", -1e9) >= 60:
                    self._alltag_at = time.monotonic()
                    try:
                        self.alltag.tick()
                        self.waechter_sensoren()
                        self.miner_gesundheit_tick()
                        self.hv_diag_tick()
                        self.hass.async_create_task(self.oelwp_tick())
                    except Exception:  # noqa: BLE001
                        _LOGGER.debug("Alltag/Wächter: Fehler", exc_info=True)
            finally:
                beobachten.STATE["sicherheit"] = False
            if beobachten.STATE["aktiv"] and time.monotonic() - getattr(self, "_beob_plan_at", -1e9) > 3600:
                self._beob_plan_at = time.monotonic()
                ep = getattr(self, "eplan", None)
                if ep is not None and getattr(ep, "plan", None):
                    beobachten.plan_merken(dt_util.now().date().isoformat(), (ep.plan or {}).get("ersparnis"))
                    self.save()
            try:
                await self.geraete.setzen(list(self.cfg("geraete") or []))
            except Exception:  # noqa: BLE001
                _LOGGER.warning("Geräte: Einstellungen fehlerhaft", exc_info=True)
            await self.em.tick()
            await self.handb.tick()
            self.handb.zaehlen()
            await self.km.tick()
            if self.modul("raeume"):
                await self.raeume.tick()
            if self.modul("haushalt"):
                await self.haushalt.tick()
            for _f in (self.fuehler.tick, self.strom.tick, self.bericht.tick):
                try:
                    _f()
                except Exception:  # noqa: BLE001
                    _LOGGER.debug("Hauszentrale: Extra fehlgeschlagen", exc_info=True)
            try:
                await self.ex2.tick()
            except Exception:  # noqa: BLE001
                pass
            try:
                await self.urlaub.tick()
            except Exception:  # noqa: BLE001
                pass
            self.hass.async_create_task(self.update.abrufen())
            self._selbsttest_tick()
            try:
                self.ki.tick()
            except Exception:  # noqa: BLE001
                _LOGGER.debug("Hauszentrale: Lernen fehlgeschlagen", exc_info=True)
            try:
                await self.hashmarkt.tick()
            except Exception:  # noqa: BLE001
                _LOGGER.debug("Hauszentrale: Hashmarkt fehlgeschlagen", exc_info=True)
            try:
                self.saison.tick()
            except Exception:  # noqa: BLE001
                _LOGGER.debug("Hauszentrale: Saison-Assistent fehlgeschlagen", exc_info=True)
            try:
                await self.sparen.tick()
            except Exception:  # noqa: BLE001
                _LOGGER.warning("Sparen/Lernen: Fehler", exc_info=True)
            try:
                await self.zentrale.tick()
            except Exception:  # noqa: BLE001
                _LOGGER.warning("Hauszentrale: Fehler", exc_info=True)
            try:
                self.wache.tick()
                self.notfall.tick()
                if time.monotonic() - self._wache_putz > 6 * 3600:
                    self._wache_putz = time.monotonic()
                    await self.wache.aufraeumen()
            except Exception:  # noqa: BLE001
                _LOGGER.warning("Überwachung: Fehler", exc_info=True)
            for name, f in (("Vorschau", self.vorschau.tick), ("Flussbilanz", self.flussbilanz.tick), ("Heizungs-Optimierer", self.heizopt.tick)):
                try:
                    f()
                except Exception:  # noqa: BLE001
                    _LOGGER.debug("Hauszentrale: %s fehlgeschlagen", name, exc_info=True)
            if time.monotonic() - self._ziele_at > 300:
                self._ziele_at = time.monotonic()
                try:
                    self.ziele.tick()
                except Exception:  # noqa: BLE001
                    _LOGGER.debug("Hauszentrale: Ziele fehlgeschlagen", exc_info=True)
            try:
                await self.strat.tick()
            except Exception:  # noqa: BLE001
                _LOGGER.warning("Hauszentrale: Strategie fehlgeschlagen", exc_info=True)
            await self.wq.wp_tick()
            await self.wq.frost_tick()
            for hol in (self.wetter.abrufen, *((self.muell.abrufen,) if self.modul("zuhause") else ()), *((self.spardose.abrufen,) if self.modul("mining") else ())):
                self.hass.async_create_task(hol())
            if self.modul("zuhause"):
                self.muell.tick_push()
            await self.netzladen_tick()
            try:
                await self.wq.ww_sonne_tick()
            except Exception:  # noqa: BLE001
                _LOGGER.debug("Warmwasser mit Sonne: Fehler", exc_info=True)
            try:
                self.effizienz.tick()
            except Exception:  # noqa: BLE001
                _LOGGER.debug("Effizienz: Fehler", exc_info=True)
            try:
                self.wtcheck.tick()
            except Exception:  # noqa: BLE001
                _LOGGER.debug("Wärmetauscher-Check: Fehler", exc_info=True)
            try:
                await self.notstrom.tick()
            except Exception:  # noqa: BLE001
                _LOGGER.debug("Notstrom: Fehler", exc_info=True)
            try:
                await self.ausfall.tick()
            except Exception:  # noqa: BLE001
                _LOGGER.debug("Stromausfall: Fehler", exc_info=True)
            try:
                await self.eplan.tick()
            except Exception:  # noqa: BLE001
                _LOGGER.warning("Energieplan: Fehler", exc_info=True)
            self.pvcheck_tick()
            for name, fn in (("Akku-Gesundheit", lambda: self.akku.tick(time.time(), dt_util.now().strftime("%Y-%m"))), ("Archiv", self.archiv.tick)):
                try:
                    fn()
                except Exception:  # noqa: BLE001
                    _LOGGER.debug("Hauszentrale: %s fehlgeschlagen", name, exc_info=True)
            if time.monotonic() - self._archiv_putz > 86400:
                self._archiv_putz = time.monotonic()
                self.hass.async_add_executor_job(self.archiv.aufraeumen)
            try:
                await self.kalender.tick()
            except Exception:  # noqa: BLE001
                _LOGGER.warning("Kalender: Fehler", exc_info=True)
            await self.prognose_tick()
            if not self.hat_puffer() and not self.kuehler() and self.hk_pumpe() is False and self.running() and self.mode() == "Automatik":
                self.next_auto = 0  # ohne Puffer: Heizkreis steht – sofort abschalten, nicht erst beim nächsten Takt
            if self.mode() == "Automatik" and not self.busy() and time.monotonic() >= self.next_auto:
                await self.auto()
            await self.weather()
            await self.suggest()
            await self.netzwerk.aktualisieren()
            self.calc_ertrag()
            self.learn()
            await self.preise_laden()
            await self.fahrplan_rechnen()
            if float(self.cfg("hv_aktiv") if self.cfg("hv_aktiv") is not None else 1):
                await self.hv_rechnen()
            vg = self.plan_um(dt_util.now())
            key = f"{(vg or {}).get('art')}|{(vg or {}).get('grund')}"
            if key != self._plan_key:
                self._plan_key = key
                self.next_auto = 0  # Fahrplan wechselt die Vorgabe: sofort neu regeln
            if self.lotto:
                await self.lotto.tick()
            if self.pool and await self.pool.abrufen(str(self.cfg("pool_token") or "")):
                self.save()
            self.jahresbericht()
            self.kamin_tipp()
            self.kamin.tick()
            self.waechter.tick()
            await self.labor.tick()
            if self.labor.geaendert and time.monotonic() - self._labor_saved > 300:
                self.labor.geaendert = False
                self._labor_saved = time.monotonic()
                self.save()
        except Exception:  # noqa: BLE001 – Regelung darf nie stehenbleiben
            _LOGGER.exception("Hauszentrale: Fehler in der Regelung")
        try:
            if self.status == "Startet …" and (self.mode() != "Automatik" or not self.hat_miner()):
                # Im Handbetrieb (oder ohne Miner) setzt auto() keinen Status – sonst stünde dauerhaft „Startet …“ da
                zeit = dt_util.now().strftime("%H:%M")
                self.status = self.grund = (f"Nur Heizung & Haus ({zeit})" if not self.hat_miner() else f"Handbetrieb – {'Miner läuft' if self.running() else 'Miner aus'} ({zeit})")
        except Exception:  # noqa: BLE001
            pass
        self.publish()

    def busy(self) -> bool:
        return bool(self._task and not self._task.done())

    # ---------------------------------------------------------------- Dienste
    async def dienst(self, domain: str, service: str, daten: dict[str, Any] | None = None, **kw: Any) -> Any:
        """Alle schaltenden Dienstaufrufe laufen hier durch – im Modus „Nur beobachten“ wird nur gemerkt."""
        from . import beobachten

        if beobachten.blockiert(domain, service, daten, bool(kw.get("return_response"))):
            return None
        eid = (daten or {}).get("entity_id")
        if not kw.get("return_response"):
            try:
                _ereignis_dienst(self.hass, domain, service, daten or {})
            except Exception:  # noqa: BLE001
                pass
        if domain in ("switch", "homeassistant") and isinstance(eid, str) and eid.startswith("switch.hauszentrale_") and service in ("turn_on", "turn_off"):
            await self.geraete.schalten(eid, service == "turn_on")  # direkt angebundenes Gerät
            return None
        return await self.hass.services.async_call(domain, service, daten, **kw)

    async def call(self, domain: str, service: str, entity_id: str | None, **data: Any) -> None:
        if not entity_id:
            return
        try:
            await self.dienst(domain, service, {"entity_id": entity_id, **data}, blocking=True)
        except Exception:  # noqa: BLE001
            _LOGGER.warning("Hauszentrale: %s.%s für %s fehlgeschlagen", domain, service, entity_id)

    async def switch(self, role: str, on: bool, zwang: bool = False) -> None:
        """Rolle schalten. Geräte im Handbetrieb nur, wenn die Sicherheit es verlangt (zwang)."""
        if self.handb.aktiv(role):
            if not zwang:
                return
            self.handb.zwang(role, on)
        eid = self.ent(role)
        if eid and eid.startswith("climate."):  # z. B. ha-foxair: Ein = Heizen, Aus = Off
            await self.call("climate", "set_hvac_mode", eid, hvac_mode="heat" if on else "off")
        elif eid:
            await self.call(eid.split(".")[0], "turn_on" if on else "turn_off", eid)

    def an_aus(self, role: str) -> bool | None:
        """Zustand einer Schalt-Rolle: True/False, None = nicht eingetragen oder nicht erreichbar (climate: alles außer off = an)."""
        eid = self.ent(role)
        st = self.hass.states.get(eid) if eid else None
        if st is None or st.state in ("unavailable", "unknown", ""):
            return None
        if eid.startswith("climate."):
            return st.state != "off"
        return st.state == "on"

    # ---------------------------------------------------------------- 8.1 · Öl & Wärmepumpe nach Puffer Mitte
    def oelwp_aktiv(self) -> bool:
        return bool(float(self.cfg("ow_aktiv") or 0))

    def oelwp_automatik(self) -> bool:
        from .const import OELWP_ENTITY_ID

        st = self.hass.states.get(OELWP_ENTITY_ID)
        return self.oelwp_aktiv() and (st is None or st.state != "Hand")

    def oelwp_zustand(self) -> dict[str, Any]:
        from .oelwp import mitte_aus

        puffer = []
        for o, m, u in (("puffer1_oben", "puffer1_mitte", "puffer1_unten"), ("puffer_oben", "puffer_mitte", "puffer_unten"), ("puffer3_oben", "", "puffer3_unten")):
            if self.ent(o) or self.ent(u) or (m and self.ent(m)):
                puffer.append({"oben": self.f(o) if self.ent(o) else None, "mitte": self.f(m) if m and self.ent(m) else None, "unten": self.f(u) if self.ent(u) else None})
        mitte, herkunft = mitte_aus(puffer)
        obens = [p["oben"] for p in puffer if p["oben"] is not None]
        untens = [p["unten"] for p in puffer if p["unten"] is not None]
        aussen = self.f("aussentemp") if self.ent("aussentemp") else None
        return {
            "mitte": mitte, "mitte_herkunft": herkunft, "puffer": puffer,
            "oben_max": max(obens) if obens else None, "unten_max": max(untens) if untens else None,
            "wp_ruecklauf": self.f("wp_ruecklauf") if self.ent("wp_ruecklauf") else None,
            "aussen": aussen, "wp_vorhanden": bool(self.ent("wp_freigabe")), "wp_an": self.an_aus("wp_freigabe"),
            "oel_vorhanden": bool(self.ent("oel_freigabe")), "oel_frei": self.an_aus("oel_freigabe"),
        }

    async def oelwp_tick(self, sofort: bool = False) -> None:
        """Jede Minute: entscheiden und schalten (nur in Automatik). Meldungen kommen auch im Handbetrieb."""
        from .oelwp import entscheiden

        if not self.oelwp_aktiv():
            return
        if not sofort and time.monotonic() - getattr(self, "_ow_at", -1e9) < 55:
            return
        self._ow_at = time.monotonic()
        z = self.oelwp_zustand()
        werte = {k: self.nv(k) for k in ("ow_wp_soll", "ow_wp_ein", "ow_wp_sperre", "ow_wp_max_unten", "ow_oel_ein", "ow_oel_aus", "ow_frost", "ow_wp_min", "ow_oel_min", "ow_heiss")}
        werte["ow_aussen_kalt"] = self.cfg("ow_aussen_kalt")
        werte["ow_fall_k"] = self.cfg("ow_fall_k")
        auto = self.oelwp_automatik()
        e = entscheiden(z, werte, self.ow_mem, time.time())
        self.ow_status = {"zeit": time.time(), "automatik": auto, **{k: v for k, v in z.items() if k != "puffer"}, "puffer": z["puffer"],
                          "ziel_wp": e["wp"], "ziel_oel": e["oel"], "gruende": e["gruende"], "haelt_nicht": e["haelt_nicht"], "wp_gesperrt": e["wp_gesperrt"]}
        if auto:
            if e["oel"] is not None and e["oel"] != z["oel_frei"]:
                await self.switch("oel_freigabe", e["oel"])
                _ere().merken("heizung", "Öl freigegeben" if e["oel"] else "Öl gesperrt", next((g for g in e["gruende"] if g.startswith("Öl")), ""), "oelwp")
            if e["wp"] is not None and e["wp"] != z["wp_an"] and z["wp_an"] is not None:
                await self.switch("wp_freigabe", e["wp"])
                _ere().merken("heizung", "Wärmepumpe ein" if e["wp"] else "Wärmepumpe aus", next((g for g in e["gruende"] if g.startswith("Wärmepumpe")), ""), "oelwp")
        for art, titel, text in e["meldungen"]:
            if art == "ow_oel" and not auto:
                continue
            if self.notifier:
                self.notifier._send(art, titel, text, [], force=True)

    def kuehler_pumpe(self) -> bool:
        """Kühlerbetrieb mit eigener Notkühler-Pumpe?"""
        return self.kuehler() and bool(self.ent("pumpe_kuehler"))

    def main_pump(self) -> str:
        """Die Pumpe, ohne die der Miner nicht laufen darf ("" = luftgekühlt, keine Pumpe)."""
        if self.luft():
            return ""
        return "pumpe_kuehler" if self.kuehler_pumpe() else "kuehlpumpe"

    def pumps(self) -> list[str]:
        """Pumpen der aktuellen Betriebsart: Puffer = Miner- + Wärmetauscher-Pumpe, Kühler = Notkühler-Pumpe."""
        if self.luft():
            return []
        if self.kuehler_pumpe():
            return ["pumpe_kuehler"]
        roles = ["kuehlpumpe"]
        if self.cfg("pumpe2_mit") and self.ent("pumpe2") and self.ent("pumpe2") != self.ent("kuehlpumpe"):
            roles.append("pumpe2")
        return roles

    def other_pumps(self) -> list[str]:
        """Pumpen der anderen Betriebsart – sollen aus sein."""
        if self.luft():
            return []
        alle = ["kuehlpumpe", "pumpe2", "pumpe_kuehler"] if self.ent("pumpe_kuehler") else []
        aktiv = {self.ent(p) for p in self.pumps()}
        return [p for p in alle if self.ent(p) and self.ent(p) not in aktiv and not (p == "pumpe2" and not self.cfg("pumpe2_aus"))]

    async def pumpen_umschalten(self) -> None:
        """Betriebsart gewechselt: erst die neuen Pumpen an, dann die alten aus."""
        for p in self.pumps():
            await self.switch(p, True)
        await asyncio.sleep(3)
        for p in self.other_pumps():
            await self.switch(p, False)
        self._pump_bad_since = None

    # ---------------------------------------------------------------- Ablauf Start / Stopp
    def run(self, coro: Any) -> None:
        if self._task and not self._task.done():
            self._task.cancel()
        self._task = self.hass.async_create_task(coro)

    async def sequence_start(self, watt: int) -> None:
        """Pumpen an (gleichzeitig oder nacheinander), Vorlauf abwarten, dann Miner an."""
        try:
            self.phase = "vorlauf"
            self.ziel = watt
            self.publish()
            pumps = self.pumps()
            for p in self.other_pumps():
                await self.switch(p, False)
            if self.cfg("pumpen_gleichzeitig"):
                await asyncio.gather(*(self.switch(p, True) for p in pumps))
            else:
                for n, p in enumerate(pumps):
                    if n:
                        await asyncio.sleep(float(self.cfg("pumpen_abstand_s") or 0))
                    await self.switch(p, True)
            if pumps:
                await asyncio.sleep(float(self.cfg("pumpen_vorlauf_s") or 0))
            if self.main_pump() and self.s(self.main_pump()) != "on":
                await self.trip("Notkühler-Pumpe startet nicht" if self.main_pump() == "pumpe_kuehler" else "Kühlerpumpe startet nicht")
                return
            self.phase = "laeuft"
            await self.apply_plan(watt, stagger=True)
        except asyncio.CancelledError:
            raise
        finally:
            self.publish()

    async def sequence_stop(self) -> None:
        """Miner aus, Pumpen nachlaufen lassen, dann aus."""
        try:
            await self.all_miners_off()
            self._gestoppt_at = time.monotonic()
            if self.luft():
                self.ziel = 0
                self.phase = "aus"
                return
            self.phase = "nachlauf"
            self.ziel = 0
            self.publish()
            await asyncio.sleep(float(self.cfg("pumpen_nachlauf_s") or 0))
            if self.running():
                return
            await self.switch("kuehlpumpe", False)
            if self.ent("pumpe2") and self.cfg("pumpe2_aus"):
                await self.switch("pumpe2", False)
            await self.switch("pumpe_kuehler", False)
            self.phase = "aus"
        except asyncio.CancelledError:
            raise
        finally:
            self.publish()

    async def set_power(self, watt: int) -> None:
        await self.apply_plan(watt)
        self.ziel = watt

    # ---------------------------------------------------------------- Handbetrieb
    async def hand_start(self, watt: int | None = None) -> str | None:
        """Start per Knopf. Gibt einen Grund zurück, wenn der Start abgelehnt wird."""
        w = [] if self.luft() else self.water_temps()
        if any(x is not None and x >= self.nv("wasser_max") - 2 for x in w):
            return "Wasser zu heiß – Start gesperrt"
        if self.luft() and self._luft_heiss() is not None:
            return "Miner zu heiß – Start gesperrt"
        mp = self.main_pump()
        if mp and self.handb.aktiv(mp) and self.s(mp) != "on":
            return "Die Kühlerpumpe steht auf Hand und ist aus – erst die Pumpe einschalten."
        self.notaus = None
        watt = int(watt or self.hand_watt())
        self.status = f"Hand: Start mit {watt} W ({dt_util.now().strftime('%H:%M')})"
        if self.running() and self.phase == "laeuft":
            await self.set_power(watt)
        else:
            self.run(self.sequence_start(watt))
        self.publish()
        return None

    async def hand_stop(self) -> None:
        if self.test_laeuft():
            self.test.abbrechen("Miner gestoppt")
        self.status = f"Hand: gestoppt ({dt_util.now().strftime('%H:%M')})"
        self.run(self.sequence_stop())
        self.publish()

    async def hand_power_changed(self) -> None:
        if self.mode() == "Hand" and self.phase == "laeuft":
            await self.set_power(self.hand_watt())
            self.publish()

    async def hand_beendet(self, rolle: str) -> None:
        """Gerät zurück auf Automatik: gleich in den Zustand bringen, den die Regelung will."""
        if rolle in self.pumps() and self.running():
            await self.switch(rolle, True)
        elif rolle in self.other_pumps() or (rolle in ("kuehlpumpe", "pumpe2", "pumpe_kuehler") and self.phase == "aus" and not self.running()):
            if not (rolle == "pumpe2" and not self.cfg("pumpe2_aus")):
                await self.switch(rolle, False)
        elif rolle == "ww_ventil" and self.ent("ww_ventil"):
            await self.switch("ww_ventil", self.ww)
        self.publish()

    # ---------------------------------------------------------------- Profile
    def profil(self) -> str:
        p = self.s("profil")
        return p if p in ("Eco", "Normal", "Turbo", "Auto") else "Normal"

    def profil_aktiv(self) -> str:
        p = self.profil()
        if p == "Auto":
            return auto_profil(self.f("puffer_oben"), self.nv("vorrang_unter"), self.f("pv"), self.kuehler(), dt_util.now().hour)
        return p

    def leise(self) -> bool:
        """Leise-Modus: zu festen Zeiten höchstens leise_w je Miner (z. B. nachts bei luftgekühlten Minern)."""
        if not self.cfg("leise_aktiv"):
            return False
        try:
            if self.zentrale.miner_frei():
                return False  # niemand zu Hause – der Miner stört keinen
        except Exception:  # noqa: BLE001
            pass
        von = float(self.cfg("leise_von") if self.cfg("leise_von") is not None else 22)
        bis = float(self.cfg("leise_bis") if self.cfg("leise_bis") is not None else 7)
        if von == bis:
            return True
        n = dt_util.now()
        h = n.hour + n.minute / 60
        return (von <= h < bis) if von < bis else (h >= von or h < bis)

    def _profil_w(self) -> tuple[float, float]:
        mx, hand = profil_watt(self.profil_aktiv(), self.nv("min_watt"), self.nv("max_watt"), float(self.cfg("eco_w") or 0), float(self.cfg("sweet_spot_w") or 0))
        if self.leise():
            cap = max(self.nv("min_watt"), float(self.cfg("leise_w") or 1500))
            mx = min(mx, cap)
            hand = min(hand, cap) if hand else cap
        return mx, hand

    def profil_max(self) -> float:
        return self._profil_w()[0]

    def profil_vorrang(self) -> float:
        p = self.profil_aktiv()
        n = len(self.miners())
        if p == "Turbo":
            return self.nv("max_watt") * n
        return min(self.nv("vorrang_watt"), self.profil_max() * n)

    def hand_watt(self) -> int:
        per = self._profil_w()[1]
        return int(per * len(self.miners())) if per else int(self.nv("hand_watt"))

    async def profil_changed(self) -> None:
        self.next_auto = 0
        if self.mode() == "Hand" and self.phase == "laeuft":
            await self.set_power(self.hand_watt())
            self.status = f"Hand: Profil {self.profil()} – {self.hand_watt()} W ({dt_util.now().strftime('%H:%M')})"
        elif self.mode() == "Automatik":
            await self.auto()
        self.publish()

    async def mode_changed(self) -> None:
        self.next_auto = 0
        self._mode_changed_at = time.monotonic()
        if self.phase in ("laeuft", "vorlauf", "nachlauf", "notaus"):
            await self.pumpen_umschalten()
        if self.mode() == "Automatik":
            await self.auto()
        self.publish()

    # ---------------------------------------------------------------- Sicherheit
    async def trip(self, reason: str) -> None:
        """Notaus: Miner sofort aus, Kühlerpumpe an."""
        if self._task and not self._task.done() and asyncio.current_task() is not self._task:
            self._task.cancel()
        if self.test_laeuft():
            self.test.abbrechen(f"Notaus: {reason}")
        first = self.notaus != reason or self.phase != "notaus"
        await self.all_miners_off()
        for p in self.pumps():
            await self.switch(p, True, zwang=True)
        self.phase = "notaus"
        self.ziel = 0
        if first:
            self.notaus = reason
            self.notaus_at = time.monotonic()
            self.status = f"NOTAUS – {reason} ({dt_util.now().strftime('%H:%M')})"
            _LOGGER.warning("Hauszentrale: Notaus – %s", reason)
        self.publish()

    def _luft_heiss(self) -> float | None:
        """Höchste Board-/Miner-Temperatur über der Grenze (luftgekühlt), sonst None."""
        grenze = float(self.cfg("luft_max_temp") or 85)
        rollen = ["avg_temp"] + [f"m{m['nr']}_avg_temp" for m in self.miners()[1:]]
        rollen += [f"board{b}_temp" for b in (1, 2, 3)]
        werte = [self.f(r) for r in rollen if self.ent(r)]
        heiss = [v for v in werte if v is not None and v >= grenze]
        return max(heiss) if heiss else None

    async def safety(self) -> None:
        now = time.monotonic()
        if self.luft():
            heiss = self._luft_heiss()
            if heiss is not None and self.running():
                await self.trip(f"Miner {heiss:.0f} °C über der Temperaturgrenze")
                return
            if self.notaus and self.phase == "notaus" and now - self.notaus_at > 600 and heiss is None and self.mode() == "Automatik":
                self.notaus = None
                self.phase = "aus"
                self.next_auto = 0
            return
        wmax = self.nv("wasser_max")
        w = [self.f("wasser1"), self.f("wasser2")]
        running = self.running()
        hot = [x for x in [*self.water_temps(), self.f("miner_vl") if self.ent("miner_vl") else None] if x is not None and x >= wmax]  # Miner-Vorlauf vor dem WT zählt mit
        if hot:
            await self.trip(f"Wasser {max(hot):.1f} °C über Notaus-Grenze".replace(".", ","))
            return
        if running and any(x is None for x in w):
            self._sensor_bad_since = self._sensor_bad_since or now
            if now - self._sensor_bad_since > 120:
                await self.trip("Wassertemperatur-Sensor nicht verfügbar")
                return
        else:
            self._sensor_bad_since = None
        mp = self.main_pump()
        name = "Notkühler-Pumpe" if mp == "pumpe_kuehler" else "Kühlerpumpe"
        pump = self.s(mp)
        if running and self.phase != "vorlauf" and pump != "on":
            self._pump_bad_since = self._pump_bad_since or now
            frist = 15 if now - self._mode_changed_at < 30 else 5
            if now - self._pump_bad_since >= frist or pump in OFF or pump is None:
                await self.trip(f"{name} aus, obwohl der Miner läuft" if pump == "off" else f"{name} nicht erreichbar")
                return
        else:
            self._pump_bad_since = None
        # Warmwasser-Grenze
        wwt = self.f("ww_temp")
        if wwt is not None and wwt >= float(self.cfg("ww_max") or 65) and self.s("ww_ventil") == "on":
            self.ww = False
            await self.switch("ww_ventil", False, zwang=True)
        # Notaus aufheben (Automatik) wenn Ursache weg und 10 min vergangen
        if self.notaus and self.phase == "notaus" and now - self.notaus_at > 600:
            ok = all(x is not None and x < wmax - 3 for x in w) and pump == "on"
            if ok and self.mode() == "Automatik":
                self.notaus = None
                self.phase = "aus"
                self.next_auto = 0

    # ---------------------------------------------------------------- Automatik
    def _pv_mittel(self) -> float | None:
        """PV-Überschuss inkl. Miner-Verbrauch über die letzten Minuten gemittelt (Überschuss-Mining)."""
        pv = self.f("pv")
        if pv is None:
            return None
        if not self.ueberschuss():
            return pv + self.abregel_bonus(pv)
        minuten = float(self.cfg("ueb_mittel_min") or 0)
        if minuten <= 0 or not self._pv_hist:
            return pv + self.abregel_bonus(pv)
        jetzt = time.monotonic()
        werte = [v for t, v in self._pv_hist if t >= jetzt - minuten * 60]
        if not werte:
            return pv + self.abregel_bonus(pv)
        basis = sum(werte) / len(werte)
        # Wolken: starke Schwankung in den letzten 10 min → vorsichtiges unteres Viertel statt Mittelwert
        self.wolken = False
        if self.cfg("ueb_wolken"):
            lang = sorted(v for t, v in self._pv_hist if t >= jetzt - 600)
            if len(lang) >= 12:
                mittel = sum(lang) / len(lang)
                if mittel > self.nv("min_watt") and (lang[-1] - lang[0]) > 0.4 * mittel:
                    basis = min(basis, lang[len(lang) // 4])
                    self.wolken = True
        # Einspeisegrenze: steht die Einspeisung am Limit, wird PV abgeregelt – Miner darf sich herantasten
        basis += self.abregel_bonus(pv)
        return basis - self.total_power()

    def einspeise_grenze(self) -> float | None:
        """Einspeisegrenze in W: feste Watt, % der Anlage (z. B. 60/70 %) oder Nulleinspeisung; None = keine."""
        art = str(self.cfg("einspeise_art") or ("watt" if float(self.cfg("einspeise_limit_w") or 0) > 0 else "keine"))
        if art == "null":
            return 0.0
        if art == "prozent":
            kwp = sum(f["kwp"] for f in self.pv_flaechen())
            return kwp * 1000 * float(self.cfg("einspeise_pct") or 70) / 100 if kwp > 0 else None
        if art == "watt":
            w = float(self.cfg("einspeise_limit_w") or 0)
            return w if w > 0 else None
        return None

    def abregel_bonus(self, pv: float) -> float:
        """Steht die Einspeisung an der Grenze, regelt der Wechselrichter ab – der Miner tastet sich schrittweise
        an die tatsächlich verfügbare Leistung heran. Bezug aus dem Netz nimmt den Bonus sofort zurück."""
        self.abregel = False
        grenze = self.einspeise_grenze()
        if grenze is None:
            self._probe = 0.0
            return 0.0
        jetzt = time.monotonic()
        dt = min(60.0, jetzt - getattr(self, "_probe_t", jetzt))
        self._probe_t = jetzt
        schritt = float(self.cfg("ueb_probe_w") or 500)  # W je Minute
        probe = getattr(self, "_probe", 0.0)
        if pv < -100:  # Netzbezug: zu weit
            probe = max(0.0, probe - max(-pv, schritt))
        elif pv >= grenze - 150:  # an der Grenze → mehr wäre da
            probe += schritt * dt / 60
        elif pv < grenze - 400:  # deutlich unter der Grenze: es wird nicht mehr abgeregelt
            probe = max(0.0, probe - schritt * dt / 60)
        # Obergrenze: was die Prognose gerade hergibt, sonst die Miner-Leistung
        deckel = self.profil_max() * max(1, len(self.miners()))
        try:
            st = self.prognose.stunden() if getattr(self, "prognose", None) and self.prognose.roh else {}
            jetzt_h = int(time.time()) // 3600 * 3600
            fc = st.get(jetzt_h)
            if fc is not None and self.ent("pv_erzeugung"):
                erz = self.f("pv_erzeugung") or 0.0
                deckel = min(deckel, max(0.0, fc - erz + 300))
        except Exception:  # noqa: BLE001
            pass
        self._probe = max(0.0, min(probe, deckel))
        self.abregel = self._probe > 50
        return self._probe

    def _pv_merken(self) -> None:
        pv = self.f("pv")
        now = time.monotonic()
        if pv is not None:
            self._pv_hist.append((now, pv + self.total_power()))
        while self._pv_hist and now - self._pv_hist[0][0] > 1800:
            self._pv_hist.pop(0)

    def akku_spaeter(self) -> bool:
        """Überschuss-Mining: Akku darf später laden, wenn die PV-Prognose ihn heute sicher noch füllt."""
        if not (self.ueberschuss() and self.cfg("ueb_akku_prognose") and self.cfg("speicher_prio")):
            return False
        soc, rest = self.soc(), self.prog("rest")
        if soc is None or rest is None or dt_util.now().hour >= 14:
            return False
        brauch = max(0.0, 100 - soc) / 100 * self.speicher_kwh()
        sonne_h = max(1.0, 17 - dt_util.now().hour)
        haus = float(self.cfg("grundlast_w") or 400) / 1000 * sonne_h
        return rest - haus >= brauch * 1.5 + 2

    def einspeise_lohnt(self) -> bool:
        """Überschuss-Mining: bringt Einspeisen gerade mehr als Mining?"""
        if not self.ueberschuss() or not self.cfg("ueb_vergleich") or not self.rent:
            return False
        return float(self.cfg("einspeiseverguetung") or 0) * 100 > float(self.rent.get("mining_ct") or 0)

    def inputs(self) -> dict[str, Any]:
        """Eingangsgrößen der Regel – mit Notbetrieb (Sensor-Ausfall) und Ziel-Autopilot."""
        i = self._inputs_roh()
        try:
            i = self.notbetrieb.anpassen(i)
        except Exception:  # noqa: BLE001
            _LOGGER.debug("Notbetrieb: Fehler", exc_info=True)
        try:
            i = self.ziele.anpassen(i)
        except Exception:  # noqa: BLE001
            _LOGGER.debug("Ziele: Fehler", exc_info=True)
        return i

    def _inputs_roh(self) -> dict[str, Any]:
        cfg = self._settings()
        return {
            "ueberschuss": self.ueberschuss(),
            "luft": self.luft(),
            "einspeise_lohnt": self.einspeise_lohnt(),
            "einspeise_ct": float(cfg.get("einspeiseverguetung") or 0) * 100,
            "mining_ct": float((self.rent or {}).get("mining_ct") or 0),
            "oben": self.f("puffer_oben"),
            "unten": self.f("puffer_unten"),
            "w1": self.f("wasser1"),
            "w2": self._w2(),
            "pv": (lambda v: None if v is None else v + self.ex2.neg_bonus() - self.strat.reserve_w())(self._pv_mittel()),
            "raum_drossel": (
                (self.f("aufstell_temp"), float(cfg.get("aufstell_ab") or 32), float(cfg.get("aufstell_bis") or 40))
                if self.ent("aufstell_temp") and float(cfg.get("aufstell_aktiv", 1) or 0) and self.f("aufstell_temp") is not None
                else None
            ),
            "negativ": self.ex2.neg,
            "miner_w": self.total_power(),
            "minw": self.nv("min_watt"),
            "maxw": self.profil_max() * len(self.miners()),
            "aus": self.nv("puffer_aus") - max(self.wq.st_platz_k(), self.pv_platz_k()),
            "ein": self.nv("puffer_ein"),
            "vor_unter": self.nv("vorrang_unter"),
            "vor_w": self.profil_vorrang(),
            "wmax": self.nv("wasser_max"),
            "schwelle": self.nv("prognose_schwelle"),
            "prognose": self.prog("rest"),
            "modus": self.s("modus"),
            "kuehler": self.kuehler(),
            "ww_aktiv": bool(cfg.get("ww_aktiv")),
            "ww_moeglich": bool(self.ent("ww_ventil")),
            "ww_temp": self.f("ww_temp"),
            "ww_soll": self.haushalt.ww_soll(self.urlaub.ww_soll(self.nv("ww_soll"))),
            "ww_hyst": float(cfg.get("ww_hyst") or 5),
            "vorheizen": self.vorheizen,
            "vorheiz_plus": float(cfg.get("vorheiz_plus") or 0),
            "speicher_aktiv": bool(cfg.get("speicher_prio")) and any(self.ent(r) for r, _l, _k in self.SPEICHER),
            "speicher_ok": self.speicher_ok or self.akku_spaeter(),
            "speicher_umleiten": bool(cfg.get("speicher_umleiten")) or self.akku_spaeter(),
            "akku_spaeter": self.akku_spaeter() and not self.speicher_ok,
            "wolken": self.wolken,
            "abregel": self.abregel,
            "soc": self.soc(),
            "akku_w": self.akku_w(),
            "netz_max": float(cfg.get("netz_max_w") or 0),
            "kamin_stop": bool(cfg.get("kamin_stoppt_miner")) and bool(cfg.get("kamin_aktiv")),
            "preis": self.preis_um(dt_util.now()),
            "preis_modus": self.preis_modus_um(dt_util.now()),
            "plan": self.plan_um(dt_util.now()),
            "kamin_an": self.kamin_an(),
            "sweet_w": float(cfg.get("sweet_spot_w") or 0),
            "effizienz": bool(cfg.get("effizienz_aktiv")) and self.profil_aktiv() != "Turbo",
            "ohne_puffer": not self.hat_puffer() and not self.ueberschuss(),
            "pv_zuteilung": self.em.miner_w if self.cfg("em_aktiv") else None,
            "hk_pumpe": self.hk_pumpe(),
            "p14a_w": max(0.0, float(cfg.get("p14a_limit_w") or 4200) - (self.geraete.p14a_verbrauch() if getattr(self, "geraete", None) is not None else 0.0)) if self.p14a_gedimmt() else None,
            "drossel": bool(cfg.get("drossel_aktiv")),
            "drossel_temp": (
                max([x for x in (self.f("wasser1"), self._w2()) if x is not None], default=None)
                if str(cfg.get("drossel_quelle") or "wasser") == "wasser"
                else self.f("puffer_unten")
            ),
            "drossel_ab": float(cfg.get("drossel_ab") or 60),
            "drossel_bis": float(cfg.get("drossel_bis") or 66),
        }

    def _w2(self) -> float | None:
        w2 = self.f("wasser2")
        extra = [x for x in self.water_temps()[2:] if x is not None]
        return max([w2, *extra]) if w2 is not None and extra else w2

    def hat_miner(self) -> bool:
        """Gibt es überhaupt einen Miner? (Einstellung „hat_miner“ – ohne Miner nur Heizung/Hauszentrale)"""
        v = self.cfg("hat_miner")
        return v is None or bool(float(v))

    async def auto(self) -> None:
        takt = self.cfg("ueb_intervall_min") if self.ueberschuss() else self.cfg("regel_intervall_min")
        self.next_auto = time.monotonic() + 60 * float(takt or (1 if self.ueberschuss() else 10))
        if not self.hat_miner():
            self.grund = "Kein Miner – Hauszentrale regelt Heizung, Räume und Haus"
            self.status = f"Nur Heizung ({dt_util.now().strftime('%H:%M')})"
            self.miner_will = False
            return
        if self.notaus or self.test_laeuft():
            return
        if getattr(self, "ausfall", None) is not None and self.ausfall.aktiv:
            self.grund = "Stromausfall – Speicher versorgt das Haus, Miner bleibt aus"
            self.status = f"⚡ Stromausfall ({dt_util.now().strftime('%H:%M')})"
            self.miner_will = False
            if self.running():
                self.run(self.sequence_stop())
            return
        self.update_speicher()
        if self.cfg("em_aktiv"):
            self.em.berechnen()
        i_warum = self.inputs()
        d = decide(i_warum, self.heizbedarf, self.ww)
        self.warum_daten = {"i": i_warum, "d": d, "t": time.time()}
        self.miner_will = bool(d.get("bedarf"))
        self.heizbedarf = d["heizbedarf"]
        if d["ww"] != self.ww or (self.ent("ww_ventil") and (self.s("ww_ventil") == "on") != d["ww"]):
            await self.switch("ww_ventil", d["ww"])
        self.ww = d["ww"]
        self.grund = d["grund"]
        self.status = f"{d['watt']} W – {d['grund']} ({dt_util.now().strftime('%H:%M')})"
        mp = self.main_pump()
        if d["watt"] > 0 and mp and self.handb.aktiv(mp) and self.s(mp) != "on":
            name = "Notkühler-Pumpe" if mp == "pumpe_kuehler" else "Kühlerpumpe"
            self.grund = f"Handbetrieb: {name} aus – Miner bleibt aus"
            self.status = f"{self.grund} ({dt_util.now().strftime('%H:%M')})"
            if self.running():
                self.run(self.sequence_stop())
            return
        if d["watt"] > 0:
            if self.ueberschuss() and not self.running():
                pause = float(self.cfg("ueb_pause_min") or 0) * 60 - (time.monotonic() - self._gestoppt_at)
                if pause > 0:
                    self.status = f"Pause nach Stopp – Start in {pause / 60:.0f} min ({dt_util.now().strftime('%H:%M')})"
                    self.next_auto = min(self.next_auto, time.monotonic() + pause + 1)
                    return
            if self.phase in ("aus", "nachlauf") or not self.running():
                if not self.busy() or self.phase == "nachlauf":
                    self.run(self.sequence_start(d["watt"]))
            elif self.phase == "laeuft":
                await self.set_power(d["watt"])
        elif self.phase in ("laeuft", "vorlauf") or self.running():
            self.run(self.sequence_stop())

    # ---------------------------------------------------------------- Vorheizen nach Wetter
    async def weather(self) -> None:
        if time.monotonic() - self._last_weather < 3600 and self._last_weather:
            return
        self._last_weather = time.monotonic()
        cfg = self._settings()
        if not cfg.get("vorheiz_aktiv"):
            self.vorheizen, self.vorheiz_grund = False, ""
            return
        reasons = []
        wid = self.ent("wetter")
        if wid:
            temps: list[float] = []
            for kind in ("hourly", "daily"):
                try:
                    resp = await self.dienst(
                        "weather", "get_forecasts", {"entity_id": wid, "type": kind}, blocking=True, return_response=True
                    )
                except Exception:  # noqa: BLE001
                    continue
                fc = (resp or {}).get(wid, {}).get("forecast", [])
                horizon = dt_util.now() + timedelta(hours=18)
                for item in fc:
                    t = dt_util.parse_datetime(str(item.get("datetime", "")))
                    if t and t <= horizon:
                        for key in ("templow", "temperature"):
                            v = _num(item.get(key))
                            if v is not None:
                                temps.append(v)
                if temps:
                    break
            if temps and min(temps) <= float(cfg.get("vorheiz_temp") or 0):
                reasons.append(f"kalte Nacht ({min(temps):.0f} °C)")
        morgen = self.prog("morgen")
        if morgen is not None and morgen < float(cfg.get("vorheiz_pv") or 0):
            reasons.append(f"wenig Sonne morgen ({morgen:.0f} kWh)")
        hour = dt_util.now().hour
        self.vorheizen = bool(reasons) and 8 <= hour < 18
        self.vorheiz_grund = ", ".join(reasons)

    # ---------------------------------------------------------------- Dynamischer Strompreis
    async def preise_laden(self, sofort: bool = False) -> None:
        if not sofort and time.monotonic() - self._preise_at < 900:
            return
        self._preise_at = time.monotonic()
        from .tarif import aus_attributen, einordnen, je_stunde

        cfg0 = self._settings()
        if self.dyn_tarif() and str(cfg0.get("tarif_quelle") or "sensor") in ("boerse", "awattar", "tibber"):
            from homeassistant.helpers.aiohttp_client import async_get_clientsession

            from . import tarife

            try:
                neu, quelle = await tarife.abrufen(async_get_clientsession(self.hass), cfg0, dt_util.now(), dt_util.as_local, dt_util.parse_datetime)
                if neu:
                    self.preise = neu
                    self._preise_quelle = quelle
                    self._preise_fehler = ""
            except Exception as err:  # noqa: BLE001
                self._preise_fehler = f"Strompreise nicht abrufbar: {err}"
                self._preise_at = time.monotonic() - 600  # in 5 min erneut
                _LOGGER.warning("Hauszentrale: %s", self._preise_fehler)
            self.calc_rentabel()
            self.preis_klasse = einordnen(self.preise, *self._schwellen())
            return

        eid = self.ent("strompreis_dyn") if self.dyn_tarif() else None
        st = self.hass.states.get(eid) if eid else None
        if not st:
            self.preise, self.preis_klasse, self._preise_quelle = {}, {}, ""
            return
        parse = lambda x: dt_util.parse_datetime(x)  # noqa: E731
        werte = aus_attributen(dict(st.attributes), parse)
        quelle = "Attribute"
        if not werte and self.hass.services.has_service("tibber", "get_prices"):
            try:
                heute = dt_util.start_of_local_day()
                resp = await self.dienst(
                    "tibber", "get_prices",
                    {"start": heute.isoformat(), "end": (heute + timedelta(days=2)).isoformat()},
                    blocking=True, return_response=True,
                )
                homes = (resp or {}).get("prices") or {}
                liste = next(iter(homes.values()), []) if isinstance(homes, dict) else []
                werte = aus_attributen({"prices": liste, "unit_of_measurement": st.attributes.get("unit_of_measurement", "")}, parse)
                quelle = "Tibber"
            except Exception:  # noqa: BLE001
                _LOGGER.debug("Hauszentrale: tibber.get_prices fehlgeschlagen", exc_info=True)
        self.preise = je_stunde(werte, dt_util.as_local)
        cfg = self._settings()
        if cfg.get("tarif_netto"):
            auf = float(cfg.get("tarif_aufschlag_ct") or 0) / 100
            self.preise = {k: v + auf for k, v in self.preise.items()}
        self.calc_rentabel()
        self.preis_klasse = einordnen(self.preise, *self._schwellen())
        self._preise_quelle = quelle if self.preise else ""

    def _stunde(self, t: Any) -> Any:
        return dt_util.as_local(t).replace(minute=0, second=0, microsecond=0)

    def preis_um(self, t: Any) -> float | None:
        p = self.preise.get(self._stunde(t))
        if p is None and t is not None and self.dyn_tarif() and abs((dt_util.now() - t).total_seconds()) < 3600:
            # aktuelle Stunde fehlt in der Liste: Zustand des Sensors
            v = self.f("strompreis_dyn")
            if v is not None:
                from .tarif import nach_eur_kwh

                p = nach_eur_kwh([(t, v, "value")], str(self.attr("strompreis_dyn", "unit_of_measurement") or ""))[0][1]
                if self.cfg("tarif_netto"):
                    p += float(self.cfg("tarif_aufschlag_ct") or 0) / 100
        return p

    def preis_modus_um(self, t: Any) -> str:
        rent = bool(self.cfg("rentabel_steuern")) and bool(self.rent)
        if not self.cfg("dyn_steuern") and not rent:
            return ""
        if not self.preise:
            if rent:  # fester Tarif: Netzstrom nur, wenn er günstiger heizt als Öl/Holz
                ct = self.aktueller_preis() * 100
                return "billig" if ct < self.rent["grenze_kuehler_ct"] else "teuer" if ct >= self.rent["grenze_ct"] else ""
            return ""
        return self.preis_klasse.get(self._stunde(t), "")

    def _fp_cfg(self) -> dict[str, Any]:
        """Einstellungen für den Fahrplan – mit „Puffer-Soll nach Heizkurve“ die gelernte Vorlauftemperatur + 3 K."""
        cfg = self._settings()
        if cfg.get("hk_auto") and getattr(self, "raeume", None):
            soll = self.raeume.puffer_soll()
            if soll is not None:
                cfg = {**cfg, "fp_soll_tag": soll, "fp_soll_nacht": max(30.0, soll - 3)}
        return cfg

    def dyn_tarif(self) -> bool:
        """Dynamischer Tarif (Strombörse) gewählt? Bei Festpreis bleibt der Preis-Sensor unbeachtet."""
        art = str(self.cfg("tarif_art") or "")
        if art in ("fest", "dynamisch"):
            return art == "dynamisch"
        # nicht ausdrücklich gewählt: nur dynamisch, wenn die Börsen-Steuerung auch eingeschaltet ist
        return bool(self.ent("strompreis_dyn")) and bool(self.cfg("dyn_steuern"))

    def festpreis(self) -> float:
        """Fester Strompreis in €/kWh. Wer versehentlich Cent einträgt (z. B. 30), bekommt trotzdem 0,30 €."""
        try:
            v = float(self.cfg("strompreis") or 0)
        except (TypeError, ValueError):
            return 0.0
        return _eur_kwh(v)

    def m3_delta(self, t: Any) -> float:
        """§14a Modul 3: Netzentgelt-Abweichung – bei selbst geholten Börsenpreisen ist sie schon drin."""
        cfg = self._settings()
        if self.dyn_tarif() and str(cfg.get("tarif_quelle") or "sensor") in ("boerse", "awattar", "tibber") and getattr(self, "_preise_quelle", ""):
            return 0.0
        from .tarife import m3_delta

        return m3_delta(cfg.get("netz_m3") or {}, dt_util.as_local(t))

    def aktueller_preis(self) -> float:
        p = self.preis_um(dt_util.now()) if self.ent("strompreis_dyn") and self.dyn_tarif() else None
        return (p if p is not None else self.festpreis()) + self.m3_delta(dt_util.now())

    # ---------------------------------------------------------------- Fahrplan heute/morgen
    async def _wetter_stunden(self) -> None:
        if time.monotonic() - self._wetter_at < 3600:
            return
        self._wetter_at = time.monotonic()
        wid = self.ent("wetter")
        if not wid:
            self._wetter_h = []
            return
        try:
            resp = await self.dienst(
                "weather", "get_forecasts", {"entity_id": wid, "type": "hourly"}, blocking=True, return_response=True
            )
        except Exception:  # noqa: BLE001
            return
        out = []
        for item in (resp or {}).get(wid, {}).get("forecast", []) or []:
            t = dt_util.parse_datetime(str(item.get("datetime", "")))
            v = _num(item.get("temperature"))
            if t and v is not None:
                out.append((dt_util.as_local(t), v))
        self._wetter_h = out

    def _temp_um(self, t: Any) -> float | None:
        if self._wetter_h:
            best = min(self._wetter_h, key=lambda x: abs((x[0] - t).total_seconds()))
            if abs((best[0] - t).total_seconds()) <= 3 * 3600:
                return best[1]
        return self.aussen()

    def _sonne(self) -> dict[str, tuple[float, float]]:
        st = self.hass.states.get("sun.sun")
        if not st:
            return {}
        auf = dt_util.parse_datetime(str(st.attributes.get("next_rising", "")))
        unter = dt_util.parse_datetime(str(st.attributes.get("next_setting", "")))
        if not auf or not unter:
            return {}
        a, u = dt_util.as_local(auf), dt_util.as_local(unter)
        ha, hu = a.hour + a.minute / 60, u.hour + u.minute / 60
        heute = dt_util.now().date()
        return {heute.isoformat(): (ha, hu), (heute + timedelta(days=1)).isoformat(): (ha, hu)}

    async def fahrplan_rechnen(self, sofort: bool = False) -> None:
        if not sofort and time.monotonic() - self._fahrplan_at < 900:
            return
        self._fahrplan_at = time.monotonic()
        from .fahrplan import simulieren

        await self._wetter_stunden()
        cfg = self._fp_cfg()
        liter = float(cfg.get("puffer_liter") or 1000)
        from . import planer

        basis = self.inputs()
        maxw = float(basis["maxw"])
        festpreis = self.festpreis()
        strategie = str(cfg.get("fp_strategie") or "regelung")
        jetzt = dt_util.now()

        def sim(plan_fn: Any) -> dict[str, Any]:
            return simulieren(
                jetzt,
                decide,
                basis,
                self.heizbedarf,
                self.prog("rest"),
                self.prog("morgen"),
                self._temp_um,
                self.rate_k_h,
                liter * 1.163,
                float(cfg.get("grundlast_w") or 400),
                float(cfg.get("puffer_min_nutz") or 35),
                float(cfg.get("wasseranteil") or 90) / 100,
                self._sonne(),
                preis=self.preis_um if self.preise else None,
                preis_modus=self.preis_modus_um,
                festpreis=festpreis,
                plan=plan_fn,
                soll=(lambda t: planer.soll_um(cfg, t)) if strategie in ("boerse", "waerme") else None,
            )

        try:
            if self.ueberschuss():
                mct = float((self.rent or {}).get("mining_ct") or 0)
                self.plan_stunden = {}
                self.fahrplan = sim(lambda t: planer.ueberschuss_vorgabe(cfg, t, maxw, self.preis_um(t) if self.preise else None, mct))
            elif strategie == "boerse":
                stunden = []
                h = planer.stunde(jetzt)
                ende = dt_util.start_of_local_day() + timedelta(days=2)
                while h < ende:
                    stunden.append(h)
                    h += timedelta(hours=1)
                preis = (lambda t: self.preis_um(t)) if self.preise else (lambda t: None)
                billig, _, _ = self._schwellen()
                self.plan_stunden, self.fahrplan = planer.boerse(
                    sim, stunden, {**cfg, "dyn_billig_ct": billig}, preis, festpreis, maxw, self.nv("puffer_aus"), float(basis["minw"])
                )
            elif strategie == "regelung":
                self.plan_stunden = {}
                self.fahrplan = sim(None)
            else:
                self.plan_stunden = {}
                self.fahrplan = sim(lambda t: planer.vorgabe(cfg, t, maxw))
            self.fahrplan["modus"] = self.mode()
            self.fahrplan["strategie"] = strategie
            self.fahrplan["anwendung"] = "ueberschuss" if self.ueberschuss() else "heizung"
            self.fahrplan["einspeise_ct"] = float(cfg.get("einspeiseverguetung") or 0) * 100
        except Exception:  # noqa: BLE001
            _LOGGER.exception("Hauszentrale: Fahrplan konnte nicht gerechnet werden")
            self.fahrplan = {"ok": False, "grund": "Fehler beim Rechnen"}

    def plan_um(self, t: Any) -> dict[str, Any] | None:
        """Vorgabe des Fahrplans für jetzt (None = normale Regelung)."""
        from . import planer

        cfg = self._fp_cfg()
        strategie = str(cfg.get("fp_strategie") or "regelung")
        hvj = self.hv_jetzt() if abs((dt_util.as_local(t) - dt_util.now()).total_seconds()) < 3600 else None
        if hvj is not None and float(self.profil_max() * len(self.miners())) > 0:
            if hvj["miner_anteil"] > 0:
                w = float(self.profil_max() * len(self.miners())) * hvj["miner_anteil"]
                return {"art": "fix", "watt": w, "grund": f"Hausverstand: Miner {w:.0f} W (gemeinsamer Plan)"}
            return {"art": "pv", "grund": "Hausverstand: Miner nur bei echtem PV-Überschuss"}
        if self.ueberschuss():
            mct = float((self.rent or {}).get("mining_ct") or 0)
            return planer.ueberschuss_vorgabe(cfg, dt_util.as_local(t), self.profil_max() * len(self.miners()), self.preis_um(t) if self.preise else None, mct)
        if strategie == "regelung":
            return None
        if strategie == "boerse":
            return self.plan_stunden.get(planer.stunde(dt_util.as_local(t))) or {"art": "pv", "grund": "Fahrplan Börse: PV-Überschuss"}
        return planer.vorgabe(cfg, dt_util.as_local(t), self.profil_max() * len(self.miners()))

    # ---------------------------------------------------------------- Hinweis Hähne umstellen
    async def suggest(self) -> None:
        now = time.monotonic()
        if now - self._last_suggest_check < 300:
            return
        self._last_suggest_check = now
        if not self.cfg("push_haehne") or not self.notifier or self.ueberschuss():
            return
        pv = self.f("pv") or 0
        prog = self.prog("rest")
        if not self.kuehler():
            full = not self.heizbedarf and not self.ww and (self.f("puffer_unten") or 0) >= self.nv("puffer_aus") - 1
            if full and pv > 1500:
                self._pv_high_since = self._pv_high_since or now
                if now - self._pv_high_since > 1800 and (prog is None or prog >= 3):
                    self._suggest(
                        "kuehler",
                        "☀️ Puffer voll – auf Kühler umstellen?",
                        f"Puffer ist voll, gerade {pv:.0f} W Überschuss" + (f", heute noch ca. {prog:.0f} kWh" if prog else "") + ". Hähne auf Kühler stellen und hier bestätigen.",
                        [{"action": "S21_KUEHLER", "title": "Ist umgestellt: Kühler"}],
                    )
            else:
                self._pv_high_since = None
        else:
            at = self.f("aussentemp")
            oben = self.f("puffer_oben")
            if (at is not None and at < 12) or (oben is not None and oben < self.nv("vorrang_unter")):
                why = f"außen {at:.0f} °C" if at is not None and at < 12 else f"Puffer oben {oben:.0f} °C"
                self._suggest(
                    "puffer",
                    "🛢️ Zurück auf Puffer?",
                    f"Heizbedarf ({why}). Hähne auf Puffer stellen und hier bestätigen.",
                    [{"action": "S21_PUFFER", "title": "Ist umgestellt: Puffer"}],
                )

    def _suggest(self, kind: str, title: str, msg: str, actions: list[dict]) -> None:
        now = time.monotonic()
        if now - self._last_suggest.get(kind, -1e9) < 12 * 3600:
            return
        if self.notifier._send(f"haehne_{kind}", title, msg, actions, force=True):
            self._last_suggest[kind] = now

    # ---------------------------------------------------------------- Jahresbericht
    def jahr_summe(self, jahr: int) -> dict[str, float]:
        out: dict[str, float] = {}
        for k, m in (self.labor.monate or {}).items():
            if k.startswith(f"{jahr}-"):
                for a, b in m.items():
                    out[a] = out.get(a, 0.0) + float(b)
        return out

    def jahresbericht(self) -> None:
        n = dt_util.now()
        if not (n.month == 1 and n.day <= 7 and n.hour >= 9) or self._jb_jahr >= n.year:
            return
        self._jb_jahr = n.year
        self.save()
        if not self.cfg("jahresbericht_push") or not self.notifier:
            return
        j = self.jahr_summe(n.year - 1)
        if not j:
            return
        teile = [f"{j.get('sats', 0):,.0f} sats".replace(",", ".")]
        if j.get("waerme_kwh"):
            teile.append(f"{j['waerme_kwh']:,.0f} kWh Wärme".replace(",", "."))
        if j.get("pv_kwh"):
            teile.append(f"{j['pv_kwh']:,.0f} kWh PV selbst genutzt".replace(",", "."))
        teile.append(f"{j.get('stunden', 0):,.0f} Betriebsstunden".replace(",", "."))
        self.notifier._send(
            "jahresbericht",
            f"📊 Dein Mining-Jahr {n.year - 1}",
            " · ".join(teile) + ". Den Jahresbericht und das Teilen-Bild findest du unter Auswertung.",
            [],
            force=True,
        )

    # ---------------------------------------------------------------- Speicher aus dem Netz laden
    async def netzladen_tick(self) -> None:
        cfg = self._settings()
        eid = self.ent("netzladen_schalter")
        if self.eplan.aktiv():  # der Energieplan steuert den Speicher (auch den Netzlade-Schalter)
            self.netzladen = {}
            self._netzladen_an = None
            return
        if not cfg.get("netzladen_aktiv") or not eid:
            if self._netzladen_an and eid:
                await self._netzladen_schalten(eid, False)
            self.netzladen = {}
            return
        from .netzladen import planen

        jetzt = dt_util.now()
        if not self.netzladen or self.netzladen.get("_stunde") != jetzt.hour or self.netzladen.get("_soc") is None:
            plan = planen(self.preise, jetzt, self.soc(), self.speicher_kwh(), cfg, self.prog("morgen"))
            self.netzladen = {
                "stunden": [t.isoformat() for t in plan["stunden"]],
                "grund": plan["grund"], "brauch_kwh": plan["brauch_kwh"], "preis_ct": plan["preis_ct"], "vergleich_ct": plan["vergleich_ct"],
                "_stunde": jetzt.hour, "_soc": self.soc(),
            }
        stunde = self._stunde(jetzt).isoformat()
        soc = self.soc()
        laden = stunde in self.netzladen["stunden"] and soc is not None and soc < float(cfg.get("netzladen_ziel_soc") or 80)
        self.netzladen["laedt"] = laden
        if laden != self._netzladen_an:
            await self._netzladen_schalten(eid, laden)

    async def _netzladen_schalten(self, eid: str, an: bool) -> None:
        dom = eid.split(".", 1)[0]
        try:
            if dom == "script":
                if an:
                    await self.dienst("script", "turn_on", {"entity_id": eid}, blocking=False)
            else:
                await self.dienst(dom, "turn_on" if an else "turn_off", {"entity_id": eid}, blocking=True)
            self._netzladen_an = an
            _LOGGER.info("Hauszentrale: Netzladen %s", "an" if an else "aus")
        except Exception:  # noqa: BLE001
            _LOGGER.warning("Hauszentrale: Netzladen-Schalter %s nicht schaltbar", eid, exc_info=True)

    # ---------------------------------------------------------------- PV-Prognose (eigene oder Sensoren)
    def prog_eigen(self) -> bool:
        return str(self.cfg("prog_quelle") or "eigen") != "extern"

    def prog(self, art: str, roh: bool = False) -> float | None:
        """PV-Prognose: heute, rest, morgen (kWh) oder jetzt (W)."""
        if not self.prog_eigen():
            rolle = f"pv_prognose_{art}"
            v = self.f(rolle)
            if v is not None and art == "jetzt" and str(self.attr(rolle, "unit_of_measurement") or "").lower() == "kw":
                v *= 1000
            if v is not None or not self.prognose or not self.prognose.roh:
                return v
        if not self.prognose:
            return None
        return self.prognose.werte(dt_util.now(), korrigiert=not roh).get(art)

    def pv_flaechen(self) -> list[dict[str, float]]:
        """Alle Dachflächen: bis zu 5 Solaranlagen mit je 1–2 Richtungen."""
        cfg = self._settings()
        out = []
        anz = max(1, min(5, int(float(cfg.get("pv_anlagen") or 1))))
        for n in range(1, anz + 1):
            richt = 2 if float(cfg.get(f"a{n}_richtungen") or 1) >= 2 else 1
            for j in range(1, richt + 1):
                kwp = float(cfg.get(f"a{n}_kwp{j}") or 0)
                if kwp > 0:
                    out.append({"kwp": kwp, "neigung": float(cfg.get(f"a{n}_neigung{j}") or 0), "ausrichtung": float(cfg.get(f"a{n}_ausrichtung{j}") or 0), "wr": n})
        return out

    async def prognose_tick(self) -> None:
        p = self.prognose
        if p is None:
            return
        pv = None
        for rolle in ("pv_erzeugung", "pv2_erzeugung", "pv3_erzeugung", "pv4_erzeugung", "pv5_erzeugung"):
            v = self.f(rolle)
            if v is not None:
                if str(self.attr(rolle, "unit_of_measurement") or "").lower() == "kw":
                    v *= 1000
                pv = (pv or 0.0) + v
        p.messen(pv, time.monotonic(), bool(self.cfg("prog_lernen")) and self.ent("pv_erzeugung") is not None)
        jetzt = time.monotonic()
        alter = time.time() - (p.stand or 0)
        if not self.prog_eigen() and (self.f("pv_prognose_rest") is not None or self.f("pv_prognose_morgen") is not None):
            pass
        elif jetzt >= self._prog_abruf and (alter > 3600 or not p.roh):
            self._prog_abruf = jetzt + 900  # bei Fehler frühestens in 15 min wieder
            cfg = self._settings()
            flaechen = self.pv_flaechen()
            lat, lon = self.hass.config.latitude, self.hass.config.longitude
            verlust = float(cfg.get("pv_verlust") or 14)
            wr = {n: float(cfg.get(f"a{n}_wr_max_kw") or 0) * 1000 for n in range(1, 6)}
            try:
                if str(cfg.get("prog_modell") or "openmeteo") == "wetter":
                    wetter = self.ent("wetter")
                    if not wetter or not wetter.startswith("weather."):
                        raise RuntimeError("Für „Wetter-Entität“ unter Sensoren eine weather.…-Entität zuordnen")
                    await p.abrufen_wetter(self.hass, wetter, lat, lon, flaechen, verlust, wr)
                else:
                    await p.abrufen_openmeteo(self.hass, lat, lon, flaechen, verlust, wr)
            except Exception as err:  # noqa: BLE001
                p.fehler = str(err) or err.__class__.__name__
                _LOGGER.warning("Hauszentrale: PV-Prognose nicht abrufbar: %s", p.fehler)
        if p.geaendert:
            p.geaendert = False
            self.save()

    # ---------------------------------------------------------------- PV-Fehlererkennung
    def pvcheck_tick(self) -> None:
        if self.pvcheck is None or not self.ent("pv_erzeugung"):
            return
        jetzt_m = time.monotonic()
        sek = min(120.0, jetzt_m - self._pvcheck_t) if self._pvcheck_t else 15.0
        self._pvcheck_t = jetzt_m

        def w(rolle: str) -> float | None:
            v = self.f(rolle)
            if v is None:
                return None
            return v * 1000 if str(self.attr(rolle, "unit_of_measurement") or "").lower() == "kw" else v

        andere = [w(r) for r in ("pv2_erzeugung", "pv3_erzeugung", "pv4_erzeugung", "pv5_erzeugung") if self.ent(r)]
        weitere = sum(x for x in andere if x is not None) if andere and any(x is not None for x in andere) else None
        n = dt_util.now()
        sonne = (self.hass.states.get("sun.sun").state == "above_horizon") if self.hass.states.get("sun.sun") else 9 <= n.hour <= 16
        meld = self.pvcheck.tick(
            n.date().isoformat(), n.hour, sek, w("pv_erzeugung"), weitere,
            self.prog("heute", roh=True), self.prog("jetzt", roh=True), sonne, jetzt_m, float(self.cfg("pv_check_grenze") or 65),
        )
        if meld and self.cfg("pv_check") and self.notifier:
            for art, text in meld:
                self.notifier._send(art, "☀️ PV-Anlage prüfen", text, [], force=True)
        if self.pvcheck.geaendert:
            self.pvcheck.geaendert = False
            self.save()

    # ---------------------------------------------------------------- Kamin-Tipp
    def kamin_tipp(self) -> None:
        cfg = self._settings()
        n = dt_util.now()
        tag = n.date().isoformat()
        if (
            not cfg.get("kamin_tipp") or not cfg.get("kamin_aktiv") or not self.notifier
            or self.ueberschuss() or self._kamin_tipp_tag == tag or n.hour < int(float(cfg.get("kamin_tipp_uhr") or 15))
        ):
            return
        self._kamin_tipp_tag = tag
        ab = dt_util.parse_datetime(str((self.fahrplan or {}).get("kamin_ab") or ""))
        if not ab:
            return
        ab = dt_util.as_local(ab)
        bis = int(float(cfg.get("kamin_tipp_bis") or 22))
        if ab.date() != n.date() or ab.hour >= bis or self.kamin_an():
            return
        teile = [f"Der Puffer reicht laut Fahrplan nur bis etwa {ab.strftime('%H:%M')} Uhr"]
        aussen = self.aussen()
        if aussen is not None:
            teile.append(f"draußen {aussen:.0f} °C".replace(".", ","))
        morgen = self.prog("morgen")
        if morgen is not None:
            teile.append(f"PV morgen {morgen:.0f} kWh")
        self.notifier._send("kamin_tipp", "🔥 Heute Abend Kamin anmachen?", " · ".join(teile) + ". Ein Feuer heute Abend hält den Puffer warm.", [], force=True)

    # ---------------------------------------------------------------- Hausverstand (gemeinsamer 48-h-Plan)
    def hv_eingaben(self, ueberschreiben: dict[str, Any] | None = None) -> tuple[Any, list[Any], float, float]:
        """Haus-Modell und 48 Stunden aus gelernten Werten, Prognose, Preisen und den bisherigen Plänen."""
        from .ersparnis import oel_eur_kwh
        from .hausverstand import Haus, Stunde

        u = ueberschreiben or {}
        cfg = self._settings()
        liter = float(cfg.get("puffer_liter") or 1000)
        kap = self.speicher_kwh() if any(self.ent(r) for r, _l, _k in self.SPEICHER) else 0.0
        grenze = self.einspeise_grenze()
        cop2, cop7 = float(cfg.get("wp_cop_a2") or 3.8), float(cfg.get("wp_cop_a7") or 4.6)
        wp_kw = float(cfg.get("wp_nenn_kw") or 0) / cop2 if (float(cfg.get("wp_sg_aktiv") or 0) or self.ent("wp_leistung")) else 0.0
        oel = oel_eur_kwh(cfg) or 0.15
        h = Haus(
            speicher_kwh=float(u.get("speicher_kwh", kap)),
            lade_kw=float(cfg.get("speicher_max_w") or 5000) / 1000,
            entlade_kw=float(cfg.get("speicher_max_w") or 5000) / 1000,
            puffer_kwh_k=float(u.get("puffer_liter", liter)) * 1.163 / 1000,
            puffer_min_t=float(cfg.get("puffer_min_nutz") or 35),
            puffer_max_t=float(u.get("puffer_max_t", self.nv("puffer_aus") + 5)),
            miner_kw=float(u.get("miner_kw", float(self.profil_max() * len(self.miners())) / 1000)),
            waerme_anteil=float(cfg.get("wasseranteil") or 90) / 100,
            wp_kw=float(u.get("wp_kw", wp_kw)),
            wp_cop=(cop2, cop7),
            einsp=float(cfg.get("einspeiseverguetung") or 0.08),
            oel_kwh=float(u.get("oel_kwh", oel)),
            mining_eur_kwh=(float((self.rent or {}).get("mining_ct") or 0) / 100) if float(cfg.get("hv_mining") or 0) else 0.0,
            netz_laden=bool(self.eplan.kann_netzladen()) if getattr(self, "eplan", None) else True,
            einspeise_max_kw=(grenze / 1000) if grenze is not None else None,
        )
        jetzt = dt_util.now().replace(minute=0, second=0, microsecond=0)
        prog: dict[int, float] = {}
        try:
            for ts, w in self.prognose.stunden().items():
                prog[int(ts)] = float(w)
        except Exception:  # noqa: BLE001
            pass
        fp_w: dict[str, float] = {}
        for x in (self.fahrplan or {}).get("stunden") or []:
            fp_w[str(x.get("t") or "")[:13]] = float(x.get("w") or 0) / 1000
        ep_a: dict[str, str] = {}
        for x in ((getattr(self, "eplan", None) and self.eplan.plan) or {}).get("stunden") or []:
            ep_a[str(x.get("t") or "")[:13]] = str(x.get("akku") or "normal")
        grund = float(cfg.get("grundlast_w") or 400) / 1000
        pv_faktor = float(u.get("pv_faktor", 1.0))
        preis_fest = u.get("preis_fest")
        stunden = []
        for i in range(48):
            t = jetzt + timedelta(hours=i)
            aussen = self._temp_um(t)
            if self.haus.modell:
                w = (self.haus.kwh_tag(aussen) or 0) / 24
            else:
                r = self.rate_k_h(aussen)
                w = (r or 0) * liter * 1.163 / 1000
            try:
                hk = self.ki.haus_kw(t.weekday(), t.hour)
            except Exception:  # noqa: BLE001
                hk = None
            p = float(preis_fest) if preis_fest is not None else (self.preis_um(t) if self.preise else None)
            if p is None:
                p = self.festpreis()
            key = t.isoformat()[:13]
            stunden.append(Stunde(t=t.isoformat(), preis=float(p), pv=prog.get(int(t.timestamp()), 0.0) / 1000 * pv_faktor,
                                  haus=hk if hk is not None else grund, waerme=max(0.0, w), aussen=aussen,
                                  plan_akku=ep_a.get(key, "normal"), plan_miner_kw=fp_w.get(key, 0.0)))
        soc = self.soc()
        soc_kwh = (soc or 50) / 100 * h.speicher_kwh
        temps = [self.f(r) for r in ("puffer_oben", "puffer_unten", "puffer1_oben", "puffer1_unten") if self.ent(r)]
        temps = [x for x in temps if x is not None]
        t_mittel = sum(temps) / len(temps) if temps else h.puffer_min_t
        puffer = max(0.0, min(h.puffer_max_kwh, (t_mittel - h.puffer_min_t) * h.puffer_kwh_k))
        return h, stunden, soc_kwh, puffer

    async def hv_rechnen(self, sofort: bool = False) -> None:
        if not sofort and time.monotonic() - getattr(self, "_hv_at", -1e9) < 900:
            return
        self._hv_at = time.monotonic()
        from . import hausverstand as hv

        try:
            h, st, soc, puf = self.hv_eingaben()

            def rechnen() -> dict[str, Any]:
                p = hv.planen(h, st, soc, puf)
                a = hv.bisher(h, st, soc, puf)
                n = hv.nichts_tun(h, st, soc, puf)
                return {"plan": p.stunden, "vergleich": hv.zusammenfassen(p, a, n), "bisher": a.stunden, "saetze": hv.erklaeren(p, h)}

            erg = await self.hass.async_add_executor_job(rechnen)
            erg.update({"zeit": time.time(), "haus": {"speicher_kwh": round(h.speicher_kwh, 1), "miner_kw": round(h.miner_kw, 1), "wp_kw": round(h.wp_kw, 1),
                                                       "puffer_kwh": round(h.puffer_max_kwh, 1), "oel_ct": round(h.oel_kwh * 100, 1), "mining": h.mining_eur_kwh > 0}})
            self.hv = erg
        except Exception:  # noqa: BLE001
            _LOGGER.warning("Hausverstand: Plan konnte nicht gerechnet werden", exc_info=True)

    def hv_historie(self, tage: int = 14) -> list[Any]:
        """Aufgezeichnete Stunden (Energieplan-Verlauf: PV, Haus, Preis) mit Wärmebedarf aus dem Hausmodell."""
        from .hausverstand import Stunde

        v = list(getattr(self.eplan, "verlauf", []) or [])[-24 * max(1, min(90, tage)):]
        if not v:
            return []
        jetzt = dt_util.now().replace(minute=0, second=0, microsecond=0)
        start = jetzt - timedelta(hours=len(v))
        tag_temp = {str(p[2]): (float(p[0]), float(p[1])) for p in (self.haus.punkte or []) if len(p) >= 3}
        liter = float(self.cfg("puffer_liter") or 1000)
        out = []
        for i, (pv, haus, preis) in enumerate(v):
            t = start + timedelta(hours=i)
            tt = tag_temp.get(t.date().isoformat())
            if tt:
                aussen, w = tt[0], tt[1] / 24
            else:
                aussen = None
                w = ((self.haus.kwh_tag(5.0) or 0) / 24) if self.haus.modell else (self.rate_k_h(None) or 0) * liter * 1.163 / 1000
            out.append(Stunde(t=t.isoformat(), preis=float(preis) or self.festpreis(), pv=float(pv), haus=float(haus), waerme=max(0.0, w), aussen=aussen))
        return out

    def spielwiese(self, aend: dict[str, Any], quelle: str = "prognose", tage: int = 14) -> dict[str, Any]:
        """Digitaler Zwilling: gleiche Planung einmal mit dem Haus wie es ist, einmal mit den Änderungen."""
        from . import hausverstand as hv

        h, st, soc, puf = self.hv_eingaben()
        if quelle == "verlauf":
            st = self.hv_historie(tage)
            if len(st) < 24:
                return {"ok": False, "grund": "Noch zu wenig aufgezeichnete Stunden (mind. 1 Tag Energieplan-Verlauf)."}
        h2 = hv.szenario(h, aend)
        st2 = hv.stunden_anpassen(st, aend)
        soc2 = min(soc, h2.speicher_kwh) if h2.speicher_kwh else 0.0
        puf2 = min(puf, h2.puffer_max_kwh)
        lauf = hv.rollend if quelle == "verlauf" else hv.planen
        a = lauf(h, st, soc, puf)
        b = lauf(h2, st2, soc2, puf2)
        tage_n = max(1.0, len(st) / 24)

        def kenn(e: Any, hh: Any, stt: Any, s0: float, p0: float) -> dict[str, float]:
            return {"eur": round(hv.vergleichskosten(hh, e, stt, s0, p0), 2), "netz_kwh": round(sum(x["bezug"] for x in e.stunden), 1), "einsp_kwh": round(sum(x["einsp"] for x in e.stunden), 1),
                    "oel_kwh": round(sum(x["oel"] for x in e.stunden), 1), "miner_kwh": round(sum(x["miner_kw"] for x in e.stunden), 1)}

        ka, kb = kenn(a, h, st, soc, puf), kenn(b, h2, st2, soc2, puf2)
        return {"ok": True, "quelle": quelle, "tage": round(tage_n, 1), "jetzt": ka, "neu": kb, "diff_eur": round(ka["eur"] - kb["eur"], 2),
                "jahr_eur": round((ka["eur"] - kb["eur"]) / tage_n * 365), "haus": {"speicher_kwh": h.speicher_kwh, "miner_kw": h.miner_kw, "wp_kw": h.wp_kw,
                "puffer_liter": round(h.puffer_kwh_k / 1.163 * 1000), "puffer_max_t": h.puffer_max_t, "oel_ct": round(h.oel_kwh * 100, 1)}}

    def hv_jetzt(self) -> dict[str, Any] | None:
        """Plan-Eintrag dieser Stunde – nur wenn „Hausverstand steuert“ an ist und der Plan frisch (< 1 h)."""
        hvp = getattr(self, "hv", None) or {}
        if not float(self.cfg("hv_steuern") or 0) or not hvp.get("plan") or time.time() - float(hvp.get("zeit") or 0) > 3600:
            return None
        k = dt_util.now().isoformat()[:13]
        return next((x for x in hvp["plan"] if x["t"][:13] == k), None)

    # ---------------------------------------------------------------- 60 · Richtwerte, 62 · Diagnose
    def _letzte_tage_fluss(self, tage: int = 30) -> dict[str, Any]:
        from .flussbilanz import QUELLEN, SENKEN

        ab = (dt_util.now().date() - timedelta(days=tage)).isoformat()
        s: dict[str, float] = {}
        n = 0
        for d, v in self.flussbilanz.tage.items():
            if d >= ab:
                n += 1
                for k, x in (v.get("s") or {}).items():
                    s[k] = s.get(k, 0.0) + x
        quellen = {q: sum(x for k, x in s.items() if k.startswith(q + ">")) for q in QUELLEN}
        senken = {z: sum(x for k, x in s.items() if k.endswith(">" + z)) for z in SENKEN}
        verbrauch = sum(v for k, v in senken.items() if k not in ("einsp", "akku_laden"))
        pv = quellen["pv"]
        return {"tage": n, "pv": pv, "netz": quellen["netz"], "akku": quellen["akku"], "akku_laden": senken["akku_laden"], "einsp": senken["einsp"],
                "autarkie_pct": (verbrauch - quellen["netz"]) / verbrauch * 100 if verbrauch > 1 else None,
                "eigenverbrauch_pct": (pv - senken["einsp"]) / pv * 100 if pv > 1 else None}

    def hv_richtwerte(self) -> dict[str, Any]:
        from .hausvergleich import PV_JAHR_KWH_KWP, PV_MONAT, TAGE_MONAT, richtwerte

        fl = self._letzte_tage_fluss(30)
        heute = dt_util.now().date()
        kwp = sum(f["kwp"] for f in self.pv_flaechen()) or float(self.cfg("pv_kwp_gesamt") or 0)
        soll = 0.0
        for i in range(fl["tage"]):
            d = heute - timedelta(days=i)
            soll += kwp * PV_JAHR_KWH_KWP * PV_MONAT[d.month - 1] / 100 / TAGE_MONAT[d.month - 1]
        naechte = [w for _d, w in (self.effizienz.grundlast.naechte or [])[-14:] if w]
        effs = [self.f(m["efficiency"]) for m in self.miners() if m.get("efficiency")]
        effs = [e for e in effs if e and 5 < e < 60]
        d = {
            "autarkie_pct": fl["autarkie_pct"] if fl["tage"] >= 7 else None,
            "eigenverbrauch_pct": fl["eigenverbrauch_pct"] if fl["tage"] >= 7 else None,
            "hat_speicher": self.speicher_kwh() > 0.5,
            "grundlast_w": sorted(naechte)[len(naechte) // 2] if len(naechte) >= 3 else None,
            "pv_kwh_30": fl["pv"] if fl["tage"] >= 7 and kwp > 0 else None, "pv_soll_30": soll if kwp > 0 else None,
            "modell": self.haus.modell or {}, "wohnflaeche": float(self.cfg("wohnflaeche") or 0),
            "jth": sum(effs) / len(effs) if effs else None, "jth_nenn": float(self.cfg("hv_jth_nenn") or 16),
            "akku_laden_kwh": fl["akku_laden"] if fl["tage"] >= 14 else None, "akku_entladen_kwh": fl["akku"],
        }
        return {"tage": fl["tage"], "werte": richtwerte(d)}

    def hv_diagnose_daten(self) -> dict[str, Any]:
        mod = dict(self.haus.modell or {})
        wt = [[p[2], p[0], p[1]] for p in (self.haus.punkte or [])[-3:] if len(p) >= 3]
        naechte = [w for _d, w in (self.effizienz.grundlast.naechte or []) if w]
        ga = gn = None
        if len(naechte) >= 17:
            alt = sorted(naechte[-31:-3])
            ga = alt[len(alt) // 2]
            gn = min(naechte[-3:])
        av = [[d, v.get("soc_max", 100), v.get("einsp", 0)] for d, v in sorted((self.hv_diag.get("tage") or {}).items())][-3:]
        return {"modell": mod, "waerme_tage": wt, "grund_alt_w": ga, "grund_neu_w": gn, "akku_voll_tage": av if self.speicher_kwh() > 0.5 else []}

    def hv_diag_tick(self) -> None:
        """Jede Minute: Tageshöchststand des Speichers merken; einmal am Tag (11 Uhr) prüfen und Auffälliges melden."""
        from .hausvergleich import diagnose

        jetzt = dt_util.now()
        tag = jetzt.date().isoformat()
        tg = self.hv_diag.setdefault("tage", {})
        t = tg.setdefault(tag, {"soc_max": 0.0, "einsp": 0.0})
        soc = self.soc()
        if soc is not None:
            t["soc_max"] = max(float(t["soc_max"]), float(soc))
        fl = (self.flussbilanz.tage.get(tag) or {}).get("s") or {}
        t["einsp"] = round(sum(x for k, x in fl.items() if k.endswith(">einsp")), 2)
        for alt in sorted(tg)[:-10]:
            tg.pop(alt, None)
        if jetzt.hour != 11 or self.hv_diag.get("geprueft") == tag:
            return
        self.hv_diag["geprueft"] = tag
        # die Tage vor heute (heute ist erst halb vorbei)
        d = self.hv_diagnose_daten()
        d["akku_voll_tage"] = [x for x in d["akku_voll_tage"] if x[0] != tag]
        gesehen = self.hv_diag.setdefault("ruhe", {})
        funde = []
        for f in diagnose(d, self.hv_diag.get("schwellen")):
            if float(gesehen.get(f["id"], 0)) > time.time():
                continue
            funde.append(f)
            gesehen[f["id"]] = time.time() + 3 * 86400  # gleiche Meldung höchstens alle 3 Tage
            _ere().merken("system", f"{f['titel']} – {f['pruefen']}", "Fehlerdiagnose", "diagnose")
            if self.notifier:
                self.notifier._send(f"diag_{f['id']}", f"🩺 {f['titel']}", f"{f['text']}\nPrüfen: {f['pruefen']}", [], force=True)
        self.hv_diag["funde"] = [{**f, "zeit": time.time()} for f in funde] + [x for x in self.hv_diag.get("funde", []) if time.time() - float(x.get("zeit") or 0) < 7 * 86400 and x["id"] not in {f["id"] for f in funde}]

    def hv_diag_passt(self, diag_id: str) -> None:
        from .hausvergleich import lernen

        self.hv_diag["schwellen"] = lernen(self.hv_diag.get("schwellen") or {}, diag_id)
        self.hv_diag.setdefault("ruhe", {})[diag_id] = time.time() + 14 * 86400
        self.hv_diag["funde"] = [x for x in self.hv_diag.get("funde", []) if x["id"] != diag_id]

    # ---------------------------------------------------------------- Miner-Gesundheit
    def miner_gesundheit_tick(self) -> None:
        verb = (self.hass.data.get(DOMAIN, {}) or {}).get("braiins", {}) or {}
        for nr, conn in verb.items():
            try:
                d = (conn["coord"].data if conn and conn.get("coord") else None) or {}
            except Exception:  # noqa: BLE001
                d = {}
            if d:
                self.mgesund.probe(f"Miner {nr}", d)
        if dt_util.now().hour == 10 and dt_util.now().minute < 2:
            for name, text in self.mgesund.melden():
                _ere().merken("system", f"{name}: {text}", "Miner-Gesundheit")
                if self.notifier:
                    self.notifier._send(f"mg_{name}", f"⛏️ {name}: auffällig", text, [], force=True)

    # ---------------------------------------------------------------- Sensor-Wächter (eingefrorene Sensoren)
    def waechter_sensoren(self) -> None:
        from .sensorwaechter import PUFFER, STROM, TEMP, pruefen

        if not float(self.cfg("sw_aktiv") if self.cfg("sw_aktiv") is not None else 1):
            self.sensor_gestoert = []
            return
        werte: dict[str, tuple[float | None, float | None]] = {}
        for rolle, _n in (*STROM, *TEMP, *PUFFER):
            eid = self.ent(rolle)
            st = self.hass.states.get(eid) if eid else None
            if st is None:
                continue
            try:
                werte[rolle] = (float(st.state), st.last_changed.timestamp())
            except (TypeError, ValueError, AttributeError):
                continue
        cfg = {k: self.cfg(k) for k in ("sw_strom_h", "sw_temp_min")}
        gest = pruefen(werte, self.total_power(), cfg, time.time())
        alt = {g["rolle"] for g in getattr(self, "sensor_gestoert", [])}
        self.sensor_gestoert = gest
        g = getattr(self, "geraete", None)
        if g is not None:
            g.sensor_gestoert = any(x["art"] == "strom" for x in gest)
        for x in gest:
            if x["rolle"] in alt:
                continue
            text = f"{x['name']} zeigt seit {x['alt_min']} min denselben Wert – eingefroren?"
            folge = "Speicher regelt sich solange selbst." if x["art"] == "strom" else "Bitte Fühler prüfen." if x["art"] == "puffer" else "Miner wird zur Sicherheit abgeschaltet." if float(self.cfg("sw_stop") if self.cfg("sw_stop") is not None else 1) else "Bitte prüfen – die Überhitzungs-Sicherung sieht diesen Fühler nicht mehr."
            _ere().merken("sicherheit", text, folge)
            if self.notifier:
                self.notifier._send(f"sw_{x['rolle']}", "🧊 Sensor eingefroren?", f"{text} {folge}", [], force=True)
            if x["art"] == "temp" and float(self.cfg("sw_stop") if self.cfg("sw_stop") is not None else 1):
                self.hass.async_create_task(self.trip(f"{x['name']} eingefroren (seit {x['alt_min']} min unverändert)"))

    # ---------------------------------------------------------------- Mittagsspitze abfangen
    def spitze_pruefen(self) -> None:
        """Einmal je Minute: soll der Hausspeicher heute erst die PV-Spitze aufnehmen? → Grenze an die Geräte."""
        g = getattr(self, "geraete", None)
        if g is None:
            return
        mono = time.monotonic()
        if mono - getattr(self, "_spitze_at", -1e9) < 60:
            return
        self._spitze_at = mono
        from .spitze import pruefen

        try:
            t = dt_util.now()
            stunde = t.hour + t.minute / 60
            haus = 0.0
            ki = getattr(self, "ki", None)
            grund = float(self.cfg("grundlast_w") or 400) / 1000
            for h in range(t.hour, 20):
                k = ki.haus_kw(t.weekday(), h) if ki is not None else None
                anteil = (1 - t.minute / 60) if h == t.hour else 1.0
                haus += (k if k is not None else grund) * anteil
            kwp = sum(f["kwp"] for f in self.pv_flaechen())
            r = pruefen(self._settings(), stunde, self.prog("rest"), haus, self.soc(), self.speicher_kwh(), self.einspeise_grenze(), kwp, bool((self.spitze or {}).get("aktiv")))
        except Exception:  # noqa: BLE001 – darf die Regelung nie stören
            _LOGGER.debug("Mittagsspitze: Prüfung fehlgeschlagen", exc_info=True)
            r = {"aktiv": False, "grenze_w": None, "grund": "Fehler bei der Prüfung"}
        if bool(r.get("aktiv")) != bool((self.spitze or {}).get("aktiv")):
            _LOGGER.info("Hauszentrale: Mittagsspitze %s – %s", "aktiv" if r.get("aktiv") else "aus", r.get("grund"))
            ereignisse = _ere()

            ereignisse.merken("energie", f"Mittagsspitze {'aktiv' if r.get('aktiv') else 'aus'}", str(r.get("grund") or ""), "mittagsspitze" if r.get("aktiv") else None)
        self.spitze = r
        g.spitze_grenze = r.get("grenze_w") if r.get("aktiv") else None

    # ---------------------------------------------------------------- §14a: Dimmsignal sofort befolgen
    async def p14a_guard(self) -> None:
        gedimmt = self.p14a_gedimmt()
        if getattr(self, "geraete", None) is not None:
            self.geraete.p14a = float(self.cfg("p14a_limit_w") or 4200) if gedimmt else None
        if gedimmt != self._p14a_war:
            self._p14a_war = gedimmt
            ereignisse = _ere()

            ereignisse.merken("sicherheit", "§14a: gedimmt" if gedimmt else "§14a: wieder frei", "Signal vom Netzbetreiber", "p14a" if gedimmt else None)
            self.next_auto = 0  # Signal geändert: sofort neu regeln
            _LOGGER.info("Hauszentrale: §14a-Signal %s", "gedimmt" if gedimmt else "frei")
        if not gedimmt or self.phase != "laeuft" or self.busy() or not self.running():
            return
        limit = float(self.cfg("p14a_limit_w") or 4200)
        if getattr(self, "geraete", None) is not None:
            limit = max(0.0, limit - self.geraete.p14a_verbrauch())  # Wärmepumpe und Autos zuerst, der Miner bekommt den Rest
        if self.total_power() <= limit + 150:
            return
        zeit = dt_util.now().strftime("%H:%M")
        if limit < self.nv("min_watt"):
            self.status = f"§14a: Netzbetreiber dimmt – Miner gestoppt ({zeit})"
            self.run(self.sequence_stop())
        else:
            self.status = f"{int(limit)} W – §14a gedimmt ({zeit})"
            await self.set_power(int(limit // 100 * 100))
        self.publish()

    # ---------------------------------------------------------------- Netzbezug-Grenze (sofort)
    async def netz_guard(self) -> None:
        grenze = float(self.cfg("netz_max_w") or 0)
        pv = self.f("pv")
        if grenze <= 0 or pv is None or self.phase != "laeuft" or self.busy() or not self.running():
            self._netz_over_since = None
            return
        bezug = -pv
        if bezug <= grenze + 150:
            self._netz_over_since = None
            return
        now = time.monotonic()
        self._netz_over_since = self._netz_over_since or now
        if now - self._netz_over_since < 20:
            return
        self._netz_over_since = None
        neu = int((self.total_power() - (bezug - grenze) - 100) // 100 * 100)
        zeit = dt_util.now().strftime("%H:%M")
        if neu < self.nv("min_watt"):
            self.status = f"Netzbezug {bezug:.0f} W über Grenze – Miner gestoppt ({zeit})"
            if self.test_laeuft():
                self.test.abbrechen("Netzbezug-Grenze erreicht")
            self.run(self.sequence_stop())
        else:
            self.status = f"{neu} W – Netzbezug-Grenze ({zeit})"
            await self.set_power(neu)
        self.publish()

    # ---------------------------------------------------------------- Effizienztest
    def test_laeuft(self) -> bool:
        return bool(self.test and self.test.laeuft)

    async def test_start(self) -> str | None:
        from .effizienztest import Effizienztest

        if self.test_laeuft():
            return "Der Test läuft bereits"
        if self.notaus:
            return "Notaus aktiv – erst Ursache beheben"
        unten = self.f("puffer_unten")
        if not self.kuehler() and unten is not None and unten >= self.nv("puffer_aus") - 3:
            return "Puffer ist fast voll – Test im Kühlerbetrieb oder später starten"
        self.test = Effizienztest(self)
        self.test.laeuft = True
        self.test.start = time.monotonic()
        self.hass.async_create_task(self.test.run())
        return None

    def test_stop(self) -> None:
        if self.test_laeuft():
            self.test.abbrechen("Von Hand abgebrochen")

    # ---------------------------------------------------------------- Ertrag
    def calc_ertrag(self) -> None:
        if time.monotonic() - getattr(self, "_rent_at", -1e9) > 300:
            self._rent_at = time.monotonic()
            self.calc_rentabel()
        hs = sum(hashrate_hs(self.f(m["hashrate"]), self.attr(m["hashrate"], "unit_of_measurement")) for m in self.miners())
        self.ertrag = berechne(
            hs,
            self.total_power(),
            self.f("pv"),
            self.netzwerk.daten,
            self.aktueller_preis(),
            float(self.cfg("pool_gebuehr") or 0),
            self.f("btc_kurs"),
        )

    # ---------------------------------------------------------------- Abkühlung lernen
    def aussen(self) -> float | None:
        eid = self.ent("aussentemp")
        if eid and eid.startswith("weather."):
            return _num(self.attr("aussentemp", "temperature"))
        return self.f("aussentemp")

    def zufuhr(self) -> bool:
        """Bekommt der Puffer gerade Wärme (Miner, Kamin, Ölbrenner)?"""
        if self.running() and not self.kuehler():
            return True
        if self.cfg("kamin_aktiv") and self.kamin_an():
            return True
        if self.cfg("oel_aktiv"):
            ow = self.f("oel_leistung")
            grenze = (float(self.cfg("oel_watt_an") or 180) + float(self.cfg("oel_watt_aus") or 10)) / 2
            if self.s("oel_brenner") == "on" or (ow is not None and ow > grenze):
                return True
        return False

    def learn(self) -> None:
        o, u = self.f("puffer_oben"), self.f("puffer_unten")
        mittel = (o + u) / 2 if o is not None and u is not None else None
        aussen = self.aussen()
        self.lern.messen(time.monotonic(), mittel, aussen, self.zufuhr())
        if self.lern.geaendert:
            self.lern.geaendert = False
            self.save()
        self._haus_messen(mittel, aussen)
        h, n = self.lern.reicht_h(mittel, float(self.cfg("puffer_min_nutz") or 35), aussen)
        r, _ = self.lern.rate(aussen)
        self.reicht = {"reicht_h": round(h, 2) if h is not None else None, "rate": round(r, 2) if r is not None else None, "messungen": n, "aussen": aussen}

    def pv_platz_k(self) -> float:
        """Tagesplan aus der Prognose: Lohnt Netzstrom morgen nicht, aber die Sonne liefert viel,
        lädt der Miner abends/nachts den Puffer weniger voll – Platz für den Sonnenstrom."""
        cfg = self._settings()
        if not cfg.get("pv_platz_aktiv") or not self.rent or self.kuehler():
            self.pv_platz = {}
            return 0.0
        jetzt = dt_util.now()
        if jetzt.hour >= int(float(cfg.get("pv_platz_ab") or 16)):
            tag = "morgen"
        elif jetzt.hour < 11:
            tag = "heute"
        else:
            self.pv_platz = {}
            return 0.0
        t = next((x for x in self.rent.get("tage") or [] if x.get("tag") == tag), None)
        if not t or t.get("fehlt") or t.get("empfehlung") != "nur_pv" or (t.get("pv_miner_kwh") or 0) < 2:
            self.pv_platz = {}
            return 0.0
        anteil = float(cfg.get("wasseranteil") or 90) / 100
        k = t["pv_miner_kwh"] * anteil * 1000 / self.cap_wh_k()
        # nie unter „nutzbar leer + 10 K“ absenken
        rest = self.nv("puffer_aus") - (float(cfg.get("puffer_min_nutz") or 35) + 10)
        k = round(max(0.0, min(k, float(cfg.get("pv_platz_max_k") or 10), rest)), 1)
        self.pv_platz = {"k": k, "tag": tag, "pv_kwh": t["pv_miner_kwh"]} if k > 0 else {}
        return k

    def modul(self, name: str) -> bool:
        """Funktion/Seite in den Einstellungen gewählt? (⚙ Funktionen)"""
        v = self.cfg(f"f_{name}")
        return v is None or bool(float(v))

    def _haushalt_kurz(self) -> dict[str, Any]:
        try:
            h = self.haushalt
            w = h.wartung_anzeige()
            v = h.vorrat_anzeige()
            return {
                "hygiene": bool(h.hyg.get("aktiv")),
                "wartung_faellig": sum(1 for x in w if x["in_tagen"] is not None and x["in_tagen"] <= 0),
                "oel_pct": v["oel"]["pct"], "oel_reicht": v["oel"]["reicht"],
                "geraete": {g: p.get("status") for g, p in h.plan.items()},
                "heizkreis": h.heizkreis(),
            }
        except Exception:  # noqa: BLE001
            return {}

    # ---------------------------------------------------------------- Wochenprognose Solar & Wärme
    def woche(self, art_vorgabe: str | None = None) -> dict[str, Any]:
        cfg = self._settings()
        art = art_vorgabe or str(cfg.get("woche_anzeige") or "beides")
        if art == "aus":
            return {"art": "aus", "tage": []}
        jetzt = dt_util.now()
        day = ((getattr(self, "wetter", None) and self.wetter.daten) or {}).get("daily") or {}
        zeiten = list(day.get("time") or [])
        st = self.prognose.stunden() if getattr(self, "prognose", None) and self.prognose.roh else {}
        je_tag: dict[str, list[float]] = {}
        for k, v in st.items():
            d = dt_util.as_local(datetime.fromtimestamp(k, timezone.utc)).date().isoformat()
            je_tag.setdefault(d, []).append(v)
        kwp = sum(f["kwp"] for f in self.pv_flaechen()) or float(cfg.get("pv_kwp_gesamt") or 0)
        anteil = float(cfg.get("wasseranteil") or 90) / 100
        miner_kw = self.profil_max() * len(self.miners()) / 1000
        grund_kw = float(cfg.get("grundlast_w") or 400) / 1000
        einsp = float(cfg.get("einspeiseverguetung") or 0) * 100
        r = self.rent or {}
        tage = []
        for i in range(7):
            d = jetzt.date() + timedelta(days=i)
            ds = d.isoformat()
            pv = None
            quelle = ""
            if ds in je_tag and len(je_tag[ds]) >= 20:
                pv, quelle = sum(je_tag[ds]) / 1000, "prognose"
            if i == 0 and self.prog("heute") is not None:
                pv, quelle = self.prog("heute"), "prognose"
            elif i == 1 and self.prog("morgen") is not None and quelle != "prognose":
                pv, quelle = self.prog("morgen"), "prognose"
            e: dict[str, Any] = {"datum": ds}
            if ds in zeiten:
                j = zeiten.index(ds)
                try:
                    e["code"] = day["weather_code"][j]
                    e["tmin"], e["tmax"] = day["temperature_2m_min"][j], day["temperature_2m_max"][j]
                    e["sonne_h"] = round((day.get("sunshine_duration") or [0] * 20)[j] / 3600, 1)
                    if pv is None and kwp > 0 and (day.get("shortwave_radiation_sum") or [None] * 20)[j] is not None:
                        pv, quelle = day["shortwave_radiation_sum"][j] / 3.6 * kwp * 0.85, "geschätzt"
                except (KeyError, IndexError, TypeError):
                    pass
            e["pv_kwh"] = round(pv, 1) if pv is not None else None
            e["pv_quelle"] = quelle
            if art == "beides":
                aussen = self._tag_aussen(d)
                waerme, wq = self._tag_waerme_kwh(aussen)
                e["aussen"] = round(aussen, 1) if aussen is not None else None
                if waerme is not None:
                    sonne_h = self._tag_sonne_h(d)
                    strom = waerme / max(0.3, anteil)
                    pv_frei = max(0.0, (pv or 0.0) - grund_kw * sonne_h)
                    pv_miner = min(pv_frei, miner_kw * sonne_h, strom)
                    e.update(
                        waerme_kwh=round(waerme, 1), waerme_quelle=wq,
                        sonne_waerme_kwh=round(pv_miner * anteil, 1),
                        deckung_pct=round(min(100.0, pv_miner * anteil / waerme * 100), 0) if waerme > 0 else 100,
                        rest_kwh=round(max(0.0, waerme - pv_miner * anteil), 1),
                    )
                    if r.get("grenze_ct"):
                        e["netz_lohnt"] = self.aktueller_preis() * 100 < r["grenze_ct"] if not self.dyn_tarif() else None
            tage.append(e)
        return {"art": art, "tage": tage, "kwp": kwp, "einspeise_ct": einsp}

    def puffer_pct(self) -> float | None:
        """Füllung des Puffers in % – wie „Füllung“ in der Übersicht: oben zwischen „nutzbar leer“ und
        Abschaltgrenze, unten zwischen „Mindesttemperatur unten“ und Abschaltgrenze, gemittelt."""
        o, u = self.f("puffer_oben"), self.f("puffer_unten")
        if o is None or u is None:
            return None
        aus = self.nv("puffer_aus")

        def teil(t: float, mn: float) -> float:
            return max(0.0, min(1.0, (t - mn) / max(1.0, aus - mn)))

        mo = float(self.cfg("puffer_min_nutz") or 35)
        mu = float(self.cfg("puffer_min_unten") or 25)
        return round((teil(o, mo) + teil(u, mu)) / 2 * 100, 0)

    def puffer_platz_kwh(self) -> float | None:
        """Wie viel Wärme passt noch hinein, bis oben und unten die Abschaltgrenze erreichen?"""
        o, u = self.f("puffer_oben"), self.f("puffer_unten")
        if o is None or u is None:
            return None
        aus = self.nv("puffer_aus")
        return round(self.cap_wh_k() / 2 * (max(0.0, aus - o) + max(0.0, aus - u)) / 1000, 1)

    def cap_wh_k(self) -> float:
        return float(self.cfg("puffer_liter") or 1000) * 1.163

    def _haus_messen(self, mittel: float | None, aussen: float | None) -> None:
        now = time.monotonic()
        dt_h = (now - self._haus_last) / 3600 if self._haus_last is not None else 0.0
        self._haus_last = now
        cfg = self._settings()
        miner_kw = 0.0 if self.kuehler() else self.total_power() / 1000 * float(cfg.get("wasseranteil") or 90) / 100
        oel_kw = 0.0
        if cfg.get("oel_aktiv") and self.labor._oel_an():
            from .ersatz import kessel_kw

            oel_kw = kessel_kw(cfg)
        if getattr(self, "strat", None) and self.strat.aktiv() and self.strat.th_live:
            oel_kw += self.strat.th_live / 1000  # Wärmepumpe lädt den Puffer
        kamin = self.f("kamin_waerme") if self.ent("kamin_waerme") else None
        if self.haus.messen(
            dt_util.now().date().isoformat(),
            dt_h,
            mittel * self.cap_wh_k() / 1000 if mittel is not None else None,
            aussen,
            miner_kw,
            oel_kw,
            kamin,
            bool(cfg.get("kamin_aktiv")) and self.kamin_an(),
            self.haushalt.heiz_kw(),
        ):
            self.save()

    def rate_k_h(self, aussen: float | None) -> float | None:
        """Abkühlung des Puffers in K/h: gelernt, sonst aus dem Wärmebedarf des Hauses."""
        r = self.lern.rate(aussen)[0]
        if r is None:
            kw = self.haus.kw(aussen)
            if kw is not None:
                r = kw * 1000 / self.cap_wh_k()
        return r

    def haus_status(self) -> dict[str, Any]:
        cap = self.cap_wh_k()
        anteil = float(self.cfg("wasseranteil") or 90) / 100
        miner_tag = self.profil_max() * len(self.miners()) / 1000 * 24 * anteil

        def rate_kw(t: float) -> float | None:
            r = self.lern.rate(t)[0]
            return r * cap / 1000 if r is not None else None

        out = self.haus.status(self.aussen(), miner_tag, rate_kw)
        # Vorhersage heute/morgen aus der Wettervorhersage
        tage: dict[str, list[float]] = {}
        for t, v in self._wetter_h:
            tage.setdefault(t.date().isoformat(), []).append(v)
        out["vorhersage"] = [
            {"datum": d, "aussen": round(sum(v) / len(v), 1), "kwh": round(self.haus.kwh_tag(sum(v) / len(v)), 1) if self.haus.kwh_tag(sum(v) / len(v)) is not None else None}
            for d, v in sorted(tage.items())[:3]
            if len(v) >= 12
        ]
        return out

    # ---------------------------------------------------------------- Rentabilität
    def calc_rentabel(self) -> None:
        from .ertrag import rentabel

        cfg = self._settings()
        jth = 0.0
        pts = (self.test_ergebnis or {}).get("punkte") or []
        sw = (self.test_ergebnis or {}).get("sweet_w")
        best = next((p for p in pts if p.get("ziel") == sw), None)
        if best and best.get("jth"):
            jth = float(best["jth"])
        if not jth:
            effs = [self.f(m["efficiency"]) for m in self.miners() if m.get("efficiency")]
            effs = [e for e in effs if e and 5 < e < 60]
            jth = sum(effs) / len(effs) if effs else 16.0
        from .ersatz import waerme_preis

        w, ersatz = waerme_preis(cfg)
        # Vergleich aller gewählten Heizungen bei der aktuellen Außentemperatur – die günstigste ist der Maßstab für den Miner
        try:
            vgl = self.heiz_vergleich(None, None)
            andere = [q for q in vgl if q["id"] != "miner" and q["ct"] is not None]
            # Holz muss man selbst nachlegen – Maßstab ist die günstigste Heizung, die von allein läuft
            andere = [q for q in andere if q["id"] != "holz"] or andere
            if andere:
                w, ersatz = andere[0]["ct"] / 100, andere[0]["name"]
        except Exception:  # noqa: BLE001
            _LOGGER.debug("Hauszentrale: Heizkosten-Vergleich fehlgeschlagen", exc_info=True)
        r = rentabel(self.netzwerk.daten, self.f("btc_kurs"), float(cfg.get("pool_gebuehr") or 0), jth, w, float(cfg.get("wasseranteil") or 90) / 100)
        if r:
            jetzt = self.aktueller_preis() * 100
            r.update(ersatz=ersatz, jetzt_ct=round(jetzt, 2), preis_art="dynamisch" if self.dyn_tarif() and self.ent("strompreis_dyn") else "fest", lohnt_heizen=jetzt < r["grenze_ct"], lohnt_immer=jetzt < r["grenze_kuehler_ct"])
            r["fest_ct"] = round(self.festpreis() * 100, 2)
            from .ertrag import vorschau

            r["vorschau"] = vorschau(r, self.netzwerk.daten, time.time() * 1000)
            r["netto"] = bool(cfg.get("tarif_netto"))
            try:
                r.update(self._rent_solar(r, cfg))
            except Exception:  # noqa: BLE001
                _LOGGER.debug("Hauszentrale: Solar-Rentabilität fehlgeschlagen", exc_info=True)
        try:
            rr = r or {}
            hv: dict[str, Any] = {"jetzt": self.heiz_vergleich(rr.get("mining_ct"), rr.get("pv_anteil")), "aussen": self.aussen(), "tage": []}
            for t in rr.get("tage") or []:
                if t.get("aussen") is not None:
                    hv["tage"].append({"tag": t["tag"], "aussen": t["aussen"], "preis_ct": t.get("preis_ct"),
                                       "quellen": self.heiz_vergleich(rr.get("mining_ct"), 0.0, aussen=t["aussen"], strom_ct=t.get("preis_ct"))})
            from .heizkosten import QUELLEN, auswahl, vorhanden

            hc = self._heiz_cfg()
            hv["auswahl"] = auswahl(hc, lambda x: bool(self.ent(x)))
            hv["vorhanden"] = vorhanden(hc, lambda x: bool(self.ent(x)))
            hv["alle"] = [[k, v[0], v[1]] for k, v in QUELLEN.items()]
            hv["gewaehlt"] = list(hc.get("hk_vergleich") or [])
            self.heizvgl = hv
            if r:
                r["heizvgl"] = hv
        except Exception:  # noqa: BLE001
            _LOGGER.debug("Hauszentrale: Heizkosten-Vergleich fehlgeschlagen", exc_info=True)
        self.rent = r

    def _heiz_cfg(self) -> dict[str, Any]:
        cfg = dict(self._settings())
        cfg["_miner"] = bool(self.miners())
        cfg["_wp_direkt"] = bool(getattr(self, "geraete", None) and self.geraete.hat_wp_sg()) or any(
            g.get("art") == "wp" for g in (cfg.get("geraete") or []))
        try:
            eintraege = self.hass.config_entries.async_entries("s21_heizung")
            roh = eintraege[0].options.get("_settings", {}) if eintraege else {}
        except Exception:  # noqa: BLE001
            roh = {}
        cfg["_cop_eingetragen"] = "wp_cop_a2" in roh or "wp_cop_a7" in roh or bool(getattr(self, "strat", None) and self.strat.bins)
        return cfg

    def heiz_vergleich(self, mining_ct: float | None, pv_anteil: float | None, aussen: float | None = None, strom_ct: float | None = None) -> list[dict[str, Any]]:
        """Kosten je kWh Wärme aller gewählten Heizungen (COP der Wärmepumpe nach Außentemperatur)."""
        from .heizkosten import auswahl, kosten

        cfg = self._heiz_cfg()
        if aussen is None:
            aussen = self.aussen()
        strat = getattr(self, "strat", None)
        cop = strat.cop if strat is not None else None
        einsp = float(cfg.get("einspeiseverguetung") or 0.08) * 100
        if strom_ct is None:
            strom_ct = self.aktueller_preis() * 100
        return kosten(cfg, auswahl(cfg, lambda x: bool(self.ent(x))), strom_ct, aussen, cop, mining_ct, float(pv_anteil or 0), einsp)

    # ---------------------------------------------------------------- Rentabilität mit Solar + Prognose
    def _tag_aussen(self, d: Any) -> float | None:
        werte = [v for t, v in self._wetter_h if t.date() == d]
        if len(werte) >= 6:
            return sum(werte) / len(werte)
        day = ((getattr(self, "wetter", None) and self.wetter.daten) or {}).get("daily") or {}
        try:
            i = list(day.get("time") or []).index(d.isoformat())
            lo, hi = day["temperature_2m_min"][i], day["temperature_2m_max"][i]
            if lo is not None and hi is not None:
                return (float(lo) + float(hi)) / 2
        except (ValueError, KeyError, IndexError, TypeError):
            pass
        return self.aussen() if d == dt_util.now().date() else None

    def _tag_sonne_h(self, d: Any) -> float:
        day = ((getattr(self, "wetter", None) and self.wetter.daten) or {}).get("daily") or {}
        try:
            i = list(day.get("time") or []).index(d.isoformat())
            auf = dt_util.parse_datetime(day["sunrise"][i]) or datetime.fromisoformat(day["sunrise"][i])
            unter = dt_util.parse_datetime(day["sunset"][i]) or datetime.fromisoformat(day["sunset"][i])
            return max(4.0, (unter - auf).total_seconds() / 3600 - 2)  # Randstunden bringen kaum Ertrag
        except (ValueError, KeyError, IndexError, TypeError, AttributeError):
            return 8.0 if d.month in (11, 12, 1, 2) else 12.0

    def _tag_preis_ct(self, d: Any) -> tuple[float, str]:
        if self.dyn_tarif() and self.preise:
            werte = [v for k, v in self.preise.items() if hasattr(k, "date") and k.date() == d]
            if len(werte) >= 12:
                return sum(werte) / len(werte) * 100, "Ø Börse"
        return self.aktueller_preis() * 100, ("Börse jetzt" if self.dyn_tarif() else "Festpreis")

    def _tag_waerme_kwh(self, aussen: float | None) -> tuple[float | None, str]:
        """Wärmebedarf des Hauses je Tag (kWh): gelernt, aus der Abkühlung oder grob geschätzt."""
        if aussen is None:
            return None, ""
        v = self.haus.kwh_tag(aussen)
        if v is not None:
            return v, "gelernt"
        r = self.lern.rate(aussen)[0]
        if r is not None:
            return r * self.cap_wh_k() / 1000 * 24, "aus Abkühlung"
        miner_tag = self.profil_max() * len(self.miners()) / 1000 * 24
        return miner_tag * max(0.0, min(1.0, (18 - aussen) / 30)), "geschätzt"

    def _rent_solar(self, r: dict[str, Any], cfg: dict[str, Any]) -> dict[str, Any]:
        """Wie viel des Miner-Stroms kommt von der Sonne – jetzt, heute und morgen – und was kostet das Heizen dann?"""
        einsp = float(cfg.get("einspeiseverguetung") or 0) * 100
        anteil = float(cfg.get("wasseranteil") or 90) / 100
        miner_kw = self.profil_max() * len(self.miners()) / 1000
        grund_kw = float(cfg.get("grundlast_w") or 400) / 1000
        netz_ct = r["jetzt_ct"]
        # jetzt: Anteil PV am Miner-Strom
        p_miner = self.total_power()
        ueb = self.f("pv") or 0.0
        erz = self.f("pv_erzeugung") if self.ent("pv_erzeugung") else None
        if p_miner > 50:
            frei = (erz - grund_kw * 1000) if erz is not None else (ueb + p_miner if ueb > 30 else 0.0)
            pv_anteil = max(0.0, min(1.0, frei / p_miner))
        else:
            frei = (erz - grund_kw * 1000) if erz is not None else ueb
            pv_anteil = 1.0 if frei >= max(300.0, miner_kw * 1000 * 0.5) else max(0.0, frei / max(1.0, miner_kw * 1000))
        misch = pv_anteil * einsp + (1 - pv_anteil) * netz_ct
        out: dict[str, Any] = {
            "einspeise_ct": round(einsp, 2),
            "pv_anteil": round(pv_anteil, 2),
            "misch_ct": round(misch, 2),
            "lohnt_misch": misch < r["grenze_ct"],
        }
        # Prognose heute (Rest) und morgen
        tage = []
        jetzt = dt_util.now()
        speicher = float(cfg.get("hat_speicher") or 0) and float(cfg.get("speicher_prio") or 0)
        for key, d in (("heute", jetzt.date()), ("morgen", jetzt.date() + timedelta(days=1))):
            aussen = self._tag_aussen(d)
            waerme, quelle = self._tag_waerme_kwh(aussen)
            pv = self.prog("rest" if key == "heute" else "morgen")
            sonne_h = self._tag_sonne_h(d)
            rest_h = 24.0
            if key == "heute":
                rest_h = max(0.0, 24 - jetzt.hour - jetzt.minute / 60)
                sonne_h = max(0.0, min(sonne_h, 16.5 - jetzt.hour - jetzt.minute / 60))
                if waerme is not None:
                    waerme *= rest_h / 24
            if waerme is None:
                tage.append({"tag": key, "datum": d.isoformat(), "aussen": aussen, "pv_kwh": pv, "fehlt": "Außentemperatur"})
                continue
            strom = min(waerme / max(0.3, anteil), miner_kw * rest_h)
            pv_frei = max(0.0, (pv or 0.0) - grund_kw * sonne_h)
            if speicher:
                soc = self.soc()
                voll = (100 - soc) / 100 if (key == "heute" and soc is not None) else 0.5
                pv_frei = max(0.0, pv_frei - voll * self.speicher_kwh())
            pv_miner = min(pv_frei, miner_kw * sonne_h, strom)
            netz = max(0.0, strom - pv_miner)
            preis, preis_q = self._tag_preis_ct(d)
            netz_lohnt = preis < r["grenze_ct"]
            ertrag = strom * r["mining_ct"]
            ersatz_alles = strom * r["waerme_ct"]  # Kosten, wenn Öl/Holz die ganze Wärme liefert
            kosten_alles = pv_miner * einsp + netz * preis - ertrag
            # nur PV nutzen, Rest heizt der Ersatz
            kosten_pv = pv_miner * einsp - pv_miner * r["mining_ct"] + netz * r["waerme_ct"]
            if netz <= 0.05 or netz_lohnt:
                empf, kosten = ("alles", kosten_alles)
            else:
                empf, kosten = ("nur_pv", kosten_pv)
            tage.append({
                "tag": key, "datum": d.isoformat(), "aussen": round(aussen, 1),
                "waerme_kwh": round(waerme, 1), "quelle": quelle,
                "strom_kwh": round(strom, 1), "pv_kwh": round(pv, 1) if pv is not None else None,
                "pv_miner_kwh": round(pv_miner, 1), "netz_kwh": round(netz, 1),
                "preis_ct": round(preis, 2), "preis_quelle": preis_q,
                "misch_ct": round((pv_miner * einsp + netz * preis) / strom, 2) if strom > 0 else None,
                "netz_lohnt": netz_lohnt, "empfehlung": empf,
                "kosten_eur": round(kosten / 100, 2), "ersatz_eur": round(ersatz_alles / 100, 2),
                "ersparnis_eur": round((ersatz_alles - kosten) / 100, 2),
                "ertrag_eur": round((pv_miner if empf == "nur_pv" else strom) * r["mining_ct"] / 100, 2),
            })
        out["tage"] = tage
        return out

    def _schwellen(self) -> tuple[float, int, float]:
        """Preisgrenzen (billig ct, günstigste N Stunden, teuer ct) – mit Rentabilität, wenn eingeschaltet."""
        cfg = self._settings()
        billig = float(cfg.get("dyn_billig_ct") or 0)
        n = int(float(cfg.get("dyn_billig_stunden") or 0))
        teuer = float(cfg.get("dyn_teuer_ct") or 0)
        if cfg.get("rentabel_steuern") and self.rent:
            billig = max(billig, self.rent["grenze_kuehler_ct"])
            teuer = min(teuer, self.rent["grenze_ct"]) if teuer > 0 else self.rent["grenze_ct"]
        return billig, n, teuer

    async def async_load(self) -> None:
        from homeassistant.helpers.storage import Store

        self._store = Store(self.hass, 1, STORE_KEY)
        data = await self._store.async_load() or {}
        self.lern = Abkuehlung(data.get("kurve"))
        self.test_ergebnis = data.get("effizienztest") or {}
        self.labor = Labor(self, data.get("labor"))
        from .hauswaerme import Hauswaerme

        self.haus = Hauswaerme(data.get("haus"))
        from .pool import BraiinsPool

        self.pool = BraiinsPool(self.hass, data.get("pool"))
        self._jb_jahr = int(data.get("jb_jahr") or 0)
        from .lotto import Lotto

        self.lotto = Lotto(self, data.get("lotto"))
        from .pvcheck import PvCheck

        self.pvcheck = PvCheck(data.get("pvcheck"))
        from .prognose import Prognose

        self.prognose = Prognose(data.get("prognose"))
        from .hand import Handbetrieb

        self.handb = Handbetrieb(self, data.get("hand"))
        self.km.laden(data.get("km"))
        self.raeume.laden(data.get("raeume"))
        self.waechter.laden(data.get("waechter"))
        self.haushalt.laden(data.get("haushalt"))
        self.strom.laden(data.get("strom"))
        self.urlaub.laden(data.get("urlaub"))
        self.ex2.laden(data.get("ex2"))
        self.strat.laden(data.get("strat"))
        self.ki.laden(data.get("ki"))
        self.eplan.laden(data.get("eplan"))
        self.effizienz.grundlast.laden(data.get("effizienz"))
        self.effizienz.zaehler.laden(data.get("eff_zaehler"))
        self.wtcheck.laden(data.get("wtcheck"))
        if getattr(self, "geraete", None) is not None:
            self.geraete.zaehler_laden(data.get("bidi_zaehler"))
        self.saison.laden(data.get("saison"))
        self.notbetrieb.laden(data.get("notbetrieb"))
        self.flussbilanz.laden(data.get("fluss"))
        self.ziele.laden(data.get("ziele"))
        self.zentrale.laden(data.get("zentrale"))
        self.wache.laden(data.get("wache"))
        self.notfall.laden(data.get("notfall"))
        self.heizopt.laden(data.get("heizopt"))
        self.sparen.laden(data.get("sparen"))
        try:
            from . import beobachten as _bo

            _bo.laden(data.get("beobachten"))
            _er = _ere()

            _er.laden(data.get("ereignisse"))
            self.alltag.laden(data.get("alltag"))
            self.mgesund.laden(data.get("mgesund"))
            self.hv_diag = dict(data.get("hv_diag") or {})
        except Exception:  # noqa: BLE001
            pass
        self.akku.laden(data.get("akku"))
        self.kalender.laden(data.get("kalender"))
        try:
            await self.vorschau.laden()
        except Exception:  # noqa: BLE001
            _LOGGER.debug("Vorschau: Laden fehlgeschlagen", exc_info=True)

    def speicherstand(self) -> dict[str, Any]:
        """Alles Gelernte (Abkühlkurve, Verbrauch, Zähler, Prognose …) – für den Speicher und die Sicherung."""
        return {"kurve": self.lern.daten(), "effizienztest": self.test_ergebnis, "labor": self.labor.daten(), "lotto": self.lotto.daten() if self.lotto else {}, "haus": self.haus.daten(), "pool": self.pool.daten() if self.pool else {}, "jb_jahr": self._jb_jahr, "pvcheck": self.pvcheck.daten() if self.pvcheck else {}, "prognose": self.prognose.daten() if self.prognose else {}, "hand": self.handb.daten(), "km": self.km.daten(), "raeume": self.raeume.daten(), "waechter": self.waechter.daten(), "haushalt": self.haushalt.daten(), "strom": self.strom.daten(), "urlaub": self.urlaub.daten(), "ex2": self.ex2.daten(), "strat": self.strat.daten(), "ki": self.ki.daten(), "saison": self.saison.daten(), "notbetrieb": self.notbetrieb.daten(), "fluss": self.flussbilanz.daten(), "ziele": self.ziele.daten(), "zentrale": self.zentrale.daten(), "wache": self.wache.daten(), "notfall": self.notfall.daten(), "heizopt": self.heizopt.daten(), "sparen": self.sparen.daten(), "akku": self.akku.daten(), "kalender": self.kalender.daten(), "eplan": self.eplan.daten(), "effizienz": self.effizienz.grundlast.daten(), "eff_zaehler": self.effizienz.zaehler.daten(), "wtcheck": self.wtcheck.daten(), "bidi_zaehler": self.geraete.zaehler_daten() if getattr(self, "geraete", None) is not None else {}, "beobachten": _beob_daten(), "ereignisse": _ere_daten(), "alltag": self.alltag.daten(), "mgesund": self.mgesund.daten(), "hv_diag": self.hv_diag}

    def save(self) -> None:
        if self._store and not getattr(self, "_kein_speichern", False):
            self._store.async_delay_save(self.speicherstand, 10)

    def selbsttest(self) -> dict[str, Any]:
        from .selbsttest import pruefen

        self.test_ergebnis_selbst = pruefen(self)
        self._selbst_at = time.monotonic()
        return self.test_ergebnis_selbst

    def _selbsttest_tick(self) -> None:
        jetzt = time.monotonic()
        if not hasattr(self, "_selbst_start"):
            self._selbst_start, self._selbst_at, self._selbst_gemeldet = jetzt, -1e9, ""
        if jetzt - self._selbst_start < 120 or jetzt - self._selbst_at < 6 * 3600:
            return
        try:
            e = self.selbsttest()
        except Exception:  # noqa: BLE001
            _LOGGER.warning("Hauszentrale: Selbsttest fehlgeschlagen", exc_info=True)
            self._selbst_at = jetzt
            return
        fehler = [x["text"] for x in e["punkte"] if x["stufe"] == "fehler"]
        schluessel = "|".join(fehler)
        if fehler and schluessel != self._selbst_gemeldet:
            self._selbst_gemeldet = schluessel
            self.notifier._send("selbsttest", f"🩺 Selbsttest: {len(fehler)} Problem{'e' if len(fehler) > 1 else ''}", " · ".join(fehler[:3]) + (" …" if len(fehler) > 3 else "") + " – Details: Panel › ⚙ › Check & Hilfe.", [], force=True)

    def fluss_daten(self) -> dict[str, Any]:
        """Momentaufnahme aller Energieflüsse (W) für die Energiefluss-Animation."""
        def r(v: float | None) -> float | None:
            return None if v is None else round(v)

        try:
            erz = None
            for rolle in ("pv_erzeugung", "pv2_erzeugung", "pv3_erzeugung", "pv4_erzeugung", "pv5_erzeugung"):
                if self.ent(rolle):
                    v = self.f(rolle)
                    if v is not None:
                        u = str(self.attr(rolle, "unit_of_measurement") or "").lower()
                        erz = (erz or 0.0) + (v * 1000 if u == "kw" else v)
            ueb = self.f("pv")  # + Einspeisung / − Bezug
            akku = self.akku_w()
            miner = max(0.0, self.total_power() or 0.0)
            wp = (self.strat.el_w() or 0.0) if (self.strat.aktiv() or self.ent("wp_leistung")) else 0.0
            wb = [e for e in self.em.cfg()["liste"] if e["typ"] == "wallbox"] if getattr(self, "em", None) else []
            auto = sum(float(self.em.ist(e) or 0) for e in wb)
            if getattr(self, "geraete", None):
                auto += sum(max(0.0, float(g.werte.get("w") or 0)) for g in self.geraete.geraete.values() if g.art == "wallbox" and not g.fehler)
            bidi = [g for g in self.geraete.geraete.values() if g.art == "bidi" and not g.fehler] if getattr(self, "geraete", None) else []
            v2h = sum(max(0.0, -float(g.werte.get("w") or 0)) for g in bidi)  # Auto gibt ans Haus ab
            auto += sum(max(0.0, float(g.werte.get("w") or 0)) for g in bidi)
            km = sum(float(a.get("power") or 0) for a in (self.km.api or {}).values() if isinstance(a, dict) and a.get("ok"))
            haus = None
            if ueb is not None:
                verbrauch = (erz or 0.0) - ueb - (akku or 0.0)
                haus = max(0.0, verbrauch + v2h - miner - wp - auto - km)
            return {
                "pv": r(erz), "netz": r(-ueb) if ueb is not None else None, "akku": r(akku), "akku_soc": self.soc(),
                "haus": r(haus), "miner": r(miner), "wp": r(wp), "auto": r(auto), "v2h": r(v2h) if bidi else None, "auto_soc": next((g.werte.get("soc") for g in bidi if g.werte.get("soc") is not None), None), "km": r(km),
                "wp_th": r(self.strat.th_live) if self.strat.aktiv() else None,
                "miner_th": r(miner * float(self.cfg("wasseranteil") or 90) / 100) if not self.kuehler() else 0,
                "puffer_pct": self.puffer_pct(), "puffer_oben": self.f("puffer_oben"),
                "pv_negativ": list(getattr(self, "_pv_negativ", None) or []) or None,
                "hat": {"pv": erz is not None, "akku": akku is not None, "wp": self.strat.aktiv(), "auto": bool(wb) or bool(bidi), "v2h": bool(bidi), "km": bool(self.km.api), "puffer": self.hat_puffer()},
            }
        except Exception:  # noqa: BLE001
            _LOGGER.debug("Energiefluss nicht berechenbar", exc_info=True)
            return {}

    def zuruecksetzen(self, statistik: bool = True, gelernt: bool = False) -> list[str]:
        """Statistiken (und auf Wunsch Gelerntes) auf null – Einstellungen und Sensor-Zuordnung bleiben."""
        erledigt: list[str] = []
        if statistik:
            from .labor import Labor
            from .lotto import Lotto
            from .pvcheck import PvCheck

            self.labor = Labor(self, None)
            self.lotto = Lotto(self, None)
            self.pvcheck = PvCheck(None)
            self._jb_jahr = 0
            self.handb.zaehler = {}
            self.km.stats, self.km.pstat, self.km.best, self.km.bloecke, self.km.block_zahl = {}, {}, {}, [], 0
            self.strat.tage, self.strat.meldungen, self.strat._starts = {}, [], []
            self.ex2.zaehler, self.ex2.erreicht = {}, {}
            self.strom.verlauf = []
            self.flussbilanz.zuruecksetzen()
            self.waechter.pool = {}
            for z in list(self.hass.data.get("s21_heizung", {}).get("zaehler_sensoren") or []):
                try:
                    z.zuruecksetzen()
                except Exception:  # noqa: BLE001
                    _LOGGER.debug("Zähler nicht zurückgesetzt", exc_info=True)
            erledigt.append("statistik")
        if gelernt:
            from .hauswaerme import Hauswaerme

            self.lern = Abkuehlung(None)
            self.haus = Hauswaerme(None)
            if self.prognose is not None:
                self.prognose.lern = {}
            self.strat.bins, self.strat.hkb = {}, []
            self.raeume.lern, self.raeume.hk_punkte = {}, []
            self.waechter.jth = {}
            self.ki.zuruecksetzen()
            self.sparen.zuruecksetzen()
            self.vorschau.snaps = []
            self.notbetrieb.schichtung = 6.0
            erledigt.append("gelernt")
        self.save()
        self.publish()
        _LOGGER.warning("Hauszentrale: zurückgesetzt (%s)", ", ".join(erledigt) or "nichts")
        return erledigt

    def set_kurve(self, kurve: dict[str, Any] | None) -> None:
        self.lern = Abkuehlung(kurve)
        self.save()

    # ---------------------------------------------------------------- Ausgabe
    @callback
    def publish(self) -> None:
        async_dispatcher_send(self.hass, SIGNAL_UPDATE)

    def attributes(self) -> dict[str, Any]:
        left = max(0, int(self.next_auto - time.monotonic())) if self.mode() == "Automatik" else None
        return {
            "steuerung": self.mode(),
            "phase": self.phase,
            "ziel_watt": self.ziel,
            "grund": self.grund,
            "heizbedarf": self.heizbedarf,
            "warmwasser_laden": self.ww,
            "vorheizen": self.vorheizen,
            "vorheizen_grund": self.vorheiz_grund,
            "notaus": self.notaus,
            "naechste_pruefung_s": left,
            "miner": [
                {"nr": m["nr"], "an": self.s(m["switch"]) == "on", "leistung": round(self.miner_power(m)), "ziel": self.f(m["limit"])}
                for m in self.miners()
            ],
            "miner_leistung": round(self.total_power()),
            "reicht_h": self.reicht.get("reicht_h"),
            "abkuehlung_k_h": self.reicht.get("rate"),
            "abkuehlung_messungen": self.reicht.get("messungen", 0),
            "abkuehlung_aussen": self.reicht.get("aussen"),
            "abkuehlung_kurve": self.lern.daten(),
            "profil": self.profil(),
            "profil_aktiv": self.profil_aktiv(),
            "profil_max_w": round(self.profil_max()),
            "labor": self.labor.status(),
            "kamin_an": self.kamin_an(),
            "hausspeicher_ok": self.speicher_ok,
            "effizienztest": self.test.status() if self.test else self.test_ergebnis,
            "fahrplan": {k: self.fahrplan.get(k) for k in ("voll_um", "kamin_ab", "berechnet")},
            "strompreis_jetzt": round(self.aktueller_preis(), 4),
            "strompreis_dyn": bool(self.preise),
            "tarif_art": "dynamisch" if self.dyn_tarif() else "fest",
            "strompreis_klasse": self.preis_modus_um(dt_util.now()) if self.preise else "",
            "fahrplan_strategie": str(self.cfg("fp_strategie") or "regelung"),
            "anwendung": "ueberschuss" if self.ueberschuss() else "heizung",
            "kuehlung": "luft" if self.luft() else "hydro",
            "einspeise_lohnt": self.einspeise_lohnt(),
            "leise": self.leise(),
            "wolken": self.wolken,
            "abregel": self.abregel,
            "akku_spaeter": self.akku_spaeter(),
            "rangfolge": self._rang,
            "p14a_gedimmt": self.p14a_gedimmt(),
            "em": self.em.daten(),
            "netzladen": self.netzladen,
            "pv_check": self.pvcheck.anzeige(float(self.cfg("pv_check_grenze") or 65)) if self.pvcheck else {},
            "pv_prognose": {**self.prognose.anzeige(dt_util.now()), "eigen": self.prog_eigen()} if self.prognose and self.prognose.roh else {"eigen": self.prog_eigen(), "fehler": self.prognose.fehler if self.prognose else None},
            "hat_puffer": self.hat_puffer(),
            "hk_pumpe": self.hk_pumpe(),
            "pool": {"fehler": self.pool.fehler, "stand": self.pool.stand, "tage": len(self.pool.tage)} if self.pool else {},
            "rentabel": self.rent,
            "haus": {"heute_kwh": self.haus.kwh_tag(self.aussen()), "heizgrenze": (self.haus.modell or {}).get("heizgrenze"), "tage": len(self.haus.punkte)},
            "fahrplan_vorgabe": (self.plan_um(dt_util.now()) or {}).get("grund", ""),
            "lotto": self.lotto.status() if self.lotto else {},
            "hand": self.handb.status(),
            "pumpen_zaehler": self.handb.zaehler_anzeige(),
            "ventil_warnung": self.handb.ventil_warnung,
            "kleinminer": self.km.anzeige(),
            "raeume": self.raeume.anzeige(),
            "wetter": self.wetter.kurz(),
            "muell": self.muell.anzeige()[:8],
            "muell_info": {"quelle": self.muell.quelle, "fehler": self.muell.fehler},
            "spardose": self.spardose.anzeige(),
            "wp": {"sg": self.wq.sg, "grund": self.wq.sg_grund} if self.cfg("wp_sg_aktiv") else {},
            "strategie": self.strat.live(),
            "eplan": self.eplan.kurz(),
            "fluss": self.fluss_daten(),
            "notbetrieb": self.notbetrieb.aktiv,
            "klingel": self.wache.klingel_zuletzt,
            "notfall": list(self.notfall.aktiv.values()),
            "ziel_eingriff": self.ziele.eingriff,
            "solarthermie": self.wq.st_anzeige(),
            "pv_platz": self.pv_platz,
            "kamin_assist": self.kamin.anzeige(),
            "waechter": self.waechter.anzeige(),
            "haushalt_kurz": self._haushalt_kurz(),
            "fuehler": self.fuehler.anzeige(),
            "update": self.update.neu,
            "urlaub": self.urlaub.anzeige(),
            "ex2": self.ex2.anzeige(),
            "puffer_pct": self.puffer_pct(),
            "rent_kurz": {k: (self.rent or {}).get(k) for k in ("misch_ct", "pv_anteil", "jetzt_ct", "grenze_ct", "lohnt_misch", "lohnt_heizen")},
            "frost": self.wq.frost,
        }
