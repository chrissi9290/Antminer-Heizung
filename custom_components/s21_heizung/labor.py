"""Miner-Labor: Wächter, Profile, Hashboard-Prüfung, Erfolge und Rekorde."""

from __future__ import annotations

import asyncio
import logging
import time
from typing import Any

from homeassistant.util import dt as dt_util

from .ertrag import hashrate_hs

_LOGGER = logging.getLogger(__name__)

PROFILE = ["Eco", "Normal", "Turbo", "Auto"]

# (id, Titel, Kennzahl, Schwelle, Einheit)
ERFOLGE = [
    ("sats_10k", "Erste 10.000 Sats", "sats", 10_000, "sats"),
    ("sats_100k", "100.000 Sats erheizt", "sats", 100_000, "sats"),
    ("sats_1m", "1 Million Sats erheizt", "sats", 1_000_000, "sats"),
    ("sats_10m", "10 Millionen Sats", "sats", 10_000_000, "sats"),
    ("kwh_100", "100 kWh Wärme", "waerme_kwh", 100, "kWh"),
    ("kwh_1000", "1.000 kWh Wärme", "waerme_kwh", 1_000, "kWh"),
    ("kwh_5000", "5.000 kWh Wärme", "waerme_kwh", 5_000, "kWh"),
    ("kwh_10000", "10.000 kWh Wärme", "waerme_kwh", 10_000, "kWh"),
    ("h_24", "Ein ganzer Tag Mining", "stunden", 24, "h"),
    ("h_100", "100 Betriebsstunden", "stunden", 100, "h"),
    ("h_1000", "1.000 Betriebsstunden", "stunden", 1_000, "h"),
    ("h_5000", "5.000 Betriebsstunden", "stunden", 5_000, "h"),
    ("oel_7", "7 Tage ohne Brenner", "oelfrei_tage", 7, "Tage"),
    ("oel_30", "30 Tage ohne Brenner", "oelfrei_tage", 30, "Tage"),
    ("oel_100", "100 Tage ohne Brenner", "oelfrei_tage", 100, "Tage"),
    ("tag_1", "Bester Tag über 1 €", "bester_tag_eur", 1, "€"),
    ("tag_3", "Bester Tag über 3 €", "bester_tag_eur", 3, "€"),
    ("eur_10", "10 € Bitcoin-Ertrag", "ertrag_eur", 10, "€"),
    ("eur_100", "100 € Bitcoin-Ertrag", "ertrag_eur", 100, "€"),
    ("eur_500", "500 € Bitcoin-Ertrag", "ertrag_eur", 500, "€"),
]
REKORDE = [
    ("max_hashrate", "Höchste Hashrate", "TH/s", 1),
    ("max_leistung", "Höchste Leistung", "W", 0),
    ("max_puffer", "Wärmster Puffer oben", "°C", 1),
    ("bester_tag_eur", "Bester Tag (Ertrag)", "€", 2),
    ("bester_tag_kwh", "Meiste Wärme an einem Tag", "kWh", 1),
    ("laengste_laufzeit_h", "Längste Laufzeit am Stück", "h", 1),
]


def profil_watt(profil: str, minw: float, maxw: float, eco_w: float, sweet_w: float) -> tuple[float, float]:
    """Höchstleistung je Miner und Leistung im Handbetrieb für ein Profil (je Miner)."""
    eco = eco_w or sweet_w or (minw + (maxw - minw) * 0.5)
    eco = max(minw, min(maxw, eco))
    if profil == "Eco":
        return eco, eco
    if profil == "Turbo":
        return maxw, maxw
    return maxw, 0.0  # Normal: Handbetrieb nimmt die eingestellte Handleistung


def auto_profil(oben: float | None, vor_unter: float, pv: float | None, kuehler: bool, stunde: int) -> str:
    """Auto: Turbo bei kaltem Puffer und viel Sonne, Eco nachts und im Kühlerbetrieb, sonst Normal."""
    if kuehler or stunde >= 22 or stunde < 6:
        return "Eco"
    if oben is not None and oben < vor_unter and pv is not None and pv >= 1500:
        return "Turbo"
    return "Normal"


def board_pruefen(hashes: list[float | None]) -> tuple[int | None, float | None]:
    """Schwächstes Board und seine Abweichung zum Schnitt der anderen (in %)."""
    werte = [(i, h) for i, h in enumerate(hashes) if h is not None]
    if len(werte) < 2:
        return None, None
    i, h = min(werte, key=lambda x: x[1])
    andere = [x for j, x in werte if j != i]
    schnitt = sum(andere) / len(andere)
    if schnitt <= 1:
        return None, None
    return i, (h - schnitt) / schnitt * 100


MONAT_KEYS = ("sats", "ertrag_eur", "gewinn_eur", "stunden", "strom_kwh", "waerme_kwh", "pv_kwh", "netz_kwh")


class Labor:
    """Läuft im Regeltakt mit. Speichert Zähler, Rekorde und freigeschaltete Erfolge."""

    def __init__(self, ctrl: Any, daten: dict[str, Any] | None = None) -> None:
        self.c = ctrl
        d = daten or {}
        self.zaehler: dict[str, float] = {k: float(v) for k, v in (d.get("zaehler") or {}).items()}
        self.rekorde: dict[str, dict[str, Any]] = dict(d.get("rekorde") or {})
        self.erfolge: dict[str, str] = dict(d.get("erfolge") or {})
        self.tag: dict[str, Any] = dict(d.get("tag") or {})
        self.log: list[dict[str, Any]] = [x for x in d.get("log") or [] if isinstance(x, dict)][-800:]
        self.monate: dict[str, dict[str, float]] = {k: {a: float(b) for a, b in v.items()} for k, v in (d.get("monate") or {}).items() if isinstance(v, dict)}
        self.wache: dict[str, Any] = {"zustand": "ok", "neustarts": list(d.get("neustarts") or [])}
        self._last = time.monotonic()
        self._lauf_seit: float | None = None
        self._bad_since: dict[str, float] = {}
        self._wache_stufe: dict[str, int] = {}
        self._board_since: float | None = None
        self._board_push = -1e9
        self.board: dict[str, Any] = {}
        self.geaendert = False

    def daten(self) -> dict[str, Any]:
        return {"zaehler": self.zaehler, "rekorde": self.rekorde, "erfolge": self.erfolge, "tag": self.tag, "log": self.log[-800:], "monate": self.monate, "neustarts": self.wache["neustarts"][-20:]}

    # ---------------------------------------------------------------- Takt
    async def tick(self) -> None:
        now = time.monotonic()
        dt = min(120.0, max(0.0, now - self._last))
        self._last = now
        self._zaehlen(dt)
        self._rekorde()
        self._erfolge()
        self._boards(now)
        await self._waechter(now)

    def _cfg(self, key: str, default: float = 0.0) -> float:
        try:
            return float(self.c.cfg(key) if self.c.cfg(key) is not None else default)
        except (TypeError, ValueError):
            return default

    # ---------------------------------------------------------------- Zähler
    def _zaehlen(self, dt: float) -> None:
        c = self.c
        heute = dt_util.now().date().isoformat()
        if self.tag.get("datum") != heute:
            self._tag_abschliessen()
            self.tag = {"datum": heute, "eur": 0.0, "kwh": 0.0, "oel": False}
        if dt <= 0:
            return
        h = dt / 3600
        e = c.ertrag or {}
        p = c.total_power()
        if e.get("sats_h"):
            self._add("sats", e["sats_h"] * h)
            self.tag["sats"] = self.tag.get("sats", 0.0) + e["sats_h"] * h
        if e.get("ertrag"):
            self._add("ertrag_eur", e["ertrag"] * h)
            self.tag["eur"] = self.tag.get("eur", 0.0) + e["ertrag"] * h
        if e.get("gewinn") is not None:
            self._add("gewinn_eur", e["gewinn"] * h)
        if p > 200:
            self._add("stunden", h)
            self._add("strom_kwh", p / 1000 * h)
            self.tag["strom"] = self.tag.get("strom", 0.0) + p / 1000 * h
            netz_w = float(e.get("netzanteil_w") or 0)
            pv_w = float(e.get("pv_anteil_w") if e.get("pv_anteil_w") is not None else max(0.0, p - netz_w))
            self._add("pv_kwh", pv_w / 1000 * h)
            self.tag["pv"] = self.tag.get("pv", 0.0) + pv_w / 1000 * h
            self._add("netz_kwh", netz_w / 1000 * h)
            # Stromkosten des Tages: Netzanteil × Netzpreis + Sonnenanteil × entgangene Einspeisevergütung
            try:
                preis = c.aktueller_preis()
            except Exception:  # noqa: BLE001
                preis = 0.0
            einsp = self._cfg("einspeiseverguetung", 0.08)
            self.tag["netz_eur"] = self.tag.get("netz_eur", 0.0) + netz_w / 1000 * h * preis
            self.tag["pv_eur"] = self.tag.get("pv_eur", 0.0) + pv_w / 1000 * h * einsp
            if getattr(c, "ueberschuss", lambda: False)():
                self._add("ueb_stunden", h)
            if not c.kuehler():
                kwh = p * self._cfg("wasseranteil", 90) / 100 / 1000 * h
                self._add("waerme_kwh", kwh)
                self.tag["kwh"] = self.tag.get("kwh", 0.0) + kwh
        if c.cfg("oel_aktiv") and self._oel_an():
            self.tag["oel"] = True

    def _oel_an(self) -> bool:
        c = self.c
        if c.s("oel_brenner") == "on":
            return True
        ow = c.f("oel_leistung")
        grenze = (self._cfg("oel_watt_an", 180) + self._cfg("oel_watt_aus", 10)) / 2
        return ow is not None and ow > grenze

    def _add(self, key: str, v: float) -> None:
        self.zaehler[key] = self.zaehler.get(key, 0.0) + v
        if key in MONAT_KEYS:
            m = self.monate.setdefault(dt_util.now().strftime("%Y-%m"), {})
            m[key] = m.get(key, 0.0) + v
            if len(self.monate) > 24:
                for alt in sorted(self.monate)[:-24]:
                    self.monate.pop(alt, None)
        self.geaendert = True

    def _tag_abschliessen(self) -> None:
        if not self.tag.get("datum"):
            return
        d = self.tag["datum"]
        wann = f"{d[8:10]}.{d[5:7]}.{d[0:4]}" if len(d) == 10 else d
        self._rekord("bester_tag_eur", self.tag.get("eur", 0.0), wann)
        self._rekord("bester_tag_kwh", self.tag.get("kwh", 0.0), wann)
        if self.c.cfg("oel_aktiv"):
            if self.tag.get("oel"):
                self.zaehler["oelfrei_tage"] = 0.0
            else:
                self._add("oelfrei_tage", 1)
                m = self.monate.setdefault(d[:7], {})
                m["oelfrei"] = m.get("oelfrei", 0.0) + 1
        self.zaehler["bester_tag_eur"] = float((self.rekorde.get("bester_tag_eur") or {}).get("wert", 0.0))
        self.log = [x for x in self.log if x.get("d") != d]
        self.log.append(self._log_eintrag(self.tag))
        self.log = self.log[-800:]

    def _log_eintrag(self, t: dict[str, Any]) -> dict[str, Any]:
        sats = float(t.get("sats", 0.0))
        eur = float(t.get("eur", 0.0))
        return {
            "d": t.get("datum"),
            "sats": round(sats),
            "eur": round(eur, 4),
            "kurs": round(eur / (sats / 1e8)) if sats > 0 else None,
            "kwh": round(float(t.get("strom", 0.0)), 2),
            "pv": round(float(t.get("pv", 0.0)), 2),
            "netz_eur": round(float(t.get("netz_eur", 0.0)), 3),
            "pv_eur": round(float(t.get("pv_eur", 0.0)), 3),
        }

    def tage_log(self) -> list[dict[str, Any]]:
        """Alle Tage inkl. heute (für Steuer-Liste und Pool-Vergleich)."""
        heute = self._log_eintrag(self.tag) if self.tag.get("datum") else None
        return [x for x in self.log if not heute or x.get("d") != heute["d"]] + ([heute] if heute else [])

    # ---------------------------------------------------------------- Rekorde
    def _rekord(self, key: str, wert: float | None, wann: str | None = None) -> bool:
        if wert is None:
            return False
        alt = self.rekorde.get(key)
        if alt is None or wert > float(alt.get("wert", 0)) + 1e-9:
            self.rekorde[key] = {"wert": round(wert, 3), "wann": wann or dt_util.now().strftime("%d.%m.%Y %H:%M")}
            self.geaendert = True
            return True
        return False

    def _rekorde(self) -> None:
        c = self.c
        laeuft = c.total_power() > 200
        if laeuft:
            hs = sum(hashrate_hs(c.f(m["hashrate"]), c.attr(m["hashrate"], "unit_of_measurement")) for m in c.miners()) / 1e12
            if hs > 0:
                self._rekord("max_hashrate", hs)
            self._rekord("max_leistung", c.total_power())
            self._lauf_seit = self._lauf_seit or time.monotonic()
            self._rekord("laengste_laufzeit_h", (time.monotonic() - self._lauf_seit) / 3600)
        else:
            self._lauf_seit = None
        self._rekord("max_puffer", c.f("puffer_oben"))

    # ---------------------------------------------------------------- Erfolge
    def _erfolge(self) -> None:
        werte = dict(self.zaehler)
        werte["bester_tag_eur"] = max(float((self.rekorde.get("bester_tag_eur") or {}).get("wert", 0)), self.tag.get("eur", 0.0))
        for eid, titel, kz, schwelle, einheit in ERFOLGE:
            if eid in self.erfolge:
                continue
            if werte.get(kz, 0) >= schwelle:
                self.erfolge[eid] = dt_util.now().strftime("%d.%m.%Y")
                self.geaendert = True
                if self.c.cfg("push_erfolge") and self.c.notifier:
                    self.c.notifier._send(f"erfolg_{eid}", "🏆 Neuer Erfolg", f"{titel} – freigeschaltet!", [], force=True)

    def erfolge_liste(self) -> list[dict[str, Any]]:
        werte = dict(self.zaehler)
        werte["bester_tag_eur"] = max(float((self.rekorde.get("bester_tag_eur") or {}).get("wert", 0)), self.tag.get("eur", 0.0))
        return [
            {"id": eid, "titel": t, "einheit": u, "ziel": s, "stand": round(werte.get(kz, 0.0), 2), "am": self.erfolge.get(eid)}
            for eid, t, kz, s, u in ERFOLGE
        ]

    # ---------------------------------------------------------------- Hashboards
    def _boards(self, now: float) -> None:
        c = self.c
        hashes = [c.f(f"board{n}_hash") for n in (1, 2, 3)]
        i, abw = board_pruefen(hashes) if c.total_power() > 500 else (None, None)
        self.board = {"schwach": i + 1 if i is not None and abw is not None and abw < -15 else None, "abweichung": round(abw, 1) if abw is not None else None}
        if self.board["schwach"]:
            self._board_since = self._board_since or now
            if now - self._board_since > 600 and now - self._board_push > 6 * 3600 and c.cfg("push_board") and c.notifier:
                self._board_push = now
                c.notifier._send("board", "⚠️ Hashboard schwächelt", f"Board {self.board['schwach']} liegt {abs(abw):.0f} % unter den anderen.", [], force=True)
        else:
            self._board_since = None

    # ---------------------------------------------------------------- Wächter
    def _ips(self) -> list[str]:
        raw = str(self.c.cfg("miner_ips") or "")
        return [x.strip() for x in raw.replace(";", ",").split(",")]

    async def _waechter(self, now: float) -> None:
        c = self.c
        if not c.cfg("wache_aktiv") or c.phase != "laeuft" or c.test_laeuft():
            self._bad_since.clear()
            self.wache["zustand"] = "aus" if not c.cfg("wache_aktiv") else "ok"
            return
        frist = max(3.0, self._cfg("wache_min", 10)) * 60
        ips = self._ips()
        schlecht = []
        for n, m in enumerate(c.miners()):
            p = c.miner_power(m)
            ths = hashrate_hs(c.f(m["hashrate"]), c.attr(m["hashrate"], "unit_of_measurement")) / 1e12
            nr = m["nr"]
            if c.s(m["switch"]) == "on" and p > 300 and ths < 1:
                self._bad_since.setdefault(nr, now)
                if now - self._bad_since[nr] >= frist:
                    schlecht.append(nr)
                    await self._eingreifen(m, nr, ips[n] if n < len(ips) else "")
                    self._bad_since[nr] = now  # nächste Stufe erst nach erneuter Frist
            else:
                if nr in self._wache_stufe and self._wache_stufe[nr]:
                    _LOGGER.info("Energiezentrale: Miner %s liefert wieder Hashrate", nr)
                self._bad_since.pop(nr, None)
                self._wache_stufe[nr] = 0
        self.wache["zustand"] = "eingriff" if schlecht else ("beobachtet" if self._bad_since else "ok")

    async def _eingreifen(self, m: dict[str, str], nr: str, ip: str) -> None:
        c = self.c
        stufe = self._wache_stufe.get(nr, 0)
        heute = [t for t in self.wache["neustarts"] if time.time() - t["ts"] < 86400]
        text = f"Miner {nr} zieht Strom, liefert aber keine Hashrate."
        if not c.cfg("wache_neustart") or len(heute) >= 3:
            if stufe == 0 and c.notifier:
                grund = "" if c.cfg("wache_neustart") else " Automatischer Neustart ist aus."
                if len(heute) >= 3:
                    grund = " Schon 3 Neustarts in 24 h – bitte selbst nachsehen."
                c.notifier._send(f"wache_{nr}", "⚠️ Miner hängt", text + grund, [{"action": "S21_MINER_STOP", "title": "Miner stoppen"}], force=True)
            self._wache_stufe[nr] = stufe + 1
            return
        if stufe == 0:
            art = "Neustart über den Schalter"
            await c.switch(m["switch"], False)
            await asyncio.sleep(20)
            await c.switch(m["switch"], True)
        elif (bc := c.hass.data.get("s21_heizung", {}).get("braiins", {}).get(nr)):
            try:
                if stufe == 1:
                    art = "Direktverbindung: Mining-Software neu gestartet"
                    await bc["client"].neustart()
                else:
                    art = "Direktverbindung: Miner neu gebootet"
                    await bc["client"].reboot()
            except Exception as err:  # noqa: BLE001
                art = f"Neustart über Direktverbindung fehlgeschlagen ({err})"
        else:
            if ip:
                art = "Neustart per IP (miner.reboot)"
                try:
                    await c.hass.services.async_call("miner", "reboot", {"ip": ip}, blocking=True)
                except Exception as err:  # noqa: BLE001
                    art = f"Neustart per IP fehlgeschlagen ({err})"
            else:
                art = "Erneuter Neustart über den Schalter (keine IP eingetragen)"
                await c.switch(m["switch"], False)
                await asyncio.sleep(20)
                await c.switch(m["switch"], True)
        self._wache_stufe[nr] = stufe + 1
        self.wache["neustarts"].append({"ts": time.time(), "miner": nr, "art": art, "wann": dt_util.now().strftime("%d.%m. %H:%M")})
        self.geaendert = True
        c.status = f"Wächter: Miner {nr} – {art} ({dt_util.now().strftime('%H:%M')})"
        if c.notifier:
            c.notifier._send(f"wache_{nr}", "🔄 Miner neu gestartet", f"{text} {art}.", [], force=True)

    def status(self) -> dict[str, Any]:
        return {
            "zaehler": {k: round(v, 3) for k, v in self.zaehler.items()},
            "rekorde": self.rekorde,
            "erfolge": self.erfolge_liste(),
            "monate": {k: {a: round(b, 3) for a, b in v.items()} for k, v in sorted(self.monate.items())[-13:]},
            "heute": {"eur": round(self.tag.get("eur", 0.0), 3), "kwh": round(self.tag.get("kwh", 0.0), 2), "strom_kwh": round(self.tag.get("strom", 0.0), 2), "pv_kwh": round(self.tag.get("pv", 0.0), 2)},
            "wache": {"zustand": self.wache["zustand"], "neustarts": self.wache["neustarts"][-5:]},
            "board": self.board,
        }
