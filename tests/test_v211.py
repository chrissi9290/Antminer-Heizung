import sys, types, asyncio, time
src=open('test_pumpen.py').read()
exec(src.split("async def main")[0])
import importlib.util
B='@@REPO@@/custom_components/s21_heizung/'
def lade(name):
    spec=importlib.util.spec_from_file_location(name,B+name+".py"); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
K=lade("kleinminer"); HD=lade("hand")
r=K.stufen_zuteilen(50,[("a",20,"aus",14),("b",20,"aus",14),("c",20,"aus",14)],5,5)
assert r=={"a":"voll","b":"voll","c":"aus"}, r
r=K.stufen_zuteilen(40,[("a",20,"aus",14),("b",20,"aus",14),("c",20,"aus",None)],5,5)
assert r=={"a":"voll","b":"drossel","c":"aus"}, r
r=K.stufen_zuteilen(17,[("a",20,"voll",14)],5,5); assert r=={"a":"voll"}
r=K.stufen_zuteilen(12,[("a",20,"voll",14)],5,5); assert r=={"a":"drossel"}, r
r=K.stufen_zuteilen(22,[("a",20,"drossel",14)],5,5); assert r=={"a":"drossel"}, r  # hoch erst ab 25
assert K.pool_zerlegen("stratum+tcp://solo.ckpool.org:3333")==("solo.ckpool.org",3333)
assert K.pool_zerlegen("public-pool.io:21496")==("public-pool.io",21496) and K.pool_zerlegen("quatsch") is None
assert K.worker_name("Bitaxe Gamma #2")=="bitaxegamma2"
assert HD.ventil_pruefen(True,1000,52,31) and HD.ventil_pruefen(True,1000,52,45) is None and HD.ventil_pruefen(True,100,52,31) is None and HD.ventil_pruefen(False,1000,52,31) is None
class N:
    def __init__(s): s.msgs=[]
    def _send(s,*a,**k): s.msgs.append(a); return True
ctrl.notifier=N()
async def main():
    # Pumpenzähler
    cfg["pumpe_takt_max"]=2; cfg["pumpe_wartung_h"]=0
    hb=ctrl.handb; hb._t=0
    for i,st in enumerate(["off","on","off","on","off","on"]):
        H.states["switch.mp"]=St(st); hb._t=time.time()-15 if i else 0; hb.zaehlen()
    z=hb.zaehler_anzeige()["kuehlpumpe"]
    assert z["starts"]==3 and z["heute"]==3 and hb.zaehler["kuehlpumpe"]["s"]>=30, (z, hb.zaehler)
    assert any("taktet" in m[1] for m in ctrl.notifier.msgs), ctrl.notifier.msgs
    hb.zaehler_reset("kuehlpumpe"); assert hb.zaehler_anzeige()["kuehlpumpe"]["wartung_h"]==0
    d=hb.daten(); hb2=HD.Handbetrieb(ctrl,d); assert hb2.zaehler["kuehlpumpe"]["n"]==3
    # kleine Miner ohne Schalter mit Pause
    km=ctrl.km
    cfg["km"]={"liste":[{"name":"Bx","ip":"10.0.0.5","watt":20}]}; cfg["km_start_s"]=0; cfg["km_stopp_s"]=0
    m=km.cfg()["liste"][0]
    km.api[m["id"]]={"ok":True,"pause_ok":True,"paused":True,"freq":525}
    calls=[]
    async def fake_api(mm,meth,pfad,json=None): calls.append((meth,pfad,json)); return True
    km._api=fake_api
    H.states["sensor.pv"]=St(60)
    await km.regeln(km.cfg()["liste"], time.monotonic())
    assert ("POST","/api/system/resume",None) in calls and km.api[m["id"]]["paused"] is False, calls
    # Drosseln: Budget reicht nur gedrosselt
    cfg["km_drosseln"]=1; km.asic[m["id"]]={"f_min":400}; km.f_voll[m["id"]]=525
    H.states["sensor.pv"]=St(-8)   # läuft (20 W) → Budget 12 → drossel (14*... ) 
    print("drossel w", km.watt_drossel(m))
    calls.clear(); await km.regeln(km.cfg()["liste"], time.monotonic())
    assert ("PATCH","/api/system",{"frequency":400}) in calls, calls
    # Statistik
    km._stat_t=time.time()-60; km.statistik_zaehlen(km.cfg()["liste"])
    s=km.anzeige()["stats"][0]; assert s["monat"]["kwh"]>0 and s["monat"]["h"]>0, s
    print("km ok", km.anzeige()["liste"][0]["stufe"], s["monat"])
asyncio.run(main())
print("v211 ok")
import ast
from typing import Any
src=open('@@REPO@@/custom_components/s21_heizung/__init__.py').read()
fn=[n for n in ast.parse(src).body if isinstance(n,ast.FunctionDef) and n.name=="ausstattung"][0]
ns={"Any":Any,"KESSEL_ARTEN":("keiner","oel","gas","wp","pellets","fernwaerme")}; exec(ast.get_source_segment(src,fn),ns); A=ns["ausstattung"]
r=A({"kessel":"oel","fp_strategie":"boerse","dyn_steuern":1,"netzladen_aktiv":1},{},{})
assert r["tarif_art"]=="fest" and r["fp_strategie"]=="regelung" and r["dyn_steuern"]==0 and r["netzladen_aktiv"]==0, r
r=A({"kessel":"oel","fp_strategie":"boerse","dyn_steuern":1},{},{"strompreis_dyn":"sensor.x"})
assert r["tarif_art"]=="dynamisch" and r["fp_strategie"]=="boerse" and r["dyn_steuern"]==1
r=A({"kessel":"oel","tarif_art":"fest","fp_strategie":"boerse"},{},{"strompreis_dyn":"sensor.x"}); assert r["fp_strategie"]=="regelung"
print("tarif ok")
