import asyncio, time, sys, datetime as _d
src=open('test_v40.py').read()
exec(src.split("asyncio.run(main())")[0].replace("async def main():","async def _alt():"))
from homeassistant.util import dt as dtu
h0=dtu.now().replace(minute=0,second=0,microsecond=0)
import math
class P:
    roh={1:1}
    def stunden(s): return {int((h0+_d.timedelta(hours=i)).timestamp()): max(0,math.sin(math.pi*(((h0+_d.timedelta(hours=i)).hour-7)/10)))*6000 if 7<=(h0+_d.timedelta(hours=i)).hour<=17 else 0 for i in range(60)}
ctrl.prognose=P()
cfg.update(speicher_kwh=10, speicher_max_w=5000, speicher_min_soc=10, em_aktiv=0)
ctrl.soc=lambda: 40
ctrl.aktueller_preis=lambda: 0.30
st.planen()
r=st.plan48()
print(r.get("fehlt"), r["summe24"], r["kap_kwh"])
for x in r["stunden"][:30:3]: print(x["t"][11:16], x["pv"], x["preis"], x["aussen"], "akku",x["akku"],"wp",x["wp"],"net",x["wp_netz"],"mi",x["miner"],"ein",x["einsp"],"bez",x["bezug"],"puf",x["puffer"],"soc",x["akku_soc"])
assert len(r["stunden"])==48 and r["summe24"]["pv"]>10
# Avalon
D=sys.modules[type(ctrl).__module__.rsplit(".",1)[0]+".direkt"] if (type(ctrl).__module__.rsplit(".",1)[0]+".direkt") in sys.modules else __import__("importlib").import_module(type(ctrl).__module__.rsplit(".",1)[0]+".direkt")
assert D.avalon_modus("Avalon Nano 3",120)==1 and D.avalon_modus("Avalon Mini 3",900)==2 and D.avalon_modus("Nano",50)==0
class Fake: make="MinerMake.AVALONMINER"; firmware=""; model="Avalon Nano 3S"
print(D.hersteller(Fake()))
f=ctrl.fluss_daten(); print("fluss", f)
print("v43 ok")
import json
st._plan_at=-1e9
a=st.anzeige(); json.dump(a,open("@@TMP@@/strat4.json","w"),default=str); print("p48", len(a["p48"].get("stunden",[])))
