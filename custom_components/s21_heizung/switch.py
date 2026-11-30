"""Schalter der direkt verbundenen Miner."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .braiins_entities import MiningSwitch, miners


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    extra = [MiningSwitch(nr, conn) for nr, conn in miners(hass).items()]
    if extra:
        async_add_entities(extra)
