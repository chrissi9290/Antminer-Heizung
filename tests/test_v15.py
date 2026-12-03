import sys, types, asyncio, importlib
exec(open('test_backend.py').read().split("class St:")[0])
sys.modules.setdefault("aiohttp",types.SimpleNamespace(ClientSession=object,ClientError=Exception))
pkg=types.ModuleType("s21c"); pkg.__path__=["@@REPO@@/custom_components/s21_heizung"]; sys.modules["s21c"]=pkg
from datetime import datetime, timezone, timedelta
C=importlib.import_module("s21c.controller")
F=importlib.import_module("s21c.fahrplan")
L=importlib.import_module("s21c.lotto")
B=importlib.import_module("s21c.braiins")
tz=timezone(timedelta(hours=1))
# --- PV-Form summiert auf 1
print("pv_form Tag:",round(sum(F.pv_form(h,h+1,8,16.5) for h in range(24)),4), "Mittag-Anteil:",round(F.pv_form(12,13,8,16.5),3))
inp={"oben":45.0,"unten":38.0,"w1":40.0,"w2":42.0,"pv":0,"miner_w":0,"minw":1000,"maxw":3500,"aus":58,"ein":40,"vor_unter":40,"vor_w":2000,"wmax":75,"schwelle":0,"prognose":None,"modus":"PV + Wärmevorrang","kuehler":False,"vorheizen":False,"vorheiz_plus":0,"sweet_w":0,"effizienz":False}
jetzt=datetime(2026,11,30,7,20,tzinfo=tz)
r=F.simulieren(jetzt,C.decide,inp,True,22.0,8.0,lambda t: 2.0,lambda a:1.2,1000*1.163,400,35,0.9)
print("ok",r["ok"],"stunden",len(r["stunden"]),"voll",r["voll_um"],"kamin",r["kamin_ab"])
print("tage",r["tage"])
for x in r["stunden"][:14]: print(x["t"][11:16],x["w"],x["pv"],x["netz"],x["oben"],x["grund"])
# ohne PV, kalt, Modus Nur PV
inp2=dict(inp,modus="Nur PV",oben=42,unten=38)
r2=F.simulieren(jetzt,C.decide,inp2,True,None,None,lambda t:-5,lambda a:None,1163,400,35)
print("ohne PV: kamin_ab",r2["kamin_ab"],"gelernt",r2["gelernt"],"pv_fehlt",r2["pv_fehlt"])
# Kühler
r3=F.simulieren(jetzt,C.decide,dict(inp,kuehler=True),False,22.0,8.0,lambda t:5,lambda a:1,1163,400,35)
print("Kühler: miner kWh",r3["tage"],"kamin",r3["kamin_ab"])
# --- Lotto
print("adresse",L.adresse_ok("bc1qxy2kgdygjrsqtzq2n0yrf2493p83kkfjhx0wlh"),L.adresse_ok("hallo"),L.adresse_ok("1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN2"))
print("tag",L.ist_lotto_tag(7,6),L.ist_lotto_tag(7,5),L.ist_lotto_tag(0,6))
get=[{"uid":"g1","name":"Default","strategy":{"quota":{"value":1}},"pools":[{"uid":"p1","url":"stratum+tcp://eu.stratum.braiins.com:3333","user":"chris.s21","enabled":True,"active":True,"alive":True,"stats":{"best_share":123}}]}]
print("put",L.fuer_put(get,"x"))
print("solo",L.solo_gruppe("stratum+tcp://solo.ckpool.org:3333","bc1qabc","antminer"))
# Lotto an/aus mit Fake-Client
class Cl:
    def __init__(s): s.gesetzt=[]
    async def pools_lesen(s): return get
    async def pools_setzen(s,g): s.gesetzt.append(g)
cl=Cl()
cfg={"solo_pool":"stratum+tcp://solo.ckpool.org:3333","solo_adresse":"bc1qxy2kgdygjrsqtzq2n0yrf2493p83kkfjhx0wlh","pool_passwort":"x","lotto_tag":0}
hass=types.SimpleNamespace(data={"s21_heizung":{"braiins":{"1":{"client":cl}}}})
ctrl=types.SimpleNamespace(hass=hass,_settings=lambda:cfg,cfg=lambda k:cfg.get(k),save=lambda:None)
lo=L.Lotto(ctrl)
async def main():
    print("an:",await lo.an("1"),"| gesetzt:",cl.gesetzt[-1][0]["pools"][0]["user"])
    print("status",lo.status()["aktiv"].keys())
    print("aus:",await lo.aus("1"),"| zurück:",cl.gesetzt[-1][0]["pools"][0]["url"])
    cfg["solo_adresse"]=""
    print("ohne Adresse:",await lo.an("1"))
    cfg["solo_adresse"]="bc1qxy2kgdygjrsqtzq2n0yrf2493p83kkfjhx0wlh"
    hass.data["s21_heizung"]["braiins"]["2"]={"client":object()}
    print("pyasic:",await lo.an("2"))
    # Lotto-Tag heute
    d=L.dt_util
    cfg["lotto_tag"]=d.now().weekday()+1
    lo._last=-1e9
    hass.data["s21_heizung"]["braiins"].pop("2")
    await lo.tick(); print("tick Lotto-Tag:",list(lo.aktiv), lo.aktiv["1"]["auto"])
    cfg["lotto_tag"]=0; lo._last=-1e9
    await lo.tick(); print("tick danach:",list(lo.aktiv))
asyncio.run(main())
# --- Braiins Fehler
print(B.fehler_klartext([{"timestamp":"2026-11-30T07:00:00Z","message":"Fan 2 failed","components":[{"index":2,"name":"Fan"}],"error_codes":[{"code":201,"hint":"Check fan connector","reason":"no rpm"}]},{"message":"Hashboard 3 lost chips","error_codes":[]}]))
print(B.tuner_text(2),B.tuner_text("TUNER_STATE_TUNING"),B.tuner_text(None))
# Puffer voll
r=F.simulieren(jetzt,C.decide,dict(inp,oben=55,unten=52),True,30.0,25.0,lambda t:8,lambda a:0.5,1163,400,35)
print("voll_um",r["voll_um"])
# Labor Monate
La=importlib.import_module("s21c.labor")
c=types.SimpleNamespace(cfg=lambda k: {"wasseranteil":90,"oel_aktiv":1}.get(k), ertrag={"sats_h":10,"ertrag":0.05,"gewinn":0.02}, total_power=lambda:3000, kuehler=lambda:False, s=lambda r:None, f=lambda r:None)
lab=La.Labor(c)
lab._zaehlen(3600)
print("monate",lab.status()["monate"], "daten hat monate", "monate" in lab.daten())
lab2=La.Labor(c,lab.daten()); print("geladen",lab2.monate)
