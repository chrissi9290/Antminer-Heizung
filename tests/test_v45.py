import asyncio, time, sys, datetime as _d, json
src=open('test_v40.py').read()
exec(src.split("asyncio.run(main())")[0].replace("async def main():","async def _alt():"))
from homeassistant.util import dt as dtu
import importlib
pkg=type(ctrl).__module__.rsplit(".",1)[0]
VS=importlib.import_module(pkg+".vorschau"); NB=importlib.import_module(pkg+".notbetrieb"); FB=importlib.import_module(pkg+".flussbilanz"); ZI=importlib.import_module(pkg+".ziele")
C=sys.modules[type(ctrl).__module__]
cfg.update(notbetrieb=1, puffer_liter=1000, wasseranteil=90)
# ---------- 6 Vorschau: 2 Tage synthetische Aufzeichnung
basis=ctrl._inputs_roh()
vs=ctrl.vorschau; vs.snaps=[]
import math
t0=time.time()-2*86400
for k in range(2*24*6):
    h=(k/6)%24
    s={kk:VS._json(v) for kk,v in basis.items()}
    pv=max(0.0, math.sin(math.pi*(h-7)/10))*4500 if 7<=h<=17 else 0.0
    s.update(pv=pv, oben=50+3*math.sin(k/20), unten=48+5*math.sin(k/30), modus="PV + Wärmevorrang", plan=None, preis_modus="", preis=0.30, mining_ct=8.0, kuehler=False, ueberschuss=False, prognose=20, w1=40, w2=45, miner_w=0)
    s.update(_t=t0+k*600, _preis=0.30, _waerme=0.12, _hb=False, _ww=False)
    vs.snaps.append(s)
r0=vs.rechnen({}); assert not r0["ok"]
r=vs.rechnen({"puffer_aus": ctrl.nv("puffer_aus")-4}); print("vorschau", r["diff"], r["puffer_k"])
assert r["ok"] and r["diff"]["kwh"]<=0, r["diff"]
r2=vs.rechnen({"puffer_aus": ctrl.nv("puffer_aus")+4}); print("vorschau+", r2["diff"]); assert r2["diff"]["kwh"]>=0
r3=vs.rechnen({"min_watt": 3000}); print("minw", r3["diff"])
json.dumps(r)
# Delta-Speicherung hin und zurück
d=vs._daten(); assert len(json.dumps(d))<len(json.dumps(vs.snaps))/3, (len(json.dumps(d)),len(json.dumps(vs.snaps)))
voll={}; out=[]
for delta in d["d"]:
    voll={**voll,**delta}
    for k in delta.get("_weg",[]): voll.pop(k,None)
    out.append({k:v for k,v in voll.items() if k!="_weg"})
assert out==vs.snaps
vs.snaps=vs.snaps[:10]; assert not vs.rechnen({"puffer_aus":50})["ok"]
# ---------- 8 Notbetrieb
sent.clear()
nb=ctrl.notbetrieb; nb.aktiv={}; nb._fehlt_seit={}
roh=dict(basis); roh.update(pv=None, oben=55.0, unten=None, w1=40.0, w2=45.0, minw=1000, maxw=3000)
ctrl.prog=lambda a,roh=False: 4000.0
ent0=ctrl.ent; ctrl.ent=lambda r: ent0(r) or ("sensor."+r if r in ("pv","puffer_unten","puffer_oben","wasser2") else None)
i=nb.anpassen(roh); assert not nb.aktiv  # erst nach 2 min
for k in nb._fehlt_seit: nb._fehlt_seit[k]-=200
i=nb.anpassen(roh); print("not", nb.aktiv, i["pv"], i["unten"], i["maxw"], [x[0] for x in sent])
assert "pv" in nb.aktiv and "unten" in nb.aktiv and i["pv"]>0 and abs(i["unten"]-(55-nb.schichtung))<1e-6 and i["maxw"]==1000
assert any(x[0]=="notbetrieb" for x in sent)
d=C.decide(i, False, False); print("decide im Notbetrieb", d.get("watt"), d.get("grund"))
sent.clear(); roh2=dict(roh); roh2.update(pv=2000.0, unten=48.0); i=nb.anpassen(roh2); assert not nb.aktiv and any("beendet" in x[1] for x in sent)
# Wasser fehlt → aus
roh3=dict(roh2); roh3.update(w1=None, w2=None); nb.anpassen(roh3)
for k in nb._fehlt_seit: nb._fehlt_seit[k]-=200
i=nb.anpassen(roh3); assert i["maxw"]==0 and "wasser" in nb.aktiv
cfg.update(notbetrieb=0); i=nb.anpassen(roh3); assert i["maxw"]==roh3["maxw"]; cfg.update(notbetrieb=1)
ctrl.ent=ent0
json.dumps(nb.anzeige())
# ---------- 9 Flussbilanz
fl,g=FB.verteilen({"pv":6000,"netz":-1000,"akku":500,"haus":800,"miner":3000,"wp":700,"auto":0,"km":0})
print("fluss", fl); assert abs(sum(fl.values())-6000)<1 and fl["pv>einsp"]==1000 and "netz>miner" not in fl
fl,g=FB.verteilen({"pv":0,"netz":3500,"akku":-500,"haus":1000,"miner":3000})
assert abs(fl.get("netz>miner",0)+fl.get("akku>miner",0)-3000)<1 and abs(sum(fl.values())-4000)<1
fb=ctrl.flussbilanz; fb.tage={}
ctrl.fluss_daten=lambda: {"pv":5000,"netz":-500,"akku":0,"haus":500,"miner":4000,"wp":0,"auto":0,"km":0,"miner_th":3600,"wp_th":None,"hat":{"pv":True}}
for _ in range(10):
    fb._t=time.monotonic()-170; fb.tick()
z=fb.zeitraum("tag"); print("tag", z); assert z["quellen"]["pv"]>0.08 and z["waerme"]["miner"]>0 and z["eigenverbrauch_pct"]==90
for art in ("woche","monat","jahr"): assert fb.zeitraum(art)["tage"]==1
json.dumps(fb.daten())
# ---------- 10 Ziele
heute=dtu.now().date()
log=[{"d":(heute-_d.timedelta(days=n)).isoformat(),"sats":2000,"kwh":30,"pv":20,"netz_eur":2.0} for n in range(10,0,-1)]
class L:
    def tage_log(s): return log
ctrl.labor=L()
cfg.update(ziel_sats=200000, ziel_sats_ab=(heute-_d.timedelta(days=10)).isoformat(), ziel_sats_bis=(heute+_d.timedelta(days=20)).isoformat(), ziel_netz_eur=30, ziel_autopilot=1, ziel_max_ct=15)
ctrl.rent={"sats_kwh":200.0}
zs=ctrl.ziele.sats(); print("sats", zs); assert zs["status"]=="rueckstand" and zs["fehlt_tag"]>0 and zs["fehlt_kwh_tag"]
zn=ctrl.ziele.netz(); print("netz", zn)
i=ctrl.ziele.anpassen({"preis":0.12,"preis_modus":"","netz_max":0})
if zn["status"]!="aufgebraucht": assert i["preis_modus"]=="billig", ctrl.ziele.eingriff
i=ctrl.ziele.anpassen({"preis":0.30,"preis_modus":"","netz_max":0}); assert i["preis_modus"]=="" 
# Budget aufgebraucht → nur PV
log.append({"d":heute.isoformat(),"sats":100,"kwh":100,"pv":0,"netz_eur":40.0})
i=ctrl.ziele.anpassen({"preis":0.12,"preis_modus":"billig","netz_max":0}); print("budget", ctrl.ziele.eingriff); assert i["netz_max"]==1.0 and i["preis_modus"]==""
sent.clear(); ctrl.ziele.gemeldet={}; ctrl.ziele.tick(); print([x[1] for x in sent]); assert sum(1 for x in sent if x[0]=="ziel")==2
sent.clear(); ctrl.ziele.tick(); assert not sent
cfg.update(ziel_sats=1000); sent.clear(); ctrl.ziele.tick(); assert any("erreicht" in x[1] for x in sent)
cfg.update(ziel_autopilot=0); i=ctrl.ziele.anpassen({"preis":0.12,"preis_modus":"billig","netz_max":0}); assert i["netz_max"]==0
json.dumps(ctrl.ziele.anzeige())
# Gesamtablauf: inputs() mit beiden Stufen
ii=ctrl.inputs(); assert isinstance(ii, dict)
print("v45 ok")
