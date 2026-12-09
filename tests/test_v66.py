"""v6.6: Bidirektionales Laden – Auto als Hausspeicher (V2H), V2G optional, Abfahrt, Fahrreserve, Energieplan."""
import asyncio, struct, sys, time, types, importlib
from datetime import datetime, timedelta, timezone
REPO = "@@REPO@@"
pkg = types.ModuleType("hzb"); pkg.__path__ = [REPO + "/custom_components/s21_heizung/geraete"]; sys.modules["hzb"] = pkg
BI = importlib.import_module("hzb.bidi"); MG = importlib.import_module("hzb.manager"); KAT = importlib.import_module("hzb.katalog")

TZ = timezone(timedelta(hours=1))
abend = datetime(2026, 12, 7, 19, 0, tzinfo=TZ)            # Montag
cfg = MG.geraete_pruefen([{"art": "bidi", "treiber": "bidi_register", "name": "ID.4", "host": "1.2.3.4", "abfahrt": "07:00", "abfahrt_tage": "12345",
                           "kap_kwh": 77, "max_lade_w": 11000, "max_entlade_w": 10000, "min_soc": 40, "ziel_soc": 80}])[0]
assert cfg["id"] == "id_4" and cfg["bidi_modus"] == "v2h" and cfg["haus_vorrang"] and not cfg["v2g"] and cfg["abfahrt_tage"] == "12345"
try:
    MG.geraete_pruefen([{"art": "bidi", "treiber": "bidi_mqtt", "abfahrt": "25:99"}]); raise SystemExit("Abfahrt nicht geprüft")
except ValueError:
    pass
assert MG.geraete_pruefen([{"art": "bidi", "treiber": "bidi_http", "min_soc": 50, "ziel_soc": 30}])[0]["ziel_soc"] == 50  # Ziel nie unter Reserve

# ---------- Abfahrt
assert BI.naechste_abfahrt(abend, cfg) == datetime(2026, 12, 8, 7, 0, tzinfo=TZ)
fr = datetime(2026, 12, 11, 19, 0, tzinfo=TZ)              # Freitagabend → Montag
assert BI.naechste_abfahrt(fr, cfg) == datetime(2026, 12, 14, 7, 0, tzinfo=TZ)
assert BI.naechste_abfahrt(abend, {**cfg, "abfahrt": ""}) is None
assert abs(BI.lade_stunden(40, 80, cfg) - 0.4 * 77 / (11 * 0.9)) < 1e-6
g = BI.entlade_grenze(80, 40, abend + timedelta(hours=12), abend, cfg)
assert g == 40, g                                          # 12 h reichen locker zum Nachladen
g = BI.entlade_grenze(80, 40, abend + timedelta(hours=2), abend, cfg)
assert 60 < g < 80, g                                      # 1 h Zeit (+1 h Puffer) → nur wenig entladen

# ---------- Regler
R = BI.BidiRegler(); m = 1000.0
assert R.schritt("v2h", "normal", 800, 0, 70, False, cfg, abend, m) == 0 and R.grund == "kein Auto"
# Haus zieht 800 W, kein Hausspeicher → Auto deckt
w = R.schritt("v2h", "normal", 820, 0, 70, True, cfg, abend, m); assert w == -800, (w, R.grund)
w = R.schritt("v2h", "normal", 30, -800, 70, True, cfg, abend, m); assert w == -810, w           # nachregeln
# Fahrreserve
w = R.schritt("v2h", "normal", 900, 0, 40.2, True, cfg, abend, m); assert w == 0 and "Grenze" in R.grund, R.grund
w = R.schritt("v2h", "normal", 900, 0, 30, True, cfg, abend, m); assert w == 11000 and "Fahrreserve" in R.grund
# Ladestand unbekannt → nie entladen
w = R.schritt("v2h", "normal", 900, 0, None, True, cfg, abend, m); assert w == 0 and "unbekannt" in R.grund
# Abfahrt sichern: 05:00, 45 % → 80 % braucht ~2,7 h
frueh = datetime(2026, 12, 8, 5, 0, tzinfo=TZ)
w = R.schritt("v2h", "normal", 900, 0, 45, True, cfg, frueh, m); assert w == 11000 and "Abfahrt" in R.grund, R.grund
# vor der Abfahrt nicht mehr tief entladen
w = R.schritt("v2h", "normal", 900, 0, 50, True, cfg, datetime(2026, 12, 8, 4, 0, tzinfo=TZ), m); assert w == 0 and "54" in R.grund, (w, R.grund)
assert R.schritt("v2h", "normal", 900, 0, 70, True, cfg, datetime(2026, 12, 8, 4, 0, tzinfo=TZ), m) == -880   # 70 % > Grenze 54 %
# Plan: halten (Netz billig) / laden (günstig) / Modi
assert R.schritt("v2h", "halten", 900, 0, 70, True, cfg, abend, m) == 0 and "aufheben" in R.grund
assert R.schritt("v2h", "laden", 0, 0, 70, True, cfg, abend, m) == 11000
assert R.schritt("v2h", "laden", 0, 0, 85, True, cfg, abend, m) <= 0          # Ziel schon erreicht
assert R.schritt("pv", "normal", 900, 0, 70, True, cfg, abend, m) == 0 and "PV" in R.grund
assert R.schritt("schnell", "normal", 900, 0, 70, True, cfg, abend, m) == 11000
assert R.schritt("aus", "laden", 900, 0, 10, True, cfg, abend, m) == 0
# V2G nur wenn erlaubt
assert R.schritt("v2h", "einspeisen", 0, 0, 75, True, cfg, abend, m) >= 0
assert R.schritt("v2h", "einspeisen", 0, 0, 75, True, {**cfg, "v2g": True}, abend, m) == -10000
assert R.schritt("v2h", "einspeisen", 0, 0, 55, True, {**cfg, "v2g": True}, abend, m) >= 0     # unter v2g_min_soc
# Hausspeicher zuerst: kleiner Bezug → Totband, Hausspeicher hat noch → Auto nimmt zurück
assert R.schritt("v2h", "normal", 100, 0, 70, True, cfg, abend, m, haus_soc=60, haus_min=10) == 0
w = R.schritt("v2h", "normal", 900, -1000, 70, True, cfg, abend, m, haus_soc=60, haus_min=10); assert w == -800, w
w = R.schritt("v2h", "normal", 900, 0, 70, True, cfg, abend, m, haus_soc=11, haus_min=10); assert w == -880, w  # Hausspeicher leer
# PV-Überschuss laden mit Anlaufverzögerung; Hausspeicher (voll) bekommt zuerst
mit = datetime(2026, 12, 8, 12, 0, tzinfo=TZ)
R2 = BI.BidiRegler()
assert R2.schritt("v2h", "normal", -3000, 0, 60, True, cfg, mit, 0.0, haus_soc=98) == 0
w = R2.schritt("v2h", "normal", -3000, 0, 60, True, cfg, mit, 61.0, haus_soc=98); assert w == 3020, w
w = R2.schritt("v2h", "normal", -500, 3020, 60, True, cfg, mit, 70.0, haus_soc=98); assert w == 3540, w
R3 = BI.BidiRegler()
R3.schritt("v2h", "normal", -3000, 0, 60, True, cfg, mit, 0.0, haus_soc=50)
assert R3.schritt("v2h", "normal", -3000, 0, 60, True, cfg, mit, 100.0, haus_soc=50) == 0   # Hausspeicher lädt zuerst

# ---------- Planung
t0 = datetime(2026, 12, 7, 18, 0, tzinfo=TZ)
preise = [0.38, 0.40, 0.36, 0.30, 0.25, 0.20, 0.18, 0.17, 0.19, 0.22, 0.30, 0.34, 0.36]
st = [{"t": (t0 + timedelta(hours=i)).isoformat(), "preis": p, "einsp": 0.08, "pv": 0.0, "haus": 0.6, "dauer": 1.0} for i, p in enumerate(preise)]
pl = BI.auto_planen(st, t0, 50, cfg)
laden = [i for i, x in enumerate(pl) if x["aktion"] == "laden"]
assert laden and set(laden) <= {5, 6, 7, 8} and 7 in laden, pl              # günstigste Stunden vor 07:00
assert all(x["aktion"] != "einspeisen" for x in pl)
assert any(x["aktion"] == "halten" for x in pl)
pl2 = BI.auto_planen(st, t0, 50, {**cfg, "v2g": True, "v2g_ab_ct": 39})
assert pl2[1]["aktion"] == "einspeisen" and pl2[0]["aktion"] != "einspeisen", pl2[:2]
assert BI.auto_planen([], t0, 50, cfg) == []
flach = [{**s, "preis": 0.30} for s in st]
assert all(x["aktion"] in ("normal", "laden") for x in BI.auto_planen(flach, t0, 79, cfg))

# ---------- Katalog
k = KAT.katalog()
assert {x["id"] for x in k["bidi"]} >= {"bidi_register", "bidi_mqtt", "bidi_http", "quasar2", "bmw_pro"} and "MiSpeL" in k["v2g_hinweis"]
assert all(x["treiber"] in (None, *BI.BIDI_TREIBER) for x in k["bidi"])


# ---------- Modbus-Treiber und Manager
class Server:
    def __init__(s): s.reg = {}; s.log = []
    async def handle(s, r, w):
        try:
            while True:
                kopf = await r.readexactly(7); tid, _, l, unit = struct.unpack(">HHHB", kopf)
                pdu = await r.readexactly(l - 1); fc = pdu[0]
                if fc in (3, 4):
                    a, n = struct.unpack(">HH", pdu[1:5])
                    ant = bytes([fc, n * 2]) + b"".join(struct.pack(">H", s.reg.get(a + i, 0)) for i in range(n))
                elif fc == 6:
                    a, v = struct.unpack(">HH", pdu[1:5]); s.reg[a] = v; s.log.append((6, a, [v])); ant = pdu[:5]
                else:
                    a, n = struct.unpack(">HH", pdu[1:5]); vals = list(struct.unpack(f">{n}H", pdu[6:6 + n * 2]))
                    for i, v in enumerate(vals): s.reg[a + i] = v
                    s.log.append((16, a, vals)); ant = pdu[:5]
                w.write(struct.pack(">HHHB", tid, 0, len(ant) + 1, unit) + ant); await w.drain()
        except asyncio.IncompleteReadError:
            pass


def i32(v):
    b = struct.pack(">i", int(v)); return list(struct.unpack(">HH", b))


async def mb():
    srv = Server(); ss = await asyncio.start_server(srv.handle, "127.0.0.1", 0); port = ss.sockets[0].getsockname()[1]
    reg = {"leistung": {"adr": 100, "typ": "i32", "laden_positiv": False}, "soc": {"adr": 110, "typ": "u16", "skal": 0.1},
           "steckt": {"adr": 111, "typ": "u16", "werte": "2,3"}, "soll": {"adr": 200, "typ": "i32", "laden_positiv": True},
           "start": [[210, "u16", 1]], "stopp": [[210, "u16", 0]]}
    srv.reg[100], srv.reg[101] = i32(-1500)   # Box meldet + = entladen → wir drehen um
    srv.reg[110] = 655; srv.reg[111] = 2
    netz = {"w": 1200.0}
    u = MG.Umgebung(http=lambda: None, netz_w=lambda: netz["w"])
    mg = MG.GeraeteManager(u)
    await mg.setzen(MG.geraete_pruefen([{"art": "bidi", "treiber": "bidi_register", "name": "Auto", "host": "127.0.0.1", "port": port, "register": reg,
                                         "steuern": True, "abfahrt": "", "kap_kwh": 60, "max_entlade_w": 5000}]))
    g = mg.geraete["auto"]
    await g.lesen()
    assert not g.fehler and g.werte == {"w": 1500.0, "soc": 65.5, "auto": True}, (g.fehler, g.werte)
    srv.reg[100], srv.reg[101] = i32(0)
    await g.lesen()
    await mg._bidi(g, time.monotonic())
    assert srv.log[-2] == (6, 210, [1]) and srv.log[-1][1] == 200, srv.log[-3:]
    gesetzt = struct.unpack(">i", struct.pack(">HH", *srv.log[-1][2]))[0]
    assert gesetzt == -1180, gesetzt                        # 1200 W Bezug − 20 W Restbezug → Auto gibt 1180 W
    assert mg.auto_entlade_w() == 0 and g.sollwert == -1180
    a = mg.anzeige()["geraete"][0]
    assert a["art"] == "bidi" and a["bidi_modus"] == "v2h" and a["sollwert"] == -1180 and a["bidi"]["min_soc"] == 40
    mg.bidi_plan_setzen("auto", "halten", "billig")
    g.gesendet_at = 0
    await mg._bidi(g, time.monotonic())
    assert srv.log[-1] == (6, 210, [0]) and g.sollwert == 0, srv.log[-2:]   # 0 W → Stopp-Folge
    mg.bidi_modus("auto", "aus")
    try:
        mg.bidi_modus("auto", "quatsch"); raise SystemExit("Modus nicht geprüft")
    except Exception as e:  # noqa: BLE001
        assert "unbekannt" in str(e)
    await mg.stoppen(); ss.close()
asyncio.run(mb())


# ---------- MQTT-Treiber
async def mq():
    abos, gesendet = {}, []
    async def abo(t, cb):
        abos[t] = cb; return lambda: None
    async def senden(t, p):
        gesendet.append((t, p))
    u = MG.Umgebung(http=lambda: None, mqtt_abo=abo, mqtt_senden=senden)
    t = BI.BidiMqtt({"register": {"t_leistung": "a/p", "t_soc": "a/soc", "t_steckt": "a/plug", "t_soll": "a/set", "json_feld": "v"}}, u)
    try:
        await t.lesen(); raise SystemExit("ohne Nachricht kein Wert")
    except BI.GeraetFehler:
        pass
    abos["a/p"]('{"v": -2000}'); abos["a/soc"]("71"); abos["a/plug"]("true")
    r = await t.lesen(); assert r == {"w": -2000.0, "soc": 71.0, "auto": True}, r
    await t.leistung(-1500); assert gesendet[-1] == ("a/set", "-1500")
asyncio.run(mq())
assert BI._pfad({"a": {"b": [1, 2, 3]}}, "a.b.2") == 3 and BI._pfad({}, "x.y") is None
print("v66 ok")
