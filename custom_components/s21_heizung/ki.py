"""Lernende Bausteine („KI“ – lokal, ohne Cloud):

* Hausverbrauch je Wochentag und Stunde (ohne Miner, Wärmepumpe, E-Auto, kleine Miner)
* Strompreis-Muster je Wochentag und Stunde → Schätzung, wo die Börse noch keine Preise hat
* Normalzustand je Messgröße (Mittelwert und Streuung) → meldet Abweichungen früh
* Selbstlernende Strategie: Überschuss-Korrektur und eine Vorliebe Wärmepumpe/Miner, die per
  Ausprobieren (epsilon-greedy) die Einstellung findet, die im Rückblick am meisten bringt
"""

from __future__ import annotations

import logging
import math
import random
import time
from typing import Any

_LOGGER = logging.getLogger(__name__)

BIAS_KANDIDATEN = (-0.15, 0.0, 0.15)  # Wärmepumpe etwas schlechter / neutral / etwas besser bewerten
TAGE = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]


def _f(v: Any, d: float | None = None) -> float | None:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return d
    return x if x == x else d


class Normal:
    """Gleitender Mittelwert und Streuung einer Messgröße (je Kontext, z. B. Außentemperatur-Bereich)."""

    @staticmethod
    def neu() -> dict[str, float]:
        return {"n": 0.0, "m": 0.0, "v": 0.0}

    @staticmethod
    def lernen(s: dict[str, float], x: float, alpha_min: float = 0.01) -> None:
        s["n"] = s.get("n", 0.0) + 1
        a = max(alpha_min, 1 / s["n"])
        d = x - s["m"]
        s["m"] += a * d
        s["v"] = (1 - a) * (s.get("v", 0.0) + a * d * d)

    @staticmethod
    def z(s: dict[str, float], x: float) -> float:
        sd = math.sqrt(max(1e-9, s.get("v", 0.0)))
        return (x - s["m"]) / sd


class Lernen:
    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.haus: dict[str, list[float]] = {}  # "wd:h" → [Summe kW·Stichprobe, Anzahl] (gleitend)
        self.preis: dict[str, list[float]] = {}  # "wd:h" → [ct, Anzahl]
        self.normal: dict[str, dict[str, float]] = {}
        self.auffaellig: dict[str, dict[str, Any]] = {}
        self.sl: dict[str, Any] = {"s_faktor": 1.0, "s_n": 0, "bias": 0.0, "arme": {}, "tag": "", "verlauf": []}
        self._t_haus = -1e9
        self._t_preis = -1e9
        self._t_normal = -1e9
        self._seit: dict[str, float] = {}
        self._gemeldet: dict[str, float] = {}
        self._preis_stunden: set[str] = set()

    # ------------------------------------------------------------------ Speicher
    def laden(self, d: dict[str, Any] | None) -> None:
        d = d or {}
        self.haus = {k: list(v) for k, v in (d.get("haus") or {}).items() if isinstance(v, list) and len(v) == 2}
        self.preis = {k: list(v) for k, v in (d.get("preis") or {}).items() if isinstance(v, list) and len(v) == 2}
        self.normal = {k: dict(v) for k, v in (d.get("normal") or {}).items() if isinstance(v, dict)}
        sl = d.get("sl") or {}
        if isinstance(sl, dict):
            self.sl.update({k: v for k, v in sl.items() if k in self.sl})

    def daten(self) -> dict[str, Any]:
        return {"haus": self.haus, "preis": self.preis, "normal": self.normal, "sl": {**self.sl, "verlauf": self.sl.get("verlauf", [])[-60:]}}

    def zuruecksetzen(self) -> None:
        self.__init__(self.c)

    # ------------------------------------------------------------------ Takt
    def tick(self) -> None:
        from homeassistant.util import dt as dt_util

        jetzt = time.monotonic()
        t = dt_util.now()
        if jetzt - self._t_haus >= 300:
            self._t_haus = jetzt
            self._haus_lernen(t)
        if jetzt - self._t_preis >= 900:
            self._t_preis = jetzt
            self._preise_lernen()
        if jetzt - self._t_normal >= 60:
            self._t_normal = jetzt
            try:
                self._normal_pruefen(jetzt)
            except Exception:  # noqa: BLE001
                _LOGGER.debug("Normalzustand: Fehler", exc_info=True)
        self._selbstlernen(t)

    # ------------------------------------------------------------------ 2 Hausverbrauch
    def _haus_lernen(self, t: Any) -> None:
        f = self.c.fluss_daten() if hasattr(self.c, "fluss_daten") else {}
        if not (f.get("hat") or {}).get("pv"):
            # ohne PV-Erzeugungssensor ist der Hausverbrauch nur nachts (kein PV) sicher bekannt
            prog = self.c.prog("jetzt") if hasattr(self.c, "prog") else None
            if prog is None or prog > 30 or (f.get("netz") or 0) < 0:
                return
        w = _f(f.get("haus"))
        if w is None or w < 0 or w > 30000:
            return
        k = f"{t.weekday()}:{t.hour}"
        s = self.haus.setdefault(k, [w / 1000, 0])
        s[1] = min(s[1] + 1, 400)  # nach ~5 Wochen gleitend (Gewicht 1/400 … 1/n)
        s[0] += (w / 1000 - s[0]) / s[1]

    def haus_kw(self, wd: int, h: int) -> float | None:
        s = self.haus.get(f"{wd}:{h}")
        return round(s[0], 3) if s and s[1] >= 3 else None

    def haus_profil(self) -> list[list[float | None]]:
        return [[self.haus_kw(wd, h) for h in range(24)] for wd in range(7)]

    def haus_bereit(self) -> float:
        """Anteil gelernter Stunden (0 … 1)."""
        return sum(1 for wd in range(7) for h in range(24) if self.haus_kw(wd, h) is not None) / 168

    # ------------------------------------------------------------------ 3 Strompreis
    def _preise_lernen(self) -> None:
        c = self.c
        if not (getattr(c, "preise", None) and c.dyn_tarif()):
            return
        from homeassistant.util import dt as dt_util

        jetzt = dt_util.now()
        je_h: dict[Any, list[float]] = {}
        for k, v in c.preise.items():
            if hasattr(k, "hour") and k <= jetzt:
                je_h.setdefault(k.replace(minute=0, second=0, microsecond=0), []).append(float(v) * 100)
        for k, werte in je_h.items():
            schluessel = k.isoformat()
            if schluessel in self._preis_stunden:
                continue
            self._preis_stunden.add(schluessel)
            ct = sum(werte) / len(werte)
            s = self.preis.setdefault(f"{k.weekday()}:{k.hour}", [ct, 0])
            s[1] = min(s[1] + 1, 60)
            s[0] += (ct - s[0]) / s[1]
        if len(self._preis_stunden) > 2000:
            self._preis_stunden = set(sorted(self._preis_stunden)[-500:])

    def preis_schaetzung(self, zeit: Any, bekannt: list[tuple[Any, float]] | None = None) -> float | None:
        """Geschätzter Preis (ct/kWh) für eine Stunde ohne Börsenpreis: gelerntes Muster, aufs aktuelle Niveau gezogen."""
        s = self.preis.get(f"{zeit.weekday()}:{zeit.hour}")
        if not s or s[1] < 2:
            return None
        wert = s[0]
        if bekannt:
            muster = [self.preis.get(f"{k.weekday()}:{k.hour}") for k, _v in bekannt]
            paare = [(m[0], v) for m, (_k, v) in zip(muster, bekannt) if m and m[1] >= 2]
            if len(paare) >= 6:
                mm = sum(m for m, _ in paare) / len(paare)
                mb = sum(b for _, b in paare) / len(paare)
                if mm > 0.5:
                    wert = wert * max(0.5, min(2.0, mb / mm))
        return round(wert, 1)

    def preis_bereit(self) -> float:
        return sum(1 for s in self.preis.values() if s[1] >= 2) / 168

    # ------------------------------------------------------------------ 4 Normalzustand
    def _messgroessen(self) -> dict[str, tuple[float, str, str]]:
        """Name → (Wert, Kontext, Beschreibung). Nur im ruhigen Betrieb."""
        c = self.c
        out: dict[str, tuple[float, str, str]] = {}
        p = c.total_power() or 0.0
        if p > 500 and c.running():
            hr = c.f("hashrate") if c.ent("hashrate") else None
            if hr:
                u = str(c.attr("hashrate", "unit_of_measurement") or "TH/s").lower()
                th = hr / 1000 if u.startswith("gh") else hr * 1000 if u.startswith("ph") else hr
                stufe = int(p // 500) * 500
                out["miner_eff"] = (th / (p / 1000), f"{stufe}", "Hashrate je kW (Miner)")
            w1, w2 = c.f("wasser1"), c.f("wasser2")
            if w1 is not None and w2 is not None:
                out["miner_dt"] = (abs(w2 - w1) / (p / 1000), f"{int(p // 500) * 500}", "Wasser-Spreizung je kW (Miner-Kühlung)")
        st = getattr(c, "strat", None)
        if st is not None and st.aktiv() and st.cop_live and not st._abtau:
            a = c.aussen()
            if a is not None:
                out["wp_cop"] = (st.cop_live, str(int(round(a / 5) * 5)), "COP Wärmepumpe")
        km = getattr(c, "km", None)
        if km is not None:
            for m in km.cfg()["liste"]:
                a = km.api.get(m["id"]) or {}
                w, gh = _f(a.get("power")), _f(a.get("hash_gh"))
                if a.get("ok") and w and gh and w > 3:
                    out[f"km_{m['id']}"] = (gh / w, km.akt_profil(m["id"]), f"GH/s je W ({m['name']})")
        return out

    def _normal_pruefen(self, jetzt: float) -> None:
        jetzt_auff: dict[str, dict[str, Any]] = {}
        for name, (x, ktx, text) in self._messgroessen().items():
            key = f"{name}|{ktx}"
            s = self.normal.setdefault(key, Normal.neu())
            if s["n"] >= 120:  # erst nach ~2 h Lernzeit beurteilen
                z = Normal.z(s, x)
                rel = (x - s["m"]) / s["m"] if s["m"] else 0.0
                # nur „schlechter“ zählt: weniger Hashrate/COP, mehr Spreizung
                schlecht = (z > 3 and rel > 0.15) if name == "miner_dt" else (z < -3 and rel < -0.04)
                if schlecht:
                    self._seit.setdefault(key, jetzt)
                    jetzt_auff[key] = {"name": name, "text": text, "ist": round(x, 3), "normal": round(s["m"], 3), "pct": round(rel * 100, 1), "seit_min": round((jetzt - self._seit[key]) / 60)}
                    if jetzt - self._seit[key] >= 7200:
                        self._melden(key, text, rel)
                    continue  # Ausreißer nicht in den Normalwert einlernen
                self._seit.pop(key, None)
            Normal.lernen(s, x)
        self.auffaellig = jetzt_auff

    def _melden(self, key: str, text: str, rel: float) -> None:
        jetzt = time.monotonic()
        if jetzt - self._gemeldet.get(key, -1e9) < 24 * 3600:
            return
        self._gemeldet[key] = jetzt
        richtung = "höher" if rel > 0 else "niedriger"
        self.c.notifier._send("normal", "📉 Ungewöhnlich", f"{text}: seit 2 Stunden {abs(rel) * 100:.0f} % {richtung} als sonst in derselben Lage. Noch keine Störung – aber ein früher Hinweis.", [], force=True)

    def normal_anzeige(self) -> dict[str, Any]:
        gelernt = {}
        for key, s in self.normal.items():
            name, ktx = key.split("|", 1)
            if s["n"] >= 120:
                gelernt.setdefault(name, []).append({"ktx": ktx, "m": round(s["m"], 3), "sd": round(math.sqrt(max(0.0, s["v"])), 3), "n_h": round(s["n"] / 60, 1)})
        return {"auffaellig": list(self.auffaellig.values()), "gelernt": gelernt}

    # ------------------------------------------------------------------ 1 Selbstlernende Strategie
    def _selbstlernen(self, t: Any) -> None:
        """Einmal am Tag: gestern auswerten und die Vorliebe für heute wählen."""
        heute = t.date().isoformat()
        if self.sl.get("tag") == heute:
            return
        gestern_bias = float(self.sl.get("bias") or 0.0)
        self.sl["tag"] = heute
        st = getattr(self.c, "strat", None)
        if st is None or not st.aktiv():
            return
        try:
            rb = st.rueckblick(3)
        except Exception:  # noqa: BLE001
            return
        fertig = [x for x in rb.get("tage", []) if not x.get("heute")]
        if fertig:
            g = fertig[0]  # neuester abgeschlossener Tag
            # Überschuss-Korrektur: tatsächlich verteilbarer Überschuss ÷ geplanter
            t_roh = st.tage.get(g["datum"]) or {}
            pl = t_roh.get("plan_vortag") or t_roh.get("plan") or {}
            if pl.get("s", 0) >= 2 and g.get("s") is not None:
                roh = pl["s"] / float(pl.get("sf") or 1.0)  # Plan ohne die damalige Korrektur
                q = max(0.4, min(1.8, g["s"] / roh)) if roh > 0 else 1.0
                n = min(int(self.sl.get("s_n", 0)) + 1, 20)
                self.sl["s_n"] = n
                self.sl["s_faktor"] = round(max(0.6, min(1.4, self.sl["s_faktor"] + (q - self.sl["s_faktor"]) / n)), 3)
            # Bewertung des gestrigen Arms: Ergebnis gegenüber der besseren festen Regel (€)
            score = g["ist"] - max(g["nur_wp"], g["nur_miner"])
            arm = self.sl["arme"].setdefault(str(gestern_bias), {"n": 0, "summe": 0.0})
            arm["n"] += 1
            arm["summe"] = round(arm["summe"] + score, 3)
            self.sl["verlauf"] = (self.sl.get("verlauf", []) + [{"tag": g["datum"], "bias": gestern_bias, "score": round(score, 2), "s_faktor": self.sl["s_faktor"]}])[-60:]
        # Neuen Arm wählen: erst jeden 3× probieren, dann meist den besten, selten erkunden
        arme = {str(b): self.sl["arme"].get(str(b), {"n": 0, "summe": 0.0}) for b in BIAS_KANDIDATEN}
        zu_wenig = [b for b in BIAS_KANDIDATEN if arme[str(b)]["n"] < 3]
        if zu_wenig:
            wahl = zu_wenig[0]
        elif random.random() < 0.15:
            wahl = random.choice(BIAS_KANDIDATEN)
        else:
            wahl = max(BIAS_KANDIDATEN, key=lambda b: arme[str(b)]["summe"] / max(1, arme[str(b)]["n"]))
        self.sl["bias"] = wahl if self.c.cfg("ki_lernen") else 0.0
        self.c.save()

    def bias(self) -> float:
        return float(self.sl.get("bias") or 0.0) if self.c.cfg("ki_lernen") else 0.0

    def s_faktor(self) -> float:
        return float(self.sl.get("s_faktor") or 1.0) if self.c.cfg("ki_lernen") else 1.0

    def sl_anzeige(self) -> dict[str, Any]:
        arme = []
        for b in BIAS_KANDIDATEN:
            a = self.sl["arme"].get(str(b), {"n": 0, "summe": 0.0})
            arme.append({"bias": b, "n": a["n"], "mittel": round(a["summe"] / a["n"], 2) if a["n"] else None})
        return {"an": bool(self.c.cfg("ki_lernen")), "bias": self.bias(), "s_faktor": self.s_faktor(), "s_n": self.sl.get("s_n", 0), "arme": arme, "verlauf": self.sl.get("verlauf", [])[-14:]}

    # ------------------------------------------------------------------ Anzeige
    def anzeige(self) -> dict[str, Any]:
        return {
            "haus": {"profil": self.haus_profil(), "bereit": round(self.haus_bereit(), 2), "tage": TAGE},
            "preis": {"bereit": round(self.preis_bereit(), 2), "profil": [[(round(self.preis[f'{wd}:{h}'][0], 1) if f"{wd}:{h}" in self.preis else None) for h in range(24)] for wd in range(7)]},
            "normal": self.normal_anzeige(),
            "sl": self.sl_anzeige(),
        }
