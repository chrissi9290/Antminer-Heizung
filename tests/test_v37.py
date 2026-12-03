import asyncio, time, sys
src=open('test_v30.py').read()
exec(src.split("\nasync def main")[0])
sent=[]
class N2:
    def _send(s,kind,t,m,a,force=False): sent.append((kind,t,m)); return True
ctrl.notifier=N2()
K=ctrl.km
M=sys.modules[type(K).__module__]
cfg["km"]={"liste":[{"id":"bx","name":"Bitaxe 1","modus":"immer","ip":"192.168.1.50","watt":18}]}
cfg.update(km_tune_min=10, km_tune_temp=65, km_tune_vr=80, km_tune_min_pct=94)
asic={"f_min":400,"f_default":525,"opts":[400,425,450,475,485,500,525,550,575,600,625,650],"v_opts":[1000,1050,1100,1150,1200,1250],"v_default":1150,"kerne":894*1}
K.asic["bx"]=asic
gesetzt=[]
# Physik: stabil wenn v >= 1000 + (f-400)*0.8 ; Leistung ~ f*v^2; Temp steigt mit Leistung
zust={"f":525,"v":1150}
async def fake_api(m, methode, pfad, json=None):
    if methode=="PATCH": zust.update(f=json["frequency"], v=json.get("coreVoltage",zust["v"])); gesetzt.append((zust["f"],zust["v"]))
    return True
K._api=fake_api
def messwert(n):
    f,v=zust["f"],zust["v"]
    stabil = v >= 1000+(f-400)*0.8
    gh = f*894/1000*(1.0 if stabil else 0.85)
    w = 15*(f/525)*(v/1150)**2
    temp = 40+ w*1.2
    return {"ok":True,"at":time.time()+n,"hash_gh":gh,"power":w,"temp":temp,"vr_temp":temp+5,"shares":100+n*10,"abgelehnt":0}
def profwerte():
    print("eco",M.profil_werte(asic,"eco"),"turbo",M.profil_werte(asic,"turbo"),"std",M.profil_werte(asic,"standard"))
async def main():
    profwerte()
    assert K.tune_starten("bx","effizienz") is None
    m=K.cfg()["liste"][0]
    schritte=0
    while K.tune["bx"]["status"]=="laeuft" and schritte<400:
        t=K.tune["bx"]
        await K._tune_tick(m)
        if t["phase"]=="startet": t["t"]-=M.TUNE_BOOT_S+1; K.api["bx"]=messwert(0)
        elif t["phase"]=="misst":
            for n in range(6):
                K.api["bx"]=messwert(n+1); await K._tune_tick(m)
            t["t"]-=700; K.api["bx"]=messwert(9); await K._tune_tick(m)
        schritte+=1
    t=K.tune["bx"]
    print("status",t["status"],t.get("grund"),"best",t.get("best"))
    for e in t["ergebnisse"]: print(e["f"],e["v"],e.get("gh"),e.get("jth"),e["stabil"],e.get("grund",""))
    assert t["status"]=="fertig" and K.profil["bx"]=="getunt" and sent[-1][0].startswith("km_tune")
    best_eff=t["best"]
    # Hashrate-Ziel
    K.tune.pop("bx"); zust.update(f=525,v=1150)
    assert K.tune_starten("bx","hashrate") is None
    while K.tune["bx"]["status"]=="laeuft":
        t=K.tune["bx"]; await K._tune_tick(m)
        if t["phase"]=="startet": t["t"]-=M.TUNE_BOOT_S+1; K.api["bx"]=messwert(0)
        elif t["phase"]=="misst":
            for n in range(6): K.api["bx"]=messwert(n+1); await K._tune_tick(m)
            t["t"]-=700; K.api["bx"]=messwert(9); await K._tune_tick(m)
    print("hashrate best",K.tune["bx"]["best"]); assert K.tune["bx"]["best"]["gh"]>best_eff["gh"]
    # Abbrechen
    K.tune.pop("bx"); K.tune_starten("bx","effizienz"); await K.tune_abbrechen("bx"); assert K.tune["bx"]["status"]=="abgebrochen"
    print(K.anzeige()["liste"][0]["tune"]["status"], K.anzeige()["liste"][0]["profil"])
asyncio.run(main()); print("v37 ok")
