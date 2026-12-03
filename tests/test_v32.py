import sys, types, asyncio, time
src=open('test_v30.py').read()
exec(src.split("\nasync def main")[0])
sent=[]
class N2:
    def _send(s,kind,t,m,a,force=False): sent.append((kind,t,m)); return True
ctrl.notifier=N2()
import importlib.util
def lade(name):
    spec=importlib.util.spec_from_file_location("s21_heizung."+name,B+name+".py"); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
async def main():
    # Füllstand: wie Übersicht
    cfg.update(puffer_min_nutz=35, puffer_min_unten=25)
    H.states["sensor.po"]=St(58); H.states["sensor.pu"]=St(58)
    aus=ctrl.nv("puffer_aus"); print("aus",aus, "pct", ctrl.puffer_pct())
    assert ctrl.puffer_pct()==100
    H.states["sensor.po"]=St(46.5); H.states["sensor.pu"]=St(41.5)
    p=ctrl.puffer_pct(); assert 45<=p<=55, p
    # Räume: voll + abwesend
    cfg["raeume"]={"liste":[{"name":"Bad","thermostate":["climate.bad"],"eco":18,"plan":[{"tage":list(range(7)),"von":"00:00","bis":"24:00","temp":20}]}]}
    cfg.update(raeume_aktiv=1, r_korrektur=0, r_spar_aktiv=0, r_voll_aktiv=1, r_voll_pct=90, r_voll_hyst=10, r_voll_temp=22.5, r_voll_nur_tag=0, r_abwesend_temp=16)
    H.states["climate.bad"]=St("heat",{"hvac_modes":["off","heat"],"current_temperature":20.0,"temperature":20,"min_temp":5,"max_temp":30})
    H.states["sensor.po"]=St(58); H.states["sensor.pu"]=St(56)
    ctrl.raeume.sofort(); await ctrl.raeume.tick()
    assert ctrl.raeume.voll and H.states["climate.bad"].attributes["temperature"]==22.5, H.states["climate.bad"].attributes
    H.states["sensor.pu"]=St(52); ctrl.raeume.sofort(); await ctrl.raeume.tick()   # ~88 % -> Hysterese hält
    assert ctrl.raeume.voll, ctrl.puffer_pct()
    H.states["sensor.po"]=St(48); H.states["sensor.pu"]=St(40); ctrl.raeume.sofort(); await ctrl.raeume.tick()
    assert not ctrl.raeume.voll and H.states["climate.bad"].attributes["temperature"]==20
    ctrl.raeume.abwesend_setzen(True, time.time()+3600); await ctrl.raeume.tick()
    assert H.states["climate.bad"].attributes["temperature"]==16, H.states["climate.bad"].attributes
    a=ctrl.raeume.anzeige(); assert a["abwesend"] and a["liste"][0]["grund"].startswith("Abwesend"), a["liste"][0]["grund"]
    ctrl.raeume.abwesend_bis=time.time()-1; ctrl.raeume.sofort(); await ctrl.raeume.tick()
    assert not ctrl.raeume.abwesend and H.states["climate.bad"].attributes["temperature"]==20
    print("räume ok", a["liste"][0]["grund"])
    # Kamin-Assistent
    ents["kamin_temp"]="sensor.kt"; cfg.update(kamin_aktiv=1, kamin_assist=1, kamin_an_temp=45, kamin_nachlegen_k=8, kamin_voll_pct=85)
    K=ctrl.kamin
    for t in (50,60,70,72,72):
        H.states["sensor.kt"]=St(t); K.tick()
    assert K.phase in ("anheizen","brennt"), K.phase
    H.states["sensor.kt"]=St(63); K.tick()
    assert K.phase=="abbrand" and any(x[0]=="kamin_nachlegen" for x in sent), (K.phase, sent)
    H.states["sensor.kt"]=St(60); K.tick(); H.states["sensor.kt"]=St(64); K.tick()
    assert K.nachgelegt==1 and K.phase=="anheizen"
    H.states["sensor.po"]=St(58); H.states["sensor.pu"]=St(57); K.tick()
    assert any(x[0]=="kamin_voll" for x in sent) and K.empfehlung()=="voll"
    H.states["sensor.kt"]=St(30); K.tick(); assert K.phase=="aus"
    print("kamin ok", K.anzeige())
    # Wächter große Miner
    W=ctrl.waechter; cfg.update(waechter_aktiv=1, waechter_pct=80, waechter_min=0)
    ents["hashrate"]="sensor.hr"; H.states["sensor.hr"]=St(200,{"unit_of_measurement":"TH/s"}); H.states["sensor.l1"]=St(3200)
    W.tick(); assert abs(W.jth["1"]-16)<0.01, W.jth
    H.states["sensor.hr"]=St(120,{"unit_of_measurement":"TH/s"}); W.tick(); W.tick()
    assert W.meldungen and any(x[0]=="waechter" for x in sent), W.meldungen
    print("wächter ok", W.anzeige()["meldungen"][0]["text"])
    # Vorschau
    E=lade("ertrag")
    v=E.vorschau({"mining_ct":10,"waerme_ct":15},{"anpassung":{"aenderung_pct":5,"datum_ms":time.time()*1000+3*86400000},"hoehe":930000,"reward":3.2},time.time()*1000)
    assert abs(v["anpassung"]["mining_ct"]-9.52)<0.01 and v["halving"]["block"]==1050000 and v["halving"]["subsidy_btc"]==1.5625
    assert abs(v["halving"]["mining_ct"]-10*(3.2-1.5625)/3.2)<0.01
    print("vorschau ok", v)
    # Platz für Sonne
    cfg.update(pv_platz_aktiv=1, pv_platz_max_k=10, puffer_liter=1000, wasseranteil=90)
    ctrl.rent={"tage":[{"tag":"morgen","empfehlung":"nur_pv","pv_miner_kwh":12},{"tag":"heute","empfehlung":"nur_pv","pv_miner_kwh":12}]}
    k=ctrl.pv_platz_k(); print("platz", k, ctrl.pv_platz)
    h=C.dt_util.now().hour
    assert (k>0) == (h>=16 or h<11)
asyncio.run(main())
print("v32 ok")
import datetime as _d2
_alt=C.dt_util.now
C.dt_util.now=lambda: _d2.datetime(2026,12,1,20,0)
cfg.update(pv_platz_aktiv=1)
ctrl.rent={"tage":[{"tag":"morgen","empfehlung":"nur_pv","pv_miner_kwh":12}]}
k=ctrl.pv_platz_k(); print("platz abends", k, ctrl.pv_platz); assert 9<k<=10
ctrl.rent={"tage":[{"tag":"morgen","empfehlung":"alles","pv_miner_kwh":12}]}
assert ctrl.pv_platz_k()==0
C.dt_util.now=_alt
print("platz ok")
