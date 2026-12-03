import asyncio, time, sys
src=open('test_v30.py').read()
exec(src.split("\nasync def main")[0])
import importlib; B=importlib.import_module(type(ctrl).__module__.rsplit(".",1)[0]+".beobachten")
calls=[]
async def ac(dom,svc,data=None,**kw): calls.append((dom,svc,data))
H.services.async_call=ac
async def main():
    # Beobachten
    B.STATE["aktiv"]=True
    await ctrl.dienst("switch","turn_on",{"entity_id":"switch.x"})
    assert not calls and B.liste()[0]["text"].startswith("switch.turn_on switch.x")
    await ctrl.dienst("notify","mobile",{"message":"x"}); assert calls
    calls.clear(); B.STATE["sicherheit"]=True; await ctrl.dienst("switch","turn_off",{"entity_id":"switch.x"}); assert calls; B.STATE["sicherheit"]=False
    await ctrl.dienst("weather","get_forecasts",{"entity_id":"weather.h"},return_response=True)
    B.STATE["aktiv"]=False; calls.clear()
    await ctrl.dienst("switch","turn_on",{"entity_id":"switch.x"}); assert calls
    # Selbsttest
    e=ctrl.selbsttest(); print(e["fehler"], e["warnungen"], [x["text"] for x in e["punkte"]][:6])
    # Reset
    ctrl.labor.zaehler["kwh"]=5.0; ctrl.km.stats={"a":{}}; ctrl.strat.tage={"2026-01-01":{}}; ctrl.strat.bins={"0":{"n":1}}
    class Z:
        n=0
        def zuruecksetzen(s): Z.n+=1
    H.data.setdefault("s21_heizung",{})["zaehler_sensoren"]=[Z(),Z()]
    r=ctrl.zuruecksetzen(True, False); print(r)
    assert not ctrl.labor.zaehler.get("kwh") and not ctrl.km.stats and not ctrl.strat.tage and ctrl.strat.bins and Z.n==2
    ctrl.zuruecksetzen(False, True); assert not ctrl.strat.bins
asyncio.run(main()); print("v42 ok")
