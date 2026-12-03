import sys, types, asyncio, time, importlib
src=open('test_ctrl.py').read()
exec(src.split("print(\"=== Entscheidung ===\")")[0])
exec("class St:\n    def __init__(s,v,a=None): s.state=str(v); s.attributes=a or {}\n" + src.split("# === Ablauf ===")[1].split("class Services")[0].split("class States")[0])
exec("class States" + src.split("class States")[1].split("ctrl=C.Controller")[0])
class St:
    def __init__(s,v,a=None): s.state=str(v); s.attributes=a or {}
H=Hass()
ents={"puffer_oben":"sensor.po","puffer_unten":"sensor.pu","hk_vorlauf":"sensor.vl","hk_ruecklauf":"sensor.rl","zirkpumpe":"switch.hk","p14a_signal":"binary_sensor.p14a","steuerung":"select.st"}
cfg={"hat_puffer":0,"p14a_aktiv":1,"p14a_limit_w":4200}
for k,v in {"sensor.po":44,"sensor.pu":40,"sensor.vl":45,"sensor.rl":33,"switch.hk":"off","binary_sensor.p14a":"on","select.st":"Automatik"}.items(): H.states[k]=St(v)
ctrl=C.Controller(H, lambda: ents, lambda: cfg, None)
assert ctrl.f("puffer_unten")==33 and ctrl.f("puffer_oben")==45, (ctrl.f("puffer_unten"))
assert ctrl.hk_pumpe() is False
assert ctrl.p14a_gedimmt() is True
cfg["p14a_invert"]=1; assert ctrl.p14a_gedimmt() is False
cfg["hat_puffer"]=1; assert ctrl.f("puffer_unten")==40
del ents["hk_ruecklauf"]; ents["oel_ruecklauf"]="sensor.rl"; cfg["hat_puffer"]=0; assert ctrl.f("puffer_unten")==33
print("v24b ok")
