import sys, types, asyncio, time
src=open('test_ctrl.py').read()
exec(src.split("print(\"=== Entscheidung ===\")")[0])
exec("class St:\n    def __init__(s,v,a=None): s.state=str(v); s.attributes=a or {}\n" + src.split("# === Ablauf ===")[1].split("class Services")[0].split("class States")[0])
exec("class States" + src.split("class States")[1].split("ctrl=C.Controller")[0])
LB=importlib.import_module("s21c.labor")
print("=== Profile (min 1000, max 3000, Sweet 2000) ===")
for p in ["Eco","Normal","Turbo"]: print(p, LB.profil_watt(p,1000,3000,0,2000))
print("Eco ohne Sweet:",LB.profil_watt("Eco",1000,3000,0,0),"| Eco fest 1500:",LB.profil_watt("Eco",1000,3000,1500,2000))
for args in [(40,45,2000,False,12),(50,45,2000,False,12),(40,45,500,False,12),(40,45,3000,True,12),(40,45,3000,False,23)]:
    print("Auto",args,"->",LB.auto_profil(*args))
print("Board:",LB.board_pruefen([47.2,48.1,35.0]),LB.board_pruefen([47,48,47.5]),LB.board_pruefen([None,48,0]))
class St:
    def __init__(s,v,a=None): s.state=str(v); s.attributes=a or {}
H=Hass(); sent=[]
class N:
    def _send(s,kind,title,msg,actions,force=False): sent.append((title,msg)); return True
H.states.update({k:St(v) for k,v in {"sensor.w1":45,"sensor.w2":50,"switch.kp":"on","switch.m1":"on","sensor.l1":2500,"sensor.po":40,"sensor.pu":40,"sensor.pv":2600,"select.st":"Hand","select.mo":"PV + Wärmevorrang","select.ba":"Puffer","number.pl1":2500,"select.pr":"Turbo","number.s21_heizung_max_watt":3000,"number.s21_heizung_min_watt":1000,"number.s21_heizung_hand_watt":2200}.items()})
H.states["sensor.hr"]=St(0,{"unit_of_measurement":"TH/s"})
for n,v in ((1,47),(2,48),(3,30)): H.states[f"sensor.b{n}"]=St(v)
ents={"wasser1":"sensor.w1","wasser2":"sensor.w2","kuehlpumpe":"switch.kp","miner_switch":"switch.m1","power_limit":"number.pl1","leistung":"sensor.l1","hashrate":"sensor.hr","puffer_oben":"sensor.po","puffer_unten":"sensor.pu","pv":"sensor.pv","steuerung":"select.st","modus":"select.mo","betriebsart":"select.ba","profil":"select.pr","board1_hash":"sensor.b1","board2_hash":"sensor.b2","board3_hash":"sensor.b3"}
cfg={"miner_anzahl":1,"wache_aktiv":1,"wache_min":3,"wache_neustart":1,"miner_ips":"192.168.1.50","push_board":1,"push_erfolge":1,"wasseranteil":90,"oel_aktiv":0,"sweet_spot_w":2000,"eco_w":0,"pumpe2_mit":0,"regel_intervall_min":10,"ww_max":65,"vorheiz_aktiv":0,"push_haehne":0,"strompreis":0.26,"pool_gebuehr":2,"puffer_min_nutz":35}
ctrl=C.Controller(H, lambda: ents, lambda: cfg, N()); ctrl.phase="laeuft"
print("\n=== Profil im Regler ===")
for p in ["Eco","Normal","Turbo"]:
    H.states["select.pr"]=St(p); print(p,"max",ctrl.profil_max(),"vorrang",ctrl.profil_vorrang(),"hand",ctrl.hand_watt())
async def main():
    print("\n=== Wächter: Strom ohne Hashrate ===")
    _real=asyncio.sleep; LB.asyncio=types.SimpleNamespace(sleep=lambda s: _real(0))
    L=ctrl.labor; T=[1000.0]; LB.time.monotonic=lambda: T[0]
    L._last=T[0]
    for step in range(4):
        T[0]+=200; await L._waechter(T[0])
    print("Neustarts:",[(n["art"]) for n in L.wache["neustarts"]]); print("Log:",[l[1] for l in log])
    print("Push:",sent[-1] if sent else None)
    print("\n=== Board-Prüfung ===")
    T[0]=5000; L._boards(T[0]); T[0]+=700; L._boards(T[0]); print(L.board, "| Push:", sent[-1][0])
    print("\n=== Erfolge / Rekorde ===")
    ctrl.ertrag={"sats_h":400,"ertrag":0.3,"gewinn":0.2}; H.states["sensor.hr"]=St(150,{"unit_of_measurement":"TH/s"})
    for _ in range(30): T[0]+=120; L._zaehlen(120); L._rekorde(); L._erfolge()
    print({k:round(v,2) for k,v in L.zaehler.items()}); print("frei:",[e for e in L.erfolge]); print("Rekorde:",{k:v["wert"] for k,v in L.rekorde.items()})
    L.zaehler["sats"]=1_200_000; L._erfolge(); print("1M Push:",sent[-1])
    print("\n=== Tageswechsel ===")
    L.tag["datum"]="2026-11-28"; L.tag["eur"]=1.7; L._zaehlen(0); print("bester Tag:",L.rekorde.get("bester_tag_eur"), "| neuer Tag:",L.tag)
    print("Status-Schlüssel:",list(L.status().keys()))
asyncio.run(main())
