"""Überwachungszentrale: vorhandene Kameras aus Home Assistant, Scharf/Unscharf, Alarm mit Bild.

- Kameras: alle camera.* (oder eine Auswahl). Live-Bild über den HA-Kamera-Proxy.
- Auslöser: Bewegungs-/Personen-Melder der Kameras (gleiches Gerät) und Tür-/Fensterkontakte.
- Modi: aus · außen (nur Außen-Auslöser, z. B. nachts) · voll · auto (voll bei Abwesenheit, außen bei Nachtruhe).
- Bei Alarm: Schnappschuss der passenden Kamera (gespeichert, nur mit Anmeldung abrufbar), Push mit Bild
  und Knöpfen („Unscharf“, „Licht an“), optional Licht an und Sirene.
"""

from __future__ import annotations

import logging
import re
import secrets
import time
from pathlib import Path
from typing import Any

import voluptuous as vol

_LOGGER = logging.getLogger(__name__)

MODI = ("aus", "aussen", "voll", "auto")
ORDNER = "s21_heizung_wache"
EID = re.compile(r"^[a-z_]+\.[a-z0-9_]+$")
AUSSEN_WORTE = ("aussen", "außen", "garten", "hof", "einfahrt", "terrasse", "garage", "carport", "eingang", "haust", "front", "street", "outdoor", "balkon")
TRIGGER_KLASSEN = ("motion", "occupancy", "presence", "door", "window", "garage_door", "opening", "vibration")


def _eids(v: Any, n: int = 60) -> list[str]:
    out: list[str] = []
    for x in v if isinstance(v, (list, tuple)) else []:
        s = str(x or "").strip().lower()
        if EID.match(s) and s not in out:
            out.append(s)
    return out[:n]


def _f(v: Any, d: float) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return d


def wache_pruefen(val: Any) -> dict[str, Any]:
    if not isinstance(val, dict):
        raise vol.Invalid("wache muss ein Objekt sein")
    return {
        "aktiv": bool(val.get("aktiv", True)),
        "kameras": _eids(val.get("kameras"), 40),
        "ausloeser": _eids(val.get("ausloeser"), 80),
        "aussen": _eids(val.get("aussen"), 80),
        "ignorieren": _eids(val.get("ignorieren"), 80),
        "zuordnung": {k: v for k, v in (val.get("zuordnung") or {}).items() if EID.match(str(k)) and EID.match(str(v))} if isinstance(val.get("zuordnung"), dict) else {},
        "push": bool(val.get("push", True)),
        "licht_an": bool(val.get("licht_an", False)),
        "sirene": _eids(val.get("sirene"), 10),
        "sirene_s": max(10, min(600, int(_f(val.get("sirene_s"), 60)))),
        "sperre_s": max(15, min(1800, int(_f(val.get("sperre_s"), 120)))),
        "verzoegerung_s": max(0, min(120, int(_f(val.get("verzoegerung_s"), 0)))),
        "tage": max(1, min(90, int(_f(val.get("tage"), 14)))),
        "protokoll_unscharf": bool(val.get("protokoll_unscharf", True)),
        "bilder_unscharf": bool(val.get("bilder_unscharf", False)),
        "klingel": _eids(val.get("klingel"), 5),
        "klingel_kamera": (_eids([val.get("klingel_kamera")], 1) or [""])[0],
        "klingel_push": bool(val.get("klingel_push", True)),
        "klingel_licht": _eids(val.get("klingel_licht"), 5),
        "ruhe_von": str(val.get("ruhe_von") or "") if re.match(r"^([01]?\d|2[0-3]):[0-5]\d$", str(val.get("ruhe_von") or "")) else "",
        "ruhe_bis": str(val.get("ruhe_bis") or "") if re.match(r"^([01]?\d|2[0-3]):[0-5]\d$", str(val.get("ruhe_bis") or "")) else "",
    }


class Wache:
    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.modus = "auto"
        self.ereignisse: list[dict[str, Any]] = []
        self._unsub: Any = None
        self._abo: tuple[str, ...] = ()
        self._zuletzt: dict[str, float] = {}
        self._sirene_bis: float | None = None
        self.alarm: dict[str, Any] | None = None
        self.klingel_zuletzt: dict[str, Any] | None = None

    # ------------------------------------------------------------ Speicher
    def laden(self, d: dict[str, Any] | None) -> None:
        d = d or {}
        self.modus = d.get("modus") if d.get("modus") in MODI else "auto"
        self.ereignisse = [e for e in (d.get("ereignisse") or []) if isinstance(e, dict)][-300:]

    def daten(self) -> dict[str, Any]:
        return {"modus": self.modus, "ereignisse": self.ereignisse[-300:]}

    @property
    def g(self) -> Any:
        """Geräte-Adapter (heute Home Assistant)."""
        z = getattr(self.c, "zentrale", None)
        if z is not None:
            return z.g
        from .adapter import HAAdapter

        return HAAdapter(self.c.hass, getattr(self.c, "dienst", None))

    def cfg(self) -> dict[str, Any]:
        try:
            return wache_pruefen(self.c._settings().get("wache") or {})
        except vol.Invalid:
            return wache_pruefen({})

    def ordner(self) -> Path:
        return Path(self.c.hass.config.path(ORDNER))

    # ------------------------------------------------------------ Geräte finden
    def kameras(self) -> list[str]:
        ids = self.cfg()["kameras"]
        return ids or sorted(s.entity_id for s in self.c.hass.states.async_all("camera"))

    def _registry(self) -> tuple[Any, Any]:
        from homeassistant.helpers import device_registry as dr
        from homeassistant.helpers import entity_registry as er

        return er.async_get(self.c.hass), dr.async_get(self.c.hass)

    def ausloeser(self) -> list[str]:
        """Konfiguriert – sonst: Bewegungsmelder an Kamera-Geräten + Tür/Fenster-Kontakte."""
        cfg = self.cfg()
        if cfg["ausloeser"]:
            return [e for e in cfg["ausloeser"] if e not in cfg["ignorieren"]]
        hass = self.c.hass
        ereg, _dreg = self._registry()
        kam_geraete = {ereg.async_get(k).device_id for k in self.kameras() if ereg.async_get(k) and ereg.async_get(k).device_id}
        out = []
        for st in hass.states.async_all("binary_sensor"):
            kl = st.attributes.get("device_class")
            e = ereg.async_get(st.entity_id)
            name = st.entity_id.lower()
            an_kamera = e is not None and e.device_id in kam_geraete
            personen = any(w in name for w in ("person", "people", "human", "vehicle", "animal", "motion", "bewegung"))
            if an_kamera and (kl in ("motion", "occupancy", "presence") or personen):
                out.append(st.entity_id)
            elif kl in ("door", "window", "garage_door", "opening") and not an_kamera:
                out.append(st.entity_id)
            elif kl in ("motion", "occupancy") and e is not None and e.entity_category is None:
                out.append(st.entity_id)
        return [x for x in sorted(set(out)) if x not in cfg["ignorieren"]]

    def _melder_am_geraet(self, kam: str) -> list[str]:
        """Melder (binary_sensor/event), die zum selben Gerät wie die Kamera gehören – als Vorschlag."""
        try:
            ereg, _ = self._registry()
            ke = ereg.async_get(kam)
            if ke is None or not ke.device_id:
                return []
            return sorted(e.entity_id for e in ereg.entities.values() if e.device_id == ke.device_id and e.entity_id.split(".")[0] in ("binary_sensor", "event"))
        except Exception:  # noqa: BLE001
            return []

    def ist_aussen(self, eid: str) -> bool:
        cfg = self.cfg()
        if cfg["aussen"]:
            return eid in cfg["aussen"]
        st = self.c.hass.states.get(eid)
        name = f"{eid} {(st.attributes.get('friendly_name') if st else '') or ''}".lower()
        if any(w in name for w in AUSSEN_WORTE):
            return True
        # Bewegungsmelder an einer Kamera gelten als außen (Kameras hängen meist draußen)
        ereg, _ = self._registry()
        e = ereg.async_get(eid)
        if e is None or not e.device_id:
            return False
        return any((ereg.async_get(k) and ereg.async_get(k).device_id == e.device_id) for k in self.kameras())

    def kamera_fuer(self, eid: str) -> str | None:
        """Passende Kamera zu einem Auslöser: Zuordnung → gleiches Gerät → gleicher Bereich → erste."""
        cfg = self.cfg()
        if eid in cfg["zuordnung"]:
            return cfg["zuordnung"][eid]
        kams = self.kameras()
        if not kams:
            return None
        ereg, dreg = self._registry()
        e = ereg.async_get(eid)
        if e is not None:
            for k in kams:
                ke = ereg.async_get(k)
                if ke and e.device_id and ke.device_id == e.device_id:
                    return k

            def bereich(x: Any) -> str | None:
                if x is None:
                    return None
                if x.area_id:
                    return x.area_id
                d = dreg.async_get(x.device_id) if x.device_id else None
                return d.area_id if d else None

            ba = bereich(e)
            if ba:
                for k in kams:
                    if bereich(ereg.async_get(k)) == ba:
                        return k
        return kams[0]

    # ------------------------------------------------------------ Modus
    def wirksam(self) -> str:
        """Tatsächlicher Schutz: aus / aussen / voll."""
        if not self.cfg()["aktiv"] or not self.c.modul("sicherheit"):
            return "aus"
        if self.modus != "auto":
            return self.modus
        haus = getattr(self.c, "zentrale", None)
        if haus is None:
            return "aus"
        if haus.zustand in ("abwesend", "urlaub"):
            return "voll"
        if haus.zustand == "schlaf":
            return "aussen"
        return "aus"

    def modus_setzen(self, modus: str) -> None:
        if modus not in MODI:
            raise ValueError("Modus unbekannt")
        self.modus = modus
        self.alarm = None if modus in ("aus",) else self.alarm
        self._ereignis({"art": "modus", "text": {"aus": "🔓 Überwachung aus", "aussen": "🌙 Nur außen scharf", "voll": "🔒 Voll scharf", "auto": "🤖 Überwachung automatisch (nach Anwesenheit)"}[modus]})
        self.c.save()

    # ------------------------------------------------------------ Abo der Auslöser
    def tick(self) -> None:
        if not self.c.modul("sicherheit"):
            self.stop()
            return
        ids = tuple(sorted(set(self.ausloeser()) | set(self.cfg()["klingel"])))
        if ids != self._abo:
            self.stop()
            if ids:
                self._unsub = self.g.beobachten(list(ids), self._geaendert)
            self._abo = ids
        if self._sirene_bis and time.time() >= self._sirene_bis:
            self._sirene_bis = None
            self.c.hass.async_create_task(self._sirene(False))

    def stop(self) -> None:
        if self._unsub:
            self._unsub()
            self._unsub = None
        self._abo = ()

    def _geaendert(self, gid: str, neu: Any, alt: Any) -> None:
        if neu is not None and gid in self.cfg()["klingel"]:
            dom = gid.split(".")[0]
            gedrueckt = (neu.wert == "on" and (alt is None or alt.wert != "on")) if dom in ("binary_sensor", "switch", "input_boolean") else (
                alt is not None and neu.wert != alt.wert and neu.wert not in ("unavailable", "unknown") and alt.wert not in ("unavailable",))
            if gedrueckt:
                self.c.hass.async_create_task(self.klingel(gid))
            return
        if neu is None:
            return
        if gid.startswith("event."):
            # Ereignis-Entitäten (z. B. „Person erkannt“ mancher Kameras): jede neue Meldung zählt
            if alt is None or neu.wert == alt.wert or neu.wert in ("unavailable", "unknown") or alt.wert == "unavailable":
                return
        elif neu.wert != "on" or (alt is not None and alt.wert == "on"):
            return
        self.c.hass.async_create_task(self.ausgeloest(gid))

    async def ausgeloest(self, eid: str) -> dict[str, Any] | None:
        cfg = self.cfg()
        wirk = self.wirksam()
        jetzt = time.time()
        aussen = self.ist_aussen(eid)
        scharf = wirk == "voll" or (wirk == "aussen" and aussen)
        if not scharf and not cfg["protokoll_unscharf"]:
            return None
        if jetzt - self._zuletzt.get(eid, 0) < (cfg["sperre_s"] if scharf else 300):
            return None
        self._zuletzt[eid] = jetzt
        st = self.c.hass.states.get(eid)
        name = (st.attributes.get("friendly_name") if st else None) or eid
        kl = st.attributes.get("device_class") if st else None
        kam = self.kamera_fuer(eid)
        art = "alarm" if scharf else "bewegung"
        was = {"door": "Tür geöffnet", "garage_door": "Tor geöffnet", "window": "Fenster geöffnet", "opening": "geöffnet"}.get(kl or "", "Person erkannt" if "person" in eid or "people" in eid else "Fahrzeug erkannt" if "vehicle" in eid or "car" in eid.split("_") else "Bewegung")
        e: dict[str, Any] = {"t": jetzt, "art": art, "e": eid, "text": f"{was}: {name}", "kamera": kam, "aussen": aussen, "modus": wirk}
        if kam and (scharf or cfg["bilder_unscharf"]):
            e["bild"] = await self._schnappschuss(kam, jetzt)
        self._ereignis(e)
        if scharf:
            self.alarm = e
            await self._alarm(e, cfg)
        self.c.save()
        return e

    async def klingel(self, gid: str) -> dict[str, Any]:
        """Es hat geklingelt: Foto, Push mit Bild (in der Ruhezeit leise), Eintrag in die Klingel-Liste."""
        cfg = self.cfg()
        jetzt = time.time()
        if jetzt - self._zuletzt.get("_klingel", 0) < 15:
            return {}
        self._zuletzt["_klingel"] = jetzt
        kam = cfg["klingel_kamera"] or self.kamera_fuer(gid)
        e: dict[str, Any] = {"t": jetzt, "art": "klingel", "e": gid, "text": "🔔 Es hat geklingelt", "kamera": kam}
        if kam:
            e["bild"] = await self._schnappschuss(kam, jetzt)
        self._ereignis(e)
        self.klingel_zuletzt = {"t": jetzt, "kamera": kam, "bild": e.get("bild")}
        from homeassistant.util import dt as dt_util

        n = dt_util.now()
        ruhe = False
        if cfg["ruhe_von"] and cfg["ruhe_bis"]:
            a = int(cfg["ruhe_von"][:2]) + int(cfg["ruhe_von"][3:]) / 60
            b = int(cfg["ruhe_bis"][:2]) + int(cfg["ruhe_bis"][3:]) / 60
            h = n.hour + n.minute / 60
            ruhe = (a <= h < b) if a < b else (h >= a or h < b)
        haus = getattr(self.c, "zentrale", None)
        if cfg["klingel_licht"] and haus is not None and haus._dunkel():
            await haus.schalten(cfg["klingel_licht"], True)
        if cfg["klingel_push"] and self.c.notifier:
            weg = haus is not None and haus.abwesend()
            self.c.notifier._send(
                "klingel_ruhe" if ruhe else "klingel", "🔔 Es klingelt an der Tür",
                ("Niemand zu Hause. " if weg else "") + ("Ruhezeit – leise Mitteilung. " if ruhe else "") + f"{n.strftime('%H:%M')} Uhr – tippen für die Kamera.",
                [], force=True, bild=f"/api/camera_proxy/{kam}" if kam else None,
            )
        self.c.save()
        return e

    async def _schnappschuss(self, kam: str, t: float) -> str | None:
        try:
            inhalt = await self.g.kamerabild(kam)
        except Exception as err:  # noqa: BLE001
            _LOGGER.info("Überwachung: kein Bild von %s (%s)", kam, err)
            return None
        name = f"{int(t)}_{kam.split('.', 1)[1][:40]}_{secrets.token_hex(4)}.jpg"
        ordner = self.ordner()

        def schreiben() -> None:
            ordner.mkdir(exist_ok=True)
            (ordner / name).write_bytes(inhalt)

        try:
            await self.c.hass.async_add_executor_job(schreiben)
        except OSError:
            _LOGGER.warning("Überwachung: Bild nicht speicherbar", exc_info=True)
            return None
        return name

    async def _alarm(self, e: dict[str, Any], cfg: dict[str, Any]) -> None:
        if cfg["verzoegerung_s"]:
            # Kurz warten: kommt in der Zeit jemand nach Hause (Handy), kein Alarm
            import asyncio

            await asyncio.sleep(cfg["verzoegerung_s"])
            haus = getattr(self.c, "zentrale", None)
            if haus is not None and any(p["zuhause"] for p in haus.personen()):
                e["art"] = "bewegung"
                e["text"] += " (Bewohner kam heim – kein Alarm)"
                self.alarm = None
                return
        if cfg["licht_an"] and getattr(self.c, "zentrale", None) is not None and self.c.zentrale._dunkel():
            await self.c.zentrale.schalten(self.c.zentrale.alle("light"), True)
        if cfg["sirene"]:
            await self._sirene(True)
            self._sirene_bis = time.time() + cfg["sirene_s"]
        if cfg["push"] and self.c.notifier:
            bild = f"/api/camera_proxy/{e['kamera']}" if e.get("kamera") else None
            self.c.notifier._send(
                "wache", f"🚨 {e['text']}",
                f"{'Außen' if e['aussen'] else 'Im Haus'} · Überwachung {'voll scharf' if e['modus'] == 'voll' else 'außen scharf'}. Tippen für die Kameras.",
                [{"action": "S21_WACHE|aus", "title": "Unscharf"}, {"action": "S21_WACHE|licht", "title": "Licht an"}, {"action": "S21_WACHE|ok", "title": "Alles gut"}],
                force=True, bild=bild,
            )

    async def _sirene(self, an: bool) -> None:
        for eid in self.cfg()["sirene"]:
            dom = eid.split(".")[0]
            try:
                await self.c.dienst(dom, "turn_on" if an else "turn_off", {"entity_id": eid}, blocking=False)
            except Exception:  # noqa: BLE001
                _LOGGER.debug("Sirene %s nicht schaltbar", eid, exc_info=True)

    async def push_aktion(self, was: str) -> None:
        if was == "aus":
            self.modus_setzen("aus")
            await self._sirene(False)
            self._sirene_bis = None
        elif was == "licht" and getattr(self.c, "zentrale", None) is not None:
            await self.c.zentrale.schalten(self.c.zentrale.alle("light"), True)
        elif was == "ok":
            self.alarm = None
            await self._sirene(False)
            self._sirene_bis = None
            self._ereignis({"art": "info", "text": "Alarm per Push bestätigt: alles gut"})

    async def quittieren(self) -> None:
        self.alarm = None
        await self._sirene(False)
        self._sirene_bis = None
        self._ereignis({"art": "info", "text": "Alarm quittiert"})
        self.c.save()

    # ------------------------------------------------------------ Ereignisse & Aufräumen
    def _ereignis(self, e: dict[str, Any]) -> None:
        e.setdefault("t", time.time())
        self.ereignisse = (self.ereignisse + [e])[-300:]

    async def aufraeumen(self) -> int:
        tage = self.cfg()["tage"]
        grenze = time.time() - tage * 86400
        alte = [e.get("bild") for e in self.ereignisse if e.get("t", 0) < grenze and e.get("bild")]
        self.ereignisse = [e for e in self.ereignisse if e.get("t", 0) >= grenze or e.get("art") == "modus" and e.get("t", 0) >= grenze - 86400 * 30]
        behalten = {e.get("bild") for e in self.ereignisse if e.get("bild")}
        ordner = self.ordner()

        def loeschen() -> int:
            n = 0
            if not ordner.exists():
                return 0
            for f in ordner.glob("*.jpg"):
                if f.name not in behalten:
                    f.unlink(missing_ok=True)
                    n += 1
            return n

        n = await self.c.hass.async_add_executor_job(loeschen)
        if alte or n:
            self.c.save()
        return n

    def anzeige(self) -> dict[str, Any]:
        hass = self.c.hass
        kams = []
        for k in self.kameras():
            st = hass.states.get(k)
            if st is None:
                continue
            kams.append({"id": k, "name": st.attributes.get("friendly_name") or k, "zustand": st.state, "melder_geraet": self._melder_am_geraet(k)})
        ausl = []
        for a in self.ausloeser():
            st = hass.states.get(a)
            ausl.append({"id": a, "name": (st.attributes.get("friendly_name") if st else None) or a, "zustand": st.state if st else "?",
                         "klasse": st.attributes.get("device_class") if st else None, "aussen": self.ist_aussen(a), "kamera": self.kamera_fuer(a)})
        return {"modus": self.modus, "wirksam": self.wirksam(), "kameras": kams, "ausloeser": ausl, "alarm": self.alarm, "klingel_zuletzt": self.klingel_zuletzt,
                "ereignisse": self.ereignisse[-80:][::-1], "cfg": self.cfg(), "an": self.c.modul("sicherheit")}


def view_registrieren(hass: Any) -> None:
    """Gespeicherte Alarm-Bilder nur mit Anmeldung (bzw. signiertem Pfad) ausliefern."""
    from aiohttp import web
    from homeassistant.components.http import HomeAssistantView

    class WacheBild(HomeAssistantView):
        url = "/api/s21_heizung/wache/{name}"
        name = "api:s21_heizung:wache"
        requires_auth = True

        async def get(self, request: web.Request, name: str) -> web.StreamResponse:
            if not re.match(r"^[0-9]+_[a-z0-9_]+_[0-9a-f]{8}\.jpg$", name):
                return web.Response(status=404)
            pfad = Path(hass.config.path(ORDNER)) / name
            if not await hass.async_add_executor_job(pfad.exists):
                return web.Response(status=404)
            return web.FileResponse(pfad, headers={"Cache-Control": "private, max-age=86400"})

    hass.http.register_view(WacheBild())
