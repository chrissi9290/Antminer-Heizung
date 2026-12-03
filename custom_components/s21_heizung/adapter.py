"""Geräte-Adapter der Hauszentrale.

Die Hauszentrale (Räume, Anwesenheit, Bewegungslicht, Klingel, Notfall, Familie) spricht Geräte nur über
diese Schicht an: Zustand lesen, schalten, auf Änderungen hören, Kamerabild holen. Heute steckt dahinter
Home Assistant (HAAdapter). Soll die Hauszentrale einmal ohne Home Assistant laufen, wird nur diese Datei
durch einen anderen Adapter ersetzt (z. B. MQTT/Zigbee2MQTT, ESPHome-API, Shelly-HTTP, ONVIF/RTSP) –
die Einstellungen (Räume, Personen, Regeln) liegen schon heute vollständig in der Hauszentrale selbst.

Geräte-Adressen haben die Form „art.name“ (heute = HA-Entitäts-ID). Arten, die die Hauszentrale versteht:
light, switch, fan, cover, lock, valve, siren, media_player, climate, camera, binary_sensor, sensor,
person, device_tracker, event.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass
class Zustand:
    id: str
    wert: str
    attr: dict[str, Any] = field(default_factory=dict)
    seit: float | None = None

    @property
    def art(self) -> str:
        return self.id.split(".", 1)[0]

    @property
    def name(self) -> str:
        return str(self.attr.get("friendly_name") or self.id)

    @property
    def klasse(self) -> str | None:
        return self.attr.get("device_class")

    @property
    def erreichbar(self) -> bool:
        return self.wert not in ("unavailable", "unknown")


ZUHAUSE_WERTE = ("home", "on", "zuhause", "true")


def ist_zuhause(z: Zustand | None) -> bool:
    """Personen/Tracker: „home“; Anwesenheits-Melder (z. B. WLAN-Präsenz): „on“."""
    return z is not None and str(z.wert).lower() in ZUHAUSE_WERTE


class HAAdapter:
    """Home Assistant als Geräte-Quelle."""

    name = "Home Assistant"

    def __init__(self, hass: Any, dienst: Callable[..., Any] | None = None) -> None:
        self.hass = hass
        self._dienst = dienst

    def zustand(self, gid: str) -> Zustand | None:
        st = self.hass.states.get(gid)
        if st is None:
            return None
        seit = None
        try:
            seit = st.last_changed.timestamp()
        except Exception:  # noqa: BLE001
            pass
        return Zustand(gid, str(st.state), dict(st.attributes), seit)

    def alle(self, *arten: str) -> list[Zustand]:
        return [z for z in (self.zustand(s.entity_id) for s in self.hass.states.async_all(arten if arten else None)) if z]

    async def schalten(self, art: str, befehl: str, ids: list[str], **daten: Any) -> None:
        if not ids:
            return
        if self._dienst is not None:
            await self._dienst(art, befehl, {"entity_id": ids, **daten}, blocking=False)
        else:
            await self.hass.services.async_call(art, befehl, {"entity_id": ids, **daten}, blocking=False)

    def beobachten(self, ids: list[str], rueckruf: Callable[[str, Zustand | None, Zustand | None], None]) -> Callable[[], None]:
        from homeassistant.helpers.event import async_track_state_change_event

        def _cb(event: Any) -> None:
            neu, alt = event.data.get("new_state"), event.data.get("old_state")
            rueckruf(
                event.data.get("entity_id"),
                Zustand(neu.entity_id, str(neu.state), dict(neu.attributes)) if neu is not None else None,
                Zustand(alt.entity_id, str(alt.state), dict(alt.attributes)) if alt is not None else None,
            )

        return async_track_state_change_event(self.hass, list(ids), _cb)

    async def kamerabild(self, gid: str) -> bytes:
        from homeassistant.components.camera import async_get_image

        return (await async_get_image(self.hass, gid, timeout=10)).content

    def bereiche(self) -> list[dict[str, Any]]:
        """Nur für den einmaligen Import: Räume, wie sie in Home Assistant angelegt sind."""
        from homeassistant.helpers import area_registry as ar
        from homeassistant.helpers import device_registry as dr
        from homeassistant.helpers import entity_registry as er

        areg, dreg, ereg = ar.async_get(self.hass), dr.async_get(self.hass), er.async_get(self.hass)
        out: dict[str, dict[str, Any]] = {a.id: {"id": a.id, "name": a.name, "geraete": []} for a in areg.async_list_areas()}
        for e in ereg.entities.values():
            if e.disabled_by or e.hidden_by or e.entity_category is not None or e.platform == "s21_heizung":
                continue
            area = e.area_id
            if not area and e.device_id:
                d = dreg.async_get(e.device_id)
                area = d.area_id if d else None
            if area in out:
                out[area]["geraete"].append(e.entity_id)
        return list(out.values())

    def gleiches_geraet(self, a: str, b: str) -> bool:
        from homeassistant.helpers import entity_registry as er

        ereg = er.async_get(self.hass)
        x, y = ereg.async_get(a), ereg.async_get(b)
        return bool(x and y and x.device_id and x.device_id == y.device_id)

    def batterie_von(self, gid: str) -> float | None:
        """Batteriestand eines Melders: Attribut oder Batterie-Sensor am gleichen Gerät."""
        z = self.zustand(gid)
        if z and z.attr.get("battery_level") is not None:
            try:
                return float(z.attr["battery_level"])
            except (TypeError, ValueError):
                return None
        try:
            from homeassistant.helpers import entity_registry as er

            ereg = er.async_get(self.hass)
            e = ereg.async_get(gid)
            if not e or not e.device_id:
                return None
            for x in ereg.entities.values():
                if x.device_id == e.device_id and x.entity_id.startswith("sensor."):
                    st = self.hass.states.get(x.entity_id)
                    if st is not None and st.attributes.get("device_class") == "battery":
                        return float(st.state)
        except Exception:  # noqa: BLE001
            return None
        return None
