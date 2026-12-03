"""Einstellungs-Vorschau: Was hätte eine Änderung in den letzten 7 Tagen bewirkt?

Alle 10 Minuten (im Automatikbetrieb) werden die Eingangsgrößen der Regelung aufgezeichnet.
Für eine Vorschau wird die echte Regel-Funktion (decide) zweimal über diese Aufzeichnung gerechnet:
mit den heutigen Werten und mit der Änderung. Ein einfaches Puffermodell berücksichtigt,
dass mehr Miner-Laufzeit den Puffer wärmer macht (und umgekehrt).
"""

from __future__ import annotations

import logging
import time
from typing import Any

_LOGGER = logging.getLogger(__name__)

TAKT_S = 600
MAX_N = 7 * 24 * 6  # 7 Tage
DT_H = TAKT_S / 3600

# Einstellung → (Eingangsgröße, Art, Quelle, Bezeichnung, Einheit)
#   Art „shift“: aufgezeichneter Wert + (neu − heute)   „set“: neuer Wert   „bool“: an/aus
VORSCHAU: dict[str, tuple[str, str, str, str, str]] = {
    "puffer_aus": ("aus", "shift", "num", "Aus bei Puffer unten", "°C"),
    "puffer_ein": ("ein", "shift", "num", "Wieder ein bei Puffer unten", "°C"),
    "vorrang_unter": ("vor_unter", "shift", "num", "Wärmevorrang unter", "°C"),
    "vorrang_watt": ("vor_w", "shift", "num", "Leistung bei Wärmevorrang", "W"),
    "min_watt": ("minw", "set", "num", "Mindestleistung je Miner", "W"),
    "max_watt": ("maxw", "shift_n", "num", "Maximalleistung je Miner", "W"),
    "prognose_schwelle": ("schwelle", "set", "num", "Wärmevorrang aussetzen ab PV-Prognose", "kWh"),
    "wasser_max": ("wmax", "shift", "num", "Notaus Wassertemperatur", "°C"),
    "netz_max_w": ("netz_max", "set", "cfg", "Netzbezug-Grenze", "W"),
    "sweet_spot_w": ("sweet_w", "set", "cfg", "Sweet Spot", "W"),
    "drossel_ab": ("drossel_ab", "set", "cfg", "Drosseln ab", "°C"),
    "drossel_bis": ("drossel_bis", "set", "cfg", "Drosseln bis", "°C"),
    "vorheiz_plus": ("vorheiz_plus", "set", "cfg", "Vorheizen: mehr", "K"),
    "einspeiseverguetung": ("einspeise_ct", "set100", "cfg", "Einspeisevergütung", "€/kWh"),
    "kamin_stoppt_miner": ("kamin_stop", "bool", "cfg", "Kamin stoppt Miner", ""),
    "effizienz_aktiv": ("effizienz", "bool", "cfg", "Sweet Spot nutzen", ""),
}


def _json(v: Any) -> Any:
    if isinstance(v, (str, int, float, bool)) or v is None:
        return v
    if isinstance(v, (list, tuple)):
        return [_json(x) for x in v]
    if isinstance(v, dict):
        return {str(k): _json(x) for k, x in v.items() if isinstance(x, (str, int, float, bool, type(None), list, tuple, dict))}
    return None


def _zurueck(i: dict[str, Any]) -> dict[str, Any]:
    i = dict(i)
    if isinstance(i.get("raum_drossel"), list):
        i["raum_drossel"] = tuple(i["raum_drossel"])
    return i


class Vorschau:
    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.snaps: list[dict[str, Any]] = []
        self._at = -1e9
        self._store: Any = None
        self._geaendert = False

    # ------------------------------------------------------------ Speicher (delta-kodiert)
    async def laden(self) -> None:
        try:
            from homeassistant.helpers.storage import Store

            self._store = Store(self.c.hass, 1, "s21_heizung.vorschau")
            d = await self._store.async_load() or {}
        except Exception:  # noqa: BLE001
            return
        voll: dict[str, Any] = {}
        out = []
        for delta in d.get("d", []):
            voll = {**voll, **delta}
            for k in delta.get("_weg", []):
                voll.pop(k, None)
            out.append({k: v for k, v in voll.items() if k != "_weg"})
        grenze = time.time() - 7.5 * 86400
        self.snaps = [s for s in out if s.get("_t", 0) > grenze][-MAX_N:]

    def _daten(self) -> dict[str, Any]:
        deltas, vorher = [], {}
        for s in self.snaps:
            delta = {k: v for k, v in s.items() if vorher.get(k, object()) != v}
            weg = [k for k in vorher if k not in s]
            if weg:
                delta["_weg"] = weg
            deltas.append(delta)
            vorher = s
        return {"d": deltas}

    def _speichern(self) -> None:
        if self._store is not None:
            self._store.async_delay_save(self._daten, 1800)

    # ------------------------------------------------------------ Aufzeichnen
    def tick(self) -> None:
        c = self.c
        if time.monotonic() - self._at < TAKT_S:
            return
        self._at = time.monotonic()
        if c.mode() != "Automatik" or c.notaus:
            return
        try:
            i = c.inputs()
        except Exception:  # noqa: BLE001
            return
        s = {k: _json(v) for k, v in i.items()}
        try:
            from .ersatz import waerme_preis

            w, _n = waerme_preis(c._settings())
        except Exception:  # noqa: BLE001
            w = 0.1
        s.update(_t=round(time.time()), _preis=c.aktueller_preis(), _waerme=round(w, 4), _hb=bool(c.heizbedarf), _ww=bool(c.ww))
        self.snaps.append(s)
        self.snaps = self.snaps[-MAX_N:]
        self._speichern()

    def stunden(self) -> float:
        return round(len(self.snaps) * DT_H, 1)

    # ------------------------------------------------------------ Rechnen
    def _heute(self, key: str) -> float:
        quelle = VORSCHAU[key][2]
        if quelle == "num":
            return float(self.c.nv(key))
        return float(self.c.cfg(key) or 0)

    def _anwenden(self, i: dict[str, Any], aend: dict[str, float], n_miner: int) -> dict[str, Any]:
        i = dict(i)
        for key, neu in aend.items():
            ziel, art, _q, _l, _e = VORSCHAU[key]
            if art == "shift" and i.get(ziel) is not None:
                i[ziel] = float(i[ziel]) + (float(neu) - self._heute(key))
            elif art == "shift_n" and i.get(ziel) is not None:
                i[ziel] = max(0.0, float(i[ziel]) + (float(neu) - self._heute(key)) * n_miner)
            elif art == "set":
                i[ziel] = float(neu)
            elif art == "set100":
                i[ziel] = float(neu) * 100
            elif art == "bool":
                i[ziel] = bool(float(neu)) and (ziel != "kamin_stop" or bool(self.c.cfg("kamin_aktiv")))
        return i

    def _lauf(self, aend: dict[str, float] | None, referenz: list[float] | None) -> dict[str, Any]:
        from .controller import decide

        c = self.c
        n_miner = max(1, len(c.miners()))
        liter = float(c.cfg("puffer_liter") or 0) or 800.0
        kap_k = liter * 1.163 / 1000  # kWh je K
        anteil = float(c.cfg("wasseranteil") or 90) / 100
        hb = ww = False
        offset = 0.0
        werte, sum_ = [], {"h": 0.0, "kwh": 0.0, "pv": 0.0, "netz": 0.0, "eur_mining": 0.0, "eur_netz": 0.0, "waerme": 0.0, "eur_waerme": 0.0, "offset": 0.0}
        for idx, s in enumerate(self.snaps):
            i = _zurueck({k: v for k, v in s.items() if not k.startswith("_")})
            if idx == 0:
                hb, ww = bool(s.get("_hb")), bool(s.get("_ww"))
            if aend:
                i = self._anwenden(i, aend, n_miner)
                for k in ("oben", "unten"):
                    if i.get(k) is not None:
                        i[k] = float(i[k]) + offset
            try:
                d = decide(i, hb, ww)
            except Exception:  # noqa: BLE001
                werte.append(0.0)
                continue
            hb, ww = bool(d.get("heizbedarf")), bool(d.get("ww"))
            w = float(d.get("watt") or 0)
            werte.append(w)
            kwh = w / 1000 * DT_H
            pv_w = max(0.0, float(i.get("pv") or 0)) if i.get("pv") is not None else 0.0
            pv_kwh = min(w, pv_w) / 1000 * DT_H
            netz_kwh = kwh - pv_kwh
            preis = s.get("_preis")
            preis = float(preis) if preis is not None else 0.3
            kuehler = bool(i.get("kuehler"))
            waerme = 0.0 if kuehler else kwh * anteil
            sum_["h"] += DT_H if w > 0 else 0
            sum_["kwh"] += kwh
            sum_["pv"] += pv_kwh
            sum_["netz"] += netz_kwh
            sum_["eur_mining"] += kwh * float(i.get("mining_ct") or 0) / 100
            sum_["eur_netz"] += netz_kwh * preis
            sum_["waerme"] += waerme
            sum_["eur_waerme"] += waerme * float(s.get("_waerme") or 0)
            if aend and referenz is not None and not kuehler:
                # Mehr/weniger Wärme als im Vergleichslauf → Puffer wärmer/kälter; Verluste gleichen langsam aus
                offset += (w - referenz[idx]) / 1000 * DT_H * anteil / kap_k
                offset *= 0.98 ** DT_H
                offset = max(-15.0, min(15.0, offset))
                sum_["offset"] += offset
        sum_["eur"] = sum_["eur_mining"] - sum_["eur_netz"] + sum_["eur_waerme"]
        return {"werte": werte, **{k: round(v, 2) for k, v in sum_.items()}}

    def rechnen(self, aend: dict[str, Any]) -> dict[str, Any]:
        aend = {k: float(v) for k, v in (aend or {}).items() if k in VORSCHAU and v is not None and str(v) != ""}
        h = self.stunden()
        if not aend:
            return {"ok": False, "grund": "Für diese Einstellung gibt es keine Vorschau.", "stunden": h}
        if h < 12:
            return {"ok": False, "grund": f"Noch zu wenig aufgezeichnet ({h:.0f} h). Die Vorschau braucht mindestens 12 Stunden Automatikbetrieb – nach 7 Tagen ist sie am aussagekräftigsten.", "stunden": h}
        alt = self._lauf(None, None)
        neu = self._lauf(aend, alt["werte"])
        diff = {k: round(neu[k] - alt[k], 2) for k in ("h", "kwh", "pv", "netz", "eur_mining", "eur_netz", "waerme", "eur_waerme", "eur")}
        n = max(1, len(self.snaps))
        aenderungen = [{"key": k, "label": VORSCHAU[k][3], "einheit": VORSCHAU[k][4], "heute": self._heute(k), "neu": v} for k, v in aend.items()]
        return {
            "ok": True, "stunden": h, "tage": round(h / 24, 1), "aenderungen": aenderungen,
            "alt": {k: v for k, v in alt.items() if k != "werte"}, "neu": {k: v for k, v in neu.items() if k != "werte"},
            "diff": diff, "puffer_k": round(neu["offset"] / n, 1),
            "verlauf": {"alt": alt["werte"][-144:], "neu": neu["werte"][-144:]},
            "hinweis": "Geschätzt mit der echten Regel und den aufgezeichneten Werten; der Puffer ist vereinfacht nachgerechnet. Kamin, Öl und Wärmepumpe reagieren in Wirklichkeit mit.",
        }
