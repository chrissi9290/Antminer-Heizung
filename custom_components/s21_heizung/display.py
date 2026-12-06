"""ESP-Displays & Menü-Reihenfolge: nur Speichern/Prüfen – Layout, Vorschau und ESPHome-Code entstehen in der Oberfläche."""

from __future__ import annotations

import re
from typing import Any

import voluptuous as vol

MAX_DISPLAYS = 8
MAX_SEITEN = 10
MAX_BLOECKE = 16
TYPEN_BLOCK = {"titel", "text", "gross", "wert", "balken", "puffer", "status", "uhr", "graph", "an_aus", "fluss", "raeume", "linie"}
PIN = re.compile(r"^(GPIO\d{1,2}|D\d{1,2}|A0)?$")
ENT = re.compile(r"^([a-z_]+\.[a-z0-9_]+)?$")


def _id(v: Any, fallback: str) -> str:
    s = re.sub(r"[^a-z0-9_]", "", str(v or "").lower())[:24]
    return s or fallback


def _str(v: Any, n: int = 40) -> str:
    return str(v if v is not None else "").replace("\n", " ").strip()[:n]


def _num(v: Any, d: float, lo: float, hi: float) -> float:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return d
    return max(lo, min(hi, x))


def _ent(v: Any) -> str:
    s = _str(v, 120)
    if not ENT.match(s):
        raise vol.Invalid(f"Ungültige Entität: {s}")
    return s


def _pin(v: Any) -> str:
    s = _str(v, 8).upper()
    if not PIN.match(s):
        raise vol.Invalid(f"Ungültiger Pin: {s} (z. B. GPIO21 oder D2)")
    return s


def _block(b: dict[str, Any]) -> dict[str, Any]:
    typ = b.get("typ") if b.get("typ") in TYPEN_BLOCK else "wert"
    out: dict[str, Any] = {"typ": typ, "breite": "halb" if b.get("breite") == "halb" else "voll"}
    for k in ("ent", "ent2", "ent3", "ent4"):
        if b.get(k):
            out[k] = _ent(b[k])
    for k, n in (("label", 30), ("einheit", 10), ("text", 60)):
        if b.get(k) not in (None, ""):
            out[k] = _str(b[k], n)
    if "nk" in b:
        out["nk"] = int(_num(b.get("nk"), 1, 0, 3))
    for k, d in (("min", 0.0), ("max", 100.0)):
        if b.get(k) not in (None, ""):
            out[k] = _num(b.get(k), d, -100000, 100000)
    if b.get("stunden") not in (None, ""):
        out["stunden"] = int(_num(b.get("stunden"), 24, 1, 168))
    if b.get("hoehe") not in (None, ""):
        out["hoehe"] = int(_num(b.get("hoehe"), 0, 0, 100))
    return out


def displays_pruefen(val: Any) -> dict[str, Any]:
    if not isinstance(val, dict):
        raise vol.Invalid("Displays: Objekt erwartet")
    liste = []
    ids: set[str] = set()
    for i, d in enumerate((val.get("liste") or [])[:MAX_DISPLAYS]):
        if not isinstance(d, dict):
            continue
        did = _id(d.get("id"), f"d{i + 1}")
        while did in ids:
            did += "x"
        ids.add(did)
        seiten = []
        for j, s in enumerate((d.get("seiten") or [])[:MAX_SEITEN]):
            if not isinstance(s, dict):
                continue
            seiten.append({
                "id": _id(s.get("id"), f"s{j + 1}"),
                "name": _str(s.get("name") or f"Seite {j + 1}", 24),
                "bloecke": [_block(b) for b in (s.get("bloecke") or [])[:MAX_BLOECKE] if isinstance(b, dict)],
            })
        pins = {k: _pin(v) for k, v in (d.get("pins") or {}).items() if k in ("sda", "scl", "clk", "mosi", "cs", "dc", "rst", "busy", "bl") and v}
        liste.append({
            "id": did,
            "name": _str(d.get("name") or f"Display {i + 1}", 30),
            "geraet": re.sub(r"[^a-z0-9-]", "-", _str(d.get("geraet") or f"hauszentrale-display-{i + 1}", 30).lower()).strip("-") or f"hauszentrale-display-{i + 1}",
            "typ": _str(d.get("typ") or "ssd1306", 20),
            "board": _str(d.get("board") or "esp32dev", 30),
            "pins": pins,
            "wechsel_s": int(_num(d.get("wechsel_s"), 10, 0, 3600)),
            "taste": _pin(d.get("taste") or ""),
            "taste_zurueck": _pin(d.get("taste_zurueck") or ""),
            "drehen": int(_num(d.get("drehen"), 0, 0, 270)) // 90 * 90,
            "seiten": seiten,
        })
    return {"liste": liste}


def nav_pruefen(val: Any) -> list[str]:
    if not isinstance(val, list):
        raise vol.Invalid("Menü: Liste erwartet")
    out: list[str] = []
    for v in val[:40]:
        s = _str(v, 20)
        if re.match(r"^[a-z_]+$", s) and s not in out:
            out.append(s)
    return out


def _sauber(v: Any, tiefe: int = 0) -> Any:
    """Freie Baukasten-Daten begrenzen: Texte kurz, Listen kurz, nur einfache Werte."""
    if tiefe > 4:
        return None
    if isinstance(v, bool) or v is None:
        return v
    if isinstance(v, (int, float)):
        return max(-1e7, min(1e7, float(v))) if isinstance(v, float) else max(-10**7, min(10**7, v))
    if isinstance(v, str):
        return v.replace("\n", " ")[:120]
    if isinstance(v, list):
        return [_sauber(x, tiefe + 1) for x in v[:40]]
    if isinstance(v, dict):
        return {re.sub(r"[^a-z0-9_]", "", str(k).lower())[:30]: _sauber(x, tiefe + 1) for k, x in list(v.items())[:40]}
    return None


ESP_TEILE = {"ds18b20", "ultraschall", "sml", "impuls", "klima", "taster", "relais", "waechter", "pzem", "waerme", "druck", "thermo", "netz230", "leck"}


def esp_sensoren_pruefen(val: Any) -> dict[str, Any]:
    if not isinstance(val, dict):
        raise vol.Invalid("ESP-Sensoren: Objekt erwartet")
    liste = []
    for i, g in enumerate((val.get("liste") or [])[:MAX_DISPLAYS]):
        if not isinstance(g, dict):
            continue
        teile = []
        for t in (g.get("teile") or [])[:20]:
            if isinstance(t, dict) and t.get("typ") in ESP_TEILE:
                teile.append(_sauber(t))
        for t in teile:
            for k in ("pin", "trig", "echo", "rx", "tx", "sda", "scl", "miner", "pumpe", "fluss", "clk", "miso", "cs"):
                if t.get(k):
                    _pin(t[k])
        liste.append({
            "name": _str(g.get("name") or f"ESP {i + 1}", 30),
            "geraet": re.sub(r"[^a-z0-9-]", "-", _str(g.get("geraet") or f"hauszentrale-sensoren-{i + 1}", 30).lower()).strip("-") or f"hauszentrale-sensoren-{i + 1}",
            "board": _str(g.get("board") or "esp32dev", 30),
            "teile": teile,
        })
    return {"liste": liste}
