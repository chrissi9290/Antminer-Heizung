import asyncio, time, sys
src=open('test_v30.py').read()
exec(src.split("\nasync def main")[0])
S=sys.modules[type(ctrl).__module__.rsplit(".",1)[0]+".strategie"]
o=S.optimieren(4,30,0.9,4,8,10,8,30,20); print("4kWh",o); assert o["x"]<0.1 and o["y"]>3.9
o=S.optimieren(10,12,0.9,4,8,10,8,30,20); print("10kWh",o); assert o["x"]>8 and o["e"]<0.3
o=S.optimieren(10,12,0.9,4,8,10,8,30,20,"wp"); print("nurwp",o); assert o["x"]==0 and o["e"]>6
assert abs(S.cop_datenblatt(2,35,3.8,4.6)-3.8)<1e-6 and S.cop_datenblatt(7,45,3.8,4.6)<4.6
st=ctrl.strat
cfg.update(wp_puffer=1, kessel="oel", oel_aktiv=1, strat_aktiv=1, strat_modus="auto", wp_steuerung="sg", wp_el_min_kw=0.6, wp_el_max_kw=2.5, wp_nenn_kw=8, wp_cop_a2=3.8, wp_cop_a7=4.6, wp_vl_puffer=45, wp_grenze_aussen=-20, wp_puffer_max=55, wp_anlauf_min=10, puffer_liter=1000, grundlast_w=400, einspeiseverguetung=0.08, wasseranteil=90, oelpreis=1.0, wp_strompreis=0.28)
ctrl.rent={"mining_ct":8.0}
# Stubs für Prognose/Wetter
ctrl.prog=lambda art,roh=False: {"heute":6.0,"rest":4.0,"morgen":25.0}.get(art)
ctrl._tag_aussen=lambda d: 3.0
ctrl._tag_sonne_h=lambda d: 8.0
ctrl._tag_waerme_kwh=lambda a: (40.0,"gelernt")
import datetime as _d
from homeassistant.util import dt as _dtu
_h=_dtu.now().date()
ctrl.woche=lambda art=None: {"tage":[{"datum":(_h+_d.timedelta(days=i)).isoformat(),"tmin":[-2,1,4][i],"tmax":[4,7,9][i],"pv_kwh":[6,25,11][i],"code":[3,0,2][i]} for i in range(3)]}
ctrl.puffer_platz_kwh=lambda: 10.0
ctrl.aussen=lambda: 3.0
ctrl._tag_preis_ct=lambda d:(30.0,"Festpreis")
st.planen()
for t in st.plan: print(t["datum"], t.get("fehlt"), (t.get("opt") or {}).get("art"), {k:(t.get("opt") or {}).get(k) for k in ("s","h","x","y","e","cop","rest_quelle","netto_eur")})
print("empf", st.empf_kwh, len(st.kurve))
assert st.plan[0]["opt"]["art"] in ("wp",) and st.empf_kwh
a=st.anzeige(); assert a["plan"] and a["cop_kurve"]
# Live
H.states["sensor.pv"]=St("1500") if "sensor.pv" in H.states else None
async def main():
    await st.tick(); print("live", st.live(), st.reserve_w())
    st.bins["5"]={"n":100,"cop":420,"vl":4500}; print(st.cop(4.0))
asyncio.run(main())
import json
st.bins={"0":{"n":400,"cop":1240,"vl":18000},"5":{"n":300,"cop":1110,"vl":13500}}
st.tage={"2026-11-%02d"%d:{"el":12.0,"th":40.0} for d in range(1,30)}
st._plan_at=-1e9
json.dump(st.anzeige(),open("@@TMP@@/strat.json","w"),default=str)
print("v39 ok")
