"""Negative Strompreise, Abwärme-Klappe, Aufstellraum-Wächter, Sommer/Winter automatisch, Abzeichen & Ziele."""

from __future__ import annotations

import logging
import time
from datetime import date, datetime, timedelta
from typing import Any

_LOGGER = logging.getLogger(__name__)


def _f(v: Any, d: float) -> float:
    try:
        x = float(v)
        return d if x != x else x
    except (TypeError, ValueError):
        return d


# (Schlüssel, Symbol, Name, Zähler, Stufen, Einheit)
ABZEICHEN = [
    ("sonne", "☀️", "Sonnenminer", "pv_kwh", (100, 1000, 10000), "kWh Sonnenstrom gemined"),
    ("sats", "⚡", "Sats-Sammler", "sats", (100_000, 1_000_000, 10_000_000), "sats erarbeitet"),
    ("oelfrei", "🛢️", "Ölfrei", "oelfrei_tage", (7, 30, 100), "Tage ohne Ölbrenner"),
    ("waerme", "🔥", "Wärmelieferant", "waerme_kwh", (500, 5000, 20000), "kWh Wärme aus dem Miner"),
    ("abregel", "✂️", "Abregelung gerettet", "abregel_kwh", (10, 100, 1000), "kWh sonst abgeregelter Strom"),
    ("negativ", "💸", "Negativpreis-Profi", "neg_kwh", (1, 50, 500), "kWh bei negativem Strompreis"),
    ("lauf", "⏱️", "Dauerläufer", "stunden", (100, 1000, 8760), "Stunden Mining"),
]
STUFEN = ("Bronze", "Silber", "Gold")


class Extras2:
    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.neg = False
        self._neg_push = ""
        self.klappe: dict[str, Any] = {}
        self._klappe_t = -1e9
        self.raum: dict[str, Any] = {}
        self._frost_push = ""
        self.saison = ""  # winter / sommer
        self.tage: dict[str, list[float]] = {}  # Datum → [Summe, Anzahl] Außentemperatur
        self._saison_tag = ""
        self.zaehler: dict[str, float] = {}  # abregel_kwh, neg_kwh
        self.erreicht: dict[str, int] = {}  # Abzeichen → Stufe (1..3)
        self._mono: float | None = None
        self._last = -1e9

    def laden(self, d: dict[str, Any] | None) -> None:
        d = d or {}
        self.saison = str(d.get("saison") or "")
        self.tage = {k: v for k, v in (d.get("tage") or {}).items() if isinstance(v, list) and len(v) == 2}
        self.zaehler = {k: float(v) for k, v in (d.get("zaehler") or {}).items()}
        self.erreicht = {k: int(v) for k, v in (d.get("erreicht") or {}).items()}

    def daten(self) -> dict[str, Any]:
        return {"saison": self.saison, "tage": dict(sorted(self.tage.items())[-14:]), "zaehler": self.zaehler, "erreicht": self.erreicht}

    def _push(self, kind: str, titel: str, text: str) -> None:
        n = getattr(self.c, "notifier", None)
        if n:
            n._send(kind, titel, text, [], force=True)

    # ============================================================ 1 Negative Strompreise
    def neg_aktiv(self) -> bool:
        c = self.c
        if not _f(c.cfg("neg_aktiv"), 1) or not c.dyn_tarif():
            return False
        try:
            return c.aktueller_preis() * 100 <= _f(c.cfg("neg_schwelle_ct"), 0)
        except Exception:  # noqa: BLE001
            return False

    async def _abregeln(self, eid: str, an: bool) -> None:
        """Negativer Preis: Einspeisung abregeln. number.* → 0 bzw. alter Wert, switch.* → an/aus, button.* → drücken."""
        dom = eid.split(".", 1)[0]
        try:
            if dom in ("number", "input_number"):
                if an:
                    st = self.c.hass.states.get(eid)
                    self._abregeln_alt = st.state if st else None
                    await self.c.dienst(dom, "set_value", {"entity_id": eid, "value": 0})
                elif getattr(self, "_abregeln_alt", None) not in (None, "unknown", "unavailable"):
                    await self.c.dienst(dom, "set_value", {"entity_id": eid, "value": float(self._abregeln_alt)})
            elif dom in ("switch", "input_boolean"):
                await self.c.dienst(dom, "turn_on" if an else "turn_off", {"entity_id": eid})
            elif dom == "button" and an:
                await self.c.dienst("button", "press", {"entity_id": eid})
        except Exception:  # noqa: BLE001
            _LOGGER.warning("Negativpreis: Abregeln über %s fehlgeschlagen", eid, exc_info=True)

    def neg_bonus(self) -> float:
        """Zusätzlicher „Überschuss“ in W bei negativem Preis: Miner und Energiemanager fahren hoch."""
        return 50_000.0 if self.neg else 0.0

    def _neg_tick(self) -> None:
        war = self.neg
        self.neg = self.neg_aktiv()
        if self.neg != war:
            # optional: Einspeisung abregeln (z. B. Wechselrichter-Einspeisegrenze 0 W / Schalter „Einspeisung aus“)
            eid = str(self.c.cfg("neg_abregeln") or "").strip()
            if eid:
                self.c.hass.async_create_task(self._abregeln(eid, self.neg))
        heute = date.today().isoformat() + str(datetime.now().hour // 6)
        if self.neg and not war and self._neg_push != heute and _f(self.c.cfg("neg_push"), 1):
            self._neg_push = heute
            p = self.c.aktueller_preis() * 100
            self._push("negativ", "💸 Negativer Strompreis", f"Gerade {p:.1f} ct/kWh – du bekommst Geld fürs Verbrauchen. Miner, Heizstab, Speicher und Wallbox fahren hoch.".replace(".", ",", 1))

    # ============================================================ 2 Abwärme-Klappe (Luftkühlung)
    async def _klappe_tick(self) -> None:
        c = self.c
        if not _f(c.cfg("klappe_aktiv"), 0) or not c.ent("abluft_klappe"):
            self.klappe = {}
            return
        raum = c.f("abluft_raum") if c.ent("abluft_raum") else None
        aussen = c.aussen()
        soll = _f(c.cfg("klappe_raum_soll"), 21)
        amax = _f(c.cfg("klappe_aussen_max"), 16)
        ist_haus = c.s("abluft_klappe") == "on"
        laeuft = c.total_power() > 200
        neu = ist_haus
        grund = ""
        if not laeuft:
            grund = "Miner aus"
        elif aussen is not None and aussen > amax + 1:
            neu, grund = False, f"draußen {aussen:.0f} °C – Sommer, Abwärme nach draußen"
        elif raum is not None and raum > soll + 0.5:
            neu, grund = False, f"Raum {raum:.1f} °C warm genug"
        elif raum is not None and raum < soll - 0.5 and (aussen is None or aussen < amax):
            neu, grund = True, f"Raum {raum:.1f} °C – Abwärme heizt mit"
        elif raum is None and aussen is not None and aussen < amax - 1:
            neu, grund = True, f"draußen {aussen:.0f} °C – Abwärme ins Haus"
        else:
            grund = "hält Stellung"
        if neu != ist_haus and time.monotonic() - self._klappe_t >= _f(c.cfg("klappe_min_min"), 10) * 60:
            self._klappe_t = time.monotonic()
            await c.call(c.ent("abluft_klappe").split(".")[0], "turn_on" if neu else "turn_off", c.ent("abluft_klappe"))
            ist_haus = neu
        self.klappe = {"haus": ist_haus, "grund": grund, "raum": raum, "aussen": aussen}

    # ============================================================ 3 Aufstellraum
    def raum_cap(self, cap: float, minw: float) -> float | None:
        c = self.c
        if not c.ent("aufstell_temp") or not _f(c.cfg("aufstell_aktiv"), 1):
            return None
        t = c.f("aufstell_temp")
        if t is None:
            return None
        ab, bis = _f(c.cfg("aufstell_ab"), 32), _f(c.cfg("aufstell_bis"), 40)
        if t >= bis + 3:
            return 0.0
        if t <= ab:
            return None
        from .ersatz import drossel

        return drossel(cap, minw, t, ab, bis)

    def _raum_tick(self) -> None:
        c = self.c
        if not c.ent("aufstell_temp"):
            self.raum = {}
            return
        t = c.f("aufstell_temp")
        frost = _f(c.cfg("aufstell_frost"), 3)
        ab, bis = _f(c.cfg("aufstell_ab"), 32), _f(c.cfg("aufstell_bis"), 40)
        st = "ok"
        if t is not None and t >= bis + 3:
            st = "zu_heiss"
        elif t is not None and t > ab:
            st = "drosselt"
        elif t is not None and t <= frost:
            st = "frost"
            heute = date.today().isoformat()
            if self._frost_push != heute:
                self._frost_push = heute
                self._push("aufstell", "🥶 Aufstellraum fast Frost", f"Beim Miner nur noch {t:.1f} °C – bei Wasserkühlung droht Frost. Miner laufen lassen oder Frostschutz prüfen.")
        self.raum = {"temp": t, "status": st, "ab": ab, "bis": bis}

    # ============================================================ 4 Sommer/Winter automatisch
    def _saison_tick(self) -> None:
        c = self.c
        a = c.aussen()
        heute = date.today().isoformat()
        if a is not None:
            s = self.tage.setdefault(heute, [0.0, 0])
            s[0] += a
            s[1] += 1
        if not _f(c.cfg("saison_auto"), 0) or datetime.now().hour < 10 or self._saison_tag == heute:
            return
        self._saison_tag = heute
        gestern = [(date.today() - timedelta(days=i)).isoformat() for i in (1, 2, 3)]
        werte = [self.tage[d][0] / self.tage[d][1] for d in gestern if d in self.tage and self.tage[d][1] >= 20]
        try:
            heute_prog = c._tag_aussen(date.today())
        except Exception:  # noqa: BLE001
            heute_prog = None
        if heute_prog is not None:
            werte.append(heute_prog)
        if len(werte) < 3:
            return
        mittel = sum(werte) / len(werte)
        grenze = _f(c.cfg("heizgrenze"), 15)
        if not self.saison:
            self.saison = "sommer" if mittel > grenze else "winter"
        if self.saison == "winter" and mittel > grenze + 1:
            self._umschalten("sommer", mittel)
        elif self.saison == "sommer" and mittel < grenze - 1:
            self._umschalten("winter", mittel)

    def _umschalten(self, neu: str, mittel: float) -> None:
        c = self.c
        self.saison = neu
        ziel = str(c.cfg("saison_sommer") or "kuehler")
        from .const import ANWENDUNG_ENTITY_ID, BETRIEBSART_ENTITY_ID

        if neu == "sommer":
            if ziel == "ueberschuss":
                eid, opt, txt = ANWENDUNG_ENTITY_ID, "Überschuss-Mining", "Überschuss-Mining"
            else:
                eid, opt, txt = BETRIEBSART_ENTITY_ID, "Kühler", "Kühlerbetrieb"
        else:
            if ziel == "ueberschuss":
                eid, opt, txt = ANWENDUNG_ENTITY_ID, "Heizung", "Heizbetrieb"
            else:
                eid, opt, txt = BETRIEBSART_ENTITY_ID, "Puffer", "Heizbetrieb (Puffer)"
        c.hass.async_create_task(c.dienst("select", "select_option", {"entity_id": eid, "option": opt}, blocking=False))
        c.save()
        self._push("saison", "☀️ Sommerbetrieb" if neu == "sommer" else "❄️ Heizsaison", f"Ø Außentemperatur {mittel:.1f} °C – umgeschaltet auf {txt}.".replace(".", ",", 1))

    # ============================================================ 8 Abzeichen & Ziele
    def _wert(self, key: str) -> float:
        if key in ("abregel_kwh", "neg_kwh"):
            return self.zaehler.get(key, 0.0)
        try:
            return float((self.c.labor.zaehler or {}).get(key, 0.0))
        except Exception:  # noqa: BLE001
            return 0.0

    def _zaehlen(self) -> None:
        mono = time.monotonic()
        dt_h = (mono - self._mono) / 3600 if self._mono is not None else 0.0
        self._mono = mono
        if not 0 < dt_h < 0.1:
            return
        c = self.c
        if getattr(c, "abregel", False):
            self.zaehler["abregel_kwh"] = self.zaehler.get("abregel_kwh", 0.0) + min(getattr(c, "_probe", 0.0), c.total_power()) / 1000 * dt_h
        if self.neg:
            self.zaehler["neg_kwh"] = self.zaehler.get("neg_kwh", 0.0) + c.total_power() / 1000 * dt_h

    def _abzeichen_tick(self) -> None:
        if not _f(self.c.cfg("abzeichen_aktiv"), 1):
            return
        for key, sym, name, z, stufen, einheit in ABZEICHEN:
            w = self._wert(z)
            stufe = sum(1 for s in stufen if w >= s)
            if stufe > self.erreicht.get(key, 0):
                alt = self.erreicht.get(key, 0)
                self.erreicht[key] = stufe
                self.c.save()
                if alt or stufe:  # beim ersten Laden nicht für alte Stände nachfeiern
                    if self.erreicht.get("_init"):
                        self._push("abzeichen", f"🏅 {sym} {name} – {STUFEN[stufe - 1]}", f"{stufen[stufe - 1]:,.0f} {einheit}! ".replace(",", ".") + ("Nächstes Ziel: " + f"{stufen[stufe]:,.0f}".replace(",", ".") + f" {einheit}." if stufe < 3 else "Höchste Stufe erreicht 🎉"))
        self.erreicht["_init"] = 1

    def woche(self) -> dict[str, Any]:
        """Wochenziel: sats seit Montag."""
        ziel = _f(self.c.cfg("ziel_sats_woche"), 0)
        mo = date.today() - timedelta(days=date.today().weekday())
        sats = 0.0
        try:
            for x in self.c.labor.tage_log():
                if x.get("d") and x["d"] >= mo.isoformat():
                    sats += float(x.get("sats") or 0)
        except Exception:  # noqa: BLE001
            pass
        return {"ziel": ziel, "sats": round(sats), "pct": round(min(100.0, sats / ziel * 100), 0) if ziel else None, "ab": mo.isoformat()}

    def abzeichen(self) -> list[dict[str, Any]]:
        out = []
        for key, sym, name, z, stufen, einheit in ABZEICHEN:
            w = self._wert(z)
            st = self.erreicht.get(key, 0)
            nxt = stufen[st] if st < 3 else None
            vor = stufen[st - 1] if st else 0
            out.append({"key": key, "symbol": sym, "name": name, "stufe": st, "stufe_name": STUFEN[st - 1] if st else "", "wert": round(w, 1), "naechste": nxt, "einheit": einheit,
                        "pct": round(min(100.0, (w - vor) / (nxt - vor) * 100), 0) if nxt else 100})
        return out

    # ============================================================ Takt
    async def tick(self) -> None:
        for f in (self._neg_tick, self._raum_tick, self._zaehlen):
            try:
                f()
            except Exception:  # noqa: BLE001
                pass
        if time.monotonic() - self._last >= 60:
            self._last = time.monotonic()
            for f in (self._saison_tick, self._abzeichen_tick):
                try:
                    f()
                except Exception:  # noqa: BLE001
                    pass
            try:
                await self._klappe_tick()
            except Exception:  # noqa: BLE001
                pass

    def anzeige(self) -> dict[str, Any]:
        return {
            "neg": self.neg, "klappe": self.klappe, "raum": self.raum, "saison": self.saison,
            "saison_auto": bool(_f(self.c.cfg("saison_auto"), 0)),
            "abzeichen": self.abzeichen() if _f(self.c.cfg("abzeichen_aktiv"), 1) else [], "woche": self.woche(),
        }
