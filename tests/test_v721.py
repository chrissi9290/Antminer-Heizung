"""7.2.1: Fenster ohne Kontakt – keine Fehlalarme durch Ausreißer, Sprünge, mildes Wetter, Thermostat-Abkühlung; Lernen."""
import sys, types
REPO = "@@REPO@@"
BASE = REPO + "/custom_components/s21_heizung"
sys.path.insert(0, BASE)
import heizopt as HO  # noqa: E402

class St:
    def __init__(s, soll): s.attributes = {"temperature": soll}; s.state = "heat"
class R:
    def __init__(s): s.t = 21.0; s.q = "fuehler"
    def cfg(s): return {"liste": [{"id": "fynn", "name": "Fynn", "fenster": "", "thermostate": ["climate.fynn"]}]}
    def lern_ist(s, r): return s.t
    def quelle(s, r): return s.q
class C:
    def __init__(s): s.raeume = R(); s.a = 2.0; s.saved = 0
    def _settings(s): return {"heizopt": {}}
    def aussen(s): return s.a
    def save(s): s.saved += 1
    hass = types.SimpleNamespace(states=types.SimpleNamespace(get=lambda e: St(21.0)))

def lauf(werte, a=2.0, q="fuehler", extra=None):
    c = C(); c.a = a; c.raeume.q = q
    h = HO.Heizopt(c)
    if extra: h._fenster_extra["fynn"] = extra
    t0 = 1_000_000.0
    for i, w in enumerate(werte):
        c.raeume.t = w
        h._fenster_pruefen(t0 + i * 60)
    return h, c, t0 + (len(werte) - 1) * 60

# echtes Fenster: gleichmäßig 21 → 19,8 in wenigen Minuten
h, c, t = lauf([21.0, 21.0, 21.0, 21.0, 20.7, 20.4, 20.1, 19.8])
assert h.fenster_v.get("fynn", 0) > t, "echtes Fenster muss erkannt werden"
# danach wird es wieder wärmer → Vermutung endet von selbst
c.raeume.t = 20.2; h._fenster_pruefen(t + 60)
assert not h.fenster_virtuell("fynn") or h.fenster_v.get("fynn", 0) <= t + 60
# einzelner Ausreißer nach oben (alt: max − jetzt ≥ 0,8 → Fehlalarm)
h, _, t = lauf([21.0, 21.0, 22.2, 21.0, 21.0, 21.0, 21.0, 21.0])
assert not h.fenster_v, "Ausreißer darf nicht auslösen"
# Sprung in einem Schritt (Fühlerwechsel / Messfehler)
h, _, t = lauf([21.0, 21.0, 21.0, 21.0, 21.0, 21.0, 19.9, 19.9])
assert not h.fenster_v, "Sprung darf nicht auslösen"
# mildes Wetter: draußen 18 °C
h, _, t = lauf([21.0, 21.0, 21.0, 21.0, 20.7, 20.4, 20.1, 19.8], a=18.0)
assert not h.fenster_v
# nur Thermostat-Fühler, Raum war über dem Soll (Ventil zu → Fühler kühlt ab)
h, _, t = lauf([22.5, 22.5, 22.5, 22.5, 22.1, 21.8, 21.5, 21.2], q="thermostat")
assert not h.fenster_v
# gelernt unempfindlicher: +0,6 K → 1,2 K Abfall reicht nicht mehr (Schwelle 1,4)
h, _, t = lauf([21.0, 21.0, 21.0, 21.0, 20.7, 20.4, 20.1, 19.8], extra=0.6)
assert not h.fenster_v
# „war nicht offen“
h, c, t = lauf([21.0, 21.0, 21.0, 21.0, 20.7, 20.4, 20.1, 19.8])
h.fenster_nicht_offen("fynn")
assert not h.fenster_v and h._fenster_extra["fynn"] == 0.3 and c.saved == 1 and h.daten()["fenster_extra"] == {"fynn": 0.3}
h2 = HO.Heizopt(C()); h2.laden(h.daten()); assert h2._fenster_extra == {"fynn": 0.3}
print("v721 ok")
