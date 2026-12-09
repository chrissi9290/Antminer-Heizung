"""Bidirektionales Laden: das E-Auto als Hausspeicher (V2H) – und auf Wunsch als Einspeiser (V2G).

Die Hauszentrale gibt einer bidirektionalen Wallbox eine Leistung vor:  + W = Auto laden,  − W = Auto entlädt ins Haus.
Sie achtet dabei auf
- die Fahrreserve (Ladestand, unter den nie entladen wird),
- die Abfahrt (bis dahin ist das Auto wieder auf dem Ziel-Ladestand – notfalls mit Netzstrom),
- den Hausspeicher (wahlweise zuerst: das Auto springt erst ein, wenn der Hausspeicher nicht mehr reicht),
- den Energieplan (günstige Stunden zum Laden, teure Stunden fürs Entladen, V2G nur wenn eingeschaltet).

Anbindung (ohne fremde Integration):
- „Eigene Register“ (Modbus TCP) – für jede Box mit offener Modbus-Schnittstelle (Register laut Hersteller-Unterlagen)
- MQTT – für Boxen/Brücken, die Werte per MQTT liefern und eine Vorgabe annehmen (z. B. eigene OCPP-Brücke, Node-RED)
- HTTP/JSON – für Boxen mit lokaler REST-Schnittstelle

Viele Boxen (BMW Wallbox Professional, Wallbox Quasar 2, E3/DC EDISN, ambiCHARGE) lassen sich 2026 nur über die App
bzw. das Energiemanagement des Herstellers steuern. Dann bleibt die Box in ihrer eigenen Automatik und die Hauszentrale
liest nur mit (Steuern aus) – der Energieplan rechnet das Auto trotzdem ein.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta
from typing import Any

from .modbus import ModbusClient
from .speicher import GeraetFehler

BIDI_MODI = ("aus", "v2h", "pv", "schnell")
WIRKUNGSGRAD = 0.9  # je Richtung, für Zeit- und Kostenrechnung


def _f(v: Any, d: float = 0.0) -> float:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return d
    return x if x == x else d


# ====================================================================== Treiber
class Bidi:
    """Liest {"w": + laden / − entladen, "soc": Auto-Ladestand %, "auto": steckt} und setzt eine Leistung (W, + laden)."""

    lese_intervall = 5.0
    wiederholen_s = 30.0
    zeitlimit = 12.0

    def __init__(self, cfg: dict[str, Any], umgebung: Any) -> None:
        self.cfg = cfg
        self.u = umgebung
        self.host = str(cfg.get("host") or "").strip()
        self.reg: dict[str, Any] = cfg.get("register") if isinstance(cfg.get("register"), dict) else {}
        self.werte: dict[str, Any] = {}
        self.max_lade = _f(cfg.get("max_lade_w"), 7000)
        self.max_entlade = _f(cfg.get("max_entlade_w"), 7000)

    async def lesen(self) -> dict[str, Any]:
        raise NotImplementedError

    async def leistung(self, w: float) -> None:
        raise NotImplementedError

    async def schliessen(self) -> None:
        return None


def _steckt(v: Any, soll: Any = None) -> bool | None:
    if v is None:
        return None
    if soll not in (None, ""):
        werte = [x.strip() for x in str(soll).split(",") if x.strip()]
        return str(v).strip() in werte or (isinstance(v, (int, float)) and any(_f(x, -999) == v for x in werte))
    if isinstance(v, str):
        return v.strip().lower() in ("1", "true", "on", "an", "ja", "connected", "plugged", "b", "c", "d")
    return bool(v)


class BidiRegister(Bidi):
    """Modbus TCP mit frei einstellbaren Registern.

    register = {"leistung": {adr, typ, art, skal, laden_positiv}, "soc": {adr, typ, art, skal},
                "steckt": {adr, typ, art, werte: "1,2"}, "soll": {adr, typ, skal, laden_positiv},
                "start": [[adr, typ, wert], …]  (vor jeder Vorgabe, z. B. Freigabe/Lebenszeichen),
                "stopp": [[adr, typ, wert], …]  (bei 0 W)}"""

    def __init__(self, cfg: dict[str, Any], umgebung: Any) -> None:
        super().__init__(cfg, umgebung)
        self.unit = int(_f(cfg.get("unit"), 1))
        self.mb = ModbusClient(self.host, int(_f(cfg.get("port"), 502)))

    async def _lies(self, d: dict[str, Any] | None) -> float | None:
        if not d or d.get("adr") in (None, ""):
            return None
        v = await self.mb.wert(self.unit, int(d["adr"]), str(d.get("typ") or "u16"), str(d.get("art") or "holding"))
        return None if v is None else v * _f(d.get("skal"), 1.0)

    async def lesen(self) -> dict[str, Any]:
        lp = self.reg.get("leistung") or {}
        w = await self._lies(lp)
        if w is not None and not lp.get("laden_positiv", True):
            w = -w
        soc = await self._lies(self.reg.get("soc"))
        st = self.reg.get("steckt") or {}
        steckt = _steckt(await self._lies(st), st.get("werte")) if st.get("adr") not in (None, "") else (soc is not None)
        return {"w": w, "soc": soc, "auto": steckt}

    async def _folge(self, schritte: Any) -> None:
        for s in schritte or []:
            typ = str(s[1] or "u16")
            await self.mb.schreiben(self.unit, int(s[0]), float(s[2]), typ, mehrfach=typ not in ("u16", "i16"))

    async def leistung(self, w: float) -> None:
        sd = self.reg.get("soll") or {}
        if sd.get("adr") in (None, ""):
            raise GeraetFehler("Register für die Leistungs-Vorgabe fehlt")
        if abs(w) < 1 and self.reg.get("stopp"):
            await self._folge(self.reg.get("stopp"))
            return
        await self._folge(self.reg.get("start"))
        wert = w if sd.get("laden_positiv", True) else -w
        skal = _f(sd.get("skal"), 1.0) or 1.0
        typ = str(sd.get("typ") or "i32")
        await self.mb.schreiben(self.unit, int(sd["adr"]), round(wert / skal), typ, mehrfach=typ not in ("u16", "i16"))

    async def schliessen(self) -> None:
        await self.mb.schliessen()


class BidiMqtt(Bidi):
    """MQTT: register = {"t_leistung", "t_soc", "t_steckt", "t_soll", "laden_positiv": bool, "json_feld": optional}."""

    lese_intervall = 3.0

    def __init__(self, cfg: dict[str, Any], umgebung: Any) -> None:
        super().__init__(cfg, umgebung)
        self._abos: list[Any] = []
        self._roh: dict[str, Any] = {}
        self._at = 0.0

    def _wert(self, text: str) -> Any:
        feld = str(self.reg.get("json_feld") or "").strip()
        try:
            v = json.loads(text)
        except ValueError:
            return text.strip()
        if feld and isinstance(v, dict):
            return v.get(feld)
        return v

    async def _abonnieren(self) -> None:
        if self._abos:
            return
        import time

        for key in ("t_leistung", "t_soc", "t_steckt"):
            thema = str(self.reg.get(key) or "").strip()
            if not thema:
                continue

            def cb(text: str, k: str = key) -> None:
                self._roh[k] = self._wert(text)
                self._at = time.monotonic()

            self._abos.append(await self.u.mqtt_abo(thema, cb))

    async def lesen(self) -> dict[str, Any]:
        import time

        await self._abonnieren()
        if not self._roh:
            raise GeraetFehler("Noch keine MQTT-Nachricht von der Wallbox empfangen – Themen richtig?")
        if time.monotonic() - self._at > 120:
            raise GeraetFehler("Seit 2 Minuten keine MQTT-Werte mehr")
        w = self._roh.get("t_leistung")
        w = _f(w) if w is not None else None
        if w is not None and not self.reg.get("laden_positiv", True):
            w = -w
        soc = self._roh.get("t_soc")
        soc = _f(soc) if soc not in (None, "") else None
        st = _steckt(self._roh.get("t_steckt"), self.reg.get("steckt_werte"))
        return {"w": w, "soc": soc, "auto": st if st is not None else soc is not None}

    async def leistung(self, w: float) -> None:
        thema = str(self.reg.get("t_soll") or "").strip()
        if not thema:
            raise GeraetFehler("MQTT-Thema für die Vorgabe fehlt")
        wert = w if self.reg.get("laden_positiv", True) else -w
        await self.u.mqtt_senden(thema, str(round(wert)))

    async def schliessen(self) -> None:
        for a in self._abos:
            try:
                a()
            except Exception:  # noqa: BLE001
                pass
        self._abos = []


def _pfad(d: Any, pfad: str) -> Any:
    for teil in [p for p in str(pfad or "").split(".") if p]:
        if isinstance(d, list):
            try:
                d = d[int(teil)]
            except (ValueError, IndexError):
                return None
        elif isinstance(d, dict):
            d = d.get(teil)
        else:
            return None
    return d


class BidiHttp(Bidi):
    """Lokale REST-Schnittstelle: register = {"url_lesen", "p_leistung", "p_soc", "p_steckt", "url_soll" (mit {w}), "methode", "laden_positiv"}."""

    async def lesen(self) -> dict[str, Any]:
        url = str(self.reg.get("url_lesen") or "").strip()
        if not url.startswith(("http://", "https://")):
            raise GeraetFehler("Adresse zum Lesen fehlt (http://…)")
        async with self.u.http().get(url, timeout=8) as r:
            if r.status != 200:
                raise GeraetFehler(f"Wallbox antwortet mit HTTP {r.status}")
            d = json.loads(await r.text())
        w = _pfad(d, self.reg.get("p_leistung"))
        w = _f(w) if w is not None else None
        if w is not None and not self.reg.get("laden_positiv", True):
            w = -w
        soc = _pfad(d, self.reg.get("p_soc"))
        soc = _f(soc) if soc is not None else None
        st = _steckt(_pfad(d, self.reg.get("p_steckt")), self.reg.get("steckt_werte")) if self.reg.get("p_steckt") else None
        return {"w": w, "soc": soc, "auto": st if st is not None else soc is not None}

    async def leistung(self, w: float) -> None:
        url = str(self.reg.get("url_soll") or "").strip()
        if not url.startswith(("http://", "https://")):
            raise GeraetFehler("Adresse für die Vorgabe fehlt (http://…{w}…)")
        wert = round(w if self.reg.get("laden_positiv", True) else -w)
        url = url.replace("{w}", str(wert))
        methode = str(self.reg.get("methode") or "GET").upper()
        async with self.u.http().request(methode, url, timeout=8) as r:
            if r.status >= 400:
                raise GeraetFehler(f"Vorgabe abgelehnt (HTTP {r.status})")


BIDI_TREIBER: dict[str, type[Bidi]] = {"bidi_register": BidiRegister, "bidi_mqtt": BidiMqtt, "bidi_http": BidiHttp}


# ====================================================================== Abfahrt
def abfahrt_und_ziel(jetzt: datetime, cfg: dict[str, Any]) -> tuple[datetime | None, float]:
    """Nächste Abfahrt und Ziel-Ladestand – aus dem Wochenplan (je Tag eigene Zeit/Ziel) oder aus Abfahrt + Wochentagen."""
    plan = cfg.get("wochenplan") if isinstance(cfg.get("wochenplan"), dict) else {}
    if plan:
        for i in range(8):
            tag = jetzt + timedelta(days=i)
            d = plan.get(str(tag.isoweekday())) or {}
            ab = str(d.get("ab") or "").strip()
            if not ab:
                continue
            try:
                h, m = (int(x) for x in ab.split(":")[:2])
            except ValueError:
                continue
            t = tag.replace(hour=h, minute=m, second=0, microsecond=0)
            if t > jetzt:
                return t, _f(d.get("ziel"), _f(cfg.get("ziel_soc"), 80))
        return None, _f(cfg.get("ziel_soc"), 80)
    return naechste_abfahrt(jetzt, cfg), _f(cfg.get("ziel_soc"), 80)


def naechste_abfahrt(jetzt: datetime, cfg: dict[str, Any]) -> datetime | None:
    """Nächster Abfahrtszeitpunkt aus „HH:MM“ und den Wochentagen („1234567“, 1 = Montag)."""
    t = str(cfg.get("abfahrt") or "").strip()
    if not t:
        return None
    try:
        h, m = (int(x) for x in t.split(":")[:2])
    except ValueError:
        return None
    tage = str(cfg.get("abfahrt_tage") or "1234567")
    for i in range(8):
        d = (jetzt + timedelta(days=i)).replace(hour=h, minute=m, second=0, microsecond=0)
        if d > jetzt and str(d.isoweekday()) in tage:
            return d
    return None


def lade_stunden(soc: float, ziel: float, cfg: dict[str, Any]) -> float:
    """Wie lange das Auto mit voller Leistung von soc auf ziel braucht (h)."""
    kap = max(1.0, _f(cfg.get("kap_kwh"), 60))
    kw = max(0.5, _f(cfg.get("max_lade_w"), 7000) / 1000)
    return max(0.0, (ziel - soc) / 100 * kap) / (kw * WIRKUNGSGRAD)


def entlade_grenze(soc_ziel: float, min_soc: float, abfahrt: datetime | None, jetzt: datetime, cfg: dict[str, Any]) -> float:
    """Tiefster erlaubter Ladestand jetzt: Fahrreserve – und so viel, dass das Auto bis zur Abfahrt (1 h Puffer) wieder voll wird."""
    grenze = min_soc
    if abfahrt is not None:
        h = (abfahrt - jetzt).total_seconds() / 3600 - 1.0
        kap = max(1.0, _f(cfg.get("kap_kwh"), 60))
        nachladbar = max(0.0, h) * max(0.5, _f(cfg.get("max_lade_w"), 7000) / 1000) * WIRKUNGSGRAD / kap * 100
        grenze = max(grenze, soc_ziel - nachladbar)
    return min(100.0, grenze)


# ====================================================================== Regelung (ohne Geräte – testbar)
class BidiRegler:
    """Entscheidet die Leistung der Box (+ laden / − entladen).

    Eingaben je Runde: Modus, Plan-Aktion (normal | laden | halten | einspeisen), Netz (+ Bezug), Ist-Leistung der Box,
    Auto-Ladestand, Hausspeicher (Ladestand, Mindest-Ladestand), Zeit.
    """

    def __init__(self) -> None:
        self.soll = 0.0
        self.grund = ""
        self._lade_an = False
        self._ueber_at: float | None = None
        self._unter_at: float | None = None
        self._haus_fuellen = False

    def schritt(self, modus: str, plan: str, netz_w: float | None, ist_w: float, soc: float | None, steckt: bool,
                cfg: dict[str, Any], jetzt: datetime, mono: float, haus_soc: float | None = None, haus_min: float = 10.0) -> float:
        ml, me = _f(cfg.get("max_lade_w"), 7000), _f(cfg.get("max_entlade_w"), 7000)
        min_lade, min_ent = _f(cfg.get("min_lade_w"), 1400), _f(cfg.get("min_entlade_w"), 300)
        ziel, reserve = _f(cfg.get("ziel_soc"), 80), _f(cfg.get("min_soc"), 40)
        if not steckt or modus == "aus":
            self._lade_an, self._ueber_at, self._unter_at = False, None, None
            return self._raus(0.0, "kein Auto" if not steckt else "aus")
        extern = bool(cfg.get("extern_laden"))  # lädt unterwegs/auf Arbeit kostenlos → zu Hause nie aus dem Netz laden
        abfahrt, ziel = (None, ziel) if extern else abfahrt_und_ziel(jetzt, cfg)
        ziel = max(reserve, ziel)
        if extern and plan in ("laden", "halten"):
            plan = "normal"
        # 1. Abfahrt sichern – geht vor allem
        if soc is not None and abfahrt is not None and soc < ziel - 0.5:
            rest_h = (abfahrt - jetzt).total_seconds() / 3600
            if lade_stunden(soc, ziel, cfg) >= rest_h - 0.5:
                return self._raus(ml, f"Abfahrt {abfahrt:%H:%M} – lädt auf {ziel:.0f} %")
        if soc is not None and soc < reserve - 0.5 and modus != "pv" and not extern:
            return self._raus(ml, f"unter Fahrreserve {reserve:.0f} % – lädt")
        if modus == "schnell":
            return self._raus(ml if soc is None or soc < 99.5 else 0.0, "Schnellladen")
        if plan == "laden" and (soc is None or soc < ziel - 0.5):
            return self._raus(ml, "Energieplan: günstiger Strom")
        grenze = entlade_grenze(ziel, reserve, abfahrt, jetzt, cfg)
        darf_entladen = modus == "v2h" and soc is not None and soc > grenze + 0.5 and plan != "halten"
        # 2. V2G – nur wenn ausdrücklich erlaubt
        if plan == "einspeisen" and cfg.get("v2g") and darf_entladen and soc > max(grenze, _f(cfg.get("v2g_min_soc"), 60)) + 0.5:
            return self._raus(-me, "V2G: Strom teuer – speist ein")
        if netz_w is None:
            return self._raus(0.0, "kein Netz-Zähler")
        ausgabe = -ist_w  # was das Auto gerade abgibt
        # 3. Hausspeicher aus dem Auto füllen (z. B. auf Arbeit kostenlos geladen)
        bis = _f(cfg.get("haus_laden_bis"), 95)
        if haus_soc is None or not cfg.get("haus_laden") or not darf_entladen:
            self._haus_fuellen = False
        elif haus_soc >= bis:
            self._haus_fuellen = False
        elif haus_soc < bis - 3:
            self._haus_fuellen = True
        if self._haus_fuellen:
            ziel_w = min(me, _f(cfg.get("haus_laden_w"), 3500))
            if netz_w < -150:  # Hausspeicher nimmt nicht alles – nichts aus dem Auto ins Netz schieben
                soll = max(0.0, ausgabe + netz_w + 50)
            else:
                soll = min(ziel_w, max(ausgabe, min_ent) + 150)
            if soll < min_ent:
                return self._raus(0.0, "Hausspeicher nimmt gerade nichts auf")
            return self._raus(-round(soll / 10) * 10, f"füllt den Hausspeicher ({haus_soc:.0f} % → {bis:.0f} %)")
        # 4. aufs Netz regeln (Ziel: kaum Bezug, kaum Einspeisung)
        d = netz_w - _f(cfg.get("ziel_netz_w"), 20)
        vorrang = bool(cfg.get("haus_vorrang", True)) and haus_soc is not None and not extern
        if vorrang and abs(d) < 150:
            d = 0.0  # Totband: erst der Hausspeicher, dann das Auto
        soll_aus = ausgabe + d
        if vorrang and haus_soc is not None:
            if soll_aus > 0 and haus_soc > haus_min + 3:
                soll_aus = min(soll_aus, max(0.0, ausgabe - 200))  # Hausspeicher hat noch – Auto langsam zurücknehmen
            if soll_aus < 0 and haus_soc < 97 and plan != "laden":
                soll_aus = max(soll_aus, min(0.0, ausgabe + 200))  # Überschuss zuerst in den Hausspeicher
        if soll_aus > 0:
            self._lade_an = False
            if not darf_entladen:
                why = "nur PV-Laden" if modus == "pv" else "Energieplan: Auto aufheben" if plan == "halten" else \
                    f"Grenze {grenze:.0f} % erreicht" if soc is not None else "Ladestand des Autos unbekannt – entlädt nicht"
                return self._raus(0.0, why)
            soll_aus = min(me, soll_aus)
            if soll_aus < min_ent:
                return self._raus(0.0, "Bedarf zu klein")
            return self._raus(-round(soll_aus / 10) * 10, f"V2H: deckt das Haus (bis {grenze:.0f} %)")
        # laden aus Überschuss, mit Anlauf-/Abschalt-Verzögerung
        lade = min(ml, -soll_aus)
        if soc is not None and soc >= 99.5:
            return self._raus(0.0, "Auto voll")
        if lade >= min_lade:
            self._unter_at = None
            self._ueber_at = mono if self._ueber_at is None else self._ueber_at
            if not self._lade_an and mono - self._ueber_at >= 60:
                self._lade_an = True
        else:
            self._ueber_at = None
            self._unter_at = mono if self._unter_at is None else self._unter_at
            if self._lade_an and mono - self._unter_at >= 180:
                self._lade_an = False
        if not self._lade_an:
            return self._raus(0.0, "wartet auf Überschuss" if lade > 200 else "kein Überschuss")
        return self._raus(round(max(min_lade, lade) / 10) * 10, "lädt mit PV-Überschuss")

    def _raus(self, w: float, grund: str) -> float:
        self.soll, self.grund = float(w), grund
        return float(w)


# ====================================================================== Planung (für den Energieplan)
def auto_planen(stunden: list[dict[str, Any]], jetzt: datetime, soc: float | None, cfg: dict[str, Any]) -> list[dict[str, Any]]:
    """Je Stunde: normal | laden | halten | einspeisen – mit Grund.

    - laden: die günstigsten Stunden vor der Abfahrt, die für den Ziel-Ladestand nötig sind (PV-Überschuss zählt zuerst)
    - halten: Netzstrom gerade billig, später deutlich teurer → Autoakku für die teuren Stunden aufheben
    - einspeisen: nur mit V2G erlaubt und Preis ≥ Schwelle
    """
    if not stunden:
        return []
    ziel = _f(cfg.get("ziel_soc"), 80)
    kap = max(1.0, _f(cfg.get("kap_kwh"), 60))
    kw = max(0.5, _f(cfg.get("max_lade_w"), 7000) / 1000)
    out = [{"t": s.get("t"), "aktion": "normal", "grund": ""} for s in stunden]
    extern = bool(cfg.get("extern_laden"))
    abfahrt, ziel = (None, ziel) if extern else abfahrt_und_ziel(jetzt, cfg)

    def zeit(s: dict[str, Any]) -> datetime | None:
        try:
            return datetime.fromisoformat(str(s.get("t")))
        except ValueError:
            return None

    vor = [i for i, s in enumerate(stunden) if abfahrt is None or ((zeit(s) or abfahrt) < abfahrt)]
    if soc is not None and abfahrt is not None and soc < ziel:
        bedarf = (ziel - soc) / 100 * kap / WIRKUNGSGRAD
        for i in vor:  # PV-Überschuss zuerst (kostenlos)
            s = stunden[i]
            bedarf -= min(kw, max(0.0, s.get("pv", 0.0) - s.get("haus", 0.0))) * s.get("dauer", 1.0)
        for i in sorted(vor, key=lambda i: stunden[i].get("preis", 0.3)):
            if bedarf <= 0.05:
                break
            if stunden[i].get("pv", 0.0) - stunden[i].get("haus", 0.0) > kw * 0.8:
                continue
            out[i] = {"t": stunden[i].get("t"), "aktion": "laden", "grund": f"günstig ({stunden[i].get('preis', 0) * 100:.0f} ct) – für die Abfahrt {abfahrt:%H:%M}"}
            bedarf -= kw * stunden[i].get("dauer", 1.0)
    preise = [s.get("preis", 0.3) for s in stunden]
    lo, hi = min(preise), max(preise)
    spanne = hi - lo
    for i, s in enumerate(stunden):
        if out[i]["aktion"] != "normal":
            continue
        p = s.get("preis", 0.3)
        if cfg.get("v2g") and p * 100 >= _f(cfg.get("v2g_ab_ct"), 35):
            out[i] = {"t": s.get("t"), "aktion": "einspeisen", "grund": f"V2G: {p * 100:.0f} ct ≥ {_f(cfg.get('v2g_ab_ct'), 35):.0f} ct"}
            continue
        if extern:
            continue  # Autostrom kostet nichts – nie aufheben, immer nutzen
        spaeter = max(preise[i:]) if i < len(preise) else p
        # aufheben lohnt, wenn später so viel teurer, dass Verluste (2 × Wirkungsgrad) und Verschleiß bezahlt sind
        if spanne > 0.06 and p <= lo + spanne * 0.3 and spaeter * WIRKUNGSGRAD * WIRKUNGSGRAD - p > _f(cfg.get("verschleiss_ct"), 3) / 100:
            out[i] = {"t": s.get("t"), "aktion": "halten", "grund": f"Netz jetzt billig ({p * 100:.0f} ct), später {spaeter * 100:.0f} ct – Auto aufheben"}
    return out


def v2g_hinweis() -> str:
    return ("Einspeisen aus dem Auto (V2G) braucht ein intelligentes Messsystem (Smart Meter), die Anmeldung beim Netzbetreiber "
            "und eine dafür zugelassene Box (VDE-AR-N 4105:2026-03). Seit 2026 fallen für zurückgespeisten Strom keine doppelten "
            "Netzentgelte mehr an (BNetzA-Festlegung MiSpeL) – der Ladestrom wird weiter normal bezahlt. Hersteller-Garantie des "
            "Autos (Zyklen/Energiemenge) vorher prüfen.")
