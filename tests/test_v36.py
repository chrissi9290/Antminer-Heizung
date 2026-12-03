import asyncio, time
src=open('test_v30.py').read()
exec(src.split("\nasync def main")[0])
sent=[]
class N2:
    def _send(s,kind,t,m,a,force=False): sent.append((kind,t,m)); return True
ctrl.notifier=N2()
async def main():
    E=ctrl.ex2
    # negativer Preis
    cfg.update(tarif_art="dynamisch", neg_aktiv=1, neg_schwelle_ct=0)
    ctrl.aktueller_preis=lambda: -0.02
    E._neg_tick(); assert E.neg and E.neg_bonus()>0 and sent[-1][0]=="negativ"
    ctrl.aktueller_preis=lambda: 0.25; E._neg_tick(); assert not E.neg
    # Aufstellraum-Drossel in der Regel
    import sys
    C2=sys.modules[type(ctrl).__module__]
    ents["aufstell_temp"]="sensor.raum"; H.states["sensor.raum"]=St(36)
    i=ctrl.inputs() if hasattr(ctrl,"inputs") else None
    print("raum_drossel", i and i.get("raum_drossel"))
    assert i["raum_drossel"][0]==36
    # Abzeichen
    ctrl.labor.zaehler={"pv_kwh":150,"sats":50000}
    E._abzeichen_tick(); assert E.erreicht["sonne"]==1 and not any(x[0]=="abzeichen" for x in sent)
    ctrl.labor.zaehler["pv_kwh"]=1200; E._abzeichen_tick(); assert any(x[0]=="abzeichen" for x in sent), sent
    print([ (a["name"],a["stufe_name"],a["pct"]) for a in E.abzeichen()][:3])
    # Klappe
    ents["abluft_klappe"]="switch.klappe"; ents["abluft_raum"]="sensor.wz"; H.states["switch.klappe"]=St("off"); H.states["sensor.wz"]=St(19.5)
    cfg.update(klappe_aktiv=1); ctrl.total_power=lambda: 1500; ctrl.aussen=lambda: 4.0
    await E._klappe_tick(); print(E.klappe); assert E.klappe["haus"]
    # Saison
    from datetime import date, timedelta
    cfg.update(saison_auto=1, heizgrenze=15)
    E.saison="winter"
    for i in (1,2,3): E.tage[(date.today()-timedelta(days=i)).isoformat()]=[20*30,30]
    ctrl._tag_aussen=lambda d: 19
    import datetime as dtm
    E._saison_tag=""
    class FakeDT(dtm.datetime):
        @classmethod
        def now(cls,tz=None): return dtm.datetime(2026,6,1,11,0)
    import importlib
    M=sys.modules[type(E).__module__]; M.datetime=FakeDT
    E._saison_tick(); print(E.saison, sent[-1]); assert E.saison=="sommer"
asyncio.run(main()); print("v36 ok")
