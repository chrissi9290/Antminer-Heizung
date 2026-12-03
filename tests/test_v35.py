import asyncio, time
src=open('test_v30.py').read()
exec(src.split("\nasync def main")[0])
sent=[]
class N2:
    def _send(s,kind,t,m,a,force=False): sent.append((kind,t,m)); return True
ctrl.notifier=N2()
import importlib.util
def lade(name):
    spec=importlib.util.spec_from_file_location("s21_heizung."+name,B+name+".py"); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
import sys
X=sys.modules[type(ctrl.fuehler).__module__]
async def main():
    assert X.version_tuple("v3.10.1")>X.version_tuple("3.4.0")
    # Fühler: Puffer vertauscht
    F=ctrl.fuehler
    H.states["sensor.po"]=St(30,{"unit_of_measurement":"°C"}); H.states["sensor.pu"]=St(50,{"unit_of_measurement":"°C"})
    F._last=-1e9; F.tick(); F.paar_seit={k:v-4000 for k,v in F.paar_seit.items()}; F._last=-1e9; F.tick()
    print(F.anzeige()); assert any(p["art"]=="vertauscht" for p in F.anzeige()) and any(x[0]=="fuehler" for x in sent)
    H.states["sensor.po"]=St(55,{"unit_of_measurement":"°C"}); F._last=-1e9; F.tick(); assert not any(p["art"]=="vertauscht" for p in F.anzeige())
    # Stromfresser
    S=ctrl.strom; S.verlauf=[[f"2026-11-{d:02d}",200] for d in range(10,25)]; S._nacht="2026-11-26"; S._proben=[400,420,410,800,900]; S.geraete_alt={"sensor.tv":2}; S._geraet_proben={"sensor.tv":[60,60],"sensor.fritz":[12,12]}
    S._abschliessen(); a=S.anzeige(); print(a["grundlast"], a["geraete"][:2], sent[-1])
    assert a["grundlast"]>=400 and sent[-1][0]=="stromfresser"
    # Tagesbericht
    ctrl.labor.tag={"datum":"x","sats":1234,"eur":1.02,"strom":20,"pv":12,"kwh":18}
    t,tx=ctrl.bericht.text(); print(t); print(tx); assert "Mining" in tx
    # Urlaub
    cfg.update(urlaub_ww=0)
    ctrl.urlaub.setzen(True, time.time()+86400); assert ctrl.urlaub.ww_soll(50)==0 and ctrl.raeume.abwesend
    ctrl.urlaub.bis=time.time()-1; await ctrl.urlaub.tick(); assert not ctrl.urlaub.aktiv and not ctrl.raeume.abwesend
    # Einspeisegrenze: Nulleinspeisung
    cfg.update(einspeise_art="null", ueb_probe_w=300)
    ctrl._probe_t=time.monotonic()-60; b=ctrl.abregel_bonus(0.0); print("probe", b); assert 250<b<=310
    ctrl._probe_t=time.monotonic()-30; b2=ctrl.abregel_bonus(-500.0); assert b2==0
    cfg.update(einspeise_art="keine"); assert ctrl.abregel_bonus(5000)==0
    # Anonymisierung
    d=X.bericht_anonym({"ip":"192.168.1.99","solo_adresse":"bc1qxyzxyzxyzxyzxyzxyzxyzxyz","x":{"text":"miner at 10.0.0.5 mail a@b.de"},"wetter_lat":52.1})
    print(d); assert d["ip"]=="192.168.x.x" and d["solo_adresse"]=="***" and "10.0.x.x" in d["x"]["text"] and d["wetter_lat"]=="***"
asyncio.run(main()); print("v35 ok")
