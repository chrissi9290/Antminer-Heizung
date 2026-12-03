import sys, types, asyncio, time, importlib
src=open('test_ctrl.py').read()
exec(src.split("print(\"=== Entscheidung ===\")")[0])
exec("class St:\n    def __init__(s,v,a=None): s.state=str(v); s.attributes=a or {}\n" + src.split("# === Ablauf ===")[1].split("class Services")[0].split("class States")[0])
exec("class States" + src.split("class States")[1].split("ctrl=C.Controller")[0])
class St:
    def __init__(s,v,a=None): s.state=str(v); s.attributes=a or {}
H=Hass()
ents={"wasser1":"sensor.w1","wasser2":"sensor.w2","kuehlpumpe":"switch.mp","pumpe2":"switch.wt","pumpe_kuehler":"switch.nk","miner_switch":"switch.m1","power_limit":"number.pl1","leistung":"sensor.l1","puffer_oben":"sensor.po","puffer_unten":"sensor.pu","pv":"sensor.pv","steuerung":"select.st","modus":"select.mo","betriebsart":"select.ba","avg_temp":"sensor.bt"}
cfg={"miner_anzahl":1,"pumpe2_mit":1,"pumpe2_aus":1,"pumpen_gleichzeitig":1,"pumpen_abstand_s":0,"pumpen_vorlauf_s":0.3,"pumpen_nachlauf_s":0.3,"regel_intervall_min":10,"ww_max":65,"vorheiz_aktiv":0,"push_haehne":0,"kuehlung":"luft","speicher_prio":1,"speicher_kwh":10,"grundlast_w":400,"ueb_akku_prognose":1,"ueb_wolken":1,"einspeise_limit_w":0,"ueb_probe_w":500,"leise_aktiv":1,"leise_von":0,"leise_bis":24,"leise_w":1500,"rang_effizienz":1,"min_watt":1000,"luft_max_temp":85,"ueb_pause_min":5,"ueb_intervall_min":1,"ueb_mittel_min":3,"ueb_stufe_hyst_w":300,"ueb_vergleich":1,"einspeiseverguetung":0.08}
for k,v in {"sensor.bt":70,"switch.mp":"off","switch.wt":"off","switch.nk":"off","switch.m1":"off","sensor.l1":5,"sensor.po":44,"sensor.pu":40,"sensor.pv":3000,"select.st":"Hand","select.mo":"Nur PV-Überschuss","select.ba":"Puffer","number.pl1":1000,"select.s21_heizung_anwendung":"Überschuss-Mining"}.items(): H.states[k]=St(v)
ctrl=C.Controller(H, lambda: ents, lambda: cfg, None)
import importlib; CM=sys.modules[C.__name__]
_real=asyncio.sleep
CM.asyncio=types.SimpleNamespace(**{k:getattr(asyncio,k) for k in dir(asyncio) if not k.startswith('_')}); CM.asyncio.sleep=lambda s: _real(min(s,0.05))
pumps=lambda: {k:H.states[e].state for k,e in (("Miner-Pumpe","switch.mp"),("Wärmetauscher","switch.wt"),("Notkühler","switch.nk"))}


P=importlib.import_module(C.__name__.rsplit(".",1)[0]+".pool")
async def main():
    print("leise:",ctrl.leise(),"profil_max:",ctrl.profil_max(),"plan(3000):",ctrl.plan(3000))
    # Wolken: Verlauf mit starken Schwankungen
    import time as T
    now=T.monotonic(); ctrl._pv_hist=[(now-600+i*30,(3000 if i%2 else 1000)) for i in range(20)]
    H.states["sensor.pv"]=St(1500)
    print("pv_mittel wolken:",round(ctrl._pv_mittel()),"wolken:",ctrl.wolken)
    ctrl._pv_hist=[(now-600+i*30,2500) for i in range(20)]; print("pv_mittel ruhig:",round(ctrl._pv_mittel()),"wolken:",ctrl.wolken)
    cfg["einspeise_limit_w"]=1500; H.states["sensor.pv"]=St(1480); print("abregel:",round(ctrl._pv_mittel()),ctrl.abregel); cfg["einspeise_limit_w"]=0
    # Akku später
    ents["speicher_soc"]="sensor.soc"; ents["pv_prognose_rest"]="sensor.prog"; H.states["sensor.soc"]=St(40); H.states["sensor.prog"]=St(25)
    print("akku_spaeter (40 %, 25 kWh):",ctrl.akku_spaeter()); H.states["sensor.prog"]=St(6); print("akku_spaeter (6 kWh):",ctrl.akku_spaeter())
    # Pool-Antwort
    print("pool:",P.auswerten({"btc":{"daily_rewards":[{"date":1764460800,"total_reward":"0.00012345"},{"date":"x"}]}}))
    # Labor-Log
    ctrl.labor.tag={"datum":"2026-11-30","sats":1234.4,"eur":1.01,"strom":12.3}; print("log:",ctrl.labor.tage_log()[-1])
    ctrl.labor.monate={"2025-12":{"sats":100,"stunden":5},"2025-11":{"sats":50}}; print("jahr 2025:",ctrl.jahr_summe(2025))
    print("attrs ok:", all(k in ctrl.attributes() for k in ("leise","wolken","abregel","akku_spaeter","rangfolge","pool")))
asyncio.run(main())
