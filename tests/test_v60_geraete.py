"""v6.0: Geräte-Kern – Modbus-Client, Speicher-Treiber, Regelung, Shelly/Tasmota, Zendure."""
import asyncio, json, struct, sys, types, importlib
REPO = "@@REPO@@"
pkg = types.ModuleType("hzg"); pkg.__path__ = [REPO + "/custom_components/s21_heizung/geraete"]; sys.modules["hzg"] = pkg
M = importlib.import_module("hzg.modbus"); S = importlib.import_module("hzg.speicher"); MG = importlib.import_module("hzg.manager"); K = importlib.import_module("hzg.klein")

# ---------- Kodierung
assert M.decode(M.encode(-1234, "i32"), "i32") == -1234
assert M.decode(M.encode(70000, "u32"), "u32") == 70000
assert abs(M.decode(M.encode(1.5, "f32"), "f32") - 1.5) < 1e-6
assert M.decode([0xFFFF], "u16") is None and M.decode([0x8000], "i16") is None
assert M.decode(M.encode(5, "u32", "little"), "u32", "little") == 5
assert S.rechnen("{a}*2-1".format(a=3)) == 5 and S.rechnen("-(2+3)/5") == -1
try:
    S.rechnen("__import__('os')"); assert False
except ValueError:
    pass

# ---------- nachgebauter Modbus-Server (TCP und RTU)
class Server:
    def __init__(s, rtu=False):
        s.reg = {}; s.inp = {}; s.log = []; s.rtu = rtu
    async def handle(s, r, w):
        try:
            while True:
                if s.rtu:
                    kopf = await r.readexactly(2); unit, fc = kopf
                    rest = await r.readexactly(4 if fc in (3, 4, 6) else 5)
                    if fc == 16:
                        rest += await r.readexactly(rest[4] + 0)
                    await r.readexactly(2)  # CRC
                    pdu = bytes([fc]) + rest
                else:
                    kopf = await r.readexactly(7); tid, _, l, unit = struct.unpack(">HHHB", kopf)
                    pdu = await r.readexactly(l - 1)
                fc = pdu[0]
                if fc in (3, 4):
                    a, n = struct.unpack(">HH", pdu[1:5]); quelle = s.inp if fc == 4 else s.reg
                    if a == 9999:
                        ant = bytes([fc | 0x80, 2])
                    else:
                        ant = bytes([fc, n * 2]) + b"".join(struct.pack(">H", quelle.get(a + i, 0)) for i in range(n))
                elif fc == 6:
                    a, v = struct.unpack(">HH", pdu[1:5]); s.reg[a] = v; s.log.append((a, v)); ant = pdu[:5]
                else:
                    a, n = struct.unpack(">HH", pdu[1:5]); vals = struct.unpack(f">{n}H", pdu[6:6 + n * 2])
                    for i, v in enumerate(vals): s.reg[a + i] = v
                    s.log.append((a, M.decode(list(vals), "u32" if n == 2 else "u16") if n <= 2 else vals)); ant = pdu[:5]
                if s.rtu:
                    adu = bytes([unit]) + ant; w.write(adu + M._crc(adu))
                else:
                    w.write(struct.pack(">HHHB", tid, 0, len(ant) + 1, unit) + ant)
                await w.drain()
        except asyncio.IncompleteReadError:
            pass

async def main():
    srv = Server(); ss = await asyncio.start_server(srv.handle, "127.0.0.1", 0); port = ss.sockets[0].getsockname()[1]
    c = M.ModbusClient("127.0.0.1", port)
    srv.reg[100] = 42; srv.inp[200] = 0xFFFE
    assert await c.wert(1, 100) == 42 and await c.wert(1, 200, "i16", "input") == -2
    await c.schreiben(1, 300, 123456, "u32")
    assert await c.wert(1, 300, "u32") == 123456
    try:
        await c.lesen(1, 9999, 1); assert False
    except M.ModbusFehler as e:
        assert "gibt es nicht" in str(e)
    # SunSpec-Suchlauf: SunS, Modell 1 (L=2), Modell 124 (L=24), Ende
    for i, v in enumerate([0x5375, 0x6E53, 1, 2, 0, 0, 124, 24]): srv.reg[40000 + i] = v
    srv.reg[40008 + 24] = 0xFFFF
    assert (await c.sunspec_modelle(1)) == {1: 40002, 124: 40006}
    # SMA Smart Energy: Lesen und Betriebsarten
    srv.reg.update({30845: 0, 30846: 55, 31393: 0, 31394: 1200, 31395: 0, 31396: 0})
    u = MG.Umgebung(http=lambda: None)
    sma = S.SmaHybrid({"host": "127.0.0.1", "port": port, "unit": 3, "max_lade_w": 4000, "max_entlade_w": 3000}, u)
    r = await sma.lesen(); assert r == {"soc": 55, "akku_w": 1200}, r
    srv.log.clear(); await sma.modus("laden", 90)
    assert (40236, 2289) in srv.log and (40795, 4000) in srv.log and (40799, 0) in srv.log, srv.log
    srv.log.clear(); await sma.modus("halten", None)
    assert (40236, 2424) in srv.log and (40799, 0) in srv.log and (40795, 4000) in srv.log
    # Huawei: Zwangsladen und Stopp
    srv.log.clear(); hw = S.Huawei({"host": "127.0.0.1", "port": port, "max_lade_w": 5000, "max_entlade_w": 5000}, u)
    await hw.modus("laden", 90); assert (47100, 1) in srv.log and (47247, 5000) in srv.log
    srv.log.clear(); await hw.modus("normal", None); assert (47100, 0) in srv.log and (47077, 5000) in srv.log
    # Marstek über RTU-Wandler
    rsrv = Server(rtu=True); rs = await asyncio.start_server(rsrv.handle, "127.0.0.1", 0); rport = rs.sockets[0].getsockname()[1]
    rsrv.reg.update({34002: 650, 30006: 0x10000 - 300})  # 65 %, AC −300 W = lädt 300 W
    ms = S.Marstek({"host": "127.0.0.1", "port": rport, "rtu": True, "max_lade_w": 2500, "max_entlade_w": 800}, u)
    r = await ms.lesen(); assert r == {"soc": 65.0, "akku_w": 300}, r
    await ms.sollwert(500); assert (42000, 21930) in rsrv.log and (42021, 500) in rsrv.log and (42010, 2) in rsrv.log
    rsrv.log.clear(); await ms.selbst(); assert (42000, 21947) in rsrv.log and (43000, 1) in rsrv.log
    # Manager: Regelung Nulleinspeisung mit Marstek
    netz = [400.0]; gesetzt = {}
    u2 = MG.Umgebung(http=lambda: None, setzen=lambda e, v, a: gesetzt.__setitem__(e, v), netz_w=lambda: netz[0])
    mg = MG.GeraeteManager(u2)
    cfg = MG.geraete_pruefen([{"art": "speicher", "treiber": "marstek", "name": "Venus E", "host": "127.0.0.1", "port": rport, "rtu": True, "steuern": True, "normal_selbst": False, "max_entlade_w": 800, "max_lade_w": 2500}])
    await mg.setzen(cfg)
    g = mg.geraete["venus_e"]
    rsrv.reg[30006] = 0  # gibt nichts ab
    rsrv.log.clear(); await mg.runde()
    assert gesetzt["sensor.hauszentrale_venus_e_soc"] == 65.0
    assert g.sollwert == 380 and (42021, 380) in rsrv.log, (g.sollwert, rsrv.log)  # 400 W Bezug − 20 W Rest
    netz[0] = -1000; rsrv.reg[30006] = 380; g.gelesen_at = 0; await mg.runde()
    assert g.sollwert == -640, g.sollwert  # 380 Abgabe − 1000 Überschuss − 20 → lädt 640 W
    mg.speicher_setzen("halten"); netz[0] = 500; rsrv.reg[30006] = 0; g.gelesen_at = 0; await mg.runde()
    assert g.sollwert == 0, g.sollwert  # halten: nicht entladen
    mg.speicher_setzen("laden", 90); g.gelesen_at = 0; await mg.runde()
    assert g.sollwert == -2500 and (42010, 1) in rsrv.log
    mg.speicher_setzen("laden", 60); g.gelesen_at = 0; await mg.runde()  # Ziel erreicht → halten
    assert g.aktion == "halten"
    assert mg.kann() == {"steuern": True, "halten": True, "laden": True}
    # Beobachten: nichts schreiben
    u2.darf_steuern = lambda: False; rsrv.log.clear(); g.gelesen_at = 0; await mg.runde()
    assert not rsrv.log and g.aktion == "beobachten"
    await mg.stoppen(); await c.schliessen(); await sma.schliessen(); await hw.schliessen(); await ms.schliessen()
    ss.close(); rs.close()

asyncio.run(main())

# ---------- HTTP-Geräte mit nachgebauter Sitzung
class Antwort:
    def __init__(s, daten, status=200): s.d, s.status = daten, status
    async def __aenter__(s): return s
    async def __aexit__(s, *a): return False
    async def text(s): return json.dumps(s.d)
class Sitzung:
    def __init__(s, routen): s.r = routen; s.post_log = []
    def _finde(s, url):
        for k, v in s.r.items():
            if k in url: return v
        return {}
    def get(s, url, **kw): return Antwort(s._finde(url))
    def request(s, m, url, **kw):
        if m == "POST": s.post_log.append((url, kw.get("json")))
        return Antwort(s._finde(url))
    def post(s, url, **kw): s.post_log.append((url, kw.get("json"))); return Antwort({})

async def http_tests():
    ses = Sitzung({"/shelly": {"gen": 2}, "Shelly.GetStatus": {"switch:0": {"output": True, "apower": 812.4, "aenergy": {"total": 12345}}, "em:0": {"total_act_power": -1500.2}, "temperature:100": {"tC": 41.2}}, "Switch.Set": {}})
    u = MG.Umgebung(http=lambda: ses)
    sh = K.Shelly({"host": "1.2.3.4"}, u); r = await sh.lesen()
    assert r["schalter"] == {"0": True} and r["werte"]["netz"] == (-1500.2, "W") and r["werte"]["energie_0"] == (12.345, "kWh") and r["werte"]["temperatur_100"][0] == 41.2
    tas = Sitzung({"Status%2010": {"StatusSNS": {"ENERGY": {"Power": 230, "Total": 5.5}, "SML": {"Power_curr": 640}}}, "Power0": {"POWER1": "ON", "POWER2": "OFF"}})
    t = K.Tasmota({"host": "1.2.3.5"}, MG.Umgebung(http=lambda: tas)); r = await t.lesen()
    assert r["schalter"] == {"1": True, "2": False} and r["werte"]["netz"] == (640, "W") and r["werte"]["energy_power"] == (230, "W")
    zs = Sitzung({"/properties/report": {"sn": "HOA123", "properties": {"electricLevel": 71, "outputPackPower": 0, "packInputPower": 350, "solarInputPower": 120}}})
    z = S.Zendure({"host": "1.2.3.6", "max_entlade_w": 800}, MG.Umgebung(http=lambda: zs))
    r = await z.lesen(); assert r["soc"] == 71 and r["akku_w"] == -350 and r["sn"] == "HOA123"
    z.werte.update(r); await z.sollwert(600)
    assert zs.post_log[-1][1] == {"sn": "HOA123", "properties": {"acMode": 2, "inputLimit": 0, "outputLimit": 600}}, zs.post_log
    await z.sollwert(-400); assert zs.post_log[-1][1]["properties"] == {"acMode": 1, "outputLimit": 0, "inputLimit": 400}
    assert any(p[1]["properties"] == {"smartMode": 1} for p in zs.post_log)
    # Hoymiles über MQTT
    gesendet = []; abos = {}
    async def abo(thema, cb): abos[thema] = cb; return lambda: None
    async def senden(thema, p): gesendet.append((thema, p))
    hu = MG.Umgebung(http=lambda: None, mqtt_abo=abo, mqtt_senden=senden)
    hm = S.HoymilesMsA2({"sn": "MSA-280012345678", "max_entlade_w": 800, "max_lade_w": 1000}, hu)
    try:
        await hm.lesen(); assert False
    except S.GeraetFehler:
        pass
    abos["homeassistant/sensor/MSA-280012345678/quick/state"](json.dumps({"soc": 5420, "bat_p": 2500}))
    r = await hm.lesen(); assert r["soc"] == 54.2 and r["akku_w"] == -250, r
    await hm.sollwert(300); assert gesendet[-2] == ("homeassistant/select/MSA-280012345678/ems_mode/command", "mqtt_ctrl") and gesendet[-1][1] == "300.0"
    await hm.selbst(); assert gesendet[-1][1] == "general"
asyncio.run(http_tests())

# ---------- Einstellungen prüfen
try:
    MG.geraete_pruefen([{"art": "speicher", "treiber": "gibtsnicht"}]); assert False
except ValueError:
    pass
try:
    MG.geraete_pruefen([{"art": "speicher", "treiber": "huawei", "host": "1.2.3.4; rm -rf"}]); assert False
except ValueError:
    pass
l = MG.geraete_pruefen([{"art": "klein", "treiber": "shelly", "name": "Heizstab"}, {"art": "klein", "treiber": "shelly", "name": "Heizstab"}])
assert [x["id"] for x in l] == ["heizstab", "heizstab_2"]
print("v60 geraete ok")
