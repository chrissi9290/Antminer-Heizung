"""Eigenes Datenarchiv: wichtige Verläufe als CSV-Dateien – unabhängig von der Langzeit-Statistik von Home Assistant.

Je Monat eine Datei config/s21_heizung_archiv/JJJJ-MM.csv (Semikolon, Dezimalkomma – öffnet direkt in Excel/LibreOffice).
Gespeichert werden Mittelwerte je Intervall (Standard 15 min). Kommen neue Werte hinzu, beginnt eine neue Datei
(JJJJ-MM_2.csv), damit die Spalten immer zur Kopfzeile passen.
"""

from __future__ import annotations

import io
import logging
import re
import time
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

import voluptuous as vol

_LOGGER = logging.getLogger(__name__)
ORDNER = "s21_heizung_archiv"
NAME = re.compile(r"^\d{4}-\d{2}(_\d+)?\.csv$")
EID = re.compile(r"^[a-z_]+\.[a-z0-9_]+$")


def archiv_pruefen(val: Any) -> dict[str, Any]:
    if not isinstance(val, dict):
        raise vol.Invalid("archiv muss ein Objekt sein")

    def zahl(k: str, d: int, lo: int, hi: int) -> int:
        try:
            return max(lo, min(hi, int(float(val.get(k, d)))))
        except (TypeError, ValueError):
            return d

    return {
        "aktiv": bool(val.get("aktiv", True)),
        "intervall_min": zahl("intervall_min", 15, 5, 60),
        "jahre": zahl("jahre", 5, 1, 30),
        "rollen": bool(val.get("rollen", True)),
        "raeume": bool(val.get("raeume", True)),
        "extra": [e for e in (str(x).strip().lower() for x in (val.get("extra") or [])) if EID.match(e)][:60],
    }


def zahl_de(v: float) -> str:
    s = f"{v:.3f}".rstrip("0").rstrip(".")
    return s.replace(".", ",")


class Archiv:
    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self._summen: dict[str, list[float]] = {}
        self._fenster: int | None = None
        self._spalten: dict[str, list[str]] = {}  # Datei -> Spalten
        self.letzte_zeile: str | None = None
        self.fehler = ""

    def cfg(self) -> dict[str, Any]:
        try:
            return archiv_pruefen(self.c._settings().get("archiv") or {})
        except vol.Invalid:
            return archiv_pruefen({})

    def ordner(self) -> Path:
        return Path(self.c.hass.config.path(ORDNER))

    # ------------------------------------------------------------ Werte einsammeln
    def werte(self) -> dict[str, float]:
        cfg = self.cfg()
        out: dict[str, float] = {}
        c = self.c
        if cfg["rollen"]:
            ents = c._entities() if callable(getattr(c, "_entities", None)) else {}
            for rolle, eid in sorted(ents.items()):
                if not eid or not isinstance(eid, str) or eid.split(".")[0] not in ("sensor", "number", "input_number", "climate", "binary_sensor", "switch"):
                    continue
                v = self._num(eid)
                if v is not None:
                    out[rolle] = v
            for name, fn in (("_akku_w", getattr(c, "akku_w", None)), ("_akku_soc", getattr(c, "soc", None)), ("_puffer_pct", getattr(c, "puffer_pct", None)), ("_aussen", getattr(c, "aussen", None))):
                try:
                    v = fn() if callable(fn) else None
                except Exception:  # noqa: BLE001
                    v = None
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    out[name] = float(v)
        if cfg["raeume"] and getattr(c, "raeume", None) is not None:
            try:
                for r in c.raeume.cfg()["liste"]:
                    v = c.raeume.lern_ist(r) if hasattr(c.raeume, "lern_ist") else c.raeume.ist(r)
                    if v is not None:
                        out[f"raum_{r['id']}"] = float(v)
            except Exception:  # noqa: BLE001
                pass
        for e in cfg["extra"]:
            v = self._num(e)
            if v is not None:
                out[e] = v
        return out

    def _num(self, eid: str) -> float | None:
        st = self.c.hass.states.get(eid)
        if st is None:
            return None
        if eid.startswith("climate."):
            v = st.attributes.get("current_temperature")
        elif st.state in ("on", "off"):
            return 1.0 if st.state == "on" else 0.0
        else:
            v = st.state
        try:
            f = float(v)
        except (TypeError, ValueError):
            return None
        return f if f == f else None

    # ------------------------------------------------------------ Takt (alle ~15 s)
    def tick(self, jetzt: datetime | None = None) -> None:
        cfg = self.cfg()
        if not cfg["aktiv"]:
            return
        jetzt = jetzt or datetime.now().astimezone()
        iv = cfg["intervall_min"] * 60
        fenster = int(jetzt.timestamp()) // iv * iv
        if self._fenster is None:
            self._fenster = fenster
        if fenster != self._fenster and self._summen:
            zeile = {k: s / n for k, (s, n) in ((k, v) for k, v in self._summen.items()) if n}
            start = datetime.fromtimestamp(self._fenster).astimezone()
            self._summen = {}
            self._fenster = fenster
            self.c.hass.async_add_executor_job(self._schreiben, start, zeile)
        self._fenster = fenster
        for k, v in self.werte().items():
            s = self._summen.setdefault(k, [0.0, 0])
            s[0] += v
            s[1] += 1

    def _datei(self, start: datetime, spalten: list[str]) -> tuple[Path, list[str], bool]:
        """Passende Monatsdatei – neue Datei, wenn Spalten hinzukommen."""
        o = self.ordner()
        basis = start.strftime("%Y-%m")
        n = 1
        while True:
            p = o / (f"{basis}.csv" if n == 1 else f"{basis}_{n}.csv")
            if not p.exists():
                return p, spalten, True
            alt = self._spalten.get(p.name)
            if alt is None:
                with p.open(encoding="utf-8") as f:
                    alt = f.readline().strip().split(";")[1:]
                self._spalten[p.name] = alt
            if set(spalten) <= set(alt):
                return p, alt, False
            n += 1
            if n > 50:
                return p, alt, False

    def _schreiben(self, start: datetime, zeile: dict[str, float]) -> None:
        try:
            self.ordner().mkdir(parents=True, exist_ok=True)
            pfad, spalten, neu = self._datei(start, sorted(zeile))
            with pfad.open("a", encoding="utf-8", newline="") as f:
                if neu:
                    f.write("zeit;" + ";".join(spalten) + "\n")
                    self._spalten[pfad.name] = spalten
                f.write(start.strftime("%Y-%m-%d %H:%M") + ";" + ";".join(zahl_de(zeile[k]) if k in zeile else "" for k in spalten) + "\n")
            self.letzte_zeile = start.strftime("%d.%m. %H:%M")
            self.fehler = ""
        except OSError as err:
            self.fehler = f"Archiv nicht schreibbar: {err}"
            _LOGGER.warning("Hauszentrale: %s", self.fehler)

    # ------------------------------------------------------------ Aufräumen & Anzeige
    def aufraeumen(self) -> int:
        jahre = self.cfg()["jahre"]
        grenze = datetime.now().year * 12 + datetime.now().month - jahre * 12
        n = 0
        o = self.ordner()
        if not o.exists():
            return 0
        for p in o.iterdir():
            m = re.match(r"^(\d{4})-(\d{2})", p.name)
            if m and NAME.match(p.name) and int(m.group(1)) * 12 + int(m.group(2)) < grenze:
                p.unlink(missing_ok=True)
                n += 1
        return n

    def dateien(self) -> list[dict[str, Any]]:
        o = self.ordner()
        if not o.exists():
            return []
        out = []
        for p in sorted(o.iterdir(), reverse=True):
            if NAME.match(p.name):
                st = p.stat()
                out.append({"name": p.name, "groesse": st.st_size, "geaendert": st.st_mtime})
        return out

    def zip_bauen(self) -> bytes:
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
            for d in self.dateien():
                z.write(self.ordner() / d["name"], d["name"])
        return buf.getvalue()

    async def anzeige(self) -> dict[str, Any]:
        dat = await self.c.hass.async_add_executor_job(self.dateien)
        werte = self.werte()
        return {"cfg": self.cfg(), "dateien": dat[:120], "groesse": sum(d["groesse"] for d in dat), "reihen": sorted(werte), "anzahl": len(werte),
                "letzte": self.letzte_zeile, "fehler": self.fehler, "ordner": f"config/{ORDNER}"}


def view_registrieren(hass: Any, holen: Callable[[], Any]) -> None:
    """Archiv-Dateien nur angemeldet (bzw. mit signiertem Pfad) herunterladen."""
    from aiohttp import web
    from homeassistant.components.http import HomeAssistantView

    class ArchivDatei(HomeAssistantView):
        url = "/api/s21_heizung/archiv/{name}"
        name = "api:s21_heizung:archiv"
        requires_auth = True

        async def get(self, request: web.Request, name: str) -> web.StreamResponse:
            if name == "archiv.zip":
                a = holen()
                if a is None:
                    return web.Response(status=404)
                daten = await hass.async_add_executor_job(a.zip_bauen)
                return web.Response(body=daten, content_type="application/zip", headers={"Content-Disposition": f'attachment; filename="hauszentrale-archiv-{time.strftime("%Y-%m-%d")}.zip"'})
            if not NAME.match(name):
                return web.Response(status=404)
            pfad = Path(hass.config.path(ORDNER)) / name
            if not await hass.async_add_executor_job(pfad.exists):
                return web.Response(status=404)
            return web.FileResponse(pfad, headers={"Content-Disposition": f'attachment; filename="{name}"', "Cache-Control": "no-store"})

    hass.http.register_view(ArchivDatei())
