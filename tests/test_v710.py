"""7.1.0: Hoymiles lokal umschalten, Ersparnis-Tracker, Mittagsspitze, Auto→Haus in der Bilanz, eigene App."""
import asyncio, sys, types, importlib, enum, os
REPO = "@@REPO@@"
BASE = REPO + "/custom_components/s21_heizung"
pkg = types.ModuleType("hzg"); pkg.__path__ = [BASE + "/geraete"]; sys.modules["hzg"] = pkg
SP = importlib.import_module("hzg.speicher"); MG = importlib.import_module("hzg.manager")
sys.path.insert(0, BASE)
import ersparnis as ER, spitze as SPZ, flussbilanz as FB  # noqa: E402

# ---------------- (1) Hoymiles: Betriebsart lokal setzen
class BMSWorkingMode(enum.Enum):
    SELF_USE = 1
    ECONOMIC = 2
    BACKUP = 3
    OFF_GRID = 4
    FORCE_CHARGING = 5
    FORCE_DISCHARGE = 6
gesetzt = []
class DTU:
    def __init__(s, host): pass
    async def async_get_gateway_info(s): return types.SimpleNamespace(serial_number=4711)
    async def async_get_energy_storage_registry(s, dtu_serial_number): return types.SimpleNamespace(inverters=[types.SimpleNamespace(serial_number=999)])
    async def async_get_energy_storage_data(s, dtu_serial_number, inverter_serial_number): return {"bat_soc": 60, "bat_p": 0}
    async def async_set_energy_storage_working_mode(s, dtu_serial_number, inverter_serial_number, bms_working_mode, rev_soc=None, time_settings=None, max_power=None, peak_soc=None, peak_meter_power=None, time_periods=None):
        gesetzt.append((dtu_serial_number, inverter_serial_number, bms_working_mode, rev_soc, max_power)); return {"ok": 1}
mod = types.ModuleType("hoymiles_wifi"); dtu = types.ModuleType("hoymiles_wifi.dtu"); dtu.DTU = DTU
hm = types.ModuleType("hoymiles_wifi.hoymiles"); hm.BMSWorkingMode = BMSWorkingMode
sys.modules.update({"hoymiles_wifi": mod, "hoymiles_wifi.dtu": dtu, "hoymiles_wifi.hoymiles": hm})

async def lauf():
    u = MG.Umgebung(http=lambda: None)
    cfg = MG.geraete_pruefen([{"art": "speicher", "treiber": "hoymiles_cloud", "name": "HYS", "benutzer": "a", "passwort": "x", "lokal_host": "192.168.1.80", "lokal_steuern": True, "min_soc": 15, "lade_prozent": 80}])[0]
    assert cfg["lokal_steuern"] is True
    t = SP.HoymilesCloud(cfg, u)
    cloud = []
    async def cloud_schreiben(modus, daten): cloud.append((modus, daten))
    t._schreiben = cloud_schreiben
    t.werte["soc"] = 62
    await t.modus("normal", None)
    await t.modus("halten", None)
    await t.modus("laden", 90)
    assert [g[2] for g in gesetzt] == [BMSWorkingMode.SELF_USE, BMSWorkingMode.SELF_USE, BMSWorkingMode.FORCE_CHARGING], gesetzt
    assert gesetzt[0][:2] == (4711, 999) and gesetzt[0][3] == 15 and gesetzt[1][3] == 62 and gesetzt[2][3] == 90 and gesetzt[2][4] == 80
    assert not cloud and t.steuer_weg == "lokal"
    # lokal kaputt → Cloud übernimmt
    async def kaputt(*a, **k): raise OSError("refused")
    t.lokal._dtu.async_set_energy_storage_working_mode = kaputt
    await t.modus("normal", None)
    assert cloud == [(SP.HM_EIGEN, {"reserve_soc": 15})] and t.steuer_weg == "cloud" and "refused" in t.steuer_fehler
    # ohne Häkchen: nur Cloud
    cfg2 = dict(cfg, lokal_steuern=False)
    t2 = SP.HoymilesCloud(cfg2, u); c2 = []
    async def cs2(m, d): c2.append(m)
    t2._schreiben = cs2
    await t2.modus("normal", None)
    assert c2 == [SP.HM_EIGEN]
asyncio.run(lauf())
# ohne Enum in der Bibliothek: Ersatzobjekt mit .value
del hm.BMSWorkingMode
o = SP.HoymilesLokal._modus_objekt(5)
assert o.value == 5
print("hoymiles lokal steuern ok")

# ---------------- (4) Ersparnis
cfg = {"strompreis": 0.30, "einspeiseverguetung": 0.08, "oelpreis": 1.0, "oel_kwh_liter": 10, "kesselwirkungsgrad": 80, "wp_strompreis": 0.25}
assert abs(ER.oel_eur_kwh(cfg) - 0.125) < 1e-9
tag = {"s": {"pv>haus": 10, "pv>einsp": 5, "pv>akku_laden": 4, "akku>haus": 3, "netz>akku_laden": 1, "netz>miner": 2, "pv>miner": 6, "v2h>haus": 2, "netz>wp": 4},
       "w": {"miner": 7.6, "wp_strom": 4, "wp_umwelt": 8}}
r = ER.tag_rechnen(tag, cfg)
assert abs(r["solar"] - 3.0) < 1e-6 and abs(r["einspeisung"] - 0.4) < 1e-6
assert abs(r["speicher"] - (0.9 - 0.3)) < 1e-6 and abs(r["auto"] - 0.6) < 1e-6
assert abs(r["miner"] - (7.6 * 0.125 - 0.6)) < 1e-6 and abs(r["wp"] - (12 * 0.125 - 1.0)) < 1e-6
g = ER.berechnen({"2026-12-08": tag, "2026-12-09": {"s": {"pv>haus": 1}}}, cfg, "2026-12-09")
assert g["tage_anzahl"] == 2 and g["heute"]["solar"] == 0.3 and g["jahr_hochgerechnet"] is None and g["seit"] == "2026-12-08"
assert abs(g["gesamt"] - round(sum(r[k] for k in ER.BAUSTEINE) + 0.3, 2)) < 0.011
assert ER.berechnen({}, cfg)["gesamt"] == 0
print("ersparnis ok")

# Auto → Haus ist eine eigene Quelle (nicht Netz)
fl, _ = FB.verteilen({"pv": 0, "netz": 500, "akku": 0, "haus": 3500, "v2h": 3000})
assert abs(fl.get("v2h>haus", 0) - 3000) < 1e-6 and abs(fl.get("netz>haus", 0) - 500) < 1e-6, fl
print("v2h ok")

# ---------------- (5) Mittagsspitze
c = {"pv_spitze_aktiv": 1, "pv_spitze_von": 8, "pv_spitze_bis": 13}
assert SPZ.pruefen({}, 10, 40, 5, 30, 10, None, 10)["aktiv"] is False
r = SPZ.pruefen(c, 10, 40, 5, 30, 10, None, 10)   # 35 kWh Überschuss, 7 kWh frei
assert r["aktiv"] and r["grenze_w"] == 5000, r
assert SPZ.pruefen(c, 10, 40, 5, 30, 10, 7000, 10)["grenze_w"] == 6700  # Einspeisegrenze − 300
assert SPZ.pruefen(c, 10, 40, 5, 30, 10, 0.0, 10)["aktiv"] is False     # Nulleinspeisung
assert SPZ.pruefen(c, 14, 40, 5, 30, 10, None, 10)["aktiv"] is False    # nach 13 Uhr
assert SPZ.pruefen(c, 10, 12, 5, 30, 10, None, 10)["aktiv"] is False    # 7 kWh Überschuss < 7 × 1,4
assert SPZ.pruefen(c, 10, 14.8, 5, 30, 10, None, 10, war_aktiv=True)["aktiv"] is True  # Hysterese
assert SPZ.pruefen(dict(c, pv_spitze_grenze_w=2000), 10, 40, 5, 30, 10, 7000, 10)["grenze_w"] == 2000
assert SPZ.begrenzen(-3000, 2000) == -1000 and SPZ.begrenzen(-1500, 2000) == 0 and SPZ.begrenzen(800, 2000) == 800 and SPZ.begrenzen(-3000, None) == -3000
print("spitze ok")

# Manager nutzt die Grenze (nur „normal“)
src = open(BASE + "/geraete/manager.py").read()
assert "self.spitze_grenze" in src and "begrenzen(gesamt, self.spitze_grenze)" in src

# ---------------- (9) eigene App
F = BASE + "/frontend/"
app = open(F + "app.html").read()
for x in ("/auth/authorize", "/auth/token", "refresh_token", "/api/websocket", "subscribe_events", "s21-heizung-panel", "manifest.webmanifest"):
    assert x in app, x
for f in ("manifest.webmanifest", "app-sw.js", "app-icon-192.png", "app-icon-512.png", "app-icon-maskable.png"):
    assert os.path.exists(F + f), f
init = open(BASE + "/__init__.py").read()
assert 'url = "/hauszentrale"' in init and "ws_ersparnis" in init
assert os.path.exists(REPO + "/.github/workflows/auto-release.yml")
print("v710 ok")
