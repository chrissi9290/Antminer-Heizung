import sys, types, asyncio
# --- minimale Stubs für homeassistant ---
def mod(name, **kw):
    m = types.ModuleType(name); m.__dict__.update(kw); sys.modules[name] = m; return m
class Invalid(Exception): pass
def Coerce(t):
    def f(v):
        try: return t(v)
        except Exception: raise Invalid("coerce")
    return f
mod("voluptuous", Invalid=Invalid, Coerce=Coerce, Required=lambda k, **kw: k, Optional=lambda k, **kw: k, Schema=lambda *a, **k: a, Any=lambda *a: a, In=lambda x: x, All=lambda *a: a, Range=lambda **k: k)
callback = lambda f: f
mod("homeassistant"); mod("homeassistant.components")
mod("homeassistant.components.frontend", async_remove_panel=lambda h,u: None)
mod("homeassistant.components.panel_custom", async_register_panel=None)
mod("homeassistant.components.websocket_api", websocket_command=lambda s: (lambda f: f), require_admin=lambda f: f, async_response=lambda f: f, ActiveConnection=object, async_register_command=None)
mod("homeassistant.components.http", StaticPathConfig=object)
mod("homeassistant.config_entries", ConfigEntry=object)
mod("homeassistant.core", CALLBACK_TYPE=object, Event=object, HomeAssistant=object, ServiceCall=object, callback=callback); mod("homeassistant.exceptions", HomeAssistantError=Exception)
cv = mod("homeassistant.helpers.config_validation", string=lambda v: str(v), entity_id=lambda v: v)
hh=mod("homeassistant.helpers", config_validation=cv); hh.__path__=[]
mod("homeassistant.helpers.dispatcher", async_dispatcher_send=lambda h,s: None, async_dispatcher_connect=lambda *a: (lambda: None))
import datetime as _dt
mod("homeassistant.util", dt=types.SimpleNamespace(now=lambda: _dt.datetime(2026,11,29,12,0), parse_datetime=lambda s: None))
calls_later = []
mod("homeassistant.helpers.event", async_call_later=lambda h, d, cb: (calls_later.append(cb) or (lambda: None)), async_track_state_change_event=lambda h, ids, cb: (lambda: None), async_track_time_interval=lambda *a: (lambda: None))
sys.path.insert(0, "@@REPO@@/custom_components")
import s21_heizung as S

class St:
    def __init__(self, s): self.state = s
class States(dict):
    def get(self, k, d=None): return dict.get(self, k, d)
class Services:
    def __init__(self): self.calls=[]
    async def async_call(self, *a, **k): self.calls.append(a)
class Bus:
    def async_listen(self, *a): return lambda: None
class Hass:
    def __init__(self):
        self.states = States(); self.services = Services(); self.bus = Bus(); self.tasks=[]; self.data={}
    def async_create_task(self, coro): asyncio.get_event_loop().run_until_complete(coro)
class Entry:
    def __init__(self, data, options): self.data=data; self.options=options
class Ev:
    def __init__(self, eid, new, old=None): self.data={"entity_id":eid,"new_state":St(new),"old_state":St(old) if old else None}

# 1) Zuordnung: neue Rollen bekommen Vorgaben, geleerte bleiben leer
e = Entry(S.default_entities(), {"ventil": "", "pv": "sensor.x", "_settings": {"notify_dienst": "mobile_app_test"}})
ents = S._entities(e)
print("ventil geleert:", "ventil" not in ents, "| pv:", ents["pv"], "| board3_volt:", ents.get("board3_volt"), "| fan4:", ents.get("fan4"))
print("settings notify:", S._settings(e)["notify_dienst"], "| strompreis:", S._settings(e)["strompreis"])
# 2) Validierung
print(S._validate_settings({"oelpreis": "1.5", "notify_dienst": " notify.mobile_app_x "}))
for bad in ({"gibts": 1}, {"oelpreis": -1}):
    try: S._validate_settings(bad); print("FEHLER: nicht abgelehnt", bad)
    except Exception as ex: print("abgelehnt:", ex)
# 3) Notifier
loop = asyncio.new_event_loop(); asyncio.set_event_loop(loop)
h = Hass(); n = S.Notifier(h, e)
h.states["sensor.miner_zyber_leistung"] = St("2400")
n._on_state(Ev("input_text.s21_status", "NOTAUS – Wasser zu heiß (12:00)", "2400 W – PV (11:50)"))
n._on_state(Ev("input_text.s21_status", "NOTAUS – Wasser zu heiß (12:10)", "NOTAUS – Wasser zu heiß (12:00)"))  # kein zweites Mal
n._on_state(Ev("switch.shelly1pm_e89f6d866c0e", "unavailable", "on"))
for c in h.services.calls: print("CALL", c[0], c[1], c[2]["title"], [a["action"] for a in c[2]["data"].get("actions", [])])
# 4) Offline mit Verzögerung
h.services.calls.clear()
n._on_state(Ev("switch.s21_active", "unavailable", "on")); h.states["switch.s21_active"] = St("unavailable")
print("Timer gesetzt:", len(calls_later)); calls_later[-1](None)
for c in h.services.calls: print("CALL", c[1], c[2]["title"])
# 5) Aktion aus der Nachricht
h.services.calls.clear()
class AE: data={"action":"S21_MINER_STOP"}
n._on_action(AE()); print("Aktion:", h.services.calls)
