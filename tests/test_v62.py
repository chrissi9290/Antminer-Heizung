"""v6.2: Hoymiles HYS (Cloud), Aufteilung mehrerer Speicher, Wallboxen, Wärmepumpen direkt, Notstrom, Speicher-Rechner."""
import asyncio, json, struct, sys, time, types, importlib
from datetime import datetime, timedelta, timezone
REPO = "@@REPO@@"
pkg = types.ModuleType("hzg"); pkg.__path__ = [REPO + "/custom_components/s21_heizung/geraete"]; sys.modules["hzg"] = pkg
M = importlib.import_module("hzg.modbus"); S = importlib.import_module("hzg.speicher"); MG = importlib.import_module("hzg.manager")
WB = importlib.import_module("hzg.wallbox"); WP = importlib.import_module("hzg.wp"); KAT = importlib.import_module("hzg.katalog")
sys.path.insert(0, REPO + "/custom_components/s21_heizung")
import importlib.util
def lade(name):
    spec = importlib.util.spec_from_file_location(name, f"{REPO}/custom_components/s21_heizung/{name}.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
NS = lade("notstrom"); SR = lade("speicherrechner")

# ---------- f64
assert abs(M.decode(M.encode(1234.5678, "f64"), "f64") - 1234.5678) < 1e-9

# ---------- mehrere Speicher aufteilen
A = {"id": "a", "soc": 80, "kap": 10, "min": 10, "max_lade": 3000, "max_entlade": 3000, "prio": 1}
B = {"id": "b", "soc": 45, "kap": 2, "min": 10, "max_lade": 800, "max_entlade": 800, "prio": 1}
r = MG.aufteilen(1000, [A, B])
assert abs(r["a"] + r["b"] - 1000) < 1 and r["a"] > r["b"] > 0, r          # mehr Energie → größerer Anteil
r = MG.aufteilen(-1000, [A, B]); assert r["a"] < 0 and r["b"] < 0 and abs(r["a"] + r["b"] + 1000) < 1
r = MG.aufteilen(5000, [A, B]); assert r == {"a": 3000.0, "b": 800.0}, r     # Grenzen
r = MG.aufteilen(1000, [A, {**B, "prio": 2}]); assert r == {"a": 1000.0, "b": 0.0}, r  # Rangfolge
r = MG.aufteilen(3500, [A, {**B, "prio": 2}]); assert r == {"a": 3000.0, "b": 500.0}, r
r = MG.aufteilen(500, [{**A, "soc": 10}, B]); assert r["a"] == 0 and r["b"] == 500, r  # leerer Speicher gibt nichts
assert MG.aufteilen(0.5, [A, B]) == {"a": 0.0, "b": 0.0}

# ---------- Wallbox-Regler
R = WB.WbRegler(); cfg = {"min_a": 6, "max_a": 16, "phasen_max": 3}; t0 = 1000.0
a, ph = R.schritt("pv", 5000, cfg, t0, True); assert a == 0 and not R.an           # wartet 60 s
a, ph = R.schritt("pv", 5000, cfg, t0 + 61, True); assert R.an and ph == 3 and 6 <= a <= 7.3, (a, ph)
a, ph = R.schritt("pv", 2000, cfg, t0 + 400, True); assert ph == 1 and 8 < a < 9, (a, ph)   # auf 1 Phase
a, ph = R.schritt("pv", 500, cfg, t0 + 410, True); assert R.an and a == 6                 # kurz zu wenig: weiter mit Minimum
a, ph = R.schritt("pv", 500, cfg, t0 + 600, True); assert not R.an and a == 0             # nach 3 min aus
a, ph = R.schritt("minpv", 0, cfg, t0 + 700, True); assert a == 6
a, ph = R.schritt("schnell", 0, cfg, t0 + 1100, True); assert a == 16 and ph == 3
a, ph = R.schritt("aus", 9000, cfg, t0 + 1200, True); assert a == 0
R2 = WB.WbRegler(); a, ph = R2.schritt("minpv", 9000, cfg, 0, False, 3); assert ph == 3 and int(a) == 13, (a, ph)

# ---------- Notstrom: Warnungen filtern
jetzt = datetime(2026, 7, 1, 12, tzinfo=timezone.utc)
def al(sev, ev, h0, h1): return {"severity": sev, "event_de": ev, "headline_de": ev, "onset": (jetzt + timedelta(hours=h0)).isoformat(), "expires": (jetzt + timedelta(hours=h1)).isoformat()}
w = NS.warnungen_pruefen([al("severe", "UNWETTER mit GEWITTER", 2, 5), al("severe", "STARKE HITZE", 0, 8), al("moderate", "STURMBÖEN", 0, 3), al("extreme", "ORKAN", 9, 12), al("severe", "SCHWERES GEWITTER", -5, -1)], "severe", jetzt)
assert [x["ereignis"] for x in w] == ["UNWETTER mit GEWITTER"], w
assert len(NS.warnungen_pruefen([al("moderate", "STURMBÖEN", 0, 3)], "moderate", jetzt)) == 1

class C:
    def __init__(s, st): s.st = st; s.eplan = types.SimpleNamespace(_at=0)
    def cfg(s, k): return s.st.get(k)
n = NS.Notstrom(C({"notstrom_aktiv": 1, "notstrom_soc": 60}))
assert n.aktiv() == (False, "") and n.reserve() == 60
n.warnungen = w; assert n.aktiv()[0] and "GEWITTER" in n.aktiv()[1]
n2 = NS.Notstrom(C({})); n2.hand(3); assert n2.aktiv() == (True, "Notstrom-Reserve von Hand"); n2.hand(0); assert not n2.aktiv()[0]

# ---------- Speicher-Rechner
tag = []
for h in range(24):
    pv = max(0.0, 3.0 - abs(h - 13) * 0.6)  # Mittagsspitze
    haus = 0.4 + (0.8 if 17 <= h <= 22 else 0)
    preis = 0.32
    tag.append([pv, haus, preis])
verlauf = tag * 10
assert not SR.rechnen(tag * 3, 5)["ok"]
e = SR.rechnen(verlauf, 5.0, 0.9, 500.0, 0.08)
assert e["ok"] and e["tage"] == 10 and len(e["zeilen"]) == 3
sp = [z["ersparnis_jahr"] for z in e["zeilen"]]
assert 0 < sp[0] <= sp[1] <= sp[2] and sp[2] - sp[1] <= sp[1] - sp[0] <= sp[0], sp   # jede weitere kWh bringt weniger
assert e["zeilen"][0]["autarkie"] >= e["jetzt"]["autarkie"]
assert e["jetzt"]["ersparnis_ggu_ohne"] > 0
assert e["zeilen"][0]["amortisation_j"] == round(5 * 500 / e["zeilen"][0]["ersparnis_jahr"], 1)
# dynamisch: billige Nacht, teurer Abend → Nachladen lohnt mehr
dyn = [[p, hh, (0.12 if i < 5 else 0.45 if 17 <= i <= 21 else 0.3)] for i, (p, hh, _) in enumerate(tag)] * 10
d1 = SR.simulieren(dyn, 10, arbitrage=False); d2 = SR.simulieren(dyn, 10, arbitrage=True)
assert d2["kosten"] <= d1["kosten"], (d1, d2)

# ---------- Katalog
k = KAT.katalog()
hy = next(x for x in k["speicher"] if x["id"] == "hoymiles_hybrid")
assert hy["treiber"] == "hoymiles_cloud" and len(hy["anleitung"]) >= 5 and "benutzer" in hy["felder"]
assert {x["treiber"] for x in k["wallboxen"] if x["treiber"]} == set(WB.WALLBOXEN)
assert {x["treiber"] for x in k["wp_modbus"]} == set(WP.WAERMEPUMPEN_DIREKT)
assert all(x["treiber"] in S.TREIBER for x in k["speicher"] if x.get("treiber"))
# Einstellungen
l = MG.geraete_pruefen([{"art": "wallbox", "treiber": "goe", "name": "Garage", "max_a": 40, "min_a": 3, "wb_modus": "quatsch"},
                        {"art": "wp", "treiber": "lambda", "name": "WP"}, {"art": "speicher", "treiber": "hoymiles_cloud", "benutzer": "a@b.de", "passwort": "x", "prio": 0}])
assert l[0]["max_a"] == 32 and l[0]["min_a"] == 6 and l[0]["wb_modus"] == "pv" and l[1]["art"] == "wp" and l[2]["prio"] == 1

# ---------- HTTP nachgebaut
class Antwort:
    def __init__(s, daten, status=200): s.d, s.status = daten, status
    async def __aenter__(s): return s
    async def __aexit__(s, *a): return False
    async def text(s): return json.dumps(s.d)
    async def json(s): return s.d
class Sitzung:
    def __init__(s, routen): s.r = routen; s.log = []
    def _finde(s, url, daten=None):
        for k, v in s.r.items():
            if k in url: return v(daten) if callable(v) else v
        return {}
    def get(s, url, **kw): s.log.append(("GET", url, None)); return Antwort(s._finde(url))
    def post(s, url, **kw): s.log.append(("POST", url, kw.get("json"))); return Antwort(s._finde(url, kw.get("json")))
    def request(s, m, url, **kw): s.log.append((m, url, kw.get("json"))); return Antwort(s._finde(url, kw.get("json")))

async def http_tests():
    # Hoymiles HYS über die Cloud – Anmeldung ohne Salz, Anlage, Werte, Betriebsarten
    rechte = {"ok": True}
    def lesen(d):
        return {"status": "0", "message": "success", "data": "J1"}
    def status(d):
        if not rechte["ok"]:
            return {"status": "0", "message": "success", "data": {"code": 1, "message": "DTO input error", "data": []}}
        return {"status": "0", "message": "success", "data": {"code": 0, "data": {"mode": 1, "data": {"k_1": {"reserve_soc": 10}, "k_2": {"reserve_soc": 10, "date": []}, "k_3": {"reserve_soc": 100}, "k_5": {"reserve_soc": 100, "max_power": 50.0}}}}}
    ses = Sitzung({
        "pre-insp": {"status": "0", "data": {"n": "NONCE", "a": None}},
        "auth/login": lambda d: {"status": "0", "message": "success", "data": {"token": "TOK"}} if d and d.get("ch", "").count(".") == 1 else {"status": "7", "message": "invalid credentials"},
        "select_by_page": {"status": "0", "data": {"list": [{"id": 4711, "name": "Haus"}]}},
        "count_station_real_data": {"status": "0", "data": {"real_power": "2150", "reflux_station_data": {"bms_soc": "63", "bms_power": "900", "grid_power": "-120", "flows": [{"out": 1, "in": 10}]}}},
        "setting/read": lesen, "setting/write": {"status": "0", "message": "success", "data": "J2"}, "setting/status": status,
    })
    u = MG.Umgebung(http=lambda: ses)
    orig = asyncio.sleep
    async def schnell(s, *a): await orig(0)
    S.asyncio.sleep = schnell
    try:
        hc = S.HoymilesCloud({"benutzer": "a@b.de", "passwort": "geheim", "min_soc": 15, "max_lade_w": 3000}, u)
        r = await hc.lesen()
        assert r["soc"] == 63 and r["akku_w"] == 900 and r["pv_w"] == 2150 and r["sn"] == "4711" and r["schreibrecht"] is True, r
        assert any(x[1].endswith("/iam/pub/3/auth/login") and x[2]["n"] == "NONCE" for x in ses.log)
        assert set(hc.modi) == {1, 2, 3, 5}
        hc.werte.update(r)
        await hc.modus("halten", None)
        w = [x for x in ses.log if x[1].endswith("setting/write")][-1][2]
        assert w == {"action": 1013, "data": {"sid": 4711, "data": {"mode": 1, "data": {"reserve_soc": 63}}}}, w
        await hc.modus("normal", None)
        assert [x for x in ses.log if x[1].endswith("setting/write")][-1][2]["data"]["data"] == {"mode": 1, "data": {"reserve_soc": 15}}
        await hc.modus("laden", 80)
        assert [x for x in ses.log if x[1].endswith("setting/write")][-1][2]["data"]["data"] == {"mode": 5, "data": {"reserve_soc": 80, "max_power": 100.0}}
        # ohne Zwangsladen: Notstrom-Modus mit Reserve = Ziel
        del hc.modi[5]; await hc.modus("laden", 70)
        assert [x for x in ses.log if x[1].endswith("setting/write")][-1][2]["data"]["data"]["mode"] == 3
        # Konto ohne Rechte → klare Meldung, Werte trotzdem lesbar
        rechte["ok"] = False
        hc2 = S.HoymilesCloud({"benutzer": "a@b.de", "passwort": "geheim"}, u)
        r = await hc2.lesen(); assert r["schreibrecht"] is False and "Installateur" in r["hinweis"], r
        try:
            await hc2.modus("halten", None); assert False
        except S.GeraetFehler as e:
            assert "Installateur" in str(e)
        # Manager: Cloud-Speicher schaltet nur bei Änderung, nicht stündlich
        rechte["ok"] = True
        mg = MG.GeraeteManager(u)
        await mg.setzen(MG.geraete_pruefen([{"art": "speicher", "treiber": "hoymiles_cloud", "name": "HYS", "benutzer": "a", "passwort": "b", "steuern": True}]))
        g = mg.geraete["hys"]; await g.lesen(); n0 = len([x for x in ses.log if "setting/write" in x[1]])
        mg.speicher_setzen("halten"); await mg._steuern(g); await mg._steuern(g)
        g.gesendet_at -= 4000; await mg._steuern(g)
        assert len([x for x in ses.log if "setting/write" in x[1]]) == n0 + 1
        assert g.t.lese_intervall if hasattr(g.t, "lese_intervall") else True
    finally:
        S.asyncio.sleep = orig

    # go-e
    gs = Sitzung({"/api/status": {"car": 2, "amp": 10, "frc": 0, "psm": 2, "nrg": [230, 230, 230, 0, 10, 10, 10, 2300, 2300, 2300, 0, 6900], "eto": 123456}, "/api/set": {"amp": True, "frc": True, "psm": True}})
    ge = WB.GoE({"host": "1.2.3.4"}, MG.Umgebung(http=lambda: gs))
    r = await ge.lesen(); assert r["w"] == 6900 and r["auto"] and r["laedt"] and r["phasen"] == 3 and abs(r["kwh"] - 123.456) < 1e-6, r
    await ge.strom(8); assert gs.log[-1][1].endswith("/api/set?amp=8&frc=2")
    await ge.strom(0); assert gs.log[-1][1].endswith("/api/set?frc=1")
    await ge.phasen(1); assert gs.log[-1][1].endswith("/api/set?psm=1")
    # Easee
    es = Sitzung({"accounts/login": {"accessToken": "T"}, "/state": {"chargerOpMode": 3, "totalPower": 7.2, "dynamicChargerCurrent": 10}, "/settings": {}})
    ea = WB.Easee({"benutzer": "x", "passwort": "y", "sn": "EH123"}, MG.Umgebung(http=lambda: es))
    r = await ea.lesen(); assert r["w"] == 7200 and r["laedt"]
    await ea.strom(12); assert es.log[-1][2] == {"dynamicChargerCurrent": 12.0}

    # Manager regelt Wallbox nach Überschuss (go-e)
    netz = {"w": -4500.0}
    um = MG.Umgebung(http=lambda: gs, netz_w=lambda: netz["w"])
    gs.r["/api/status"] = {"car": 3, "amp": 6, "frc": 1, "psm": 2, "nrg": [0] * 12}
    mg = MG.GeraeteManager(um)
    await mg.setzen(MG.geraete_pruefen([{"art": "wallbox", "treiber": "goe", "name": "Garage", "host": "1.2.3.4", "steuern": True, "wb_modus": "pv"}]))
    g = mg.geraete["garage"]; await g.lesen()
    g.wb._ueber_at = time.monotonic() - 100
    await mg._wallbox(g, time.monotonic())
    assert "amp=6&frc=2" in gs.log[-1][1] or "amp=" in gs.log[-1][1], gs.log[-3:]
    assert g.wb_a == 6, g.wb_a
asyncio.run(http_tests())

# ---------- Wärmepumpen und Alfen über nachgebautes Modbus
class Server:
    def __init__(s): s.reg = {}; s.inp = {}; s.log = []
    async def handle(s, r, w):
        try:
            while True:
                kopf = await r.readexactly(7); tid, _, l, unit = struct.unpack(">HHHB", kopf)
                pdu = await r.readexactly(l - 1); fc = pdu[0]
                if fc in (3, 4):
                    a, n = struct.unpack(">HH", pdu[1:5]); q = s.inp if fc == 4 else s.reg
                    ant = bytes([fc, n * 2]) + b"".join(struct.pack(">H", q.get(a + i, 0)) for i in range(n))
                elif fc == 6:
                    a, v = struct.unpack(">HH", pdu[1:5]); s.reg[a] = v; s.log.append((6, a, [v])); ant = pdu[:5]
                else:
                    a, n = struct.unpack(">HH", pdu[1:5]); vals = list(struct.unpack(f">{n}H", pdu[6:6 + n * 2]))
                    for i, v in enumerate(vals): s.reg[a + i] = v
                    s.log.append((16, a, vals)); ant = pdu[:5]
                w.write(struct.pack(">HHHB", tid, 0, len(ant) + 1, unit) + ant); await w.drain()
        except asyncio.IncompleteReadError:
            pass

async def mb_tests():
    srv = Server(); ss = await asyncio.start_server(srv.handle, "127.0.0.1", 0); port = ss.sockets[0].getsockname()[1]
    u = MG.Umgebung(http=lambda: None)
    la = WP.Lambda({"host": "127.0.0.1", "port": port}, u)
    await la.ueberschuss(2350); assert srv.log[-1] == (16, 102, [2350]), srv.log   # Funktion 16, int16
    srv.reg[103] = 1800; assert (await la.lesen())["w"] == 1800
    await la.ueberschuss(-50); assert srv.log[-1] == (16, 102, [0])
    idm = WP.Idm({"host": "127.0.0.1", "port": port}, u); await idm.ueberschuss(1500)
    assert srv.log[-1][0] == 16 and srv.log[-1][1] == 74 and abs(M.decode(srv.log[-1][2], "f32") - 1.5) < 1e-6
    st = WP.StiebelSg({"host": "127.0.0.1", "port": port}, u); await st.sg(3)
    assert [x[1:] for x in srv.log[-3:]] == [(4000, [1]), (4001, [1]), (4002, [0])], srv.log[-3:]
    await st.sg(1); assert [x[2][0] for x in srv.log[-2:]] == [0, 1]
    ni = WP.NibeSg({"host": "127.0.0.1", "port": port}, u); await ni.sg(3); assert srv.log[-1] == (6, 6008, [3])
    await ni.sg(2); assert srv.log[-1] == (6, 6008, [1])
    # Alfen
    srv.reg.update({1201: ord("C") << 8 | ord("2"), 1202: 0})
    for i, v in enumerate(M.encode(7300.0, "f32")): srv.reg[344 + i] = v
    for i, v in enumerate(M.encode(16.0, "f32")): srv.reg[1210 + i] = v
    srv.reg[1215] = 3
    al = WB.Alfen({"host": "127.0.0.1", "port": port}, u); r = await al.lesen()
    assert r["laedt"] and r["auto"] and r["w"] == 7300 and r["a"] == 16 and r["phasen"] == 3, r
    await al.strom(9); assert srv.log[-1][1] == 1210 and M.decode(srv.log[-1][2], "f32") == 9.0
    await al.phasen(1); assert srv.log[-1] == (6, 1215, [1])
    # Manager: WP bekommt Überschuss, Sperre meldet 0
    um = MG.Umgebung(http=lambda: None, netz_w=lambda: -2000.0)
    mg = MG.GeraeteManager(um)
    await mg.setzen(MG.geraete_pruefen([{"art": "wp", "treiber": "lambda", "name": "WP", "host": "127.0.0.1", "port": port, "steuern": True}]))
    g = mg.geraete["wp"]; await g.lesen()
    await mg._wp(g, time.monotonic()); assert srv.log[-1] == (16, 102, [3800]), srv.log[-1]   # 2000 Einspeisung + 1800 eigener Verbrauch
    mg.wp_sg_setzen(1); await mg._wp(g, time.monotonic() + 100); assert srv.log[-1] == (16, 102, [0])
    for x in (la, idm, st, ni, al): await x.schliessen()
    await mg.stoppen(); ss.close()
asyncio.run(mb_tests())
print("v62 ok")
