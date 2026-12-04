"""Kalender nutzen: Urlaub, Gäste, Homeoffice … aus Kalendern lesen – Heizung, Anwesenheit und Warmwasser richten sich danach.

Gelesen wird über den Home-Assistant-Dienst calendar.get_events (jeder Kalender: Google, CalDAV, lokal, Outlook …).
Regeln: Stichwort im Titel oder in der Beschreibung → Aktion.
"""

from __future__ import annotations

import logging
import re
import time
from datetime import datetime, timedelta
from typing import Any

import voluptuous as vol

_LOGGER = logging.getLogger(__name__)

AKTIONEN = {
    "urlaub": "🧳 Urlaub – Anwesenheit „Urlaub“, Räume sparen, kein Warmwasser vorladen",
    "abwesend": "🚪 Abwesend – Räume auf Spartemperatur",
    "komfort": "🛋️ Komfort – gewählte Räume warm (z. B. Gäste, Homeoffice)",
    "zuhause": "🏠 Zu Hause – gilt als anwesend, auch wenn die Handys weg sind",
    "warmwasser": "🚿 Warmwasser vorher laden (z. B. Gäste)",
}
EID = re.compile(r"^calendar\.[a-z0-9_]+$")


def _f(v: Any, d: float) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return d


def kalender_pruefen(val: Any) -> dict[str, Any]:
    if not isinstance(val, dict):
        raise vol.Invalid("kalender muss ein Objekt sein")
    regeln = []
    for r in (val.get("regeln") or [])[:20]:
        if not isinstance(r, dict):
            continue
        worte = [w.strip()[:30] for w in str(r.get("worte") or "").split(",") if w.strip()][:8]
        aktion = r.get("aktion") if r.get("aktion") in AKTIONEN else "abwesend"
        if not worte:
            continue
        regeln.append({
            "worte": ", ".join(worte),
            "aktion": aktion,
            "raeume": [str(x)[:40] for x in (r.get("raeume") or []) if x][:20],
            "vorlauf_min": int(max(0, min(720, _f(r.get("vorlauf_min"), 60)))),
        })
    if not regeln and "regeln" not in val:
        regeln = [
            {"worte": "Urlaub, Ferien, Verreist", "aktion": "urlaub", "raeume": [], "vorlauf_min": 180},
            {"worte": "Gäste, Besuch", "aktion": "komfort", "raeume": [], "vorlauf_min": 120},
            {"worte": "Homeoffice, Home-Office", "aktion": "komfort", "raeume": [], "vorlauf_min": 60},
        ]
    return {
        "aktiv": bool(val.get("aktiv", False)),
        "kalender": [k for k in (str(x).strip().lower() for x in (val.get("kalender") or [])) if EID.match(k)][:10],
        "regeln": regeln,
        "push": bool(val.get("push", True)),
    }


def passt(regel: dict[str, Any], titel: str, text: str) -> bool:
    hay = f"{titel} {text}".lower()
    return any(w.strip().lower() and w.strip().lower() in hay for w in regel["worte"].split(","))


class Kalender:
    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.termine: list[dict[str, Any]] = []  # gefundene Termine mit Regel
        self.fehler = ""
        self._abruf = 0.0
        self._gesetzt: dict[str, Any] = {}  # Anwesenheit, die der Kalender gesetzt hat
        self._ww_gemacht: set[str] = set()
        self._gemeldet: set[str] = set()

    # ------------------------------------------------------------ Speicher
    def laden(self, d: dict[str, Any] | None) -> None:
        d = d or {}
        self.termine = [t for t in (d.get("termine") or []) if isinstance(t, dict)][:60]
        self._gesetzt = dict(d.get("gesetzt") or {})
        self._gemeldet = set(d.get("gemeldet") or [])

    def daten(self) -> dict[str, Any]:
        return {"termine": self.termine[:60], "gesetzt": self._gesetzt, "gemeldet": sorted(self._gemeldet)[-100:]}

    def cfg(self) -> dict[str, Any]:
        try:
            return kalender_pruefen(self.c._settings().get("kalender") or {})
        except vol.Invalid:
            return kalender_pruefen({})

    # ------------------------------------------------------------ Termine holen
    async def abrufen(self, jetzt: datetime | None = None) -> None:
        cfg = self.cfg()
        if not cfg["aktiv"] or not cfg["kalender"]:
            self.termine = []
            return
        jetzt = jetzt or datetime.now().astimezone()
        try:
            res = await self.c.hass.services.async_call(
                "calendar", "get_events",
                {"entity_id": cfg["kalender"], "start_date_time": (jetzt - timedelta(days=1)).isoformat(), "end_date_time": (jetzt + timedelta(days=14)).isoformat()},
                blocking=True, return_response=True,
            )
            self.fehler = ""
        except Exception as err:  # noqa: BLE001
            self.fehler = f"Kalender nicht lesbar: {err}"
            _LOGGER.warning("Hauszentrale: %s", self.fehler)
            return
        self.termine = self.auswerten(res or {}, cfg)

    @staticmethod
    def _zeit(v: Any) -> datetime | None:
        if not v:
            return None
        s = str(v)
        try:
            if len(s) == 10:  # ganztägig
                d = datetime.fromisoformat(s)
                return d.astimezone()
            d = datetime.fromisoformat(s.replace("Z", "+00:00"))
            return d if d.tzinfo else d.astimezone()
        except ValueError:
            return None

    def auswerten(self, res: dict[str, Any], cfg: dict[str, Any]) -> list[dict[str, Any]]:
        out = []
        for kal, inhalt in res.items():
            for ev in (inhalt or {}).get("events") or []:
                titel = str(ev.get("summary") or "")
                text = f"{ev.get('description') or ''} {ev.get('location') or ''}"
                a, b = self._zeit(ev.get("start")), self._zeit(ev.get("end"))
                if not a or not b:
                    continue
                for i, r in enumerate(cfg["regeln"]):
                    if passt(r, titel, text):
                        out.append({"id": f"{kal}|{a.isoformat()}|{titel}"[:200], "kalender": kal, "titel": titel[:80], "start": a.timestamp(), "ende": b.timestamp(), "regel": i, "aktion": r["aktion"], "raeume": r["raeume"], "vorlauf_min": r["vorlauf_min"]})
                        break
        out.sort(key=lambda t: t["start"])
        return out[:60]

    # ------------------------------------------------------------ Was gilt jetzt?
    def aktiv(self, jetzt_ts: float | None = None, aktion: str | None = None) -> list[dict[str, Any]]:
        t = time.time() if jetzt_ts is None else jetzt_ts
        out = []
        for e in self.termine:
            vor = e["vorlauf_min"] * 60 if e["aktion"] in ("komfort", "warmwasser") else 0
            if e["start"] - vor <= t < e["ende"] and (aktion is None or e["aktion"] == aktion):
                out.append(e)
        return out

    def urlaub(self) -> bool:
        return bool(self.cfg()["aktiv"] and self.aktiv(aktion="urlaub"))

    def anpassen(self, r: dict[str, Any], soll: float, grund: str, komfort_temp: float) -> tuple[float, str]:
        """Solltemperatur eines Raums nach Kalender (nur Räume im Modus „auto“)."""
        if not self.cfg()["aktiv"] or r.get("modus") != "auto":
            return soll, grund
        aktiv = self.aktiv()
        for e in aktiv:
            gilt = not e["raeume"] or r["id"] in e["raeume"] or r.get("name") in e["raeume"]
            if not gilt:
                continue
            if e["aktion"] == "komfort" and komfort_temp > soll:
                return komfort_temp, f"Kalender: {e['titel']}"
        for e in aktiv:
            gilt = not e["raeume"] or r["id"] in e["raeume"] or r.get("name") in e["raeume"]
            if gilt and e["aktion"] in ("urlaub", "abwesend"):
                eco = float(r.get("eco") or 18)
                if soll > eco:
                    return eco, f"Kalender: {e['titel']} – {eco:.0f} °C".replace(".", ",")
        return soll, grund

    # ------------------------------------------------------------ Takt
    async def tick(self) -> None:
        cfg = self.cfg()
        if not cfg["aktiv"]:
            return
        jetzt = time.time()
        if jetzt - self._abruf > 900:
            self._abruf = jetzt
            await self.abrufen()
        await self._anwesenheit(cfg, jetzt)
        await self._warmwasser(jetzt)

    async def _anwesenheit(self, cfg: dict[str, Any], jetzt: float) -> None:
        z = getattr(self.c, "zentrale", None)
        if z is None or not hasattr(z, "modus_setzen"):
            return
        ziel = None
        termin = None
        for art, modus in (("urlaub", "urlaub"), ("zuhause", "zuhause")):
            akt = self.aktiv(jetzt, art)
            if akt:
                ziel, termin = modus, akt[0]
                break
        gesetzt = self._gesetzt.get("modus")
        if ziel and (gesetzt != ziel or self._gesetzt.get("id") != termin["id"]):
            if getattr(z, "modus", "auto") in ("auto", gesetzt):
                rest_h = max(0.5, (termin["ende"] - jetzt) / 3600)
                z.modus_setzen(ziel, rest_h)
                self._gesetzt = {"modus": ziel, "id": termin["id"]}
                if cfg["push"] and termin["id"] not in self._gemeldet and getattr(self.c, "notifier", None):
                    self._gemeldet.add(termin["id"])
                    txt = {"urlaub": "🧳 Urlaub laut Kalender – Heizung spart, Anwesenheit auf Urlaub", "zuhause": "🏠 Laut Kalender ist jemand zu Hause"}[ziel]
                    try:
                        self.c.notifier._send("kalender", "📅 Kalender", f"{txt}: {termin['titel']}", [], force=True)
                    except Exception:  # noqa: BLE001
                        pass
                self.c.save()
        elif not ziel and gesetzt:
            if getattr(z, "modus", "auto") == gesetzt:
                z.modus_setzen("auto")
            self._gesetzt = {}
            self.c.save()

    async def _warmwasser(self, jetzt: float) -> None:
        for e in self.aktiv(jetzt, "warmwasser"):
            if e["id"] in self._ww_gemacht:
                continue
            self._ww_gemacht.add(e["id"])
            ent = self.c.ent("wp_ww_laden") if hasattr(self.c, "ent") else None
            if ent:
                dom = ent.split(".")[0]
                try:
                    await self.c.dienst(dom, "press" if dom in ("button", "input_button") else "turn_on", {"entity_id": ent})
                except Exception:  # noqa: BLE001
                    pass

    def ww_pausiert(self) -> bool:
        """Im Urlaub kein Warmwasser vorladen."""
        return self.urlaub()

    def anzeige(self) -> dict[str, Any]:
        cfg = self.cfg()
        jetzt = time.time()
        return {
            "cfg": cfg,
            "aktionen": AKTIONEN,
            "termine": [{**t, "aktiv": t in self.aktiv(jetzt)} for t in self.termine if t["ende"] > jetzt][:20],
            "fehler": self.fehler,
            "kalender": sorted(s.entity_id for s in self.c.hass.states.async_all("calendar")),
        }
