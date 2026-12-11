"""7.4.0: Zeitleiste, Testprotokoll, Fehlerbericht, Lern-Bericht, mehrere Häuser in der App, Zählerstand per Foto."""
import sys, subprocess, types
REPO = "@@REPO@@"
BASE = REPO + "/custom_components/s21_heizung"
sys.path.insert(0, BASE)
import ereignisse as ER, lernbericht as LB  # noqa: E402

ER.laden({})
ER.merken("schalten", "Pumpe: an", "switch.turn_on", jetzt=1000)
ER.merken("schalten", "Pumpe: an", "switch.turn_on", jetzt=1300)   # zusammengefasst
ER.merken("schalten", "Pumpe: an", "switch.turn_on", jetzt=2000)   # > 10 min nach dem letzten → neu
ER.merken("energie", "Zendure: laden bis 90 %", "", "speicher_modus", jetzt=2100)
l = ER.liste(24, jetzt=2200)
assert [e["n"] for e in l if e["art"] == "schalten"] == [1, 2], l
assert ER.liste(24, "energie", jetzt=2200)[0]["text"].startswith("Zendure")
ER.ausgeloest("app")
tp = ER.testprotokoll()
z = {x["key"]: x for x in tp["zeilen"]}
assert z["speicher_modus"]["zuletzt"] == 2100 and z["app"]["zuletzt"] and z["push"]["zuletzt"] is None
ER.test_setzen("speicher_modus", "ok", "klappt mit Zendure"); ER.test_setzen("app", "fehler")
tp = ER.testprotokoll(); assert tp["ok"] == 1 and tp["fehler"] == 1
d = ER.daten(); ER.laden({}); ER.laden(d)
assert ER.testprotokoll()["ok"] == 1 and len(ER.STATE["log"]) == len(d["log"])
print("ereignisse ok")

wg, lad, ent = LB.speicher_wirkungsgrad({"a": {"t": [0, 0, 0, 30, 25]}, "b": {"h": {"1": [0, 0, 0, 0, 2.0], "12": [5, 0, 0, 3.0, 0]}}})
assert abs(wg - 27 / 33) < 1e-9 and lad == 33
assert LB.speicher_wirkungsgrad({"a": {"t": [0, 0, 0, 5, 4]}})[0] is None
abw, n = LB.prognose_treue({"a": {"t": [11, 0, 0, 0, 0]}, "b": {"t": [9, 0, 0, 0, 0]}, "c": {"t": [12, 0, 0, 0, 0]}}, {"a": 10, "b": 10, "c": 10})
assert n == 3 and abw == 10
# bericht() mit fast leerem Controller darf nicht abstürzen
class C:
    def cfg(self, k): return None
r = LB.bericht(C()); assert r["punkte"] == []
print("lernbericht ok")

F = BASE + "/frontend/"
app = open(F + "app.html").read()
for x in ("hz_app_haeuser", "Langlebiges Zugriffstoken", "hausWaehlen", "aktion: \"app\""):
    assert x in app, x
js = """
import { hhKandidaten } from '%s/frontend/s21-heizung-haushalt.js';
const a = hhKandidaten('Zähler 0 1 2 3 4 5\\n 7', 12300); if (a[0] !== 12345) throw 'a ' + a;
const b = hhKandidaten('kWh 4711,5 99', 4700); if (b[0] !== 4711.5) throw 'b ' + b;
const c = hhKandidaten('', 10); if (c.length) throw 'c';
const d = hhKandidaten('123 98765', null); if (d[0] !== 12398765 || !d.includes(98765)) throw 'd ' + d;
console.log('js ok');
""" % BASE
open("@@TMP@@/t740.mjs", "w").write(js)
r = subprocess.run(["node", "@@TMP@@/t740.mjs"], capture_output=True, text=True)
assert r.returncode == 0 and "js ok" in r.stdout, r.stderr + r.stdout
lb = open(F + "s21-heizung-logbuch.js").read()
assert "aktion: \"fehlerbericht\"" in lb and "aktion: \"lernbericht\"" in lb
init = open(BASE + "/__init__.py").read()
assert "def ws_ereignisse" in init and "_schwaerzen" in init
print("v740 ok")
