import sys, types, asyncio, time
src=open('test_ctrl.py').read()
exec(src.split("print(\"=== Entscheidung ===\")")[0])
exec("class St:\n    def __init__(s,v,a=None): s.state=str(v); s.attributes=a or {}\n" + src.split("# === Ablauf ===")[1].split("class Services")[0].split("class States")[0])
exec("class States" + src.split("class States")[1].split("ctrl=C.Controller")[0])
ET=importlib.import_module("s21c.effizienztest")
print("=== decide: neue Regeln ===")
for name,kw in [
 ("Speicher unter Min -> warten",dict(pv=2500,modus="Nur PV-Überschuss",speicher_aktiv=True,speicher_ok=False,soc=62)),
 ("Speicher ok, lädt 1500 W, umleiten",dict(pv=800,modus="Nur PV-Überschuss",speicher_aktiv=True,speicher_ok=True,akku_w=1500,speicher_umleiten=True)),
 ("Speicher ok, entlädt 1200 W (Miner 2000)",dict(pv=0,miner_w=2000,modus="Nur PV-Überschuss",speicher_aktiv=True,speicher_ok=True,akku_w=-1200)),
 ("Netzgrenze 2000, Nur Wärme, Bezug 1500 bei 2500 Miner",dict(pv=-1500,miner_w=2500,modus="Nur Wärme",netz_max=2000)),
 ("Netzgrenze 500, Haus zieht 3000 ohne Miner",dict(pv=-3000,miner_w=0,modus="Nur Wärme",netz_max=500)),
 ("Kamin an + Stopp-Option",dict(pv=3000,kamin_stop=True,kamin_an=True)),
 ("Kamin an, Kühlerbetrieb",dict(pv=3000,kamin_stop=True,kamin_an=True,kuehler=True,prev_hb=False,unten=60)),
 ("Wärmevorrang mit Sweet Spot 2200",dict(pv=300,oben=40,effizienz=True,sweet_w=2200)),
 ("Nur Wärme mit Sweet Spot 2200",dict(pv=300,modus="Nur Wärme",effizienz=True,sweet_w=2200)),
 ("PV 2800 > Sweet Spot -> PV gewinnt",dict(pv=2800,modus="Nur Wärme",effizienz=True,sweet_w=2200)),
]:
    print(f"{name:52s} -> {D(**kw)}")
print("\n=== Stufenplan ===")
print(ET.stufen(1000,3000,250,2))
print(ET.auswerten([{"ziel":w,"w":w*1.02,"ths":w/(15+((w-2200)/1000)**2*3),"temp":50} for w in (1000,1500,2000,2200,2500,3000)]))
print("\n=== Effizienztest (Kurzfassung) ===")
ET.SAMPLE_S=0.05; ET.MIN_MINUTEN=0
H=Hass()
ents={"wasser1":"sensor.w1","wasser2":"sensor.w2","kuehlpumpe":"switch.kp","miner_switch":"switch.m1","power_limit":"number.pl","leistung":"sensor.l","hashrate":"sensor.hr","puffer_oben":"sensor.po","puffer_unten":"sensor.pu","pv":"sensor.pv","steuerung":"select.st","modus":"select.mo","betriebsart":"select.ba","avg_temp":"sensor.t"}
cfg={"pumpe2_mit":0,"pumpen_gleichzeitig":1,"pumpen_vorlauf_s":0.05,"pumpen_nachlauf_s":0.05,"regel_intervall_min":10,"test_min_w":1000,"test_max_w":2000,"test_schritt_w":500,"test_minuten":0.02,"test_durchgaenge":2,"puffer_min_nutz":35,"strompreis":0.26,"miner_anzahl":1,"ww_max":65}
for k,v in {"sensor.w1":45,"sensor.w2":50,"switch.kp":"off","switch.m1":"off","sensor.l":5,"sensor.po":44,"sensor.pu":40,"sensor.pv":0,"select.st":"Hand","select.mo":"Nur Wärme","select.ba":"Kühler","number.pl":1000,"sensor.t":55}.items(): H.states[k]=St(v)
H.states["sensor.hr"]=types.SimpleNamespace(state="0",attributes={"unit_of_measurement":"TH/s"})
class NS: pass
ctrl=C.Controller(H, lambda: ents, lambda: cfg, None)
ctrl.save=lambda:None
async def feeder():
    while True:
        pl=float(H.states["number.pl"].state); on=H.states["switch.m1"].state=="on"
        H.states["sensor.l"]=St(pl*1.03 if on else 5)
        ths=pl/(15+((pl-1600)/1000)**2*4) if on else 0
        H.states["sensor.hr"]=types.SimpleNamespace(state=str(ths),attributes={"unit_of_measurement":"TH/s"})
        await asyncio.sleep(0.01)
async def main():
    f=asyncio.create_task(feeder())
    ctrl.Ehelper=None
    r=await ctrl.test_start(); print("Start:",r)
    while ctrl.test_laeuft(): await asyncio.sleep(0.05)
    await asyncio.sleep(0.2)
    e=ctrl.test_ergebnis; print("Grund:",e["grund"],"| Sweet:",e.get("sweet_w"),e.get("sweet_jth"))
    for p in e["punkte"]: print("  ",p)
    print("Status:",ctrl.status)
    print("Test-Start ohne Lizenz (muss gehen):",await ctrl.test_start() or "ok")
    cfg["miner_anzahl"]=2; ents["m2_switch"]="switch.m2"; print("2 Miner ohne Lizenz ->",len(ctrl.miners()))
    print("\n=== Netzbezug-Grenze sofort ===")
    cfg.update(netz_max_w=1000,miner_anzahl=1); H.states["switch.m1"]=St("on"); ctrl.phase="laeuft"; H.states["number.pl"]=St(3000); await asyncio.sleep(0.05)
    H.states["sensor.pv"]=St(-2200); log.clear()
    ctrl._netz_over_since=time.monotonic()-30; await ctrl.netz_guard(); print(log, ctrl.status)
    print("\n=== Kamin-Erkennung (Resol Pumpe 45 %) ===")
    ents["kamin_pumpe"]="sensor.kp"; H.states["sensor.kp"]=St(45); print(ctrl.kamin_an()); H.states["sensor.kp"]=St(0); print(ctrl.kamin_an())
    f.cancel()
asyncio.run(main())
