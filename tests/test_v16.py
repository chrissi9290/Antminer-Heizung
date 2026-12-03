import sys, types, importlib
exec(open('test_backend.py').read().split("class St:")[0])
sys.modules.setdefault("aiohttp",types.SimpleNamespace(ClientSession=object,ClientError=Exception))
pkg=types.ModuleType("s21c"); pkg.__path__=["@@REPO@@/custom_components/s21_heizung"]; sys.modules["s21c"]=pkg
from datetime import datetime, timezone, timedelta
C=importlib.import_module("s21c.controller"); F=importlib.import_module("s21c.fahrplan"); T=importlib.import_module("s21c.tarif")
tz=timezone(timedelta(hours=1)); parse=lambda x: datetime.fromisoformat(x)
d0=datetime(2026,11,30,0,0,tzinfo=tz)
# Nord Pool €/kWh
np={"unit_of_measurement":"EUR/kWh","raw_today":[{"start":(d0+timedelta(hours=h)).isoformat(),"end":"","value":0.20+0.1*(h in (7,8,17,18,19))-0.08*(h in (1,2,3,13))} for h in range(24)],"raw_tomorrow":[]}
w=T.aus_attributen(np,parse); print("nordpool",len(w),w[2])
# EPEX ct/kWh, 15-min
ep={"data":[{"start_time":(d0+timedelta(minutes=15*i)).isoformat(),"end_time":"","price_ct_per_kwh":10+i%4} for i in range(8)]}
w2=T.aus_attributen(ep,parse); h=T.je_stunde(w2,lambda t:t); print("epex",list(h.values()))
# €/MWh
print("mwh",T.aus_attributen({"prices":[{"start_time":d0.isoformat(),"price":95.3}]},parse))
# Tibber-Form
print("tibber",T.aus_attributen({"prices":[{"start_time":d0.isoformat(),"price":0.2512}]},parse))
# Energi Data Service
print("eds",T.aus_attributen({"raw_today":[{"hour":d0.isoformat(),"price":1.85}],"unit_of_measurement":"DKK/kWh"},parse))
pr=T.je_stunde(w,lambda t:t)
k=T.einordnen(pr,0,4,29); print("klassen billig",[h.hour for h,v in k.items() if v=="billig"],"teuer",[h.hour for h,v in k.items() if v=="teuer"])
# decide
base={"oben":50.0,"unten":50.0,"w1":45.0,"w2":48.0,"pv":-300,"miner_w":0,"minw":1000,"maxw":3500,"aus":58,"ein":40,"vor_unter":40,"vor_w":2000,"wmax":75,"schwelle":0,"prognose":None,"modus":"PV + Wärmevorrang","kuehler":False,"vorheizen":False,"vorheiz_plus":0,"sweet_w":0,"effizienz":False}
print("normal, hb False:",C.decide(base,False,False)["grund"])
print("billig, hb False:",C.decide(dict(base,preis_modus="billig",preis=0.12),False,False)["watt"],C.decide(dict(base,preis_modus="billig",preis=0.12),False,False)["grund"])
print("billig, fast voll:",C.decide(dict(base,unten=57,preis_modus="billig",preis=0.12),False,False)["grund"])
cold=dict(base,oben=35,unten=33)
print("vorrang normal:",C.decide(cold,True,False)["watt"],"| teuer:",C.decide(dict(cold,preis_modus="teuer",preis=0.41),True,False))
print("teuer mit PV:",C.decide(dict(cold,pv=2500,preis_modus="teuer",preis=0.41),True,False)["grund"])
print("kühler billig:",C.decide(dict(base,kuehler=True,preis_modus="billig"),False,False)["grund"])
# fahrplan mit Preisen
r=F.simulieren(datetime(2026,11,30,0,30,tzinfo=tz),C.decide,dict(base,oben=44,unten=41),True,6.0,None,lambda t:2,lambda a:1.0,1163,400,35,preis=lambda t: pr.get(t.replace(minute=0,second=0,microsecond=0)),preis_modus=lambda t:k.get(t.replace(minute=0,second=0,microsecond=0),""),festpreis=0.3)
print("tage",r["tage"],"dyn",r["dyn"])
for x in r["stunden"][:10]: print(x["t"][11:16],x["w"],x["netz"],x["preis"],x["klasse"],x["oben"],x["grund"])
