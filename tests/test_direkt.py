import sys, types, asyncio, importlib, enum
exec(open('test_backend.py').read().split("class St:")[0])
# Fake pyasic
class HU(enum.Enum):
    GH=1; TH=2
class HR:
    def __init__(s,v,u=HU.TH): s.value=v; s.unit=u
    def into(s,u): return HR(s.value*(1000 if (s.unit==HU.TH and u==HU.GH) else 1)/(1000 if (s.unit==HU.GH and u==HU.TH) else 1),u)
    def __float__(s): return float(s.value)
NS=types.SimpleNamespace
calls=[]
class FakeMiner:
    supports_set_power_limit=True; supports_shutdown=True
    def __init__(s):
        async def gh(): return {"hashboards":[{"id":"1","currentFrequency":{"hertz":485e6},"currentVoltage":{"volt":13.1}},{"id":"2","current_frequency":{"hertz":490000000},"current_voltage":{"volt":13.12}},{"id":"3","currentFrequency":{"hertz":480e6},"currentVoltage":{"volt":13.0}}]}
        s.web=NS(username="root",pwd="root",get_hashboards=gh); s.rpc=NS(pwd="admin"); s.ssh=NS(username="root",pwd="root")
    async def get_data(s,**kw):
        return NS(hostname="s21-keller",mac="aa:bb",make="AntMiner",model="S21 Hydro",fw_ver="Braiins OS 24.09",is_mining=True,hashrate=HR(142_600,HU.GH),expected_hashrate=HR(150),wattage=2410,wattage_limit=2400,efficiency_fract=16.9,temperature_avg=None,
            hashboards=[NS(slot=1,temp=65,chip_temp=78,hashrate=HR(48.1),chips=108,expected_chips=108),NS(slot=0,temp=63,chip_temp=76,hashrate=HR(47.2),chips=108,expected_chips=108),NS(slot=2,temp=61,chip_temp=75,hashrate=HR(47.3),chips=106,expected_chips=108)],fans=[],pools=[NS(url="stratum+tcp://eu.pool:3333",user="chris.s21",active=True,alive=True,accepted=1520,rejected=3)],total_chips=322,uptime=7200)
    async def stop_mining(s): calls.append("stop")
    async def resume_mining(s): calls.append("resume"); raise Exception("empty reply")
    async def set_power_limit(s,w): calls.append(("pl",w))
    async def reboot(s): calls.append("reboot")
    async def restart_backend(s): calls.append("restart")
async def get_miner(ip): return FakeMiner() if ip=="192.168.1.50" else None
sys.modules["pyasic"]=types.SimpleNamespace(get_miner=get_miner)
sys.modules["homeassistant.util.package"]=types.SimpleNamespace(install_package=lambda p: True)
sys.modules["homeassistant.components"]=types.ModuleType("homeassistant.components")
import importlib.util as u
sys.modules.setdefault("aiohttp",types.SimpleNamespace(ClientSession=object,ClientError=Exception))
pkg=types.ModuleType("s21c"); pkg.__path__=["@@REPO@@/custom_components/s21_heizung"]; sys.modules["s21c"]=pkg
D=importlib.import_module("s21c.direkt")
class H:
    async def async_add_executor_job(s,f,*a): return f(*a)
print("ths:",D.ths(HR(142600,HU.GH)),D.ths(HR(47.2)),D.ths(142.6),D.ths(1.426e14),D.ths(None))
async def main():
    c=D.PyasicClient(H(),"http://192.168.1.50/","root","geheim","rpcpw")
    await c.login(); print("login ok, web pwd:",c.miner.web.pwd,"| rpc:",c.miner.rpc.pwd)
    d=await c.abrufen()
    print({k:d[k] for k in ("mining","leistung","hashrate","soll_hashrate","effizienz","board_temp","chips","pool","shares_ok","shares_abgelehnt","uptime_s","lueft","leistungsziel","modell","version")})
    print("Boards:",[(b["id"],b["hashrate"],b["temp"],b["chips"],b["freq"],b["volt"]) for b in d["boards"]])
    await c.pause(); await c.fortsetzen(); await c.leistungsziel(2500); await c.neustart(); await c.reboot()
    print("Befehle:",calls)
    try:
        await D.PyasicClient(H(),"192.168.1.99").login()
    except Exception as e: print("falsche IP:",type(e).__name__,e)
asyncio.run(main())
