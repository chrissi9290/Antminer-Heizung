"""Ertrags-Ziele mit Autopilot.

- Sats-Ziel: X Sats bis zu einem Datum. Fortschritt, Prognose im jetzigen Tempo, was pro Tag fehlt.
  Autopilot: Bei Rückstand in günstigen Stunden (Strom unter einer Grenze) auch mit Netzstrom minen.
- Netzstrom-Budget: höchstens X € Netzstrom für die Miner im Monat.
  Autopilot: Ist das Budget aufgebraucht, nur noch mit PV; Push bei 80 % und 100 %.
"""

from __future__ import annotations

import calendar
import logging
from datetime import date, timedelta
from typing import Any

_LOGGER = logging.getLogger(__name__)


def _f(v: Any, d: float = 0.0) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return d


class Ziele:
    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.gemeldet: dict[str, str] = {}
        self.eingriff: str = ""

    def laden(self, d: dict[str, Any] | None) -> None:
        self.gemeldet = dict((d or {}).get("gemeldet") or {})

    def daten(self) -> dict[str, Any]:
        return {"gemeldet": self.gemeldet}

    # ------------------------------------------------------------ Daten
    def _log(self) -> list[dict[str, Any]]:
        try:
            return self.c.labor.tage_log()
        except Exception:  # noqa: BLE001
            return []

    def _heute(self) -> date:
        from homeassistant.util import dt as dt_util

        return dt_util.now().date()

    def sats(self) -> dict[str, Any] | None:
        c = self.c
        menge = _f(c.cfg("ziel_sats"))
        if menge <= 0:
            return None
        heute = self._heute()
        try:
            bis = date.fromisoformat(str(c.cfg("ziel_sats_bis") or ""))
        except ValueError:
            bis = heute + timedelta(days=180)
        try:
            ab = date.fromisoformat(str(c.cfg("ziel_sats_ab") or ""))
        except ValueError:
            ab = heute
        log = self._log()
        ist = sum(_f(x.get("sats")) for x in log if x.get("d") and ab.isoformat() <= x["d"] <= heute.isoformat())
        letzte = [x for x in log if x.get("d") and (heute - timedelta(days=14)).isoformat() <= x["d"] < heute.isoformat()]
        tempo = sum(_f(x.get("sats")) for x in letzte) / len(letzte) if letzte else None
        gesamt_tage = max(1, (bis - ab).days)
        vergangen = max(0, (heute - ab).days) + 1
        rest_tage = max(0, (bis - heute).days)
        soll = menge * min(1.0, vergangen / gesamt_tage)
        rest = max(0.0, menge - ist)
        je_tag = rest / rest_tage if rest_tage > 0 else rest
        erreicht_am = None
        if rest <= 0:
            status = "erreicht"
        elif tempo and tempo > 0:
            erreicht_am = (heute + timedelta(days=int(rest / tempo + 0.999))).isoformat()
            status = "im_plan" if erreicht_am <= bis.isoformat() else "rueckstand"
        else:
            status = "rueckstand" if ist < soll else "im_plan"
        if heute > bis and rest > 0:
            status = "verpasst"
        # Was fehlt (Netzstrom zum Aufholen)
        r = c.rent or {}
        sats_kwh = _f(r.get("sats_kwh"))
        fehlt_tag = max(0.0, je_tag - (tempo or 0))
        kwh = fehlt_tag / sats_kwh if sats_kwh > 0 and fehlt_tag > 0 else None
        preis = _f(c.cfg("ziel_max_ct"), 15) / 100
        return {
            "menge": menge, "ab": ab.isoformat(), "bis": bis.isoformat(), "ist": round(ist), "soll": round(soll),
            "pct": round(min(100.0, ist / menge * 100), 1), "soll_pct": round(min(100.0, soll / menge * 100), 1),
            "tempo": round(tempo) if tempo is not None else None, "je_tag": round(je_tag), "rest_tage": rest_tage,
            "erreicht_am": erreicht_am, "status": status,
            "fehlt_tag": round(fehlt_tag), "fehlt_kwh_tag": round(kwh, 1) if kwh else None,
            "fehlt_eur_tag": round(kwh * preis, 2) if kwh else None,
        }

    def netz(self) -> dict[str, Any] | None:
        c = self.c
        budget = _f(c.cfg("ziel_netz_eur"))
        if budget <= 0:
            return None
        heute = self._heute()
        monat = heute.strftime("%Y-%m")
        log = [x for x in self._log() if str(x.get("d") or "").startswith(monat)]
        ist = sum(_f(x.get("netz_eur")) for x in log)
        kwh = sum(max(0.0, _f(x.get("kwh")) - _f(x.get("pv"))) for x in log)
        tage_monat = calendar.monthrange(heute.year, heute.month)[1]
        prognose = ist / heute.day * tage_monat if heute.day else ist
        pct = ist / budget * 100
        status = "aufgebraucht" if ist >= budget else "knapp" if prognose > budget else "ok"
        return {"budget": budget, "ist": round(ist, 2), "kwh": round(kwh, 1), "pct": round(min(999.0, pct), 1),
                "prognose": round(prognose, 2), "status": status, "monat": monat, "rest": round(max(0.0, budget - ist), 2)}

    # ------------------------------------------------------------ Autopilot
    def anpassen(self, i: dict[str, Any]) -> dict[str, Any]:
        c = self.c
        self.eingriff = ""
        if not c.cfg("ziel_autopilot"):
            return i
        try:
            n = self.netz()
            s = self.sats()
        except Exception:  # noqa: BLE001
            _LOGGER.debug("Ziele: Fehler", exc_info=True)
            return i
        i = dict(i)
        if n and n["status"] == "aufgebraucht":
            i["netz_max"] = 1.0
            if i.get("preis_modus") == "billig":
                i["preis_modus"] = ""
            self.eingriff = f"Netzstrom-Budget ({n['budget']:.0f} €) für {n['monat']} aufgebraucht – nur noch PV"
            return i
        if s and s["status"] == "rueckstand" and i.get("preis") is not None and i.get("preis_modus") != "teuer":
            ct = float(i["preis"]) * 100
            grenze = _f(c.cfg("ziel_max_ct"), 15)
            if ct <= grenze:
                i["preis_modus"] = "billig"
                self.eingriff = f"Sats-Ziel im Rückstand – Strom {ct:.1f} ct liegt unter {grenze:.0f} ct, also mit Netzstrom aufholen"
        return i

    def tick(self) -> None:
        """Push bei Meilensteinen (je einmal)."""
        c = self.c
        if not c.notifier:
            return
        try:
            n = self.netz()
            s = self.sats()
        except Exception:  # noqa: BLE001
            return
        if n:
            for stufe in (80, 100):
                key = f"netz{stufe}"
                if n["pct"] >= stufe and self.gemeldet.get(key) != n["monat"]:
                    self.gemeldet[key] = n["monat"]
                    text = f"{n['ist']:.2f} € von {n['budget']:.0f} € Netzstrom für die Miner verbraucht ({n['monat']}).".replace(".", ",", 1)
                    if stufe == 100:
                        text += " Autopilot: ab jetzt nur noch PV." if c.cfg("ziel_autopilot") else " (Autopilot ist aus.)"
                    c.notifier._send("ziel", f"🎯 Netzstrom-Budget {stufe} %", text, [], force=True)
                    c.save()
        if s:
            key = f"sats:{s['menge']:.0f}:{s['bis']}"
            if s["status"] == "erreicht" and self.gemeldet.get("sats") != key:
                self.gemeldet["sats"] = key
                c.notifier._send("ziel", "🎯 Sats-Ziel erreicht! 🎉", f"{s['ist']:,.0f} Sats – Ziel {s['menge']:,.0f} Sats erreicht.".replace(",", "."), [], force=True)
                c.save()

    def anzeige(self) -> dict[str, Any]:
        return {"sats": self.sats(), "netz": self.netz(), "autopilot": bool(self.c.cfg("ziel_autopilot")),
                "max_ct": _f(self.c.cfg("ziel_max_ct"), 15), "eingriff": self.eingriff,
                "einst": {k: self.c.cfg(k) for k in ("ziel_sats", "ziel_sats_bis", "ziel_sats_ab", "ziel_netz_eur", "ziel_autopilot", "ziel_max_ct")}}
