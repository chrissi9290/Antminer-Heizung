"""7.0.3: Hoymiles – Werte lokal vom DTU-Stick (hoymiles-wifi), Steuern weiter über die Cloud."""
import asyncio, sys, types, importlib
REPO = "@@REPO@@"
pkg = types.ModuleType("hzg"); pkg.__path__ = [REPO + "/custom_components/s21_heizung/geraete"]; sys.modules["hzg"] = pkg
SP = importlib.import_module("hzg.speicher"); MG = importlib.import_module("hzg.manager")
# erraten
roh = {"es_data.bat_soc": 4400, "es_data.bat_p": -1190, "es_data.bat_v": 512, "es_data.grid_p": 104, "es_data.pv_p": 0, "es_data.pv_v": 0, "es_data.load_p": 990, "sn": "1234"}
w = SP.lokal_werte(roh)
assert w["soc"] == 44 and w["akku_w"] == 1190 and w["netz_w"] == 104 and w["pv_w"] == 0, w
assert w["felder_gefunden"]["akku"] == "es_data.bat_p"
# selbst festgelegt (Faktor, Vorzeichen)
w = SP.lokal_werte(roh, {"akku": "es_data.bat_p", "akku_faktor": 0.1, "akku_laden_negativ": False, "soc": "es_data.bat_soc", "soc_faktor": 0.01})
assert w["akku_w"] == -119 and w["soc"] == 44
assert SP._flach({"a": [{"b": 1}, {"c": "x"}], "d": True}) == {"a.0.b": 1, "a.1.c": "x"}

# Fake-Bibliothek
calls = []
class DTU:
    def __init__(s, host): s.host = host
    async def async_get_gateway_info(s): return {"serial_number": 4711}
    async def async_get_energy_storage_registry(s, dtu_serial_number): calls.append(("reg", dtu_serial_number)); return {"inverters": [{"serial_number": 999}]}
    async def async_get_energy_storage_data(s, dtu_serial_number, inverter_serial_number):
        calls.append(("data", dtu_serial_number, inverter_serial_number)); return {"bat_soc": 51, "bat_p": -2000, "grid_p": 2500, "pv_p": 0}
mod = types.ModuleType("hoymiles_wifi"); dtu = types.ModuleType("hoymiles_wifi.dtu"); dtu.DTU = DTU
sys.modules["hoymiles_wifi"] = mod; sys.modules["hoymiles_wifi.dtu"] = dtu

async def lauf():
    u = MG.Umgebung(http=lambda: None)
    cfg = MG.geraete_pruefen([{"art": "speicher", "treiber": "hoymiles_cloud", "name": "HYS", "benutzer": "a@b.de", "passwort": "x", "lokal_host": "192.168.1.80", "lokal_intervall": 10}])[0]
    assert cfg["lokal_intervall"] == 35
    t = SP.HoymilesCloud(cfg, u)
    assert t.lese_intervall == 35
    async def cloud(): return {"soc": 50.0, "akku_w": 0.0, "pv_w": 0.0, "netz_w": 0.0, "stand": "2026-12-09 09:00:00", "schreibrecht": True}
    t._cloud_lesen = cloud
    r = await t.lesen()
    assert r["quelle"] == "lokal" and r["soc"] == 51 and r["akku_w"] == 2000 and r["netz_w"] == 2500 and r["schreibrecht"] is True, r
    assert ("reg", 4711) in calls and ("data", 4711, 999) in calls
    # lokal kaputt → Cloud
    async def kaputt(**kw): raise OSError("timeout")
    t.lokal._dtu.async_get_energy_storage_data = kaputt
    r = await t.lesen()
    assert r["quelle"] == "cloud" and r["soc"] == 50.0 and "Lokal nicht lesbar" in r["hinweis"]
asyncio.run(lauf())
M = open(REPO + "/custom_components/s21_heizung/manifest.json").read(); assert "hoymiles-wifi" in M
print("v703 ok")

# 7.0.5: Seriennummern als Ganzzahl (aus Protobuf-JSON kommen sie als Text)
H = SP.HoymilesLokal
assert H._als_zahl("412345678901") == 412345678901 and H._als_zahl(5) == 5 and H._als_zahl("1A2B") == 0x1A2B
class Msg:
    serial_number = "4143A0012345"
assert H._serien(Msg(), {}) == "4143A0012345"
assert H._serien(None, {"a.dtu_sn": "11", "inv.0.sn": "22"}, "11") == "22"
got = []
class DTU2:
    def __init__(s, host): pass
    async def async_get_gateway_info(s): return types.SimpleNamespace(serial_number="412000000001")
    async def async_get_energy_storage_registry(s, dtu_serial_number):
        assert isinstance(dtu_serial_number, int); return types.SimpleNamespace(inverters=[types.SimpleNamespace(serial_number="1630000000099")])
    async def async_get_energy_storage_data(s, dtu_serial_number, inverter_serial_number):
        assert isinstance(dtu_serial_number, int) and isinstance(inverter_serial_number, int)
        got.append((dtu_serial_number, inverter_serial_number)); return {"bat_soc": 40}
dtu.DTU = DTU2
async def lauf2():
    l = SP.HoymilesLokal("1.2.3.4")
    r = await l.lesen()
    assert got == [(412000000001, 1630000000099)] and r == {"bat_soc": 40}, (got, r)
asyncio.run(lauf2())
print("v705 ok")
