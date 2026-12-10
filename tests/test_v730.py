"""7.3.0: Wetter-Aktionen, Simulations-Bilanz, Warum mit Ändern-Ziel, Nacht-Sicherung, Übersetzungen, Einrichtungs-Check."""
import sys, types, json, re, subprocess
REPO = "@@REPO@@"
BASE = REPO + "/custom_components/s21_heizung"
sys.path.insert(0, BASE)
import wetteraktion as WA  # noqa: E402

# ---------------- Wetter
w = [{"id": "a", "stufe": "moderate", "art": "STURMBÖEN", "titel": "Amtliche WARNUNG vor STURMBÖEN"},
     {"id": "b", "stufe": "minor", "art": "FROST", "titel": "Frost"},
     {"id": "c", "stufe": "severe", "art": "HITZE", "titel": "Starke Hitze"},
     {"id": "d", "stufe": "severe", "art": "NEBEL", "titel": "Nebel"}]
cfg = {"wetter_aktion_ab": "moderate", "wetter_sturm_hoch": "cover.raff_sued, cover.raff_west light.x", "wetter_hitze_zu": "cover.wohn"}
m = WA.planen(w, cfg, set())
arten = {x["art"]: x for x in m}
assert set(arten) == {"sturm", "hitze"}, arten  # Frost nur „minor“, Nebel unbekannt
assert arten["sturm"]["auf"] == ["cover.raff_sued", "cover.raff_west"] and "2 Rollläden" in arten["sturm"]["text"]
assert arten["hitze"]["zu"] == ["cover.wohn"] and arten["hitze"]["titel"].startswith("🥵")
assert WA.planen(w, cfg, {"a", "c"}) == []
assert [x["art"] for x in WA.planen(w, dict(cfg, wetter_aktion_ab="minor"), set())].count("frost") == 1
print("wetter ok")

# ---------------- Simulations-Bilanz
import beobachten as BO  # noqa: E402
BO.STATE["bilanz"] = {}
BO.STATE["aktiv"] = True
BO.plan_merken("2026-12-09", 1.0); BO.plan_merken("2026-12-09", 2.0); BO.plan_merken("2026-12-10", 0.5)
BO.merken("switch.turn_on switch.x")
b = BO.bilanz()
assert b["tage"]["2026-12-09"]["eur"] == 1.5 and b["summe"] == 2.0 and b["tage_n"] == 2 and b["aktionen"] >= 1, b
d = BO.daten(); BO.STATE["bilanz"] = {}; BO.laden(d); assert BO.bilanz()["summe"] == 2.0
BO.STATE["aktiv"] = False
print("beobachten ok")

# ---------------- Warum: Speicher/Räume mit Ändern-Ziel
pkg = types.ModuleType("hzw"); pkg.__path__ = [BASE]; sys.modules["hzw"] = pkg
src = open(BASE + "/warum.py").read()
assert '"wo": {"view": "speicher"' in src and '"wo": {"view": "raeume"' in src
ns = {}
code = src.split("def _energie_punkte", 1)[1]
exec("from typing import Any\n" + "def _de(x, n=0, e=''):\n    return (f'{x:.{n}f}'.replace('.', ',') + (f' {e}' if e else '')).strip()\n" + "def _energie_punkte" + code, ns)
class GM:
    ausfall = False; p14a = None; notfall = False
    def anzeige(s): return {"geraete": [{"art": "speicher", "name": "Zendure", "werte": {"soc": 55}, "steuern": False, "aktion": "", "fehler": ""}], "aktion": "normal", "konflikt": None, "spitze_grenze": 3000}
class RR:
    def anzeige(s): return {"liste": [{"name": "Fynn", "fenster": True, "fenster_vermutet": True, "grund": "Fenster offen? (Temperatursturz, 10 °C)", "ist": 22, "soll": 10}]}
c = types.SimpleNamespace(geraete=GM(), eplan=None, raeume=RR())
p = ns["_energie_punkte"](c)
sp = next(x for x in p if x["geraet"] == "🔋 Speicher"); ra = next(x for x in p if x["geraet"] == "🌡️ Räume")
assert any("regelt sich selbst" in g for g in sp["gruende"]) and any("Mittagsspitze" in g for g in sp["gruende"]) and sp["wo"]["view"] == "speicher"
assert "War nicht offen" in ra["gruende"][0] and ra["wo"]["view"] == "raeume"
print("warum ok")

# ---------------- Nacht-Sicherung, Push-Test, Selbsttest-Felder
init = open(BASE + "/__init__.py").read()
assert "async def _nacht_sicherung" in init and "hour=3, minute=17" in init and "NACHT_BEHALTEN = 14" in init and "def ws_push_test" in init
st = open(BASE + "/selbsttest.py").read()
assert '"fix"' in st and '"ampel"' in st and "eingefroren" in st and "mitten in der Nacht" in st
sys.path.insert(0, BASE)
txt = st.split("def _fix", 1)[1].split("\ndef ", 1)[0]
ns2 = {"Any": object}
exec("def _fix" + txt, ns2)
assert ns2["_fix"]("Prognose", "")["view"] == "solar" and ns2["_fix"]("Sensoren", "")["tab"] == "sensoren" and ns2["_fix"]("Push", "")["tab"] == "werte"
print("check ok")

# ---------------- Übersetzungen
for lang in ("en", "nl", "fr", "es"):
    js = open(BASE + f"/frontend/s21-heizung-{lang}.js").read()
    for k in ("☀️ Heute", "Autarkie-Uhr", "Jetzt beheben", "War nicht offen", "Energie auf einen Blick", "Mining-Abwärme-Bilanz"):
        assert json.dumps(k, ensure_ascii=False) + ":" in js, (lang, k)
    r = subprocess.run(["node", "--check", "--input-type=module"], input=js, capture_output=True, text=True)
    assert r.returncode == 0, (lang, r.stderr)
print("v730 ok")
