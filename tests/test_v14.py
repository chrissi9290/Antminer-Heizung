import sys, types, asyncio, json, importlib.util
# --- aiohttp-Attrappe
aio=types.ModuleType("aiohttp")
class ClientError(Exception): pass
class ClientSession: pass
aio.ClientError=ClientError; aio.ClientSession=ClientSession; sys.modules["aiohttp"]=aio
spec=importlib.util.spec_from_file_location("braiins","@@REPO@@/custom_components/s21_heizung/braiins.py")
B=importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
DATA={
 "version/":{"major":25,"minor":3,"patch":0},
 "miner/details":{"hostname":"s21-hydro","miner_identity":{"miner_model":"Antminer S21 Hydro"},"bos_version":{"current":"25.03"},"status":"MINER_STATUS_NORMAL","bosminer_uptime_s":7260},
 "configuration/constraints":{"tuner_constraints":{"power_target":{"min":{"watt":1000},"max":{"watt":6500}}}},
 "miner/hw/hashboards":{"hashboards":[{"id":"0","enabled":True,"board_temp":{"degree_c":58.5},"highest_chip_temp":{"temperature":{"degree_c":71.0}},"lowest_inlet_temp":{"degree_c":38.0},"highest_outlet_temp":{"degree_c":46.5},"chips_count":108,"current_frequency":{"hertz":490e6},"current_voltage":{"volt":13.1},"stats":{"real_hashrate":{"last_5s":{"gigahash_per_second":47200}}}},{"id":"1","enabled":True,"board_temp":{"degree_c":60.1},"stats":{"real_hashrate":{"last_5s":{"gigahash_per_second":48100}}}},{"id":"2","enabled":False,"board_temp":{"degree_c":30.0},"stats":{"real_hashrate":{"last_5s":{"gigahash_per_second":0}}}}]},
 "miner/stats":{"power_stats":{"approximated_consumption":{"watt":2410},"efficiency":{"joule_per_terahash":25.3}}},
 "miner/errors":{"errors":[{"message":"Board 3 disabled"}]},
 "performance/mode":{"tunermode":{"target":{"powertarget":{"power_target":{"watt":2400}}}}},
 "performance/tuner-state":{"overall_tuner_state":2},
 "pools/":[{"uid":"g1","pools":[{"url":"stratum+tcp://eu.pool.example:3333","user":"chrissi.s21","active":True,"alive":True}]}],
 "actions/locate":False,"cooling/state":{"fans":[]},
}
calls=[]; state={"token_ok":True,"logins":0,"badpw":False}
class Resp:
    def __init__(s,status,data): s.status=status; s._d=data; s.content_type="application/json"
    async def __aenter__(s): return s
    async def __aexit__(s,*a): return False
    def raise_for_status(s):
        if s.status>=400: raise ClientError(s.status)
    async def json(s,content_type=None): return s._d
    async def text(s): return json.dumps(s._d)
class Sess:
    def post(s,url,json=None):
        state["logins"]+=1
        if state["badpw"]: return Resp(401,{})
        state["token_ok"]=True; return Resp(200,{"token":"T%d"%state["logins"],"timeout_s":3600})
    def request(s,m,url,headers=None,json=None):
        path=url.split("/api/v1/")[1]; calls.append((m,path,json))
        if not state["token_ok"]: return Resp(401,{})
        if m=="get": return Resp(200,DATA.get(path))
        return Resp(200,{})
async def main():
    c=B.BraiinsClient(Sess(),"http://192.168.1.50/","root","pw")
    d=await c.abrufen()
    print("Modell:",d["modell"],"| Version:",d["version"],"| Status:",d["status"],"| mining:",d["mining"])
    print("Leistung",d["leistung"],"W | Hashrate",d["hashrate"],"TH/s | Eff",d["effizienz"],"| Ziel",d["leistungsziel"],"| Bereich",d["pt_min"],"-",d["pt_max"])
    print("Boards:",[(b["hashrate"],b["temp"],b["an"],b["chips"],b["freq"],b["volt"]) for b in d["boards"]])
    print("Wasser ein/aus:",d["einlass"],d["auslass"],"| Pool:",d["pool"],"| Tuner:",d["tuner"],"| Fehler:",d["fehler"],"| Logins:",state["logins"])
    calls.clear(); await c.pause(); await c.fortsetzen(); await c.leistungsziel(2600); await c.led(True); print("Befehle:",calls)
    state["token_ok"]=False; calls.clear(); await c.pause(); print("Nach 401 neu angemeldet:",state["logins"],calls)
    DATA["miner/details"]["status"]=3; d=await c.abrufen(); print("Status 3 ->",d["status"],d["mining"])
    del DATA["miner/details"]["status"]; DATA["miner/stats"]["power_stats"]["approximated_consumption"]["watt"]=40
    for hb in DATA["miner/hw/hashboards"]["hashboards"]: hb["stats"]["real_hashrate"]["last_5s"]["gigahash_per_second"]=0
    d=await c.abrufen(); print("ohne Status, kein Strom ->",d["status"],d["mining"])
    state["badpw"]=True; c2=B.BraiinsClient(Sess(),"10.0.0.9","root","falsch")
    try: await c2.login()
    except B.BraiinsAuthError as e: print("Falsches Passwort:",e)
asyncio.run(main())
spec=importlib.util.spec_from_file_location("c","@@REPO@@/custom_components/s21_heizung/const.py"); C=importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
r1=C.braiins_rollen(1,3); r2=C.braiins_rollen("2")
print("Rollen Miner 1:",len(r1),r1["miner_switch"],r1["power_limit"],r1["board3_hash"]); print("Rollen Miner 2:",r2)
