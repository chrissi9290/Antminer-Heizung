"""Gäste-Seite: Ampel, warmes Wasser, Wetter, WLAN (mit QR-Code) – ohne Anmeldung, ohne Steuerung, ohne Verlauf."""

from __future__ import annotations

import html
import json
import time
from typing import Any


def ampel(fl: dict[str, Any]) -> tuple[str, str]:
    netz, akku = float(fl.get("netz") or 0), float(fl.get("akku") or 0)
    if -netz > 400 or akku > 400:
        return "gruen", "☀️ Gerade ist Sonnenstrom übrig – Laden, Föhnen, Waschen ist gratis."
    if netz <= 100:
        return "gelb", "🔋 Das Haus läuft gerade mit Sonne und Speicher."
    return "rot", "🔌 Gerade Strom aus dem Netz – große Geräte bitte später."


def seite(c: Any, g: dict[str, Any]) -> str:
    try:
        st = c.hass.states.get("sensor.s21_heizung_status")
        fl = (st.attributes.get("fluss") if st else None) or {}
    except Exception:  # noqa: BLE001
        fl = {}
    a, at = ampel(fl)
    try:
        d = c.alltag.duschen()
    except Exception:  # noqa: BLE001
        d = {}
    aussen = None
    try:
        aussen = c.aussen()
    except Exception:  # noqa: BLE001
        pass
    e = html.escape
    bis = time.strftime("%d.%m. %H:%M", time.localtime(float(g.get("bis") or 0)))
    wlan = ""
    if g.get("wlan_name"):
        qr = f"WIFI:T:WPA;S:{g['wlan_name']};P:{g.get('wlan_pw', '')};;"
        wlan = f"""<div class="k"><div class="i">📶</div><div class="t">WLAN</div><div class="w">{e(g['wlan_name'])}</div>
        {f'<div class="s">Passwort: <b>{e(g.get("wlan_pw", ""))}</b></div>' if g.get('wlan_pw') else ''}<div id="qr" style="margin-top:10px"></div>
        <script src="https://cdn.jsdelivr.net/npm/qrcode-generator@1.4.4/qrcode.min.js"></script>
        <script>try{{var q=qrcode(0,'M');q.addData({json.dumps(qr)});q.make();document.getElementById('qr').innerHTML=q.createSvgTag(5,8);}}catch(e){{}}</script></div>"""
    dusch = ""
    if d.get("anzahl") is not None:
        n = d["anzahl"]
        dusch = f"""<div class="k"><div class="i">🚿</div><div class="t">Warmes Wasser</div><div class="w">{'reicht für ca. ' + str(n) + ' Duschen' if n >= 1 else 'gerade knapp'}</div><div class="s">{d.get('temp', '–')} °C</div></div>"""
    wetter = f"""<div class="k"><div class="i">🌡️</div><div class="t">Draußen</div><div class="w">{aussen:.1f} °C</div></div>""".replace(".", ",", 1) if aussen is not None else ""
    return f"""<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="refresh" content="120"><meta name="robots" content="noindex"><title>Willkommen, {e(g.get('name') or 'Gast')}</title>
<style>body{{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:#f4f6f8;color:#1c2430}}@media(prefers-color-scheme:dark){{body{{background:#0f141b;color:#e6ebf1}}.k{{background:#1a222d!important}}}}
.w0{{max-width:760px;margin:0 auto;padding:22px 16px}}h1{{font-size:26px;margin:4px 0 14px}}.g{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px}}
.k{{background:#fff;border-radius:20px;padding:18px 20px;box-shadow:0 2px 10px rgba(0,0,0,.06)}}.i{{font-size:34px}}.t{{opacity:.7;margin-top:6px}}.w{{font-size:24px;font-weight:800;margin-top:2px}}.s{{margin-top:6px}}
.a{{grid-column:1/-1;border-radius:20px;padding:20px 22px;font-size:20px;font-weight:700}}.gruen{{background:rgba(46,157,87,.18)}}.gelb{{background:rgba(240,160,32,.2)}}.rot{{background:rgba(208,69,60,.15)}}
small{{opacity:.6}}</style></head><body><div class="w0"><h1>👋 Willkommen, {e(g.get('name') or 'Gast')}!</h1>
<div class="g"><div class="a {a}">{e(at)}</div>{wlan}{dusch}{wetter}</div>
<p><small>Gültig bis {bis}. Diese Seite aktualisiert sich von selbst.</small></p></div></body></html>"""
