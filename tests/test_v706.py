"""7.0.6: Solar-Seite nur aus der eigenen Aufzeichnung (ab Nullstart), nicht aus dem Energie-Dashboard."""
import importlib.util as iu, sys, types
REPO = "@@REPO@@"
B = REPO + "/custom_components/s21_heizung"
# homeassistant.util.dt nachbauen
from datetime import datetime
ha = types.ModuleType("homeassistant"); hu = types.ModuleType("homeassistant.util"); hd = types.ModuleType("homeassistant.util.dt")
hd.now = lambda: datetime(2026, 12, 9, 11, 30)
sys.modules.update({"homeassistant": ha, "homeassistant.util": hu, "homeassistant.util.dt": hd}); hu.dt = hd
sp = iu.spec_from_file_location("fb", B + "/flussbilanz.py"); FB = iu.module_from_spec(sp); sp.loader.exec_module(FB)
class C:
    def fluss_daten(s): return {"pv": 1200, "netz": -200, "akku": 500, "haus": 500, "miner": 0, "wp": 0, "auto": 0, "km": 0}
f = FB.Flussbilanz(C())
f._t = 0.0
import time as T
orig = T.monotonic
FB.time.monotonic = lambda: 3600.0 if not hasattr(f, "_x") else 7200.0
f.tick()
FB.time.monotonic = orig
e = f.energie()
h = e["tage"]["2026-12-09"]["h"]["11"]
assert e["erster_tag"] == "2026-12-09" and [round(x, 3) for x in h] == [0.06, 0.0, 0.01, 0.025, 0.0], h   # 180 s gedeckelt → 0,05 h
f.tage["2026-12-08"] = {"s": {"pv>haus": 2.0, "netz>haus": 1.0, "pv>einsp": 0.5, "pv>akku_laden": 1.0, "akku>haus": 0.4}}
assert f.energie()["tage"]["2026-12-08"]["t"] == [3.5, 1.0, 0.5, 1.0, 0.4]
I = open(B + "/__init__.py", encoding="utf-8").read(); assert "ws_eigene_energie" in I
S = open(B + "/frontend/s21-heizung-solar.js", encoding="utf-8").read()
assert 'type: "s21_heizung/eigene_energie"' in S and "eigene Aufzeichnung der Hauszentrale" in S and "P._solarEnergieHa" in S
print("v706 ok")
