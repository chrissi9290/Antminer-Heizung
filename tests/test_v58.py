"""v5.8: Hauszentrale-Box – Box-Modus und Seite „Geräte & System“ sauber eingebunden."""
import re
REPO = "@@REPO@@"
F = REPO + "/custom_components/s21_heizung/frontend/"
panel = open(F + "s21-heizung-panel.js").read()
box = open(F + "s21-heizung-box.js").read()
const = open(REPO + "/custom_components/s21_heizung/const.py").read()
assert '"box_modus": 0.0' in const
for t in ("installBox(S21HeizungPanel", "${BOX_NAV}", "${BOX_HTML}", "${BOX_CSS}", '"geraete"', "this._bxZeigen()", "this._boxAnwenden()"):
    assert t in panel, t
# nur Schnittstellen von Home Assistant selbst – keine fremde Integration nötig
for t in ("config_entries/get", "config_entries/flow/progress", "config/config_entries/flow", "config/device_registry/update", "config/area_registry/create", "hass-dock-sidebar"):
    assert t in box, t
# WS-Felder heißen nie "id" (Kollision mit der Nachrichten-ID)
assert not re.search(r'callWS\(\{[^}]*\bid:', box)
# gefundene Geräte werden beim Abbrechen nicht verworfen
assert "!fl.gefunden" in box
# Box-Modus fasst die Seitenleiste nicht an, solange er nie an war
assert "this._boxZustand === undefined && !an" in box
print("v58 ok")
