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
HH=lade("haushalt")
from datetime import date, timedelta
async def main():
    # Validierung
    v=HH.haushalt_pruefen({"geraete":[{"name":"Waschmaschine","leistung":2000,"dauer":2,"frist":12,"schalter":"switch.wm","auto":True}],"zaehler":[{"name":"Strom","art":"strom","preis":0.3,"grund_jahr":120,"abschlag":90,"start":"2026-01-01"}],"wartung":[{"name":"Kehrung","tage":365,"zuletzt":"2025-12-05"}]})
    assert v["geraete"][0]["id"]=="waschmaschine" and v["zaehler"][0]["einheit"]=="kWh"
    cfg["haushalt"]=v
    h=ctrl.haushalt
    # bester Start: Sonne erst in 3 h
    t0=int(time.time())//3600*3600
    st=[(t0+i*3600, 3000 if 3<=i<=6 else 0, 30.0, 8.0) for i in range(13)]
    b=HH.bester_start(st,2,2000,t0+12*3600,t0)
    print("start in h",(b[0]-t0)/3600, b)
    assert 3<= (b[0]-t0)/3600 <=5 and b[2]>0.99
    # Zähler-Hochrechnung
    h.ablesungen["strom"]=[["2026-01-01",1000],["2026-07-01",3000]]
    z=h.zaehler_anzeige()[0]; print(z["hoch"], z.get("kosten_jahr"), z.get("differenz"))
    assert abs(z["hoch"]["jahr"]-2000*365/181)<1 and z["differenz"]<0
    # Wartung
    w=h.wartung_anzeige()[0]; print(w)
    # Öl
    cfg.update(oel_tank_l=3000, oel_warn_pct=20, oel_aktiv=1, oel_duese_lh=2)
    h.oel_setzen(500)
    h.oel["monate"]={date.today().strftime("%Y-%m"):100}
    h._vorrat_tick()
    print(h.vorrat_anzeige()["oel"]); assert any(x[0]=="vorrat" for x in sent) and (h.vorrat_anzeige()["oel"]["je_monat"] is None) == (date.today().day < 14)  # erst ab 14 Tagen Daten
    # Klima
    ents["dummy"]="x"
    cfg["raeume"]={"liste":[{"name":"Bad","thermostate":["climate.bad"],"feuchte":"sensor.bad_rh","sensor":"sensor.bad_t"}]}
    H.states["sensor.bad_rh"]=St(72); H.states["sensor.bad_t"]=St(21)
    ctrl.wetter.daten={"current":{"temperature_2m":2.0,"relative_humidity_2m":85}}
    k=ctrl.raeume.klima(ctrl.raeume.cfg()["liste"][0]); print(k)
    assert k["schimmel"]=="hoch" and k["lueften_hilft"] and k["lueften"]
    # Hygiene
    ents["ww_temp"]="sensor.ww"; H.states["sensor.ww"]=St(48); cfg.update(ww_hyg_aktiv=1)
    h.hyg_jetzt(); assert h.ww_soll(50)==60
    # Heizkreis
    ents["heiz_vorlauf"]="sensor.hvl"; ents["heiz_ruecklauf"]="sensor.hrl"; H.states["sensor.hvl"]=St(45); H.states["sensor.hrl"]=St(37)
    cfg["heiz_durchfluss_lh"]=600; ents["zirkpumpe"]="switch.zp"; H.states["switch.zp"]=St("on")
    hk=h.heizkreis(); print(hk); assert abs(hk["kw"]-600*1.163*8/1000)<0.01
    # Woche
    cfg["woche_anzeige"]="beides"
    wo=ctrl.woche(); print(wo["art"], len(wo["tage"]), wo["tage"][0])
    a=h.anzeige(); assert a["geraete"][0]["plan"] is None
    p=h.bereit("waschmaschine"); print("plan",p)
    await h.tick()
asyncio.run(main())
# Öltank per Messung: 2 Batterietanks à 1000 l, 150 cm hoch
cfg["oeltank"]={"form":"quader","anzahl":2,"hoehe_cm":150,"liter_je":1000}; cfg["oel_tank_l"]=2000
hh=ctrl.haushalt; hh.oel={}
d0=date.today()-timedelta(days=30)
r=hh.oel_messen(120, d0); assert r["liter"]==1600, r
hh.oel_setzen(0, 200)  # 200 l getankt
r=hh.oel_messen(105, date.today()); assert r["liter"]==1400, r
m=hh.oel["messungen"]; assert m[-1][3]==400, m  # 1600 + 200 − 1400
assert abs(sum(hh.oel["monate"].values())-400)<0.5, hh.oel["monate"]
v=hh.vorrat_anzeige()["oel"]; assert v["stand_l"]==1400 and v["tank"]["voll_je"]==1000 and v["messungen"][0][2]==1400
assert v["auswertung"]["perioden"][0]["menge"]==400 and abs(v["auswertung"]["kennzahlen"]["je_tag_letzte"]-400/30)<0.01, v["auswertung"]
hh.oel_setzen(1300, 0, date.today()+timedelta(days=10))  # „Stand setzen“ ohne Messung zählt mit
assert hh.oel["messungen"][-1][1] is None and hh.oel["messungen"][-1][3]==100
# nachträglich: Messung vor 15 Tagen vergessen → Zeiträume werden neu gerechnet
hh.oel_loeschen("messung", (date.today()+timedelta(days=10)).isoformat())
hh.oel_setzen(1500, 0, date.today()-timedelta(days=15))
m=hh.oel["messungen"]; assert [x[2] for x in m]==[1600,1500,1400] and [x[3] for x in m]==[None,100,300], m
assert hh.oel["stand_l"]==1400 and abs(sum(hh.oel["monate"].values())-400)<0.5
# nachträglich vergessene Tankung vor 20 Tagen (300 l) → Verbrauch im ersten Zeitraum 400 statt 100
hh.oel_setzen(0, 300, date.today()-timedelta(days=20))
assert [x[3] for x in hh.oel["messungen"]]==[None,400,300], hh.oel["messungen"]
hh.oel_loeschen("tankung", (date.today()-timedelta(days=20)).isoformat())
assert [x[3] for x in hh.oel["messungen"]]==[None,100,300]
print("v33 ok")
