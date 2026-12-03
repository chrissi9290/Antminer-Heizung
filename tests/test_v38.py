import asyncio, time, sys, logging
src=open('test_v30.py').read()
exec(src.split("\nasync def main")[0])
sent=[]
class N2:
    def _send(s,kind,t,m,a,force=False): sent.append((kind,t,m,a)); return True
ctrl.notifier=N2()
K=ctrl.km
M=sys.modules[type(K).__module__]
cfg["km"]={"liste":[{"id":"a","name":"Bitaxe A","modus":"sonne","ip":"10.0.0.1","watt":18},{"id":"b","name":"Bitaxe B","modus":"sonne","ip":"10.0.0.2","watt":18,"schalter":"switch.b"}]}
cfg.update(km_tune_min=10, km_tune_temp=65, km_tune_vr=80, km_tune_min_pct=94, km_auto_profil=1, km_turbo_rest=40, km_nacht_aktiv=0, km_pool_still_min=30, km_pool_neustart=1, km_start_s=0, km_stopp_s=0, km_reserve_w=5, km_max_temp=75)
asic={"f_min":400,"f_default":525,"opts":[400,425,450,475,500,525,550,575,600,625],"v_opts":[1100,1150,1200],"v_default":1150,"kerne":894}
for k in "ab": K.asic[k]=dict(asic)
patches=[]; restarts=[]
async def fake_api(m, methode, pfad, json=None):
    if methode=="PATCH": patches.append((m["id"],json))
    if pfad.endswith("restart"): restarts.append(m["id"])
    return True
K._api=fake_api
def api(n=0, sh=100, **kw):
    d={"ok":True,"at":time.time()+n,"hash_gh":500,"power":15,"temp":50,"vr_temp":55,"shares":sh,"abgelehnt":0,"paused":False,"pause_ok":True,"version":"v2.4.0","fallback":False}; d.update(kw); return d
H.states["switch.b"]=St("on")
assert M.in_fenster(23,22,7) and M.in_fenster(3,22,7) and not M.in_fenster(12,22,7) and M.in_fenster(10,8,12) and not M.in_fenster(5,5,5)
assert M.fw_veraltet("v2.4.0","v2.5.1") and not M.fw_veraltet("v1.0.3","v2.5.1") and not M.fw_veraltet("v2.5.1","v2.5.1") and not M.fw_veraltet("","v2")
async def main():
    for k in "ab": K.api[k]=api()
    # viel Überschuss -> Turbo
    K._budget=lambda sonne: 200.0
    await K.regeln(K.cfg()["liste"], time.monotonic())
    print("auto", K.aktiv, K.auto_grund)
    assert K.aktiv.get("a")=="turbo" and K.aktiv.get("b")=="turbo" and K.profil.get("a") is None
    # gleich danach wenig: Sperre 15 min -> bleibt
    K._budget=lambda sonne: 30.0
    await K.regeln(K.cfg()["liste"], time.monotonic()); assert K.aktiv["a"]=="turbo"
    for k in "ab": K.prof_at[k]-=1000
    await K.regeln(K.cfg()["liste"], time.monotonic())
    print("wenig", K.aktiv, K.auto_grund); assert "eco" in K.aktiv.values()
    # Turbo zu heiß -> Standard + Push mit Knöpfen
    K.aktiv["a"]="turbo"; K.api["a"]=api(temp=70)
    await K.regeln(K.cfg()["liste"], time.monotonic())
    k=[x for x in sent if x[0].startswith("km_turbo")][-1]; print(k); assert k[3][0]["action"]=="S21_KM|eco|a"
    # Push-Aktion
    await K.push_aktion("eco","a"); assert K.profil["a"]=="eco" and K.aktiv["a"]=="eco"
    # Automatik aus -> zurück aufs gewählte Profil
    cfg["km_auto_profil"]=0; K.api["a"]=api(); K.aktiv["b"]="turbo"; K.prof_at["b"]-=1000
    await K.regeln(K.cfg()["liste"], time.monotonic()); assert K.aktiv["b"]=="standard", K.aktiv
    # Nacht
    K._budget=lambda sonne: 200.0
    cfg.update(km_nacht_aktiv=1, km_nacht_von=0, km_nacht_bis=24, km_nacht_profil="eco")
    for k in "ab": K.prof_at[k]-=1000
    await K.regeln(K.cfg()["liste"], time.monotonic()); K.prof_at["b"]=-1e9
    await K.regeln(K.cfg()["liste"], time.monotonic()); print("nacht",K.aktiv,K.auto_grund,K.z["b"],H.states["switch.b"].state); assert K.aktiv["b"]=="eco" and K.auto_grund["b"].startswith("🌙")
    cfg["km_nacht_aktiv"]=0
    # Profil-Statistik
    K._stat_t=time.time()-290; K.statistik_zaehlen(K.cfg()["liste"])
    ps=K.profil_vergleich(); print(ps); assert ps and ps[0]["profil"]=="eco"
    # Pool-Wächter
    async def ns(kid): restarts.append(kid)
    K.neustart=ns
    j=time.monotonic(); restarts.clear()
    K.z["a"].pop("takt_at",None); K.z["a"].pop("pw_t",None)
    await K.pool_waechter(K.cfg()["liste"], j)
    await K.pool_waechter(K.cfg()["liste"], j+31*60)
    print("pool", restarts, [x[1] for x in sent if x[0].startswith("km_pool")]); assert "a" in restarts
    K.api["b"]=api(fallback=True); await K.pool_waechter(K.cfg()["liste"], j+32*60); assert any(x[0]=="km_fb_b" for x in sent)
    # Firmware
    K.fw={"tag":"v2.5.0"}; assert K.fw_neu("a")=="v2.5.0"
    # Alle tunen
    err=K.tune_alle("hashrate"); assert err is None and K.tune["a"]["status"]=="laeuft" and K.tune_warte==["b"], (err,K.tune_warte)
    an=K.anzeige(); assert an["tune_warte"]==["Bitaxe B"] and an["liste"][1]["tune_wartet"]
    K.tune["a"]["status"]="fertig"; K._tune_weiter(); assert K.tune["b"]["status"]=="laeuft" and K.tune["b"]["ziel"]=="hashrate" and not K.tune_warte
    K.tune["b"]["status"]="fertig"; K._tune_weiter()
    # Protokoll
    P=lade("protokoll"); h=P.Protokoll(); lg=logging.getLogger("custom_components.s21_heizung.test"); lg.addHandler(h); lg.propagate=False
    lg.warning("Oha %s",1); lg.warning("Oha %s",1); lg.info("leise")
    try: 1/0
    except Exception: lg.error("Fehler", exc_info=True)
    l=h.liste(); print(l); assert len(l)==2 and l[1]["anzahl"]==2 and "ZeroDivision" in l[0]["text"]
asyncio.run(main()); print("v38 ok")
