"""7.2.0: Heute-Karte, Mining-Abwärme-Bilanz, Monatswerte, Geräte „fertig“/Start abfangen, Melder-Sperre, Frontend-Rechenhilfen."""
import asyncio, sys, types, importlib, time, json, subprocess, os
from datetime import datetime, timedelta
REPO = "@@REPO@@"
BASE = REPO + "/custom_components/s21_heizung"
sys.path.insert(0, BASE)
import heute as HT, ersparnis as ER  # noqa: E402

# ---------------- Heute
fp = {"stunden": [{"t": "2026-12-09T10:00:00+01:00", "w": 2400, "grund": "PV", "preis": 25.0}, {"t": "2026-12-10T10:00:00+01:00", "w": 999}], "voll_um": "2026-12-09T14:00:00+01:00", "kamin_ab": None}
ep = {"stunden": [{"t": "2026-12-09T11:00:00+01:00", "akku": "laden", "akku_grund": "billig", "soc": 80, "preis": 12.0}],
      "akku_bloecke": [{"von": "2026-12-09T11:00:00+01:00", "bis": "2026-12-09T12:00:00+01:00", "aktion": "laden", "grund": "billig"}, {"von": "2026-12-09T12:00:00+01:00", "aktion": "normal"}]}
r = HT.zusammenbauen("2026-12-09", 12, {10: 3000, 11: 4000, 12: 5000, 13: 4500}, {"10": [2.0, 0.1, 0.5, 0.3, 0], "11": [3.0, 0, 1.0, 0.5, 0]}, fp, ep, [{"name": "Wasch"}])
assert r["stunden"][10]["miner_w"] == 2400 and r["stunden"][11]["akku"] == "laden" and r["stunden"][11]["preis"] == 12.0
assert r["pv_prog_bisher"] == 7.0 and r["pv_ist_bisher"] == 5.0 and r["abweichung_pct"] == -29, r
assert r["puffer_voll_um"].startswith("2026-12-09T14") and len(r["akku_bloecke"]) == 1 and r["geraete"]
assert r["beste"][0] >= 12 and 12 in r["beste"] and 13 in r["beste"], r["beste"]
assert HT.beste_stunden([{"h": 1, "pv_prog": 0, "preis": 10}, {"h": 2, "pv_prog": 0, "preis": 40}], 0, 1) == [1]
print("heute ok")

# ---------------- Mining-Abwärme-Bilanz + Monate
cfg = {"strompreis": 0.30, "einspeiseverguetung": 0.08, "oelpreis": 1.0, "oel_kwh_liter": 10, "kesselwirkungsgrad": 80}
tage = {"2026-12-08": {"s": {"netz>miner": 10, "pv>miner": 5}, "w": {"miner": 13.5}}, "2026-12-09": {"s": {"netz>miner": 2}, "w": {"miner": 1.8}}}
mm = ER.miner_monate(tage, [{"d": "2026-12-01", "sats": 9999, "eur": 9}, {"d": "2026-12-08", "sats": 5000, "eur": 4.0}], cfg)
assert len(mm) == 1 and mm[0]["sats"] == 5000 and mm[0]["strom_kwh"] == 17
m = mm[0]
assert abs(m["strom_eur"] - (12 * 0.3 + 5 * 0.08)) < 0.01 and abs(m["oel_eur"] - 15.3 * 0.125) < 0.01 and abs(m["oel_liter"] - 15.3 * 0.125) < 0.05
assert abs(m["ergebnis_eur"] - (4 + 15.3 * 0.125 - 4.0)) < 0.02
g = ER.berechnen({"2026-11-30": {"s": {"pv>haus": 1}}, "2026-12-01": {"s": {"pv>haus": 2}}}, cfg)
assert g["monate"]["2026-11"]["solar"] == 0.3 and g["monate"]["2026-12"]["gesamt"] == 0.6
print("mining/monate ok")

# ---------------- Geräte: fertig + Start abfangen
pkg_ha = types.ModuleType("homeassistant"); util = types.ModuleType("homeassistant.util"); dtm = types.ModuleType("homeassistant.util.dt")
JETZT = [datetime(2026, 12, 9, 8, 0)]
dtm.now = lambda: JETZT[0]; util.dt = dtm
sys.modules.update({"homeassistant": pkg_ha, "homeassistant.util": util, "homeassistant.util.dt": dtm})
import sparen as SP  # noqa: E402
gcfg = SP.sparen_pruefen({"geraete": [{"name": "Wasch", "steckdose": "switch.wasch", "leistung": "sensor.wasch_w", "kwh": 1.5, "dauer_h": 2, "bis": "18:00", "abfangen": True}]})["geraete"][0]
assert gcfg["abfangen"] and gcfg["fertig_push"] and gcfg["an_w"] == 20
class St:
    def __init__(s, v): s.state = str(v)
W = {"v": 0.0}
push, dienste = [], []
class N:
    def _send(s, kind, t, m, a, force=False): push.append(t)
class C:
    notifier = N()
    preise = {}
    def _settings(s): return {"sparen": {"geraete": [dict(gcfg)]}}
    def cfg(s, k): return {"einspeiseverguetung": 0.08, "strompreis": 0.3}.get(k)
    async def dienst(s, dom, srv, data, blocking=False): dienste.append((dom, srv, data["entity_id"]))
    def save(s): pass
    hass = types.SimpleNamespace(states=types.SimpleNamespace(get=lambda e: St(W["v"])))
c = C()
sp = SP.Sparen.__new__(SP.Sparen); SP.Sparen.__init__(sp, c)
# beste Zeit: um 12 Uhr Sonne → spart; abfangen
sp.beste_zeit = lambda g, ab=None: {"start": "2026-12-09T12:00:00", "start_txt": "12:00", "spart": 0.30, "warum": "Sonne", "fertig": "14:00", "eur": 0.1, "jetzt_eur": 0.4}
sp._jetzt = lambda: JETZT[0]
async def lauf():
    W["v"] = 1800
    await sp._beobachten()
    assert ("switch", "turn_off", "switch.wasch") in dienste and sp.jobs["wasch"]["status"] == "wartet" and "wartet bis 12:00" in push[-1], (dienste, push)
    # ohne Abfangen: läuft frei → fertig nach 10 min Ruhe
    sp.jobs.clear(); sp._abbruch["wasch"] = time.time()  # gerade abgebrochen → nicht erneut abfangen
    W["v"] = 2000
    await sp._beobachten()
    assert "wasch" in sp.laeufe
    sp.laeufe["wasch"]["seit"] -= 3600; sp.laeufe["wasch"]["t"] -= 60
    await sp._beobachten()
    W["v"] = 1
    await sp._beobachten()
    sp.laeufe["wasch"]["still"] -= 700
    await sp._beobachten()
    assert "wasch" not in sp.laeufe and push[-1] == "✅ Wasch ist fertig", push
asyncio.run(lauf())
print("geraete ok")

# ---------------- Melder: Rauch sperrt Wärmepumpe/Wallbox
pkg = types.ModuleType("hzg"); pkg.__path__ = [BASE + "/geraete"]; sys.modules["hzg"] = pkg
MG = importlib.import_module("hzg.manager")
m = MG.GeraeteManager(MG.Umgebung(http=lambda: None))
assert m.p14a_auto_budget() is None
m.notfall = True
assert m.p14a_auto_budget() == 0.0
src = open(BASE + "/notfall.py").read()
assert "rauch_geraete_aus" in src and "an_alle" in src
assert "def an_alle" in open(BASE + "/__init__.py").read()
print("notfall ok")

# ---------------- Frontend-Rechenhilfen (Node)
js = """
import { stundeAutarkie, netzfreiStrecken, wocheSummen } from '%s/frontend/s21-heizung-heute.js';
const a = stundeAutarkie([2, 0, 0.5, 0.5, 0]); if (a !== 1) throw 'a1 ' + a;
const b = stundeAutarkie([0, 1, 0, 0, 0]); if (b !== 0) throw 'b ' + b;
if (stundeAutarkie([0, 0, 0, 0, 0]) !== null) throw 'leer';
const t = {"2026-12-08": {h: {"20": [0,0,0,0,0.4], "21": [0,0,0,0,0.4], "22": [0,0.5,0,0,0]}}, "2026-12-09": {h: {"0": [0,0,0,0,0.3], "1": [0,0,0,0,0.3], "2": [0,0,0,0,0.3]}}};
const s = netzfreiStrecken(t, "2026-12-09", 2); if (s.lang !== 3 || s.aktuell !== 3) throw 'strecke ' + JSON.stringify(s);
const w = wocheSummen({"2026-12-08": {t: [10, 2, 3, 1, 1]}, "2026-12-01": {t: [5,5,0,0,0]}}, {"2026-12-08": {gesamt: 2}}, "2026-12-07", "2026-12-09");
if (w.n !== 1 || w.eur !== 2 || Math.round(w.autarkie) !== 78) throw 'woche ' + JSON.stringify(w);
console.log('js ok');
""" % BASE
open("@@TMP@@/t720.mjs", "w").write(js)
r = subprocess.run(["node", "@@TMP@@/t720.mjs"], capture_output=True, text=True)
assert r.returncode == 0 and "js ok" in r.stdout, r.stderr + r.stdout
for f in ("s21-heizung-heute.js", "s21-heizung-card.js", "app.html"):
    assert os.path.exists(BASE + "/frontend/" + f)
assert "energiezentrale-energie-card" in open(BASE + "/frontend/s21-heizung-card.js").read()
print("v720 ok")
