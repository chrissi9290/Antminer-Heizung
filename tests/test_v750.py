"""7.5.0: Duschen, Kosten-Rechner, Briefe, Jahresrückblick, Pinnwand, Gäste-Links, Sensor-Wächter, Miner-Gesundheit."""
import sys, time, types
REPO = "@@REPO@@"
BASE = REPO + "/custom_components/s21_heizung"
sys.path.insert(0, BASE)
import alltag as AL, sensorwaechter as SW, minergesundheit as MG, gastseite as GS  # noqa: E402

# Duschen: 300 l, oben 60, unten 30 → Hälfte über 42 °C … grob 3–5 Duschen
d = AL.duschen(300, 60, 30)
assert 3 <= d["anzahl"] <= 6, d
assert AL.duschen(300, 40, 30)["anzahl"] == 0
assert AL.duschen(300, None, None)["anzahl"] is None
assert AL.duschen(300, 60, 50)["anzahl"] > d["anzahl"]

# Kosten-Fenster: 2 kWh über 2 h, Stunde 2/3 sonnig
st = [{"t": f"2026-12-11T{h:02d}:00", "preis": 0.30, "ueberschuss_kwh": 0} for h in range(8, 14)]
st[2]["ueberschuss_kwh"] = 1.5; st[3]["ueberschuss_kwh"] = 1.5
f = AL.kosten_fenster(2.0, 2, st, 0, 0.08)
assert f[0]["eur"] == 0.6 and min(f, key=lambda x: x["eur"])["t"].endswith("10:00") and f[2]["sonne_pct"] == 100, f
print("duschen/kosten ok")

tage = {"2026-12-01": {"t": [10, 2, 3, 1, 1], "w": {"miner": 20}}, "2026-12-02": {"t": [5, 4, 0, 0, 1]}}
w = AL.wochen_zahlen(tage, {"tage": {"2026-12-01": {"gesamt": 2.5}}}, "2026-12-01", "2026-12-07")
assert w["pv"] == 15 and w["eur"] == 2.5 and w["miner_waerme"] == 20 and w["tage"] == 2
t, x = AL.brief_text("woche", w, {"eur": 1.0, "tage": 7}, ["📌 1 Notiz an der Pinnwand."])
assert "Wochenbrief: 2,50 €" in t and "Mehr gespart als letzte Woche (+1,50 €)" in x and "Pinnwand" in x
rb = AL.rueckblick({"2026-06-01": {"t": [40, 0, 20, 5, 5]}, "2026-06-02": {"t": [10, 5, 0, 0, 1]}, "2025-12-31": {"t": [1, 1, 0, 0, 0]}}, {"2026-06-01": {"gesamt": 5}}, "2026")
assert rb["tage"] == 2 and rb["sonnigster"]["d"] == "2026-06-01" and rb["autark_tage"] == 1 and rb["eur"] == 5
print("briefe/rueckblick ok")

class C:
    def cfg(self, k): return None
    def save(self): pass
a = AL.Alltag(C())
a.notiz("Restmüll raus", "Chris"); a.notiz("alt", "x", "2020-01-01")
assert [n["text"] for n in a.pinnwand_aktuell()] == ["Restmüll raus"]
a.notiz_weg(a.pinnwand[0]["id"]); assert a.pinnwand_aktuell() == []
g = a.gast_neu("Oma", 2, "Heimnetz", "geheim")
assert a.gast(g["token"])["wlan_pw"] == "geheim" and a.gast("falsch") is None
a.gaeste[g["token"]]["bis"] = time.time() - 1; assert a.gast(g["token"]) is None
dd = a.daten(); a2 = AL.Alltag(C()); a2.laden(dd); assert a2.gaeste == {}  # abgelaufene fallen beim Laden weg
print("pinnwand/gast ok")

assert GS.ampel({"netz": -800})[0] == "gruen" and GS.ampel({"netz": 50, "akku": -500})[0] == "gelb" and GS.ampel({"netz": 900})[0] == "rot"

# Sensor-Wächter
J = 100000.0
w = {"netz": (300.0, J - 3 * 3600), "pv_erzeugung": (0.0, J - 9 * 3600), "wasser1": (45.0, J - 50 * 60), "wasser2": (44.0, J - 60), "puffer_oben": (55.0, J - 60 * 60)}
r = SW.pruefen(w, 3000, {}, J)
arten = {(x["rolle"], x["art"]) for x in r}
assert ("netz", "strom") in arten and ("wasser1", "temp") in arten and not any(x["rolle"] in ("pv_erzeugung", "wasser2", "puffer_oben") for x in r), r
assert not any(x["art"] == "temp" for x in SW.pruefen(w, 0, {}, J))   # Miner aus → Temperaturen egal
assert any(x["rolle"] == "puffer_oben" for x in SW.pruefen({"puffer_oben": (55.0, J - 3 * 3600)}, 3000, {}, J))
print("sensorwaechter ok")

# Miner-Gesundheit
m = MG.MinerGesundheit()
tage = [{"d": f"2026-11-{i:02d}", "ths": 200, "w": 3500, "jth": 17.5, "chip": 70, "ein": 30, "boards": [66.7, 66.7, 66.6]} for i in range(1, 21)]
tage += [{"d": f"2026-11-{i:02d}", "ths": 186, "w": 3500, "jth": 18.8, "chip": 77, "ein": 31, "boards": [66, 66, 54]} for i in range(21, 24)]
b = MG.bewerten(tage)
assert b["stufe"] == "warn" and len(b["punkte"]) == 4, b["punkte"]
assert MG.bewerten(tage[:3])["stufe"] == "lernt" and MG.bewerten(tage[:20])["stufe"] == "gut"
dd = {"mining": True, "hashrate": 200, "leistung": 3500, "effizienz": 17.5, "chip_temp_max": 70, "einlass": 30, "boards": [{"hashrate": 66.7, "an": True}] * 3}
for _ in range(40):
    m.probe("Miner 1", dd, "2026-12-01")
m.probe("Miner 1", dd, "2026-12-02")   # Tageswechsel schließt ab
assert m.tage["Miner 1"][0]["ths"] == 200 and m.tage["Miner 1"][0]["boards"] == [66.7, 66.7, 66.7]
m.tage["Miner 1"] = tage
assert len(m.melden()) == 4 and m.melden() == []
print("miner-gesundheit ok")

init = open(BASE + "/__init__.py").read()
assert "def ws_alltag" in init and 'url = "/hauszentrale/gast/{token}"' in init
sen = open(BASE + "/sensor.py").read()
assert "AmpelSensor" in sen and "GespartSensor" in sen and "DuschenSensor" in sen
print("v750 ok")
