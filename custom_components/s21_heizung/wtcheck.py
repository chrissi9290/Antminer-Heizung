"""Wärmetauscher-Check: Wie gut gibt der Wärmetauscher die Miner-Wärme an den Puffer ab – und wird er schlechter?

Fühler (Gegenstrom-Plattentauscher):
  Miner-Seite:  Vorlauf (heiß, vom Miner)  = Rolle „Miner Vorlauf“,  Rücklauf (zurück zum Miner) = „Miner Rücklauf“
  Puffer-Seite: Vorlauf (in den Puffer)    = „Wärmetauscher → Puffer“ (sonst der wärmere „Wasser Miner 1/2“),
                Rücklauf (aus dem Puffer)  = „Puffer → Wärmetauscher“ (sonst der kältere „Wasser Miner 1/2“)

Gerechnet wird:
- Abstand warm  = Miner-Vorlauf − Puffer-Vorlauf, Abstand kalt = Miner-Rücklauf − Puffer-Rücklauf
- mittlere logarithmische Temperaturdifferenz (LMTD)
- Wärmeleistung Q: Durchfluss × Wärmekapazität × Spreizung (Miner-Seite), sonst Miner-Strom × Wasseranteil
- Übertragungsfähigkeit UA = Q / LMTD (W/K) – sinkt, wenn der Tauscher verkalkt/verschmutzt oder Luft im Kreis ist

Gesammelt nur im ruhigen Betrieb (Miner > 10 min an, Leistung stabil). Je Tag der Median. Neuzustand = Median der
ersten 7 Tage (oder per Knopf „jetzt als Neuzustand“). Hinweis, wenn bei üblicher Leistung der Temperaturabstand um
mehr als die eingestellte Grenze (Standard 3 K) größer geworden ist.
"""

from __future__ import annotations

import math
import time
from datetime import date
from statistics import median
from typing import Any


def _f(v: Any, d: float = 0.0) -> float:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return d
    return x if x == x else d


def lmtd(dt_warm: float, dt_kalt: float) -> float | None:
    if dt_warm <= 0.05 or dt_kalt <= 0.05:
        return None
    if abs(dt_warm - dt_kalt) < 0.01:
        return (dt_warm + dt_kalt) / 2
    return (dt_warm - dt_kalt) / math.log(dt_warm / dt_kalt)


def durchfluss_lmin(wert: float | None, einheit: str) -> float | None:
    if wert is None:
        return None
    e = (einheit or "").lower().replace(" ", "")
    if "m³/h" in e or "m3/h" in e:
        return wert * 1000 / 60
    if "l/h" in e:
        return wert / 60
    return wert


def messung(m_vl: float | None, m_rl: float | None, p_vl: float | None, p_rl: float | None, fluss_lmin: float | None,
            miner_w: float | None, wasseranteil: float, cp: float) -> dict[str, Any] | None:
    """Eine Messung → {dt_warm, dt_kalt, lmtd, q_w, ua} oder None (Werte fehlen / unplausibel)."""
    if None in (m_vl, m_rl, p_vl, p_rl):
        return None
    dw, dk = m_vl - p_vl, m_rl - p_rl
    lm = lmtd(dw, dk)
    if lm is None:
        return None
    q = None
    if fluss_lmin is not None and fluss_lmin > 0.5 and m_vl - m_rl > 0.2:
        q = fluss_lmin / 60 * cp * 1000 * (m_vl - m_rl)  # kg/s × J/(kg·K) × K = W
    elif miner_w is not None and miner_w > 300:
        q = miner_w * wasseranteil / 100
    if q is None or q < 300:
        return None
    return {"dt_warm": round(dw, 2), "dt_kalt": round(dk, 2), "lmtd": round(lm, 2), "q_w": round(q), "ua": round(q / lm, 1)}


class WtCheck:
    def __init__(self, c: Any) -> None:
        self.c = c
        self.tage: list[list[Any]] = []  # [datum, ua_median, lmtd_median, q_median, n]
        self.neu_ua: float | None = None
        self.neu_q: float | None = None
        self._heute: list[dict[str, Any]] = []
        self._tag = ""
        self._an_seit: float | None = None
        self._p_last: float | None = None
        self.jetzt: dict[str, Any] | None = None
        self._gemeldet = ""

    def laden(self, d: Any) -> None:
        if isinstance(d, dict):
            self.tage = [x for x in d.get("tage") or [] if isinstance(x, list) and len(x) >= 5][-180:]
            self.neu_ua = d.get("neu_ua")
            self.neu_q = d.get("neu_q")
            self._gemeldet = str(d.get("gemeldet") or "")

    def daten(self) -> dict[str, Any]:
        return {"tage": self.tage, "neu_ua": self.neu_ua, "neu_q": self.neu_q, "gemeldet": self._gemeldet}

    def _werte(self) -> tuple:
        c = self.c
        w1, w2 = c.f("wasser1"), c.f("wasser2")
        ws = [x for x in (w1, w2) if x is not None]
        p_vl = c.f("wt_vl") if c.ent("wt_vl") else (max(ws) if len(ws) == 2 else None)
        p_rl = c.f("wt_rl") if c.ent("wt_rl") else (min(ws) if len(ws) == 2 else None)
        fl = durchfluss_lmin(c.f("durchfluss"), str(c.attr("durchfluss", "unit_of_measurement") or "")) if c.ent("durchfluss") else None
        return c.f("miner_vl"), c.f("miner_rl"), p_vl, p_rl, fl, c.total_power() if hasattr(c, "total_power") else None

    def eingerichtet(self) -> bool:
        c = self.c
        return bool(c.cfg("wt_check") if c.cfg("wt_check") is not None else 1) and bool(c.ent("miner_vl") and c.ent("miner_rl"))

    def tick(self) -> None:
        if not self.eingerichtet():
            self.jetzt = None
            return
        c = self.c
        m_vl, m_rl, p_vl, p_rl, fl, pw = self._werte()
        mono = time.monotonic()
        laeuft = bool(pw and pw > 300) and not (hasattr(c, "kuehler") and c.kuehler())
        self._an_seit = (self._an_seit or mono) if laeuft else None
        stabil = laeuft and self._p_last is not None and abs((pw or 0) - self._p_last) < max(150.0, 0.08 * (pw or 0))
        self._p_last = pw
        m = messung(m_vl, m_rl, p_vl, p_rl, fl, pw, _f(c.cfg("wasseranteil"), 90), _f(c.cfg("wt_cp"), 4.18))
        self.jetzt = m
        heute = date.today().isoformat()
        if heute != self._tag:
            self._tag_abschliessen()
            self._tag = heute
        if m and stabil and self._an_seit is not None and mono - self._an_seit > 600:
            self._heute.append(m)
            self._heute = self._heute[-3000:]

    def _tag_abschliessen(self) -> None:
        if self._tag and len(self._heute) >= 20:
            self.tage.append([self._tag, round(median(x["ua"] for x in self._heute), 1), round(median(x["lmtd"] for x in self._heute), 2),
                              round(median(x["q_w"] for x in self._heute)), len(self._heute)])
            self.tage = self.tage[-180:]
            if self.neu_ua is None and len(self.tage) >= 7:
                self.neu_ua = round(median(t[1] for t in self.tage[:7]), 1)
                self.neu_q = round(median(t[3] for t in self.tage[:7]))
            self._melden()
        self._heute = []

    def neuzustand_setzen(self) -> bool:
        werte = [t[1] for t in self.tage[-3:]] or [x["ua"] for x in self._heute]
        if not werte:
            return False
        self.neu_ua = round(median(werte), 1)
        self.neu_q = round(median([t[3] for t in self.tage[-3:]] or [x["q_w"] for x in self._heute]))
        self._gemeldet = ""
        return True

    def bewertung(self) -> dict[str, Any]:
        """Mehr Temperaturabstand bei üblicher Leistung als im Neuzustand (K)."""
        if not self.neu_ua or len(self.tage) < 3:
            return {}
        ua_jetzt = median(t[1] for t in self.tage[-3:])
        q = self.neu_q or median(t[3] for t in self.tage[-14:])
        mehr = q / ua_jetzt - q / self.neu_ua if ua_jetzt > 0 else None
        verlust = (1 - ua_jetzt / self.neu_ua) * 100 if self.neu_ua else None
        grenze = _f(self.c.cfg("wt_warn_k"), 3)
        stufe = "gut" if mehr is None or mehr < grenze * 0.5 else "beobachten" if mehr < grenze else "reinigen"
        return {"ua_jetzt": round(ua_jetzt, 1), "mehr_k": None if mehr is None else round(mehr, 2), "verlust_pct": None if verlust is None else round(verlust, 1), "stufe": stufe, "grenze_k": grenze}

    def _melden(self) -> None:
        b = self.bewertung()
        if b.get("stufe") != "reinigen" or self._gemeldet == self._tag[:7]:
            return
        self._gemeldet = self._tag[:7]  # höchstens einmal im Monat
        try:
            self.c.notifier._send("wt_check", "🔁 Wärmetauscher prüfen",
                                  f"Der Wärmetauscher braucht bei gleicher Leistung {b['mehr_k']:.1f} K mehr Temperaturabstand als im Neuzustand "
                                  f"(Übertragung −{b['verlust_pct']:.0f} %). Verkalkt, verschmutzt oder Luft im Kreis? Spülen/entlüften.".replace(".", ","), [])
        except Exception:  # noqa: BLE001
            pass

    def anzeige(self) -> dict[str, Any]:
        return {"eingerichtet": self.eingerichtet(), "jetzt": self.jetzt, "tage": self.tage[-60:], "neu_ua": self.neu_ua, "neu_q": self.neu_q,
                "bewertung": self.bewertung(), "heute_n": len(self._heute),
                "quelle_q": "Durchfluss" if self.c.ent("durchfluss") else "Miner-Leistung × Wasseranteil",
                "puffer_quelle": "eigene Fühler" if self.c.ent("wt_vl") and self.c.ent("wt_rl") else "Wasser Miner 1/2"}
