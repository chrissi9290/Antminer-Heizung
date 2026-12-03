"""Sparen & Lernen (sparen.py) – eigenständig mit kleinen Stubs."""
import sys, types, time, importlib.util, datetime as _d, json, os, math, random, asyncio
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def mod(name, **kw):
    m = sys.modules.get(name) or types.ModuleType(name)
    for k, v in kw.items():
        setattr(m, k, v)
    sys.modules[name] = m
    teile = name.split(".")
    for i in range(1, len(teile)):
        sys.modules.setdefault(".".join(teile[:i]), types.ModuleType(".".join(teile[:i])))
    return m


TZ = _d.timezone(_d.timedelta(hours=1))
UHR = {"jetzt": _d.datetime(2026, 12, 3, 5, 0, tzinfo=TZ)}
mod("homeassistant.util.dt", now=lambda: UHR["jetzt"])
sys.modules["homeassistant.util"].dt = sys.modules["homeassistant.util.dt"]


class St:
    def __init__(s, eid, state, **attr):
        s.entity_id, s.state, s.attributes = eid, state, attr
        s.last_changed = _d.datetime.fromtimestamp(time.time() - 3600, TZ)


class States(dict):
    def get(s, k, d=None): return dict.get(s, k, d)
    def setze(s, eid, state, **a): s[eid] = St(eid, state, **a)


ST = States()
calls, sent, tasks = [], [], []


class Hass:
    states = ST
    def async_create_task(s, c): tasks.append(c)


SET = {"kessel": "gas", "gaspreis": 0.12, "gas_wirkungsgrad": 95, "strompreis": 0.30, "einspeiseverguetung": 0.08, "grundlast_w": 400}
RAEUME = [{"id": "wohn", "name": "Wohnzimmer", "thermostate": ["climate.wohn"], "fenster": "", "eco": 18, "modus": "auto",
           "plan": [{"tage": [0, 1, 2, 3, 4, 5, 6], "von": "05:00", "bis": "23:00", "temp": 21}]}]
IST = {"wohn": 18.0}
VENTIL = {"wohn": 0.0}


class Raeume:
    lern = {}
    def cfg(s): return {"liste": RAEUME}
    def ist(s, r): return IST[r["id"]]
    lern_ist = ist
    def quelle(s, r): return "thermostat"
    def fenster_offen(s, r): return False


class Heizopt:
    def __init__(s): s.hin = []
    def ventil(s, r): return VENTIL[r["id"]]
    def _hinweis(s, a, t): s.hin.append(t)
    def steckbrief(s): return {"ok": True, "gerade": {"a": 60.0, "b": -3.0}, "eigen": {"eur_jahr": 1500}, "quelle": "Gaszähler"}
    def _tag_energie(s, d): return 45.0 if d < "2026-12-03" else None
    def vl_schreiben(s, basis=None, offset=None): calls.append(("vl", offset)); return True


class Zentrale:
    def raeume(s): return [{"name": "Wohnzimmer", "entities": [{"id": "binary_sensor.wohn_bewegung", "dom": "binary_sensor", "klasse": "motion"}], "bewegung": {}}]


class Prog:
    def stunden(s):
        out = {}
        d0 = UHR["jetzt"].replace(hour=0, minute=0, second=0, microsecond=0)
        for h in range(48):
            t = d0 + _d.timedelta(hours=h)
            hh = t.hour
            out[int(t.timestamp())] = max(0.0, 4000 * math.sin(math.pi * (hh - 8) / 8)) if 8 <= hh <= 16 else 0.0
        return out


class KI:
    def haus_kw(s, wd, h): return 0.4


class Wetter:
    daten = {}


class FB:
    tage = {}


class Notifier:
    def _send(s, kind, t, m, a, force=False, bild=None): sent.append((kind, t, m)); return True


class Ctrl:
    hass = Hass(); raeume = Raeume(); heizopt = Heizopt(); zentrale = Zentrale(); prognose = Prog(); ki = KI(); wetter = Wetter(); flussbilanz = FB(); notifier = Notifier()
    preise = {}; haus = None; strat = None
    def _settings(s): return SET
    def cfg(s, k): return SET.get(k)
    def aussen(s): return AUSSEN["a"]
    def ent(s, r): return {"ww_temp": "sensor.ww", "wp_ww_laden": "button.ww_laden"}.get(r) if r in ENT else None
    def f(s, r): return WW["t"]
    def save(s): pass
    async def dienst(s, dom, svc, data, blocking=False): calls.append((dom, svc, data))


ENT = set()
AUSSEN = {"a": 0.0}
WW = {"t": 55.0}


def lade(name):
    spec = importlib.util.spec_from_file_location("s21p." + name, "@@REPO@@/custom_components/s21_heizung/" + name + ".py")
    m = importlib.util.module_from_spec(spec); sys.modules["s21p." + name] = m; spec.loader.exec_module(m); return m


mod("s21p").__path__ = []
lade("ersatz")
SP = lade("sparen")
c = Ctrl()
sp = SP.Sparen(c)
c.sparen = sp

# ---------- Wetter (stündlich, lokale Zeit ohne Zone)
def wetter(t_aussen, sonne_mittag):
    d0 = UHR["jetzt"].replace(hour=0, minute=0, second=0, microsecond=0, tzinfo=None)
    times, ta, sw = [], [], []
    for h in range(72):
        t = d0 + _d.timedelta(hours=h)
        times.append(t.isoformat(timespec="minutes")); ta.append(t_aussen(h)); sw.append(max(0.0, sonne_mittag * math.sin(math.pi * (t.hour - 8) / 8)) if 8 <= t.hour <= 16 else 0.0)
    c.wetter.daten = {"hourly": {"time": times, "temperature_2m": ta, "shortwave_radiation": sw}}

wetter(lambda h: 0.0, 500)

# ---------- 1+2 Modell lernen: wahre Werte k=0.05/h, g=1.5 K/h, s=1.2 K/h je kW/m²
random.seed(1)
k_w, g_w, s_w = 0.05, 1.5, 1.2
T = 18.0
t0 = time.time()
for i in range(3000):
    h = 1.0 if (i // 30) % 2 == 0 else 0.0
    sonne = max(0.0, 600 * math.sin(math.pi * ((i % 288) / 12 - 8) / 8)) if 8 <= (i % 288) / 12 <= 16 else 0.0
    ta = 2 + 4 * math.sin(i / 200)
    sp._prev["wohn"] = (t0 + i * 300, T, ta, h, sonne)
    dT = (-k_w * (T - ta) + g_w * h + s_w * sonne / 1000) * (300 / 3600) + random.gauss(0, 0.01)
    T += dT
    IST["wohn"], VENTIL["wohn"], AUSSEN["a"] = T, h * 100, ta
    # Sonne „jetzt“ für den Lernschritt
    sp._sonne_jetzt = (lambda s=sonne: s)
    sp._modell_lernen(t0 + (i + 1) * 300)
m = sp.modell_von("wohn"); print("modell", m)
assert m and abs(m["k"] - k_w) < 0.02 and abs(m["g"] - g_w) < 0.2 and abs(m["s"] - s_w) < 0.4
del sp._sonne_jetzt
# Vorheizen: von 18 auf 21 °C bei 0 °C → ~2,2 h
IST["wohn"] = 18.0; AUSSEN["a"] = 0.0
vh = sp.vorheiz_h(RAEUME[0], 18.0, 21.0, UHR["jetzt"] + _d.timedelta(hours=3)); print("vorheizen h", vh); assert 4.5 < vh < 5.8  # 0,05·18 Verlust gegen 1,5 K/h Heizen ≈ 0,6 K/h netto
ab = sp.absenkung(RAEUME[0]); IST["wohn"] = 21.0; ab = sp.absenkung(RAEUME[0]); print("absenkung", ab); assert 13 < ab < 15
# 2 Sonne: vormittags, Sonne angesagt → −0,5 K
UHR["jetzt"] = _d.datetime(2026, 12, 3, 8, 0, tzinfo=TZ); wetter(lambda h: 0.0, 500)
s, g = sp.anpassen(RAEUME[0], 21.0, "Zeitplan", True, UHR["jetzt"]); print("sonne", s, g); assert s == 20.5 and "Sonne" in g
wetter(lambda h: 0.0, 50); s, g = sp.anpassen(RAEUME[0], 21.0, "Zeitplan", True, UHR["jetzt"]); assert s == 21.0

# ---------- 3 Wetter-Vorsteuerung: morgen wärmer → Heizkurve runter
SET["sparen"] = {"vs_aktiv": True, "vs_faktor": 0.5, "vs_max": 2}
AUSSEN["a"] = 0.0; wetter(lambda h: 8.0, 0)
off, txt = sp.vorsteuerung(); print("vorsteuerung", off, txt, sp._vs_stunden()); assert off == -2.0
wetter(lambda h: 2.0, 0); off, _ = sp.vorsteuerung(); assert off == -1.0
calls.clear(); sp._vs_anwenden(); assert ("vl", -1.0) in calls and sp.vs_offset == -1.0
calls.clear(); sp._vs_anwenden(); assert not calls  # unverändert

# ---------- 4 Nutzung lernen → Zeitplan
ST.setze("binary_sensor.wohn_bewegung", "off")
for tag in range(15):
    for minute in range(0, 24 * 60, 10):
        t = _d.datetime(2026, 11, 2, 0, 0, tzinfo=TZ) + _d.timedelta(days=tag, minutes=minute)
        wd, hh = t.weekday(), t.hour
        genutzt = (wd < 5 and (6 <= hh < 8 or 17 <= hh < 23)) or (wd >= 5 and 9 <= hh < 23)
        ST["binary_sensor.wohn_bewegung"].state = "on" if genutzt else "off"
        sp._nutzung_lernen(t, 10.0)
v = sp.zeitplan_vorschlag(RAEUME[0]); print("vorschlag", v["text"], v["alt_h"], v["neu_h"], v["eur_jahr"])
assert v["ok"] and "Mo–Fr: 06–08 Uhr, 17–23 Uhr" in v["text"] and "Sa–So: 09–23 Uhr" in v["text"] and v["neu_h"] < v["alt_h"] and v["eur_jahr"] > 0
assert any(p["tage"] == [0, 1, 2, 3, 4] and p["von"] == "05:30" for p in v["plan"])

# ---------- 5 Warmwasser: Duschen um 6 und 19 Uhr lernen
ENT.update({"ww_temp", "wp_ww_laden"})
for tag in range(14):
    for (hh, mm) in ((6, 0), (6, 5), (6, 10), (19, 0), (19, 5), (19, 10)):
        UHR["jetzt"] = _d.datetime(2026, 11, 16, hh, mm, tzinfo=TZ) + _d.timedelta(days=tag)
        WW["t"] = 52.0 if mm == 0 else 49.0 if mm == 5 else 48.0
        sp._ww_hist = [(time.time() - 300, 52.0)] if mm == 5 else sp._ww_hist
        sp.ww["letzt"] = 0 if mm == 5 else sp.ww.get("letzt", 0)
        sp._ww_lernen(UHR["jetzt"])
a = sp.ww_anzeige(); print("ww", a["n"], a["woche"]["Mo"]); assert a["n"] >= 20 and "06–07" in a["woche"]["Mo"] and "19–20" in a["woche"]["Mo"]
SET["sparen"] = {"ww_laden_auto": True, "ww_min": 45, "ww_vorlauf_min": 60, "ww_zirk": "switch.zirk", "ww_zirk_auto": True}
ST.setze("switch.zirk", "off")
UHR["jetzt"] = _d.datetime(2026, 12, 7, 5, 20, tzinfo=TZ); WW["t"] = 40.0; calls.clear()
asyncio.run(sp._ww_steuern(UHR["jetzt"])); print("ww steuern", calls)
assert ("button", "press", {"entity_id": "button.ww_laden"}) in calls
calls.clear(); asyncio.run(sp._ww_steuern(UHR["jetzt"])); assert not any(x[1] == "press" for x in calls)  # nur einmal
UHR["jetzt"] = _d.datetime(2026, 12, 7, 5, 50, tzinfo=TZ); calls.clear(); asyncio.run(sp._ww_steuern(UHR["jetzt"])); assert ("switch", "turn_on", {"entity_id": "switch.zirk"}) in calls
ST.setze("switch.zirk", "on"); UHR["jetzt"] = _d.datetime(2026, 12, 7, 12, 0, tzinfo=TZ); calls.clear(); asyncio.run(sp._ww_steuern(UHR["jetzt"])); assert ("switch", "turn_off", {"entity_id": "switch.zirk"}) in calls

# ---------- 8 Geräte zur besten Zeit (Sonne 8–16 Uhr)
SET["sparen"] = {"geraete": [{"name": "Waschmaschine", "steckdose": "switch.wama", "leistung": "sensor.wama_w", "kwh": 1.0, "dauer_h": 2, "bis": "18:00", "auto": True}]}
UHR["jetzt"] = _d.datetime(2026, 12, 7, 7, 0, tzinfo=TZ)
g = sp.cfg()["geraete"][0]
b = sp.beste_zeit(g); print("beste", b); assert b["spart"] > 0.15 and "09:" <= b["start_txt"] <= "12:" and b["warum"] == "Sonne"
calls.clear(); r = asyncio.run(sp.bereit("waschmaschine")); assert ("switch", "turn_off", {"entity_id": "switch.wama"}) in calls and sp.jobs["waschmaschine"]["status"] == "wartet"
UHR["jetzt"] = _d.datetime.fromisoformat(b["start"]); calls.clear(); sent.clear()
asyncio.run(sp._jobs()); assert ("switch", "turn_on", {"entity_id": "switch.wama"}) in calls and sp.jobs["waschmaschine"]["status"] == "läuft" and sent
ST.setze("sensor.wama_w", "1900"); asyncio.run(sp._jobs()); ST.setze("sensor.wama_w", "1"); asyncio.run(sp._jobs())
sp.jobs["waschmaschine"]["still"] -= 700; sent.clear(); asyncio.run(sp._jobs()); assert "waschmaschine" not in sp.jobs and any("fertig" in x[1] for x in sent)
# dynamischer Tarif: nachts billig, kein Sonnenstrom
UHR["jetzt"] = _d.datetime(2026, 12, 7, 20, 0, tzinfo=TZ)
SET["sparen"] = {"geraete": [{"name": "Spüler", "kwh": 1.2, "dauer_h": 2, "bis": "07:00"}]}
c.preise = {UHR["jetzt"].replace(minute=0) + _d.timedelta(hours=i): (0.12 if 2 <= (20 + i) % 24 <= 4 else 0.35) for i in range(14)}
b = sp.beste_zeit(sp.cfg()["geraete"][0]); print("nacht", b); assert b["start_txt"].startswith("02:") and "morgen" in b["start_txt"] and b["warum"] == "günstiger Strom"
c.preise = {}

# ---------- 12 Kosten
UHR["jetzt"] = _d.datetime(2026, 12, 15, 12, 0, tzinfo=TZ)
for i in range(1, 30):
    d = (UHR["jetzt"].date() - _d.timedelta(days=i)).isoformat()
    c.flussbilanz.tage[d] = {"s": {"netz>haus": 8.0, "pv>haus": 2.0}, "min": 1440}
SET["sparen"] = {"abschlag_strom": 60, "abschlag_heiz": 120, "grund_strom": 12, "grund_heiz": 15, "abrechnung_monat": 1}
wetter(lambda h: 1.0, 0)
k = sp.kosten(); print("kosten", k["monat"], k["summe_strom"], k["summe_heiz"], k["differenz"])
assert k["monat"]["strom_kwh"] == 248 and abs(k["monat"]["strom_eur"] - (248 * 0.30 + 12)) < 0.5
assert k["monat"]["heiz_kwh"] > 1000 and k["summe_heiz"] > 0 and k["differenz"] is not None
sent.clear(); UHR["jetzt"] = _d.datetime(2027, 1, 2, 10, 0, tzinfo=TZ); SET["sparen"]["abschlag_heiz"] = 20; sp._kosten_push(UHR["jetzt"]); print("push", sent)
assert sent and "Nachzahlung" in sent[-1][1]

json.dumps(sp.anzeige()); json.dumps(sp.daten())
print("v52 ok")
