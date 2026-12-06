"""Was kostet eine kWh Wärme – je Heizung, bei der aktuellen Außentemperatur?

Alle Heizungen, die du unter „Lohnt sich das?“ auswählst (oder – ohne Auswahl – alle, die eingerichtet sind), werden
gleich gerechnet: Preis des Brennstoffs bzw. Stroms ÷ (Wirkungsgrad bzw. COP).

- Wärmepumpe: COP aus deinen Messungen je Außentemperatur (sobald genug gelernt), sonst aus dem Datenblatt
  (COP bei A2/W35 und A7/W35) – mit Korrektur für den Vorlauf. Strompreis: eigener WP-Tarif oder Hausstrom
  (mit dynamischem Tarif der Preis der Stunde); Sonnenstrom kostet nur die entgangene Einspeisevergütung.
- Miner: Strompreis minus Bitcoin-Ertrag, geteilt durch den Anteil der Wärme, der im Wasser ankommt.
- Heizstab: Strompreis (Wirkungsgrad ≈ 100 %).
- Öl, Gas, Pellets, Holz, Fernwärme: Preis ÷ (Heizwert × Wirkungsgrad).
"""

from __future__ import annotations

from typing import Any, Callable

QUELLEN = {
    "wp": ("♨️", "Wärmepumpe"), "miner": ("⛏️", "Miner"), "oel": ("🛢️", "Öl"), "gas": ("🔥", "Gas"),
    "pellets": ("🌾", "Pellets"), "holz": ("🪵", "Holz / Kamin"), "fernwaerme": ("🏭", "Fernwärme"), "heizstab": ("⚡", "Heizstab"),
}


def _f(v: Any, d: float = 0.0) -> float:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return d
    return x if x == x and x > 0 else d


def vorhanden(cfg: dict[str, Any], hat: Callable[[str], bool]) -> list[str]:
    """Welche Heizungen sind eingerichtet? hat(rolle) prüft, ob eine Entität zugeordnet ist."""
    k = str(cfg.get("kessel") or "")
    out: list[str] = []
    if k == "wp" or _f(cfg.get("wp_puffer")) or cfg.get("wp_sg_aktiv") or hat("wp_leistung") or hat("wp_sg1") or cfg.get("_wp_direkt"):
        out.append("wp")
    if _f(cfg.get("hat_miner"), 1) and cfg.get("_miner"):
        out.append("miner")
    if k == "oel" or (k in ("", "oel") and cfg.get("oel_aktiv")):
        out.append("oel")
    if k == "gas":
        out.append("gas")
    if k == "pellets":
        out.append("pellets")
    if k == "fernwaerme":
        out.append("fernwaerme")
    if cfg.get("kamin_aktiv"):
        out.append("holz")
    if hat("heizstab") or hat("heizstab_schalter"):
        out.append("heizstab")
    return out


def auswahl(cfg: dict[str, Any], hat: Callable[[str], bool]) -> list[str]:
    gew = [x for x in (cfg.get("hk_vergleich") or []) if x in QUELLEN]
    return gew or vorhanden(cfg, hat)


def kosten(cfg: dict[str, Any], quellen: list[str], strom_ct: float, aussen: float | None, cop: Callable[[float], tuple[float, str]] | None,
           mining_ct: float | None = None, pv_anteil: float = 0.0, einsp_ct: float = 8.0) -> list[dict[str, Any]]:
    """Kosten je kWh Wärme (ct) für jede gewählte Heizung, günstigste zuerst."""
    out = []
    misch = strom_ct * (1 - pv_anteil) + einsp_ct * pv_anteil
    for q in quellen:
        icon, name = QUELLEN[q]
        e: dict[str, Any] = {"id": q, "icon": icon, "name": name, "ct": None, "detail": "", "fehlt": ""}
        if q == "wp":
            art = str(cfg.get("wp_preis_art") or ("tarif" if _f(cfg.get("wp_strompreis")) else "haus"))
            wp_strom = _f(cfg.get("wp_strompreis"), 0.28) * 100 if art == "tarif" else misch
            if aussen is None:
                c, quelle = _f(cfg.get("wp_jaz"), 3.5), "Jahresarbeitszahl"
                e["fehlt"] = "Keine Außentemperatur – Sensor zuordnen oder Wetter-Ort wählen, dann rechnet der COP je Temperatur."
            elif cop:
                c, quelle = cop(aussen)
            else:
                c, quelle = _f(cfg.get("wp_jaz"), 3.5), "Jahresarbeitszahl"
            if quelle == "Datenblatt" and not cfg.get("_cop_eingetragen"):
                e["fehlt"] = "COP aus Standardwerten – trag die COP-Werte deiner Wärmepumpe (A2/W35, A7/W35) ein oder ordne Strom- und Wärmezähler zu, dann lernt sie selbst."
            e.update(ct=wp_strom / max(1.0, c), cop=round(c, 2), cop_quelle=quelle,
                     detail=f"COP {c:.1f} bei {aussen:.0f} °C ({quelle}) · Strom {wp_strom:.1f} ct".replace(".", ",") if aussen is not None else f"JAZ {c:.1f} · Strom {wp_strom:.1f} ct".replace(".", ","))
        elif q == "miner":
            anteil = _f(cfg.get("wasseranteil"), 90) / 100
            if mining_ct is None:
                e["fehlt"] = "Bitcoin-Daten werden noch geladen."
            else:
                e.update(ct=(misch - mining_ct) / anteil, detail=f"Strom {misch:.1f} ct − Bitcoin {mining_ct:.1f} ct, {anteil * 100:.0f} % als Wärme".replace(".", ","))
        elif q == "heizstab":
            e.update(ct=misch, detail=f"Strom {misch:.1f} ct, Wirkungsgrad ≈ 100 %".replace(".", ","))
        elif q == "oel":
            p, hw, wg = _f(cfg.get("oelpreis"), 1.1), _f(cfg.get("oel_kwh_liter"), 10), _f(cfg.get("kesselwirkungsgrad"), 85)
            e.update(ct=p / (hw * wg / 100) * 100, detail=f"{p:.2f} €/l · {wg:.0f} % Wirkungsgrad".replace(".", ","))
        elif q == "gas":
            p, wg = _f(cfg.get("gaspreis"), 0.12), _f(cfg.get("gas_wirkungsgrad"), 95)
            e.update(ct=p / (wg / 100) * 100, detail=f"{p * 100:.1f} ct/kWh · {wg:.0f} % Wirkungsgrad".replace(".", ","))
        elif q == "pellets":
            p, hw, wg = _f(cfg.get("pelletpreis"), 0.35), _f(cfg.get("pellet_kwh_kg"), 4.8), _f(cfg.get("pellet_wirkungsgrad"), 90)
            e.update(ct=p / (hw * wg / 100) * 100, detail=f"{p:.2f} €/kg · {wg:.0f} % Wirkungsgrad".replace(".", ","))
        elif q == "holz":
            p, hw, wg = _f(cfg.get("holzpreis_rm"), 80), _f(cfg.get("holz_kwh_rm"), 2100), _f(cfg.get("kamin_wirkungsgrad"), 75)
            e.update(ct=p / (hw * wg / 100) * 100, detail=f"{p:.0f} €/Raummeter · {wg:.0f} % Wirkungsgrad".replace(".", ","))
        elif q == "fernwaerme":
            p = _f(cfg.get("fw_preis"), 0.15)
            e.update(ct=p * 100, detail=f"{p * 100:.1f} ct/kWh Arbeitspreis".replace(".", ","))
        if e["ct"] is not None:
            e["ct"] = round(e["ct"], 2)
        out.append(e)
    out.sort(key=lambda x: (x["ct"] is None, x["ct"] if x["ct"] is not None else 0))
    if out and out[0]["ct"] is not None:
        out[0]["guenstigste"] = True
    return out


def wp_grenze(cfg: dict[str, Any], cop_wert: float, andere_ct: float) -> float:
    """Bis zu welchem Strompreis (ct) ist die Wärmepumpe günstiger als die günstigste andere Heizung?"""
    return round(andere_ct * max(1.0, cop_wert), 1)
