exec(open('test_backend.py').read().split("class St:")[0])
import asyncio, types
class St:
    def __init__(s,v,a=None): s.state=str(v); s.attributes=a or {}
class States(dict):
    def get(s,k,d=None): return dict.get(s,k,d)
calls=[]
class Svc:
    async def async_call(s,d,sv,data,blocking=False): calls.append((d,sv,data))
class Entry:
    def __init__(s): s.data={}; s.options={"puffer_oben":"sensor.a","ventil":"","_settings":{"strompreis":0.3}}
class CE:
    def __init__(s,e): s.e=e
    def async_entries(s,d): return [s.e]
    def async_update_entry(s,e,options): e.options=options
class Ctrl:
    def __init__(s): s.lern=types.SimpleNamespace(daten=lambda: {"0":[1.0,3]}); s.k=None
    def set_kurve(s,k): s.k=k
e=Entry(); H=types.SimpleNamespace(states=States(),services=Svc(),config_entries=CE(e),data={S.DOMAIN:{"controller":Ctrl()}})
H.states["number.s21_heizung_max_watt"]=St(2800); H.states["select.s21_heizung_modus"]=St("Nur Wärme",{"options":["Nur PV-Überschuss","PV + Wärmevorrang","Nur Wärme"]})
class Conn:
    def send_result(s,i,r): s.r=r
    def send_error(s,i,c,m): s.r=("ERR",c,m)
c=Conn(); S.ws_export(H,c,{"id":1}); exp=c.r
print("Export:", exp["typ"], exp["version"], exp["zuordnung"], exp["einstellungen"]["strompreis"], exp["grenzwerte"], exp["auswahl"], exp["abkuehlung"])
e2=Entry(); e2.options={"_settings":{}}; H.config_entries=CE(e2)
exp["einstellungen"]["neu_unbekannt"]=5; exp["einstellungen"]["miner_anzahl"]=7; exp["grenzwerte"]["max_watt"]=99999
asyncio.run(S.ws_import(H,c,{"id":2,"data":exp})); print("R",c.r); print("Import:", {k:c.r[k] for k in ("zuordnungen","einstellungen","grenzwerte")}, "| miner_anzahl", e2.options["_settings"]["miner_anzahl"], "| ventil", repr(e2.options.get("ventil")))
print("Aufrufe:", calls)
print("Kurve:", H.data[S.DOMAIN]["controller"].k)
asyncio.run(S.ws_import(H,c,{"id":3,"data":{"typ":"x"}})); print("Fremd:", c.r)
