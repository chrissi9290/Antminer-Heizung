"""v5.4: Display-Baukasten (Layout + ESPHome-Code für alle Display-Typen) und Einstellungs-Prüfung."""
import json, re, shutil, subprocess, sys, types
REPO = "@@REPO@@"
sys.path.insert(0, REPO + "/custom_components")
# voluptuous wird gebraucht – falls nicht installiert, minimaler Ersatz
try:
    import voluptuous  # noqa: F401
except ImportError:
    v = types.ModuleType("voluptuous")
    class Invalid(Exception): pass
    v.Invalid = Invalid
    sys.modules["voluptuous"] = v
import importlib.util
spec = importlib.util.spec_from_file_location("display", REPO + "/custom_components/s21_heizung/display.py")
D = importlib.util.module_from_spec(spec); spec.loader.exec_module(D)

r = D.displays_pruefen({"liste": [{"name": "Küche", "geraet": "Küche Display!", "typ": "ili9341", "board": "esp32dev", "taste": "gpio0", "pins": {"sda": "GPIO21", "foo": "x"},
                                   "seiten": [{"name": "A", "bloecke": [{"typ": "gross", "ent": "sensor.a", "nk": 9, "breite": "halb"}, {"typ": "quatsch"}]}]}]})
d = r["liste"][0]
assert d["geraet"] == "k-che-display" and d["taste"] == "GPIO0" and d["pins"] == {"sda": "GPIO21"}, d
assert d["seiten"][0]["bloecke"][0]["nk"] == 3 and d["seiten"][0]["bloecke"][1]["typ"] == "wert"
try:
    D.displays_pruefen({"liste": [{"seiten": [{"bloecke": [{"typ": "wert", "ent": "kein entity"}]}]}]}); assert False
except Exception as e:
    assert "Entität" in str(e)
assert D.nav_pruefen(["overview", "heizopt", "overview", "Böse!"]) == ["overview", "heizopt"]

node = shutil.which("node")
if node:
    p = subprocess.run([node, REPO + "/tests/display_check.mjs"], capture_output=True, text=True, timeout=120)
    assert p.returncode == 0, p.stderr[-2000:]
    out = json.loads(p.stdout)
    try:
        import yaml
    except ImportError:
        yaml = None
    if yaml:
        class L(yaml.SafeLoader): pass
        L.add_constructor("!secret", lambda l, n: "SECRET")
        for k, txt in out.items():
            y = yaml.load(txt, Loader=L)
            assert re.match(r"^[a-z0-9-]+$", y["esphome"]["name"])
            for pg in y["display"][0]["pages"]:
                lam = pg["lambda"]
                assert lam.count("{") == lam.count("}") and lam.count("(") == lam.count(")"), k
            for f in y["font"]:
                g = f["glyphs"][0]
                assert len(g) == len(set(g)), (k, "doppelte Glyphen")
    print("display yaml", len(out))
print("v53 ok")

# Home Assistant nutzt "id" als Nachrichten-Nummer – kein Websocket-Befehl darf ein eigenes Feld "id" haben
import glob
src = open(REPO + "/custom_components/s21_heizung/__init__.py", encoding="utf-8").read()
assert not re.search(r'vol\.(Optional|Required)\("id"', src), "Websocket-Feld 'id' verboten"
for f in glob.glob(REPO + "/custom_components/s21_heizung/frontend/*.js"):
    js = open(f, encoding="utf-8").read()
    assert not re.search(r'callWS\(\{[^}]*[{,]\s*id:', js), f
    assert not re.search(r'Laden\("[a-z_]+",\s*\{\s*id:', js), f
print("ws-id ok")
