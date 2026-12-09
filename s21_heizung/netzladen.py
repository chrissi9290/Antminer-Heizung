"""Hausspeicher günstig aus dem Netz laden, wenn morgen wenig Sonne kommt (dynamischer Tarif)."""

from __future__ import annotations

import math
from datetime import datetime, timedelta
from typing import Any


def planen(preise: dict[datetime, float], jetzt: datetime, soc: float | None, kap_kwh: float, cfg: dict[str, Any], pv_morgen: float | None) -> dict[str, Any]:
    """Günstigste Stunden bis zur Uhrzeit „bis“ wählen. Ergebnis: {stunden, grund, brauch_kwh, preis_ct, vergleich_ct}."""
    out: dict[str, Any] = {"stunden": [], "grund": "", "brauch_kwh": 0.0, "preis_ct": None, "vergleich_ct": None}
    if soc is None:
        out["grund"] = "Kein Ladestand vom Speicher"
        return out
    if not preise:
        out["grund"] = "Keine stündlichen Strompreise (dynamischer Tarif nötig)"
        return out
    grenze = float(cfg.get("netzladen_pv_grenze") or 12)
    if pv_morgen is not None and pv_morgen >= grenze:
        out["grund"] = f"Morgen genug Sonne ({pv_morgen:.0f} kWh)".replace(".", ",")
        return out
    ziel = float(cfg.get("netzladen_ziel_soc") or 80)
    brauch = max(0.0, (ziel - soc) / 100 * kap_kwh)
    out["brauch_kwh"] = round(brauch, 1)
    if brauch < 0.3:
        out["grund"] = f"Speicher hat schon {soc:.0f} %"
        return out
    eta = max(0.5, min(1.0, float(cfg.get("netzladen_wirkungsgrad") or 85) / 100))
    kw = max(0.3, float(cfg.get("netzladen_leistung_w") or 3000) / 1000)
    n = math.ceil(brauch / (kw * eta))
    bis_h = int(float(cfg.get("netzladen_bis_uhr") or 7))
    stunde = jetzt.replace(minute=0, second=0, microsecond=0)
    bis = stunde.replace(hour=bis_h)
    if bis <= stunde:
        bis += timedelta(days=1)
    fenster = sorted((t, p) for t, p in preise.items() if stunde <= t < bis)
    if not fenster:
        out["grund"] = "Für die Nacht gibt es noch keine Preise"
        return out
    # Vergleich: was der Strom in den teuren Stunden danach kostet (Tag bis 22 Uhr)
    danach = [p for t, p in preise.items() if bis <= t < bis.replace(hour=22)]
    if not danach:
        danach = sorted((p for _t, p in fenster), reverse=True)[:4]
    teuer = sorted(danach, reverse=True)[: max(3, len(danach) // 2)]
    vergleich = sum(teuer) / len(teuer)
    max_p = float(cfg.get("netzladen_max_ct") or 25) / 100
    spread = float(cfg.get("netzladen_spread_ct") or 6) / 100
    guenstig = [(t, p) for t, p in sorted(fenster, key=lambda x: x[1]) if p <= max_p and p / eta + spread <= vergleich][:n]
    out["vergleich_ct"] = round(vergleich * 100, 1)
    if not guenstig:
        out["grund"] = f"Lohnt nicht – keine Stunde unter {max_p * 100:.0f} ct und {spread * 100:.0f} ct billiger als später ({vergleich * 100:.0f} ct)".replace(".", ",")
        return out
    out["stunden"] = sorted(t for t, _p in guenstig)
    out["preis_ct"] = round(sum(p for _t, p in guenstig) / len(guenstig) * 100, 1)
    out["grund"] = f"{len(guenstig)} h laden zu Ø {out['preis_ct']:.1f} ct statt {vergleich * 100:.1f} ct".replace(".", ",")
    return out
