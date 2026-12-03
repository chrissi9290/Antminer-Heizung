import sys, types, asyncio, time
src=open('test_ctrl.py').read()
exec(src.split("print(\"=== Entscheidung ===\")")[0])
exec("class St:\n    def __init__(s,v,a=None): s.state=str(v); s.attributes=a or {}\n" + src.split("# === Ablauf ===")[1].split("class Services")[0].split("class States")[0])
exec("class States" + src.split("class States")[1].split("ctrl=C.Controller")[0])
class St:
    def __init__(s,v,a=None): s.state=str(v); s.attributes=a or {}
H=Hass()
ents={"wasser1":"sensor.w1","wasser2":"sensor.w2","kuehlpumpe":"switch.mp","pumpe2":"switch.wt","pumpe_kuehler":"switch.nk","miner_switch":"switch.m1","power_limit":"number.pl1","leistung":"sensor.l1","puffer_oben":"sensor.po","puffer_unten":"sensor.pu","pv":"sensor.pv","steuerung":"select.st","modus":"select.mo","betriebsart":"select.ba"}
cfg={"miner_anzahl":1,"pumpe2_mit":1,"pumpe2_aus":1,"pumpen_gleichzeitig":1,"pumpen_abstand_s":0,"pumpen_vorlauf_s":0.3,"pumpen_nachlauf_s":0.3,"regel_intervall_min":10,"ww_max":65,"vorheiz_aktiv":0,"push_haehne":0}
for k,v in {"sensor.w1":45,"sensor.w2":50,"switch.mp":"off","switch.wt":"off","switch.nk":"off","switch.m1":"off","sensor.l1":5,"sensor.po":44,"sensor.pu":40,"sensor.pv":3000,"select.st":"Hand","select.mo":"Nur PV-Überschuss","select.ba":"Puffer","number.pl1":1000}.items(): H.states[k]=St(v)
ctrl=C.Controller(H, lambda: ents, lambda: cfg, None)
import importlib; CM=sys.modules[C.__name__]
_real=asyncio.sleep
CM.asyncio=types.SimpleNamespace(**{k:getattr(asyncio,k) for k in dir(asyncio) if not k.startswith('_')}); CM.asyncio.sleep=lambda s: _real(min(s,0.05))
pumps=lambda: {k:H.states[e].state for k,e in (("Miner-Pumpe","switch.mp"),("Wärmetauscher","switch.wt"),("Notkühler","switch.nk"))}
async def main():
    print("== Start im Pufferbetrieb"); await ctrl.sequence_start(2000); print(pumps(), "| Phase:", ctrl.phase, "| Hauptpumpe:", ctrl.main_pump())
    print("== Umschalten auf Kühler (läuft)"); H.states["select.ba"]=St("Kühler"); await ctrl.mode_changed(); print(pumps(), "| Hauptpumpe:", ctrl.main_pump())
    print("== Sicherheit im Kühlerbetrieb: Notkühler-Pumpe fällt aus"); H.states["switch.m1"]=St("on"); H.states["sensor.l1"]=St(2000); H.states["switch.nk"]=St("unavailable"); await ctrl.safety(); print("Phase:",ctrl.phase,"| Grund:",ctrl.notaus)
    print("== Notaus schaltet Pumpe der Betriebsart an:", pumps())
    ctrl.phase="laeuft"; ctrl.notaus=None; H.states["switch.nk"]=St("on")
    print("== Zurück auf Puffer"); H.states["select.ba"]=St("Puffer"); await ctrl.mode_changed(); print(pumps())
    print("== Stopp mit Nachlauf"); H.states["switch.m1"]=St("off"); H.states["sensor.l1"]=St(5); await ctrl.sequence_stop(); print(pumps(), "| Phase:", ctrl.phase)
    print("== Ohne Notkühler-Pumpe (alte Anlage): Kühler nutzt Miner-Pumpe"); ents["pumpe_kuehler"]=""; H.states["select.ba"]=St("Kühler"); print("pumps:",ctrl.pumps(),"main:",ctrl.main_pump(),"other:",ctrl.other_pumps())
asyncio.run(main())
