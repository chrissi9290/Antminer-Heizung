"""Eigene PV-Prognose für das Energie-Dashboard von Home Assistant."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from .const import DOMAIN


async def async_get_solar_forecast(hass: HomeAssistant, config_entry_id: str) -> dict[str, dict[str, float | int]] | None:
    ctrl = hass.data.get(DOMAIN, {}).get("controller")
    p = getattr(ctrl, "prognose", None) if ctrl else None
    if not p or not p.roh:
        return None
    return {"wh_hours": {dt_util.utc_from_timestamp(k).isoformat(): v for k, v in sorted(p.stunden().items())}}
