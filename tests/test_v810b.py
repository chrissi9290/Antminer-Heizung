"""8.1.0: Öl & Wärmepumpe im echten Controller (Stubs)."""
""" (Stubs) – Eingaben sammeln, rechnen, steuern, Spielwiese, Richtwerte, Diagnose."""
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
CALLS=[]
class Services:
    async def async_call(s, dom, srv, data=None, **k): CALLS.append((dom, srv, dict(data or {})))
class Hass:
    def __init__(s): s.states=States(); s.services=Services(); s.data={}
    def async_create_task(s, coro): return asyncio.get_event_loop().create_task(coro)
    async def async_add_executor_job(s, f, *a): return f(*a)
H=Hass()
ents={"puffer_oben":"sensor.po","puffer_unten":"sensor.pu","puffer1_oben":"sensor.p1o","puffer1_unten":"sensor.p1u","oel_freigabe":"switch.oel","wp_freigabe":"climate.foxair","wp_ruecklauf":"sensor.wprl","speicher_soc":"sensor.soc","pv":"sensor.pv","miner_switch":"switch.miner","power_limit":"number.pl","leistung":"sensor.l"}
cfg={"ow_aktiv": 1, "speicher_kwh": 10, "puffer_liter": 1000, "wasseranteil": 90, "strompreis": 0.30, "hv_steuern": 0, "miner_anzahl": 1}
for k,v in {"sensor.po":55,"sensor.pu":45,"sensor.soc":40,"sensor.pv":0,"switch.miner":"off","number.pl":1000,"sensor.l":5,"sensor.p1o":48,"sensor.p1u":36,"switch.oel":"on","climate.foxair":"off","sensor.wprl":35}.items(): H.states[k]=St(v)
ctrl=C.Controller(H, lambda: ents, lambda: cfg, None)
# Börsenpreise: nachts billig, abends teuer
for i in range(48):
    t = JETZT[0] + datetime.timedelta(hours=i)
    ctrl.preise[t] = 0.12 if t.hour < 6 else 0.45 if 17 <= t.hour <= 21 else 0.28


async def main():
    # Puffer 1: (48+36)/2 = 42, Puffer 2: (55+45)/2 = 50 → Mitte 46 → WP bleibt aus (≥ 45), Öl: Neustart → bleibt frei
    await ctrl.oelwp_tick(sofort=True)
    st = ctrl.ow_status
    assert st["mitte"] == 46.0 and st["automatik"] and st["ziel_oel"] is True and st["ziel_wp"] is False, st
    assert not [c for c in CALLS if c[2].get("entity_id") in ("switch.oel", "climate.foxair")], CALLS
    # kälter: Mitte 43 → WP ein über climate.set_hvac_mode heat
    H.states["sensor.po"] = St(50); H.states["sensor.pu"] = St(40)  # P2 45, P1 42 → 43,5
    await ctrl.oelwp_tick(sofort=True)
    assert ("climate", "set_hvac_mode", {"entity_id": "climate.foxair", "hvac_mode": "heat"}) in CALLS, CALLS
    # Rücklauf zur WP 57 °C (Kamin) → sofort aus
    H.states["climate.foxair"] = St("heat"); H.states["sensor.wprl"] = St(57)
    await ctrl.oelwp_tick(sofort=True)
    assert ("climate", "set_hvac_mode", {"entity_id": "climate.foxair", "hvac_mode": "off"}) in CALLS
    # Handbetrieb: nichts schalten
    CALLS.clear(); H.states["select.s21_heizung_oel_wp"] = St("Hand"); H.states["switch.oel"] = St("off")
    H.states["sensor.po"] = St(30); H.states["sensor.pu"] = St(25); H.states["sensor.p1o"] = St(30); H.states["sensor.p1u"] = St(25)
    await ctrl.oelwp_tick(sofort=True)
    assert not [c for c in CALLS if c[2].get("entity_id") in ("switch.oel", "climate.foxair")], CALLS
    # Automatik: Frostschutz → Öl frei
    H.states["select.s21_heizung_oel_wp"] = St("Automatik")
    await ctrl.oelwp_tick(sofort=True)
    assert ("switch", "turn_on", {"entity_id": "switch.oel"}) in CALLS, CALLS
    print("controller ok", ctrl.ow_status["gruende"])

asyncio.run(main())
print("v810b ok")
