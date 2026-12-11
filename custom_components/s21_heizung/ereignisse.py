"""Ereignis-Zeitleiste und Testprotokoll.

- merken(): jede Aktion der Hauszentrale (geschaltet, Push, Speicher-Modus, Fenster vermutet …) mit Uhrzeit und Grund;
  gleiche Einträge innerhalb von 10 min werden zusammengefasst. Die letzten 7 Tage bleiben (gespeichert).
- funktion=…: markiert zusätzlich, dass eine bestimmte Funktion ausgelöst hat – für das Testprotokoll, in dem der
  Nutzer jede noch unbestätigte Funktion mit „klappt ✓ / klappt nicht ✗“ und einer Notiz abhakt.
"""

from __future__ import annotations

import time
from collections import deque
from typing import Any

HALTEN_S = 7 * 86400
ZUSAMMEN_S = 600

STATE: dict[str, Any] = {"log": deque(maxlen=1500), "zuletzt": {}, "test": {}}

# Funktionen, die an echter Technik bestätigt werden sollten (Schlüssel, Name, wie man sie auslöst)
FUNKTIONEN: list[tuple[str, str, str]] = [
    ("hoymiles_lokal", "Hoymiles: Betriebsart lokal umschalten", "Häkchen beim DTU-Stick setzen, Speicher-Aktion umschalten – S-Miles-App zeigt die neue Betriebsart"),
    ("hoymiles_lesen", "Hoymiles: Werte lokal lesen", "DTU-Stick-Adresse eintragen, „Testen“ zeigt Quelle „lokal“"),
    ("speicher_modus", "Speicher: Modus wird geschaltet", "Energieplan lädt/hält – Speicher folgt"),
    ("mittagsspitze", "Mittagsspitze abfangen", "sonniger Tag, Einstellung an – Speicher lädt erst mit der Spitze"),
    ("konflikt", "Speicher laden sich nicht gegenseitig", "zwei Speicher – Hinweis erscheint und verschwindet nach „steuern“"),
    ("start_abfangen", "Haushaltsgerät: Start abfangen", "Gerät normal starten – Steckdose geht aus, Push „wartet bis …“"),
    ("geraet_fertig", "Haushaltsgerät: „fertig“-Meldung", "Gerät mit Leistungsmessung laufen lassen – Push „ist fertig“"),
    ("fenster_vermutet", "Fenster ohne Kontakt erkannt", "Fenster in einem Raum ohne Kontakt kurz öffnen (kalt draußen)"),
    ("wetter_aktion", "Wetterwarnung mit Tipps/Rollläden", "kommt bei der nächsten DWD-Warnung"),
    ("nacht_sicherung", "Nächtliche Sicherung", "3:17 Uhr oder „Jetzt sichern“"),
    ("rauch_sperre", "Rauchmelder sperrt WP/Wallbox", "Prüftaste am Rauchmelder"),
    ("stromausfall", "Stromausfall-Ablauf", "nur bei echtem Ausfall oder Test mit Netz-Ausfall-Sensor"),
    ("p14a", "§14a-Dimmung", "Signal vom Netzbetreiber / Testschalter"),
    ("bidi", "Bidirektional: Auto lädt/speist ein", "Auto anstecken, Modus wählen"),
    ("push", "Push-Nachrichten kommen an", "⚙ › Check › „Test-Push senden“"),
    ("app", "Eigene App (Anmelden, Kompakt-Ansicht)", "…/hauszentrale öffnen und anmelden"),
    ("hausverstand", "Hausverstand steuert Speicher und Miner", "🧠 Hausverstand › „Steuern lassen“ – Speicher/Miner folgen dem Plan"),
    ("diagnose", "Fehlerdiagnose meldet Auffälliges", "kommt von selbst, wenn das Haus vom Gelernten abweicht"),
]


def merken(art: str, text: str, grund: str = "", funktion: str | None = None, jetzt: float | None = None) -> None:
    t = time.time() if jetzt is None else jetzt
    log: deque = STATE["log"]
    text = str(text)[:240]
    grund = str(grund or "")[:240]
    for e in list(log)[-15:]:
        if e["art"] == art and e["text"] == text and t - e["t2"] < ZUSAMMEN_S:
            e["t2"], e["n"] = t, e["n"] + 1
            if grund:
                e["grund"] = grund
            break
    else:
        log.append({"t": t, "t2": t, "art": art, "text": text, "grund": grund, "n": 1})
    if funktion:
        STATE["zuletzt"][funktion] = t


def ausgeloest(funktion: str) -> None:
    """Nur fürs Testprotokoll merken (ohne Eintrag in der Zeitleiste)."""
    STATE["zuletzt"][funktion] = time.time()


def liste(stunden: float = 24, art: str | None = None, jetzt: float | None = None) -> list[dict[str, Any]]:
    t = time.time() if jetzt is None else jetzt
    return [dict(e) for e in reversed(STATE["log"]) if t - e["t2"] <= stunden * 3600 and (art is None or e["art"] == art)]


def test_setzen(schluessel: str, status: str | None, notiz: str | None = None) -> None:
    alt = STATE["test"].get(schluessel) or {}
    neu = {**alt, "t": time.time()}
    if status is not None:
        neu["status"] = status if status in ("ok", "fehler", "") else ""
    if notiz is not None:
        neu["notiz"] = str(notiz)[:300]
    STATE["test"][schluessel] = neu


def testprotokoll() -> dict[str, Any]:
    zeilen = []
    for k, name, wie in FUNKTIONEN:
        t = STATE["test"].get(k) or {}
        zeilen.append({"key": k, "name": name, "wie": wie, "zuletzt": STATE["zuletzt"].get(k), "status": t.get("status", ""), "notiz": t.get("notiz", ""), "geprueft": t.get("t")})
    return {"zeilen": zeilen, "ok": sum(1 for z in zeilen if z["status"] == "ok"), "fehler": sum(1 for z in zeilen if z["status"] == "fehler"), "gesamt": len(zeilen)}


def daten() -> dict[str, Any]:
    t = time.time()
    return {"log": [e for e in STATE["log"] if t - e["t2"] <= HALTEN_S][-1500:], "zuletzt": dict(STATE["zuletzt"]), "test": dict(STATE["test"])}


def laden(d: dict[str, Any] | None) -> None:
    d = d or {}
    STATE["log"] = deque((e for e in d.get("log") or [] if isinstance(e, dict) and "t" in e), maxlen=1500)
    STATE["zuletzt"] = {str(k): float(v) for k, v in (d.get("zuletzt") or {}).items() if isinstance(v, (int, float))}
    STATE["test"] = {str(k): dict(v) for k, v in (d.get("test") or {}).items() if isinstance(v, dict)}
