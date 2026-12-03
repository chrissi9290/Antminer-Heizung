import sys, types, importlib, math
exec(open('test_backend.py').read().split("class St:")[0])
sys.modules.setdefault("aiohttp",types.SimpleNamespace(ClientSession=object,ClientError=Exception))
pkg=types.ModuleType("s21c"); pkg.__path__=["@@REPO@@/custom_components/s21_heizung"]; sys.modules["s21c"]=pkg
from datetime import datetime, timezone, timedelta
C=importlib.import_module("s21c.controller"); F=importlib.import_module("s21c.fahrplan"); P=importlib.import_module("s21c.planer")
tz=timezone(timedelta(hours=1))
base={"oben":44.0,"unten":40.0,"w1":45.0,"w2":48.0,"pv":-300,"miner_w":0,"minw":1000,"maxw":3500,"aus":58,"ein":40,"vor_unter":40,"vor_w":2000,"wmax":75,"schwelle":0,"prognose":None,"modus":"PV + Wärmevorrang","kuehler":False,"vorheizen":False,"vorheiz_plus":0,"sweet_w":0,"effizienz":False}
D=lambda pl,**k: C.decide(dict(base,plan=pl,**k),False,False)
print("aus:",D({"art":"aus","grund":"Fahrplan 22:00–06:00: aus"})["grund"])
print("fix:",D({"art":"fix","watt":2500,"grund":"x"})["watt"], "| fix voll:",D({"art":"fix","watt":2500},unten=57)["grund"])
print("pv ohne:",D({"art":"pv","grund":"PV"})["grund"],"| pv mit 2000:",D({"art":"pv","grund":"PV"},pv=2000)["watt"])
print("netz:",D({"art":"netz","watt":3500,"grund":"Börse"})["watt"])
print("temp 50, oben 44:",C.decide(dict(base,plan={"art":"temp","soll":50,"hyst":5}),False,False)["watt"],C.decide(dict(base,plan={"art":"temp","soll":50,"hyst":5}),False,False)["grund"])
print("temp 50, oben 47 (hyst):",C.decide(dict(base,oben=47,plan={"art":"temp","soll":50,"hyst":5}),False,False)["grund"])
print("temp erreicht + PV extra:",C.decide(dict(base,oben=53,unten=51,pv=2500,plan={"art":"temp","soll":50,"hyst":5,"pv_extra":True}),False,False))
print("temp erreicht ohne PV:",C.decide(dict(base,oben=53,unten=51,plan={"art":"temp","soll":50,"hyst":5,"pv_extra":True}),False,False)["grund"])
# Zeitfenster
z=P.zeiten_pruefen([{"tage":[0,1,2,3,4],"von":"22:00","bis":"6:00","art":"an","watt":2000},{"tage":[5,6],"von":"08:00","bis":"12:00","art":"temp","soll":55},{"tage":[0],"von":"12:00","bis":"14:00","art":"aus"}])
print(z)
mo=datetime(2026,11,30,23,0,tzinfo=tz)  # Montag
for t in [mo, mo+timedelta(hours=4), datetime(2026,12,5,6,30,tzinfo=tz), datetime(2026,12,5,9,0,tzinfo=tz), datetime(2026,11,30,13,0,tzinfo=tz), datetime(2026,11,30,15,0,tzinfo=tz)]:
    cfg={"fp_strategie":"manuell","fp_zeiten":z,"fp_ausserhalb":"aus"}
    print(t.strftime("%a %H:%M"), P.vorgabe(cfg,t,3500))
try: P.zeiten_pruefen([{"tage":[],"von":"1","bis":"2","art":"an"}])
except ValueError as e: print("Fehler ok:",e)
cfg={"fp_soll_tag":45,"fp_soll_nacht":40,"fp_tag_von":6,"fp_tag_bis":22}
print("soll 7h",P.soll_um(cfg,mo.replace(hour=7)),"23h",P.soll_um(cfg,mo))
# Börse
jetzt=datetime(2026,11,30,10,0,tzinfo=tz)
pr=lambda t: 0.25+0.1*math.sin((t.hour-3)/24*6.28)-0.12*(t.hour in (2,3,4))
inp=dict(base,oben=46,unten=40)
def sim(pf):
    return F.simulieren(jetzt,C.decide,inp,False,3.0,2.0,lambda t:0,lambda a:1.2,1163,400,35,preis=pr,festpreis=0.3,plan=pf,soll=lambda t:P.soll_um(cfg,t))
st=[]; h=jetzt
while h<datetime(2026,12,2,0,0,tzinfo=tz): st.append(h); h+=timedelta(hours=1)
cfg2=dict(cfg)
plan,r=P.boerse(sim,st,cfg2,pr,0.3,3500,58)
netz=[(h.strftime("%a %H"),round(pr(h)*100)) for h,v in plan.items() if v["art"]=="netz"]
print("Börse Netzstunden:",netz)
print("min oben vs soll:",min(x["oben"]-x["soll"] for x in r["stunden"]),"tage",r["tage"])
for x in r["stunden"][:6]: print(x["t"][11:16],x["w"],x["oben"],x["soll"],x["plan"],x["grund"])
# Regelung zum Vergleich
r0=sim(None); print("Regelung tage",r0["tage"])
