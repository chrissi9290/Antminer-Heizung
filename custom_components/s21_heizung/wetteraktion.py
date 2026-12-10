"""Wetterwarnung zum Haus: aus einer amtlichen Warnung (DWD über Bright Sky) passende Tipps und – wenn eingestellt –
Aktionen machen: Rollläden/Raffstores bei Sturm hoch, bei Hitze tagsüber zu, Speicher vor Gewitter füllen (das macht
die Notstrom-Reserve), Frostschutz-Hinweise.
"""

from __future__ import annotations

from typing import Any

STUFE = {"minor": 1, "moderate": 2, "severe": 3, "extreme": 4}

ARTEN: list[tuple[str, tuple[str, ...], str, list[str]]] = [
    ("sturm", ("sturm", "orkan", "böen", "boeen", "wind"), "🌪️", [
        "Markisen einfahren, Gartenmöbel und Trampolin sichern",
        "Raffstores/Jalousien hochfahren – bei Sturm reißen sonst die Lamellen",
        "Auto nicht unter Bäume stellen",
    ]),
    ("gewitter", ("gewitter", "blitz", "hagel"), "⛈️", [
        "Hausspeicher wird vorsorglich gefüllt (Notstrom-Reserve), falls der Strom ausfällt",
        "Empfindliche Geräte (PC, Miner-Steuerung) notfalls vom Netz",
        "Bei Hagel: Auto in die Garage, Markisen ein",
    ]),
    ("regen", ("starkregen", "dauerregen", "hochwasser", "unwetter"), "🌧️", [
        "Kellerfenster und Lichtschächte prüfen, Rückstauklappe zu",
        "Hebeanlage/Pumpe im Keller kontrollieren",
    ]),
    ("frost", ("frost", "glätte", "glaette", "glatteis", "schnee", "eis"), "🥶", [
        "Außenwasserhähne abstellen, Leitungen in Garage/Keller schützen",
        "Miner-Kühlkreis: Frostschutz bzw. Mindesttemperatur prüfen",
        "Morgens mehr Zeit einplanen, Auto vorheizen",
    ]),
    ("hitze", ("hitze", "uv"), "🥵", [
        "Tagsüber Rollläden auf der Sonnenseite schließen, nachts lüften",
        "Miner läuft heiß – Kühlung und Abwärme prüfen",
        "Viel trinken, Haustiere im Schatten",
    ]),
]


def einordnen(w: dict[str, Any]) -> tuple[str, str, list[str]] | None:
    text = f"{w.get('art') or ''} {w.get('titel') or ''}".lower()
    for art, worte, icon, tipps in ARTEN:
        if any(x in text for x in worte):
            return art, icon, tipps
    return None


def planen(warnungen: list[dict[str, Any]], cfg: dict[str, Any], gemeldet: set[str]) -> list[dict[str, Any]]:
    """→ Liste neuer Meldungen: {id, art, titel, text, auf: [covers], zu: [covers]}. Reine Funktion."""
    ab = STUFE.get(str(cfg.get("wetter_aktion_ab") or "moderate"), 2)
    auf_sturm = [x for x in str(cfg.get("wetter_sturm_hoch") or "").replace(",", " ").split() if x.startswith("cover.")]
    zu_hitze = [x for x in str(cfg.get("wetter_hitze_zu") or "").replace(",", " ").split() if x.startswith("cover.")]
    out = []
    for w in warnungen or []:
        wid = str(w.get("id") or "")
        if not wid or wid in gemeldet or STUFE.get(str(w.get("stufe") or "").lower(), 0) < ab:
            continue
        e = einordnen(w)
        if e is None:
            continue
        art, icon, tipps = e
        auf = auf_sturm if art == "sturm" else []
        zu = zu_hitze if art == "hitze" else []
        tun = []
        if auf:
            tun.append(f"{len(auf)} Rollläden/Raffstores fahren hoch")
        if zu:
            tun.append(f"{len(zu)} Rollläden schließen")
        out.append({
            "id": wid, "art": art,
            "titel": f"{icon} {w.get('titel') or w.get('art') or 'Wetterwarnung'}",
            "text": " · ".join(tun + tipps[:3]),
            "auf": auf, "zu": zu,
        })
    return out
