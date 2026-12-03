import ast, sys
src=open('@@REPO@@/custom_components/s21_heizung/__init__.py').read()
fn=[n for n in ast.parse(src).body if isinstance(n,ast.FunctionDef) and n.name=="ausstattung"][0]
from typing import Any
ns={"Any":Any,"KESSEL_ARTEN":("keiner","oel","gas","wp","pellets","fernwaerme")}; exec(ast.get_source_segment(src,fn),ns); A=ns["ausstattung"]
# Altbestand mit Öl
s=A({"kessel":"","oel_aktiv":1,"ww_aktiv":1,"speicher_prio":1},{},{"speicher_soc":"sensor.soc","ww_temp":"sensor.ww"})
assert s["kessel"]=="oel" and s["hat_speicher"]==1 and s["ww_vorhanden"]==1, s
# ohne Öl, ohne Speicher
s=A({"kessel":"","oel_aktiv":0,"ww_aktiv":0,"speicher_prio":1},{},{})
assert s["kessel"]=="keiner" and s["oel_aktiv"]==0 and s["hat_speicher"]==0 and s["speicher_prio"]==0 and s["ww_vorhanden"]==0, s
# Gas gewählt
s=A({"kessel":"gas","oel_aktiv":0,"ww_vorhanden":0,"ww_aktiv":1,"hat_speicher":1,"speicher_prio":1},{"kessel":"gas","ww_vorhanden":0,"hat_speicher":1},{})
assert s["oel_aktiv"]==1 and s["ww_aktiv"]==0 and s["speicher_prio"]==1, s
print("ausstattung ok")
sys.path.insert(0,'@@REPO@@/custom_components')
import types
for m in ["homeassistant","homeassistant.helpers","homeassistant.helpers.aiohttp_client"]:
    sys.modules.setdefault(m,types.ModuleType(m))
import importlib.util
spec=importlib.util.spec_from_file_location("pool","@@REPO@@/custom_components/s21_heizung/pool.py"); P=importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
p=P.profil_auswerten({"username":"chris","btc":{"hash_rate_unit":"Gh/s","hash_rate_24h":"200000","hash_rate_60m":"195000","today_reward":"0.00001234","current_balance":"0.0005","all_time_reward":"0.01","ok_workers":1,"off_workers":0}})
assert p["ths_24h"]==200.0 and p["heute_sats"]==1234 and p["guthaben_sats"]==50000 and p["worker_ok"]==1, p
print("pool ok")
