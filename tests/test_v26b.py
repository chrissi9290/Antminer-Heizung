import sys, types, asyncio, importlib.util
for n in ["homeassistant","homeassistant.util"]:
    sys.modules.setdefault(n,types.ModuleType(n))
from datetime import datetime
dtm=types.ModuleType("dt"); dtm.now=lambda: datetime(2026,11,30,12,0); sys.modules["homeassistant.util.dt"]=dtm; sys.modules["homeassistant.util"].dt=dtm
spec=importlib.util.spec_from_file_location("em","@@REPO@@/custom_components/s21_heizung/energiemanager.py"); EM=importlib.util.module_from_spec(spec); spec.loader.exec_module(EM)
class St:
    def __init__(s,v,a=None): s.state=str(v); s.attributes=a or {}
calls=[]
class Svc:
    async def async_call(self,d,s,data,blocking=False): calls.append((d,s,data)); 
        
class H:
    def __init__(s): s.states={}; s.services=Svc()
    
class States(dict):
    def get(self,k): return dict.get(self,k)
h=H(); h.states=States()
h.states["switch.wb"]=St("off"); h.states["number.wb_a"]=St(6); h.states["binary_sensor.auto"]=St("on")
cfg={"em_aktiv":1,"speicher_max_w":3000,"em":{"liste":[{"id":"wb","name":"WB","typ":"wallbox","modus":"sonne","schalter":"switch.wb","zahl":"number.wb_a","verbunden":"binary_sensor.auto","phasen":1,"min_a":6,"max_a":16,"start_s":0}],"rang":["speicher","wb","miner"]}}
class C:
    SPEICHER=(("speicher_soc","speicher_leistung","speicher_kwh"),)
    hass=h; miner_will=True
    async def dienst(s,d,sv,data=None,**kw): return await h.services.async_call(d,sv,data,**kw)
    def _settings(s): return cfg
    def cfg(s,k): return cfg.get(k)
    def f(s,r): return {"pv":5000}.get(r)
    def akku_w(s): return 1000
    def soc(s): return 50
    def ent(s,r): return "sensor.x" if r=="speicher_soc" else None
    def total_power(s): return 0
    def nv(s,k): return {"min_watt":800,"max_watt":3500}[k]
em=EM.Energiemanager(C())
z=em.berechnen()
# verfügbar = 5000 + 1000 Laden = 6000; Speicher 3000; WB 1380..3680 → 3000; Miner 0
assert z=={"speicher":3000,"wb":3000,"miner":0}, z
asyncio.run(em.tick())
assert ("number","set_value",{"entity_id":"number.wb_a","value":13}) in calls and ("switch","turn_on",{"entity_id":"switch.wb"}) in calls, calls
d=em.daten(); assert d["liste"][0]["an"] and d["miner_w"]==0
# Auto abgesteckt → aus (nach Stoppzeit, aber verbunden False schaltet sofort)
h.states["binary_sensor.auto"]=St("off"); em._last=0
asyncio.run(em.tick())
assert ("switch","turn_off",{"entity_id":"switch.wb"}) in calls, calls
print("v26b ok")
