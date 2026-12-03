import sys, types, asyncio, time
src=open('test_ctrl.py').read()
exec(src.split("print(\"=== Entscheidung ===\")")[0])
exec("class St:\n    def __init__(s,v,a=None): s.state=str(v); s.attributes=a or {}\n" + src.split("# === Ablauf ===")[1].split("class Services")[0].split("class States")[0])
exec("class States" + src.split("class States")[1].split("ctrl=C.Controller")[0])
class St:
    def __init__(s,v,a=None): s.state=str(v); s.attributes=a or {}
H=Hass()
ents={"wasser1":"sensor.w1","wasser2":"sensor.w2","kuehlpumpe":"switch.mp","pumpe2":"switch.wt","pumpe_kuehler":"switch.nk","miner_switch":"switch.m1","power_limit":"number.pl1","leistung":"sensor.l1","puffer_oben":"sensor.po","puffer_unten":"sensor.pu","pv":"sensor.pv","steuerung":"select.st","modus":"select.mo","betriebsart":"select.ba","avg_temp":"sensor.bt"}
cfg={"miner_anzahl":1,"pumpe2_mit":1,"pumpe2_aus":1,"pumpen_gleichzeitig":1,"pumpen_abstand_s":0,"pumpen_vorlauf_s":0.3,"pumpen_nachlauf_s":0.3,"regel_intervall_min":10,"ww_max":65,"vorheiz_aktiv":0,"push_haehne":0,"kuehlung":"luft","luft_max_temp":85,"ueb_pause_min":5,"ueb_intervall_min":1,"ueb_mittel_min":3,"ueb_stufe_hyst_w":300,"ueb_vergleich":1,"einspeiseverguetung":0.08}
for k,v in {"sensor.bt":70,"switch.mp":"off","switch.wt":"off","switch.nk":"off","switch.m1":"off","sensor.l1":5,"sensor.po":44,"sensor.pu":40,"sensor.pv":3000,"select.st":"Hand","select.mo":"Nur PV-Überschuss","select.ba":"Puffer","number.pl1":1000,"select.s21_heizung_anwendung":"Überschuss-Mining"}.items(): H.states[k]=St(v)
ctrl=C.Controller(H, lambda: ents, lambda: cfg, None)
import importlib; CM=sys.modules[C.__name__]
_real=asyncio.sleep
CM.asyncio=types.SimpleNamespace(**{k:getattr(asyncio,k) for k in dir(asyncio) if not k.startswith('_')}); CM.asyncio.sleep=lambda s: _real(min(s,0.05))
pumps=lambda: {k:H.states[e].state for k,e in (("Miner-Pumpe","switch.mp"),("Wärmetauscher","switch.wt"),("Notkühler","switch.nk"))}

async def main():
    print("ueberschuss:",ctrl.ueberschuss(),"luft:",ctrl.luft(),"kuehler:",ctrl.kuehler(),"pumps:",ctrl.pumps(),"main:",repr(ctrl.main_pump()))
    await ctrl.sequence_start(2000); print("Start luft:",pumps(),"Phase:",ctrl.phase)
    H.states["switch.m1"]=St("on"); H.states["sensor.l1"]=St(2000)
    await ctrl.safety(); print("Safety ohne Wasser:",ctrl.phase, ctrl.notaus)
    H.states["sensor.bt"]=St(88); await ctrl.safety(); print("Board 88 °C:",ctrl.phase,"|",ctrl.notaus)
    H.states["sensor.bt"]=St(70); ctrl.notaus=None; ctrl.phase="laeuft"
    await ctrl.sequence_stop(); print("Stop luft:",pumps(),"Phase:",ctrl.phase)
    # Pause nach Stopp
    H.states["switch.m1"]=St("off"); H.states["sensor.l1"]=St(5); H.states["select.st"]=St("Automatik")
    ctrl.rent={"mining_ct":9.0}
    await ctrl.auto(); print("Auto direkt nach Stopp:",ctrl.status)
    ctrl._gestoppt_at=-1e9; await ctrl.auto(); await asyncio.sleep(0.3); print("Auto nach Pause:",ctrl.status,"| Phase:",ctrl.phase)
    ctrl.rent={"mining_ct":6.0}; H.states["switch.m1"]=St("off"); H.states["sensor.l1"]=St(5); ctrl.phase="aus"
    await ctrl.auto(); print("Einspeisen lohnt:",ctrl.status)
    print("Hydro: ", end=""); cfg["kuehlung"]="hydro"; print("pumps:",ctrl.pumps(),"main:",ctrl.main_pump())
asyncio.run(main())
