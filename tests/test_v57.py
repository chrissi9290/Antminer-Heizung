"""v5.7: ESP-Sensor-Baukasten (Code für alle Bausteine), Display-Code ohne ungültige Zahlen, Einstellungs-Prüfung."""
import json, re, shutil, subprocess, sys, types, importlib.util
REPO = "@@REPO@@"
try:
    import voluptuous  # noqa: F401
except ImportError:
    v = types.ModuleType("voluptuous")
    class Invalid(Exception): pass
    v.Invalid = Invalid
    sys.modules["voluptuous"] = v
spec = importlib.util.spec_from_file_location("display", REPO + "/custom_components/s21_heizung/display.py")
D = importlib.util.module_from_spec(spec); spec.loader.exec_module(D)
r = D.esp_sensoren_pruefen({"liste": [{"name": "Heizraum", "geraet": "Heizraum ESP!", "board": "esp32dev", "teile": [{"typ": "relais", "pin": "GPIO26", "name": "x" * 500}, {"typ": "boese"}]}]})
assert r["liste"][0]["geraet"] == "heizraum-esp" and len(r["liste"][0]["teile"]) == 1 and len(r["liste"][0]["teile"][0]["name"]) == 120
try:
    D.esp_sensoren_pruefen({"liste": [{"teile": [{"typ": "relais", "pin": "Pin 5"}]}]}); assert False
except Exception as e:
    assert "Pin" in str(e)
node = shutil.which("node")
if node:
    try:
        import yaml
    except ImportError:
        yaml = None
    for skript in ("esp_check.mjs", "display_check.mjs"):
        p = subprocess.run([node, f"{REPO}/tests/{skript}"], capture_output=True, text=True, timeout=120)
        assert p.returncode == 0, p.stderr[-2000:]
        out = json.loads(p.stdout)
        for k, txt in out.items():
            bad = re.findall(r"(?<![\w.%])\d+f\b", txt)
            assert not bad, (skript, k, bad[:5])
            if yaml:
                class L(yaml.SafeLoader): pass
                L.add_constructor("!secret", lambda l, n: "SECRET")
                yaml.load(txt, Loader=L)
    print("esp + display yaml ok")
print("v57 ok")
