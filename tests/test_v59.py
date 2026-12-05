"""v5.9: Energieplan – Speicher, Wärmepumpe und Räume vorausschauend nach Preis und Sonne."""
import sys, types, asyncio, time, datetime, importlib.util
from datetime import timedelta
REPO = "@@REPO@@"
spec = importlib.util.spec_from_file_location("ep", REPO + "/custom_components/s21_heizung/energieplan.py")
E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)

# ---------- 1. Speicher-Schritt: Energie bleibt erhalten
p = {"kap": 10, "min": 1, "ziel": 9, "lade_kw": 3, "entlade_kw": 5, "eta_l": 0.95, "eta_e": 0.95, "verschleiss": 0.02}
s, bezug, einsp, ent = E.schritt(5, "normal", 0, 2, 1, p)
assert abs(bezug + ent - 2) < 1e-9 and s < 5 and einsp == 0
s, bezug, einsp, ent = E.schritt(5, "halten", 0, 2, 1, p)
assert s == 5 and abs(bezug - 2) < 1e-9 and ent == 0
s, bezug, einsp, ent = E.schritt(5, "laden", 0, 1, 1, p)
assert abs(s - (5 + 3 * 0.95)) < 1e-9 and abs(bezug - 4) < 1e-9
s, bezug, einsp, ent = E.schritt(9.5, "normal", 3, 1, 1, p)
assert s <= 10 and einsp > 1.4 and bezug == 0

# ---------- 2. Plan: billig nachts laden, teuer abends nutzen, Wärmepumpe verschieben
t0 = datetime.datetime(2026, 12, 5, 22, 0)
def preis(h):
    return 0.18 if 1 <= h <= 5 else 0.38 if (7 <= h <= 9 or 17 <= h <= 21) else 0.28
st = []
for i in range(26):
    t = t0 + timedelta(hours=i)
    st.append({"t": t, "dauer": 1.0, "preis": preis(t.hour), "einsp": 0.08, "pv": 0, "haus": 0.45, "wp0": 1.0, "miner": 0})
cfg = {"kap": 10, "min_soc": 10, "ziel_soc": 90, "lade_w": 3000, "entlade_w": 5000, "wirkungsgrad": 90, "verschleiss_ct": 2, "netzladen": True, "halten": True,
       "wp_aktiv": True, "wp_verschieben": 30, "wp_spread_ct": 4, "wp_sperren": True, "wp_boost_kw": 1.5}
r = E.planen([dict(x) for x in st], 20, cfg)
assert r["ok"] and r["ersparnis"] > 1, r["ersparnis"]
lad = [h for h in r["stunden"] if h["akku"] == "laden"]
assert lad and all(h["preis"] <= 18.0 for h in lad), [(h["t"], h["preis"]) for h in lad]
assert any("gebraucht" in h["akku_grund"] for h in lad)
assert any(h["wp_aktion"] == "anheben" for h in r["stunden"]) and any(h["wp_aktion"] == "sperren" and h["preis"] >= 38 for h in r["stunden"])
# Tagesverbrauch Wärmepumpe bleibt (plus Verlust) erhalten
wp0 = sum(h["wp0"] for h in r["stunden"]); wp = sum(h["wp"] for h in r["stunden"])
assert wp0 <= wp <= wp0 * 1.1, (wp0, wp)
# ruhiger Plan: höchstens 6 Speicher-Wechsel
wechsel = sum(1 for a, b in zip(r["stunden"], r["stunden"][1:]) if a["akku"] != b["akku"])
assert wechsel <= 6, wechsel
# Laden über das Ziel hinaus gibt es nicht
assert max(h["soc"] for h in r["stunden"]) <= 90.5

# ---------- 3. ohne Netzladen / ohne Halten / fester Preis → nur Eigenverbrauch
r2 = E.planen([dict(x) for x in st], 20, dict(cfg, netzladen=False, halten=False, wp_aktiv=False))
assert all(h["akku"] == "normal" for h in r2["stunden"]) and abs(r2["ersparnis"]) < 0.01
flach = [dict(x, preis=0.30) for x in st]
r3 = E.planen(flach, 50, dict(cfg, wp_aktiv=False))
assert not any(h["akku"] == "laden" for h in r3["stunden"]), "bei festem Preis lohnt Laden aus dem Netz nie"

# ---------- 4. negativer Preis: laden lohnt
neg = [dict(x) for x in st]
neg[3]["preis"] = -0.05
r4 = E.planen(neg, 50, dict(cfg, wp_aktiv=False))
assert r4["stunden"][3]["akku"] == "laden" and "Negativer" in r4["stunden"][3]["akku_grund"]

# ---------- 5. feste Zeiten und Handbetrieb gehen vor
fx = [dict(x) for x in st]
fx[10]["fest_akku"] = "halten"; fx[10]["fest_grund"] = "Zeitfenster"
fx[12]["fest_wp"] = "anheben"
r5 = E.planen(fx, 50, cfg)
assert r5["stunden"][10]["akku"] == "halten" and r5["stunden"][10]["fest"] and r5["stunden"][12]["wp_aktion"] == "anheben"
f = E.fenster_pruefen([{"geraet": "akku", "aktion": "laden", "von": "22:00", "bis": "05:00", "tage": [4], "soc": 80}, {"geraet": "wp", "aktion": "boese", "von": "1:00", "bis": "2:00"}])
assert len(f) == 1
assert E.fenster_um(f, "akku", datetime.datetime(2026, 12, 4, 23, 0)) and E.fenster_um(f, "akku", datetime.datetime(2026, 12, 5, 3, 0))  # Fr 23 Uhr und Sa 3 Uhr
assert not E.fenster_um(f, "akku", datetime.datetime(2026, 12, 5, 23, 0))  # Sa abends nicht
try:
    E.fenster_pruefen([{"geraet": "akku", "aktion": "laden", "von": "25:99", "bis": "2:00"}]); assert False
except ValueError:
    pass
assert E.zeiten([t0 + timedelta(hours=h) for h in (9, 10, 11, 19, 20)]) == "07–10 und 17–19 Uhr"

# ---------- 6. Wärmepumpe lernen
assert E.wp_regression([[0, 20], [5, 14], [10, 8], [-5, 26], [2, 17]]) is not None
assert E.wp_regression([[0, 20]]) is None

# ---------- 7. echter Controller: Schalter, Handbetrieb, SG-Ready, Räume
exec(open('@@REPO@@/tests/test_backend.py').read().split("sys.path.insert")[0])
NOW = [datetime.datetime(2026, 12, 6, 2, 10)]
class DT:
    @staticmethod
    def now(): return NOW[0]
    @staticmethod
    def as_local(t): return t
    @staticmethod
    def utc_from_timestamp(ts): return datetime.datetime.fromtimestamp(ts)
    @staticmethod
    def start_of_local_day(): return NOW[0].replace(hour=0, minute=0)
    @staticmethod
    def parse_datetime(s):
        try: return datetime.datetime.fromisoformat(s)
        except Exception: return None
mod("homeassistant.helpers.dispatcher", async_dispatcher_send=lambda h, s: None, async_dispatcher_connect=lambda *a: (lambda: None))
mod("homeassistant.util", dt=DT); mod("homeassistant.util.dt", now=DT.now, parse_datetime=DT.parse_datetime, as_local=DT.as_local, utc_from_timestamp=DT.utc_from_timestamp)
sys.modules["homeassistant.helpers.event"].async_track_time_interval = lambda h, cb, iv: (lambda: None)
pkg = types.ModuleType("s21e"); pkg.__path__ = [REPO + "/custom_components/s21_heizung"]; sys.modules["s21e"] = pkg
C = importlib.import_module("s21e.controller")
class St:
    def __init__(s, v, a=None): s.state = str(v); s.attributes = a or {}
class States(dict):
    def get(s, k, d=None): return dict.get(s, k, d)
log = []
class Services:
    async def async_call(s, domain, service, data, blocking=False, return_response=False):
        eid = data.get("entity_id"); log.append(f"{domain}.{service} {eid}" + (f" {data.get('value')}" if "value" in data else ""))
        if service == "turn_on": H.states[eid] = St("on")
        if service == "turn_off": H.states[eid] = St("off")
    def has_service(s, d, x): return True
class Hass:
    def __init__(s): s.states = States(); s.services = Services(); s.data = {}
    def async_create_task(s, coro): return asyncio.get_event_loop().create_task(coro)
H = Hass()
ents = {"speicher_soc": "sensor.soc", "netzladen_schalter": "switch.netzladen", "akku_entladesperre": "switch.sperre", "wp_sg1": "switch.sg1", "wp_sg2": "switch.sg2"}
cfg = {"ep_aktiv": 1, "ep_akku_art": "schalter", "speicher_kwh": 10, "tarif_art": "dynamisch", "strompreis": 0.30, "einspeiseverguetung": 0.08,
       "ep_wp": 1, "ep_wp_sperren": 1, "kessel": "wp", "ep_fenster": []}
for k, v in {"sensor.soc": 20, "switch.netzladen": "off", "switch.sperre": "off", "switch.sg1": "off", "switch.sg2": "off"}.items():
    H.states[k] = St(v)
ctrl = C.Controller(H, lambda: ents, lambda: cfg, None)
ctrl.save = lambda: None
h0 = NOW[0].replace(minute=0)
ctrl.preise = {h0 + timedelta(hours=i): (0.17 if i < 3 else 0.40 if 4 <= i <= 7 or 15 <= i <= 19 else 0.28) for i in range(30)}
ctrl._wetter_h = [(h0 + timedelta(hours=i), 0.0) for i in range(30)]
async def main():
    ep = ctrl.eplan
    await ep.tick()
    pl = ep.plan
    assert pl.get("ok"), pl
    assert ep.akku_jetzt == "laden", (ep.akku_jetzt, pl["stunden"][0])
    assert H.states["switch.netzladen"].state == "on" and H.states["switch.sperre"].state == "on", log
    # SG-Ready: Energieplan setzt die Stufe
    await ctrl.wq.wp_tick()
    assert ctrl.wq.sg in (2, 3) and "Energieplan" in ctrl.wq.sg_grund, ctrl.wq.sg_grund
    # Handbetrieb: Normal für 2 h
    ep.manuell_setzen("akku", "normal", 2)
    await ep.tick()
    assert ep.akku_jetzt == "normal" and H.states["switch.netzladen"].state == "off" and H.states["switch.sperre"].state == "off", log
    ep.manuell_setzen("wp", "sperren", 1)
    await ep.tick(); ctrl.wq._sg_at = -1e9
    await ctrl.wq.wp_tick()
    assert ctrl.wq.sg == 1 and H.states["switch.sg1"].state == "on", (ctrl.wq.sg, ctrl.wq.sg_grund)
    # Räume: teuer + Komfort → kühler; Anheben → wärmer
    raum = {"id": "wz", "modus": "auto", "plan": []}
    cfg["ep_raeume"] = 1
    soll, grund = ep.raum_anpassen(raum, 21.0, "Zeitplan", True, NOW[0])
    assert soll == 20.5 and "teuer" in grund, (soll, grund)
    ep.manuell_setzen("wp", "anheben", 1); await ep.tick()
    soll, grund = ep.raum_anpassen(raum, 21.0, "Zeitplan", True, NOW[0])
    assert soll == 22.0, soll
    # zurück auf Automatik, Energieplan aus → Speicher wieder normal
    ep.manuell_setzen("akku", "auto", 0); ep.manuell_setzen("wp", "auto", 0)
    cfg["ep_aktiv"] = 0
    await ep.tick()
    assert H.states["switch.netzladen"].state == "off" and H.states["switch.sperre"].state == "off"
    assert ep.kurz() == {}
    # alter Netzlader schweigt, solange der Energieplan läuft
    cfg["ep_aktiv"] = 1; cfg["netzladen_aktiv"] = 1
    await ctrl.netzladen_tick()
    assert ctrl.netzladen == {}
    # Reserve-Variante
    cfg["ep_akku_art"] = "reserve"; ents["akku_reserve"] = "number.reserve"; H.states["number.reserve"] = St(10)
    ep._gesendet = {}; ep._at = -1e9
    log.clear(); await ep.tick()
    assert any(l.startswith("number.set_value number.reserve") for l in log), log
    # Direkt verbunden: Energieplan gibt die Betriebsart an den Geräte-Manager
    cfg["ep_akku_art"] = "direkt"; ep._gesendet = {}; ep._at = -1e9
    ep.manuell_setzen("akku", "laden", 1, 85)
    await ep.tick()
    assert ctrl.geraete.speicher_aktion == "laden" and ctrl.geraete.speicher_ziel == 85, (ctrl.geraete.speicher_aktion, ctrl.geraete.speicher_ziel)
    assert ep.kann_netzladen() is False  # noch kein steuerbares Gerät eingetragen
    # switch.hauszentrale_… läuft über den Geräte-Manager, nicht über Home Assistant
    log.clear()
    try:
        await ctrl.dienst("switch", "turn_on", {"entity_id": "switch.hauszentrale_x_0"})
    except Exception as e:
        assert "nicht gefunden" in str(e)
    assert not log
asyncio.run(main())
print("v59 ok")
