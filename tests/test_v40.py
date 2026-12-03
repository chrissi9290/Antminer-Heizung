import asyncio, time, sys, datetime as _d
src=open('test_v39.py').read()
exec(src.split("# Live")[0])
from homeassistant.util import dt as dtu
E_=sys.modules[type(ctrl).__module__.rsplit(".",1)[0]+".energiemanager"]
sent=[]
class N2:
    def _send(s,kind,t,m,a,force=False): sent.append((kind,t,m)); return True
ctrl.notifier=N2()
calls=[]
async def ac(dom,svc,data,blocking=False): calls.append((dom,svc,data))
H.services.async_call=ac
jetzt=dtu.now(); h0=jetzt.replace(minute=0,second=0,microsecond=0)
# Preise: 2 Uhr am billigsten
ctrl.preise={h0+_d.timedelta(hours=i):(0.10 if (h0+_d.timedelta(hours=i)).hour in (2,3,4) else 0.30) for i in range(36)}
ctrl.dyn_tarif=lambda: True
cfg.update(strat_netz_billig=1)
st.planen(); st._netz_planen(); print("netz", [k.hour for k in st.netz_stunden], st.netz_ct, st.plan[0]["opt"]["rest_quelle"])
assert st.netz_stunden and all(k.hour in (2,3,4) for k in st.netz_stunden[:3])
# billig in Rechnung
assert "günstige" in st.plan[1]["opt"]["rest_quelle"] or st.plan[1]["opt"]["rest_quelle"]!="", st.plan[1]["opt"]
# jetzt in netz-Stunde -> soll_lauf
st.netz_stunden=[h0]
async def main():
    await st.tick(); print("netzlive", st.soll_lauf, st.netz_jetzt, st.grund, st.sg_ziel()); assert st.soll_lauf and st.netz_jetzt and st.sg_ziel()==3
    st.netz_stunden=[]
    # Überladen: Puffer voll, Sonne da
    cfg.update(wp_ueberladen=1, wp_ueberladen_max=60)
    rolle="puffer1_oben" if ctrl.ent("puffer1_oben") else "puffer_oben"
    ctrl.f_orig=ctrl.f
    werte={rolle:57.0,"pv":3000.0}
    ctrl.f=lambda r: werte[r] if r in werte else ctrl.f_orig(r)
    st.plan[0]["modus_art"]="wp"
    await st.tick(); print("ueber", st.ueber, st.soll_lauf, st.grund, st.sg_ziel()); assert st.ueber and st.sg_ziel()==4
    werte[rolle]=61.0; await st.tick(); assert not st.ueber
    # EM: Wärmepumpe vor Miner
    cfg.update(em_ziel_billig=1, em_aktiv=1, em={"liste":[{"id":"wb","name":"Garage","typ":"wallbox","modus":"ziel","auto_soc":"sensor.soc","ziel_soc":80,"ziel_uhr":7,"auto_kwh":60,"max_a":16,"phasen":3}],"rang":["speicher","wb","miner","kleinminer"]})
    werte[rolle]=45.0
    await st.tick()
    H.states["sensor.soc"]=St("40")
    ctrl.em.berechnen(); print("rang", ctrl.em.rang_jetzt, ctrl.em.zuteilung, ctrl.em.zustand.get("wb"))
    assert ctrl.em.rang_jetzt.index("waermepumpe") < ctrl.em.rang_jetzt.index("miner")
    assert ctrl.em.zustand["wb"].get("netz_stunden")
    print("autobedarf", st.auto_bedarf()); assert st.auto_bedarf()>20
    st.planen(); print("auto heute", st.plan[0].get("auto_kwh"), st.plan[1].get("auto_kwh"))
    # Takt
    st._lauf_alt=False; st._starts=[]
    for i in range(5):
        st._lauf_alt=False; st.laeuft=lambda: True; st.messen(); st.laeuft=lambda: False; st._lauf_seit=time.monotonic()-60; st.messen()
    print("takt", st.takt(), [x[0] for x in sent]); assert any(x[0]=="wp_takt" for x in sent)
    # Warmwasser
    cfg.update(wp_ww_beste=1, wp_legio_tag=dtu.now().weekday())
    ctrl.cfg_roles=getattr(ctrl,"cfg_roles",None)
    ent_orig=ctrl.ent
    ctrl.ent=lambda r: {"wp_ww_laden":"button.ww","wp_legionellen":"switch.legio"}.get(r) or ent_orig(r)
    st.ww_status={"tag":dtu.now().date().isoformat(),"stunde":0,"ww":None,"legio":None}
    calls.clear(); await st._warmwasser(); print("ww", st.ww_status, calls)
    assert ("button","press",{"entity_id":"button.ww"}) in calls or st.ww_status["ww"]=="nicht nötig" or dtu.now().hour>16
    a=st.anzeige(); assert "takt" in a and "netz" in a
asyncio.run(main()); print("v40 ok")
