import sys, types, asyncio, time, datetime
exec(open('test_backend.py').read().split("sys.path.insert")[0])
mod("homeassistant.helpers.dispatcher", async_dispatcher_send=lambda h,s: None, async_dispatcher_connect=lambda *a: (lambda: None))
class DT:
    @staticmethod
    def now(): return datetime.datetime(2026,11,29,12,0)
    @staticmethod
    def as_local(t): return t
    @staticmethod
    def start_of_local_day(): return datetime.datetime(2026,11,29)
    @staticmethod
    def parse_datetime(s):
        try: return datetime.datetime.fromisoformat(s)
        except Exception: return None
mod("homeassistant.util", dt=DT); mod("homeassistant.util.dt", now=DT.now, parse_datetime=DT.parse_datetime)
sys.modules["homeassistant.helpers.event"].async_track_time_interval=lambda h,cb,iv:(lambda:None)
sys.path.insert(0, "@@REPO@@/custom_components/s21_heizung")
import importlib.util
spec=importlib.util.spec_from_file_location("s21c.controller","@@REPO@@/custom_components/s21_heizung/controller.py",submodule_search_locations=[])
# Paket-Kontext für relative Importe
pkg=types.ModuleType("s21c"); pkg.__path__=["@@REPO@@/custom_components/s21_heizung"]; sys.modules["s21c"]=pkg
import importlib; C=importlib.import_module("s21c.controller")
base=dict(oben=50,unten=45,w1=50,w2=55,pv=0,miner_w=0,minw=1000,maxw=3000,aus=58,ein=50,vor_unter=45,vor_w=2000,wmax=68,modus="PV + Wärmevorrang",kuehler=False,prognose=None,schwelle=10,ww_aktiv=False,ww_moeglich=False,ww_temp=None,ww_soll=50,ww_hyst=5,vorheizen=False,vorheiz_plus=5)
def D(prev_hb=True, prev_ww=False, **k):
    i=dict(base); i.update(k); r=C.decide(i,prev_hb,prev_ww); return f"{r['watt']:5d} W  {r['grund']}  (hb={r['heizbedarf']}, ww={r['ww']})"
print("=== Entscheidung ===")
for name,kw in [
 ("PV 1500",dict(pv=1500)),
 ("kalt, wenig PV -> Vorrang",dict(pv=300,oben=40)),
 ("kalt, Prognose 14 -> Warte auf Sonne",dict(pv=300,oben=40,prognose=14.0)),
 ("Puffer voll",dict(prev_hb=False,unten=58,pv=3000)),
 ("Puffer voll, WW 42 °C -> WW-Ladung",dict(prev_hb=False,unten=58,pv=2500,ww_aktiv=True,ww_moeglich=True,ww_temp=42)),
 ("WW warm 50 °C, Puffer voll",dict(prev_hb=False,prev_ww=True,unten=58,pv=2500,ww_aktiv=True,ww_moeglich=True,ww_temp=50)),
 ("WW 47 °C Hysterese (vorher an)",dict(prev_hb=False,prev_ww=True,unten=58,pv=2500,ww_aktiv=True,ww_moeglich=True,ww_temp=47)),
 ("Vorheizen: unten 59 (aus 58 -> 63)",dict(unten=59,pv=2500,vorheizen=True)),
 ("Ohne Vorheizen: unten 59",dict(unten=59,pv=2500)),
 ("Kühler, Puffer voll, PV 2500",dict(prev_hb=False,unten=60,kuehler=True,pv=2500)),
 ("Kühler, Nur Wärme, PV 300",dict(kuehler=True,modus="Nur Wärme",pv=300)),
 ("Wasser 69",dict(w2=69,pv=3000)),
 ("Sensor fehlt",dict(w1=None,pv=3000)),
]:
    print(f"{name:42s} -> {D(**kw)}")

# === Ablauf ===
class St:
    def __init__(s,v): s.state=str(v)
class States(dict):
    def get(s,k,d=None): return dict.get(s,k,d)
log=[]; T0=[time.monotonic()]
class Services:
    async def async_call(s, domain, service, data, blocking=False, return_response=False):
        eid=data.get("entity_id"); log.append((round(time.monotonic()-T0[0],1), f"{domain}.{service} {eid}" + (f" {data.get('value')}" if 'value' in data else "")))
        if service=="turn_on": H.states[eid]=St("on")
        if service=="turn_off": H.states[eid]=St("off")
        if service=="set_value": H.states[eid]=St(data["value"])
class Hass:
    def __init__(s): s.states=States(); s.services=Services(); s.data={}
    def async_create_task(s, coro): return asyncio.get_event_loop().create_task(coro)
H=Hass()
ents={"wasser1":"sensor.w1","wasser2":"sensor.w2","kuehlpumpe":"switch.kp","pumpe2":"switch.p2","miner_switch":"switch.miner","power_limit":"number.pl","leistung":"sensor.l","puffer_oben":"sensor.po","puffer_unten":"sensor.pu","pv":"sensor.pv","steuerung":"select.st","modus":"select.mo","betriebsart":"select.ba"}
cfg={"pumpe2_mit":1,"pumpe2_aus":1,"pumpen_gleichzeitig":1,"pumpen_abstand_s":0.5,"pumpen_vorlauf_s":1.0,"pumpen_nachlauf_s":1.0,"regel_intervall_min":10,"ww_max":65,"vorheiz_aktiv":0,"push_haehne":0}
for k,v in {"sensor.w1":45,"sensor.w2":50,"switch.kp":"off","switch.p2":"off","switch.miner":"off","sensor.l":5,"sensor.po":44,"sensor.pu":40,"sensor.pv":2600,"select.st":"Automatik","select.mo":"PV + Wärmevorrang","select.ba":"Puffer","number.pl":1000}.items(): H.states[k]=St(v)
ctrl=C.Controller(H, lambda: ents, lambda: cfg, None)
async def main():
    print("\n=== Automatik-Start (gleichzeitig, Vorlauf 1 s) ===")
    T0[0]=time.monotonic(); await ctrl.auto(); await ctrl._task
    for l in log: print(l)
    print("Phase:", ctrl.phase, "| Status:", ctrl.status)
    print("\n=== Stopp (Puffer voll, Nachlauf 1 s) ===")
    log.clear(); T0[0]=time.monotonic(); H.states["sensor.pu"]=St(59); H.states["sensor.l"]=St(2500)
    ctrl.next_auto=0; await ctrl.auto(); H.states["sensor.l"]=St(5); await ctrl._task
    for l in log: print(l)
    print("Phase:", ctrl.phase, "| Status:", ctrl.status)
    print("\n=== Hand: nacheinander (Abstand 0,5 s) ===")
    cfg["pumpen_gleichzeitig"]=0; H.states["select.st"]=St("Hand"); H.states["number.s21_heizung_hand_watt"]=St(2200)
    log.clear(); T0[0]=time.monotonic(); r=await ctrl.hand_start(); await ctrl._task
    for l in log: print(l)
    print("Phase:", ctrl.phase, "| Ablehnung:", r)
    print("\n=== Notaus: Kühlerpumpe fällt aus ===")
    log.clear(); T0[0]=time.monotonic(); H.states["sensor.l"]=St(2200); H.states["switch.kp"]=St("unavailable")
    await ctrl.safety()
    for l in log: print(l)
    print("Phase:", ctrl.phase, "| Status:", ctrl.status)
    print("\n=== Hand-Start bei heißem Wasser wird abgelehnt ===")
    H.states["sensor.w2"]=St(67); print("Ablehnung:", await ctrl.hand_start())
    print("\n=== Notaus: Wasser 69 °C ===")
    log.clear(); H.states["sensor.w2"]=St(69); H.states["switch.kp"]=St("on"); await ctrl.safety()
    print(log, "|", ctrl.status)
asyncio.run(main())
