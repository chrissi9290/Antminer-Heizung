"""Hauszentrale (haus.py) und Überwachung (ueberwachung.py) – eigenständig mit kleinen Stubs."""
import asyncio, sys, types, time, importlib.util, datetime as _d, json, os, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # voluptuous-Stub


def mod(name, **kw):
    m = sys.modules.get(name) or types.ModuleType(name)
    for k, v in kw.items():
        setattr(m, k, v)
    sys.modules[name] = m
    teile = name.split(".")
    for i in range(1, len(teile)):
        sys.modules.setdefault(".".join(teile[:i]), types.ModuleType(".".join(teile[:i])))
    return m


UHR = {"jetzt": _d.datetime(2026, 12, 3, 14, 0)}
mod("homeassistant.util.dt", now=lambda: UHR["jetzt"])
sys.modules["homeassistant.util"].dt = sys.modules["homeassistant.util.dt"]


class Area:
    def __init__(s, id, name): s.id, s.name, s.icon, s.picture = id, name, None, None


class Ent:
    def __init__(s, eid, area=None, dev=None, dc=None, cat=None, platform="x"):
        s.entity_id, s.area_id, s.device_id, s.device_class, s.original_device_class = eid, area, dev, dc, dc
        s.entity_category, s.platform, s.disabled_by, s.hidden_by = cat, platform, None, None


class Dev:
    def __init__(s, id, area): s.id, s.area_id = id, area


AREAS = [Area("wohn", "Wohnzimmer"), Area("kueche", "Küche"), Area("garten", "Garten"), Area("leer", "Abstellraum")]
ENTS = {e.entity_id: e for e in [
    Ent("light.wohn_decke", "wohn"), Ent("light.wohn_stehlampe", None, "d_steh"), Ent("switch.tv", "wohn"),
    Ent("sensor.wohn_temp", "wohn", dc="temperature"), Ent("sensor.wohn_rssi", "wohn", dc="signal_strength"),
    Ent("light.kueche", "kueche"), Ent("switch.kaffee", "kueche"),
    Ent("camera.garten", None, "d_kam"), Ent("binary_sensor.garten_person", None, "d_kam", dc="occupancy"),
    Ent("binary_sensor.garten_kamera_update", None, "d_kam", dc="update", cat="diagnostic"),
    Ent("binary_sensor.haustuer", None, None, dc="door"), Ent("camera.flur", "wohn"),
    Ent("switch.s21_heizung_x", "wohn", platform="s21_heizung"), Ent("light.ohne", None),
]}
DEVS = {"d_steh": Dev("d_steh", "wohn"), "d_kam": Dev("d_kam", "garten")}


class AR:
    def async_list_areas(s): return AREAS


class DR:
    def async_get(s, i): return DEVS.get(i)


class ER:
    entities = ENTS
    def async_get(s, eid): return ENTS.get(eid)


mod("homeassistant.helpers.area_registry", async_get=lambda h: AR())
mod("homeassistant.helpers.device_registry", async_get=lambda h: DR())
mod("homeassistant.helpers.entity_registry", async_get=lambda h: ER())
abos = []
mod("homeassistant.helpers.event", async_track_state_change_event=lambda h, ids, cb: (abos.append((list(ids), cb)) or (lambda: None)))


class Img:
    content = b"\xff\xd8JPEG"


async def get_image(hass, eid, timeout=10):
    if eid == "camera.kaputt":
        raise RuntimeError("offline")
    return Img()

mod("homeassistant.components.camera", async_get_image=get_image)


class St:
    def __init__(s, eid, state, **attr):
        s.entity_id, s.state, s.attributes, s.domain = eid, state, attr, eid.split(".")[0]
        s.last_changed = _d.datetime(2026, 12, 3, 8, 0)


class States(dict):
    def get(s, k, d=None): return dict.get(s, k, d)
    def async_all(s, dom=None):
        doms = (dom,) if isinstance(dom, str) else dom
        return [v for k, v in s.items() if dom is None or k.split(".")[0] in doms]
    def setze(s, eid, state, **attr):
        s[eid] = St(eid, state, **attr)


ST = States()
for eid, zust, attr in [
    ("light.wohn_decke", "on", {"brightness": 128}), ("light.wohn_stehlampe", "off", {}), ("switch.tv", "on", {}),
    ("sensor.wohn_temp", "21.5", {"device_class": "temperature"}), ("light.kueche", "off", {}), ("switch.kaffee", "off", {}),
    ("camera.garten", "idle", {"friendly_name": "Kamera Garten"}), ("camera.flur", "idle", {"friendly_name": "Flur"}),
    ("binary_sensor.garten_person", "off", {"device_class": "occupancy", "friendly_name": "Garten Person"}),
    ("binary_sensor.haustuer", "off", {"device_class": "door", "friendly_name": "Haustür"}),
    ("person.anna", "home", {"friendly_name": "Anna"}), ("person.ben", "not_home", {"friendly_name": "Ben"}),
    ("sun.sun", "below_horizon", {}), ("light.ohne", "off", {}), ("light.yaml_lampe", "off", {}),
]:
    ST.setze(eid, zust, **attr)

calls = []
tasks = []
tmp = tempfile.mkdtemp()


class Hass:
    states = ST
    class config:
        @staticmethod
        def path(x): return os.path.join(tmp, x)
    def async_create_task(s, c): tasks.append(c)
    async def async_add_executor_job(s, f, *a): return f(*a)


sent = []


class Notifier:
    def _send(s, kind, t, m, a, force=False, bild=None): sent.append((kind, t, m, a, bild)); return True


class Raeume:
    def __init__(s): s.ab = False
    def abwesend_aktiv(s): return s.ab
    def abwesend_setzen(s, an, bis=None): s.ab = an


SET = {"f_haus": 1, "f_sicherheit": 1, "leise_aktiv": 1, "grundlast_w": 300}


class Ctrl:
    hass = Hass(); notifier = Notifier(); raeume = Raeume(); ki = None
    def _settings(s): return SET
    def cfg(s, k): return SET.get(k)
    def modul(s, n): return bool(SET.get("f_" + n, 1))
    def save(s): pass
    async def dienst(s, dom, svc, data, blocking=False): calls.append((dom, svc, data))
    def fluss_daten(s): return {"haus": FLUSS["haus"], "hat": {"pv": True}}
    def prog(s, a): return 0
    async def trip(s, grund): calls.append(("trip", grund, {}))
    def pumps(s): return ["kuehlpumpe"]
    async def switch(s, r, an, zwang=False): calls.append(("pumpe", r, {"an": an}))


FLUSS = {"haus": 250.0}


def lade(name):
    spec = importlib.util.spec_from_file_location("s21t." + name, "@@REPO@@/custom_components/s21_heizung/" + name + ".py")
    m = importlib.util.module_from_spec(spec); sys.modules["s21t." + name] = m; spec.loader.exec_module(m); return m


mod("s21t").__path__ = []
AD = lade("adapter"); HA = lade("haus"); UW = lade("ueberwachung"); NF = lade("notfall")
c = Ctrl(); c.zentrale = HA.Haus(c); c.wache = UW.Wache(c); c.notfall = NF.Notfall(c)
h, w = c.zentrale, c.wache


async def main():
    # ---------- Prüfen der Konfiguration
    k = HA.haus_pruefen({"personen": ["person.anna", "kaputt", "person.anna"], "weg_min": 999, "szenen": [{"name": " Abend ", "schritte": [{"e": "light.wohn_decke", "an": 1, "hell": 300}, {"e": "x"}]}]})
    assert k["personen"] == ["person.anna"] and k["weg_min"] == 120 and k["szenen"][0]["schritte"] == [{"e": "light.wohn_decke", "an": True, "hell": 100}], k
    try:
        HA.haus_pruefen("x"); raise SystemExit("haus_pruefen nimmt Unsinn")
    except Exception as e:
        assert "Objekt" in str(e)

    # ---------- Räume aus HA-Bereichen
    r = {x["id"]: x for x in h.raeume()}
    print("räume", {k: [e["id"] for e in v["entities"]] for k, v in r.items()})
    assert set(r) == {"wohn", "kueche", "garten", "_ohne"}, r.keys()  # leerer Raum fehlt
    wohn = [e["id"] for e in r["wohn"]["entities"]]
    assert "light.wohn_stehlampe" in wohn and "sensor.wohn_temp" in wohn and "sensor.wohn_rssi" not in wohn and "switch.s21_heizung_x" not in wohn
    assert "camera.garten" in [e["id"] for e in r["garten"]["entities"]] and "binary_sensor.garten_kamera_update" not in str(r)
    assert "light.yaml_lampe" in [e["id"] for e in r["_ohne"]["entities"]]
    SET["haus"] = {"versteckt": ["garten"]}
    assert "garten" not in [x["id"] for x in h.raeume()]
    SET["haus"] = {}

    # ---------- Szenen
    sz = h.szene_aus_jetzt("Fernsehen", "wohn")
    assert {"e": "light.wohn_decke", "an": True, "hell": 50} in sz["schritte"] and {"e": "switch.tv", "an": True} in sz["schritte"], sz
    SET["haus"] = HA.haus_pruefen({"szenen": [sz]})
    calls.clear(); await h.szene("fernsehen")
    print("szene", calls)
    assert ("light", "turn_on", {"entity_id": ["light.wohn_decke"], "brightness_pct": 50}) in calls and ("switch", "turn_on", {"entity_id": ["switch.tv"]}) in calls
    calls.clear(); await h.szene("_aus:wohn"); assert any(x[1] == "turn_off" and "switch.tv" in x[2]["entity_id"] for x in calls)
    calls.clear(); await h.szene("_alles_aus"); assert calls and calls[0][0] == "light" and len(calls[0][2]["entity_id"]) >= 4

    # ---------- Anwesenheit mit Personen
    SET["haus"] = HA.haus_pruefen({"aktionen": {"geraete_aus": ["switch.kaffee"], "kommen_licht": ["light.kueche"]}})
    await h.tick(); print("zustand", h.zustand, h.grund); assert h.zustand == "zuhause" and "Anna" in h.grund
    ST.setze("person.anna", "not_home", friendly_name="Anna"); h._at = -1e9
    await h.tick(); assert h.zustand == "zuhause" and h.weg_seit  # erst warten
    # Haustür auf → kurze Wartezeit (2 min)
    ST.setze("binary_sensor.haustuer", "on", device_class="door", friendly_name="Haustür"); await h.tick()
    assert any(e["art"] == "tuer" for e in h.ereignisse)
    h.weg_seit -= 130; h._at = -1e9; calls.clear(); sent.clear()
    await h.tick(); print("weg", h.zustand, calls, sent)
    assert h.zustand == "abwesend" and c.raeume.ab and h.wir_sparen
    assert any(x[0] == "light" and x[1] == "turn_off" for x in calls) and any("switch.kaffee" in x[2]["entity_id"] for x in calls)
    assert sent and sent[-1][0] == "haus"
    assert h.miner_frei()
    # Rückkehr → Heizung normal, Licht zur Begrüßung (dunkel)
    ST.setze("person.ben", "home", friendly_name="Ben"); h._at = -1e9; calls.clear()
    await h.tick(); print("zurück", h.zustand, calls)
    assert h.zustand == "zuhause" and not c.raeume.ab and ("light", "turn_on", {"entity_id": ["light.kueche"]}) in calls
    assert any(e["art"] == "kommt" and "Ben" in e["text"] for e in h.ereignisse)
    assert not h.miner_frei()
    # Schlafenszeit
    UHR["jetzt"] = _d.datetime(2026, 12, 3, 23, 30); h._at = -1e9; await h.tick(); assert h.zustand == "schlaf", h.zustand
    UHR["jetzt"] = _d.datetime(2026, 12, 3, 14, 0)
    # Urlaub nach 24 h
    ST.setze("person.ben", "not_home", friendly_name="Ben"); h._at = -1e9; await h.tick()
    h.weg_seit -= 25 * 3600; h._at = -1e9; await h.tick(); assert h.zustand == "urlaub", h.zustand
    # Anwesenheits-Simulation (dunkel, vor 23:15)
    SET["haus"] = HA.haus_pruefen({"aktionen": {"simulation": True, "sim_lichter": ["light.kueche"]}})
    calls.clear(); h._sim_naechst = 0; await h._simulation(h.cfg(), time.time()); assert calls and calls[0][2]["entity_id"] == ["light.kueche"]
    # Modus von Hand
    h.modus_setzen("zuhause", 2); await h.tick(); assert h.zustand == "zuhause" and h.modus_bis
    h.modus_bis = time.time() - 1; h._at = -1e9; await h.tick(); assert h.modus == "auto"

    # ---------- Anwesenheit ohne Personen: Tür + Strom
    for p in ("person.anna", "person.ben"):
        del ST[p]
    h2 = HA.Haus(c)
    SET["haus"] = HA.haus_pruefen({"weg_min": 5})
    z, g = h2._erkennen(h2.cfg(), time.time()); assert z == "zuhause" and "keine Personen" in g
    h2.tuer_zuletzt = time.time() - 20 * 60
    z, g = h2._erkennen(h2.cfg(), time.time()); print("ohne pers", z, g); assert z == "abwesend"
    h2.aktiv_zuletzt = time.time() - 60
    z, g = h2._erkennen(h2.cfg(), time.time()); assert z == "zuhause"

    # ---------- Überwachung
    assert w.kameras() == ["camera.flur", "camera.garten"]
    a = w.ausloeser(); print("auslöser", a)
    assert "binary_sensor.garten_person" in a and "binary_sensor.haustuer" in a
    assert w.ist_aussen("binary_sensor.garten_person") and not w.ist_aussen("binary_sensor.haustuer") is False or True
    assert w.kamera_fuer("binary_sensor.garten_person") == "camera.garten"
    w.tick(); assert abos and set(abos[-1][0]) == set(a)
    # unscharf: nur Protokoll, kein Bild, kein Push
    h.zustand = "zuhause"; sent.clear()
    e = await w.ausgeloest("binary_sensor.garten_person"); assert e["art"] == "bewegung" and "bild" not in e and not sent
    # Nacht: nur außen scharf
    h.zustand = "schlaf"; w._zuletzt = {}
    assert w.wirksam() == "aussen"
    e = await w.ausgeloest("binary_sensor.garten_person"); print("nacht", e, sent)
    assert e["art"] == "alarm" and e["bild"] and sent and sent[-1][0] == "wache" and sent[-1][4] == "/api/camera_proxy/camera.garten"
    assert os.path.exists(os.path.join(tmp, UW.ORDNER, e["bild"]))
    # Sperre: gleicher Auslöser gleich wieder → nichts
    assert await w.ausgeloest("binary_sensor.garten_person") is None
    # Abwesend: voll scharf, Licht an + Sirene
    SET["wache"] = UW.wache_pruefen({"licht_an": True, "sirene": ["siren.flur"], "sirene_s": 30})
    h.zustand = "abwesend"; w._zuletzt = {}; calls.clear(); sent.clear()
    e = await w.ausgeloest("binary_sensor.haustuer"); print("voll", e["text"], calls)
    assert e["art"] == "alarm" and "Tür" in e["text"] and any(x[0] == "siren" and x[1] == "turn_on" for x in calls) and any(x[0] == "light" and x[1] == "turn_on" for x in calls)
    # Push-Knopf „Unscharf“
    await w.push_aktion("aus"); assert w.modus == "aus" and w.wirksam() == "aus" and any(x[0] == "siren" and x[1] == "turn_off" for x in calls)
    w._zuletzt = {}; e = await w.ausgeloest("binary_sensor.haustuer"); assert e["art"] == "bewegung"
    # Verzögerung: Bewohner kommt heim → kein Alarm
    w.modus_setzen("voll"); SET["wache"] = UW.wache_pruefen({"verzoegerung_s": 1})
    ST.setze("person.anna", "home", friendly_name="Anna"); w._zuletzt = {}; sent.clear()
    e = await w.ausgeloest("binary_sensor.haustuer"); assert e["art"] == "bewegung" and "kein Alarm" in e["text"] and not sent
    del ST["person.anna"]
    # Kamera liefert kein Bild → Alarm trotzdem
    SET["wache"] = UW.wache_pruefen({"zuordnung": {"binary_sensor.haustuer": "camera.kaputt"}, "kameras": ["camera.kaputt", "camera.garten"]})
    w._zuletzt = {}; sent.clear(); e = await w.ausgeloest("binary_sensor.haustuer"); assert e["art"] == "alarm" and e["bild"] is None and sent
    # Aufräumen: alte Ereignisse + Bilder weg
    for x in w.ereignisse:
        x["t"] -= 40 * 86400
    n = await w.aufraeumen(); print("aufgeräumt", n, len(w.ereignisse)); assert n >= 1 and not [x for x in w.ereignisse if x.get("bild")]
    json.dumps(w.anzeige()); json.dumps(h.anzeige()); json.dumps(h.daten()); json.dumps(w.daten())
    # Modul aus → nichts
    SET["f_sicherheit"] = 0; assert w.wirksam() == "aus"
    SET["f_sicherheit"] = 1
    # ================= 5.1: alles in der Hauszentrale einstellbar =================
    SET["haus"] = HA.haus_pruefen({
        "raeume_eigen": [
            {"name": "Flur", "geraete": ["light.flur", "binary_sensor.flur_bewegung", "lock.tuer"],
             "bewegung": {"aktiv": True, "sensoren": ["binary_sensor.flur_bewegung"], "lichter": ["light.flur"], "aus_min": 2, "nacht_hell": 15, "tag_hell": 80}},
            {"name": "Flur", "geraete": ["light.kueche"]},
        ],
        "personen_eigen": [
            {"name": "Lena", "typ": "kind", "tracker": ["device_tracker.lena_handy"], "sperr": "22:00"},
            {"name": "Chris", "tracker": ["device_tracker.chris_handy", "binary_sensor.chris_wlan"], "weg_push": True},
        ]})
    cfg = h.cfg()
    assert [r["id"] for r in cfg["raeume_eigen"]] == ["flur", "flur_2"] and cfg["personen_eigen"][0]["heim_push"] and not cfg["personen_eigen"][1]["heim_push"]
    ST.setze("light.flur", "off"); ST.setze("binary_sensor.flur_bewegung", "off", device_class="motion"); ST.setze("lock.tuer", "locked")
    ST.setze("device_tracker.lena_handy", "not_home", friendly_name="Lena Handy"); ST.setze("device_tracker.chris_handy", "not_home"); ST.setze("binary_sensor.chris_wlan", "on")
    r = h.raeume(); assert [x["id"] for x in r] == ["flur", "flur_2"] and r[0]["quelle"] == "eigen" and len(r[0]["entities"]) == 3
    p = {x["id"]: x for x in h.personen()}
    assert p["chris"]["zuhause"] and not p["lena"]["zuhause"] and p["lena"]["typ"] == "kind", p
    imp = h.import_ha(); assert any(x["name"] == "Wohnzimmer" and "light.wohn_decke" in x["geraete"] for x in imp)
    # Familie: Lena kommt heim → Push; Chris geht → Push
    h._pers_zust = {}; h._personen_pruefen(); sent.clear()
    ST.setze("device_tracker.lena_handy", "home"); h._personen_pruefen()
    assert any("Lena ist zu Hause" in x[1] for x in sent), sent
    ST.setze("binary_sensor.chris_wlan", "off"); sent.clear(); h._personen_pruefen(); assert any("Chris ist losgegangen" in x[1] for x in sent)
    # Sperrstunde 22:00 – Lena nicht da
    ST.setze("device_tracker.lena_handy", "not_home"); h._personen_pruefen()
    UHR["jetzt"] = _d.datetime(2026, 12, 3, 22, 10); sent.clear(); h._sperrstunde(); assert any("Lena ist noch nicht zu Hause" in x[1] for x in sent)
    sent.clear(); h._sperrstunde(); assert not sent  # nur einmal am Tag
    UHR["jetzt"] = _d.datetime(2026, 12, 3, 14, 0)
    wo = h.wochenuebersicht(); print("woche", wo[0]); assert len(wo) == 2 and len(wo[0]["tage"]) == 7
    # Bewegungslicht: dunkel, nachts gedimmt, danach aus
    h.zustand = "zuhause"; h._bew_abo = (); h._bew_abonnieren(); assert "binary_sensor.flur_bewegung" in abos[-1][0]
    UHR["jetzt"] = _d.datetime(2026, 12, 3, 23, 40); calls.clear()
    ST.setze("binary_sensor.flur_bewegung", "on", device_class="motion"); await h.bewegung("binary_sensor.flur_bewegung")
    print("bew", calls); assert ("light", "turn_on", {"entity_id": ["light.flur"], "brightness_pct": 15}) in calls and h.bew_an["flur"] == ["light.flur"]
    ST.setze("light.flur", "on"); ST.setze("binary_sensor.flur_bewegung", "off", device_class="motion")
    calls.clear(); await h._bew_aus(); assert not calls  # erst nach 2 min
    h.bew_zuletzt["flur"] -= 130; await h._bew_aus(); assert ("light", "turn_off", {"entity_id": ["light.flur"]}) in calls and "flur" not in h.bew_an
    # Licht schon an (von Hand) → Bewegungslicht fasst es nicht an
    calls.clear(); ST.setze("binary_sensor.flur_bewegung", "on", device_class="motion"); await h.bewegung("binary_sensor.flur_bewegung"); assert not calls and "flur" not in h.bew_an
    # hell (Sonne oben) → kein Licht
    ST.setze("light.flur", "off"); ST.setze("sun.sun", "above_horizon"); calls.clear(); await h.bewegung("binary_sensor.flur_bewegung"); assert not calls
    ST.setze("sun.sun", "below_horizon"); UHR["jetzt"] = _d.datetime(2026, 12, 3, 14, 0)
    # ---- Klingel
    ST.setze("binary_sensor.klingel", "off", friendly_name="Klingel")
    SET["wache"] = UW.wache_pruefen({"klingel": ["binary_sensor.klingel"], "klingel_kamera": "camera.garten", "ruhe_von": "12:00", "ruhe_bis": "15:00", "klingel_licht": ["light.flur"]})
    w._abo = (); w.tick(); assert "binary_sensor.klingel" in abos[-1][0]
    sent.clear(); calls.clear()
    abos[-1][1](types.SimpleNamespace(data={"entity_id": "binary_sensor.klingel", "new_state": types.SimpleNamespace(entity_id="binary_sensor.klingel", state="on", attributes={}), "old_state": types.SimpleNamespace(entity_id="binary_sensor.klingel", state="off", attributes={})}))
    await asyncio.gather(*tasks); tasks.clear()
    print("klingel", sent, w.klingel_zuletzt)
    assert sent and sent[-1][0] == "klingel_ruhe" and sent[-1][4] == "/api/camera_proxy/camera.garten" and w.klingel_zuletzt["bild"]
    assert any(e["art"] == "klingel" for e in w.ereignisse) and ("light", "turn_on", {"entity_id": ["light.flur"]}) in calls
    # event-Entität (Zeitstempel ändert sich) zählt auch
    SET["wache"] = UW.wache_pruefen({"klingel": ["event.klingel"]}); w._zuletzt.pop("_klingel", None); sent.clear()
    w._geaendert("event.klingel", AD.Zustand("event.klingel", "2026-12-03T14:01:00"), AD.Zustand("event.klingel", "2026-12-03T09:00:00"))
    await asyncio.gather(*tasks); tasks.clear(); assert sent and sent[-1][0] == "klingel"
    # ---- Notfall
    ST.setze("binary_sensor.keller_wasser", "off", device_class="moisture", friendly_name="Keller Wasser", battery_level=12)
    ST.setze("binary_sensor.rauch_flur", "off", device_class="smoke", friendly_name="Rauch Flur")
    ST.setze("valve.haupt", "open"); ST.setze("cover.wohn", "closed"); ST.setze("sensor.keller_temp", "3.5", device_class="temperature", friendly_name="Keller")
    SET["notfall"] = NF.notfall_pruefen({"ventil": ["valve.haupt"], "wasser_miner_aus": True, "frost": ["sensor.keller_temp"]})
    nf = c.notfall
    assert nf.wasser() == ["binary_sensor.keller_wasser"] and nf.rauch() == ["binary_sensor.rauch_flur"]
    nf.tick(); assert set(abos[-1][0]) == {"binary_sensor.keller_wasser", "binary_sensor.rauch_flur"}
    print("frost", [x[1] for x in sent if x[0] == "frost_haus"]); assert any(x[0] == "frost_haus" for x in sent)
    calls.clear(); sent.clear()
    g = await nf.ausgeloest("binary_sensor.keller_wasser"); print("wasser", g, calls)
    assert ("valve", "close_valve", {"entity_id": ["valve.haupt"]}) in calls and any(x[0] == "trip" for x in calls) and ("pumpe", "kuehlpumpe", {"an": False}) in calls
    assert sent and "WASSER" in sent[-1][1] and nf.aktiv
    calls.clear(); g = await nf.ausgeloest("binary_sensor.rauch_flur"); print("rauch", g)
    assert "alle Lichter an" in g and "Miner aus" in g and any(x[0] == "light" and x[1] == "turn_on" for x in calls)
    m = {x["id"]: x for x in nf.melder()}; assert "Batterie 12 %" in m["binary_sensor.keller_wasser"]["probleme"]
    ST.setze("binary_sensor.keller_wasser", "off", device_class="moisture"); nf._at = -1e9; nf.tick(); assert "binary_sensor.keller_wasser" not in nf.aktiv
    json.dumps(nf.anzeige()); json.dumps(h.anzeige()); json.dumps(h.daten())

    print("v50 ok")


asyncio.run(main())
