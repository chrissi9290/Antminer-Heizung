"""Heizungs-Optimierer (heizopt.py) – eigenständig mit kleinen Stubs."""
import sys, types, time, importlib.util, datetime as _d, json, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def mod(name, **kw):
    m = sys.modules.get(name) or types.ModuleType(name)
    for k, v in kw.items():
        setattr(m, k, v)
    sys.modules[name] = m
    teile = name.split(".")
    for i in range(1, len(teile)):
        sys.modules.setdefault(".".join(teile[:i]), types.ModuleType(".".join(teile[:i])))
    return m


UHR = {"jetzt": _d.datetime(2026, 12, 3, 14, 0)}
mod("homeassistant.util.dt", now=lambda: UHR["jetzt"])
sys.modules["homeassistant.util"].dt = sys.modules["homeassistant.util.dt"]


class St:
    def __init__(s, eid, state, **attr):
        s.entity_id, s.state, s.attributes = eid, state, attr


class States(dict):
    def get(s, k, d=None): return dict.get(s, k, d)
    def setze(s, eid, state, **a): s[eid] = St(eid, state, **a)


ST = States()
calls, sent, tasks = [], [], []


class Hass:
    states = ST
    def async_create_task(s, c): tasks.append(c)


SET = {"kessel": "wp", "wp_strompreis": 0.28, "wp_jaz": 3.5, "gaspreis": 0.12, "oelpreis": 1.6, "pelletpreis": 0.35, "wp_nenn_kw": 9, "wp_puffer": 0}

RAEUME = [
    {"id": "wohn", "name": "Wohnzimmer", "thermostate": ["climate.wohn"], "fenster": "", "eco": 18, "modus": "auto", "plan": [{"tage": [0, 1, 2, 3, 4, 5, 6], "von": "06:00", "bis": "22:00", "temp": 21}]},
    {"id": "bad", "name": "Bad", "thermostate": ["climate.bad"], "fenster": "", "eco": 18, "modus": "auto", "plan": [{"tage": [0, 1, 2, 3, 4, 5, 6], "von": "06:00", "bis": "22:00", "temp": 23}]},
    {"id": "kind", "name": "Kinderzimmer", "thermostate": ["climate.kind"], "fenster": "binary_sensor.kind_fenster", "eco": 17, "modus": "auto", "plan": []},
]
IST = {"wohn": 21.0, "bad": 22.9, "kind": 20.0}


class Raeume:
    lern = {"wohn": {"rate": 1.2}, "bad": {"rate": 1.0}, "kind": {"rate": 0.4}}
    def cfg(s): return {"liste": RAEUME}
    def ist(s, r): return IST.get(r["id"])
    lern_ist = ist
    def quelle(s, r): return "thermostat"


class Strat:
    def __init__(s):
        s.tage = {}
        s.plan = [{"tmax": 6.0}]
    def jaz_gemessen(s, n): return {"cop": 3.1}
    def cop_kurve(s): return [{"aussen": 0, "gemessen": 2.6, "datenblatt": 3.6}, {"aussen": 5, "gemessen": 3.2, "datenblatt": 4.0}]
    def cop(s, a): return (3.5 + 0.1 * a, "Datenblatt")


class Zentrale:
    def personen(s): return [{"id": "lena", "name": "Lena", "zuhause": PERS["lena"]}, {"id": "chris", "name": "Chris", "zuhause": True}]


PERS = {"lena": False}


class Notifier:
    def _send(s, kind, t, m, a, force=False, bild=None): sent.append((kind, t, m)); return True


class Ctrl:
    hass = Hass(); raeume = Raeume(); strat = Strat(); zentrale = Zentrale(); notifier = Notifier(); haus = None
    preise = {}
    def _settings(s): return SET
    def cfg(s, k): return SET.get(k)
    def modul(s, n): return True
    def aussen(s): return AUSSEN["a"]
    def ent(s, r): return r == "pv"
    def f(s, r): return PV["w"]
    def save(s): pass
    async def dienst(s, dom, svc, data, blocking=False): calls.append((dom, svc, data))


AUSSEN = {"a": 3.0}
PV = {"w": 0.0}


def lade(name):
    spec = importlib.util.spec_from_file_location("s21o." + name, "@@REPO@@/custom_components/s21_heizung/" + name + ".py")
    m = importlib.util.module_from_spec(spec); sys.modules["s21o." + name] = m; spec.loader.exec_module(m); return m


mod("s21o").__path__ = []
lade("ersatz")
HO = lade("heizopt")
c = Ctrl()
h = HO.Heizopt(c)
c.heizopt = h

# --- Prüfen
k = HO.heizopt_pruefen({"praesenz": {"kind": ["lena", ""]}, "vl_schritt": 9, "fenster_abfall": 0})
assert k["praesenz"] == {"kind": ["lena"]} and k["vl_schritt"] == 3.0 and k["fenster_abfall"] == 0.3 and k["vl_min"] is None

# --- 3 Tage Raumdaten: alle warm, Ventile höchstens 50 % → Vorlauf runter
ST.setze("climate.wohn", "heat", temperature=21, valve_position=45)
ST.setze("climate.bad", "heat", temperature=23, valve_position=50)
ST.setze("climate.kind", "heat", temperature=20, hvac_action="idle")
for tag in (1, 2, 3):
    UHR["jetzt"] = _d.datetime(2026, 12, tag, 12, 0)
    for i in range(240):
        h._at = time.monotonic() - 60
        h.tick()
v = h.vorlauf(); print("vorlauf", v["empfehlung"], v["text"], v["raeume"])
assert v["ok"] and v["empfehlung"] == -1 and v["raeume"][0]["ventil"] == 50
# Bad wird nicht warm trotz offenem Ventil → nur Abgleich-Hinweis; viele kalt → hoch
ST.setze("climate.bad", "heat", temperature=23, valve_position=95); IST["bad"] = 21.0
h.tage = {}
for tag in (4, 5, 6):
    UHR["jetzt"] = _d.datetime(2026, 12, tag, 12, 0)
    for i in range(240):
        h._at = time.monotonic() - 60
        h.tick()
v = h.vorlauf(); print("vorlauf2", v["empfehlung"], v["text"]); assert v["empfehlung"] == 0 and "Bad" in v["text"]
a = h.abgleich(); print("abgleich", [(z["name"], z["urteil"]) for z in a["raeume"]])
assert {z["name"]: z["urteil"] for z in a["raeume"]}["Bad"] == "zu wenig"
# Automatik: setzt Heizkurve um Schritt, max alle 48 h
SET["heizopt"] = {"vl_auto": True, "vl_entity": "number.wp_niveau", "vl_schritt": 1, "vl_min": -3}
ST.setze("number.wp_niveau", "0", min=-5, max=5)
ST.setze("climate.bad", "heat", temperature=23, valve_position=40); IST["bad"] = 23.0
h.tage = {}
for tag in (7, 8, 9):
    UHR["jetzt"] = _d.datetime(2026, 12, tag, 14, 0)
    for i in range(200):
        h._at = time.monotonic() - 60
        h.tick()
import asyncio
async def _alle():
    for t in tasks:
        await t
asyncio.run(_alle()); tasks.clear()
print("auto", calls, h.vl.get("verlauf"))
assert ("number", "set_value", {"entity_id": "number.wp_niveau", "value": -1.0}) in calls and sent and "Heizkurve" in sent[-1][1]
n_alt = len(calls); h._at = time.monotonic() - 60; h.tick(); assert len(calls) == n_alt  # 48-h-Sperre
SET["heizopt"] = {}

# --- 8 Fenster ohne Kontakt (Kinderzimmer hat Kontakt → nicht überwacht)
# 7.2.1: ein einzelner Sprung zählt nicht mehr, nur ein gleichmäßiger Sturz über mehrere Minuten (bei kaltem Wetter)
AUSSEN["a"] = 0.0
IST["wohn"] = 21.0; h._fenster_pruefen(time.time() - 200)
IST["wohn"] = 19.9; h._fenster_pruefen(time.time())
assert not h.fenster_virtuell("wohn"), "einzelner Sprung darf nicht auslösen"
h._temp_hist.clear()
_t0 = time.time() - 480
for _i, _w in enumerate([20.0, 20.0, 20.0, 20.0, 19.6, 19.2, 18.8, 18.4, 18.0]):
    IST["wohn"] = _w; h._fenster_pruefen(_t0 + _i * 60)
assert h.fenster_virtuell("wohn") and not h.fenster_virtuell("kind"), h.fenster_v
print("fenster", h.hinweise[0]["text"])

# --- 7 Anwesenheit / 9 Experiment / 5 Speicher über anpassen()
SET["heizopt"] = {"praesenz": {"kind": ["lena"]}}
s, g = h.anpassen(RAEUME[2], 21.0, "Zeitplan", True, UHR["jetzt"]); print("praesenz", s, g); assert s == 17 and "Lena" in g
PERS["lena"] = True; s, g = h.anpassen(RAEUME[2], 21.0, "Zeitplan", True, UHR["jetzt"]); assert s == 21.0
h.exp = {"aktiv": True, "phase": "ohne"}
s, g = h.anpassen(RAEUME[0], 18.0, "Absenkung", False, UHR["jetzt"]); assert s == 21 and "ohne Nachtabsenkung" in g
h.exp = {}
SET["heizopt"] = {"speicher": True, "speicher_plus": 0.5, "speicher_pv_w": 1500}
UHR["jetzt"] = _d.datetime(2026, 12, 9, 13, 0); PV["w"] = 2500
s, g = h.anpassen(RAEUME[0], 21.0, "Zeitplan", True, UHR["jetzt"]); print("speicher", s, g); assert s == 21.5 and "Sonne" in g
PV["w"] = 0; AUSSEN["a"] = 5.0  # wärmste Stunde (tmax 6)
s, g = h.anpassen(RAEUME[0], 21.0, "Zeitplan", True, UHR["jetzt"]); assert s == 21.5 and "COP" in g
UHR["jetzt"] = _d.datetime(2026, 12, 9, 20, 0); s, g = h.anpassen(RAEUME[0], 21.0, "Zeitplan", True, UHR["jetzt"]); assert s == 21.0
SET["heizopt"] = {}

# --- 3 Takt & 4 JAZ
for i in range(7):
    c.strat.tage[f"2026-12-0{i + 1}"] = {"el": 10.0, "th": 32.0, "starts": 40, "lauf_min": 400, "kurz": 20, "a_sum": 8.0 * 24, "a_h": 24, "abtau_kwh": 1.5}
t = h.takt(); print("takt", [x["titel"] for x in t]); assert t[0]["art"] == "warn" and any("Mild" in x["titel"] for x in t)
j = h.jaz(); print("jaz", j["abweichung_pct"], j["abtau_pct"], j["bewertung"]); assert j["abweichung_pct"] < -15 and j["abtau_pct"] == 15.0 and len(j["bewertung"]) >= 2

# --- 9 Experiment-Ergebnis: ohne Absenkung 5 % mehr je Gradtag
h.experiment_starten(); assert h.exp["aktiv"] and h.exp["phase"] == "mit"
for i in range(14):
    d = (_d.date(2026, 12, 3) + _d.timedelta(days=i)).isoformat()
    ph = "mit" if i < 7 else "ohne"
    h.exp["tage"][d] = {"phase": ph, "kwh": (30.0 if ph == "mit" else 31.5), "gt": 15.0}
e = h.experiment_ergebnis(); print("exp", e); assert e["ok"] and e["pct"] == 5.0 and "lohnt sich" in e["text"]
# automatischer Wechsel / Ende nach 4 Wochen
h.exp["start"] = "2026-11-01"; UHR["jetzt"] = _d.datetime(2026, 12, 3, 10, 0); sent.clear(); h._experiment(UHR["jetzt"])
assert not h.exp["aktiv"] and h.exp["ergebnis"]["ok"] and any("Nachtabsenkung" in x[1] for x in sent)

# --- 11 Steckbrief aus Wärmepumpen-Tagen: kwh = 60 − 3·T
c.strat.tage = {}
for i, T in enumerate([-8, -5, -3, 0, 2, 4, 6, 8, 10, 12, -6, 1]):
    c.strat.tage[f"2026-11-{i + 1:02d}"] = {"el": 5.0, "th": 60 - 3 * T, "a_sum": T * 24, "a_h": 24}
sb = h.steckbrief(); print("steckbrief", {k: sb[k] for k in ("h_wk", "heizgrenze", "heizlast_kw", "jahr_kwh", "dimension")})
assert sb["ok"] and sb["h_wk"] == 125 and sb["heizgrenze"] == 20.0 and abs(sb["heizlast_kw"] - 4.0) < 0.01
assert sb["dimension"]["verhaeltnis"] == 2.25 and "groß" in sb["dimension"]["text"]
assert {p["art"][:2] for p in sb["preise"]} and sb["sanierung"][2]["pct"] == 25
# Gaszähler hat Vorrang
SET["heizopt"] = {"zaehler": "sensor.gas", "zaehler_faktor": 10.5}
ST.setze("sensor.gas", "1000"); tag = {}; h._zaehler(tag); ST.setze("sensor.gas", "1003.2"); h._zaehler(tag); assert abs(tag["kwh_z"] - 33.6) < 1e-6

# --- 12 Raumbericht
UHR["jetzt"] = _d.datetime(2026, 12, 9, 12, 0)
b = h.raum_bericht("2026-12"); print("bericht", b["raeume"])
assert b["raeume"] and b["raeume"][0]["anteil_pct"] > 0 and b["raeume"][0]["eur_grad_jahr"] is not None
sent.clear(); h._bericht_monat = ""; UHR["jetzt"] = _d.datetime(2027, 1, 1, 9, 30)
h._monatsbericht(UHR["jetzt"]); assert sent and "2026-12" in sent[-1][1]
sent.clear(); h._monatsbericht(UHR["jetzt"]); assert not sent

json.dumps(h.anzeige()); json.dumps(h.daten())
print("v51 ok")
