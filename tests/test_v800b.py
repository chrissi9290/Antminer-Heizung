"""8.0.0: Hausverstand im echten Controller (Stubs) – Eingaben sammeln, rechnen, steuern, Spielwiese, Richtwerte, Diagnose."""
import sys, types, asyncio, time, datetime
exec(open('test_backend.py').read().split("sys.path.insert")[0])
mod("homeassistant.helpers.dispatcher", async_dispatcher_send=lambda h,s: None, async_dispatcher_connect=lambda *a: (lambda: None))
JETZT = [datetime.datetime(2026, 12, 11, 11, 0)]
class DT:
    @staticmethod
    def now(): return JETZT[0]
    @staticmethod
    def as_local(t): return t
    @staticmethod
    def start_of_local_day(): return JETZT[0].replace(hour=0)
    @staticmethod
    def parse_datetime(s):
        try: return datetime.datetime.fromisoformat(s)
        except Exception: return None
mod("homeassistant.util", dt=DT); mod("homeassistant.util.dt", now=DT.now, parse_datetime=DT.parse_datetime)
sys.modules["homeassistant.helpers.event"].async_track_time_interval=lambda h,cb,iv:(lambda:None)
sys.path.insert(0, "@@REPO@@/custom_components/s21_heizung")
pkg=types.ModuleType("s21c"); pkg.__path__=["@@REPO@@/custom_components/s21_heizung"]; sys.modules["s21c"]=pkg
import importlib; C=importlib.import_module("s21c.controller")
class St:
    def __init__(s,v): s.state=str(v); s.attributes={}
class States(dict):
    def get(s,k,d=None): return dict.get(s,k,d)
class Services:
    async def async_call(s, *a, **k): pass
class Hass:
    def __init__(s): s.states=States(); s.services=Services(); s.data={}
    def async_create_task(s, coro): return asyncio.get_event_loop().create_task(coro)
    async def async_add_executor_job(s, f, *a): return f(*a)
H=Hass()
ents={"puffer_oben":"sensor.po","puffer_unten":"sensor.pu","speicher_soc":"sensor.soc","pv":"sensor.pv","miner_switch":"switch.miner","power_limit":"number.pl","leistung":"sensor.l"}
cfg={"speicher_kwh": 10, "puffer_liter": 1000, "wasseranteil": 90, "strompreis": 0.30, "hv_steuern": 0, "miner_anzahl": 1}
for k,v in {"sensor.po":55,"sensor.pu":45,"sensor.soc":40,"sensor.pv":0,"switch.miner":"off","number.pl":1000,"sensor.l":5}.items(): H.states[k]=St(v)
ctrl=C.Controller(H, lambda: ents, lambda: cfg, None)
# Börsenpreise: nachts billig, abends teuer
for i in range(48):
    t = JETZT[0] + datetime.timedelta(hours=i)
    ctrl.preise[t] = 0.12 if t.hour < 6 else 0.45 if 17 <= t.hour <= 21 else 0.28

async def main():
    h, st, soc, puf = ctrl.hv_eingaben()
    assert len(st) == 48 and h.speicher_kwh > 5 and 3.5 < soc < 4.5 and puf > 5, (h, soc, puf)
    await ctrl.hv_rechnen(sofort=True)
    assert ctrl.hv.get("plan") and ctrl.hv["vergleich"]["kosten"]["hausverstand"] <= ctrl.hv["vergleich"]["kosten"]["nichts"] + 0.05, ctrl.hv.get("vergleich")
    assert ctrl.hv_jetzt() is None   # nur Vergleich
    cfg["hv_steuern"] = 1
    j = ctrl.hv_jetzt()
    assert j is not None and j["t"].startswith("2026-12-11T11"), j
    vg = ctrl.plan_um(DT.now())
    if h.miner_kw > 0:
        assert vg and str(vg.get("grund", "")).startswith("Hausverstand"), vg
    cfg["hv_steuern"] = 0
    sw = ctrl.spielwiese({"speicher_kwh": 20}, "prognose")
    assert sw["ok"] and "diff_eur" in sw and sw["neu"]["eur"] <= sw["jetzt"]["eur"] + 0.05, sw
    assert not ctrl.spielwiese({"speicher_kwh": 20}, "verlauf")["ok"]
    ctrl.eplan.verlauf = [[max(0.0, 3 - abs(i % 24 - 12) * 0.5), 0.5, 0.3] for i in range(24 * 7)]
    sv = ctrl.spielwiese({"pv_faktor": 2}, "verlauf", 7)
    assert sv["ok"] and sv["tage"] == 7 and sv["diff_eur"] > 0, sv
    rw = ctrl.hv_richtwerte()
    assert "werte" in rw
    ctrl.hv_diag_tick()
    assert ctrl.hv_diag["geprueft"] == "2026-12-11" and "2026-12-11" in ctrl.hv_diag["tage"]
    ctrl.hv_diag_passt("grundlast")
    assert ctrl.hv_diag["schwellen"]["grundlast"] == 1.4
    print("controller ok", ctrl.hv["vergleich"]["kosten"], ctrl.hv["saetze"])

asyncio.run(main())
print("v800b ok")
