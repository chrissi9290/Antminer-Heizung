import asyncio, time
src=open('test_v30.py').read()
exec(src.split("\nasync def main")[0])
async def main():
    cfg["raeume"]={"liste":[{"name":"Bad","thermostate":["climate.bad"],"sensor":"sensor.bad_t","fenster":"binary_sensor.f1, binary_sensor.f2","eco":18,"plan":[{"tage":list(range(7)),"von":"00:00","bis":"24:00","temp":21}]}]}
    cfg.update(raeume_aktiv=1, r_korrektur=1, r_fenster_temp=10, r_fenster_verz_s=30)
    H.states["climate.bad"]=St("heat",{"hvac_modes":["off","heat"],"current_temperature":19.0,"temperature":21,"min_temp":5,"max_temp":30})
    H.states["sensor.bad_t"]=St(20.0); H.states["binary_sensor.f1"]=St("off"); H.states["binary_sensor.f2"]=St("on")
    R=ctrl.raeume
    R.boost_setzen("bad",60,24)
    R.sofort(); await R.tick()
    a=H.states["climate.bad"].attributes; print(a["temperature"], R.z["bad"]["grund"])
    assert a["temperature"]==10 and R.z["bad"]["grund"].startswith("Fenster offen")
    H.states["binary_sensor.f2"]=St("off"); R.sofort(); await R.tick()
    print(H.states["climate.bad"].attributes["temperature"], R.z["bad"]["grund"])
    assert R.z["bad"]["grund"].startswith("Boost")
    R.boost_aus("bad"); R.sofort(); await R.tick()
    print(H.states["climate.bad"].attributes["temperature"], R.z["bad"]["grund"])
    assert H.states["climate.bad"].attributes["temperature"]==20 and R.z["bad"]["grund"]=="Zeitplan"
    # Verzögerung: gerade erst geöffnet
    import datetime as d
    s=St("on"); s.last_changed=d.datetime.now(d.timezone.utc); H.states["binary_sensor.f1"]=s
    assert not R.fenster_offen(R.cfg()["liste"][0])
    s.last_changed=d.datetime.now(d.timezone.utc)-d.timedelta(seconds=40)
    assert R.fenster_offen(R.cfg()["liste"][0])
    a=R.anzeige(); assert a["liste"][0]["manuell"]==21
asyncio.run(main()); print("v34 ok")
