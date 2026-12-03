import sys, types, datetime
exec(open('test_backend.py').read().split("sys.path.insert")[0])
mod("homeassistant.helpers.dispatcher", async_dispatcher_send=lambda h,s: None, async_dispatcher_connect=lambda *a: (lambda: None))
mod("homeassistant.util", dt=types.SimpleNamespace(now=datetime.datetime.now, parse_datetime=lambda s: None))
sys.modules["homeassistant.helpers.event"].async_track_time_interval=lambda *a:(lambda:None)
sys.path.insert(0, "@@REPO@@/custom_components")
import s21_heizung as S
class Entry:
    def __init__(s,d,o): s.data=d; s.options=o
e=Entry(S.default_entities(),{"status":"input_text.s21_status","min_watt":"input_number.s21_min_watt","regler":"input_boolean.s21_regler_aktiv","pv":"sensor.netz"})
E=S._entities(e)
for k in ["steuerung","modus","betriebsart","status","heizbedarf","min_watt","hand_watt","ww_soll","pv","netz","pumpe2","regler"]:
    print(f"{k:12s} -> {E.get(k)}")
