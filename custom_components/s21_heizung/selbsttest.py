"""Selbsttest: prüft Sensoren, Einheiten, Plausibilität und Einstellungen – mit konkreten Hinweisen.

Läuft kurz nach dem Start und auf Knopfdruck (Panel › Check & Hilfe). Ergebnis je Punkt:
ok · hinweis · warnung · fehler.
"""

from __future__ import annotations

import time
from typing import Any

from .const import GROUPS

TEMP_WORTE = ("vorlauf", "ruecklauf", "oben", "unten", "temp", "aussen", "wasser", "puffer", "ww_")
LEISTUNG = {"leistung", "netz", "pv_erzeugung", "pv_erzeugung2", "wp_leistung", "speicher_leistung", "wp_waerme", "haus_verbrauch"}


def _f(v: Any) -> float | None:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if x == x else None


def _erwartet(rolle: str, label: str) -> str | None:
    r = rolle.lower()
    if r.endswith("_kwh") or "(kwh" in label.lower():
        return "energie"
    if r in LEISTUNG or "(w" in label.lower() or "leistung" in r:
        return "leistung"
    if any(w in r for w in TEMP_WORTE) and "pumpe" not in r and "klappe" not in r and "schalter" not in r:
        return "temperatur"
    return None


def art_leistung(rolle: str, label: str) -> bool:
    return _erwartet(rolle, label) == "leistung" and rolle in ("pv_erzeugung", "netz", "haus", "verbrauch", "wp_leistung")


def _fix(bereich: str, hilfe: str) -> dict[str, str] | None:
    """Wohin „Jetzt beheben“ springt."""
    h = hilfe.lower()
    if "geräte" in h and "direkt" in h:
        return {"view": "geraete"}
    if "fahrplan" in h:
        return {"view": "fahrplan"}
    if "solar" in h:
        return {"view": "solar"}
    if "assistent" in h:
        return {"aktion": "assistent"}
    if bereich in ("Sensoren", "Einheiten", "Plausibilität", "Vorzeichen", "Wärmepumpe", "Energieplan"):
        return {"view": "settings", "tab": "sensoren"}
    if bereich in ("Einstellungen", "Steuerung", "Push"):
        return {"view": "settings", "tab": "werte"}
    if bereich == "Prognose":
        return {"view": "solar"}
    return None


def pruefen(c: Any) -> dict[str, Any]:
    out: list[dict[str, str]] = []

    def add(stufe: str, bereich: str, text: str, hilfe: str = "", fix: dict[str, str] | None = None) -> None:
        out.append({"stufe": stufe, "bereich": bereich, "text": text, "hilfe": hilfe, "fix": fix or _fix(bereich, hilfe)})

    hass = c.hass
    labels = {k: de for g in GROUPS.values() for k, _d, _dom, de, _en in g}
    ents = c._entities()
    zugeordnet = 0
    for rolle, eid in ents.items():
        if not eid or rolle not in labels:
            continue
        zugeordnet += 1
        name = labels[rolle]
        st = hass.states.get(eid)
        if st is None:
            add("fehler", "Sensoren", f"{name}: {eid} gibt es nicht (mehr).", "Unter ⚙ Sensoren neu zuordnen – vielleicht umbenannt oder Gerät entfernt.", {"view": "settings", "tab": "sensoren", "rolle": rolle})
            continue
        if st.state in ("unavailable", "unknown"):
            add("warnung", "Sensoren", f"{name}: {eid} ist gerade „{st.state}“.", "Gerät erreichbar? Batterie, WLAN, Integration prüfen.", {"view": "settings", "tab": "sensoren", "rolle": rolle})
            continue
        # eingefroren? Leistungswerte ändern sich normalerweise ständig
        if art_leistung(rolle, name) and eid.split(".", 1)[0] == "sensor":
            try:
                alt_h = (time.time() - st.last_changed.timestamp()) / 3600 if getattr(st, "last_changed", None) else 0.0
            except Exception:  # noqa: BLE001
                alt_h = 0.0
            w0 = _f(st.state)
            if alt_h >= 3 and w0 is not None and abs(w0) > 5:
                add("warnung", "Sensoren", f"{name}: zeigt seit {alt_h:.0f} h unverändert {w0:g} {st.attributes.get('unit_of_measurement') or ''} – eingefroren?", "Integration des Geräts neu laden oder Gerät neu starten; falsche Werte führen zu falschen Entscheidungen.", {"view": "settings", "tab": "sensoren", "rolle": rolle})
        art = _erwartet(rolle, name) if eid.split(".", 1)[0] == "sensor" else None
        dc = st.attributes.get("device_class")
        unit = str(st.attributes.get("unit_of_measurement") or "")
        wert = _f(st.state)
        if art == "temperatur":
            if dc and dc != "temperature":
                add("fehler", "Einheiten", f"{name}: {eid} ist kein Temperatursensor ({dc}).", "Hier gehört ein Temperatursensor (°C) hin.")
            elif unit and unit not in ("°C", "°F", "K"):
                add("warnung", "Einheiten", f"{name}: Einheit „{unit}“ – erwartet °C.")
            elif unit == "°F":
                add("hinweis", "Einheiten", f"{name}: misst in °F – wird von Home Assistant umgerechnet, bitte prüfen, ob die Werte stimmen.")
            if wert is not None and (wert < -45 or wert > 110):
                add("fehler", "Plausibilität", f"{name}: {wert:g} °C ist nicht möglich.", "Sensor defekt, falsch zugeordnet oder falsche Einheit.")
        elif art == "leistung":
            if dc == "energy" or unit.lower() in ("kwh", "wh", "mwh"):
                add("fehler", "Einheiten", f"{name}: {eid} ist ein Zähler ({unit}), gebraucht wird die aktuelle Leistung (W).", "Den Leistungs-Sensor (W/kW) desselben Geräts nehmen.")
            elif unit and unit.lower() not in ("w", "kw", "mw"):
                add("warnung", "Einheiten", f"{name}: Einheit „{unit}“ – erwartet W oder kW.")
            if wert is not None and abs(wert) * (1000 if unit.lower() == "kw" else 1) > 100000:
                add("warnung", "Plausibilität", f"{name}: {wert:g} {unit} ist sehr viel – stimmt die Einheit (W/kW)?")
        elif art == "energie":
            if dc == "power" or unit.lower() in ("w", "kw"):
                add("fehler", "Einheiten", f"{name}: {eid} misst Leistung ({unit}), gebraucht wird ein Zähler (kWh).")
    # Speicher-Ladestand plausibel?
    for rolle in ("speicher_soc", "speicher2_soc", "speicher3_soc", "speicher4_soc", "speicher5_soc"):
        if c.ent(rolle):
            v = c.f(rolle)
            if v is not None and (v < -1 or v > 101):
                add("fehler", "Plausibilität", f"Speicher-Ladestand {v:g} % ist nicht möglich.", "Falscher Sensor (z. B. kWh statt %) zugeordnet?", {"view": "settings", "tab": "sensoren", "rolle": rolle})
    # PV nachts
    try:
        sonne = hass.states.get("sun.sun")
        nacht = sonne is not None and sonne.state == "below_horizon" and float((sonne.attributes or {}).get("elevation") or 0) < -6
    except Exception:  # noqa: BLE001
        nacht = False
    pv_jetzt = c.f("pv_erzeugung") if c.ent("pv_erzeugung") else None
    if nacht and pv_jetzt is not None and pv_jetzt > 100:
        add("fehler", "Plausibilität", f"PV-Erzeugung {pv_jetzt:.0f} W mitten in der Nacht.", "Das ist kein PV-Sensor (eher Wechselrichter-Ausgang mit Akku oder Hausverbrauch) – den reinen PV-Leistungssensor zuordnen.", {"view": "settings", "tab": "sensoren", "rolle": "pv_erzeugung"})
    # Push
    dienst = str(c._settings().get("notify_dienst") or "").strip()
    if not dienst:
        add("hinweis", "Push", "Keine Push-Nachrichten eingerichtet – Alarme (Notaus, Wasser, Rauch) kommen dann nicht aufs Handy.", "⚙ Einstellungen › Push-Nachrichten: Handy auswählen.", {"view": "settings", "tab": "werte", "einstellung": "notify_dienst"})
    elif not hass.services.has_service("notify", dienst.split(".", 1)[-1]):
        add("fehler", "Push", f"Der Push-Dienst „{dienst}“ existiert nicht (mehr).", "Handy neu auswählen – vielleicht wurde die Home-Assistant-App neu installiert.", {"view": "settings", "tab": "werte", "einstellung": "notify_dienst"})
    if zugeordnet == 0:
        add("fehler", "Sensoren", "Noch kein Sensor zugeordnet.", "Mit dem Einrichtungs-Assistenten starten (⚙ › Assistent).")

    # Vorzeichen Netz: nachts keine PV → es kann nicht eingespeist werden
    pv_erz = c.f("pv_erzeugung") if c.ent("pv_erzeugung") else None
    ueb = c.f("pv")
    if pv_erz is not None and ueb is not None:
        if pv_erz < 20 and ueb > 200:
            add("fehler", "Vorzeichen", f"Es wird {ueb:.0f} W Überschuss gemeldet, aber die PV erzeugt nichts.", "Vorzeichen des Netzsensors vertauscht: ⚙ Einstellungen › „Netzsensor meldet Einspeisung negativ“ umschalten.")
        elif pv_erz > 300 and ueb > pv_erz + 300:
            add("warnung", "Vorzeichen", f"Überschuss ({ueb:.0f} W) größer als die PV-Erzeugung ({pv_erz:.0f} W).", "Vorzeichen oder Einheit (W/kW) des Netzsensors prüfen.")
    # Vertauscht? Puffer oben/unten, Vor-/Rücklauf
    for oben, unten, name in (("puffer_oben", "puffer_unten", "Puffer 2"), ("puffer1_oben", "puffer1_unten", "Puffer 1")):
        o, u = (c.f(oben), c.f(unten)) if c.ent(oben) and c.ent(unten) else (None, None)
        if o is not None and u is not None and u > o + 5:
            add("warnung", "Plausibilität", f"{name}: unten ({u:.0f} °C) deutlich wärmer als oben ({o:.0f} °C).", "Fühler oben/unten vertauscht? (Kurz nach dem Laden von unten kann das normal sein.)")
    vl, rl = (c.f("heiz_vorlauf"), c.f("heiz_ruecklauf")) if c.ent("heiz_vorlauf") and c.ent("heiz_ruecklauf") else (None, None)
    if vl is not None and rl is not None and c.hk_pumpe() and rl > vl + 3:
        add("warnung", "Plausibilität", f"Heizung: Rücklauf ({rl:.0f} °C) wärmer als Vorlauf ({vl:.0f} °C).", "Vor- und Rücklauf vertauscht?")
    if c.ent("wasser1") and c.f("wasser1") is not None and c.f("wasser1") > 75:
        add("fehler", "Plausibilität", f"Miner-Wasser {c.f('wasser1'):.0f} °C – sehr heiß.", "Kühlung/Pumpe prüfen.")

    # Einstellungen
    s = c._settings()
    num = lambda k, d=0.0: _f(s.get(k)) if _f(s.get(k)) is not None else d  # noqa: E731
    if c.hat_puffer() and num("puffer_min_nutz", 35) >= c.nv("puffer_aus"):
        add("fehler", "Einstellungen", "Puffer: „nutzbar ab“ ist nicht kleiner als „Miner aus ab“.", "⚙ Einstellungen › Puffer.")
    preis = num("strompreis", 0.3)
    if preis <= 0:
        add("warnung", "Einstellungen", "Strompreis ist 0 – Rentabilität und Strategie rechnen dann falsch.")
    elif num("einspeiseverguetung", 0.08) > preis:
        add("warnung", "Einstellungen", "Einspeisevergütung höher als der Strompreis – stimmt das?")
    if s.get("wp_puffer"):
        if num("wp_el_min_kw", 0.6) >= num("wp_el_max_kw", 2.5):
            add("fehler", "Einstellungen", "Wärmepumpe: kleinste Stromaufnahme ≥ größte.")
        if num("wp_cop_a2", 3.8) > num("wp_cop_a7", 4.6):
            add("warnung", "Einstellungen", "Wärmepumpe: COP bei A2 größer als bei A7 – Werte vertauscht?")
        if not c.ent("wp_leistung"):
            add("warnung", "Wärmepumpe", "Stromaufnahme der Wärmepumpe fehlt – ohne sie kein COP und keine Steuerung.", "⚙ Sensoren › Wärmequellen.")
        if c.aussen() is None:
            add("warnung", "Wärmepumpe", "Keine Außentemperatur – COP und Wärmebedarf werden geschätzt.")
        if s.get("strat_aktiv") and (s.get("wp_steuerung") or "sg") == "sg" and not (c.ent("wp_sg1") or c.ent("wp_sg2")):
            add("fehler", "Wärmepumpe", "Strategie soll per SG-Ready steuern, aber kein SG-Ready-Kontakt ist zugeordnet.")
    gm = getattr(c, "geraete", None)
    if gm is not None:
        for g in gm.anzeige().get("geraete") or []:
            if g.get("fehler"):
                add("warnung", "Geräte", f"{g['name']}: {g['fehler']}", "🧩 Geräte › Direkt verbunden: Adresse und Freigabe am Gerät prüfen.")
    if str(s.get("tarif_art") or "") == "dynamisch" and str(s.get("tarif_quelle") or "sensor") != "sensor" and getattr(c, "_preise_fehler", ""):
        add("warnung", "Strompreis", c._preise_fehler, "Internetverbindung und Preisquelle prüfen (📅 Fahrplan › Stromtarif).")
    ep = getattr(c, "eplan", None)
    if ep is not None and ep.aktiv():
        art = ep.akku_art()
        if (c.ent("speicher_soc") or c.ent("speicher2_soc")) and art != "keine" and not ep.akku_steuerbar():
            add("fehler", "Energieplan", "Der Speicher soll gesteuert werden, aber die passende Entität fehlt.", "⚙ Sensoren › Heizung & Speicher: Schalter, Betriebsart, Reserve oder Skripte zuordnen.")
        if art == "select" and c.ent("akku_modus"):
            st = c.hass.states.get(c.ent("akku_modus"))
            opts = list((st.attributes or {}).get("options") or []) if st is not None else []
            for k in ("normal", "halten", "laden"):
                v = str(s.get(f"ep_sel_{k}") or "")
                if v and opts and v not in opts:
                    add("fehler", "Energieplan", f"Betriebsart „{v}“ gibt es am Wechselrichter nicht.", "Möglich: " + ", ".join(opts))
        if not (c.dyn_tarif() and c.preise):
            add("hinweis", "Energieplan", "Ohne dynamischen Stromtarif plant der Energieplan nur mit der Sonne.")
        if ep.fehler:
            add("warnung", "Energieplan", f"Plan konnte nicht gerechnet werden: {ep.fehler}")
    if (c.ent("pv_erzeugung") or c.ent("netz")) and getattr(c, "prognose", None) is not None and not c.prognose.roh:
        add("hinweis", "Prognose", "Noch keine PV-Prognose geladen.", "Standort/Dachflächen unter ⚙ Solar eintragen oder ein paar Minuten warten.")
    if not c.miners() and not (s.get("km") or {}).get("liste"):
        add("hinweis", "Miner", "Kein Miner eingetragen.")
    if s.get("beobachten"):
        add("hinweis", "Steuerung", "„Nur beobachten“ ist an – es wird nichts geschaltet.", "Wenn alles passt: ⚙ Einstellungen › „Nur beobachten“ ausschalten.")

    rang = {"fehler": 0, "warnung": 1, "hinweis": 2}
    # Ampel: 100 % minus 15 je Fehler, 5 je Warnung
    note = max(0, 100 - 15 * sum(1 for x in out if x["stufe"] == "fehler") - 5 * sum(1 for x in out if x["stufe"] == "warnung"))
    out.sort(key=lambda x: rang.get(x["stufe"], 3))
    return {
        "zeit": time.time(), "punkte": out, "sensoren": zugeordnet,
        "fehler": sum(1 for x in out if x["stufe"] == "fehler"), "warnungen": sum(1 for x in out if x["stufe"] == "warnung"),
        "note": note, "ampel": "gruen" if note >= 90 else "gelb" if note >= 60 else "rot",
    }
