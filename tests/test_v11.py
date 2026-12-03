import sys, types, asyncio, time
src=open('test_ctrl.py').read()
# Setup aus test_ctrl übernehmen (bis vor main)
exec(src.split("print(\"=== Entscheidung ===\")")[0])
exec("class St:\n    def __init__(s,v,a=None): s.state=str(v); s.attributes=a or {}\n" + src.split("# === Ablauf ===")[1].split("class Services")[0].split("class States")[0])
exec("class States" + src.split("class States")[1].split("ctrl=C.Controller")[0])
E=importlib.import_module("s21c.ertrag"); L=importlib.import_module("s21c.lernen")
print("=== Verteilung auf Miner (min 1000, max 3000) ===")
for tot,n in [(800,2),(1500,2),(3000,2),(3500,2),(5000,2),(6000,2),(9000,3),(2500,3),(12000,4)]:
    print(f"{tot:6d} W auf {n}: {C.plan(tot,n,1000,3000)}")
print("\n=== Ertrag ===")
netz={"eur":85000.0,"diff":1.5e14,"reward":3.2}
hs=E.hashrate_hs(200,"TH/s")
for pv,mw in [(2500,3000),(-500,3000),(-4000,3000),(None,3000)]:
    r=E.berechne(hs,mw,pv,netz,0.26,2)
    print(f"PV {str(pv):>6} W, Miner {mw} W -> Ertrag {r['ertrag']:.3f} €/h, Netzanteil {r['netzanteil_w']} W, Gewinn {r['gewinn']:.3f} €/h, {r['sats_h']} sats/h")
print("ohne Netzdaten:", E.berechne(hs,3000,0,None,0.26,2)["ertrag"], "| GH/s:", E.hashrate_hs(200000,"GH/s")==hs)
print("\n=== Lernen ===")
a=L.Abkuehlung()
t=0
for aussen, rate in [(2,1.0),(2,1.2),(2,1.1),(12,0.4),(12,0.5)]:
    p=60.0
    a.messen(t,p,aussen,False)
    for k in range(1,5): a.messen(t+k*900,p-rate*k/4,aussen,False)
    t+=3600*2
    a.messen(t-1,None,None,True)  # Zufuhr -> Fenster neu
print("Kurve:", a.daten())
for x in (2,7,12,-10,None): print(f"außen {x}: rate {a.rate(x)}  reicht {a.reicht_h(55,35,x)}")
a.messen(0,50,5,False); a.messen(3600,52,5,False); print("Erwärmung ignoriert:", a.daten().get("5"))
b=L.Abkuehlung({"0":[1.1,3],"bad":["x",1],"5":[99,2]}); print("Laden gefiltert:", b.daten())

print("\n=== Zwei Miner: Start / Leistung / Stopp ===")
H=Hass()
ents={"wasser1":"sensor.w1","wasser2":"sensor.w2","kuehlpumpe":"switch.kp","pumpe2":"switch.p2","miner_switch":"switch.m1","power_limit":"number.pl1","leistung":"sensor.l1","m2_switch":"switch.m2","m2_power_limit":"number.pl2","m2_wasser":"sensor.w3","puffer_oben":"sensor.po","puffer_unten":"sensor.pu","pv":"sensor.pv","steuerung":"select.st","modus":"select.mo","betriebsart":"select.ba"}
cfg={"miner_anzahl":2,"miner_abstand_s":0.5,"pumpe2_mit":1,"pumpe2_aus":1,"pumpen_gleichzeitig":1,"pumpen_abstand_s":0,"pumpen_vorlauf_s":0.5,"pumpen_nachlauf_s":0.5,"regel_intervall_min":10,"ww_max":65,"vorheiz_aktiv":0,"push_haehne":0,"strompreis":0.26,"pool_gebuehr":2,"puffer_min_nutz":35,"kamin_aktiv":0,"oel_aktiv":0}
for k,v in {"sensor.w1":45,"sensor.w2":50,"sensor.w3":48,"switch.kp":"off","switch.p2":"off","switch.m1":"off","switch.m2":"off","sensor.l1":5,"sensor.po":44,"sensor.pu":40,"sensor.pv":5200,"select.st":"Automatik","select.mo":"Nur PV-Überschuss","select.ba":"Puffer","number.pl1":1000,"number.pl2":1000}.items(): H.states[k]=St(v)
ctrl=C.Controller(H, lambda: ents, lambda: cfg, None)
async def main():
    T0[0]=time.monotonic(); await ctrl.auto(); await ctrl._task
    for l in log: print(l)
    print("Status:", ctrl.status, "| gesamt", ctrl.total_power(), "W")
    print("-- weniger PV: 1800 W gesamt -> Miner 2 aus")
    log.clear(); T0[0]=time.monotonic(); await ctrl.set_power(1800)
    for l in log: print(l)
    print("-- Miner 2 Wasser 69 °C -> Notaus")
    log.clear(); H.states["sensor.w3"]=St(69); await ctrl.safety()
    for l in log: print(l)
    print("Phase:", ctrl.phase, ctrl.status)
    H.states["sensor.w3"]=St(40); H.states["switch.kp"]=St("on")
    print("\n-- Ertrag über Regler (200 TH/s, 3000 W, PV -400)")
    H.states["sensor.hr"]=types.SimpleNamespace(state="200",attributes={"unit_of_measurement":"TH/s"}); ents["hashrate"]="sensor.hr"
    H.states["switch.m1"]=St("on"); H.states["sensor.l1"]=St(3000); H.states["sensor.pv"]=St(-400)
    ctrl.netzwerk.daten=netz; ctrl.calc_ertrag(); print({k:ctrl.ertrag[k] for k in ("ertrag","gewinn","netzanteil_w","stromkosten_h")})
    print("Attribute miner:", ctrl.attributes()["miner"])
asyncio.run(main())
