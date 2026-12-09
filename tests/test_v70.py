"""v7.0: Neustart bei null – nur Sensor-Zuordnung bleibt (Geräte/Push auf Wunsch)."""
import re
REPO = "@@REPO@@"
B = REPO + "/custom_components/s21_heizung"
I = open(B + "/__init__.py", encoding="utf-8").read()
# Funktion ohne Home Assistant prüfen
src = I[I.index("def null_einstellungen"):I.index("@websocket_api.websocket_command(", I.index("def null_einstellungen"))]
ns = {"Any": object}
exec("from typing import Any\n" + src, ns)
f = ns["null_einstellungen"]
alt = {"geraete": [{"id": "hm"}], "notify_dienst": "notify.handy", "puffer_liter": 2000, "tibber_token": "x"}
assert f(alt, True, True) == {"geraete": [{"id": "hm"}], "notify_dienst": "notify.handy"}
assert f(alt, False, False) == {}
assert f({}, True, True) == {}
assert "ws_nullstart" in I and 'vol.In(["NULL"])' in I and "async_clear_statistics" in I and 'await ctrl._store.async_save({})' in I
assert "vor_nullstart" in I and "_vor_null_" in I and 'startswith("sensor.hauszentrale_")' in I
P = open(B + "/frontend/s21-heizung-panel.js", encoding="utf-8").read()
assert 'type: "s21_heizung/nullstart"' in P and 'data-k="ns-modal"' in P and '!== "NULL"' in P
print("v70 ok")
