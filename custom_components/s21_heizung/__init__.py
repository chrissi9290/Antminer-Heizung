"""Hauszentrale – eigene Seite in Home Assistant für die Miner-Heizung."""

from __future__ import annotations

import logging
import re
import time
from pathlib import Path
from typing import Any

import voluptuous as vol

from homeassistant.components import frontend, panel_custom, websocket_api
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import CALLBACK_TYPE, Event, HomeAssistant, ServiceCall, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.event import async_call_later, async_track_state_change_event

from .controller import Controller
from .const import (
    BACKUP_TYPE,
    BRAIINS_INTERVAL_S,
    BRAIINS_KEY,
    braiins_rollen,
    BETRIEBSART_ENTITY_ID,
    DOMAIN,
    GROUPS,
    MAX_MINER,
    NUMBER_ENTITY,
    NUMBERS,
    OLD_AUTOMATIONS,
    OLD_BETRIEBSART_IDS,
    OLD_PV_TEMPLATE_IDS,
    PANEL_COMPONENT,
    PANEL_ICON,
    PANEL_TITLE,
    PANEL_URL,
    PV_SENSOR_ENTITY_ID,
    SETTINGS,
    SETTINGS_TEXT,
    STATIC_URL,
    STEP_TITLES,
    VERSION,
)

_LOGGER = logging.getLogger(__name__)

ROLE_KEYS = {key for roles in GROUPS.values() for key, *_ in roles}
SETTINGS_KEY = "_settings"
PLATFORMS = ["sensor", "select", "number", "binary_sensor", "switch"]
OFF_STATES = ("unavailable", "unknown")


def default_entities() -> dict[str, str]:
    """Vorgabe-Zuordnung aller Rollen (leere Vorgaben ausgelassen)."""
    return {key: default for roles in GROUPS.values() for key, default, *_ in roles if default}


def _entities(entry: ConfigEntry) -> dict[str, str]:
    """Zuordnung: Vorgaben für neue Rollen, gespeicherte Werte, bewusst geleerte ("") weglassen."""
    source = entry.options if any(k != SETTINGS_KEY for k in entry.options) else entry.data
    stored = {k: v for k, v in source.items() if k != SETTINGS_KEY and not k.startswith("_")}
    merged = {**default_entities(), **stored}
    # Umstellung ab 0.6: PV-Überschuss kommt immer vom eigenen Sensor der Integration.
    pv = merged.get("pv")
    if pv in OLD_PV_TEMPLATE_IDS:
        merged["pv"] = PV_SENSOR_ENTITY_ID
    elif pv and pv != PV_SENSOR_ENTITY_ID and "netz" not in stored:
        # Bisher war hier der Roh-Sensor eingetragen -> als Netzsensor übernehmen
        merged["netz"] = pv
        merged["pv"] = PV_SENSOR_ENTITY_ID
    # Ab 1.0: Steuerungs-Entitäten kommen immer von der Integration selbst
    for key, default, *_ in GROUPS["steuerung"]:
        merged[key] = default
    for key in NUMBERS:
        merged[key] = NUMBER_ENTITY.format(key)
    return {k: v for k, v in merged.items() if v}


def _settings(entry: ConfigEntry) -> dict[str, Any]:
    return ausstattung({**SETTINGS, **entry.options.get(SETTINGS_KEY, {})}, entry.options.get(SETTINGS_KEY, {}), entry.options)


KESSEL_ARTEN = ("keiner", "oel", "gas", "wp", "pellets", "fernwaerme")


def ausstattung(s: dict[str, Any], gespeichert: dict[str, Any], rollen: Any) -> dict[str, Any]:
    """Ausstattung aus älteren Versionen ableiten (Kessel, Hausspeicher, Warmwasser) und oel_aktiv daraus setzen."""
    kessel = str(s.get("kessel") or "")
    if kessel not in KESSEL_ARTEN:
        kessel = "oel" if float(s.get("oel_aktiv") or 0) else "keiner"
    s["kessel"] = kessel
    if isinstance(s.get("geraete"), list):
        from .geraete.manager import geraete_entdoppeln

        s["geraete"] = geraete_entdoppeln(s["geraete"])
    if isinstance(s.get("pv_seit"), str):
        try:
            from datetime import datetime as _dt

            s["pv_seit"] = _dt.fromisoformat(s["pv_seit"]).timestamp() if s["pv_seit"] else 0.0
        except ValueError:
            s["pv_seit"] = 0.0
    s["oel_aktiv"] = 1.0 if kessel != "keiner" else 0.0  # „Zusatzheizung vorhanden“ – gilt für alle Arten
    if "pv_anlagen" not in gespeichert and any(k in gespeichert for k in ("pv_kwp", "pv2_kwp", "pv3_kwp", "pv4_kwp")):
        # bis 2.8: einzelne Dachflächen mit Wechselrichter-Nummer → Solaranlagen mit je 2 Richtungen
        alt = []
        for i, pre in enumerate(("pv_", "pv2_", "pv3_", "pv4_"), start=1):
            try:
                kwp = float(s.get(f"{pre}kwp") or 0)
            except (TypeError, ValueError):
                kwp = 0.0
            if kwp > 0 or i == 1:
                alt.append((int(float(s.get(f"pv{i}_wr") or (1 if i <= 2 else 2))), kwp or 10.0, s.get(f"{pre}neigung", 30), s.get(f"{pre}ausrichtung", 0)))
        wrs = sorted({a[0] for a in alt})[:5]
        for n, w in enumerate(wrs, start=1):
            fl = [a for a in alt if a[0] == w][:2]
            s[f"a{n}_richtungen"] = float(len(fl))
            for j, (_w, kwp, neig, aus) in enumerate(fl, start=1):
                s[f"a{n}_kwp{j}"], s[f"a{n}_neigung{j}"], s[f"a{n}_ausrichtung{j}"] = kwp, neig, aus
            s[f"a{n}_wr_max_kw"] = s.get("pv_wr_max_kw" if w == 1 else f"wr{w}_max_kw", 0)
        s["pv_anlagen"] = float(max(1, len(wrs)))
    for k, lo, hi in (("pv_anlagen", 1, 5), ("speicher_anzahl", 0, 5)):
        try:
            s[k] = float(max(lo, min(hi, int(float(s.get(k) or lo)))))
        except (TypeError, ValueError):
            s[k] = float(lo)
    if str(s.get("prog_quelle") or "") not in ("eigen", "extern"):
        s["prog_quelle"] = "eigen"
    if str(s.get("prog_modell") or "") not in ("openmeteo", "wetter"):
        s["prog_modell"] = "openmeteo"
    if str(s.get("drossel_quelle") or "") not in ("wasser", "puffer"):
        s["drossel_quelle"] = "wasser"
    for k in ("strompreis", "wp_strompreis"):
        try:
            v = float(s.get(k) or 0)
            if v >= 1.5:  # in Cent eingetragen (z. B. 30) → €/kWh
                s[k] = round(v / 100, 4)
            elif 0 < v < 0.03:  # eine Kommastelle zu weit (0,003 statt 0,30)
                s[k] = round(v * 100, 4)
        except (TypeError, ValueError):
            pass
    if str(s.get("tarif_art") or "") not in ("fest", "dynamisch"):
        s["tarif_art"] = "dynamisch" if (rollen or {}).get("strompreis_dyn") and float(s.get("dyn_steuern") or 0) else "fest"
    if s["tarif_art"] == "fest":
        # Festpreis: alles rund um die Strombörse ruht
        if s.get("fp_strategie") == "boerse":
            s["fp_strategie"] = "regelung"
        s["dyn_steuern"] = 0.0
        s["netzladen_aktiv"] = 0.0
    if "hat_speicher" not in gespeichert:
        s["hat_speicher"] = 1.0 if any((rollen or {}).get(r) for r in ("speicher_soc", "speicher_leistung", "speicher2_soc", "speicher3_soc", "speicher4_soc", "speicher5_soc")) else 0.0
    if "solar_seite" not in gespeichert:
        s["solar_seite"] = 1.0 if (rollen or {}).get("pv_erzeugung") else 0.0
    if "ww_vorhanden" not in gespeichert:
        s["ww_vorhanden"] = 1.0 if (rollen or {}).get("ww_temp") or float(s.get("ww_aktiv") or 0) else 0.0
    if not float(s.get("ww_vorhanden") or 0):
        s["ww_aktiv"] = 0.0
    if not float(s.get("hat_speicher") or 0):
        s["speicher_prio"] = 0.0
    return s


def _entry(hass: HomeAssistant) -> ConfigEntry | None:
    entries = hass.config_entries.async_entries(DOMAIN)
    return entries[0] if entries else None


def _miner_nr(group: str) -> int:
    return int(group[5:]) if group.startswith("miner") and group[5:].isdigit() else 1


def _roles_meta() -> list[dict[str, Any]]:
    return [
        {"group": STEP_TITLES[group][0], "key": key, "label": label, "domains": domains, "miner": _miner_nr(group), "default": default}
        for group, roles in GROUPS.items()
        for key, default, domains, label, _en in roles
    ]


def _validate_settings(value: Any, ignore_unknown: bool = False) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise vol.Invalid("Einstellungen müssen ein Objekt sein")
    out: dict[str, Any] = {}
    for key, val in value.items():
        if key not in SETTINGS:
            if ignore_unknown:
                continue
            raise vol.Invalid(f"Unbekannte Einstellung: {key}")
        if key == "hk_vergleich":
            from .heizkosten import QUELLEN

            out[key] = [str(x) for x in (val or []) if str(x) in QUELLEN][:10] if isinstance(val, list) else []
            continue
        if key == "tarif_vergleich":
            if not isinstance(val, list):
                raise vol.Invalid("tarif_vergleich: Liste erwartet")
            liste = []
            for t in val[:6]:
                if not isinstance(t, dict):
                    continue
                def zahl(x: Any, d: float = 0.0) -> float:
                    try:
                        return max(0.0, min(500.0, float(x)))
                    except (TypeError, ValueError):
                        return d
                liste.append({"name": str(t.get("name") or "Tarif")[:40], "art": "dynamisch" if t.get("art") == "dynamisch" else "fest",
                              "ct": zahl(t.get("ct")), "aufschlag_ct": zahl(t.get("aufschlag_ct")), "grund_eur_monat": zahl(t.get("grund_eur_monat"))})
            out[key] = liste
            continue
        if key in ("uebersicht_aus", "uebersicht_reihe"):
            out[key] = [str(x)[:30] for x in val][:60] if isinstance(val, list) else []
            continue
        if key in ("wp_preis_art", "design", "akzent"):
            erlaubt = {"wp_preis_art": ("", "tarif", "haus"), "design": ("modern", "klassisch"), "akzent": ("teal", "blau", "violett", "gruen", "orange", "rose")}[key]
            if str(val) not in erlaubt:
                raise vol.Invalid(f"{key}: ungültiger Wert")
            out[key] = str(val)
            continue
        if key == "fp_zeiten":
            from .planer import zeiten_pruefen

            try:
                out[key] = zeiten_pruefen(val)
            except (ValueError, TypeError) as err:
                raise vol.Invalid(str(err)) from err
        elif key in ("fp_strategie", "fp_ausserhalb"):
            v = cv.string(val).strip()
            if v not in (("regelung", "pv", "boerse", "waerme", "manuell") if key == "fp_strategie" else ("regelung", "aus", "pv")):
                raise vol.Invalid(f"{key}: ungültiger Wert {v}")
            out[key] = v
        elif key == "em":
            from .energiemanager import em_pruefen

            out[key] = em_pruefen(val)
        elif key == "raeume":
            from .raeume import raeume_pruefen

            out[key] = raeume_pruefen(val)
        elif key == "haus":
            from .haus import haus_pruefen

            out[key] = haus_pruefen(val)
        elif key == "sparen":
            from .sparen import sparen_pruefen

            out[key] = sparen_pruefen(val)
        elif key == "oeltank":
            from .oeltank import oeltank_pruefen

            out[key] = oeltank_pruefen(val) if val else {}
        elif key == "kalender":
            from .kalender import kalender_pruefen

            out[key] = kalender_pruefen(val)
        elif key == "archiv":
            from .archiv import archiv_pruefen

            out[key] = archiv_pruefen(val)
        elif key == "esp_sensoren":
            from .display import esp_sensoren_pruefen

            out[key] = esp_sensoren_pruefen(val)
        elif key == "notfallmappe":
            from .display import _sauber

            if not isinstance(val, dict):
                raise vol.Invalid("Notfall-Mappe: Objekt erwartet")
            out[key] = _sauber(val)
        elif key == "displays":
            from .display import displays_pruefen

            out[key] = displays_pruefen(val)
        elif key == "ep_fenster":
            from .energieplan import fenster_pruefen

            try:
                out[key] = fenster_pruefen(val)
            except ValueError as err:
                raise vol.Invalid(str(err)) from err
        elif key == "ep_lasten":
            from .energieplan import lasten_pruefen

            try:
                out[key] = lasten_pruefen(val)
            except ValueError as err:
                raise vol.Invalid(str(err)) from err
        elif key == "ep_raeume_liste":
            if not isinstance(val, list):
                raise vol.Invalid("Räume: Liste erwartet")
            out[key] = [str(x)[:40] for x in val[:50]]
        elif key == "netz_m3":
            from .tarife import m3_pruefen

            try:
                out[key] = m3_pruefen(val) if val else {}
            except ValueError as err:
                raise vol.Invalid(str(err)) from err
        elif key == "tarif_quelle":
            if val not in ("sensor", "boerse", "awattar", "tibber"):
                raise vol.Invalid("Preisquelle unbekannt")
            out[key] = val
        elif key == "geraete":
            from .geraete.manager import geraete_pruefen

            try:
                out[key] = geraete_pruefen(val)
            except ValueError as err:
                raise vol.Invalid(str(err)) from err
        elif key == "notstrom_stufe":
            if val not in ("minor", "moderate", "severe", "extreme"):
                raise vol.Invalid("Warnstufe unbekannt")
            out[key] = val
        elif key == "ep_akku_art":
            if val not in ("keine", "direkt", "schalter", "select", "reserve", "skripte"):
                raise vol.Invalid("Speicher-Steuerung unbekannt")
            out[key] = val
        elif key in ("nav_reihe", "nav_aus"):
            from .display import nav_pruefen

            out[key] = nav_pruefen(val)
        elif key == "heizopt":
            from .heizopt import heizopt_pruefen

            out[key] = heizopt_pruefen(val)
        elif key == "notfall":
            from .notfall import notfall_pruefen

            out[key] = notfall_pruefen(val)
        elif key == "wache":
            from .ueberwachung import wache_pruefen

            out[key] = wache_pruefen(val)
        elif key == "haushalt":
            from .haushalt import haushalt_pruefen

            out[key] = haushalt_pruefen(val)
        elif key == "km":
            from .kleinminer import km_pruefen

            out[key] = km_pruefen(val)
        elif key in SETTINGS_TEXT:
            out[key] = cv.string(val).strip() if val is not None else ""
        else:
            num = vol.Coerce(float)(val)
            if key in ("wetter_lat", "wetter_lon", "wp_grenze_aussen", "kv_grenze", "ow_aussen_kalt"):
                pass
            elif "ausrichtung" in key:
                num = ((num + 180) % 360) - 180  # −180 … 180, 0 = Süd, −90 = Ost
            elif num < 0:
                raise vol.Invalid(f"{key} darf nicht negativ sein")
            if key == "miner_anzahl":
                num = float(max(1, min(MAX_MINER, round(num))))
            out[key] = num
    return out


# ---------------------------------------------------------------- Push-Nachrichten
class Notifier:
    """Schickt Push-Nachrichten bei Notaus, Pumpenausfall und Miner offline."""

    COOLDOWN = 600  # s zwischen gleichen Meldungen

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self._unsubs: list[CALLBACK_TYPE] = []
        self._last: dict[str, float] = {}
        self._offline_timer: CALLBACK_TYPE | None = None

    @callback
    def start(self) -> None:
        self.stop()
        ents = _entities(self.entry)
        watch = [ents[r] for r in ("status", "kuehlpumpe", "pumpe_kuehler", *self._miner_roles()) if ents.get(r)]
        if watch:
            self._unsubs.append(async_track_state_change_event(self.hass, watch, self._on_state))
        self._unsubs.append(self.hass.bus.async_listen("mobile_app_notification_action", self._on_action))

    def _miner_roles(self) -> list[str]:
        return ["miner_switch", *(f"m{k}_switch" for k in range(2, MAX_MINER + 1))]

    @callback
    def stop(self) -> None:
        while self._unsubs:
            self._unsubs.pop()()
        if self._offline_timer:
            self._offline_timer()
            self._offline_timer = None

    def _num(self, entity_id: str | None) -> float | None:
        state = self.hass.states.get(entity_id) if entity_id else None
        try:
            return float(state.state) if state else None
        except (TypeError, ValueError):
            return None

    @callback
    def _on_state(self, event: Event) -> None:
        ents = _entities(self.entry)
        cfg = _settings(self.entry)
        entity_id = event.data["entity_id"]
        new = event.data.get("new_state")
        old = event.data.get("old_state")
        if new is None:
            return
        ctrl = self.hass.data.get(DOMAIN, {}).get("controller")
        power = ctrl.total_power() if ctrl else (self._num(ents.get("leistung")) or 0)

        if entity_id == ents.get("status") and cfg.get("push_notaus"):
            if new.state.startswith("NOTAUS") and not (old and old.state.startswith("NOTAUS")):
                self._send(
                    "notaus",
                    "⛔ Miner Notaus",
                    new.state,
                    [
                        {"action": "S21_PUMPE_AN", "title": "Pumpe einschalten"},
                        {"action": "S21_MINER_STOP", "title": "Miner stoppen"},
                    ],
                )
        elif entity_id in (ents.get("kuehlpumpe"), ents.get("pumpe_kuehler")) and cfg.get("push_pumpe"):
            pname = "Notkühler-Pumpe" if entity_id == ents.get("pumpe_kuehler") else "Kühlerpumpe"
            aktiv = ctrl.main_pump() if ctrl else "kuehlpumpe"
            if new.state in OFF_STATES and power > 200 and ents.get(aktiv) == entity_id:
                self._send(
                    "pumpe",
                    f"🚨 {pname} nicht erreichbar",
                    f"Der Miner zieht {power:.0f} W, die {pname} meldet sich nicht.",
                    [
                        {"action": "S21_MINER_STOP", "title": "Miner stoppen"},
                        {"action": "S21_PUMPE_AN", "title": "Pumpe einschalten"},
                    ],
                )
        elif entity_id in [ents.get(r) for r in self._miner_roles()] and cfg.get("push_offline"):
            if new.state in OFF_STATES:
                if self._offline_timer:
                    self._offline_timer()
                self._offline_timer = async_call_later(self.hass, 300, self._check_offline)
            elif self._offline_timer:
                self._offline_timer()
                self._offline_timer = None

    @callback
    def _check_offline(self, _now: Any) -> None:
        self._offline_timer = None
        ents = _entities(self.entry)
        weg = []
        for n, role in enumerate(self._miner_roles(), start=1):
            state = self.hass.states.get(ents.get(role, "")) if ents.get(role) else None
            if state and state.state in OFF_STATES:
                weg.append(f"Miner {n}")
        if weg:
            self._send("offline", "⚠️ Miner offline", f"{', '.join(weg)} seit 5 Minuten nicht erreichbar.", [])

    def _send(self, kind: str, title: str, message: str, actions: list[dict], force: bool = False, bild: str | None = None) -> bool:
        try:
            from . import ereignisse

            if force or time.monotonic() - self._last.get(kind, -1e9) >= self.COOLDOWN:
                ereignisse.merken("push", title, message, "push")
        except Exception:  # noqa: BLE001
            pass
        service = str(_settings(self.entry).get("notify_dienst") or "").strip()
        if not service:
            return False
        if service.startswith("notify."):
            service = service.split(".", 1)[1]
        now = time.monotonic()
        if not force and now - self._last.get(kind, -1e9) < self.COOLDOWN:
            return False
        self._last[kind] = now
        data: dict[str, Any] = {
            "tag": f"s21_{kind}",
            "url": f"/{PANEL_URL}",
            "clickAction": f"/{PANEL_URL}",
            "priority": "high",
            "ttl": 0,
            "push": {"interruption-level": "time-sensitive"},
        }
        if actions:
            data["actions"] = actions
        if bild:
            data["image"] = bild
            data["attachment"] = {"url": bild, "content-type": "jpeg"}
        if kind == "klingel_ruhe":
            data["push"] = {"interruption-level": "passive"}
            data["importance"] = "low"
        if kind == "wache":
            data["push"] = {"interruption-level": "critical" if _settings(self.entry).get("wache_kritisch") else "time-sensitive"}
            data["channel"] = "Hauszentrale Alarm"
            data["tag"] = f"s21_wache_{int(now)}"
        self.hass.async_create_task(
            self.hass.services.async_call(
                "notify", service, {"title": title, "message": message, "data": data}, blocking=False
            )
        )
        return True

    def an_alle(self, title: str, message: str) -> int:
        """Notfall: an alle Handys mit der Home-Assistant-App (notify.mobile_app_*), außer dem schon benachrichtigten."""
        haupt = str(_settings(self.entry).get("notify_dienst") or "").strip().split(".", 1)[-1]
        n = 0
        for dienst in (self.hass.services.async_services().get("notify") or {}):
            if not dienst.startswith("mobile_app_") or dienst == haupt:
                continue
            self.hass.async_create_task(self.hass.services.async_call("notify", dienst, {
                "title": title, "message": message,
                "data": {"push": {"interruption-level": "critical"}, "channel": "Hauszentrale Alarm", "priority": "high", "ttl": 0, "tag": f"s21_notfall_{int(time.monotonic())}"},
            }, blocking=False))
            n += 1
        return n

    @callback
    def _on_action(self, event: Event) -> None:
        action = event.data.get("action")
        if isinstance(action, str) and action.startswith("S21_WACHE|"):
            ctrl_w = self.hass.data.get(DOMAIN, {}).get("controller")
            if ctrl_w is not None:
                self.hass.async_create_task(ctrl_w.wache.push_aktion(action.split("|", 1)[1]))
            return
        if isinstance(action, str) and action.startswith("S21_KM|"):
            teile = action.split("|", 2)
            ctrl_km = self.hass.data.get(DOMAIN, {}).get("controller")
            if ctrl_km and len(teile) == 3 and teile[1] != "ok":
                self.hass.async_create_task(ctrl_km.km.push_aktion(teile[1], teile[2]))
            return
        ents = _entities(self.entry)
        ctrl0 = self.hass.data.get(DOMAIN, {}).get("controller")
        pump_role = ctrl0.main_pump() if ctrl0 else "kuehlpumpe"
        if action == "S21_PUMPE_AN" and ents.get(pump_role):
            eid = ents[pump_role]
            self.hass.async_create_task(
                self.hass.services.async_call(eid.split(".")[0], "turn_on", {"entity_id": eid})
            )
        elif action == "S21_MINER_STOP":
            ctrl = self.hass.data.get(DOMAIN, {}).get("controller")
            if ctrl:
                self.hass.async_create_task(ctrl.hand_stop())
            elif ents.get("miner_switch"):
                self.hass.async_create_task(
                    self.hass.services.async_call("switch", "turn_off", {"entity_id": ents["miner_switch"]})
                )
        elif action in ("S21_KUEHLER", "S21_PUFFER"):
            self.hass.async_create_task(
                self.hass.services.async_call(
                    "select",
                    "select_option",
                    {"entity_id": BETRIEBSART_ENTITY_ID, "option": "Kühler" if action == "S21_KUEHLER" else "Puffer"},
                )
            )


# ---------------------------------------------------------------- Websocket
@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/config"})
@callback
def ws_get_config(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Zuordnung, Rollen und Einstellungen an die Seite liefern."""
    entry = _entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_configured", "Hauszentrale ist nicht eingerichtet")
        return
    connection.send_result(
        msg["id"],
        {"entities": _entities(entry), "roles": _roles_meta(), "settings": _settings(entry), "version": VERSION, "braiins": _braiins_info(hass, entry)},
    )


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/set_entities",
        vol.Required("entities"): {cv.string: vol.Any(None, "", cv.entity_id)},
    }
)
@websocket_api.require_admin
@callback
def ws_set_entities(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Zuordnung von der Seite speichern."""
    entry = _entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_configured", "Hauszentrale ist nicht eingerichtet")
        return
    unknown = set(msg["entities"]) - ROLE_KEYS
    if unknown:
        connection.send_error(msg["id"], "invalid_role", f"Unbekannte Rollen: {', '.join(sorted(unknown))}")
        return
    # Geleerte Rollen als "" speichern, damit sie nicht wieder mit Vorgaben gefüllt werden
    stored = {k: v for k, v in entry.options.items() if k != SETTINGS_KEY} or dict(entry.data)
    new = {**stored, **{key: value or "" for key, value in msg["entities"].items()}}
    options = {**new, SETTINGS_KEY: entry.options.get(SETTINGS_KEY, {})}
    hass.config_entries.async_update_entry(entry, options=options)
    connection.send_result(msg["id"], {"entities": _entities(entry)})


@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMAIN}/set_settings", vol.Required("settings"): _validate_settings}
)
@websocket_api.require_admin
@callback
def ws_set_settings(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Preise, Grenzwerte und Push-Einstellungen speichern."""
    entry = _entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_configured", "Hauszentrale ist nicht eingerichtet")
        return
    stored = {k: v for k, v in entry.options.items() if k != SETTINGS_KEY} or dict(entry.data)
    options = {**stored, SETTINGS_KEY: {**entry.options.get(SETTINGS_KEY, {}), **msg["settings"]}}
    hass.config_entries.async_update_entry(entry, options=options)
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    token = str(msg["settings"].get("pool_token") or "")
    if token and ctrl is not None and getattr(ctrl, "pool", None) is not None:
        hass.async_create_task(ctrl.pool.abrufen(token, sofort=True))  # neuer Token: Pool-Daten gleich holen
    connection.send_result(msg["id"], {"settings": _settings(entry)})


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/test_notify"})
@websocket_api.require_admin
@callback
def ws_test_notify(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Testnachricht an den eingestellten Dienst."""
    notifier: Notifier | None = hass.data.get(DOMAIN, {}).get("notifier")
    if notifier is None:
        connection.send_error(msg["id"], "not_configured", "Hauszentrale ist nicht eingerichtet")
        return
    ok = notifier._send(
        "test",
        "✅ Hauszentrale",
        "Testnachricht – Push-Nachrichten funktionieren.",
        [{"action": "S21_PUMPE_AN", "title": "Pumpe einschalten"}],
        force=True,
    )
    if not ok:
        connection.send_error(msg["id"], "no_service", "Kein Benachrichtigungsdienst eingestellt")
        return
    connection.send_result(msg["id"], {"sent": True})


def _stored_roles(entry: ConfigEntry) -> dict[str, str]:
    return {k: v for k, v in entry.options.items() if k != SETTINGS_KEY} or {k: v for k, v in entry.data.items() if k != SETTINGS_KEY}


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/export", vol.Optional("gelernt", default=True): bool, vol.Optional("ohne_passwoerter", default=False): bool})
@websocket_api.require_admin
@callback
def ws_export(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Alle Einstellungen, Zuordnungen, Grenzwerte und die gelernte Abkühlkurve als Sicherung."""
    entry = _entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_configured", "Hauszentrale ist nicht eingerichtet")
        return
    daten = _export_daten(hass, entry)
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    if msg.get("gelernt") and ctrl is not None:
        try:
            import json

            daten["gelernt"] = json.loads(json.dumps(ctrl.speicherstand(), default=str))
        except Exception:  # noqa: BLE001
            _LOGGER.debug("Sicherung: Gelerntes nicht exportierbar", exc_info=True)
    if msg.get("ohne_passwoerter"):
        daten = _ohne_geheimnisse(daten)
    connection.send_result(msg["id"], daten)


def _geheimnisse_behalten(neu: dict[str, Any], alt: dict[str, Any]) -> dict[str, Any]:
    """Sicherung ohne Passwörter: leere Passwörter/Schlüssel durch die schon gespeicherten ersetzen."""
    for k, v in list(neu.items()):
        if GEHEIM.search(k) and v == "" and alt.get(k):
            neu[k] = alt[k]
    if isinstance(neu.get("geraete"), list):
        bisher = {g.get("id"): g for g in alt.get("geraete") or [] if isinstance(g, dict)}
        for g in neu["geraete"]:
            if isinstance(g, dict) and g.get("id") in bisher:
                for k in [k for k in g if GEHEIM.search(k)]:
                    if g[k] == "" and bisher[g["id"]].get(k):
                        g[k] = bisher[g["id"]][k]
    return neu


GEHEIM = re.compile(r"(passwort|password|token|secret|api_key|zugang)", re.I)


def _ohne_geheimnisse(d: Any) -> Any:
    """Passwörter/Schlüssel leeren – zum Weitergeben einer Sicherung."""
    if isinstance(d, dict):
        return {k: ("" if GEHEIM.search(str(k)) and isinstance(v, str) else _ohne_geheimnisse(v)) for k, v in d.items()}
    if isinstance(d, list):
        return [_ohne_geheimnisse(x) for x in d]
    return d


def _export_daten(hass: HomeAssistant, entry: ConfigEntry, version: str = VERSION) -> dict[str, Any]:
    numbers = {}
    for key in NUMBERS:
        st = hass.states.get(NUMBER_ENTITY.format(key))
        try:
            numbers[key] = float(st.state) if st else None
        except (TypeError, ValueError):
            numbers[key] = None
    selects = {}
    for key, default, *_ in GROUPS["steuerung"]:
        if default.startswith("select."):
            st = hass.states.get(default)
            selects[key] = st.state if st and st.state not in OFF_STATES else None
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    return {
        "typ": BACKUP_TYPE,
        "version": version,
        "erstellt": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "zuordnung": {k: v for k, v in _stored_roles(entry).items() if k in ROLE_KEYS},
        "einstellungen": _settings(entry),
        "grenzwerte": {k: v for k, v in numbers.items() if v is not None},
        "auswahl": {k: v for k, v in selects.items() if v},
        "abkuehlung": ctrl.lern.daten() if ctrl else {},
    }


# ---------------------------------------------------------------- Automatische Sicherung bei Updates
BACKUP_DIR = "s21_heizung_sicherungen"


async def _auto_backup(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Beim ersten Start einer neuen Version: Stand von vorher als Datei sichern (die letzten 10 bleiben)."""
    import asyncio
    import json

    from homeassistant.helpers.storage import Store

    store = Store(hass, 1, f"{DOMAIN}.version")
    alt = (await store.async_load() or {}).get("version")
    if alt == VERSION:
        return
    await store.async_save({"version": VERSION})
    if not alt or not float(_settings(entry).get("backup_auto", 1) or 0):
        return
    await asyncio.sleep(45)  # Zahlen- und Auswahl-Entitäten erst anlegen lassen
    daten = _export_daten(hass, entry, version=alt)
    ordner = Path(hass.config.path(BACKUP_DIR))
    name = f"sicherung_{alt}_vor_{VERSION}_{time.strftime('%Y-%m-%d_%H-%M')}.json"

    def schreiben() -> None:
        ordner.mkdir(exist_ok=True)
        (ordner / name).write_text(json.dumps(daten, ensure_ascii=False, indent=1), encoding="utf-8")
        for alt_datei in sorted(ordner.glob("sicherung_*_vor_*.json"), key=lambda f: f.stat().st_mtime)[:-10]:
            alt_datei.unlink(missing_ok=True)

    try:
        await hass.async_add_executor_job(schreiben)
        _LOGGER.info("Hauszentrale: Sicherung vor dem Update auf %s angelegt: %s", VERSION, name)
    except OSError:
        _LOGGER.warning("Hauszentrale: Sicherung vor dem Update fehlgeschlagen", exc_info=True)


NACHT_BEHALTEN = 14


async def _nacht_sicherung(hass: HomeAssistant, entry: ConfigEntry) -> str | None:
    """Jede Nacht (03:17): Einstellungen, Zuordnungen und alles Gelernte sichern, die letzten 14 Nächte behalten."""
    import json

    if not float(_settings(entry).get("backup_nacht", 1) or 0):
        return None
    daten = _export_daten(hass, entry)
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    if ctrl is not None:
        try:
            daten["gelernt"] = json.loads(json.dumps(ctrl.speicherstand(), default=str))
        except Exception:  # noqa: BLE001
            _LOGGER.debug("Nacht-Sicherung: Gelerntes nicht lesbar", exc_info=True)
    ordner = Path(hass.config.path(BACKUP_DIR))
    name = f"sicherung_nacht_{time.strftime('%Y-%m-%d_%H-%M')}.json"

    def schreiben() -> None:
        ordner.mkdir(exist_ok=True)
        (ordner / name).write_text(json.dumps(daten, ensure_ascii=False), encoding="utf-8")
        for alt_datei in sorted(ordner.glob("sicherung_nacht_*.json"))[:-NACHT_BEHALTEN]:
            alt_datei.unlink(missing_ok=True)

    try:
        await hass.async_add_executor_job(schreiben)
    except OSError:
        _LOGGER.warning("Hauszentrale: nächtliche Sicherung fehlgeschlagen", exc_info=True)
        return None
    from . import ereignisse

    ereignisse.merken("system", f"Sicherung {name}", "nächtlich / von Hand", "nacht_sicherung")
    return name


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/spotpreise", vol.Required("start"): str, vol.Required("ende"): str})
@websocket_api.async_response
async def ws_spotpreise(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Börsenpreise je Stunde für den Tarif-Rechner (höchstens 13 Monate)."""
    from datetime import date

    from .spotpreis import Spotpreise

    entry = _entry(hass)
    try:
        start, ende = date.fromisoformat(msg["start"]), date.fromisoformat(msg["ende"])
    except ValueError:
        connection.send_error(msg["id"], "invalid", "Datum im Format JJJJ-MM-TT")
        return
    if (ende - start).days > 400 or ende < start:
        connection.send_error(msg["id"], "invalid", "Zeitraum höchstens 13 Monate")
        return
    sp = hass.data.setdefault(DOMAIN, {}).get("spotpreise")
    if sp is None:
        sp = hass.data[DOMAIN]["spotpreise"] = Spotpreise(hass)
    zone = str((_settings(entry) if entry else {}).get("tarif_zone") or "DE-LU")
    connection.send_result(msg["id"], await sp.laden(zone, start, ende))


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/sicherungen", vol.Optional("laden"): str, vol.Optional("jetzt"): bool})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_sicherungen(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Automatische Sicherungen auflisten oder eine davon laden (zum Einspielen über import)."""
    import json

    ordner = Path(hass.config.path(BACKUP_DIR))
    name = msg.get("laden")
    if msg.get("jetzt"):
        entry = _entry(hass)
        if entry is not None:
            einst = dict(_settings(entry))
            if not float(einst.get("backup_nacht", 1) or 0):
                connection.send_error(msg["id"], "aus", "Nächtliche Sicherung ist ausgeschaltet")
                return
            await _nacht_sicherung(hass, entry)

    def lesen() -> Any:
        if name:
            if "/" in name or "\\" in name or not name.startswith("sicherung_"):
                raise ValueError("ungültiger Name")
            return json.loads((ordner / name).read_text(encoding="utf-8"))
        if not ordner.exists():
            return []
        return [{"name": f.name, "groesse": f.stat().st_size, "zeit": f.stat().st_mtime} for f in sorted(ordner.glob("sicherung_*.json"), key=lambda f: f.stat().st_mtime, reverse=True)]

    try:
        res = await hass.async_add_executor_job(lesen)
    except (OSError, ValueError) as err:
        connection.send_error(msg["id"], "not_found", f"Sicherung nicht lesbar: {err}")
        return
    connection.send_result(msg["id"], {"daten": res} if name else {"liste": res})


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/import", vol.Required("data"): dict})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_import(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Sicherung einspielen. Unbekannte Schlüssel werden übersprungen."""
    entry = _entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_configured", "Hauszentrale ist nicht eingerichtet")
        return
    data = msg["data"]
    if data.get("typ") != BACKUP_TYPE:
        connection.send_error(msg["id"], "invalid_backup", "Das ist keine Sicherung der Hauszentrale")
        return
    try:
        roles: dict[str, str] = {}
        for key, value in (data.get("zuordnung") or {}).items():
            if key in ROLE_KEYS:
                roles[key] = cv.entity_id(value) if value else ""
        settings = _validate_settings(_geheimnisse_behalten(dict(data.get("einstellungen") or {}), _settings(entry)), ignore_unknown=True)
    except (vol.Invalid, ValueError) as err:
        connection.send_error(msg["id"], "invalid_backup", f"Sicherung fehlerhaft: {err}")
        return
    options = {**_stored_roles(entry), **roles, SETTINGS_KEY: {**entry.options.get(SETTINGS_KEY, {}), **settings}}
    hass.config_entries.async_update_entry(entry, options=options)
    gesetzt = 0
    for key, value in (data.get("grenzwerte") or {}).items():
        if key not in NUMBERS:
            continue
        try:
            v = min(max(float(value), NUMBERS[key][2]), NUMBERS[key][3])
        except (TypeError, ValueError):
            continue
        await hass.services.async_call("number", "set_value", {"entity_id": NUMBER_ENTITY.format(key), "value": v}, blocking=True)
        gesetzt += 1
    for key, default, *_ in GROUPS["steuerung"]:
        option = (data.get("auswahl") or {}).get(key)
        st = hass.states.get(default) if default.startswith("select.") else None
        if option and st and option in (st.attributes.get("options") or []):
            await hass.services.async_call("select", "select_option", {"entity_id": default, "option": option}, blocking=True)
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    gelernt = False
    if ctrl and isinstance(data.get("gelernt"), dict) and data["gelernt"] and getattr(ctrl, "_store", None):
        # alles Gelernte zurückschreiben und die Hauszentrale neu laden (lädt es dann wie nach einem Neustart)
        ctrl._kein_speichern = True
        await ctrl._store.async_save(data["gelernt"])
        hass.async_create_task(hass.config_entries.async_reload(entry.entry_id))
        gelernt = True
    elif ctrl and isinstance(data.get("abkuehlung"), dict):
        ctrl.set_kurve(data["abkuehlung"])
    connection.send_result(
        msg["id"],
        {"zuordnungen": len(roles), "einstellungen": len(settings), "grenzwerte": gesetzt, "gelernt": gelernt, "entities": _entities(entry), "settings": _settings(entry)},
    )


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/test", vol.Required("aktion"): vol.In(["start", "stop"])})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_test(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Effizienztest starten oder abbrechen."""
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    if ctrl is None:
        connection.send_error(msg["id"], "not_configured", "Hauszentrale ist nicht eingerichtet")
        return
    if msg["aktion"] == "start":
        err = await ctrl.test_start()
        if err:
            connection.send_error(msg["id"], "test_refused", err)
            return
    else:
        ctrl.test_stop()
    ctrl.publish()
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/fahrplan", vol.Optional("neu"): bool})
@websocket_api.async_response
async def ws_fahrplan(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Fahrplan heute/morgen (Stundenwerte) für die Seite."""
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    if ctrl is None:
        connection.send_error(msg["id"], "not_configured", "Hauszentrale ist nicht eingerichtet")
        return
    if msg.get("neu") or not ctrl.fahrplan:
        await ctrl.preise_laden(sofort=True)
        await ctrl.fahrplan_rechnen(sofort=True)
    connection.send_result(msg["id"], {**ctrl.fahrplan, "preis_quelle": ctrl._preise_quelle, "preis_jetzt": ctrl.aktueller_preis(), "dyn_steuern": bool(ctrl.cfg("dyn_steuern")), "rentabel": ctrl.rent, "heizvgl": getattr(ctrl, "heizvgl", {}), "rentabel_steuern": bool(ctrl.cfg("rentabel_steuern")), "haus": ctrl.haus_status()})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/lotto",
        vol.Required("aktion"): vol.In(["an", "aus"]),
        vol.Optional("nr"): vol.Coerce(str),
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_lotto(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Solo-Lotto ein- oder ausschalten (alle verbundenen Miner oder einer)."""
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    if ctrl is None or ctrl.lotto is None:
        connection.send_error(msg["id"], "not_configured", "Hauszentrale ist nicht eingerichtet")
        return
    nrs = [msg["nr"]] if msg.get("nr") else sorted(hass.data.get(DOMAIN, {}).get("braiins", {}).keys())
    if not nrs:
        connection.send_error(msg["id"], "not_connected", "Kein Miner direkt verbunden (Einstellungen → Miner verbinden).")
        return
    fehler = []
    for nr in nrs:
        err = await (ctrl.lotto.an(nr) if msg["aktion"] == "an" else ctrl.lotto.aus(nr))
        if err:
            fehler.append(f"Miner {nr}: {err}" if len(nrs) > 1 else err)
    for nr in nrs:
        conn = hass.data.get(DOMAIN, {}).get("braiins", {}).get(nr)
        if conn:
            await conn["coord"].async_request_refresh()
    ctrl.publish()
    if fehler:
        connection.send_error(msg["id"], "failed", " ".join(fehler))
        return
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/hand",
        vol.Optional("rolle", default=""): str,
        vol.Required("aktion"): vol.In(["auto", "hand", "an", "aus", "puffer", "kessel", "alle_auto", "zaehler_reset"]),
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_hand(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Handbetrieb: Gerät auf Auto/Hand stellen oder von Hand schalten."""
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    if ctrl is None:
        connection.send_error(msg["id"], "not_configured", "Hauszentrale ist nicht eingerichtet")
        return
    if msg["aktion"] == "zaehler_reset":
        err = ctrl.handb.zaehler_reset(msg.get("rolle") or "")
    else:
        err = await ctrl.handb.setzen(msg.get("rolle") or "", msg["aktion"])
    ctrl.publish()
    if err:
        connection.send_error(msg["id"], "refused", err)
        return
    connection.send_result(msg["id"], {"hand": ctrl.handb.status()})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/kleinminer",
        vol.Required("aktion"): vol.In(["modus", "alle", "neustart", "liste", "suchen", "pool_alle", "profil", "profil_alle", "tune_start", "tune_abbruch", "tune_alle", "ersatz_alle", "pstat_reset"]),
        vol.Optional("profil", default=""): str,
        vol.Optional("tune_ziel", default=""): str,
        vol.Optional("ziel", default=""): str,
        vol.Optional("modus", default=""): str,
        vol.Optional("liste"): list,
        vol.Optional("subnetz", default=""): str,
        vol.Optional("pool", default=""): str,
        vol.Optional("adresse", default=""): str,
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_kleinminer(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Kleine Miner: Modus setzen, alle umstellen, Bitaxe neu starten, Liste speichern."""
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    entry = _entry(hass)
    if ctrl is None or entry is None:
        connection.send_error(msg["id"], "not_configured", "Hauszentrale ist nicht eingerichtet")
        return
    from .kleinminer import km_pruefen

    aktion = msg["aktion"]
    cfg = _settings(entry)
    km = km_pruefen(cfg.get("km") or {})
    err = None
    if aktion == "ersatz_alle":
        from .kleinminer import pool_zerlegen

        url = (msg.get("pool") or str(cfg.get("km_ersatz_pool") or "")).strip()
        ziel = pool_zerlegen(url)
        if not ziel:
            connection.send_error(msg["id"], "invalid", "Ersatz-Pool bitte als stratum+tcp://host:port eintragen")
            return
        stored = {k: v for k, v in entry.options.items() if k != SETTINGS_KEY} or dict(entry.data)
        hass.config_entries.async_update_entry(entry, options={**stored, SETTINGS_KEY: {**entry.options.get(SETTINGS_KEY, {}), "km_ersatz_pool": url}})
        ergebnis = []
        for m in km["liste"]:
            if m.get("ip"):
                ergebnis.append({"name": m["name"], "fehler": await ctrl.km.ersatz_setzen(m, ziel[0], ziel[1])})
        connection.send_result(msg["id"], {"ergebnis": ergebnis, "settings": _settings(entry)})
        return
    if aktion in ("profil", "profil_alle", "tune_start", "tune_abbruch", "tune_alle", "pstat_reset"):
        if aktion == "pstat_reset":
            ctrl.km.pstat = {}
            ctrl.save()
        elif aktion == "tune_alle":
            err = ctrl.km.tune_alle(msg.get("tune_ziel") or str(cfg.get("km_tune_ziel") or "effizienz"))
        elif aktion == "profil":
            err = await ctrl.km.profil_setzen(msg["ziel"], msg.get("profil") or "standard")
        elif aktion == "profil_alle":
            fehler = []
            for m in km["liste"]:
                if m.get("ip"):
                    e = await ctrl.km.profil_setzen(m["id"], msg.get("profil") or "standard")
                    if e and not (msg.get("profil") == "getunt" and "Noch kein" in e):
                        fehler.append(f"{m['name']}: {e}")
            err = "; ".join(fehler) or None
        elif aktion == "tune_start":
            err = ctrl.km.tune_starten(msg["ziel"], msg.get("tune_ziel") or str(cfg.get("km_tune_ziel") or "effizienz"))
        elif aktion == "tune_abbruch":
            ctrl.km.tune_warte = []
            await ctrl.km.tune_abbrechen(msg["ziel"])
        if err:
            connection.send_error(msg["id"], "fehler", err)
            return
        ctrl.publish()
        connection.send_result(msg["id"], {"kleinminer": ctrl.km.anzeige()})
        return
    if aktion == "suchen":
        subnetz = msg.get("subnetz") or ""
        if not subnetz:
            try:
                from homeassistant.components import network

                ip = await network.async_get_source_ip(hass)
                subnetz = ".".join(ip.split(".")[:3]) + ".0/24"
            except Exception:  # noqa: BLE001
                connection.send_error(msg["id"], "no_subnet", "Netz konnte nicht ermittelt werden – bitte IP-Bereich angeben (z. B. 192.168.1.0/24)")
                return
        try:
            gefunden = await ctrl.km.suchen(subnetz)
        except ValueError as e:
            connection.send_error(msg["id"], "invalid", str(e))
            return
        connection.send_result(msg["id"], {"subnetz": subnetz, "miner": gefunden})
        return
    if aktion == "pool_alle":
        from .kleinminer import pool_zerlegen, worker_name
        from .lotto import adresse_ok

        url = (msg.get("pool") or str(cfg.get("solo_pool") or "")).strip()
        adr = (msg.get("adresse") or str(cfg.get("solo_adresse") or "")).strip()
        ziel = pool_zerlegen(url)
        if not ziel:
            connection.send_error(msg["id"], "invalid", "Pool bitte als stratum+tcp://host:port eintragen")
            return
        if not adresse_ok(adr):
            connection.send_error(msg["id"], "invalid", "Das ist keine gültige Bitcoin-Adresse")
            return
        stored = {k: v for k, v in entry.options.items() if k != SETTINGS_KEY} or dict(entry.data)
        hass.config_entries.async_update_entry(entry, options={**stored, SETTINGS_KEY: {**entry.options.get(SETTINGS_KEY, {}), "solo_pool": url, "solo_adresse": adr}})
        ergebnis = []
        for m in km["liste"]:
            if not m.get("ip") or (msg.get("ziel") and m["id"] != msg["ziel"]):
                continue
            fehler = await ctrl.km.pool_setzen(m, ziel[0], ziel[1], f"{adr}.{worker_name(m['name'])}")
            ergebnis.append({"name": m["name"], "fehler": fehler})
        connection.send_result(msg["id"], {"ergebnis": ergebnis, "settings": _settings(entry)})
        return
    if aktion == "liste":
        try:
            km = km_pruefen({"liste": msg.get("liste") or []})
        except vol.Invalid as e:
            connection.send_error(msg["id"], "invalid", str(e))
            return
    elif aktion in ("modus", "alle"):
        if msg["modus"] not in ("aus", "sonne", "immer"):
            connection.send_error(msg["id"], "invalid", "Modus aus, sonne oder immer")
            return
        for m in km["liste"]:
            if aktion == "alle" or m["id"] == msg["ziel"]:
                m["modus"] = msg["modus"]
    elif aktion == "neustart":
        err = await ctrl.km.neustart(msg["ziel"])
    if aktion != "neustart":
        stored = {k: v for k, v in entry.options.items() if k != SETTINGS_KEY} or dict(entry.data)
        hass.config_entries.async_update_entry(entry, options={**stored, SETTINGS_KEY: {**entry.options.get(SETTINGS_KEY, {}), "km": km}})
        ctrl.km.sofort()
        await ctrl.km.tick()
    ctrl.publish()
    if err:
        connection.send_error(msg["id"], "failed", err)
        return
    connection.send_result(msg["id"], {"km": km, "settings": _settings(entry)})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/raeume",
        vol.Required("aktion"): vol.In(["liste", "modus", "boost", "boost_aus", "alle_modus", "abwesend", "boost_alle", "fenster_nicht_offen"]),
        vol.Optional("an"): bool,
        vol.Optional("stunden"): vol.Coerce(float),
        vol.Optional("ziel", default=""): str,
        vol.Optional("modus", default=""): str,
        vol.Optional("temp"): vol.Coerce(float),
        vol.Optional("minuten"): vol.Coerce(float),
        vol.Optional("liste"): list,
    }
)
@websocket_api.async_response
async def ws_raeume(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Räume: Liste speichern (nur Admin), Modus setzen, Boost, Abwesend (auch von der Dashboard-Kachel)."""
    if msg["aktion"] == "liste" and not connection.user.is_admin:
        connection.send_error(msg["id"], "unauthorized", "Nur für Administratoren")
        return
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    entry = _entry(hass)
    if ctrl is None or entry is None:
        connection.send_error(msg["id"], "not_configured", "Hauszentrale ist nicht eingerichtet")
        return
    from .raeume import MODI, raeume_pruefen

    cfg = _settings(entry)
    r = raeume_pruefen(cfg.get("raeume") or {})
    aktion = msg["aktion"]
    speichern = False
    if aktion == "liste":
        try:
            r = raeume_pruefen({"liste": msg.get("liste") or []})
        except vol.Invalid as err:
            connection.send_error(msg["id"], "invalid", str(err))
            return
        speichern = True
    elif aktion in ("modus", "alle_modus"):
        if msg["modus"] not in MODI:
            connection.send_error(msg["id"], "invalid", "Modus auto, manuell oder aus")
            return
        for raum in r["liste"]:
            if aktion == "alle_modus" or raum["id"] == msg["ziel"]:
                raum["modus"] = msg["modus"]
                if msg.get("temp") is not None:
                    raum["manuell"] = round(min(30.0, max(5.0, float(msg["temp"]))) * 2) / 2
        speichern = True
    elif aktion == "boost":
        ctrl.raeume.boost_setzen(msg["ziel"], float(msg.get("minuten") or cfg.get("r_boost_min") or 60), float(msg.get("temp") or cfg.get("r_boost_temp") or 24))
    elif aktion == "boost_aus":
        ctrl.raeume.boost_aus(msg["ziel"])
    elif aktion == "boost_alle":
        for raum in r["liste"]:
            if raum["modus"] != "aus":
                ctrl.raeume.boost_setzen(raum["id"], float(msg.get("minuten") or cfg.get("r_boost_min") or 60), float(msg.get("temp") or cfg.get("r_boost_temp") or 24))
    elif aktion == "fenster_nicht_offen":
        ctrl.heizopt.fenster_nicht_offen(msg["ziel"])
    elif aktion == "abwesend":
        import time as _t

        h = float(msg.get("stunden") or 0)
        ctrl.raeume.abwesend_setzen(bool(msg.get("an")), _t.time() + h * 3600 if h > 0 else None)
    if speichern:
        stored = {k: v for k, v in entry.options.items() if k != SETTINGS_KEY} or dict(entry.data)
        hass.config_entries.async_update_entry(entry, options={**stored, SETTINGS_KEY: {**entry.options.get(SETTINGS_KEY, {}), "raeume": r}})
    ctrl.raeume.sofort()
    await ctrl.raeume.tick()
    ctrl.publish()
    connection.send_result(msg["id"], {"raeume": r, "settings": _settings(entry)})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/strategie",
        vol.Optional("aktion", default="daten"): vol.In(["daten", "neu", "cop_reset", "bericht", "sim", "hkb_reset", "saison_uebernehmen", "saison_ignorieren", "saison_pruefen", "ki_reset", "hashmarkt_neu"]),
        vol.Optional("zeitraum"): str,
        vol.Optional("key"): str,
        vol.Optional("variante"): dict,
    }
)
@websocket_api.async_response
async def ws_strategie(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Heiz-Strategie: Plan für heute, morgen, übermorgen, COP und Empfehlung."""
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    if ctrl is None:
        connection.send_error(msg["id"], "not_ready", "Integration nicht bereit")
        return
    if msg["aktion"] != "daten" and not connection.user.is_admin:
        connection.send_error(msg["id"], "unauthorized", "Nur für Administratoren")
        return
    if msg["aktion"] == "bericht":
        z = str(msg.get("zeitraum") or "")[:7]
        connection.send_result(msg["id"], {"bericht": ctrl.strat.bericht(z), "zeitraum": z, "monate": ctrl.strat.monate()})
        return
    if msg["aktion"] == "sim":
        erlaubt = {"pv_faktor", "miner_anzahl", "puffer_liter", "wp_cop_a2", "wp_cop_a7", "wp_nenn_kw", "einsp_ct", "mining_ct", "ohne_wp", "datenblatt", "invest"}
        v = {k: x for k, x in (msg.get("variante") or {}).items() if k in erlaubt and isinstance(x, (int, float, bool))}
        if "wp_cop_a2" in v or "wp_cop_a7" in v:
            v["datenblatt"] = True
        connection.send_result(msg["id"], {"sim": await ctrl.strat.simulation(v)})
        return
    if msg["aktion"] == "hkb_reset":
        ctrl.strat.hkb = []
        ctrl.save()
    if msg["aktion"] in ("saison_uebernehmen", "saison_ignorieren"):
        try:
            await ctrl.saison.anwenden(str(msg.get("key") or ""), msg["aktion"] == "saison_uebernehmen")
        except Exception as err:  # noqa: BLE001
            connection.send_error(msg["id"], "fehler", str(err))
            return
    if msg["aktion"] == "saison_pruefen":
        ctrl.saison._at = -1e9
        ctrl.saison.tick()
    if msg["aktion"] == "ki_reset":
        ctrl.ki.zuruecksetzen()
        ctrl.save()
    if msg["aktion"] == "hashmarkt_neu":
        ctrl.hashmarkt._at = -1e9
        try:
            await ctrl.hashmarkt.tick()
        except Exception:  # noqa: BLE001
            pass
    if msg["aktion"] == "cop_reset":
        ctrl.strat.bins = {}
        ctrl.save()
    if msg["aktion"] in ("neu", "cop_reset"):
        ctrl.strat._plan_at = -1e9
    try:
        d = ctrl.strat.anzeige()
    except Exception as err:  # noqa: BLE001
        _LOGGER.warning("Strategie: Anzeige fehlgeschlagen", exc_info=True)
        connection.send_error(msg["id"], "fehler", str(err))
        return
    connection.send_result(msg["id"], {"strategie": d})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/haushalt",
        vol.Required("aktion"): vol.In(["daten", "speichern", "bereit", "abbrechen", "ablesung", "ablesung_loeschen", "oel", "oel_messen", "oel_loeschen", "holz", "erledigt", "hygiene_jetzt", "woche", "urlaub", "bericht_vorschau", "bericht_senden", "update_pruefen", "fehlerbericht"]),
        vol.Optional("an"): bool,
        vol.Optional("notiz", default=""): str,
        vol.Optional("ziel", default=""): str,
        vol.Optional("datum", default=""): str,
        vol.Optional("wert"): vol.Coerce(float),
        vol.Optional("dazu"): vol.Coerce(float),
        vol.Optional("haushalt"): dict,
    }
)
@websocket_api.async_response
async def ws_haushalt(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Haushalt: Geräte-Planer, Zähler, Öl & Holz, Wartung, Hygiene, Wochenprognose."""
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    entry = _entry(hass)
    if ctrl is None or entry is None:
        connection.send_error(msg["id"], "not_configured", "Hauszentrale ist nicht eingerichtet")
        return
    from datetime import date as _date

    from .haushalt import haushalt_pruefen

    h = ctrl.haushalt
    aktion = msg["aktion"]
    schreiben = aktion not in ("daten", "woche", "bereit", "abbrechen", "urlaub", "bericht_vorschau")
    if schreiben and not connection.user.is_admin:
        connection.send_error(msg["id"], "unauthorized", "Nur für Administratoren")
        return
    cfg = _settings(entry)
    neu = None
    try:
        if aktion == "speichern":
            neu = haushalt_pruefen(msg.get("haushalt") or {})
        elif aktion == "bereit":
            if h.bereit(msg["ziel"]) is None:
                raise vol.Invalid("Gerät nicht gefunden")
        elif aktion == "abbrechen":
            h.abbrechen(msg["ziel"])
        elif aktion == "ablesung":
            if msg.get("wert") is None:
                raise vol.Invalid("Zählerstand fehlt")
            if msg["datum"][:10] > _date.today().isoformat():
                raise vol.Invalid("Das Datum liegt in der Zukunft")
            h.ablesung(msg["ziel"], msg["datum"][:10] or _date.today().isoformat(), float(msg["wert"]))
        elif aktion == "ablesung_loeschen":
            h.ablesung_loeschen(msg["ziel"], msg["datum"][:10])
        elif aktion == "oel":
            if msg.get("datum") and msg["datum"][:10] > _date.today().isoformat():
                raise vol.Invalid("Das Datum liegt in der Zukunft")
            h.oel_setzen(float(msg.get("wert") or 0), float(msg.get("dazu") or 0), _date.fromisoformat(msg["datum"][:10]) if msg.get("datum") else None)
        elif aktion == "oel_loeschen":
            h.oel_loeschen(msg["ziel"], msg["datum"][:10])
        elif aktion == "oel_messen":
            if msg.get("wert") is None:
                raise vol.Invalid("Messwert fehlt")
            if msg.get("datum") and msg["datum"][:10] > _date.today().isoformat():
                raise vol.Invalid("Das Datum liegt in der Zukunft")
            h.oel_messen(float(msg["wert"]), _date.fromisoformat(msg["datum"][:10]) if msg.get("datum") else None)
        elif aktion == "holz":
            h.holz_setzen(float(msg.get("wert") or 0), float(msg.get("dazu") or 0))
        elif aktion == "erledigt":
            neu = haushalt_pruefen(cfg.get("haushalt") or {})
            for w in neu["wartung"]:
                if w["id"] == msg["ziel"]:
                    w["zuletzt"] = msg["datum"][:10] or _date.today().isoformat()
        elif aktion == "hygiene_jetzt":
            h.hyg_jetzt()
        elif aktion == "urlaub":
            bis = None
            if msg["datum"]:
                from datetime import datetime as _dt

                bis = _dt.fromisoformat(msg["datum"][:16] if "T" in msg["datum"] else msg["datum"][:10] + "T18:00").timestamp()
            ctrl.urlaub.setzen(bool(msg.get("an")), bis)
            await ctrl.raeume.tick()
        elif aktion == "bericht_vorschau":
            titel, text = ctrl.bericht.text()
            connection.send_result(msg["id"], {"titel": titel, "text": text})
            return
        elif aktion == "bericht_senden":
            ok = ctrl.bericht.senden()
            titel, text = ctrl.bericht.text()
            connection.send_result(msg["id"], {"ok": ok, "titel": titel, "text": text})
            return
        elif aktion == "update_pruefen":
            await ctrl.update.abrufen(True)
            connection.send_result(msg["id"], {"update": ctrl.update.neu})
            return
        elif aktion == "fehlerbericht":
            from .diagnostics import sammeln
            from .extras import bericht_anonym

            d = bericht_anonym(sammeln(hass, entry))
            d["beschreibung"] = msg.get("notiz", "")[:2000]
            d["fuehler_check"] = ctrl.fuehler.anzeige()
            d["waechter"] = ctrl.waechter.anzeige().get("meldungen")
            connection.send_result(msg["id"], {"bericht": d})
            return
    except (vol.Invalid, ValueError) as err:
        connection.send_error(msg["id"], "invalid", str(err))
        return
    if neu is not None:
        stored = {k: v for k, v in entry.options.items() if k != SETTINGS_KEY} or dict(entry.data)
        hass.config_entries.async_update_entry(entry, options={**stored, SETTINGS_KEY: {**entry.options.get(SETTINGS_KEY, {}), "haushalt": neu}})
    if aktion == "woche":
        connection.send_result(msg["id"], {"woche": ctrl.woche()})
        return
    ctrl.publish()
    connection.send_result(msg["id"], {"haushalt": h.anzeige(), "settings": _settings(entry)})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/zuhause",
        vol.Required("aktion"): vol.In(["wetter", "ort_suchen", "muell", "spardose"]),
        vol.Optional("q", default=""): str,
        vol.Optional("neu", default=False): bool,
    }
)
@websocket_api.async_response
async def ws_zuhause(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Wetterbericht, Ortssuche, Müllkalender, Sats-Spardose (auch für die Dashboard-Karten)."""
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    if ctrl is None:
        connection.send_error(msg["id"], "not_configured", "Hauszentrale ist nicht eingerichtet")
        return
    aktion = msg["aktion"]
    try:
        if aktion == "wetter":
            await ctrl.wetter.abrufen(sofort=msg["neu"] or not ctrl.wetter.daten)
            lat, lon, name = ctrl.wetter.ort()
            connection.send_result(msg["id"], {"daten": ctrl.wetter.daten, "warnungen": ctrl.wetter.warnungen, "fehler": ctrl.wetter.fehler, "ort": name, "lat": lat, "lon": lon})
        elif aktion == "ort_suchen":
            connection.send_result(msg["id"], {"orte": await ctrl.wetter.suchen(msg["q"])})
        elif aktion == "muell":
            await ctrl.muell.abrufen(sofort=msg["neu"] or not ctrl.muell.termine)
            connection.send_result(msg["id"], {"termine": ctrl.muell.anzeige(), "quelle": ctrl.muell.quelle, "fehler": ctrl.muell.fehler, "kalender": ctrl.muell.kalender()})
        else:
            await ctrl.spardose.abrufen(sofort=msg["neu"])
            connection.send_result(msg["id"], ctrl.spardose.anzeige())
    except Exception as err:  # noqa: BLE001
        connection.send_error(msg["id"], "failed", str(err) or "Abruf fehlgeschlagen")


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/braiins_info"})
@callback
def ws_braiins_info(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Live-Infos der direkt verbundenen Miner (Tuner, Fehler, LED, Pools)."""
    entry = _entry(hass)
    connection.send_result(msg["id"], _braiins_info(hass, entry) if entry else {})


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/diagnose"})
@websocket_api.require_admin
@callback
def ws_diagnose(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Diagnose-Datei für Fehlerberichte (Passwörter, Adressen und Benutzer geschwärzt)."""
    from .diagnostics import sammeln

    entry = _entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_configured", "Hauszentrale ist nicht eingerichtet")
        return
    from .extras import bericht_anonym
    from .protokoll import protokoll

    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    d = bericht_anonym(sammeln(hass, entry))
    d["fehlerprotokoll"] = bericht_anonym(protokoll().liste())
    if ctrl is not None:
        try:
            km = ctrl.km.anzeige()
            d["kleine_miner"] = bericht_anonym({
                "liste": [{k: x.get(k) for k in ("modell", "version", "api_ok", "fehler", "profil", "basis", "profile_ok", "freq", "volt", "temp", "vr_temp", "gh", "w", "tune", "fallback", "pool_still", "modus", "grund")} for x in km.get("liste", [])],
                "asic": list(ctrl.km.asic.values()),
                "profil_stats": km.get("profil_stats"),
            })
        except Exception as err:  # noqa: BLE001
            d["kleine_miner"] = {"fehler": str(err)}
    connection.send_result(msg["id"], d)


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/vorschau", vol.Required("aenderung"): dict})
@callback
def ws_vorschau(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Was hätte eine Einstellung in den letzten 7 Tagen bewirkt?"""
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    if ctrl is None:
        connection.send_error(msg["id"], "not_ready", "Integration nicht bereit")
        return
    try:
        connection.send_result(msg["id"], ctrl.vorschau.rechnen(msg["aenderung"]))
    except Exception as err:  # noqa: BLE001
        _LOGGER.warning("Vorschau fehlgeschlagen", exc_info=True)
        connection.send_error(msg["id"], "fehler", str(err))


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/eigene_energie"})
@callback
def ws_eigene_energie(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Eigene Energie-Aufzeichnung der Hauszentrale (je Tag/Stunde) – unabhängig vom Energie-Dashboard."""
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    if ctrl is None:
        connection.send_error(msg["id"], "not_ready", "Integration nicht bereit")
        return
    connection.send_result(msg["id"], ctrl.flussbilanz.energie())


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/heute"})
@callback
def ws_heute(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Plan und Wirklichkeit für heute (Tageskarte, Familienansicht)."""
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    if ctrl is None:
        connection.send_error(msg["id"], "not_ready", "Integration nicht bereit")
        return
    from .heute import heute

    try:
        connection.send_result(msg["id"], heute(ctrl))
    except Exception as err:  # noqa: BLE001
        _LOGGER.warning("Heute-Karte: Fehler", exc_info=True)
        connection.send_error(msg["id"], "fehler", str(err))


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/ersparnis"})
@callback
def ws_ersparnis(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Ersparnis seit dem Neustart bei null (€ je Baustein) – nur aus der eigenen Aufzeichnung."""
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    if ctrl is None:
        connection.send_error(msg["id"], "not_ready", "Integration nicht bereit")
        return
    from homeassistant.util import dt as dt_util

    from .ersparnis import berechnen, miner_monate

    out = berechnen(ctrl.flussbilanz.tage, ctrl._settings(), dt_util.now().date().isoformat())
    try:
        out["miner_monate"] = miner_monate(ctrl.flussbilanz.tage, ctrl.labor.tage_log() if getattr(ctrl, "labor", None) else [], ctrl._settings())
    except Exception:  # noqa: BLE001
        out["miner_monate"] = []
    # Monatswerte der Solar-Bilanz für den Jahresbericht (PV, Bezug, Einspeisung, Akku)
    monate: dict[str, list[float]] = {}
    for d, tag in ctrl.flussbilanz.energie()["tage"].items():
        werte = tag.get("t") or [sum(h[i] for h in (tag.get("h") or {}).values()) for i in range(5)]
        m = monate.setdefault(d[:7], [0.0] * 5)
        for i in range(5):
            m[i] += float(werte[i])
    out["energie_monate"] = {k: [round(x, 1) for x in v] for k, v in sorted(monate.items())}
    connection.send_result(msg["id"], out)


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/fluss_rueckblick", vol.Optional("zeitraum", default="tag"): vol.In(["tag", "woche", "monat", "jahr"]), vol.Optional("bis"): str})
@callback
def ws_fluss_rueckblick(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Energiefluss-Rückblick (Sankey) für Tag/Woche/Monat/Jahr."""
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    if ctrl is None:
        connection.send_error(msg["id"], "not_ready", "Integration nicht bereit")
        return
    connection.send_result(msg["id"], ctrl.flussbilanz.zeitraum(msg["zeitraum"], msg.get("bis")))


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/ziele"})
@callback
def ws_ziele(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Ertrags-Ziele: Fortschritt, Prognose, Autopilot."""
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    if ctrl is None:
        connection.send_error(msg["id"], "not_ready", "Integration nicht bereit")
        return
    connection.send_result(msg["id"], {**ctrl.ziele.anzeige(), "notbetrieb": ctrl.notbetrieb.anzeige(), "vorschau_h": ctrl.vorschau.stunden()})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/haus",
        vol.Optional("aktion", default="daten"): vol.In(["daten", "modus", "szene", "szene_speichern", "szene_loeschen", "schalten", "import_ha"]),
        vol.Optional("modus"): str,
        vol.Optional("stunden"): vol.Coerce(float),
        vol.Optional("ziel"): str,  # nie "id" – das ist die Nachrichten-Nummer von Home Assistant
        vol.Optional("name"): str,
        vol.Optional("raum"): str,
        vol.Optional("entities"): [str],
        vol.Optional("an"): bool,
    }
)
@websocket_api.async_response
async def ws_haus(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Hauszentrale: Räume, Anwesenheit, Szenen."""
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    entry = _entry(hass)
    if ctrl is None or entry is None:
        connection.send_error(msg["id"], "not_ready", "Integration nicht bereit")
        return
    h = ctrl.zentrale
    a = msg["aktion"]
    info = ""
    try:
        if a == "modus":
            h.modus_setzen(str(msg.get("modus") or "auto"), msg.get("stunden"))
            await h.tick()
        elif a == "szene":
            info = await h.szene(str(msg.get("ziel") or ""))
        elif a == "import_ha":
            connection.send_result(msg["id"], {"haus": h.anzeige(), "vorschlag": h.import_ha(), "info": ""})
            return
        elif a == "schalten":
            await h.schalten([e for e in msg.get("entities") or [] if "." in e], bool(msg.get("an")))
        elif a in ("szene_speichern", "szene_loeschen"):
            from .haus import haus_pruefen

            cfg = h.cfg()
            if a == "szene_speichern":
                name = str(msg.get("name") or "").strip()
                if not name:
                    raise ValueError("Bitte einen Namen angeben")
                sz = h.szene_aus_jetzt(name, msg.get("raum") or None)
                if not sz["schritte"]:
                    raise ValueError("Keine Lichter oder Schalter gefunden")
                cfg["szenen"] = [x for x in cfg["szenen"] if x["name"].lower() != name.lower()] + [sz]
                info = f"Szene „{name}“ mit {len(sz['schritte'])} Geräten gespeichert"
            else:
                cfg["szenen"] = [x for x in cfg["szenen"] if x["id"] != msg.get("ziel")]
            neu_cfg = haus_pruefen(cfg)
            stored = {k: v for k, v in entry.options.items() if k != SETTINGS_KEY} or dict(entry.data)
            hass.config_entries.async_update_entry(entry, options={**stored, SETTINGS_KEY: {**entry.options.get(SETTINGS_KEY, {}), "haus": neu_cfg}})
    except (ValueError, vol.Invalid) as err:
        connection.send_error(msg["id"], "invalid", str(err))
        return
    connection.send_result(msg["id"], {"haus": h.anzeige(), "info": info})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/wache",
        vol.Optional("aktion", default="daten"): vol.In(["daten", "modus", "quittieren", "test", "loeschen", "klingel_test", "notfall_test", "melder"]),
        vol.Optional("modus"): str,
        vol.Optional("e"): str,
    }
)
@websocket_api.async_response
async def ws_wache(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Überwachungszentrale: Kameras, Scharf/Unscharf, Ereignisse."""
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    if ctrl is None:
        connection.send_error(msg["id"], "not_ready", "Integration nicht bereit")
        return
    w = ctrl.wache
    a = msg["aktion"]
    info = ""
    try:
        if a == "modus":
            w.modus_setzen(str(msg.get("modus") or "auto"))
        elif a == "quittieren":
            await w.quittieren()
        elif a == "test":
            kams = w.kameras()
            if not kams:
                raise ValueError("Keine Kamera gefunden")
            kam = msg.get("e") if msg.get("e") in kams else kams[0]
            t = time.time()
            bild = await w._schnappschuss(kam, t)
            w._ereignis({"t": t, "art": "test", "text": "Testbild", "kamera": kam, "bild": bild})
            if ctrl.notifier:
                ctrl.notifier._send("wache_test", "📹 Test der Überwachung", "So sieht ein Alarm aus – mit Bild der Kamera.", [], force=True, bild=f"/api/camera_proxy/{kam}")
            ctrl.save()
            info = "Testbild gespeichert" + (" und Push gesendet" if ctrl.notifier else "") if bild else "Kamera lieferte kein Bild"
        elif a == "klingel_test":
            e = await w.klingel((w.cfg()["klingel"] or ["test.klingel"])[0])
            info = "Klingel-Test: " + ("Foto gespeichert" if e.get("bild") else "kein Kamerabild") + (" und Push gesendet" if ctrl.notifier and w.cfg()["klingel_push"] else "")
        elif a == "notfall_test":
            if ctrl.notifier:
                ctrl.notifier._send("wache", "🧯 Test: Notfall-Mitteilung", "So kommt eine Wasser- oder Rauchmeldung an. Es wurde nichts geschaltet.", [], force=True)
            info = "Test-Mitteilung gesendet (nichts geschaltet)"
        elif a == "loeschen":
            w.ereignisse = [e for e in w.ereignisse if e.get("art") == "modus"]
            await w.aufraeumen()
            ctrl.save()
    except ValueError as err:
        connection.send_error(msg["id"], "invalid", str(err))
        return
    connection.send_result(msg["id"], {"wache": w.anzeige(), "notfall": ctrl.notfall.anzeige(), "info": info})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/mehr",
        vol.Required("teil"): vol.In(["akku", "kalender", "archiv"]),
        vol.Optional("aktion", default="daten"): vol.In(["daten", "abrufen"]),
    }
)
@websocket_api.async_response
async def ws_mehr(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Akku-Gesundheit, Kalender und Datenarchiv."""
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    if ctrl is None:
        connection.send_error(msg["id"], "not_ready", "Integration nicht bereit")
        return
    try:
        if msg["teil"] == "akku":
            res: dict[str, Any] = {"akku": ctrl.akku.anzeige(time.time())}
        elif msg["teil"] == "kalender":
            if msg["aktion"] == "abrufen":
                await ctrl.kalender.abrufen()
                ctrl.save()
            res = {"kalender": ctrl.kalender.anzeige()}
        else:
            res = {"archiv": await ctrl.archiv.anzeige()}
    except Exception as err:  # noqa: BLE001
        _LOGGER.warning("Hauszentrale: %s fehlgeschlagen", msg["teil"], exc_info=True)
        connection.send_error(msg["id"], "fehler", f"{type(err).__name__}: {err}")
        return
    connection.send_result(msg["id"], res)


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/geraete",
        vol.Optional("aktion", default="daten"): vol.In(["daten", "katalog", "testen", "probelauf"]),
        vol.Optional("geraet"): dict,
        vol.Optional("ziel"): str,
    }
)
@websocket_api.async_response
async def ws_geraete(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Direkt angebundene Geräte: Katalog, Verbindungstest, Probelauf, Zustand."""
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    if ctrl is None:
        connection.send_error(msg["id"], "not_ready", "Integration nicht bereit")
        return
    from .geraete.katalog import katalog
    from .geraete.manager import geraete_pruefen
    from .geraete.speicher import GeraetFehler

    try:
        if msg["aktion"] == "katalog":
            from .tarife import ANBIETER, ZONEN

            res: dict[str, Any] = {**katalog(), "tarife": ANBIETER, "zonen": ZONEN, "preise_quelle": ctrl._preise_quelle, "preise_fehler": ctrl._preise_fehler, "preise_n": len(ctrl.preise)}
        elif msg["aktion"] == "testen":
            cfg = geraete_pruefen([msg.get("geraet") or {}])
            if not cfg:
                raise ValueError("Gerät unvollständig")
            res = await ctrl.geraete.testen(cfg[0])
        elif msg["aktion"] == "probelauf":
            res = await ctrl.geraete.probelauf(str(msg.get("ziel") or ""))
        else:
            res = ctrl.geraete.anzeige()
    except (ValueError, GeraetFehler) as err:
        connection.send_error(msg["id"], "invalid", str(err))
        return
    except Exception as err:  # noqa: BLE001
        _LOGGER.warning("Hauszentrale: Geräte fehlgeschlagen", exc_info=True)
        connection.send_error(msg["id"], "fehler", f"{type(err).__name__}: {err}")
        return
    connection.send_result(msg["id"], res)


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/effizienz",
        vol.Optional("aktion", default="daten"): vol.In(["daten", "waswaere", "tarife", "briefing", "wt_neu"]),
        vol.Optional("plus_kwp"): vol.Coerce(float),
    }
)
@websocket_api.async_response
async def ws_effizienz(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Effizienz: Autarkie-Ziel, Grundlast, PV-Gesundheit, Wärmepumpe, Was wäre wenn."""
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    if ctrl is None:
        connection.send_error(msg["id"], "not_ready", "Integration nicht bereit")
        return
    try:
        if msg["aktion"] == "tarife":
            res = await ctrl.effizienz.tarif_vergleich()
        elif msg["aktion"] == "briefing":
            res = ctrl.effizienz.briefing()
        elif msg["aktion"] == "wt_neu":
            if not ctrl.wtcheck.neuzustand_setzen():
                raise ValueError("Noch keine Messungen – der Miner muss erst eine Weile ruhig laufen")
            ctrl.save()
            res = ctrl.effizienz.anzeige()
        elif msg["aktion"] == "waswaere":
            res = ctrl.effizienz.was_waere(max(0.0, min(50.0, float(msg.get("plus_kwp") or 0))))
        else:
            res = ctrl.effizienz.anzeige()
    except Exception as err:  # noqa: BLE001
        _LOGGER.warning("Hauszentrale: Effizienz fehlgeschlagen", exc_info=True)
        connection.send_error(msg["id"], "fehler", f"{type(err).__name__}: {err}")
        return
    connection.send_result(msg["id"], res)


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/eplan",
        vol.Optional("aktion", default="daten"): vol.In(["daten", "neu", "manuell", "rechner", "notstrom"]),
        vol.Optional("geraet"): vol.In(["akku", "wp"]),
        vol.Optional("modus"): str,
        vol.Optional("stunden"): vol.Coerce(float),
        vol.Optional("soc"): vol.Coerce(float),
        vol.Optional("preis"): vol.Coerce(float),
    }
)
@callback
def ws_eplan(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Energieplan: Plan mit Begründung, neu rechnen, Speicher/Wärmepumpe von Hand."""
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    if ctrl is None:
        connection.send_error(msg["id"], "not_ready", "Integration nicht bereit")
        return
    ep = ctrl.eplan
    try:
        if msg["aktion"] == "rechner":
            connection.send_result(msg["id"], ep.speicher_rechner(max(50.0, min(3000.0, float(msg.get("preis") or 450)))))
            return
        if msg["aktion"] == "notstrom":
            ctrl.notstrom.hand(float(msg.get("stunden") or 0))
            ep.rechnen()
            hass.async_create_task(ep.tick())
        elif msg["aktion"] == "manuell":
            ep.manuell_setzen(msg.get("geraet") or "akku", str(msg.get("modus") or "auto"), float(msg.get("stunden") or 2), msg.get("soc"))
            ep.rechnen()
            hass.async_create_task(ep.tick())
        elif msg["aktion"] == "neu" or not ep.plan:
            ep.rechnen()
    except ValueError as err:
        connection.send_error(msg["id"], "invalid", str(err))
        return
    except Exception as err:  # noqa: BLE001
        _LOGGER.warning("Hauszentrale: Energieplan fehlgeschlagen", exc_info=True)
        connection.send_error(msg["id"], "fehler", f"{type(err).__name__}: {err}")
        return
    connection.send_result(msg["id"], ep.anzeige())


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/heizopt",
        vol.Optional("aktion", default="daten"): vol.In(["daten", "exp_start", "exp_stop", "bericht", "sparen", "geraet_bereit", "geraet_abbrechen", "plan_uebernehmen", "raum_fuehler"]),
        vol.Optional("monat"): str,
        vol.Optional("ziel"): str,  # nie "id" – das ist die Nachrichten-Nummer von Home Assistant
        vol.Optional("sensor"): str,
        vol.Optional("nachfuehren"): bool,
    }
)
@callback
def ws_heizopt(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Heizungs-Optimierer: Vorlauf, Takt, JAZ, Abgleich, Speicher, Experiment, Steckbrief, Raumbericht."""
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    if ctrl is None:
        connection.send_error(msg["id"], "not_ready", "Integration nicht bereit")
        return
    h = ctrl.heizopt
    if msg["aktion"] == "exp_start":
        h.experiment_starten()
    elif msg["aktion"] == "exp_stop":
        h.experiment_stoppen()
    elif msg["aktion"] == "bericht":
        try:
            connection.send_result(msg["id"], {"bericht": h.raum_bericht(msg.get("monat"))})
        except Exception as err:  # noqa: BLE001
            _LOGGER.warning("Heizung optimieren: Raumbericht fehlgeschlagen", exc_info=True)
            connection.send_error(msg["id"], "fehler", f"{type(err).__name__}: {err}")
        return
    elif msg["aktion"] in ("sparen", "geraet_bereit", "geraet_abbrechen", "plan_uebernehmen", "raum_fuehler"):
        hass.async_create_task(_ws_sparen(hass, connection, msg, ctrl))
        return
    try:
        connection.send_result(msg["id"], h.anzeige())
    except Exception as err:  # noqa: BLE001
        _LOGGER.warning("Heizung optimieren: Anzeige fehlgeschlagen", exc_info=True)
        connection.send_error(msg["id"], "fehler", f"{type(err).__name__}: {err}")


async def _ws_sparen(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict, ctrl: Any) -> None:
    sp = ctrl.sparen
    info = ""
    try:
        if msg["aktion"] == "geraet_bereit":
            b = await sp.bereit(str(msg.get("ziel") or ""))
            info = f"Start {b['start_txt']}" + (f" – spart {b['spart']:.2f} €".replace(".", ",") if b["spart"] >= 0.01 else " – jetzt ist schon günstig")
        elif msg["aktion"] == "geraet_abbrechen":
            await sp.abbrechen(str(msg.get("ziel") or ""))
        elif msg["aktion"] == "raum_fuehler":
            from .raeume import raeume_pruefen

            rid = str(msg.get("ziel") or "")
            sensor = str(msg.get("sensor") or "").strip()
            if sensor and not sensor.startswith(("sensor.", "input_number.", "number.")):
                raise ValueError("Bitte einen Temperatur-Sensor wählen")
            liste = ctrl.raeume.cfg()["liste"]
            if not any(x["id"] == rid for x in liste):
                raise ValueError("Raum unbekannt")
            liste = [{**x, "sensor": sensor, "nachfuehren": bool(msg.get("nachfuehren", False))} if x["id"] == rid else x for x in liste]
            await ctrl.einstellungen_setzen({"raeume": raeume_pruefen({"liste": liste})})
            info = "Raumfühler gespeichert" + ("" if msg.get("nachfuehren") else " – nur zum Messen & Lernen, Thermostate bleiben unberührt")
        elif msg["aktion"] == "plan_uebernehmen":
            from .raeume import raeume_pruefen

            rid = str(msg.get("ziel") or "")
            r = next((x for x in sp._raeume() if x["id"] == rid), None)
            v = sp.zeitplan_vorschlag(r) if r else None
            if not v or not v.get("ok"):
                raise ValueError("Kein Vorschlag für diesen Raum")
            cfg = ctrl.raeume.cfg()
            liste = [{**x, "plan": v["plan"]} if x["id"] == rid else x for x in cfg["liste"]]
            await ctrl.einstellungen_setzen({"raeume": raeume_pruefen({"liste": liste})})
            info = f"Zeitplan für {r['name']} übernommen"
    except (ValueError, vol.Invalid) as err:
        connection.send_error(msg["id"], "invalid", str(err))
        return
    except Exception as err:  # noqa: BLE001
        _LOGGER.warning("Lernen & Sparen: %s fehlgeschlagen", msg["aktion"], exc_info=True)
        connection.send_error(msg["id"], "fehler", f"{type(err).__name__}: {err}")
        return
    try:
        connection.send_result(msg["id"], {"sparen": sp.anzeige(), "info": info})
    except Exception as err:  # noqa: BLE001
        _LOGGER.warning("Lernen & Sparen: Anzeige fehlgeschlagen", exc_info=True)
        connection.send_error(msg["id"], "fehler", f"{type(err).__name__}: {err}")


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/warum"})
@callback
def ws_warum(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """„Warum?“ – jede aktuelle Entscheidung in Klartext."""
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    if ctrl is None:
        connection.send_error(msg["id"], "not_ready", "Integration nicht bereit")
        return
    from .warum import erklaeren

    try:
        connection.send_result(msg["id"], {"punkte": erklaeren(ctrl), "zeit": time.time()})
    except Exception as err:  # noqa: BLE001
        _LOGGER.warning("Warum: Erklärung fehlgeschlagen", exc_info=True)
        connection.send_error(msg["id"], "fehler", str(err))


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/ereignisse",
        vol.Optional("aktion", default="liste"): vol.In(["liste", "test", "test_setzen", "app", "fehlerbericht", "lernbericht"]),
        vol.Optional("stunden", default=24): vol.Coerce(float),
        vol.Optional("art"): str,
        vol.Optional("schluessel"): str,
        vol.Optional("status"): vol.In(["ok", "fehler", ""]),
        vol.Optional("notiz"): str,
    }
)
@websocket_api.async_response
async def ws_ereignisse(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Zeitleiste, Testprotokoll, Fehlerbericht und Lern-Bericht."""
    from . import ereignisse

    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    a = msg["aktion"]
    if a == "liste":
        connection.send_result(msg["id"], {"eintraege": ereignisse.liste(max(1.0, min(168.0, msg["stunden"])), msg.get("art") or None)})
        return
    if a == "app":
        ereignisse.ausgeloest("app")
        connection.send_result(msg["id"], {"ok": True})
        return
    if a == "test_setzen":
        if not connection.user or not connection.user.is_admin:
            connection.send_error(msg["id"], "unauthorized", "Nur für Admins")
            return
        ereignisse.test_setzen(str(msg.get("schluessel") or ""), msg.get("status"), msg.get("notiz"))
        if ctrl is not None:
            ctrl.save()
    if a in ("test", "test_setzen"):
        connection.send_result(msg["id"], ereignisse.testprotokoll())
        return
    if ctrl is None:
        connection.send_error(msg["id"], "not_ready", "Integration nicht bereit")
        return
    if a == "lernbericht":
        from .lernbericht import bericht

        connection.send_result(msg["id"], bericht(ctrl))
        return
    # Fehlerbericht: alles, was zur Fehlersuche nötig ist – ohne Passwörter, Tokens und Adressen
    from .diagnostics import _schwaerzen, sammeln
    from .protokoll import protokoll

    entry = _entry(hass)
    out: dict[str, Any] = {"erstellt": time.strftime("%Y-%m-%d %H:%M:%S"), "version": VERSION}
    for name, fn in (
        ("diagnose", lambda: sammeln(hass, entry) if entry is not None else {}),
        ("selbsttest", ctrl.selbsttest),
        ("fehlerprotokoll", lambda: protokoll().liste()),
        ("zeitleiste_48h", lambda: ereignisse.liste(48)),
        ("testprotokoll", ereignisse.testprotokoll),
        ("geraete", lambda: ctrl.geraete.anzeige() if getattr(ctrl, "geraete", None) is not None else None),
    ):
        try:
            out[name] = _schwaerzen(fn())
        except Exception as err:  # noqa: BLE001
            out[name] = f"nicht lesbar: {type(err).__name__}: {err}"
    import json

    connection.send_result(msg["id"], json.loads(json.dumps(out, default=str)))


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/oelwp"})
@websocket_api.async_response
async def ws_oelwp(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Öl & Wärmepumpe: Zustand, Entscheidung mit Gründen und die Entitäten für die Dashboard-Karte."""
    from .const import NUMBER_ENTITY, OELWP_ENTITY_ID

    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    if ctrl is None:
        connection.send_error(msg["id"], "not_ready", "Integration nicht bereit")
        return
    if not ctrl.ow_status:
        await ctrl.oelwp_tick(sofort=True)
    rollen = {r: ctrl.ent(r) for r in ("puffer1_oben", "puffer1_mitte", "puffer1_unten", "puffer_oben", "puffer_mitte", "puffer_unten", "wp_freigabe", "wp_vorlauf",
                                       "wp_ruecklauf", "wp_leistung", "wp_waerme", "wp_betrieb", "aussentemp", "oel_freigabe", "oel_brenner", "oel_leistung")}
    zahlen = {k: NUMBER_ENTITY.format(k) for k in ("ow_wp_soll", "ow_wp_ein", "ow_wp_sperre", "ow_wp_max_unten", "ow_oel_ein", "ow_oel_aus", "ow_frost", "ow_wp_min", "ow_oel_min", "ow_heiss")}
    connection.send_result(msg["id"], {"aktiv": ctrl.oelwp_aktiv(), "status": ctrl.ow_status or {}, "rollen": rollen, "zahlen": zahlen, "betrieb": OELWP_ENTITY_ID})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/hausverstand",
        vol.Required("aktion"): vol.In(["plan", "rechnen", "steuern", "spielwiese", "richtwerte", "diagnose", "diag_passt", "rezepte", "rezept_export", "rezept_pruefen", "rezept_anwenden"]),
        vol.Optional("an"): bool,
        vol.Optional("aenderung"): dict,
        vol.Optional("quelle"): vol.In(["prognose", "verlauf"]),
        vol.Optional("tage"): vol.Coerce(int),
        vol.Optional("ziel"): str,
        vol.Optional("name"): str,
        vol.Optional("beschreibung"): str,
        vol.Optional("rezept"): vol.Any(str, dict),
        vol.Optional("keys"): [str],
    }
)
@websocket_api.async_response
async def ws_hausverstand(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """56 Hausverstand, 57 Spielwiese, 60 Richtwerte, 61 Rezepte, 62 Fehlerdiagnose."""
    from . import hausvergleich as hvg

    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    entry = _entry(hass)
    if ctrl is None or entry is None:
        connection.send_error(msg["id"], "not_ready", "Integration nicht bereit")
        return
    a = msg["aktion"]
    admin = bool(connection.user and connection.user.is_admin)
    if a in ("steuern", "rezept_anwenden", "diag_passt") and not admin:
        connection.send_error(msg["id"], "unauthorized", "Nur für Admins")
        return
    try:
        if a in ("plan", "rechnen", "steuern"):
            if a == "steuern":
                stored = {k: v for k, v in entry.options.items() if k != SETTINGS_KEY} or dict(entry.data)
                hass.config_entries.async_update_entry(entry, options={**stored, SETTINGS_KEY: {**entry.options.get(SETTINGS_KEY, {}), "hv_steuern": 1.0 if msg.get("an") else 0.0}})
                _ere_mod().merken("schalten", "Hausverstand steuert jetzt Speicher und Miner" if msg.get("an") else "Hausverstand nur noch im Vergleich", "von Hand", "hausverstand" if msg.get("an") else None)
                ctrl.next_auto = 0
            if a == "rechnen" or not ctrl.hv:
                await ctrl.hv_rechnen(sofort=True)
            res: Any = {**(ctrl.hv or {}), "steuert": bool(float(ctrl.cfg("hv_steuern") or 0)), "aktiv": bool(float(ctrl.cfg("hv_aktiv") if ctrl.cfg("hv_aktiv") is not None else 1))}
        elif a == "spielwiese":
            aend = {k: v for k, v in (msg.get("aenderung") or {}).items() if k in ("speicher_kwh", "miner_kw", "wp_kw", "puffer_liter", "puffer_max_t", "pv_faktor", "oel_kwh", "preis_fest") and v is not None}
            res = await hass.async_add_executor_job(ctrl.spielwiese, aend, msg.get("quelle") or "prognose", int(msg.get("tage") or 14))
        elif a == "richtwerte":
            res = ctrl.hv_richtwerte()
        elif a == "diagnose":
            res = {"funde": ctrl.hv_diag.get("funde", []), "jetzt": hvg.diagnose(ctrl.hv_diagnose_daten(), ctrl.hv_diag.get("schwellen")), "schwellen": {**hvg.SCHWELLEN, **(ctrl.hv_diag.get("schwellen") or {})}}
        elif a == "diag_passt":
            ctrl.hv_diag_passt(msg.get("ziel") or "")
            ctrl.save()
            res = {"funde": ctrl.hv_diag.get("funde", []), "schwellen": {**hvg.SCHWELLEN, **(ctrl.hv_diag.get("schwellen") or {})}}
        elif a == "rezepte":
            res = {"eingebaut": hvg.EINGEBAUT}
        elif a == "rezept_export":
            res = hvg.rezept_erstellen(msg.get("name") or "", msg.get("beschreibung") or "", _settings(entry), SETTINGS, VERSION)
        elif a == "rezept_pruefen":
            res = hvg.rezept_pruefen(msg.get("rezept") or "", _settings(entry), SETTINGS)
        else:  # rezept_anwenden – nur die ausgewählten Werte, die die Prüfung erlaubt
            p = hvg.rezept_pruefen(msg.get("rezept") or "", _settings(entry), SETTINGS)
            if not p.get("ok"):
                connection.send_error(msg["id"], "ungueltig", p.get("grund") or "Ungültiges Rezept")
                return
            wahl = set(msg.get("keys") or [x["key"] for x in p["aenderungen"]])
            neu = {x["key"]: x["neu"] for x in p["aenderungen"] if x["key"] in wahl}
            alt = {x["key"]: x["alt"] for x in p["aenderungen"] if x["key"] in wahl}
            stored = {k: v for k, v in entry.options.items() if k != SETTINGS_KEY} or dict(entry.data)
            hass.config_entries.async_update_entry(entry, options={**stored, SETTINGS_KEY: {**entry.options.get(SETTINGS_KEY, {}), **neu}})
            _ere_mod().merken("schalten", f"Rezept „{p['name']}“ übernommen ({len(neu)} Einstellungen)", "von Hand")
            res = {"ok": True, "uebernommen": len(neu), "rueckgaengig": {"art": "hauszentrale-rezept", "version": 1, "name": f"Vor „{p['name']}“", "beschreibung": "Automatisch gesichert: so war es vorher.", "werte": alt}}
    except Exception as err:  # noqa: BLE001
        _LOGGER.exception("Hausverstand: Fehler")
        connection.send_error(msg["id"], "fehler", str(err))
        return
    connection.send_result(msg["id"], res)


def _ere_mod() -> Any:
    try:
        from . import ereignisse

        return ereignisse
    except Exception:  # noqa: BLE001
        from types import SimpleNamespace

        return SimpleNamespace(merken=lambda *a, **k: None)


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/alltag",
        vol.Required("aktion"): vol.In(["duschen", "pinnwand", "notiz", "notiz_weg", "was_kostet", "brief", "rueckblick", "gast_neu", "gast_weg", "gaeste", "miner_gesund", "auto"]),
        vol.Optional("text"): str,
        vol.Optional("bis"): str,
        vol.Optional("ziel"): str,
        vol.Optional("kwh"): vol.Coerce(float),
        vol.Optional("dauer_h"): vol.Coerce(float),
        vol.Optional("art"): vol.In(["woche", "monat"]),
        vol.Optional("jahr"): str,
        vol.Optional("name"): str,
        vol.Optional("tage"): vol.Coerce(float),
        vol.Optional("wlan_name"): str,
        vol.Optional("wlan_pw"): str,
    }
)
@websocket_api.async_response
async def ws_alltag(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Duschen, Pinnwand (alle dürfen schreiben), Was kostet …?, Briefe, Jahresrückblick, Gäste-Links, Miner-Gesundheit."""
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    if ctrl is None:
        connection.send_error(msg["id"], "not_ready", "Integration nicht bereit")
        return
    a = msg["aktion"]
    al = ctrl.alltag
    admin = bool(connection.user and connection.user.is_admin)
    try:
        if a == "duschen":
            res: Any = al.duschen()
        elif a in ("pinnwand", "notiz", "notiz_weg"):
            if a == "notiz" and (msg.get("text") or "").strip():
                al.notiz(msg["text"], (connection.user.name if connection.user else "") or "", msg.get("bis"))
                ctrl.save()
            elif a == "notiz_weg" and msg.get("ziel"):
                al.notiz_weg(msg["ziel"])
                ctrl.save()
            res = {"notizen": al.pinnwand_aktuell()}
        elif a == "was_kostet":
            res = al.was_kostet(max(0.05, min(200.0, float(msg.get("kwh") or 1))), max(0.25, min(24.0, float(msg.get("dauer_h") or 1))))
        elif a == "brief":
            titel, text = al.brief(msg.get("art") or "woche")
            res = {"titel": titel, "text": text}
        elif a == "rueckblick":
            from homeassistant.util import dt as dt_util

            from .alltag import rueckblick

            jahr = msg.get("jahr") or str(dt_util.now().year)
            roh = ctrl.flussbilanz.tage
            tage = {d: {**t, "w": (roh.get(d) or {}).get("w") or {}} for d, t in (ctrl.flussbilanz.energie().get("tage") or {}).items()}
            res = rueckblick(tage, _spar_alle(roh, ctrl), jahr)
            try:
                mm = [m for m in ctrl.mgesund.tage.values()]
                res["miner_tage"] = max((len(x) for x in mm), default=0)
            except Exception:  # noqa: BLE001
                pass
        elif a in ("gast_neu", "gast_weg", "gaeste"):
            if not admin:
                connection.send_error(msg["id"], "unauthorized", "Nur für Admins")
                return
            if a == "gast_neu":
                al.gast_neu(msg.get("name") or "Gast", float(msg.get("tage") or 3), msg.get("wlan_name") or "", msg.get("wlan_pw") or "")
                ctrl.save()
            elif a == "gast_weg" and msg.get("ziel"):
                al.gast_weg(msg["ziel"])
                ctrl.save()
            res = {"gaeste": [{"token": k, "name": v["name"], "bis": v["bis"], "wlan_name": v.get("wlan_name", "")} for k, v in al.gaeste.items() if float(v.get("bis") or 0) > time.time()]}
        elif a == "miner_gesund":
            res = {"miner": ctrl.mgesund.anzeige(), "sensoren": getattr(ctrl, "sensor_gestoert", [])}
        else:  # auto: echte Daten fürs „Kostenlos laden auf der Arbeit“-Rechnen
            z = ctrl.geraete.zaehler_daten() if getattr(ctrl, "geraete", None) is not None else {}
            res = {"zaehler": z, "strompreis": float(ctrl.cfg("strompreis") or 0.3), "festpreis": ctrl.festpreis()}
    except Exception as err:  # noqa: BLE001
        _LOGGER.warning("Alltag: %s fehlgeschlagen", a, exc_info=True)
        connection.send_error(msg["id"], "fehler", f"{type(err).__name__}: {err}")
        return
    connection.send_result(msg["id"], res)


def _spar_alle(roh: dict[str, Any], ctrl: Any) -> dict[str, Any]:
    """Ersparnis je Tag für alle aufgezeichneten Tage (nicht nur die letzten 60)."""
    from .ersparnis import BAUSTEINE, tag_rechnen

    cfg = ctrl._settings()
    out = {}
    for d, t in roh.items():
        r = tag_rechnen(t, cfg)
        out[d] = {"gesamt": round(sum(r[k] for k in BAUSTEINE), 3)}
    return out


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/push_test"})
@websocket_api.require_admin
@callback
def ws_push_test(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Einrichtungs-Check: eine Test-Nachricht an den eingestellten Push-Dienst."""
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    if ctrl is None or ctrl.notifier is None:
        connection.send_error(msg["id"], "not_ready", "Integration nicht bereit")
        return
    dienst = str(ctrl._settings().get("notify_dienst") or "").strip()
    if not dienst:
        connection.send_error(msg["id"], "kein_dienst", "Kein Push-Dienst eingestellt (⚙ Einstellungen › Push-Nachrichten)")
        return
    ctrl.notifier._send("test", "✅ Hauszentrale: Test", "Wenn du das liest, kommen Alarme und Hinweise an.", [], force=True)
    connection.send_result(msg["id"], {"ok": True, "dienst": dienst})


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/selbsttest"})
@callback
def ws_selbsttest(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Selbsttest jetzt ausführen."""
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    if ctrl is None:
        connection.send_error(msg["id"], "not_ready", "Integration nicht bereit")
        return
    connection.send_result(msg["id"], ctrl.selbsttest())


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/zuruecksetzen",
        vol.Optional("statistik", default=True): bool,
        vol.Optional("gelernt", default=False): bool,
        vol.Required("bestaetigt"): vol.All(str, vol.In(["JA"])),
    }
)
@websocket_api.require_admin
@callback
def ws_zuruecksetzen(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Statistiken (und optional Gelerntes) auf null. Einstellungen bleiben."""
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    if ctrl is None:
        connection.send_error(msg["id"], "not_ready", "Integration nicht bereit")
        return
    connection.send_result(msg["id"], {"erledigt": ctrl.zuruecksetzen(msg["statistik"], msg["gelernt"])})


# Was beim Neustart bei null auf Wunsch erhalten bleibt (alles andere geht auf Werkszustand)
NULL_GERAETE = ("geraete",)
NULL_PUSH = ("notify_dienst",)


def null_einstellungen(alt: dict[str, Any], geraete: bool, push: bool) -> dict[str, Any]:
    """Neue gespeicherte Einstellungen für den Neustart bei null: leer bis auf das, was behalten werden soll."""
    neu: dict[str, Any] = {}
    if geraete and isinstance(alt.get("geraete"), list):
        neu["geraete"] = alt["geraete"]
    if push and alt.get("notify_dienst"):
        neu["notify_dienst"] = alt["notify_dienst"]
    return neu


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/nullstart",
        vol.Optional("geraete_behalten", default=True): bool,
        vol.Optional("push_behalten", default=True): bool,
        vol.Optional("einstellungen", default=True): bool,
        vol.Optional("ha_verlauf", default=True): bool,
        vol.Required("bestaetigt"): vol.All(str, vol.In(["NULL"])),
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_nullstart(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Alles auf null – nur die Sensor-Zuordnung bleibt (und auf Wunsch Geräte/Push). Vorher automatische Sicherung."""
    import json

    from homeassistant.helpers import entity_registry as er
    from homeassistant.helpers.storage import Store

    entry = _entry(hass)
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    if entry is None or ctrl is None:
        connection.send_error(msg["id"], "not_ready", "Integration nicht bereit")
        return
    erledigt: list[str] = []
    # 1. Sicherung des alten Stands (mit allem Gelernten) – falls man doch zurück will
    try:
        daten = _export_daten(hass, entry)
        daten["gelernt"] = json.loads(json.dumps(ctrl.speicherstand(), default=str))
        ordner = Path(hass.config.path(BACKUP_DIR))
        name = f"sicherung_{VERSION}_vor_nullstart_{time.strftime('%Y-%m-%d_%H-%M')}.json"

        def schreiben() -> None:
            ordner.mkdir(exist_ok=True)
            (ordner / name).write_text(json.dumps(daten, ensure_ascii=False, indent=1), encoding="utf-8")

        await hass.async_add_executor_job(schreiben)
        erledigt.append(f"Sicherung {name}")
    except Exception:  # noqa: BLE001
        _LOGGER.warning("Hauszentrale: Sicherung vor dem Nullstart fehlgeschlagen", exc_info=True)
    # 2. Gelerntes, Statistiken, Zähler, Verläufe der Hauszentrale löschen
    ctrl._kein_speichern = True
    await ctrl._store.async_save({})
    for key in ("s21_heizung.vorschau",):
        try:
            await Store(hass, 1, key).async_save({})
        except Exception:  # noqa: BLE001
            pass
    for z in list(hass.data.get(DOMAIN, {}).get("zaehler_sensoren") or []):
        try:
            z.zuruecksetzen()
        except Exception:  # noqa: BLE001
            _LOGGER.debug("Zähler nicht zurückgesetzt", exc_info=True)
    erledigt.append("Statistiken, Zähler und Gelerntes")
    # eigenes CSV-Archiv beiseitelegen (nicht löschen) – das neue beginnt heute
    try:
        from .archiv import ORDNER as ARCHIV

        quelle = Path(hass.config.path(ARCHIV))

        def verschieben() -> bool:
            if quelle.exists() and any(quelle.iterdir()):
                quelle.rename(quelle.with_name(f"{ARCHIV}_vor_null_{time.strftime('%Y-%m-%d_%H-%M')}"))
                return True
            return False

        if await hass.async_add_executor_job(verschieben):
            erledigt.append("CSV-Archiv beiseitegelegt")
    except Exception:  # noqa: BLE001
        _LOGGER.debug("Archiv nicht verschoben", exc_info=True)
    # 3. Verlauf in Home Assistant: nur die eigenen Entitäten der Hauszentrale (nie die zugeordneten Sensoren)
    if msg["ha_verlauf"]:
        eigene = {e.entity_id for e in er.async_get(hass).entities.values() if e.platform == DOMAIN}
        eigene |= {st.entity_id for st in hass.states.async_all() if st.entity_id.startswith(("sensor.hauszentrale_", "binary_sensor.hauszentrale_"))}
        if eigene and "recorder" in hass.config.components:
            try:
                from homeassistant.components.recorder import get_instance

                get_instance(hass).async_clear_statistics(sorted(eigene))
                await hass.services.async_call("recorder", "purge_entities", {"entity_id": sorted(eigene), "keep_days": 0}, blocking=False)
                erledigt.append(f"Verlauf von {len(eigene)} Hauszentrale-Entitäten")
            except Exception:  # noqa: BLE001
                _LOGGER.warning("Hauszentrale: Verlauf nicht gelöscht", exc_info=True)
    # 4. Einstellungen auf Werkszustand – Sensor-Zuordnung bleibt
    if msg["einstellungen"]:
        alt = dict(entry.options.get(SETTINGS_KEY, {}))
        neu = null_einstellungen(alt, msg["geraete_behalten"], msg["push_behalten"])
        rollen = dict(_stored_roles(entry))
        if not msg["geraete_behalten"]:
            # Rollen, die auf gelöschte Geräte der Hauszentrale zeigen, freimachen
            rollen = {k: ("" if str(v).startswith("sensor.hauszentrale_") else v) for k, v in rollen.items()}
        hass.config_entries.async_update_entry(entry, options={**rollen, SETTINGS_KEY: neu})
        for key, spec in NUMBERS.items():
            try:
                await hass.services.async_call("number", "set_value", {"entity_id": NUMBER_ENTITY.format(key), "value": spec[1]}, blocking=False)
            except Exception:  # noqa: BLE001
                pass
        erledigt.append("Einstellungen auf Werkszustand" + (" (Geräte behalten)" if msg["geraete_behalten"] and neu.get("geraete") else ""))
    _LOGGER.warning("Hauszentrale: Neustart bei null – %s", "; ".join(erledigt))
    hass.async_create_task(hass.config_entries.async_reload(entry.entry_id))
    connection.send_result(msg["id"], {"erledigt": erledigt})


@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMAIN}/protokoll", vol.Optional("leeren", default=False): bool}
)
@callback
def ws_protokoll(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Fehlerprotokoll (letzte 50 Warnungen/Fehler) lesen oder leeren."""
    from .protokoll import protokoll

    p = protokoll()
    if msg["leeren"]:
        if not connection.user.is_admin:
            connection.send_error(msg["id"], "unauthorized", "Nur für Administratoren")
            return
        p.leeren()
    from . import beobachten

    if msg["leeren"]:
        beobachten.STATE["log"].clear()
    connection.send_result(msg["id"], {"eintraege": p.liste(), "beobachtet": beobachten.liste(), "beobachten": beobachten.aktiv(), "beob_bilanz": beobachten.bilanz()})


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/ertraege", vol.Optional("pool_neu"): bool})
@websocket_api.async_response
async def ws_ertraege(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Tageswerte (geschätzt aus der Hashrate) und echte Braiins-Pool-Auszahlungen – für Steuer-Liste und Pool-Vergleich."""
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    if ctrl is None:
        connection.send_error(msg["id"], "not_configured", "Hauszentrale ist nicht eingerichtet")
        return
    if msg.get("pool_neu") and ctrl.pool:
        if await ctrl.pool.abrufen(str(ctrl.cfg("pool_token") or ""), sofort=True):
            ctrl.save()
    connection.send_result(
        msg["id"],
        {
            "tage": ctrl.labor.tage_log(),
            "pool": ctrl.pool.tage if ctrl.pool else {},
            "pool_fehler": ctrl.pool.fehler if ctrl.pool else None,
            "pool_stand": ctrl.pool.stand if ctrl.pool else None,
            "pool_token": bool(ctrl.cfg("pool_token")),
            "pool_profil": ctrl.pool.profil if ctrl.pool else {},
            "miner_pools": [
                str((c["coord"].data or {}).get("pool") or "")
                for c in (hass.data.get(DOMAIN, {}).get("braiins") or {}).values()
                if c.get("coord") is not None and (c["coord"].data or {}).get("pool")
            ],
        },
    )


# ---------------------------------------------------------------- Braiins OS+ direkt
def _braiins_conns(entry: ConfigEntry) -> dict[str, dict[str, str]]:
    return dict(entry.options.get(BRAIINS_KEY) or {})


def _client(hass: HomeAssistant, c: dict[str, Any]) -> Any:
    """Verbindungsart wählen: pyasic (wie hass-miner, alle Firmwares) oder Braiins-OS+-REST."""
    if c.get("art") == "braiins":
        from homeassistant.helpers.aiohttp_client import async_get_clientsession

        from .braiins import BraiinsClient

        return BraiinsClient(async_get_clientsession(hass), c["ip"], c.get("user") or "root", c.get("password", ""))
    from .direkt import PyasicClient

    return PyasicClient(hass, c["ip"], c.get("user", ""), c.get("password", ""), c.get("rpc_pw", ""))


def _darf_ueberschreiben(eid: str | None) -> bool:
    """Bei der automatischen Zuordnung nur leere Rollen, hass-miner-Entitäten und eigene ersetzen."""
    if not eid:
        return True
    obj = eid.split(".", 1)[-1]
    return obj.startswith("s21_heizung_miner") or (obj.startswith("s21_") and not obj.startswith("s21_heizung"))


def _braiins_info(hass: HomeAssistant, entry: ConfigEntry) -> dict[str, Any]:
    live = hass.data.get(DOMAIN, {}).get("braiins", {})
    out = {}
    for nr, c in _braiins_conns(entry).items():
        conn = live.get(nr)
        d = (conn["coord"].data if conn else None) or {}
        out[nr] = {
            "ip": c.get("ip"),
            "user": c.get("user"),
            "art": c.get("art", "pyasic"),
            "verbunden": bool(conn and conn["coord"].last_update_success and d.get("online")),
            "fehler": str(conn["coord"].last_exception) if conn and not conn["coord"].last_update_success and conn["coord"].last_exception else None,
            **{k: d.get(k) for k in ("modell", "hostname", "version", "status", "tuner", "pool", "pools", "pt_min", "pt_max", "leistungsziel", "fehler_liste", "locate", "mining", "hersteller", "firmware", "hinweis")},
        }
    return out


async def _braiins_start(hass: HomeAssistant, entry: ConfigEntry) -> None:
    from datetime import timedelta

    from homeassistant.helpers.aiohttp_client import async_get_clientsession
    from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

    from .braiins import BraiinsClient

    live: dict[str, Any] = {}
    session = async_get_clientsession(hass)
    for nr, c in _braiins_conns(entry).items():
        client = _client(hass, c)

        async def _update(client=client) -> dict[str, Any]:
            from homeassistant.helpers.update_coordinator import UpdateFailed

            from .braiins import BraiinsError

            try:
                return await client.abrufen()
            except BraiinsError as err:
                raise UpdateFailed(str(err)) from err

        coord = DataUpdateCoordinator(hass, _LOGGER, name=f"{DOMAIN}_braiins_{nr}", update_method=_update, update_interval=timedelta(seconds=BRAIINS_INTERVAL_S))
        await coord.async_refresh()  # darf fehlschlagen: Entitäten sind dann erst einmal nicht verfügbar
        live[nr] = {"client": client, "coord": coord}
    hass.data[DOMAIN]["braiins"] = live

    # Neue Rollen (aus Updates) für schon verbundene Miner nachtragen – eigene Zuordnungen bleiben
    stored = {k: v for k, v in entry.options.items() if k not in (SETTINGS_KEY, BRAIINS_KEY)}
    neu = {}
    for nr, conn in live.items():
        boards = len((conn["coord"].data or {}).get("boards") or []) or 3
        for k, v in braiins_rollen(nr, boards).items():
            if stored.get(k) != v and _darf_ueberschreiben(stored.get(k)):
                neu[k] = v
    if neu and stored:
        hass.config_entries.async_update_entry(entry, options={**entry.options, **neu})
        _LOGGER.info("Hauszentrale: %d Miner-Werte automatisch zugeordnet", len(neu))


def _reload_later(hass: HomeAssistant, entry: ConfigEntry) -> None:
    hass.async_create_task(hass.config_entries.async_reload(entry.entry_id))


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/braiins_connect",
        vol.Required("nr"): vol.All(vol.Coerce(int), vol.Range(min=1, max=MAX_MINER)),
        vol.Required("ip"): str,
        vol.Optional("user", default=""): str,
        vol.Optional("password", default=""): str,
        vol.Optional("rpc_pw", default=""): str,
        vol.Optional("art", default="pyasic"): vol.In(["pyasic", "braiins"]),
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_braiins_connect(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Anmelden testen, Verbindung speichern, Rollen automatisch zuordnen, neu laden."""
    from homeassistant.helpers.aiohttp_client import async_get_clientsession

    from .braiins import BraiinsAuthError, BraiinsClient, BraiinsError

    entry = _entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_configured", "Hauszentrale ist nicht eingerichtet")
        return
    nr = str(msg["nr"])
    old = _braiins_conns(entry).get(nr, {})
    pw = msg["password"] or old.get("password", "")  # leeres Feld = bisheriges Passwort behalten
    art = msg.get("art", "pyasic")
    client = _client(hass, {"ip": msg["ip"], "user": msg["user"], "password": pw, "art": art, "rpc_pw": msg.get("rpc_pw", "")})
    try:
        await client.login()
        daten = await client.abrufen()
    except BraiinsAuthError as err:
        connection.send_error(msg["id"], "auth", str(err))
        return
    except BraiinsError as err:
        connection.send_error(msg["id"], "unreachable", str(err))
        return
    conns = _braiins_conns(entry)
    conns[nr] = {"ip": client.ip, "user": msg["user"], "password": pw, "art": art, "rpc_pw": msg.get("rpc_pw", "")}
    stored = {k: v for k, v in entry.options.items() if k not in (SETTINGS_KEY, BRAIINS_KEY)} or {k: v for k, v in entry.data.items() if k != SETTINGS_KEY}
    rollen = {k: v for k, v in braiins_rollen(nr, len(daten.get("boards") or []) or 3).items() if _darf_ueberschreiben(stored.get(k))}
    settings = dict(entry.options.get(SETTINGS_KEY, {}))
    if int(nr) > int(float(settings.get("miner_anzahl", 1) or 1)):
        settings["miner_anzahl"] = float(nr)
    hass.config_entries.async_update_entry(entry, options={**stored, **rollen, BRAIINS_KEY: conns, SETTINGS_KEY: settings})
    connection.send_result(
        msg["id"],
        {"modell": daten.get("modell"), "hostname": daten.get("hostname"), "version": daten.get("version"), "boards": len(daten.get("boards") or []), "zugeordnet": len(rollen), "pt_min": daten.get("pt_min"), "pt_max": daten.get("pt_max")},
    )
    _reload_later(hass, entry)


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/braiins_disconnect", vol.Required("nr"): vol.All(vol.Coerce(int), vol.Range(min=1, max=MAX_MINER))})
@websocket_api.require_admin
@callback
def ws_braiins_disconnect(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    entry = _entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_configured", "Hauszentrale ist nicht eingerichtet")
        return
    nr = str(msg["nr"])
    conns = _braiins_conns(entry)
    conns.pop(nr, None)
    eigene = braiins_rollen(nr, 4)
    stored = {k: v for k, v in entry.options.items() if k not in (SETTINGS_KEY, BRAIINS_KEY)}
    for key, eid in eigene.items():
        if stored.get(key) == eid:
            stored[key] = ""
    hass.config_entries.async_update_entry(entry, options={**stored, BRAIINS_KEY: conns, SETTINGS_KEY: entry.options.get(SETTINGS_KEY, {})})
    connection.send_result(msg["id"], {"ok": True})
    _reload_later(hass, entry)


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/braiins_action",
        vol.Required("nr"): vol.All(vol.Coerce(int), vol.Range(min=1, max=MAX_MINER)),
        vol.Required("action"): vol.In(["pause", "resume", "start", "stop", "restart", "reboot", "led_an", "led_aus", "leistungsziel"]),
        vol.Optional("watt"): vol.Coerce(int),
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_braiins_action(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    from .braiins import BraiinsError

    conn = hass.data.get(DOMAIN, {}).get("braiins", {}).get(str(msg["nr"]))
    if not conn:
        connection.send_error(msg["id"], "not_connected", f"Miner {msg['nr']} ist nicht verbunden")
        return
    c = conn["client"]
    a = msg["action"]
    try:
        if a == "leistungsziel":
            await c.leistungsziel(int(msg.get("watt") or 0))
        else:
            await {"pause": c.pause, "resume": c.fortsetzen, "start": c.start, "stop": c.stopp, "restart": c.neustart, "reboot": c.reboot}.get(a, lambda: c.led(a == "led_an"))()
    except BraiinsError as err:
        connection.send_error(msg["id"], "failed", str(err))
        return
    await conn["coord"].async_request_refresh()
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/miner_suchen", vol.Optional("subnetz"): str})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_miner_suchen(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Miner im Heimnetz suchen (pyasic)."""
    from .direkt import netz_suchen

    subnetz = msg.get("subnetz")
    if not subnetz:
        try:
            from homeassistant.components import network

            ip = await network.async_get_source_ip(hass)
            subnetz = ".".join(ip.split(".")[:3]) + ".0/24"
        except Exception:  # noqa: BLE001
            connection.send_error(msg["id"], "no_subnet", "Netz konnte nicht ermittelt werden – bitte IP-Bereich angeben")
            return
    try:
        gefunden = await netz_suchen(hass, subnetz)
    except Exception as err:  # noqa: BLE001
        connection.send_error(msg["id"], "scan_failed", f"Suche fehlgeschlagen: {err}")
        return
    connection.send_result(msg["id"], {"subnetz": subnetz, "miner": gefunden})


# ---------------------------------------------------------------- Einrichtung
async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Seite, Schnittstelle und Push-Nachrichten einrichten."""
    from .protokoll import protokoll

    protokoll()
    if entry.title != PANEL_TITLE:
        # alter Name (z. B. „S21 Heizung“ / „Energiezentrale“) aus früheren Versionen
        hass.config_entries.async_update_entry(entry, title=PANEL_TITLE)
    store = hass.data.setdefault(DOMAIN, {})
    if not store.get("static_registered"):
        await hass.http.async_register_static_paths(
            [StaticPathConfig(STATIC_URL, str(Path(__file__).parent / "frontend"), False)]
        )
        try:
            from homeassistant.components.frontend import add_extra_js_url

            add_extra_js_url(hass, f"{STATIC_URL}/s21-heizung-card.js?v={VERSION}")
            add_extra_js_url(hass, f"{STATIC_URL}/s21-heizung-oelwp.js?v={VERSION}")
        except Exception:  # noqa: BLE001 – Karte ist optional
            _LOGGER.debug("Dashboard-Karte konnte nicht registriert werden", exc_info=True)
        for command in (ws_get_config, ws_set_entities, ws_set_settings, ws_test_notify, ws_export, ws_import, ws_test, ws_braiins_connect, ws_braiins_disconnect, ws_braiins_action, ws_miner_suchen, ws_fahrplan, ws_lotto, ws_braiins_info, ws_diagnose, ws_protokoll, ws_zuruecksetzen, ws_selbsttest, ws_ertraege, ws_sicherungen, ws_spotpreise, ws_hand, ws_kleinminer, ws_raeume, ws_zuhause, ws_haushalt, ws_strategie, ws_warum, ws_vorschau, ws_fluss_rueckblick, ws_ziele, ws_haus, ws_wache, ws_heizopt, ws_mehr, ws_eplan, ws_geraete, ws_effizienz, ws_nullstart, ws_eigene_energie, ws_ersparnis, ws_heute, ws_push_test, ws_ereignisse, ws_alltag, ws_hausverstand, ws_oelwp):
            websocket_api.async_register_command(hass, command)
        try:
            from .ueberwachung import view_registrieren

            view_registrieren(hass)
        except Exception:  # noqa: BLE001
            _LOGGER.warning("Überwachung: Bild-Adresse nicht registriert", exc_info=True)
        try:
            from homeassistant.components.http import HomeAssistantView
            from aiohttp import web

            class _AppView(HomeAssistantView):
                """Kurze Adresse für die eigene App: http(s)://<home-assistant>/hauszentrale"""

                url = "/hauszentrale"
                name = "s21_heizung:app"
                requires_auth = False

                async def get(self, request: Any) -> Any:
                    raise web.HTTPFound(f"{STATIC_URL}/app.html")

            hass.http.register_view(_AppView())

            class _GastView(HomeAssistantView):
                """Gäste-Link: einfache Seite ohne Anmeldung, läuft nach X Tagen ab (⚙ › Check › Gäste-Links)."""

                url = "/hauszentrale/gast/{token}"
                name = "s21_heizung:gast"
                requires_auth = False

                async def get(self, request: Any, token: str) -> Any:
                    from .gastseite import seite

                    ctrl = hass.data.get(DOMAIN, {}).get("controller")
                    g = ctrl.alltag.gast(token) if ctrl is not None else None
                    if g is None:
                        return web.Response(text="<!DOCTYPE html><meta charset=utf-8><title>Abgelaufen</title><body style='font-family:system-ui;padding:40px;text-align:center'><h2>Dieser Gäste-Link ist abgelaufen.</h2></body>", content_type="text/html", status=404)
                    return web.Response(text=seite(ctrl, g), content_type="text/html", headers={"Cache-Control": "no-store", "X-Robots-Tag": "noindex"})

            hass.http.register_view(_GastView())
        except Exception:  # noqa: BLE001
            _LOGGER.warning("Eigene App: Adresse /hauszentrale nicht registriert", exc_info=True)
        try:
            from .archiv import view_registrieren as archiv_view

            archiv_view(hass, lambda: getattr(hass.data.get(DOMAIN, {}).get("controller"), "archiv", None))
        except Exception:  # noqa: BLE001
            _LOGGER.warning("Archiv: Download-Adresse nicht registriert", exc_info=True)
        store["static_registered"] = True

    await panel_custom.async_register_panel(
        hass,
        frontend_url_path=PANEL_URL,
        webcomponent_name=PANEL_COMPONENT,
        sidebar_title=PANEL_TITLE,
        sidebar_icon=PANEL_ICON,
        module_url=f"{STATIC_URL}/s21-heizung-panel.js?v={VERSION}",
        config={"entities": _entities(entry), "version": VERSION},
        require_admin=False,
    )

    notifier = Notifier(hass, entry)
    notifier.start()
    store["notifier"] = notifier

    await _braiins_start(hass, entry)

    controller = Controller(hass, lambda: _entities(entry), lambda: _settings(entry), notifier)
    await controller.async_load()
    store["controller"] = controller

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    # Alte Regelung aus dem YAML-Paket abschalten, damit sich nichts gegenseitig stört
    for old in OLD_AUTOMATIONS:
        state = hass.states.get(old)
        if state and state.state == "on":
            await hass.services.async_call("automation", "turn_off", {"entity_id": old, "stop_actions": True}, blocking=True)
            _LOGGER.info("Hauszentrale: alte Paket-Automation %s abgeschaltet", old)

    controller.start()

    if not store.get("services_registered"):
        async def _svc_start(call: ServiceCall) -> None:
            ctrl = hass.data.get(DOMAIN, {}).get("controller")
            if ctrl:
                err = await ctrl.hand_start(call.data.get("watt"))
                if err:
                    raise HomeAssistantError(err)

        async def _svc_stop(call: ServiceCall) -> None:
            ctrl = hass.data.get(DOMAIN, {}).get("controller")
            if ctrl:
                await ctrl.hand_stop()

        hass.services.async_register(DOMAIN, "start", _svc_start, schema=vol.Schema({vol.Optional("watt"): vol.Coerce(int)}))
        hass.services.async_register(DOMAIN, "stop", _svc_stop)
        store["services_registered"] = True

    # Bei geänderter Zuordnung nur Überwachung, Regler und PV-Sensor auffrischen (kein Neuladen der Seite)
    async def _options_updated(hass: HomeAssistant, entry: ConfigEntry) -> None:
        notifier.start()
        controller.start()
        sensor = hass.data.get(DOMAIN, {}).get("pv_sensor")
        if sensor:
            sensor.refresh()

    entry.async_on_unload(entry.add_update_listener(_options_updated))
    entry.async_create_background_task(hass, _auto_backup(hass, entry), f"{DOMAIN}_sicherung")
    from homeassistant.helpers.event import async_track_time_change

    async def _nachts(_now: Any) -> None:
        await _nacht_sicherung(hass, entry)

    entry.async_on_unload(async_track_time_change(hass, _nachts, hour=3, minute=17, second=0))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Seite und Überwachung entfernen."""
    notifier: Notifier | None = hass.data.get(DOMAIN, {}).pop("notifier", None)
    if notifier:
        notifier.stop()
    controller: Controller | None = hass.data.get(DOMAIN, {}).pop("controller", None)
    if controller:
        controller.stop()
    hass.data.get(DOMAIN, {}).pop("pv_sensor", None)
    for conn in hass.data.get(DOMAIN, {}).pop("braiins", {}).values():
        await conn["coord"].async_shutdown()
    frontend.async_remove_panel(hass, PANEL_URL)
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
