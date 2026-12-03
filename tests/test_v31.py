import sys, types, asyncio, time
src=open('test_pumpen.py').read()
exec(src.split("async def main")[0])
# Tarif: fest, obwohl Preis-Sensor zugeordnet
ents["strompreis_dyn"]="sensor.epex"; H.states["sensor.epex"]=St("0.3",{"unit_of_measurement":"ct/kWh"})
cfg.update(oelpreis=1.0, oel_kwh_liter=10, kesselwirkungsgrad=85, tarif_art="", dyn_steuern=0, strompreis=0.30, einspeiseverguetung=0.08, wasseranteil=90, grundlast_w=400)
assert not ctrl.dyn_tarif() and abs(ctrl.aktueller_preis()-0.30)<1e-9
cfg["tarif_art"]="dynamisch"; assert ctrl.dyn_tarif()
cfg["tarif_art"]="fest"
# Rentabilität mit Solar
ctrl.netzwerk.daten={"eur":80000,"diff":1.2e14,"reward":3.125}
ctrl.calc_rentabel(); r=ctrl.rent
print({k:v for k,v in r.items() if k!="tage"})
for t in r.get("tage",[]): print(t)
assert r["jetzt_ct"]==30.0 and "pv_anteil" in r and "tage" in r
# Prognose morgen mit fester Außentemp + PV
ctrl._wetter_h=[]
import datetime as _d
ctrl.aussen=lambda: 2.0
ctrl.prog=lambda art, roh=False: {"rest":3.0,"morgen":25.0}.get(art)
ctrl.wetter.daten={"daily":{"time":[(C.dt_util.now().date()+_d.timedelta(days=i)).isoformat() for i in range(2)],"temperature_2m_min":[-2,0],"temperature_2m_max":[4,6],"sunrise":["2026-12-01T08:10","2026-12-02T08:11"],"sunset":["2026-12-01T16:20","2026-12-02T16:20"]}}
ctrl.calc_rentabel()
for t in ctrl.rent["tage"]: print(t)
m=[t for t in ctrl.rent["tage"] if t["tag"]=="morgen"][0]
assert m["aussen"]==3.0 and m["pv_miner_kwh"]>0 and m["netz_kwh"]>=0
print("OK v31")
