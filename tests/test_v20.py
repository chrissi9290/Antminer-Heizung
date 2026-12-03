import sys, types, importlib, math
exec(open('test_backend.py').read().split("class St:")[0])
sys.modules.setdefault("aiohttp",types.SimpleNamespace(ClientSession=object,ClientError=Exception))
pkg=types.ModuleType("s21c"); pkg.__path__=["@@REPO@@/custom_components/s21_heizung"]; sys.modules["s21c"]=pkg
from datetime import datetime, timezone, timedelta
C=importlib.import_module("s21c.controller"); F=importlib.import_module("s21c.fahrplan"); P=importlib.import_module("s21c.planer")
E=importlib.import_module("s21c.ertrag"); HW=importlib.import_module("s21c.hauswaerme")
# Rentabilität
r=E.rentabel({"eur":82000,"diff":1.49e14,"reward":3.21},None,2,15.5,1.60/(10*0.85),0.9)
print("rentabel",r)
# Hauswärme: synthetische Tage
h=HW.Hauswaerme()
import random; random.seed(1)
day=datetime(2026,11,1)
puffer=40*1163/1000
for d in range(12):
    T=8-d*1.3
    bedarf=2.6*(16-T)  # kWh/Tag
    datum=(day+timedelta(days=d)).date().isoformat()
    # 24 h in 0.05h-Schritten
    for k in range(480):
        h.messen(datum,0.05,puffer,T+random.uniform(-1,1),bedarf/24*0.9 if k%10 else bedarf/24*1.9,0,None,False)
h.messen((day+timedelta(days=12)).date().isoformat(),0.05,puffer,0,0,0,None,False)
print("punkte",len(h.punkte),h.punkte[:3],"modell",h.modell,"bei -5:",round(h.kwh_tag(-5),1))
# Börse inkrementell
tz=timezone(timedelta(hours=1)); jetzt=datetime(2026,11,30,10,0,tzinfo=tz)
cfg={"fp_soll_tag":45,"fp_soll_nacht":40,"fp_tag_von":6,"fp_tag_bis":22}
pr=lambda t: 0.25+0.1*math.sin((t.hour-3)/24*6.28)-0.12*(t.hour in (2,3,4))
base={"oben":46.0,"unten":40.0,"w1":45.0,"w2":48.0,"pv":-300,"miner_w":0,"minw":1000,"maxw":3500,"aus":58,"ein":40,"vor_unter":40,"vor_w":2000,"wmax":75,"schwelle":0,"prognose":None,"modus":"PV + Wärmevorrang","kuehler":False,"vorheizen":False,"vorheiz_plus":0,"sweet_w":0,"effizienz":False}
def sim(pf): return F.simulieren(jetzt,C.decide,base,False,3.0,2.0,lambda t:0,lambda a:1.2,1163,400,35,preis=pr,festpreis=0.3,plan=pf,soll=lambda t:P.soll_um(cfg,t))
st=[];x=jetzt
while x<datetime(2026,12,2,0,0,tzinfo=tz): st.append(x); x+=timedelta(hours=1)
import time; t0=time.time()
plan,r=P.boerse(sim,st,cfg,pr,0.3,3500,58,1000)
print("dauer %.2fs"%(time.time()-t0))
print("Netz:",[(h.strftime("%a %H"),int(v["watt"]),round(pr(h)*100)) for h,v in plan.items() if v["art"]=="netz"])
print("min oben-soll",round(min(x["oben"]-x["soll"] for x in r["stunden"]),2),"kosten",{k:v["netz_eur"] for k,v in r["tage"].items()})
