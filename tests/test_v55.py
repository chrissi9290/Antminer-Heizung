"""v5.5: Akku-Gesundheit, Kalender, Datenarchiv, PV-Profil/Trend."""
import importlib.util, sys, types, tempfile, pathlib, time
from datetime import datetime, timedelta, timezone
REPO = "@@REPO@@"
try:
    import voluptuous  # noqa: F401
except ImportError:
    v = types.ModuleType("voluptuous")
    class Invalid(Exception): pass
    v.Invalid = Invalid
    sys.modules["voluptuous"] = v

def lade(name):
    spec = importlib.util.spec_from_file_location(name, f"{REPO}/custom_components/s21_heizung/{name}.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

# ---------------- Akku: 10 kWh, 90 % Wirkungsgrad auf AC-Seite
A = lade("akku")
sp = A.Speicher()
t = 0.0
soc = 20.0
for _zyklus in range(3):
    # laden mit 2000 W: Akku nimmt 1900 W netto auf (Ladeverlust 5 %)
    while soc < 90:
        t += 30; soc += 1900 * 30 / 3600 / 10000 * 100
        sp.tick(2000, soc, 30, t, "2026-12")
    # entladen mit 1500 W AC: Akku gibt 1580 W ab
    while soc > 20:
        t += 30; soc -= 1580 * 30 / 3600 / 10000 * 100
        sp.tick(-1500, soc, 30, t, "2026-12")
sp.tick(0, soc, 30, t + 30, "2026-12"); sp.tick(0, soc, 700, t + 730, "2026-12")
a = sp.auswertung(10.0, t)
assert a["kap_kwh"] and 9.6 < a["kap_kwh"] < 10.3, a
assert 85 <= a["wirkungsgrad"] <= 95 and 1.8 < a["zyklen"] < 2.4 and a["status"] == "gut", a
assert sp.auswertung(8.0, t)["status"] == "pruefen"
assert A.Speicher(sp.daten()).auswertung(10.0, t)["kap_kwh"] == a["kap_kwh"]
print("akku", a["kap_kwh"], a["wirkungsgrad"], a["zyklen"])

# ---------------- Kalender
K = lade("kalender")
cfg = K.kalender_pruefen({"aktiv": True, "kalender": ["calendar.familie", "Kalender"]})
assert cfg["kalender"] == ["calendar.familie"] and len(cfg["regeln"]) == 3
jetzt = datetime(2026, 12, 4, 10, 0, tzinfo=timezone.utc)
res = {"calendar.familie": {"events": [
    {"summary": "Urlaub Ostsee", "start": "2026-12-04", "end": "2026-12-10"},
    {"summary": "Besuch Oma", "start": (jetzt + timedelta(hours=1)).isoformat(), "end": (jetzt + timedelta(hours=5)).isoformat(), "description": "Gäste"},
    {"summary": "Zahnarzt", "start": jetzt.isoformat(), "end": (jetzt + timedelta(hours=1)).isoformat()},
]}}
class C:  # minimaler Controller
    def __init__(s): s.st = {"kalender": cfg}
    def _settings(s): return s.st
kal = K.Kalender(C())
kal.termine = kal.auswerten(res, cfg)
assert [e["aktion"] for e in kal.termine] == ["urlaub", "komfort"], kal.termine
ts = jetzt.timestamp()
assert kal.aktiv(ts, "urlaub") and kal.aktiv(ts, "komfort")  # Gäste: 120 min Vorlauf → schon aktiv
r = {"id": "wohn", "name": "Wohnzimmer", "modus": "auto", "eco": 17, "plan": [{"temp": 21.5}]}
kal.aktiv = lambda t=None, aktion=None, _a=kal.aktiv: _a(ts, aktion)
s, g = kal.anpassen(r, 17.0, "Absenkung", 21.5)
assert s == 21.5 and "Besuch Oma" in g, (s, g)
kal.termine = [e for e in kal.termine if e["aktion"] == "urlaub"]
s, g = kal.anpassen(r, 21.5, "Zeitplan", 21.5)
assert s == 17 and "Urlaub" in g, (s, g)
assert kal.anpassen({**r, "modus": "manuell"}, 21.5, "manuell", 21.5) == (21.5, "manuell")
print("kalender ok")

# ---------------- Archiv
AR = lade("archiv")
assert AR.zahl_de(21.5) == "21,5" and AR.zahl_de(3.0) == "3" and AR.zahl_de(-0.1234) == "-0,123"
tmp = pathlib.Path(tempfile.mkdtemp())
class H:
    class config:
        @staticmethod
        def path(x): return str(tmp / x)
class C2:
    hass = H()
    def _settings(s): return {}
ar = AR.Archiv(C2())
t0 = datetime(2026, 12, 4, 10, 0).astimezone()
ar._schreiben(t0, {"a": 1.5, "b": 2.0})
ar._schreiben(t0 + timedelta(minutes=15), {"a": 1.0})
ar._schreiben(t0 + timedelta(minutes=30), {"a": 1.0, "c": 3.0})  # neue Spalte → neue Datei
d = sorted(x["name"] for x in ar.dateien())
assert d == ["2026-12.csv", "2026-12_2.csv"], d
txt = (tmp / AR.ORDNER / "2026-12.csv").read_text(encoding="utf-8").splitlines()
assert txt[0] == "zeit;a;b" and txt[1].endswith(";1,5;2") and txt[2].endswith(";1;"), txt
assert len(ar.zip_bauen()) > 100
print("archiv ok")

# ---------------- PV: Verschattung und Trend
PV = lade("pvcheck")
stunden = [[0.0, 0.0] for _ in range(24)]
for h in range(8, 18):
    stunden[h] = [10.0 * (0.4 if h in (15, 16) else 0.9), 10.0]
p = PV.profil(stunden)
assert p["profil_schwach"] == [15, 16] and "15–17 Uhr" in p["profil_text"], p
m = PV.monatstrend({"2025-10": [300, 330], "2025-11": [150, 160], "2026-10": [250, 330], "2026-11": [120, 160]})
assert m["trend_pct"] <= -15 and "weniger" in m["trend_text"], m
print("v55 ok")
