"""7.0.2: kein Umladen zwischen Speichern."""
import asyncio, sys, types, importlib, time
REPO = "@@REPO@@"
pkg = types.ModuleType("hzf"); pkg.__path__ = [REPO + "/custom_components/s21_heizung/geraete"]; sys.modules["hzf"] = pkg
MG = importlib.import_module("hzf.manager")
K = MG.kreuz_schutz
# Hoymiles lädt 1190 W, Netz-Regelung will 2050 W aus dem Zendure → nur 860 W fürs Haus
assert K(2050, [1190]) == 860
assert K(1000, [1500]) == 0                   # Haus braucht weniger, als der andere lädt → gar nicht entladen
assert K(-2000, [-800]) == -1200              # Überschuss, aber 800 W kommen vom anderen Speicher → nur echter Überschuss
assert K(-500, [-800]) == 0
assert K(800, []) == 800 and K(-800, [300]) == -800 and K(0, [500]) == 0

class T:
    steuerung = "sollwert"; max_lade = 1000.0; max_entlade = 1200.0; wiederholen_s = 0
    def __init__(s): s.gesendet = []
    async def sollwert(s, w): s.gesendet.append(w)
class M:
    steuerung = "modi"; nur_bei_aenderung = True
    def __init__(s): s.modi = []
    async def modus(s, a, z): s.modi.append(a)
async def lauf():
    netz = {"w": 2070.0}
    u = MG.Umgebung(http=lambda: None, netz_w=lambda: netz["w"])
    mg = MG.GeraeteManager(u)
    z = MG.Geraet({"id": "zen", "name": "Zendure", "art": "speicher", "treiber": "zendure", "host": "1.2.3.4", "steuern": True, "min_soc": 10, "kap_kwh": 10, "ziel_netz_w": 20, "prio": 1, "max_lade_w": 1000, "max_entlade_w": 1200}, u)
    z.t = T(); z.werte = {"soc": 44, "akku_w": 0.0}
    h = MG.Geraet({"id": "hm", "name": "Hoymiles", "art": "speicher", "treiber": "zendure", "host": "1.2.3.5", "steuern": True, "min_soc": 10, "kap_kwh": 16}, u)
    h.t = M(); h.werte = {"soc": 44, "akku_w": 1190.0}; h.aktion = "normal"
    mg.geraete = {"zen": z, "hm": h}
    await mg._regeln(z, "normal")
    assert z.t.gesendet[-1] == 860, z.t.gesendet        # 2050 W Bedarf − 1190 W, die der Hoymiles lädt
    # Hoymiles lädt trotz Normal, während Netzbezug → Betriebsart neu senden
    await mg._steuern(h)
    assert h.t.modi == ["normal"] and any("erneut gesendet" in p for p in mg.protokoll)
    h.t.modi.clear(); await mg._steuern(h); assert h.t.modi == []   # nicht sofort wieder
asyncio.run(lauf())
print("v702 ok")

# 7.0.4: Konflikt erkennen + Abhilfe
async def konfl():
    u = MG.Umgebung(http=lambda: None, netz_w=lambda: 19.0)
    mg = MG.GeraeteManager(u)
    z = MG.Geraet({"id": "zen", "name": "Zendure", "art": "speicher", "treiber": "zendure", "host": "1.2.3.4", "steuern": False}, u)
    z.t = T(); z.werte = {"soc": 43, "akku_w": 959.0}
    h = MG.Geraet({"id": "hm", "name": "Hoymiles", "art": "speicher", "treiber": "zendure", "host": "1.2.3.5", "steuern": True}, u)
    h.t = M(); h.werte = {"soc": 40, "akku_w": -3840.0}
    mg.geraete = {"zen": z, "hm": h}
    mg.konflikt_pruefen(1000.0); assert mg.konflikt is None          # erst nach 90 s
    mg.konflikt_pruefen(1100.0)
    k = mg.konflikt; assert k and k["loesung"] == {"steuern": "zen", "name": "Zendure"} and "regelt sich selbst" in k["text"], k
    assert mg.anzeige()["konflikt"] == k
    z.werte["akku_w"] = 0.0; mg.konflikt_pruefen(1200.0); assert mg.konflikt is None
asyncio.run(konfl())
print("v704 ok")
