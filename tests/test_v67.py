"""v6.7: Hausspeicher aus dem Auto füllen, kostenlos auswärts laden; Anlage mit Wärmetauscher."""
import sys, types, importlib, re
from datetime import datetime, timedelta, timezone
REPO = "@@REPO@@"
pkg = types.ModuleType("hzc"); pkg.__path__ = [REPO + "/custom_components/s21_heizung/geraete"]; sys.modules["hzc"] = pkg
BI = importlib.import_module("hzc.bidi"); MG = importlib.import_module("hzc.manager")
TZ = timezone(timedelta(hours=1)); abend = datetime(2026, 12, 9, 18, 0, tzinfo=TZ)
cfg = MG.geraete_pruefen([{"art": "bidi", "treiber": "bidi_mqtt", "name": "ID.4", "kap_kwh": 77, "max_entlade_w": 10000, "min_soc": 30,
                           "abfahrt": "06:30", "haus_laden": True, "haus_laden_w": 3500, "haus_laden_bis": 95, "extern_laden": True}])[0]
assert cfg["haus_laden"] and cfg["haus_laden_w"] == 3500 and cfg["extern_laden"]
R = BI.BidiRegler(); m = 0.0
# Hausspeicher 40 % → Auto gibt hochfahrend bis 3500 W ab, auch wenn das Haus gerade nichts zieht
w = R.schritt("v2h", "normal", 20, 0, 80, True, cfg, abend, m, haus_soc=40, haus_min=10); assert w == -450 and "füllt" in R.grund, (w, R.grund)
ist = 0.0
for _ in range(40):
    ist = R.schritt("v2h", "normal", 20, ist, 80, True, cfg, abend, m, haus_soc=40, haus_min=10)
assert ist == -3500, ist
# Hausspeicher nimmt nur 2000 W → 1500 W Einspeisung → Auto nimmt zurück
w = R.schritt("v2h", "normal", -1500, -3500, 80, True, cfg, abend, m, haus_soc=40); assert w == -2050, w
# voll → aufhören zu füllen (Hysterese), Haus normal versorgen; mit extern kein Hausspeicher-Vorrang
w = R.schritt("v2h", "normal", 600, -3500, 80, True, cfg, abend, m, haus_soc=95.2); assert w == -4080 and "V2H" in R.grund, (w, R.grund)
w = R.schritt("v2h", "normal", 600, 0, 80, True, cfg, abend, m, haus_soc=93.5); assert "füllt" not in R.grund
w = R.schritt("v2h", "normal", 0, 0, 80, True, cfg, abend, m, haus_soc=91); assert "füllt" in R.grund
# Fahrreserve gilt auch hier
assert R.schritt("v2h", "normal", 0, -3500, 30.3, True, cfg, abend, m, haus_soc=40) == 0
# extern: kein Netzladen für Abfahrt/Reserve/Plan
frueh = datetime(2026, 12, 10, 5, 30, tzinfo=TZ)
assert R.schritt("v2h", "normal", 300, 0, 20, True, cfg, frueh, m) == 0
assert R.schritt("v2h", "laden", 800, 0, 50, True, cfg, abend, m, haus_soc=99) < 0
assert R.schritt("v2h", "halten", 800, 0, 50, True, cfg, abend, m, haus_soc=99) < 0
# ohne extern: Abfahrt sichern weiter aktiv
c2 = {**cfg, "extern_laden": False}
assert R.schritt("v2h", "normal", 300, 0, 20, True, c2, frueh, m) > 0
# ohne Hausspeicher-Ladestand kein Füllen
R2 = BI.BidiRegler()
assert R2.schritt("v2h", "normal", 20, 0, 80, True, cfg, abend, m) == 0
# Plan: extern → kein laden/halten
st = [{"t": (abend + timedelta(hours=i)).isoformat(), "preis": p, "pv": 0, "haus": 0.5, "dauer": 1} for i, p in enumerate([0.4, 0.15, 0.12, 0.35, 0.38])]
assert all(x["aktion"] == "normal" for x in BI.auto_planen(st, abend, 40, cfg))
# Anlage: Wärmetauscher, Vorlauf warm / Rücklauf blau
P = open(REPO + "/custom_components/s21_heizung/frontend/s21-heizung-panel.js", encoding="utf-8").read()
assert 'data-k="a-wt"' in P and 'id="a-wt-hot"' in P and "function rlColor" in P and 'this.num("miner_vl")' in P
assert 'querySelector("#a-m-cold").style.stroke = mRLc' in P
C = open(REPO + "/custom_components/s21_heizung/const.py", encoding="utf-8").read()
assert all(f'("{r}", ""' in C for r in ("miner_vl", "miner_rl", "wt_vl", "wt_rl"))
print("v67 ok")
