import asyncio, time, sys, datetime as _d
src=open('test_v40.py').read()
exec(src.split("asyncio.run(main())")[0].replace("async def main():","async def _alt():"))
async def main():
    # Tageswerte + Abtauen
    werte={"wp_vorlauf":40.0,"wp_ruecklauf":42.0,"pv":500.0,"wp_durchfluss":20.0}
    fo=ctrl.f
    ctrl.f=lambda r: werte[r] if r in werte else fo(r)
    eo=ctrl.ent
    ctrl.ent=lambda r: ("sensor."+r) if r in ("wp_vorlauf","wp_ruecklauf","wp_durchfluss") else eo(r)
    st.laeuft=lambda: True; st.el_w=lambda: 2000.0; st.th_w=lambda: 6000.0
    st._t=time.monotonic()-30; st._lauf_alt=True; st._lauf_seit=time.monotonic()-2000
    for i in range(5):
        st._abtau=False; st._t=time.monotonic()-30; st.messen()
    g=st.gesundheit(); print("abtau", g); assert g["abtau_heute"]>=5 and g["abtau_stunde"]>=5
    assert any(m["art"]=="abtau" for m in st.meldungen)
    # Störung: Spreizung groß über 20 min
    werte.update(wp_vorlauf=50.0, wp_ruecklauf=38.0)
    st._stoer_seit={"spreizung_gross":time.monotonic()-1300}
    st._t=time.monotonic()-30; st.messen(); print("stoer", st.stoerungen); assert "spreizung_gross" in st.stoerungen
    from homeassistant.util import dt as dtu
    t=st.tage[dtu.now().date().isoformat()]; print({k:round(v,3) if isinstance(v,float) else v for k,v in t.items() if k!="plan"})
    assert t["einsp"]>0 and t["mi_kwh"]>0
    # Heizkurven-Berater: Räume zu warm
    st.hkb=[]
    import random
    for a in (-5,-5,-5,-5,0,0,0,0,5,5,5,5,10,10,10,10):
        st.hkb.append([a+random.random(), 40-0.8*a, 1.2, 1.5, "Bad"])
    b=st.berater(); print("berater", {k:b[k] for k in b if k!="bins"}, b["bins"][2]); assert b["kurve_neu"] and b["cop_plus_pct"]>0
    # Vorsorge
    cfg.update(kv_aktiv=1, kv_grenze=-5, kv_sturz=8, kv_ziel=60)
    st.plan[1]["tmin"]=-9
    vs=st.vorsorge(); print("vorsorge", vs); assert vs
    # Rückblick: gestern mit Plan
    gestern=(dtu.now().date()-_d.timedelta(days=1)).isoformat()
    st.tage[gestern]={"el":10,"th":35,"plan_vortag":st.tage[dtu.now().date().isoformat()].get("plan") or {"art":"wp","x":0,"y":5,"e":0,"netto":-1,"q":30,"h":25,"s":6,"cop":3.5,"rest_ct":10,"pv":10,"nur_wp":-1,"nur_miner":-2},
        "s_kwh":6,"mi_pv":1,"wp_pv_el":5,"wp_pv_th":17,"einsp":0.2,"a_sum":24,"a_h":24,"pv_kwh":10}
    r=st.rueckblick(); print("rueck", r["tage"][-1], r["summe"]); assert r["summe"]["7"]["tage"]>=1
    b=st.bericht(gestern[:7]); print("bericht", {k:b[k] for k in b if k!="tage_liste"})
    # Simulation aus eigenen Tagen
    for i in range(2,20):
        d=(dtu.now().date()-_d.timedelta(days=i)).isoformat(); st.tage[d]={"el":10,"th":30,"a_sum":24*(i%8-2),"a_h":24,"pv_kwh":4+i}
    s=await st.simulation({"pv_faktor":1.5}); print("sim", s); assert s["tage"]>=14 and s["diff"]>0
    s2=await st.simulation({"miner_anzahl":2}); print("sim2", s2["diff"])
    s3=await st.simulation({"wp_cop_a2":4.5,"wp_cop_a7":5.3,"invest":12000}); print("sim3", s3["diff"], s3["amortisation"])
    a=st.anzeige(); assert "berater" in a and "rueckblick" in a
    import json; json.dump(a,open("@@TMP@@/strat3.json","w"),default=str)
asyncio.run(main()); print("v41 ok")
