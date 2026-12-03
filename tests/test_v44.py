import asyncio, time, sys, datetime as _d, random
src=open('test_v40.py').read()
exec(src.split("asyncio.run(main())")[0].replace("async def main():","async def _alt():"))
from homeassistant.util import dt as dtu
pkg=type(ctrl).__module__.rsplit(".",1)[0]
import importlib
KI=importlib.import_module(pkg+".ki"); HM=importlib.import_module(pkg+".hashmarkt"); W=importlib.import_module(pkg+".warum"); SA=importlib.import_module(pkg+".saison")
cfg.update(ki_lernen=1, hashmarkt=1, hashmarkt_push_pct=15, saison_assistent=1)
ki=ctrl.ki; ki.zuruecksetzen()
# 2 Hausverbrauch: 4 Proben für Mo 7 Uhr
t=dtu.now().replace(hour=7); wd=t.weekday()
ctrl.fluss_daten=lambda: {"haus":0.0,"netz":-500,"hat":{"pv":False}}
pr_alt=ctrl.prog; ctrl.prog=lambda a,roh=False: 3000.0
for i in range(4): ki._haus_lernen(t)
assert ki.haus_kw(wd,7) is None  # ohne Erzeugungssensor tagsüber nicht lernen
ctrl.prog=pr_alt
ctrl.fluss_daten=lambda: {"haus":800.0,"hat":{"pv":True}}
for i in range(4): ki._haus_lernen(t)
assert abs(ki.haus_kw(wd,7)-0.8)<1e-6 and ki.haus_kw(wd,8) is None, ki.haus
assert 0<ki.haus_bereit()<0.01
# 3 Preis: Muster lernen, Niveau skalieren
h0=dtu.now().replace(minute=0,second=0,microsecond=0)-_d.timedelta(days=15)
ctrl.preise={h0+_d.timedelta(hours=i):(0.10 if (h0+_d.timedelta(hours=i)).hour<6 else 0.30) for i in range(24*15)}
ctrl.dyn_tarif=lambda: True
ki._preise_lernen()
z=dtu.now().replace(hour=3,minute=0,second=0,microsecond=0)
assert abs(ki.preis_schaetzung(z)-10)<0.5, ki.preis_schaetzung(z)
bekannt=[(h0+_d.timedelta(hours=i), (20.0 if (h0+_d.timedelta(hours=i)).hour<6 else 60.0)) for i in range(12)]
s2=ki.preis_schaetzung(z,bekannt); print("preis skaliert", s2); assert 15<s2<25
assert ki.preis_bereit()>0.9
# 4 Normalzustand: 130 normale Werte, dann Ausreißer
werte={"v":10.0}
ki._messgroessen=lambda: {"miner_eff":(werte["v"],"3000","Hashrate je kW (Miner)")}
for i in range(130):
    werte["v"]=10.0+random.uniform(-0.1,0.1); ki._normal_pruefen(1000.0+i*60)
assert not ki.auffaellig
werte["v"]=8.0
sent.clear(); ki._normal_pruefen(20000.0); assert ki.auffaellig, ki.normal
ki._normal_pruefen(20000.0+7300); print("normal", [x[0] for x in sent]); assert any(x[0]=="normal" for x in sent)
na=ki.normal_anzeige(); assert na["auffaellig"] and "miner_eff" in na["gelernt"]
# 1 Selbstlernen: Fake-Rückblick
class FS:
    tage={"2026-01-01":{"plan_vortag":{"s":10.0,"sf":1.0}}}
    def aktiv(s): return True
    def rueckblick(s,n): return {"tage":[{"datum":"2026-01-01","heute":False,"s":8.0,"ist":5.0,"nur_wp":4.0,"nur_miner":4.5}]}
st_alt=ctrl.strat; ctrl.strat=FS()
ki.sl["tag"]=""; ki._selbstlernen(dtu.now())
print("sl", ki.sl); assert ki.sl["s_faktor"]==0.8 and ki.sl["arme"]["0.0"]["n"]==1 and ki.sl["bias"]==-0.15
cfg.update(ki_lernen=0); assert ki.bias()==0.0 and ki.s_faktor()==1.0; cfg.update(ki_lernen=1)
ctrl.strat=st_alt
import json; json.dumps(ki.anzeige()); json.dumps(ki.daten())
# 9 Hashmarkt (echter NiceHash-Wert vom 03.12.2026: paying 4.369e-11 → 4.369e-7 BTC je TH/s und Tag)
assert abs(HM.btc_je_th_tag(4.3691878742794126e-11)-4.3691878742794126e-07)<1e-15 and HM.btc_je_th_tag(0) is None
hp=HM.eigener_hashprice({"diff":1.5e14,"eur":80000,"reward":3.15},None,2); print("hashprice", hp); assert 0.02<hp<0.05
hm=ctrl.hashmarkt
hm.daten={"btc_th_tag":6e-7}
ctrl.rent={"hashprice_eur":0.04,"jth":17}
ctrl.netzwerk.daten={"eur":90000,"diff":1.5e14}
sent.clear(); hm._besser_seit=time.monotonic()-7*3600; hm._gemeldet=-1e9
hm._vergleichen(); print("hm", hm.daten, [x for x in sent if x[0]=="hashmarkt"])
assert hm.daten["pct"]>15 and any(x[0]=="hashmarkt" for x in sent) and "," in [x for x in sent if x[0]=="hashmarkt"][0][2]
cfg.update(hashmarkt_th=200); hm._vergleichen(); assert hm.daten["verkauf_tag"]>hm.daten["eigen_tag"]>0
hm.daten={"btc_th_tag":1e-3}; hm._vergleichen(); assert hm.daten.get("unplausibel")
# ohne Hashprice aus rent: selbst berechnen
ctrl.rent={}; hm.daten={"btc_th_tag":4.4e-7}; hm._vergleichen(); print("ohne rent", hm.daten); assert hm.daten.get("eigen_eur") and not hm.daten["fehlt"]
ctrl.netzwerk.daten=None; hm._vergleichen(); assert hm.daten["fehlt"]; print("fehlt", hm.daten["fehlt"])
ctrl.netzwerk.daten={"eur":90000,"diff":1.5e14}
# eigener Preis manuell
cfg.update(hashmarkt_btc_ph=0.0005); hm._at=-1e9; asyncio.run(hm.tick()); assert abs(hm.daten["btc_th_tag"]-5e-7)<1e-12 and hm.daten["quelle"]=="manuell"; cfg.update(hashmarkt_btc_ph=0)
json.dumps(hm.anzeige())
# 5 Warum
punkte=W.erklaeren(ctrl); print("warum", [(p["geraet"],p["zustand"]) for p in punkte]); assert punkte and all(p["gruende"] for p in punkte)
json.dumps(punkte)
# 10 Saison
ex2=ctrl.ex2; ex2.saison="sommer"
ctrl.strat.plan=[{"aussen":5},{"aussen":4.0},{"aussen":6.0}]
cfg.update(heizgrenze=15, frost_aktiv=0, kamin_aktiv=1, kamin_assist=0, kamin_tipp=0)
sent.clear(); sa=ctrl.saison; sa._at=-1e9; sa._zuletzt=""; sa.erledigt=set(); sa.tick()
print("saison", sa.richtung, [v["id"] for v in sa.offen], [x[1] for x in sent])
assert sa.richtung=="winter" and any(v["id"]=="frost" for v in sa.offen) and any(x[0]=="saison" for x in sent)
gesetzt={}
async def es(w): gesetzt.update(w); cfg.update(w)
ctrl.einstellungen_setzen=es
async def m2():
    k=[v for v in sa.offen if v["id"]=="frost"][0]["key"]
    await sa.anwenden(k, True); assert gesetzt.get("frost_aktiv")==1 and k in sa.erledigt
    k2=[v for v in sa.offen if v["id"]=="kamin"][0]["key"]
    await sa.anwenden(k2, False); assert "kamin_assist" not in gesetzt
asyncio.run(m2())
sent.clear(); sa._at=-1e9; sa.tick(); assert not any(x[0]=="saison" for x in sent)  # nur einmal melden
assert not any(v["id"] in ("frost","kamin") for v in sa.offen)
json.dumps(sa.anzeige()); json.dumps(ctrl.strat.anzeige(), default=str)
print("v44 ok")
