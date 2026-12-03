import sys, types, importlib
exec(open('test_backend.py').read().split("class St:")[0])
sys.modules.setdefault("aiohttp",types.SimpleNamespace(ClientSession=object,ClientError=Exception))
pkg=types.ModuleType("s21c"); pkg.__path__=["@@REPO@@/custom_components/s21_heizung"]; sys.modules["s21c"]=pkg
from datetime import datetime, timezone, timedelta
C=importlib.import_module("s21c.controller"); P=importlib.import_module("s21c.planer"); F=importlib.import_module("s21c.fahrplan")
base={"oben":None,"unten":None,"w1":None,"w2":None,"pv":2500,"miner_w":0,"minw":1000,"maxw":3500,"aus":58,"ein":40,"vor_unter":40,"vor_w":2000,"wmax":75,"schwelle":0,"prognose":None,"modus":"PV + Wärmevorrang","kuehler":True,"vorheizen":False,"vorheiz_plus":0,"sweet_w":0,"effizienz":False,"ueberschuss":True,"luft":True}
D=lambda **k: C.decide({**base,**k},False,False)
print("luft PV 2500:",D())
print("luft PV 600:",D(pv=600)["grund"])
print("hydro ohne Wasserfühler:",D(luft=False)["grund"])
print("einspeisen lohnt:",D(einspeise_lohnt=True,einspeise_ct=8.2,mining_ct=6.1)["grund"])
print("billig Netz:",D(pv=-200,preis_modus="billig",preis=0.04))
print("Heizung unverändert (Puffer voll):",C.decide({**base,"ueberschuss":False,"luft":False,"kuehler":False,"oben":60,"unten":59,"w1":40,"w2":45},False,False)["grund"])
# Stufen
print("plan 2100/3:",C.plan(2100,3,1000,3500)," stufen aktiv2:",C.stufen(2100,3,1000,3500,2,300)," stufen 2200 aktiv2:",C.stufen(2200,3,1000,3500,2,300))
print("stufen 5000 aktiv1:",C.stufen(5000,3,1000,3500,1,300))
# Vorgabe Überschuss
t=datetime(2026,11,30,12,0,tzinfo=timezone.utc)
print("boerse billig:",P.ueberschuss_vorgabe({"fp_strategie":"boerse"},t,3500,0.03,6.5))
print("boerse teuer:",P.ueberschuss_vorgabe({"fp_strategie":"boerse"},t,3500,0.25,6.5))
print("regelung:",P.ueberschuss_vorgabe({"fp_strategie":"waerme"},t,3500,0.25,6.5))
# Fahrplan ohne Puffer
r=F.simulieren(t,C.decide,dict(base,pv=0),False,10.0,12.0,lambda x:5,lambda a:None,1163,400,35)
print("fahrplan ok",r["ok"],r["tage"])
