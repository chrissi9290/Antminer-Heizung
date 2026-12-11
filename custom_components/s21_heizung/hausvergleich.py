"""Version 8: Vergleich mit Richtwerten, Rezepte (Einstellungs-Vorlagen) und selbstlernende Fehlerdiagnose.

Alles rechnet lokal – es werden keine Daten verschickt. Die Richtwerte sind typische Werte für Einfamilienhäuser in
Deutschland (eingebaut, ohne Server); sie geben eine Einordnung, keine Bewertung auf die Kommastelle.
"""

from __future__ import annotations

import json
import re
import statistics
from typing import Any

# ---------------------------------------------------------------- 60 · Richtwerte
# Anteil des PV-Jahresertrags je Monat in Deutschland (%), Summe 100
PV_MONAT = (2.5, 4.5, 8.0, 11.0, 13.0, 13.5, 13.5, 12.0, 9.0, 6.5, 3.5, 2.5)
PV_JAHR_KWH_KWP = 950.0
# mittlere Tagestemperatur je Monat in Deutschland (°C) – für den Jahres-Heizbedarf aus dem gelernten Hausmodell
TEMP_MONAT = (1.0, 2.0, 5.0, 9.0, 13.0, 16.0, 18.0, 18.0, 14.0, 10.0, 5.0, 2.0)
TAGE_MONAT = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)


def _stufe(wert: float, gut: float, mittel: float, hoch_ist_gut: bool = True) -> str:
    if hoch_ist_gut:
        return "gut" if wert >= gut else "mittel" if wert >= mittel else "schlecht"
    return "gut" if wert <= gut else "mittel" if wert <= mittel else "schlecht"


def heizbedarf_jahr(a: float, b: float, heizgrenze: float = 15.0) -> float:
    """Jahres-Heizwärme aus dem gelernten Modell kWh/Tag = a + b·Außen (nur an Heiztagen)."""
    s = 0.0
    for t, n in zip(TEMP_MONAT, TAGE_MONAT):
        if t < heizgrenze:
            s += max(0.0, a + b * t) * n
    return s


def richtwerte(d: dict[str, Any]) -> list[dict[str, Any]]:
    """d: autarkie_pct, eigenverbrauch_pct, hat_speicher, grundlast_w, pv_kwh_30, pv_soll_30, modell {a,b}, wohnflaeche,
    jth, jth_nenn, akku_laden_kwh, akku_entladen_kwh. Fehlende Werte werden übersprungen."""
    out: list[dict[str, Any]] = []
    sp = bool(d.get("hat_speicher"))
    if d.get("autarkie_pct") is not None:
        a = float(d["autarkie_pct"])
        g, m = (65, 45) if sp else (35, 25)
        out.append({"id": "autarkie", "name": "Autarkie (30 Tage)", "wert": round(a), "einheit": "%", "stufe": _stufe(a, g, m),
                    "richtwert": f"typisch {'60–75' if sp else '30–40'} % mit {'PV + Speicher' if sp else 'PV ohne Speicher'} (Jahresmittel)",
                    "tipp": "" if a >= g else "Große Verbraucher (WP, Miner, Waschmaschine) mehr in die Sonnenstunden legen – der Hausverstand plant das mit."})
    if d.get("eigenverbrauch_pct") is not None:
        e = float(d["eigenverbrauch_pct"])
        g, m = (60, 40) if sp else (35, 25)
        out.append({"id": "eigen", "name": "Eigenverbrauch (30 Tage)", "wert": round(e), "einheit": "%", "stufe": _stufe(e, g, m),
                    "richtwert": f"typisch {'60–80' if sp else '25–40'} %", "tipp": "" if e >= g else "Mehr Sonnenstrom selbst nutzen: Miner bei Überschuss, Warmwasser mit Sonne, Speicher früher laden."})
    if d.get("grundlast_w") is not None:
        w = float(d["grundlast_w"])
        out.append({"id": "grundlast", "name": "Grundlast nachts", "wert": round(w), "einheit": "W", "stufe": _stufe(w, 150, 300, False),
                    "richtwert": "sparsam < 150 W · üblich 150–300 W · hoch > 300 W",
                    "tipp": "" if w <= 150 else "Jedes Watt Dauerlast kostet etwa 2,60 € im Jahr (bei 30 ct). Standby-Geräte, alte Kühlgeräte, Pumpen prüfen – siehe Stromfresser."})
    if d.get("pv_kwh_30") is not None and d.get("pv_soll_30"):
        ist, soll = float(d["pv_kwh_30"]), float(d["pv_soll_30"])
        q = ist / soll * 100 if soll > 0 else 0
        out.append({"id": "pv", "name": "PV-Ertrag (30 Tage)", "wert": round(q), "einheit": "% vom Üblichen", "stufe": _stufe(q, 85, 65),
                    "richtwert": f"Deutschland ≈ {PV_JAHR_KWH_KWP:.0f} kWh je kWp und Jahr – für diese Wochen wären ≈ {soll:.0f} kWh üblich (gemessen {ist:.0f} kWh)",
                    "tipp": "" if q >= 85 else "Kann am Wetter liegen. Bleibt es dauerhaft niedrig: Verschattung, Verschmutzung, Wechselrichter-Fehler oder ein ausgefallener String."})
    mod = d.get("modell") or {}
    fl = float(d.get("wohnflaeche") or 0)
    if mod.get("b") is not None and mod.get("a") is not None:
        jahr = heizbedarf_jahr(float(mod["a"]), float(mod["b"]))
        if fl > 20:
            spez = jahr / fl
            out.append({"id": "heizung", "name": "Heizwärme je m²", "wert": round(spez), "einheit": "kWh/m²·a", "stufe": _stufe(spez, 75, 150, False),
                        "richtwert": "Neubau < 50 · saniert 50–100 · teilsaniert 100–150 · unsaniert > 150 kWh/m² im Jahr",
                        "tipp": "" if spez <= 75 else "Größte Hebel: Dach/oberste Geschossdecke dämmen, Fenster, Heizkurve senken, hydraulischer Abgleich."})
        else:
            out.append({"id": "heizung", "name": "Heizwärme im Jahr", "wert": round(jahr), "einheit": "kWh/a", "stufe": "info",
                        "richtwert": "Für den Vergleich je m² die Wohnfläche in den Einstellungen eintragen.", "tipp": ""})
    if d.get("jth"):
        j, n = float(d["jth"]), float(d.get("jth_nenn") or 16.0)
        out.append({"id": "miner", "name": "Miner-Effizienz", "wert": round(j, 1), "einheit": "J/TH", "stufe": _stufe(j, n * 1.08, n * 1.25, False),
                    "richtwert": f"S21 Hydro laut Hersteller ≈ {n:.0f} J/TH",
                    "tipp": "" if j <= n * 1.08 else "Sweet-Spot-Test laufen lassen, Kühlwasser-Temperatur und Lüfter/Pumpen prüfen."})
    lad, ent = d.get("akku_laden_kwh"), d.get("akku_entladen_kwh")
    if lad and ent and float(lad) > 20:
        eta = float(ent) / float(lad) * 100
        out.append({"id": "akku", "name": "Speicher-Wirkungsgrad", "wert": round(eta), "einheit": "%", "stufe": _stufe(eta, 85, 75),
                    "richtwert": "Lithium-Heimspeicher: 85–92 % hin und zurück",
                    "tipp": "" if eta >= 85 else "Viel Standby-Verbrauch des Speichers oder häufiges Laden mit kleiner Leistung. Werte über einen längeren Zeitraum ansehen."})
    return out


def grundlast_aus_verlauf(verlauf: list[Any], start_stunde: int) -> float | None:
    """Median der Haus-Leistung zwischen 2 und 5 Uhr (W). verlauf: [[pv, haus, preis], …] stündlich, erstes Element zu start_stunde."""
    werte = []
    for i, x in enumerate(verlauf):
        h = (start_stunde + i) % 24
        if 2 <= h < 5 and x and len(x) > 1 and x[1] is not None and float(x[1]) > 0:
            werte.append(float(x[1]) * 1000)
    return round(statistics.median(werte)) if len(werte) >= 6 else None


# ---------------------------------------------------------------- 61 · Rezepte
# Nie in ein Rezept: Zugangsdaten, Adressen, Kalender, Geräte-/Anlagendaten, Preise des eigenen Vertrags, Zustände
GEHEIM = {"tibber_token", "pool_token", "pool_passwort", "solo_adresse", "solo_worker", "solo_pool", "miner_ips", "spar_adressen", "muell_ical",
          "muell_kalender", "notify_dienst", "wetter_ort", "wetter_lat", "wetter_lon", "tarif_anbieter", "wartung_letzte", "inbetriebnahme", "pv_seit"}
HAUSDATEN = re.compile(r"^(a\d_|pv\d?_(kwp|neigung|ausrichtung|wr|anlagen|kosten)|pv_kwp|wr\d_|speicher\d?_(kwh|vorzeichen|anzahl)|speicher_anzahl|puffer_|wp_puffer|"
                       r"wp_(nenn_kw|el_min_kw|el_max_kw|cop_a2|cop_a7|jaz)|invest_|miner_anzahl|hk_anzahl|hk\d_art|oel_(tank_l|sensor_offset_cm|duese_lh)|"
                       r"heiz_durchfluss_lh|wohnflaeche|netz_m3|kessel|hat_|ww_vorhanden|strompreis|einspeiseverguetung|oelpreis|gaspreis|holzpreis|pelletpreis|"
                       r"fw_preis|tarif_|wp_strompreis|chip_max|hv_jth_nenn)")
# dict-Einstellungen (Räume, Geräte, …) gehören zum Haus
def rezept_tauglich(key: str, wert: Any) -> bool:
    return key not in GEHEIM and not HAUSDATEN.match(key) and isinstance(wert, (int, float, str, bool)) and not key.startswith(("nav_", "uebersicht_", "f_"))


def rezept_erstellen(name: str, beschreibung: str, settings: dict[str, Any], defaults: dict[str, Any], version: str, nur_geaendert: bool = True) -> dict[str, Any]:
    werte = {}
    for k, v in settings.items():
        if k not in defaults or not rezept_tauglich(k, v):
            continue
        if nur_geaendert and v == defaults.get(k):
            continue
        werte[k] = v
    return {"art": "hauszentrale-rezept", "version": 1, "app": version, "name": (name or "Mein Rezept")[:60], "beschreibung": (beschreibung or "")[:400], "werte": werte}


def rezept_pruefen(text_oder_dict: Any, settings: dict[str, Any], defaults: dict[str, Any]) -> dict[str, Any]:
    """Liest ein Rezept und zeigt, was sich ändern würde. Unbekannte oder nicht erlaubte Werte werden ignoriert."""
    try:
        r = json.loads(text_oder_dict) if isinstance(text_oder_dict, str) else dict(text_oder_dict)
    except (ValueError, TypeError):
        return {"ok": False, "grund": "Das ist kein gültiges Rezept (JSON)."}
    if r.get("art") != "hauszentrale-rezept" or not isinstance(r.get("werte"), dict):
        return {"ok": False, "grund": "Das ist kein Hauszentrale-Rezept."}
    aend, ignoriert = [], []
    for k, v in r["werte"].items():
        if k not in defaults or not rezept_tauglich(k, v):
            ignoriert.append(k)
            continue
        d = defaults[k]
        if isinstance(d, (int, float)) and not isinstance(d, bool):
            try:
                v = float(v)
            except (TypeError, ValueError):
                ignoriert.append(k)
                continue
        elif isinstance(d, str):
            v = str(v)[:200]
        alt = settings.get(k, d)
        if alt != v:
            aend.append({"key": k, "alt": alt, "neu": v})
    return {"ok": True, "name": str(r.get("name") or "")[:60], "beschreibung": str(r.get("beschreibung") or "")[:400], "aenderungen": aend, "ignoriert": ignoriert}


EINGEBAUT = [
    {"art": "hauszentrale-rezept", "version": 1, "name": "Vorsichtig starten", "beschreibung": "Alles rechnet und zeigt an, steuert aber zurückhaltend: Hausverstand nur im Vergleich, kein Netzladen, keine Abregelung.",
     "werte": {"hv_aktiv": 1.0, "hv_steuern": 0.0, "ep_netzladen": 0.0, "neg_netz_laden": 0.0, "neg_abregeln": "aus"}},
    {"art": "hauszentrale-rezept", "version": 1, "name": "Günstig mit dynamischem Tarif", "beschreibung": "Speicher bei billigem Strom laden, bei negativen Preisen laden, der Hausverstand steuert Speicher und Miner.",
     "werte": {"hv_aktiv": 1.0, "hv_steuern": 1.0, "ep_aktiv": 1.0, "ep_netzladen": 1.0, "neg_aktiv": 1.0, "neg_netz_laden": 1.0}},
    {"art": "hauszentrale-rezept", "version": 1, "name": "Möglichst autark", "beschreibung": "Sonnenstrom zuerst selbst nutzen, kein Laden aus dem Netz, Miner nur mit Überschuss.",
     "werte": {"hv_aktiv": 1.0, "hv_steuern": 0.0, "ep_netzladen": 0.0, "neg_netz_laden": 1.0, "fp_strategie": "regelung"}},
]


# ---------------------------------------------------------------- 62 · Selbstlernende Fehlerdiagnose
SCHWELLEN = {"waerme_hoch": 0.15, "pv_niedrig": 0.6, "grundlast": 1.3, "akku_nicht_voll": 90.0}


def lernen(schwellen: dict[str, float], diag_id: str) -> dict[str, float]:
    """„Passt so“ gedrückt: diese Prüfung wird für dieses Haus etwas unempfindlicher."""
    s = {**SCHWELLEN, **(schwellen or {})}
    if diag_id == "waerme_hoch":
        s[diag_id] = round(min(0.6, s[diag_id] + 0.05), 2)
    elif diag_id == "pv_niedrig":
        s[diag_id] = round(max(0.3, s[diag_id] - 0.05), 2)
    elif diag_id == "grundlast":
        s[diag_id] = round(min(2.5, s[diag_id] + 0.1), 2)
    elif diag_id == "akku_nicht_voll":
        s[diag_id] = round(max(60.0, s[diag_id] - 5), 1)
    return s


def diagnose(d: dict[str, Any], schwellen: dict[str, float] | None = None) -> list[dict[str, Any]]:
    """Vergleicht die letzten Tage mit dem, was das Haus über sich gelernt hat. d enthält (alles optional):
    waerme_tage: [[datum, aussen, kwh], …] (neueste zuletzt), modell {a,b,n};
    pv_tage: [[datum, ist_kwh, prognose_kwh], …]; grund_alt_w, grund_neu_w; akku_voll_tage: [[datum, max_soc, pv_ueber_kwh], …]"""
    sw = {**SCHWELLEN, **(schwellen or {})}
    out: list[dict[str, Any]] = []
    mod = d.get("modell") or {}
    wt = d.get("waerme_tage") or []
    if mod.get("a") is not None and mod.get("b") is not None and int(mod.get("n") or 0) >= 14 and len(wt) >= 3:
        letzte = wt[-3:]
        abw = []
        for _dat, aus, kwh in letzte:
            soll = float(mod["a"]) + float(mod["b"]) * float(aus)
            if soll > 5:
                abw.append(float(kwh) / soll - 1)
        if len(abw) == 3 and min(abw) > sw["waerme_hoch"]:
            p = round(sum(abw) / 3 * 100)
            out.append({"id": "waerme_hoch", "stufe": "warnung", "titel": f"Das Haus braucht {p} % mehr Wärme als sonst",
                        "text": f"An den letzten 3 Tagen lag der Wärmebedarf bei gleicher Außentemperatur {p} % über dem, was das Haus sonst braucht.",
                        "pruefen": "Fenster gekippt? Heizkurve verstellt? Thermostat kaputt, Heizkreispumpe auf Dauerlauf, Wärmeverlust am Puffer (Isolierung, Schwerkraftzirkulation)?"})
    pv = d.get("pv_tage") or []
    if len(pv) >= 3:
        letzte = pv[-3:]
        q = [float(i) / float(p) for _d, i, p in letzte if p and float(p) > 3]
        if len(q) == 3 and max(q) < sw["pv_niedrig"]:
            out.append({"id": "pv_niedrig", "stufe": "warnung", "titel": "PV liefert deutlich weniger als vorhergesagt",
                        "text": f"Drei Tage hintereinander nur {round(sum(q) / 3 * 100)} % der Prognose – obwohl die Prognose sonst passt.",
                        "pruefen": "Wechselrichter-Fehler, ausgefallener String oder Modul, Schnee/Verschmutzung, neue Verschattung, Abregelung aktiv?"})
    ga, gn = d.get("grund_alt_w"), d.get("grund_neu_w")
    if ga and gn and float(gn) > float(ga) * sw["grundlast"] and float(gn) - float(ga) > 60:
        diff = float(gn) - float(ga)
        out.append({"id": "grundlast", "stufe": "hinweis", "titel": f"Grundlast um {diff:.0f} W gestiegen",
                    "text": f"Nachts lief zuletzt {gn:.0f} W statt sonst {ga:.0f} W. Das sind rund {diff * 8.76 * 0.3:.0f} € im Jahr (bei 30 ct).",
                    "pruefen": "Neues Gerät im Standby? Pumpe, Heizstab, Entfeuchter oder Kühltruhe, die durchläuft?"})
    av = d.get("akku_voll_tage") or []
    if len(av) >= 3:
        letzte = av[-3:]
        if all(float(u) > 5 and float(s) < sw["akku_nicht_voll"] for _d, s, u in letzte):
            out.append({"id": "akku_nicht_voll", "stufe": "hinweis", "titel": "Speicher wird trotz Sonne nicht voll",
                        "text": f"An drei sonnigen Tagen ging Strom ins Netz, der Speicher kam aber nicht über {sw['akku_nicht_voll']:.0f} %.",
                        "pruefen": "Ladeleistung begrenzt? Speicher im Modus „halten“ hängen geblieben? Ladeende/Max-SOC im Speicher-Menü, Kalibrierung, Zellbalancing."})
    return out
