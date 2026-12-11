"""Diagnose-Daten (Einstellungen → Geräte & Dienste → Hauszentrale → Diagnose herunterladen)."""

from __future__ import annotations

import platform
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import __version__ as HA_VERSION
from homeassistant.core import HomeAssistant

from .const import BRAIINS_KEY, DOMAIN, VERSION

SETTINGS_KEY = "_settings"

GEHEIM = {"password", "passwort", "rpc_pw", "pool_passwort", "solo_adresse", "token", "pool_token", "user", "notify_dienst", "tibber_token", "benutzer", "lokal_host", "host", "access_token", "refresh_token", "api_key", "sn", "serial"}


def _schwaerzen(v: Any) -> Any:
    if isinstance(v, dict):
        return {k: ("***" if k in GEHEIM and v.get(k) else _schwaerzen(x)) for k, x in v.items()}
    if isinstance(v, list):
        return [_schwaerzen(x) for x in v]
    return v


def sammeln(hass: HomeAssistant, entry: ConfigEntry) -> dict[str, Any]:
    store = hass.data.get(DOMAIN, {})
    ctrl = store.get("controller")
    roles = {k: v for k, v in entry.options.items() if k not in (SETTINGS_KEY, BRAIINS_KEY)}
    zustand = {}
    for role, eid in roles.items():
        st = hass.states.get(eid) if isinstance(eid, str) and eid else None
        zustand[role] = {"entity": eid, "state": st.state if st else "fehlt", "unit": st.attributes.get("unit_of_measurement") if st else None}
    attrs: dict[str, Any] = {}
    if ctrl:
        try:
            attrs = ctrl.attributes()
            attrs.pop("abkuehlung_kurve", None)
        except Exception as err:  # noqa: BLE001
            attrs = {"fehler": str(err)}
    braiins = {}
    for nr, c in (store.get("braiins") or {}).items():
        coord = c.get("coord")
        d = (coord.data if coord else None) or {}
        braiins[nr] = {
            "online": bool(coord and coord.last_update_success),
            "fehler": str(coord.last_exception) if coord and coord.last_exception else None,
            **{k: d.get(k) for k in ("modell", "version", "status", "tuner", "leistung", "hashrate", "fehler_liste", "pools")},
        }
    return _schwaerzen(
        {
            "version": VERSION,
            "home_assistant": HA_VERSION,
            "python": platform.python_version(),
            "einstellungen": entry.options.get(SETTINGS_KEY, {}),
            "verbindungen": entry.options.get(BRAIINS_KEY, {}),
            "zuordnung": zustand,
            "regelung": {
                "status": getattr(ctrl, "status", None),
                "phase": getattr(ctrl, "phase", None),
                "notaus": getattr(ctrl, "notaus", None),
                "attribute": attrs,
                "abkuehlung": ctrl.lern.daten() if ctrl else None,
                "fahrplan": {k: (ctrl.fahrplan or {}).get(k) for k in ("ok", "grund", "strategie", "voll_um", "kamin_ab", "tage", "berechnet")} if ctrl else None,
            },
            "miner_direkt": braiins,
        }
    )


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: ConfigEntry) -> dict[str, Any]:
    return sammeln(hass, entry)
