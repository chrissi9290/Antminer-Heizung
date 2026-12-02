"""Miner-Wächter: meldet schleichende Defekte – Hashrate zu niedrig, keine Shares, Pool gewechselt."""

from __future__ import annotations

import time
from typing import Any

from .ertrag import hashrate_hs


def _f(v: Any, d: float) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return d


def hash_soll(watt: float, jth_ref: float | None) -> float | None:
    """Erwartete Hashrate (TH/s) bei dieser Leistung mit der gelernten Effizienz."""
    if not jth_ref or jth_ref <= 0 or watt <= 0:
        return None
    return watt / jth_ref


class Waechter:
    LERN_ALPHA = 0.02  # gelernte Effizienz passt sich langsam an

    def __init__(self, ctrl: Any) -> None:
        self.c = ctrl
        self.jth: dict[str, float] = {}  # gelernte J/TH je großem Miner
        self.niedrig_seit: dict[str, float] = {}
        self.ok_seit: dict[str, float] = {}
        self.shares: dict[str, tuple[int, float]] = {}  # kleine Miner: (Anzahl, seit)
        self.pool: dict[str, str] = {}
        self.pool_gesetzt: dict[str, float] = {}
        self.meldungen: dict[str, dict[str, Any]] = {}
        self._gemeldet: set[str] = set()

    def laden(self, d: dict[str, Any] | None) -> None:
        d = d or {}
        self.jth = {str(k): float(v) for k, v in (d.get("jth") or {}).items() if isinstance(v, (int, float)) and 5 < v < 80}
        self.pool = {str(k): str(v) for k, v in (d.get("pool") or {}).items()}

    def daten(self) -> dict[str, Any]:
        return {"jth": self.jth, "pool": self.pool}

    def _cfg(self, k: str, d: float) -> float:
        return _f(self.c.cfg(k), d)

    def _melden(self, key: str, titel: str, text: str) -> None:
        self.meldungen[key] = {"titel": titel, "text": text, "seit": time.time()}
        if key in self._gemeldet:
            return
        self._gemeldet.add(key)
        n = getattr(self.c, "notifier", None)
        if n and self._cfg("waechter_push", 1):
            n._send("waechter", titel, text, [], force=True)

    def _ok(self, key: str) -> None:
        self.meldungen.pop(key, None)
        self._gemeldet.discard(key)

    def pool_wurde_gesetzt(self, kid: str) -> None:
        """Die Integration hat den Pool selbst geändert – kein Alarm."""
        self.pool_gesetzt[kid] = time.monotonic()

    # ------------------------------------------------------------ große Miner
    def _gross(self, jetzt: float) -> None:
        c = self.c
        pct = self._cfg("waechter_pct", 80) / 100
        dauer = self._cfg("waechter_min", 15) * 60
        for m in c.miners():
            nr = m["nr"]
            key = f"hash_{nr}"
            watt = c.miner_power(m)
            if watt < 500 or c.busy():
                self.niedrig_seit.pop(nr, None)
                continue
            ths = hashrate_hs(c.f(m["hashrate"]), c.attr(m["hashrate"], "unit_of_measurement")) / 1e12 if c.ent(m["hashrate"]) else None
            if ths is None:
                continue
            soll = hash_soll(watt, self.jth.get(nr))
            if soll is None:
                # erst lernen: plausible Effizienz übernehmen
                if ths > 0 and 5 < watt / ths < 80:
                    self.jth[nr] = watt / ths
                continue
            if ths >= soll * pct:
                self.niedrig_seit.pop(nr, None)
                if ths > 0 and abs(watt / ths - self.jth[nr]) / self.jth[nr] < 0.15:
                    self.jth[nr] += self.LERN_ALPHA * (watt / ths - self.jth[nr])
                self.ok_seit.setdefault(nr, jetzt)
                if jetzt - self.ok_seit[nr] >= 600:
                    self._ok(key)
                continue
            self.ok_seit.pop(nr, None)
            seit = self.niedrig_seit.setdefault(nr, jetzt)
            if jetzt - seit >= dauer:
                name = f"Miner {nr}" if len(c.miners()) > 1 else "Der Miner"
                self._melden(
                    key,
                    f"⚠️ {name}: Hashrate zu niedrig",
                    f"{name} liefert seit {int((jetzt - seit) / 60)} min nur {ths:.0f} TH/s statt ca. {soll:.0f} TH/s "
                    f"bei {watt:.0f} W ({ths / soll * 100:.0f} %). Hashboard, Kühlung oder Pool prüfen.",
                )

    # ------------------------------------------------------------ kleine Miner
    def _klein(self, jetzt: float) -> None:
        km = getattr(self.c, "km", None)
        if not km:
            return
        dauer = self._cfg("waechter_shares_min", 30) * 60
        for m in km.cfg()["liste"] if hasattr(km, "cfg") else []:
            kid = m["id"]
            a = (km.api or {}).get(kid) or {}
            if not a.get("ok"):
                continue
            # Pool gewechselt?
            pool = f"{a.get('pool') or ''}|{a.get('pool_user') or ''}"
            alt = self.pool.get(kid)
            if pool.strip("|") and alt != pool:
                if alt and jetzt - self.pool_gesetzt.get(kid, -1e9) > 900:
                    self._melden(f"pool_{kid}", f"🔀 {m['name']}: Pool geändert", f"Neu: {a.get('pool') or '?'} ({(a.get('pool_user') or '')[:40]}). Warst du das? Sonst Gerät prüfen (Passwort / Firmware).")
                self.pool[kid] = pool
                self.c.save()
            # Shares stehen still?
            laeuft = not a.get("paused") and _f(a.get("hash_gh"), 0) > 0
            n = int(_f(a.get("shares"), 0))
            alt_n, seit = self.shares.get(kid, (n, jetzt))
            if not laeuft or n != alt_n or n < alt_n:
                self.shares[kid] = (n, jetzt)
                if n != alt_n:
                    self._ok(f"shares_{kid}")
                continue
            self.shares[kid] = (alt_n, seit)
            if jetzt - seit >= dauer:
                self._melden(f"shares_{kid}", f"⚠️ {m['name']}: keine Shares", f"Seit {int((jetzt - seit) / 60)} min hat der Pool keinen Share angenommen, obwohl {m['name']} rechnet. Pool-Verbindung prüfen.")

    def tick(self) -> None:
        if not self._cfg("waechter_aktiv", 1) or self.c.test_laeuft():
            return
        jetzt = time.monotonic()
        try:
            self._gross(jetzt)
        except Exception:  # noqa: BLE001
            pass
        try:
            self._klein(jetzt)
        except Exception:  # noqa: BLE001
            pass

    def anzeige(self) -> dict[str, Any]:
        return {"meldungen": list(self.meldungen.values()), "jth": {k: round(v, 2) for k, v in self.jth.items()}}
