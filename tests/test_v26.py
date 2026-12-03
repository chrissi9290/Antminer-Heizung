import sys, importlib.util, types
from datetime import datetime, timedelta, timezone, date
B='@@REPO@@/custom_components/s21_heizung/'
def lade(name):
    spec=importlib.util.spec_from_file_location(name,B+name+".py"); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
EM=lade("energiemanager"); NL=lade("netzladen"); PC=lade("pvcheck")
# em_pruefen
c=EM.em_pruefen({"liste":[{"name":"Wallbox","typ":"wallbox","id":"wb"},{"name":"Heizstab","typ":"regelbar","min_w":500,"max_w":3000,"id":"hs"},{"typ":"quatsch","id":"miner"}],"rang":["wb","miner","quatsch"]})
assert [e["id"] for e in c["liste"]]==["wb","hs","miner_3"], c["liste"]
assert c["rang"][:2]==["wb","miner"] and set(c["rang"])=={"wb","miner","speicher","waermepumpe","kleinminer","hs","miner_3"}, c["rang"]
assert c["liste"][2]["typ"]=="schalter"
# verteilen: 5000 W verfügbar, Speicher will 3000, Wallbox 1.38–11 kW, Miner 800–3500
r=EM.verteilen(5000,[{"id":"speicher","max":3000},{"id":"wb","min":4140,"max":11040},{"id":"miner","min":800,"max":3500}])
assert r=={"speicher":3000,"wb":0,"miner":2000}, r
r=EM.verteilen(9000,[{"id":"wb","min":4140,"max":11040},{"id":"miner","min":800,"max":3500}])
assert r["wb"]==9000 and r["miner"]==0, r
# Hysterese: läuft schon, 4000 reicht (min 4140 - 150)
r=EM.verteilen(4000,[{"id":"wb","min":4140,"max":11040,"laeuft":True}])
assert r["wb"]==4140, r
# Schalter-Stufe: nur ganz oder gar nicht
r=EM.verteilen(2500,[{"id":"s","min":2000,"max":2000,"stufe":True},{"id":"miner","min":800,"max":3500}])
assert r=={"s":2000,"miner":0}, r
# fest (Sofort) nimmt auch aus dem Netz, Rest an andere
r=EM.verteilen(3000,[{"id":"miner","min":800,"max":3500},{"id":"wb","fest":11040,"min":4140,"max":11040}])
assert r["wb"]==11040 and r["miner"]==0, r
# sonne_min: Mindestteil fest + Überschuss
r=EM.verteilen(6000,[{"id":"wb","fest":4140,"min":4140,"max":11040}])
assert abs(r["wb"]-6000)<1e-9, r
# wunsch
wb=c["liste"][0]
assert EM.wunsch({**wb,"modus":"sonne_min"},False,False,True)==(6*230*3,6*230*3,16*230*3)
assert EM.wunsch({**wb,"modus":"sonne"},False,False,False)==(0,0,0)
assert EM.wunsch({**wb,"modus":"ziel"},False,True,None)[0]==16*230*3
# ziel_eilt: 50 % von 60 kWh auf 80 % = 18 kWh, 11 kW*0.9 ≈ 9.9 kW → ~1.8 h + 0.5
j=datetime(2026,11,30,4,0)
e=dict(wb, ziel_soc=80, ziel_uhr=7, auto_kwh=60)
assert EM.ziel_eilt(e,50,j)==(False, 18.0) or EM.ziel_eilt(e,50,j)[0] is False
assert EM.ziel_eilt(e,50,datetime(2026,11,30,5,0))[0] is True
assert EM.ziel_eilt(e,90,j)==(False,0.0)
# Netzladen
tz=timezone.utc
jetzt=datetime(2026,11,30,22,10,tzinfo=tz)
preise={}
for h in range(0,48):
    t=datetime(2026,11,30,0,tzinfo=tz)+timedelta(hours=h)
    preise[t]=0.18 if 1<= (h%24) <=4 else 0.32
cfg={"netzladen_ziel_soc":80,"netzladen_leistung_w":3000,"netzladen_max_ct":25,"netzladen_spread_ct":6,"netzladen_wirkungsgrad":85,"netzladen_pv_grenze":12,"netzladen_bis_uhr":7}
p=NL.planen(preise,jetzt,30,10,cfg,5)
assert len(p["stunden"])==2 and all(1<=t.hour<=4 for t in p["stunden"]), p
p=NL.planen(preise,jetzt,30,10,cfg,20); assert not p["stunden"] and "Sonne" in p["grund"]
p=NL.planen(preise,jetzt,79.9,10,cfg,5); assert not p["stunden"]
cfg2=dict(cfg,netzladen_max_ct=15); p=NL.planen(preise,jetzt,30,10,cfg2,5); assert not p["stunden"] and "Lohnt" in p["grund"], p
p=NL.planen({},jetzt,30,10,cfg,5); assert "Strompreise" in p["grund"]
# PV-Check
tage=[{"d":f"2026-11-{i:02d}","ist":8.0,"ist1":5.0,"ist2":3.0,"prog":10.0} for i in range(1,20)]
b=PC.bewerten(tage); assert b["status"]=="ok" and b["ratio_ueblich"]==80, b
tage2=tage+[{"d":f"2026-11-{i:02d}","ist":3.0,"ist1":2.8,"ist2":0.2,"prog":10.0} for i in range(20,23)]
b=PC.bewerten(tage2); assert b["status"]=="warn" and "3 Tagen" in b["text"] and "Wechselrichter 2" in b["text"], b
pc=PC.PvCheck(None)
m=[]
for i in range(130):  # 32 min Null bei erwarteter Sonne
    m+=pc.tick("2026-11-30",12,15,0,None,20,3000,True,1000+i*15)
assert any(a=="pv_null1" for a,_ in m), m
m=pc.tick("2026-12-01",8,15,2000,None,20,3000,True,5000)
assert pc.tage[-1]["d"]=="2026-11-30"
# Spotpreise
for n in ["homeassistant","homeassistant.core","homeassistant.helpers","homeassistant.helpers.aiohttp_client"]:
    sys.modules.setdefault(n,types.ModuleType(n))
sys.modules["homeassistant.core"].HomeAssistant=object
sys.modules["homeassistant.helpers.aiohttp_client"].async_get_clientsession=lambda h:None
st=types.ModuleType("st"); st.Store=object; sys.modules["homeassistant.helpers.storage"]=st
SP=lade("spotpreis")
assert SP.je_stunde([0,900,1800,2700,3600],[10,20,30,40,50])=={0:25.0,3600:50.0}
assert SP.monate(date(2025,12,15),date(2026,2,3))==[(date(2025,12,15),date(2025,12,31)),(date(2026,1,1),date(2026,1,31)),(date(2026,2,1),date(2026,2,3))]
print("v26 ok")
