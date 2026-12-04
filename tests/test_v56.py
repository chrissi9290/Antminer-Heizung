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

# ---------------- Verbrauchs-Auswertung
spec = importlib.util.spec_from_file_location("verbrauch", f"{REPO}/custom_components/s21_heizung/verbrauch.py")
V = importlib.util.module_from_spec(spec); spec.loader.exec_module(V)
from datetime import date, timedelta
# Gaszähler: alle 2 Wochen abgelesen, 5 m³/Tag, 2 Jahre
abl = [[(date(2024, 12, 1) + timedelta(days=14 * i)).isoformat(), 1000 + 70 * i] for i in range(55)]
temps = {(date(2024, 12, 1) + timedelta(days=i)).isoformat(): 5.0 for i in range(800)}  # 15 Gradtage je Tag
a = V.auswerten(V.perioden_aus_ablesungen(abl), preis=1.2, kwh_je=10.5, temps=temps, heute=date(2026, 12, 4), gradtage_jahr=3400)
k = a["kennzahlen"]
assert abs(k["je_tag_letzte"] - 5) < 1e-6 and abs(k["je_tag_30"] - 5) < 1e-6 and k["kwh_tag"] == 52.5 and k["kosten_tag"] == 6.0, k
assert k["jahr_hoch"] == 1825 and k["hoch_art"] == "jahr", k
m = [x for x in a["monate"] if x["voll"]][-1]
assert abs(m["je_tag"] - 5) < 1e-6 and abs(m["je_gradtag"] - 5 / 15) < 0.01 and m["vorjahr"] is not None and m["kwh"] > 0, m
assert a["perioden"][0]["tage"] == 14 and a["perioden"][0]["menge"] == 70 and a["perioden"][0]["kosten"] == 84 and a["perioden"][0]["t_mittel"] == 5
assert k["trend_pct"] == 0 and a["jahre"][-1]["jahr"] == 2026
# Zählertausch (kleinerer Stand) wird übersprungen
assert len(V.perioden_aus_ablesungen([["2026-01-01", 500], ["2026-01-10", 520], ["2026-01-20", 3], ["2026-01-30", 13]])) == 2
# Heizung: 2 l/Tag Grundlast (Warmwasser) + 0,5 l je Gradtag, nur 200 Tage erfasst → Hochrechnung über Gradtage
import math
temps2 = {(date(2026, 3, 1) + timedelta(days=i)).isoformat(): 10 - 9 * math.cos(i / 60) for i in range(260)}
mess = []; stand = 5000.0; d = date(2026, 3, 1)
while d < date(2026, 9, 17):
    if mess:
        d0 = date.fromisoformat(mess[-1][0])
        v = sum(2 + 0.5 * (V.gradtag(temps2[(d0 + timedelta(days=j + 1)).isoformat()]) or 0) for j in range((d - d0).days))
        stand -= v; mess.append([d.isoformat(), None, stand, v])
    else:
        mess.append([d.isoformat(), None, stand, None])
    d += timedelta(days=10)
a2 = V.auswerten(V.perioden_aus_messungen(mess), temps=temps2, gradtage_jahr=3400)
k2 = a2["kennzahlen"]
assert k2["hoch_art"] == "gradtage" and abs(k2["grundlast_tag"] - 2) < 0.2 and abs(k2["je_gradtag"] - 0.5) < 0.03, k2
assert abs(k2["jahr_hoch"] - (2 * 365 + 0.5 * 3400)) < 120, k2
print("verbrauch ok")
