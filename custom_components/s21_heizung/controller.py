"""Regelung des S21: Hand/Automatik, Pumpen-Ablauf, Notaus, Warmwasser, Vorheizen, Hinweise."""

from __future__ import annotations

import asyncio
import logging
import time
from datetime import timedelta
from typing import Any, Callable

from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_interval
from homeassistant.util import dt as dt_util

from .const import MODUS_OPTIONS, NUMBER_ENTITY, NUMBERS, SIGNAL_UPDATE

_LOGGER = logging.getLogger(__name__)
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
    w = [x for x in (i.get("w1"), i.get("w2")) if x is not None]
    if len(w) < 2 or (not kuehler and not ww and unten is None):
        out["grund"] = "Sensorfehler"
        return out
    if max(w) >= i["wmax"]:
        out["grund"] = "Wasser zu heiß"
        return out
    if not kuehler and not hb and not ww:
        out["grund"] = "Puffer voll" + (" und Warmwasser warm" if i.get("ww_aktiv") and i.get("ww_moeglich") else "")
        return out

    cap = i["maxw"]
    if not kuehler and not ww and unten is not None and unten > aus - 5:
        cap = i["minw"] + (aus - unten) / 5 * (i["maxw"] - i["minw"])
    pv = i.get("pv")
    pvw = (max(0.0, i.get("miner_w") or 0) + pv - 100) if pv is not None else 0
    vorrang = not kuehler and oben is not None and oben < i["vor_unter"]
    prog = i.get("prognose")
    sonne = i.get("schwelle", 0) > 0 and prog is not None and prog >= i["schwelle"]
    modus = i.get("modus") or MODUS_OPTIONS[1]

    if kuehler:
        z, g = pvw, "Kühlerbetrieb, nur PV"
    elif modus == "Nur Wärme":
        z, g = cap, "Nur Wärme"
    elif modus == "PV + Wärmevorrang" and vorrang and not sonne:
        z = max(pvw, i["vor_w"])
        g = "Wärmevorrang" if pvw < i["vor_w"] else "PV-Überschuss"
    elif modus == "PV + Wärmevorrang" and vorrang and sonne:
        z, g = pvw, f"PV-Überschuss, Vorrang ausgesetzt (Prognose {prog:.0f} kWh)"
    else:
        z, g = pvw, "PV-Überschuss"
    z = min(z, cap)
    if z < i["minw"]:
        if vorrang and sonne and modus == "PV + Wärmevorrang":
            out["grund"] = f"Warte auf Sonne (Prognose {prog:.0f} kWh)"
        else:
            out["grund"] = "Zu wenig PV" + (" (Kühlerbetrieb)" if kuehler else "")
        return out
    out["watt"] = int(z // 100 * 100)
    extra = []
    if ww:
        extra.append("Warmwasser")
    if cap < i["maxw"]:
        extra.append("Puffer fast voll")
    if i.get("vorheizen") and not kuehler:
        extra.append("Vorheizen")
    out["grund"] = g + (f" ({', '.join(extra)})" if extra else "")
    return out


# --------------------------------------------------------------------------- Regler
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
        self._last_suggest: dict[str, float] = {}

    # ---------------------------------------------------------------- Lesen
    def ent(self, role: str) -> str | None:
        return self._entities().get(role)

    def s(self, role: str) -> str | None:
        eid = self.ent(role)
        st = self.hass.states.get(eid) if eid else None
        return st.state if st else None

    def f(self, role: str) -> float | None:
        return _num(self.s(role))

    def nv(self, key: str) -> float:
        st = self.hass.states.get(NUMBER_ENTITY.format(key))
        v = _num(st.state) if st else None
        return v if v is not None else float(NUMBERS[key][1])

    def cfg(self, key: str) -> Any:
        return self._settings().get(key)

    def mode(self) -> str:
        return self.s("steuerung") or "Hand"

    def kuehler(self) -> bool:
        return self.s("betriebsart") == "Kühler"

    def running(self) -> bool:
        return self.s("miner_switch") == "on" or (self.f("leistung") or 0) > 200

    # ---------------------------------------------------------------- Lebenszyklus
    @callback
    def start(self) -> None:
        self.stop()
        self.phase = "laeuft" if self.running() else "aus"
        self._unsubs.append(async_track_time_interval(self.hass, self._tick, TICK))
        watch = [self.ent(r) for r in ("wasser1", "wasser2", "kuehlpumpe", "ww_temp") if self.ent(r)]
        if watch:
            self._unsubs.append(async_track_state_change_event(self.hass, watch, self._on_safety_change))
        self.next_auto = 0
        self.hass.async_create_task(self._tick(None))

    @callback
    def stop(self) -> None:
        while self._unsubs:
            self._unsubs.pop()()
        if self._task and not self._task.done():
            self._task.cancel()
        self._task = None

    @callback
    def _on_safety_change(self, _event: Event) -> None:
        self.hass.async_create_task(self._safety_and_publish())

    async def _safety_and_publish(self) -> None:
        await self.safety()
        self.publish()

    async def _tick(self, _now: Any) -> None:
        try:
            await self.safety()
            if self.mode() == "Automatik" and not self.busy() and time.monotonic() >= self.next_auto:
                await self.auto()
            await self.weather()
            await self.suggest()
        except Exception:  # noqa: BLE001 – Regelung darf nie stehenbleiben
            _LOGGER.exception("S21 Heizung: Fehler in der Regelung")
        self.publish()

    def busy(self) -> bool:
        return bool(self._task and not self._task.done())

    # ---------------------------------------------------------------- Dienste
    async def call(self, domain: str, service: str, entity_id: str | None, **data: Any) -> None:
        if not entity_id:
            return
        try:
            await self.hass.services.async_call(domain, service, {"entity_id": entity_id, **data}, blocking=True)
        except Exception:  # noqa: BLE001
            _LOGGER.warning("S21 Heizung: %s.%s für %s fehlgeschlagen", domain, service, entity_id)

    async def switch(self, role: str, on: bool) -> None:
        eid = self.ent(role)
        if eid:
            await self.call(eid.split(".")[0], "turn_on" if on else "turn_off", eid)

    def pumps(self) -> list[str]:
        roles = ["kuehlpumpe"]
        if self.cfg("pumpe2_mit") and self.ent("pumpe2") and self.ent("pumpe2") != self.ent("kuehlpumpe"):
            roles.append("pumpe2")
        return roles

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
            if self.cfg("pumpen_gleichzeitig"):
                await asyncio.gather(*(self.switch(p, True) for p in pumps))
            else:
                for n, p in enumerate(pumps):
                    if n:
                        await asyncio.sleep(float(self.cfg("pumpen_abstand_s") or 0))
                    await self.switch(p, True)
            await asyncio.sleep(float(self.cfg("pumpen_vorlauf_s") or 0))
            if self.s("kuehlpumpe") != "on":
                await self.trip("Kühlerpumpe startet nicht")
                return
            if self.ent("power_limit"):
                await self.call("number", "set_value", self.ent("power_limit"), value=watt)
            await self.switch("miner_switch", True)
            self.phase = "laeuft"
        except asyncio.CancelledError:
            raise
        finally:
            self.publish()

    async def sequence_stop(self) -> None:
        """Miner aus, Pumpen nachlaufen lassen, dann aus."""
        try:
            await self.switch("miner_switch", False)
            self.phase = "nachlauf"
            self.ziel = 0
            self.publish()
            await asyncio.sleep(float(self.cfg("pumpen_nachlauf_s") or 0))
            if self.running():
                return
            await self.switch("kuehlpumpe", False)
            if "pumpe2" in self.pumps() and self.cfg("pumpe2_aus"):
                await self.switch("pumpe2", False)
            self.phase = "aus"
        except asyncio.CancelledError:
            raise
        finally:
            self.publish()

    async def set_power(self, watt: int) -> None:
        cur = self.f("power_limit")
        if self.ent("power_limit") and (cur is None or abs(cur - watt) >= 100):
            await self.call("number", "set_value", self.ent("power_limit"), value=watt)
        self.ziel = watt

    # ---------------------------------------------------------------- Handbetrieb
    async def hand_start(self, watt: int | None = None) -> str | None:
        """Start per Knopf. Gibt einen Grund zurück, wenn der Start abgelehnt wird."""
        w = [self.f("wasser1"), self.f("wasser2")]
        if any(x is not None and x >= self.nv("wasser_max") - 2 for x in w):
            return "Wasser zu heiß – Start gesperrt"
        self.notaus = None
        watt = int(watt or self.nv("hand_watt"))
        self.status = f"Hand: Start mit {watt} W ({dt_util.now().strftime('%H:%M')})"
        if self.running() and self.phase == "laeuft":
            await self.set_power(watt)
        else:
            self.run(self.sequence_start(watt))
        self.publish()
        return None

    async def hand_stop(self) -> None:
        self.status = f"Hand: gestoppt ({dt_util.now().strftime('%H:%M')})"
        self.run(self.sequence_stop())
        self.publish()

    async def hand_power_changed(self) -> None:
        if self.mode() == "Hand" and self.phase == "laeuft":
            await self.set_power(int(self.nv("hand_watt")))
            self.publish()

    async def mode_changed(self) -> None:
        self.next_auto = 0
        if self.mode() == "Automatik":
            await self.auto()
        self.publish()

    # ---------------------------------------------------------------- Sicherheit
    async def trip(self, reason: str) -> None:
        """Notaus: Miner sofort aus, Kühlerpumpe an."""
        if self._task and not self._task.done() and asyncio.current_task() is not self._task:
            self._task.cancel()
        first = self.notaus != reason or self.phase != "notaus"
        await self.switch("miner_switch", False)
        await self.switch("kuehlpumpe", True)
        self.phase = "notaus"
        self.ziel = 0
        if first:
            self.notaus = reason
            self.notaus_at = time.monotonic()
            self.status = f"NOTAUS – {reason} ({dt_util.now().strftime('%H:%M')})"
            _LOGGER.warning("S21 Heizung: Notaus – %s", reason)
        self.publish()

    async def safety(self) -> None:
        now = time.monotonic()
        wmax = self.nv("wasser_max")
        w = [self.f("wasser1"), self.f("wasser2")]
        running = self.running()
        hot = [x for x in w if x is not None and x >= wmax]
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
        pump = self.s("kuehlpumpe")
        if running and self.phase != "vorlauf" and pump != "on":
            self._pump_bad_since = self._pump_bad_since or now
            if now - self._pump_bad_since >= 5 or pump in OFF or pump is None:
                await self.trip("Kühlerpumpe aus, obwohl der Miner läuft" if pump == "off" else "Kühlerpumpe nicht erreichbar")
                return
        else:
            self._pump_bad_since = None
        # Warmwasser-Grenze
        wwt = self.f("ww_temp")
        if wwt is not None and wwt >= float(self.cfg("ww_max") or 65) and self.s("ww_ventil") == "on":
            self.ww = False
            await self.switch("ww_ventil", False)
        # Notaus aufheben (Automatik) wenn Ursache weg und 10 min vergangen
        if self.notaus and self.phase == "notaus" and now - self.notaus_at > 600:
            ok = all(x is not None and x < wmax - 3 for x in w) and pump == "on"
            if ok and self.mode() == "Automatik":
                self.notaus = None
                self.phase = "aus"
                self.next_auto = 0

    # ---------------------------------------------------------------- Automatik
    def inputs(self) -> dict[str, Any]:
        cfg = self._settings()
        return {
            "oben": self.f("puffer_oben"),
            "unten": self.f("puffer_unten"),
            "w1": self.f("wasser1"),
            "w2": self.f("wasser2"),
            "pv": self.f("pv"),
            "miner_w": self.f("leistung"),
            "minw": self.nv("min_watt"),
            "maxw": self.nv("max_watt"),
            "aus": self.nv("puffer_aus"),
            "ein": self.nv("puffer_ein"),
            "vor_unter": self.nv("vorrang_unter"),
            "vor_w": self.nv("vorrang_watt"),
            "wmax": self.nv("wasser_max"),
            "schwelle": self.nv("prognose_schwelle"),
            "prognose": self.f("pv_prognose_rest"),
            "modus": self.s("modus"),
            "kuehler": self.kuehler(),
            "ww_aktiv": bool(cfg.get("ww_aktiv")),
            "ww_moeglich": bool(self.ent("ww_ventil")),
            "ww_temp": self.f("ww_temp"),
            "ww_soll": self.nv("ww_soll"),
            "ww_hyst": float(cfg.get("ww_hyst") or 5),
            "vorheizen": self.vorheizen,
            "vorheiz_plus": float(cfg.get("vorheiz_plus") or 0),
        }

    async def auto(self) -> None:
        self.next_auto = time.monotonic() + 60 * float(self.cfg("regel_intervall_min") or 10)
        if self.notaus:
            return
        d = decide(self.inputs(), self.heizbedarf, self.ww)
        self.heizbedarf = d["heizbedarf"]
        if d["ww"] != self.ww or (self.ent("ww_ventil") and (self.s("ww_ventil") == "on") != d["ww"]):
            await self.switch("ww_ventil", d["ww"])
        self.ww = d["ww"]
        self.grund = d["grund"]
        self.status = f"{d['watt']} W – {d['grund']} ({dt_util.now().strftime('%H:%M')})"
        if d["watt"] > 0:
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
                    resp = await self.hass.services.async_call(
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
        morgen = self.f("pv_prognose_morgen")
        if morgen is not None and morgen < float(cfg.get("vorheiz_pv") or 0):
            reasons.append(f"wenig Sonne morgen ({morgen:.0f} kWh)")
        hour = dt_util.now().hour
        self.vorheizen = bool(reasons) and 8 <= hour < 18
        self.vorheiz_grund = ", ".join(reasons)

    # ---------------------------------------------------------------- Hinweis Hähne umstellen
    async def suggest(self) -> None:
        now = time.monotonic()
        if now - self._last_suggest_check < 300:
            return
        self._last_suggest_check = now
        if not self.cfg("push_haehne") or not self.notifier:
            return
        pv = self.f("pv") or 0
        prog = self.f("pv_prognose_rest")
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
        }
