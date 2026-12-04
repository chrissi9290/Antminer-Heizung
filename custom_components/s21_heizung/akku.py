"""Akku-Gesundheit: nutzbare Kapazität, Zyklen und Wirkungsgrad je Hausspeicher – aus Ladestand und Leistung gelernt.

Prinzip: Während eines durchgehenden Lade- oder Entladevorgangs wird die Energie aufsummiert. Ändert sich der
Ladestand dabei um mindestens 20 Prozentpunkte, ergibt Energie ÷ Ladestand-Änderung die tatsächliche Kapazität.
Gemessen wird auf der Wechselstromseite: Laden zählt Verluste mit (etwas zu hoch), Entladen zieht sie ab (etwas
zu niedrig) – der Mittelwert aus beiden kommt der echten Kapazität nahe.
"""

from __future__ import annotations

from statistics import median
from typing import Any

MIN_DSOC = 20.0  # Prozentpunkte je Messung
SCHWELLE_W = 60.0  # darunter gilt der Speicher als „ruhig“


class Speicher:
    def __init__(self, d: dict[str, Any] | None = None) -> None:
        d = d or {}
        self.proben: list[dict[str, Any]] = list(d.get("proben") or [])[-200:]
        self.zyklen = float(d.get("zyklen") or 0.0)
        self.e_lade = float(d.get("e_lade") or 0.0)
        self.e_entlade = float(d.get("e_entlade") or 0.0)
        self.monate: dict[str, dict[str, float]] = dict(d.get("monate") or {})
        self.seg: dict[str, Any] | None = d.get("seg")
        self._soc_alt: float | None = d.get("soc_alt")
        self._ruhig_s = 0.0

    def daten(self) -> dict[str, Any]:
        return {"proben": self.proben[-200:], "zyklen": round(self.zyklen, 3), "e_lade": round(self.e_lade, 3), "e_entlade": round(self.e_entlade, 3),
                "monate": dict(sorted(self.monate.items())[-36:]), "seg": self.seg, "soc_alt": self._soc_alt}

    def tick(self, w: float | None, soc: float | None, sek: float, t: float, monat: str) -> dict[str, Any] | None:
        """w: Leistung in W, Laden positiv. Gibt eine neue Probe zurück, wenn eine Messung fertig ist."""
        if w is None or soc is None or sek <= 0 or sek > 600:
            return None
        h = sek / 3600
        m = self.monate.setdefault(monat, {"lade": 0.0, "entlade": 0.0, "zyklen": 0.0})
        if w > 0:
            self.e_lade += w / 1000 * h
            m["lade"] += w / 1000 * h
        else:
            self.e_entlade += -w / 1000 * h
            m["entlade"] += -w / 1000 * h
        if self._soc_alt is not None and abs(soc - self._soc_alt) < 30:
            z = abs(soc - self._soc_alt) / 200
            self.zyklen += z
            m["zyklen"] += z
        self._soc_alt = soc
        richtung = 1 if w > SCHWELLE_W else -1 if w < -SCHWELLE_W else 0
        probe = None
        if self.seg and (richtung != self.seg["r"]):
            if richtung == 0:
                # kurze Pausen (< 10 min) unterbrechen die Messung nicht
                self._ruhig_s += sek
                if self._ruhig_s < 600:
                    return None
            probe = self._abschliessen(soc, t)
            self.seg = None
        if richtung != 0:
            self._ruhig_s = 0.0
            if self.seg is None:
                self.seg = {"r": richtung, "soc0": soc, "e": 0.0, "t0": t}
            self.seg["e"] += abs(w) / 1000 * h
            self.seg["soc1"] = soc
        return probe

    def _abschliessen(self, soc: float, t: float) -> dict[str, Any] | None:
        s = self.seg or {}
        dsoc = abs(float(s.get("soc1", soc)) - float(s.get("soc0", soc)))
        if dsoc < MIN_DSOC or s.get("e", 0) < 0.3:
            return None
        kap = s["e"] / (dsoc / 100)
        p = {"t": round(t), "r": s["r"], "kap": round(kap, 2), "dsoc": round(dsoc, 1), "e": round(s["e"], 2)}
        self.proben.append(p)
        self.proben = self.proben[-200:]
        return p

    @staticmethod
    def _schaetzung(proben: list[dict[str, Any]]) -> float | None:
        lade = [p["kap"] for p in proben if p["r"] > 0]
        entl = [p["kap"] for p in proben if p["r"] < 0]
        if lade and entl:
            return (median(lade[-10:]) + median(entl[-10:])) / 2
        alle = lade or entl
        return median(alle[-10:]) if len(alle) >= 2 else None

    def auswertung(self, nenn_kwh: float, jetzt: float) -> dict[str, Any]:
        kap = self._schaetzung(self.proben)
        # Vergleich mit vor einem Jahr (Proben älter als 300 Tage)
        alt = self._schaetzung([p for p in self.proben if p["t"] < jetzt - 300 * 86400])
        wg = self.e_entlade / self.e_lade if self.e_lade > 20 else None
        soh = kap / nenn_kwh * 100 if kap and nenn_kwh > 0 else None
        status, text = "lernt", f"Lernt noch – braucht {max(0, 4 - len(self.proben))} weitere Lade- oder Entladevorgänge über mindestens {MIN_DSOC:.0f} %."
        if soh is not None:
            if soh >= 90:
                status, text = "gut", f"Gesund – {soh:.0f} % der Nennkapazität."
            elif soh >= 80:
                status, text = "ok", f"Leicht gealtert – {soh:.0f} % der Nennkapazität."
            else:
                status, text = "warn", f"Deutlich gealtert – nur noch {soh:.0f} % der Nennkapazität. Garantiebedingungen prüfen (oft 70–80 % nach 10 Jahren)."
            if soh > 115:
                status, text = "pruefen", f"Gemessen {kap:.1f} kWh – mehr als angegeben ({nenn_kwh:.1f} kWh). Ist die nutzbare Kapazität in den Einstellungen richtig?"
        mon = [{"monat": k, "lade": round(v["lade"], 1), "entlade": round(v["entlade"], 1), "zyklen": round(v["zyklen"], 1)} for k, v in sorted(self.monate.items())[-12:]]
        return {
            "kap_kwh": round(kap, 2) if kap else None, "nenn_kwh": nenn_kwh, "soh": round(soh) if soh else None,
            "kap_vorjahr": round(alt, 2) if alt else None, "zyklen": round(self.zyklen, 1), "wirkungsgrad": round(wg * 100) if wg else None,
            "proben": len(self.proben), "letzte": self.proben[-8:][::-1], "monate": mon, "status": status, "text": text,
            "e_lade": round(self.e_lade), "e_entlade": round(self.e_entlade),
        }


class AkkuGesundheit:
    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.sp: list[Speicher] = [Speicher(), Speicher(), Speicher()]
        self._t: float | None = None
        self._gemeldet: dict[str, str] = {}

    def laden(self, d: dict[str, Any] | None) -> None:
        d = d or {}
        self.sp = [Speicher(x) for x in (list(d.get("sp") or []) + [{}, {}, {}])[:3]]
        self._gemeldet = dict(d.get("gemeldet") or {})

    def daten(self) -> dict[str, Any]:
        return {"sp": [s.daten() for s in self.sp], "gemeldet": self._gemeldet}

    def _w(self, i: int) -> float | None:
        soc_r, w_r, _k = self.c.SPEICHER[i]
        v = self.c.f(w_r)
        if v is None:
            return None
        if str(self.c.attr(w_r, "unit_of_measurement") or "W").lower() == "kw":
            v *= 1000
        vz = self.c.cfg("speicher_vorzeichen" if i == 0 else f"speicher{i + 1}_vorzeichen")
        return -v if vz else v

    def tick(self, t: float, monat: str) -> None:
        sek = 0.0 if self._t is None else t - self._t
        self._t = t
        for i, s in enumerate(self.sp):
            soc_r, w_r, _k = self.c.SPEICHER[i]
            if not self.c.ent(soc_r) or not self.c.ent(w_r):
                continue
            p = s.tick(self._w(i), self.c.f(soc_r), sek, t, monat)
            if p:
                self.c.save()
                self._pruefen(i, t)

    def _pruefen(self, i: int, t: float) -> None:
        a = self.anzeige_einzeln(i, t)
        if a["status"] == "warn" and self._gemeldet.get(str(i)) != a.get("soh") and getattr(self.c, "notifier", None):
            jahr = str(int(t // (365 * 86400)))
            if self._gemeldet.get(f"{i}_jahr") == jahr:
                return
            self._gemeldet[f"{i}_jahr"] = jahr
            try:
                self.c.notifier._send("akku", f"🔋 Speicher {i + 1}", a["text"], [], force=True)
            except Exception:  # noqa: BLE001
                pass

    def anzeige_einzeln(self, i: int, t: float) -> dict[str, Any]:
        _s, _w, kwh_k = self.c.SPEICHER[i]
        nenn = float(self.c.cfg(kwh_k) or 10)
        return {"nr": i + 1, **self.sp[i].auswertung(nenn, t)}

    def anzeige(self, t: float) -> list[dict[str, Any]]:
        out = []
        for i in range(3):
            soc_r, w_r, _k = self.c.SPEICHER[i]
            if self.c.ent(soc_r) and self.c.ent(w_r):
                out.append(self.anzeige_einzeln(i, t))
            elif self.c.ent(soc_r) or self.c.ent(w_r):
                out.append({"nr": i + 1, "status": "fehlt", "text": "Für die Gesundheit braucht es Ladestand und Leistung dieses Speichers."})
        return out
