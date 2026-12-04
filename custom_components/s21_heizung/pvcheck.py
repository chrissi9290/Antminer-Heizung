"""PV-Fehlererkennung: Ist gegen Prognose je Tag, Vergleich zweier Wechselrichter, Ausfall am Tag."""

from __future__ import annotations

from statistics import median
from typing import Any


def bewerten(tage: list[dict[str, Any]], grenze_pct: float = 65.0) -> dict[str, Any]:
    """Tageswerte prüfen. tage: [{d, ist, ist1, ist2, prog}] (älteste zuerst)."""
    out: dict[str, Any] = {"status": "ok", "text": "", "ratio_ueblich": None, "anteil2_ueblich": None, "letzte": []}
    gueltig = [t for t in tage if (t.get("prog") or 0) >= 2 and t.get("ist") is not None]
    ratios = [t["ist"] / t["prog"] for t in gueltig]
    out["letzte"] = [{"d": t["d"], "ist": round(t["ist"], 1), "prog": round(t["prog"], 1), "pct": round(t["ist"] / t["prog"] * 100)} for t in gueltig[-14:]]
    if len(ratios) >= 7:
        basis = median(ratios[-30:-3] if len(ratios) > 10 else ratios)
        out["ratio_ueblich"] = round(basis * 100)
        letzte = ratios[-3:]
        if len(letzte) == 3 and basis > 0 and all(r < basis * grenze_pct / 100 for r in letzte):
            pct = sum(letzte) / 3 / basis * 100
            out["status"] = "warn"
            out["text"] = f"PV liefert seit 3 Tagen nur etwa {pct:.0f} % des Üblichen (gemessen an der Prognose)"
    zwei = [t for t in tage if (t.get("ist1") or 0) + (t.get("ist2") or 0) >= 3 and t.get("ist2") is not None]
    if len(zwei) >= 7:
        anteile = [t["ist2"] / (t["ist1"] + t["ist2"]) for t in zwei]
        basis2 = median(anteile[-30:-2] if len(anteile) > 9 else anteile)
        out["anteil2_ueblich"] = round(basis2 * 100)
        if basis2 > 0.05:
            l2 = anteile[-2:]
            if all(abs(a - basis2) > 0.4 * basis2 for a in l2):
                schwach = 2 if l2[-1] < basis2 else 1
                out["status"] = "warn"
                out["text"] = (out["text"] + " · " if out["text"] else "") + f"Wechselrichter {schwach} liefert seit 2 Tagen deutlich weniger als sonst ({l2[-1] * 100:.0f} % statt {basis2 * 100:.0f} % Anteil bei WR 2)"
    return out


class PvCheck:
    def __init__(self, data: dict[str, Any] | None) -> None:
        d = data or {}
        self.tage: list[dict[str, Any]] = list(d.get("tage") or [])[-60:]
        self.heute: dict[str, Any] = dict(d.get("heute") or {})
        self.bericht: dict[str, Any] = {}
        self.geaendert = False
        self._null_seit: dict[str, float] = {}
        self._gemeldet: dict[str, str] = dict(d.get("gemeldet") or {})
        # Stundenprofil (Verschattung): je Uhrzeit erzeugt / Prognose in kWh, langsam vergessend
        st = d.get("stunden") or []
        self.stunden: list[list[float]] = [list(map(float, x)) for x in st] if len(st) == 24 else [[0.0, 0.0] for _ in range(24)]
        # Monate (Verschmutzung, Alterung): erzeugt / Prognose je Monat
        self.monate: dict[str, list[float]] = {k: list(map(float, v)) for k, v in (d.get("monate") or {}).items()}

    def daten(self) -> dict[str, Any]:
        return {"tage": self.tage[-60:], "heute": self.heute, "gemeldet": self._gemeldet, "stunden": [[round(a, 3), round(b, 3)] for a, b in self.stunden],
                "monate": dict(sorted(self.monate.items())[-48:])}

    def tick(self, tag: str, stunde: int, sek: float, pv1: float | None, pv2: float | None, prog_heute: float | None, prog_jetzt: float | None, sonne: bool, mono: float, grenze: float = 65.0) -> list[tuple[str, str]]:
        """Alle 15 s. Gibt zu sendende Meldungen [(art, text)] zurück."""
        meld: list[tuple[str, str]] = []
        if self.heute.get("d") != tag:
            if self.heute.get("d"):
                self.tage.append({k: self.heute.get(k) for k in ("d", "ist", "ist1", "ist2", "prog")})
                self.tage = self.tage[-60:]
                if (self.heute.get("prog") or 0) >= 2 and self.heute.get("ist") is not None:
                    m = self.monate.setdefault(str(self.heute["d"])[:7], [0.0, 0.0])
                    m[0] += float(self.heute["ist"])
                    m[1] += float(self.heute["prog"])
                # Stundenprofil: ältere Tage zählen jeden Tag etwas weniger (≈ letzte 4–6 Wochen)
                self.stunden = [[a * 0.97, b * 0.97] for a, b in self.stunden]
            self.heute = {"d": tag, "ist": 0.0, "ist1": 0.0, "ist2": None if pv2 is None else 0.0, "prog": None}
            self.geaendert = True
        h = sek / 3600
        if pv1 is not None:
            self.heute["ist1"] = (self.heute.get("ist1") or 0.0) + max(0.0, pv1) / 1000 * h
        if pv2 is not None:
            self.heute["ist2"] = (self.heute.get("ist2") or 0.0) + max(0.0, pv2) / 1000 * h
        self.heute["ist"] = (self.heute.get("ist1") or 0.0) + (self.heute.get("ist2") or 0.0)
        if prog_jetzt is not None and 0 <= stunde < 24 and (pv1 is not None or pv2 is not None) and prog_jetzt >= 0:
            self.stunden[stunde][0] += max(0.0, (pv1 or 0.0) + (pv2 or 0.0)) / 1000 * h
            self.stunden[stunde][1] += max(0.0, prog_jetzt) / 1000 * h
        if prog_heute is not None and prog_heute > 0 and 5 <= stunde <= 11:
            self.heute["prog"] = max(float(self.heute.get("prog") or 0), prog_heute)
        # Ausfall am Tag: Prognose sagt Sonne, Wechselrichter liefert 30 min nichts
        if sonne and 10 <= stunde <= 15:
            erwartet = (prog_jetzt or 0) >= 1500 or (prog_heute or 0) >= 8
            for name, w, andere in (("1", pv1, pv2), ("2", pv2, pv1)):
                if w is None:
                    continue
                tot = w < 20 and (erwartet or (andere is not None and andere > 800))
                if tot:
                    seit = self._null_seit.setdefault(name, mono)
                    if mono - seit > 1800 and self._gemeldet.get(f"null{name}") != tag:
                        self._gemeldet[f"null{name}"] = tag
                        wr = f"Wechselrichter {name}" if pv2 is not None else "Die PV-Anlage"
                        meld.append((f"pv_null{name}", f"{wr} liefert seit 30 Minuten keinen Strom, obwohl Sonne erwartet wird. Wechselrichter, Sicherung und WLAN prüfen."))
                else:
                    self._null_seit.pop(name, None)
        # Tagesauswertung abends einmal
        if stunde >= 21 and self._gemeldet.get("abend") != tag:
            self._gemeldet["abend"] = tag
            alle = [*self.tage, {k: self.heute.get(k) for k in ("d", "ist", "ist1", "ist2", "prog")}]
            self.bericht = bewerten(alle, grenze)
            if self.bericht["status"] == "warn" and self._gemeldet.get("warn_woche", "") < tag:
                # höchstens einmal pro Woche
                from datetime import date, timedelta

                self._gemeldet["warn_woche"] = (date.fromisoformat(tag) + timedelta(days=6)).isoformat()
                meld.append(("pv_schwach", self.bericht["text"] + ". Möglich: Verschmutzung, Schnee, Verschattung, Defekt an Modul oder Wechselrichter."))
            self.geaendert = True
        return meld

    def anzeige(self, grenze: float) -> dict[str, Any]:
        alle = [*self.tage, {k: self.heute.get(k) for k in ("d", "ist", "ist1", "ist2", "prog")}]
        b = bewerten([t for t in alle if t.get("d")], grenze)
        b["heute"] = {k: (round(v, 2) if isinstance(v, float) else v) for k, v in self.heute.items()}
        b.update(profil(self.stunden))
        b.update(monatstrend(self.monate))
        return b


def profil(stunden: list[list[float]]) -> dict[str, Any]:
    """Je Uhrzeit: erzeugt im Verhältnis zur Prognose. Deutlich schwächere Stunden deuten auf Verschattung."""
    gesamt_prog = sum(b for _a, b in stunden)
    out: dict[str, Any] = {"profil": [], "profil_text": ""}
    if gesamt_prog < 20:
        return out
    werte = []
    for h, (a, b) in enumerate(stunden):
        if b >= gesamt_prog * 0.02:
            werte.append((h, a / b))
    out["profil"] = [{"h": h, "pct": round(r * 100)} for h, r in werte]
    if len(werte) < 5:
        return out
    basis = median(r for _h, r in werte)
    schwach = [h for h, r in werte if basis > 0 and r < basis * 0.6]
    if schwach:
        # zusammenhängende Bereiche
        bereiche: list[list[int]] = []
        for h in schwach:
            if bereiche and h == bereiche[-1][-1] + 1:
                bereiche[-1].append(h)
            else:
                bereiche.append([h])
        teile = [f"{x[0]}–{x[-1] + 1} Uhr" for x in bereiche]
        pct = round(sum(r for h, r in werte if h in schwach) / len(schwach) / basis * 100)
        out["profil_text"] = f"{' und '.join(teile)} liefert die Anlage nur etwa {pct} % des Üblichen – Verschattung (Baum, Gebäude, Schnee) oder die Ausrichtung in der Prognose prüfen."
        out["profil_schwach"] = schwach
    return out


def monatstrend(monate: dict[str, list[float]]) -> dict[str, Any]:
    """Verhältnis erzeugt/Prognose je Monat und Vergleich mit dem Vorjahresmonat (Verschmutzung, Alterung)."""
    liste = [{"monat": k, "pct": round(v[0] / v[1] * 100), "ist": round(v[0]), "prog": round(v[1])} for k, v in sorted(monate.items()) if v[1] >= 15]
    out: dict[str, Any] = {"monate": liste[-13:], "trend_text": ""}
    vergleiche = []
    for m in liste[-3:]:
        j, mo = m["monat"].split("-")
        vj = next((x for x in liste if x["monat"] == f"{int(j) - 1}-{mo}"), None)
        if vj and vj["pct"] > 0:
            vergleiche.append(m["pct"] / vj["pct"] - 1)
    if vergleiche:
        d = sum(vergleiche) / len(vergleiche) * 100
        out["trend_pct"] = round(d)
        if d <= -8:
            out["trend_text"] = f"Gegenüber dem Vorjahr liefert die Anlage im Verhältnis zur Prognose etwa {-d:.0f} % weniger – Verschmutzung (Pollen, Laub, Vogelkot) oder Alterung? Normal ist höchstens 0,5 % weniger pro Jahr."
        else:
            out["trend_text"] = f"Gegenüber dem Vorjahr {'+' if d >= 0 else ''}{d:.0f} % – unauffällig."
    return out
