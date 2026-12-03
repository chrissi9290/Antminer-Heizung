import sys, types, asyncio, time
src=open('test_pumpen.py').read()
exec(src.split("async def main")[0])
import importlib.util
import datetime as _dtm
D=_dtm.datetime; date=_dtm.date
B='@@REPO@@/custom_components/s21_heizung/'
def lade(name):
    spec=importlib.util.spec_from_file_location(name,B+name+".py"); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
R=lade("raeume"); Z=lade("zuhause"); W=lade("waermequellen")
cfgR=R.raeume_pruefen({"liste":[{"name":"Wohnzimmer","thermostate":["climate.wz","sensor.x"],"sensor":"sensor.wz_t","eco":17,"plan":[{"tage":[0,1,2,3,4],"von":"06:00","bis":"22:00","temp":21.3},{"tage":[5,6],"von":"22:00","bis":"02:00","temp":20}]}]})
r=cfgR["liste"][0]; assert r["id"]=="wohnzimmer" and r["thermostate"]==["climate.wz"] and r["plan"][0]["temp"]==21.5
mo=D(2026,11,30,7,0)  # Montag
assert R.plan_temp(r,mo)==(21.5,True) and R.plan_temp(r,mo.replace(hour=23))==(17.0,False)
so=D(2026,12,6,23,0); assert R.plan_temp(r,so)==(20.0,True)
mo1=D(2026,12,7,1,0); assert R.plan_temp(r,mo1)==(20.0,True)  # So 22:00 -> Mo 02:00
nx=R.naechster_start(r,D(2026,11,30,5,0),2); assert nx and nx[0].hour==6 and nx[1]==21.5
assert R.ziel_mit_korrektur(21,20,22.5,True)==23.5 and R.ziel_mit_korrektur(21,20,30,True)==24.0 and R.ziel_mit_korrektur(21,None,22,True)==21
k=R.heizkurve([[t, 50-1.0*t] for t in (-5,-2,0,3,6,9)]); assert k and abs(k["b"]+1)<0.01 and abs(R.kurve_bei(k,0)-50)<0.1
try: R.raeume_pruefen({"liste":[{"plan":[{"tage":[1],"von":"6","bis":"22:00"}]}]}); assert False
except Exception as e: assert "HH:MM" in str(e)
# ICS
ics="BEGIN:VCALENDAR\r\nBEGIN:VEVENT\r\nDTSTART;VALUE=DATE:20261203\r\nSUMMARY:Restmüll\r\nEND:VEVENT\r\nBEGIN:VEVENT\r\nDTSTART;VALUE=DATE:20261201\r\nRRULE:FREQ=WEEKLY;INTERVAL=2\r\nEXDATE;VALUE=DATE:20261215\r\nSUMMARY:Gelbe\r\n Tonne\r\nEND:VEVENT\r\nEND:VCALENDAR"
t=Z.ics_lesen(ics,date(2026,12,1),date(2026,12,31))
assert t==[(date(2026,12,1),"GelbeTonne"),(date(2026,12,3),"Restmüll"),(date(2026,12,29),"GelbeTonne")], t
assert Z.art_von("Gelber Sack")[0]=="gelb" and Z.art_von("Papiertonne")[0]=="papier" and Z.art_von("Biomüll")[0]=="bio" and Z.art_von("Restabfall")[0]=="rest"
# SG-Ready
assert W.wp_lohnt(3.5,10,8) and not W.wp_lohnt(1.5,10,8)
assert W.sg_stufe("auto",2000,1500,False,True,False)==3 and W.sg_stufe("auto",2000,1500,True,True,False)==2 and W.sg_stufe("miner",3000,1500,False,True,False)==2 and W.sg_stufe("auto",0,1500,False,True,True)==1
# Räume im Controller
calls=[]
_alt=H.services.async_call
async def _call(domain, service, data, blocking=False, return_response=False):
    calls.append((domain,service,data))
    if domain=="climate" and service=="set_temperature":
        st=H.states[data["entity_id"]]; H.states[data["entity_id"]]=St(st.state,{**st.attributes,"temperature":data["temperature"]})
    elif domain=="climate" and service=="set_hvac_mode":
        st=H.states[data["entity_id"]]; H.states[data["entity_id"]]=St(data["hvac_mode"],st.attributes)
    else: await _alt(domain,service,data,blocking)
H.services.async_call=_call
class N:
    def _send(s,*a,**k): return True
ctrl.notifier=N()
async def main():
    cfg["raeume"]={"liste":[{"name":"Bad","thermostate":["climate.bad"],"sensor":"sensor.bad_t","eco":18,"plan":[{"tage":list(range(7)),"von":"00:00","bis":"24:00","temp":22}]}]}
    cfg["raeume_aktiv"]=1; cfg["r_korrektur"]=1; cfg["r_spar_aktiv"]=1; cfg["r_spar_unter"]=35; cfg["r_spar_temp"]=18
    H.states["climate.bad"]=St("off",{"hvac_modes":["off","heat"],"current_temperature":21.0,"temperature":15,"min_temp":5,"max_temp":30})
    H.states["sensor.bad_t"]=St(20.0)
    H.states["sensor.po"]=St(44)
    await ctrl.raeume.tick()
    assert H.states["climate.bad"].state=="heat" and H.states["climate.bad"].attributes["temperature"]==23.0, (calls, H.states["climate.bad"].attributes)
    # Puffer kalt -> Spar
    H.states["sensor.po"]=St(30); ctrl.raeume.sofort(); await ctrl.raeume.tick()
    assert ctrl.raeume.spar and H.states["climate.bad"].attributes["temperature"]==19.0, H.states["climate.bad"].attributes
    H.states["sensor.po"]=St(37); ctrl.raeume.sofort(); await ctrl.raeume.tick(); assert ctrl.raeume.spar   # Hysterese
    H.states["sensor.po"]=St(39); ctrl.raeume.sofort(); await ctrl.raeume.tick(); assert not ctrl.raeume.spar
    # Boost
    ctrl.raeume.boost_setzen("bad",30,25); await ctrl.raeume.tick()
    assert H.states["climate.bad"].attributes["temperature"]==26.0
    a=ctrl.raeume.anzeige(); assert a["liste"][0]["boost_bis"] and a["liste"][0]["grund"].startswith("Boost")
    ctrl.raeume.boost_aus("bad")
    # Raumfühler nur messen & lernen: Thermostat bekommt das Soll ohne Korrektur
    assert R.raeume_pruefen({"liste":[{"name":"X","sensor":"sensor.a"}]})["liste"][0]["nachfuehren"] is True
    cfg["raeume"]={"liste":[{**cfg["raeume"]["liste"][0],"nachfuehren":False}]}
    cfg["r_spar_aktiv"]=0; ctrl.raeume.sofort(); await ctrl.raeume.tick()
    rr=ctrl.raeume.cfg()["liste"][0]
    assert H.states["climate.bad"].attributes["temperature"]==22.0, H.states["climate.bad"].attributes
    assert ctrl.raeume.lern_ist(rr)==20.0 and ctrl.raeume.quelle(rr)=="fuehler"
    H.states["sensor.bad_t"]=St("unavailable")
    assert ctrl.raeume.lern_ist(rr) is None and ctrl.raeume.ist(rr)==21.0 and ctrl.raeume.quelle(rr)=="fuehler_fehlt"
    H.states["sensor.bad_t"]=St(20.0)
    cfg["raeume"]={"liste":[{**cfg["raeume"]["liste"][0],"nachfuehren":True}]}
    print("raeume ok", ctrl.raeume.anzeige()["liste"][0]["grund"])
    print("attrs", list(ctrl.attributes().keys())[-9:])
asyncio.run(main())
print("v30 ok")
