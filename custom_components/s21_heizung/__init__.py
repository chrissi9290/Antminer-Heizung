"""S21 Heizung – eigene Seite in Home Assistant für die Miner-Heizung."""

from __future__ import annotations

import logging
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
    BETRIEBSART_ENTITY_ID,
    DOMAIN,
    GROUPS,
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
PLATFORMS = ["sensor", "select", "number", "binary_sensor"]
OFF_STATES = ("unavailable", "unknown")


def default_entities() -> dict[str, str]:
    """Vorgabe-Zuordnung aller Rollen (leere Vorgaben ausgelassen)."""
    return {key: default for roles in GROUPS.values() for key, default, *_ in roles if default}


def _entities(entry: ConfigEntry) -> dict[str, str]:
    """Zuordnung: Vorgaben für neue Rollen, gespeicherte Werte, bewusst geleerte ("") weglassen."""
    source = entry.options if any(k != SETTINGS_KEY for k in entry.options) else entry.data
    stored = {k: v for k, v in source.items() if k != SETTINGS_KEY}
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
    return {**SETTINGS, **entry.options.get(SETTINGS_KEY, {})}


def _entry(hass: HomeAssistant) -> ConfigEntry | None:
    entries = hass.config_entries.async_entries(DOMAIN)
    return entries[0] if entries else None


def _roles_meta() -> list[dict[str, Any]]:
    return [
        {"group": STEP_TITLES[group][0], "key": key, "label": label, "domains": domains}
        for group, roles in GROUPS.items()
        for key, _default, domains, label, _en in roles
    ]


def _validate_settings(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise vol.Invalid("Einstellungen müssen ein Objekt sein")
    out: dict[str, Any] = {}
    for key, val in value.items():
        if key not in SETTINGS:
            raise vol.Invalid(f"Unbekannte Einstellung: {key}")
        if key in SETTINGS_TEXT:
            out[key] = cv.string(val).strip() if val is not None else ""
        else:
            num = vol.Coerce(float)(val)
            if num < 0:
                raise vol.Invalid(f"{key} darf nicht negativ sein")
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
        watch = [ents[r] for r in ("status", "kuehlpumpe", "miner_switch") if r in ents]
        if watch:
            self._unsubs.append(async_track_state_change_event(self.hass, watch, self._on_state))
        self._unsubs.append(self.hass.bus.async_listen("mobile_app_notification_action", self._on_action))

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
        power = self._num(ents.get("leistung")) or 0

        if entity_id == ents.get("status") and cfg.get("push_notaus"):
            if new.state.startswith("NOTAUS") and not (old and old.state.startswith("NOTAUS")):
                self._send(
                    "notaus",
                    "⛔ S21 Notaus",
                    new.state,
                    [
                        {"action": "S21_PUMPE_AN", "title": "Pumpe einschalten"},
                        {"action": "S21_MINER_STOP", "title": "Miner stoppen"},
                    ],
                )
        elif entity_id == ents.get("kuehlpumpe") and cfg.get("push_pumpe"):
            if new.state in OFF_STATES and power > 200:
                self._send(
                    "pumpe",
                    "🚨 S21 Kühlerpumpe nicht erreichbar",
                    f"Der Miner zieht {power:.0f} W, die Kühlerpumpe meldet sich nicht.",
                    [
                        {"action": "S21_MINER_STOP", "title": "Miner stoppen"},
                        {"action": "S21_PUMPE_AN", "title": "Pumpe einschalten"},
                    ],
                )
        elif entity_id == ents.get("miner_switch") and cfg.get("push_offline"):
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
        state = self.hass.states.get(ents.get("miner_switch", ""))
        if state and state.state in OFF_STATES:
            self._send("offline", "⚠️ S21 offline", "Der Miner ist seit 5 Minuten nicht erreichbar.", [])

    def _send(self, kind: str, title: str, message: str, actions: list[dict], force: bool = False) -> bool:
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
        self.hass.async_create_task(
            self.hass.services.async_call(
                "notify", service, {"title": title, "message": message, "data": data}, blocking=False
            )
        )
        return True

    @callback
    def _on_action(self, event: Event) -> None:
        action = event.data.get("action")
        ents = _entities(self.entry)
        if action == "S21_PUMPE_AN" and ents.get("kuehlpumpe"):
            self.hass.async_create_task(
                self.hass.services.async_call("switch", "turn_on", {"entity_id": ents["kuehlpumpe"]})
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
        connection.send_error(msg["id"], "not_configured", "S21 Heizung ist nicht eingerichtet")
        return
    connection.send_result(
        msg["id"],
        {"entities": _entities(entry), "roles": _roles_meta(), "settings": _settings(entry), "version": VERSION},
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
        connection.send_error(msg["id"], "not_configured", "S21 Heizung ist nicht eingerichtet")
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
        connection.send_error(msg["id"], "not_configured", "S21 Heizung ist nicht eingerichtet")
        return
    stored = {k: v for k, v in entry.options.items() if k != SETTINGS_KEY} or dict(entry.data)
    options = {**stored, SETTINGS_KEY: {**entry.options.get(SETTINGS_KEY, {}), **msg["settings"]}}
    hass.config_entries.async_update_entry(entry, options=options)
    connection.send_result(msg["id"], {"settings": _settings(entry)})


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/test_notify"})
@websocket_api.require_admin
@callback
def ws_test_notify(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Testnachricht an den eingestellten Dienst."""
    notifier: Notifier | None = hass.data.get(DOMAIN, {}).get("notifier")
    if notifier is None:
        connection.send_error(msg["id"], "not_configured", "S21 Heizung ist nicht eingerichtet")
        return
    ok = notifier._send(
        "test",
        "✅ S21 Heizung",
        "Testnachricht – Push-Nachrichten funktionieren.",
        [{"action": "S21_PUMPE_AN", "title": "Pumpe einschalten"}],
        force=True,
    )
    if not ok:
        connection.send_error(msg["id"], "no_service", "Kein Benachrichtigungsdienst eingestellt")
        return
    connection.send_result(msg["id"], {"sent": True})


# ---------------------------------------------------------------- Einrichtung
async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Seite, Schnittstelle und Push-Nachrichten einrichten."""
    store = hass.data.setdefault(DOMAIN, {})
    if not store.get("static_registered"):
        await hass.http.async_register_static_paths(
            [StaticPathConfig(STATIC_URL, str(Path(__file__).parent / "frontend"), False)]
        )
        for command in (ws_get_config, ws_set_entities, ws_set_settings, ws_test_notify):
            websocket_api.async_register_command(hass, command)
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

    controller = Controller(hass, lambda: _entities(entry), lambda: _settings(entry), notifier)
    store["controller"] = controller

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    # Alte Regelung aus dem YAML-Paket abschalten, damit sich nichts gegenseitig stört
    for old in OLD_AUTOMATIONS:
        state = hass.states.get(old)
        if state and state.state == "on":
            await hass.services.async_call("automation", "turn_off", {"entity_id": old, "stop_actions": True}, blocking=True)
            _LOGGER.info("S21 Heizung: alte Paket-Automation %s abgeschaltet", old)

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
    frontend.async_remove_panel(hass, PANEL_URL)
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
