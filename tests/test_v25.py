import sys, types, asyncio, time, importlib
src=open('test_ctrl.py').read()
exec(src.split("print(\"=== Entscheidung ===\")")[0])
exec("class St:\n    def __init__(s,v,a=None): s.state=str(v); s.attributes=a or {}\n" + src.split("# === Ablauf ===")[1].split("class Services")[0].split("class States")[0])
exec("class States" + src.split("class States")[1].split("ctrl=C.Controller")[0])
class St:
    def __init__(s,v,a=None): s.state=str(v); s.attributes=a or {}
H=Hass()
ents={"speicher_soc":"sensor.s1","speicher_leistung":"sensor.w1","speicher2_soc":"sensor.s2","speicher2_leistung":"sensor.w2"}
cfg={"speicher_kwh":10,"speicher2_kwh":5,"speicher3_kwh":10}
for k,v,a in [("sensor.s1",80,{}),("sensor.s2",20,{}),("sensor.w1",1000,{"unit_of_measurement":"W"}),("sensor.w2",0.5,{"unit_of_measurement":"kW"})]: H.states[k]=St(v,a)
ctrl=C.Controller(H, lambda: ents, lambda: cfg, None)
assert abs(ctrl.soc()-60)<1e-9, ctrl.soc()
assert ctrl.akku_w()==1500, ctrl.akku_w()
assert ctrl.speicher_kwh()==15
cfg["speicher_vorzeichen"]=1; assert ctrl.akku_w()==-500, ctrl.akku_w()
cfg["speicher2_vorzeichen"]=1; assert ctrl.akku_w()==-1500
ents.clear(); assert ctrl.soc() is None and ctrl.akku_w() is None
print("v25 ok")
