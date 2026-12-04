"""v5.6: Öltank per Messung (Form, Maße, Peiltabelle)."""
import importlib.util, sys, types, math
REPO = "@@REPO@@"
try:
    import voluptuous  # noqa: F401
except ImportError:
    v = types.ModuleType("voluptuous")
    class Invalid(Exception): pass
    v.Invalid = Invalid
    sys.modules["voluptuous"] = v
spec = importlib.util.spec_from_file_location("oeltank", f"{REPO}/custom_components/s21_heizung/oeltank.py")
O = importlib.util.module_from_spec(spec); spec.loader.exec_module(O)

# 3 Batterietanks à 1500 l, 150 cm hoch, Füllhöhe 100 cm → 3000 l
c = O.oeltank_pruefen({"form": "quader", "anzahl": 3, "hoehe_cm": 150, "liter_je": 1500})
r = O.liter(c, 100)
assert r["liter"] == 3000 and r["voll"] == 4500 and round(r["pct"]) == 67, r
# Abstand von oben gemessen: 50 cm Luft → 100 cm Öl
c2 = O.oeltank_pruefen({**c, "messart": "abstand"})
assert O.liter(c2, 50)["liter"] == 3000
# Quader ohne Nenninhalt: 200×100×150 cm = 3000 l
c3 = O.oeltank_pruefen({"form": "quader", "laenge_cm": 200, "breite_cm": 100, "hoehe_cm": 150})
assert O.liter(c3, 75)["liter"] == 1500
# liegender Rundtank: halb voll = 50 %, ein Viertel der Höhe < 25 %
c4 = O.oeltank_pruefen({"form": "zylinder_liegend", "laenge_cm": 300, "hoehe_cm": 160, "liter_je": 6000})
assert abs(O.liter(c4, 80)["pct"] - 50) < 0.2
q = O.liter(c4, 40)["pct"]
assert 18 < q < 21, q  # Kreissegment: ≈ 19,6 %
assert O.liter(c4, 200)["liter"] == 6000 and O.liter(c4, -5)["liter"] == 0
# Peiltabelle
c5 = O.oeltank_pruefen({"form": "tabelle", "anzahl": 2, "tabelle": [[0, 0], [50, 400], [100, 1000], [140, 1500]]})
assert O.liter(c5, 75)["liter"] == 2 * 700 and O.liter(c5, 140)["voll"] == 3000
try:
    O.oeltank_pruefen({"form": "quader"}); assert False
except Exception as e:
    assert "Höhe" in str(e)
print("v56 ok")
