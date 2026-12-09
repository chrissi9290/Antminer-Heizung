"""v6.9: Wärmetauscher-Check, §14a für Wallbox/Auto/WP, Stromausfall-Ablauf, Auto-Wochenplan + Zähler, Sicherung."""
import asyncio, sys, types, importlib, re
from datetime import datetime, timedelta, timezone
REPO = "@@REPO@@"
B = REPO + "/custom_components/s21_heizung"
pkg = types.ModuleType("hze"); pkg.__path__ = [B + "/geraete"]; sys.modules["hze"] = pkg
MG = importlib.import_module("hze.manager"); BI = importlib.import_module("hze.bidi")
import importlib.util as iu
def lade(name):
    sp = iu.spec_from_file_location(name, f"{B}/{name}.py"); m = iu.module_from_spec(sp); sp.loader.exec_module(m); return m
WT = lade("wtcheck"); SA = lade("stromausfall")

# ---------- Wärmetauscher
assert WT.lmtd(5, 5) == 5 and WT.lmtd(0, 3) is None
lm = WT.lmtd(6, 3); assert abs(lm - 3 / __import__("math").log(2)) < 1e-9
m = WT.messung(50, 44, 47, 41, None, 3000, 90, 4.18)
assert m and m["q_w"] == 2700 and m["dt_warm"] == 3 and m["dt_kalt"] == 3 and m["ua"] == 900
m2 = WT.messung(50, 44, 47, 41, 10, None, 90, 4.18)          # 10 l/min, 6 K → 4180 W
assert m2["q_w"] == 4180, m2
assert WT.messung(50, 44, None, 41, None, 3000, 90, 4.18) is None
assert abs(WT.durchfluss_lmin(0.6, "m³/h") - 10) < 1e-9 and WT.durchfluss_lmin(600, "l/h") == 10
class FC:
    def __init__(s): s.c = {"wt_warn_k": 3}; s.gesendet = []
    def cfg(s, k): return s.c.get(k)
    notifier = types.SimpleNamespace(_send=lambda *a, **k: None)
w = WT.WtCheck(FC())
w.tage = [[f"2026-11-{i:02d}", 900.0, 3.0, 2700, 100] for i in range(1, 8)]
w._tag = "2026-11-07"; w._heute = [{"ua": 900, "lmtd": 3, "q_w": 2700}] * 25; w._tag_abschliessen()
assert w.neu_ua == 900 and w.bewertung()["stufe"] == "gut"
w.tage += [["2026-12-0%d" % i, 450.0, 6.0, 2700, 100] for i in (1, 2, 3)]
b = w.bewertung(); assert b["stufe"] == "reinigen" and abs(b["mehr_k"] - 3.0) < 0.01 and b["verlust_pct"] == 50, b
assert w.neuzustand_setzen() and w.neu_ua == 450
d = w.daten(); w2 = WT.WtCheck(FC()); w2.laden(d); assert w2.neu_ua == 450 and len(w2.tage) == len(w.tage)

# ---------- Stromausfall: Restlaufzeit
r = SA.restlaufzeit([(60, 10, 10), (None, 5, 10)], [(70, 60, 40)], 500)
assert r["kwh_speicher"] == 5 and r["kwh_auto"] == 18 and r["h"] == 46.0, r
assert SA.restlaufzeit([], [], None)["h"] is None
assert SA.liste("switch.a, switch.b;bad light.c") == ["switch.a", "switch.b", "light.c"]

class Ctl:
    def __init__(s):
        s.c = {"ausfall_aktiv": 1, "ausfall_v": 180, "ausfall_abwerfen": "switch.trockner, switch.sauna", "ausfall_wp_sperren": 1}
        s.st = {"netz_spannung": 230.0}; s.calls = []; s.gesendet = []; s.laeuft = True; s.next_auto = 1
        s.geraete = MG.GeraeteManager(MG.Umgebung(http=lambda: None))
        s.hass = types.SimpleNamespace(states=types.SimpleNamespace(get=lambda e: types.SimpleNamespace(state="on" if e == "switch.trockner" else "off")))
        s.notifier = types.SimpleNamespace(_send=lambda k, t, m, a, force=False: s.gesendet.append(t))
    def cfg(s, k): return s.c.get(k)
    def ent(s, r): return "sensor.u" if r == "netz_spannung" else ""
    def f(s, r): return s.st.get(r)
    def s(s, r): return None
    def on_or_pos(s, r): return False
    def running(s): return s.laeuft
    def sequence_stop(s): s.laeuft = False; return None
    def run(s, x): pass
    async def call(s, d, svc, eid): s.calls.append((svc, eid))
    def soc(s): return 50.0
    def speicher_kwh(s): return 10.0
    def fluss_daten(s): return {"haus": 400, "wp": 100, "auto": 0, "km": 0}
c = Ctl(); a = SA.Stromausfall(c)
async def lauf():
    import time as T
    await a.tick(); assert not a.aktiv
    c.st["netz_spannung"] = 0.0
    await a.tick(); assert not a.aktiv          # erst nach 10 s
    a._unter_at -= 11
    await a.tick(); assert a.aktiv and c.geraete.ausfall and c.calls == [("turn_off", "switch.trockner")] and not c.laeuft
    assert c.gesendet and "Stromausfall" in c.gesendet[-1]
    assert a.reicht()["h"] == 9.0 and a.reicht()["last_w"] == 500   # (50 − 5) % von 10 kWh = 4,5 kWh / 0,5 kW
    assert c.geraete.p14a_auto_budget() == 0.0
    c.st["netz_spannung"] = 231.0
    await a.tick(); assert a.aktiv                # 2 min stabil abwarten
    a._ok_at -= 121
    await a.tick(); assert not a.aktiv and not c.geraete.ausfall and c.calls[-1] == ("turn_on", "switch.trockner")
asyncio.run(lauf())

# ---------- §14a im Gerätemanager
gm = MG.GeraeteManager(MG.Umgebung(http=lambda: None))
assert gm.p14a_auto_budget() is None
gm.p14a = 4200.0
g = MG.Geraet(MG.geraete_pruefen([{"art": "wp", "treiber": list(MG.ARTEN["wp"])[0], "name": "WP", "host": "1.2.3.4"}])[0], gm.u)
g.werte = {"w": 1500.0}; gm.geraete["wp"] = g
assert gm.p14a_auto_budget() == 2700.0 and gm.p14a_verbrauch() == 1500.0

# ---------- Wochenplan
TZ = timezone(timedelta(hours=1))
cfg = MG.geraete_pruefen([{"art": "bidi", "treiber": "bidi_mqtt", "name": "ID.4", "min_soc": 30,
                           "wochenplan": {"1": {"ab": "06:30", "ziel": 70}, "5": {"ab": "08:00", "ziel": 90}, "6": {"ab": ""}}}])[0]
assert cfg["wochenplan"]["7"] == {"ab": "", "ziel": 80.0} and cfg["wochenplan"]["1"]["ziel"] == 70
mo_abend = datetime(2026, 12, 7, 20, 0, tzinfo=TZ)   # Montag 20 Uhr → nächste: Freitag 08:00 / 90 %
t, z = BI.abfahrt_und_ziel(mo_abend, cfg); assert t == datetime(2026, 12, 11, 8, 0, tzinfo=TZ) and z == 90, (t, z)
t, z = BI.abfahrt_und_ziel(datetime(2026, 12, 7, 5, 0, tzinfo=TZ), cfg); assert t.hour == 6 and z == 70
try:
    MG.geraete_pruefen([{"art": "bidi", "treiber": "bidi_mqtt", "wochenplan": {"1": {"ab": "25:00"}}}]); raise SystemExit("Uhrzeit nicht geprüft")
except ValueError:
    pass
R = BI.BidiRegler()   # Freitag 05:30, 50 % → bis 08:00 auf 90 % reicht knapp: lädt
fr = datetime(2026, 12, 11, 5, 30, tzinfo=TZ)
assert R.schritt("v2h", "normal", 0, 0, 50, True, {**cfg, "kap_kwh": 77, "max_lade_w": 11000}, fr, 0) == 11000 and "08:00" in R.grund
# Zähler Auto → Haus
gm2 = MG.GeraeteManager(MG.Umgebung(http=lambda: None))
gb = MG.Geraet(cfg, gm2.u); gb.werte = {"w": -3600.0}
gm2._bidi_zaehlen(gb, 1000.0); gm2._bidi_zaehlen(gb, 1100.0)
z = gm2.zaehler_daten()["id_4"]; assert abs(z["haus_kwh"] - 0.1) < 1e-9 and z["geladen_kwh"] == 0
gm3 = MG.GeraeteManager(MG.Umgebung(http=lambda: None)); gm3.zaehler_laden(gm2.zaehler_daten()); assert gm3.bidi_zaehler["id_4"]["haus_kwh"] == z["haus_kwh"]

# ---------- Sicherung / Modul 3 (Quelltext)
I = open(B + "/__init__.py", encoding="utf-8").read()
assert "_ohne_geheimnisse" in I and "_geheimnisse_behalten" in I and 'ctrl._store.async_save(data["gelernt"])' in I
C = open(B + "/controller.py", encoding="utf-8").read()
assert "def speicherstand(self)" in C and "def m3_delta(self, t" in C and "self.geraete.p14a_verbrauch()" in C
E = open(B + "/energieplan.py", encoding="utf-8").read(); assert "c.m3_delta(t)" in E
print("v69 ok")

# ---------- 6.9.1: Hoymiles-Werte richtig deuten, Cloud-Doppelte
SP = importlib.import_module("hze.speicher")
lad = {"real_power": "-2800", "reflux_station_data": {"bms_power": "3450", "bms_soc": "19", "pv_power": "0", "grid_power": "3220", "flows": [{"in": 10, "out": 3}]}}
w = SP.hm_werte(lad); assert w["akku_w"] == 3450 and w["pv_w"] == 0 and w["soc"] == 19, w
ab = {"real_power": "540", "reflux_station_data": {"bms_power": "542", "pv_power": "0", "flows": [{"out": 10, "in": 4}]}}
assert SP.hm_werte(ab)["akku_w"] == -542
# ohne Akku in flows: Richtung aus real_power; PV nie negativ, ohne pv_power aus real_power + Akku
o = {"real_power": "-2800", "reflux_station_data": {"bms_power": "3000", "flows": []}}
w = SP.hm_werte(o); assert w["akku_w"] == 3000 and w["pv_w"] == 200, w
assert SP.hm_werte({"reflux_station_data": {"bms_power": "0", "flows": []}})["akku_w"] == 0
hm = {"art": "speicher", "treiber": "hoymiles_cloud", "benutzer": "Ich@x.de", "passwort": "p"}
assert len(MG.geraete_entdoppeln([{**hm, "sn": ""}, {**hm, "sn": "16026000", "name": "B"}])) == 1
assert len(MG.geraete_entdoppeln([{**hm, "sn": "1"}, {**hm, "sn": "2"}])) == 2          # zwei Anlagen im Konto bleiben
assert len(MG.geraete_entdoppeln([{**hm, "sn": "1"}, {**hm, "benutzer": "anders@x.de"}])) == 2
print("v691 ok")
