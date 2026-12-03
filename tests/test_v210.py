import sys, types, asyncio, time
src=open('test_pumpen.py').read()
exec(src.split("async def main")[0])
B='@@REPO@@/custom_components/s21_heizung/'
KM=sys.modules[C.__name__.rsplit('.',1)[0]+'.kleinminer'] if C.__name__.rsplit('.',1)[0]+'.kleinminer' in sys.modules else None
import importlib.util
def lade(name):
    spec=importlib.util.spec_from_file_location(name,B+name+".py"); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
K=lade("kleinminer")
# --- reine Funktionen
assert K.diff_zahl("4.29G")==4.29e9 and K.diff_zahl(1234)==1234.0 and K.diff_zahl("812 M")==812e6 and K.diff_zahl(None) is None
c=K.km_pruefen({"liste":[{"name":"Bitaxe 1","ip":"http://192.168.1.50/","watt":18,"schalter":"switch.bx1"},{"name":"Bitaxe 1","id":"bitaxe1","modus":"quatsch"}]+[{"name":f"N{i}"} for i in range(40)]})
assert len(c["liste"])==30 and c["liste"][0]["ip"]=="192.168.1.50" and c["liste"][1]["modus"]=="sonne"
assert len({m["id"] for m in c["liste"]})==30
try: K.km_pruefen({"liste":[{"ip":"bad ip!"}]}); assert False
except Exception as e: assert "IP" in str(e)
r=K.zuteilen(100,[("a",40,False),("b",80,False),("c",20,False)],30,20)
assert r=={"a":True,"b":False,"c":True}, r
r=K.zuteilen(30,[("a",40,True)],30,20); assert r=={"a":True}
r=K.zuteilen(15,[("a",40,True)],30,20); assert r=={"a":False}
ch=K.chance_tag(1200, 1.0e14); assert 0<ch<1e-4, ch
# --- Handbetrieb im Controller
_alt=H.services.async_call
async def _call(domain, service, data, blocking=False, return_response=False):
    if service in ("open_cover","close_cover"): H.states[data["entity_id"]]=St("open" if service=="open_cover" else "closed")
    else: await _alt(domain, service, data, blocking)
H.services.async_call=_call
calls=[]
async def main():
    ctrl.handb.rollen={}
    err=await ctrl.handb.setzen("kuehlpumpe","hand"); assert err is None and ctrl.handb.aktiv("kuehlpumpe")
    await ctrl.handb.setzen("kuehlpumpe","an"); assert H.states["switch.mp"].state=="on", H.states["switch.mp"].state
    # Regelung darf nicht ausschalten
    await ctrl.switch("kuehlpumpe", False); assert H.states["switch.mp"].state=="on"
    await ctrl.handb.setzen("kuehlpumpe","aus"); assert H.states["switch.mp"].state=="off"
    # Hand-Start gesperrt, solange Hauptpumpe in Hand aus
    msg=await ctrl.hand_start(1000); assert msg and "Hand" in msg, msg
    # Notaus erzwingt Pumpe an, auch im Handbetrieb
    H.states["sensor.w1"]=St(80); await ctrl.trip("Test"); assert H.states["switch.mp"].state=="on" and ctrl.handb.rollen["kuehlpumpe"]["soll"]=="an"
    H.states["sensor.w1"]=St(45)
    # Pumpe aus verweigert, wenn Miner läuft
    H.states["switch.m1"]=St("on"); H.states["sensor.l1"]=St(2000)
    err=await ctrl.handb.setzen("kuehlpumpe","aus"); assert err and "Miner" in err, err
    H.states["switch.m1"]=St("off"); H.states["sensor.l1"]=St(5)
    # zurück auf Auto
    await ctrl.handb.setzen("kuehlpumpe","auto"); assert not ctrl.handb.aktiv("kuehlpumpe")
    err=await ctrl.handb.setzen("ventil","hand"); assert err and "zugeordnet" in err
    ents["ventil"]="cover.v"; H.states["cover.v"]=St("open")
    await ctrl.handb.setzen("ventil","puffer"); assert H.states["cover.v"].state=="closed", H.states["cover.v"].state
    print("status", ctrl.handb.status())
    # --- kleine Miner im Controller
    cfg["km"]={"liste":[{"name":"Bitaxe A","schalter":"switch.ka","watt":20},{"name":"Bitaxe B","schalter":"switch.kb","watt":20},{"name":"Nerd","modus":"immer","schalter":"switch.kc","watt":5}]}
    cfg["km_start_s"]=0; cfg["km_stopp_s"]=0
    for e in ("switch.ka","switch.kb","switch.kc"): H.states[e]=St("off")
    H.states["sensor.pv"]=St(60)  # 60 W Einspeisung, großer Miner aus
    await ctrl.km.regeln(ctrl.km.cfg()["liste"], time.monotonic())
    st={e:H.states[e].state for e in ("switch.ka","switch.kb","switch.kc")}
    assert st=={"switch.ka":"on","switch.kb":"off","switch.kc":"on"}, st
    H.states["sensor.pv"]=St(-40)  # Bezug: A läuft (20 W) → Budget -20
    await ctrl.km.regeln(ctrl.km.cfg()["liste"], time.monotonic())
    assert H.states["switch.ka"].state=="off" and H.states["switch.kc"].state=="on"
    print("km", ctrl.km.anzeige()["laufen"], ctrl.km.quelle)
asyncio.run(main())
print("v210 ok")
