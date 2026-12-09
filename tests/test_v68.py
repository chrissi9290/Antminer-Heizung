"""v6.8: Geräte nicht doppelt, bis 5 Speicher/Solaranlagen wählbar, WT-Temperaturen auf der Puffer-Seite."""
import sys, types, importlib
REPO = "@@REPO@@"
pkg = types.ModuleType("hzd"); pkg.__path__ = [REPO + "/custom_components/s21_heizung/geraete"]; sys.modules["hzd"] = pkg
MG = importlib.import_module("hzd.manager")
hm = {"art": "speicher", "treiber": "hoymiles_cloud", "name": "Hoymiles HYS-LV", "sn": "16026000", "benutzer": "a@b.de", "passwort": "x"}
liste = MG.geraete_pruefen([{"art": "speicher", "treiber": "zendure", "name": "Zendure", "host": "192.168.1.102"} if "zendure" in MG.ARTEN["speicher"] else {**hm, "sn": "1"},
                            hm, {**hm, "name": "Hoymiles HYS-LV"}, {**hm, "id": "anders"}])
assert len(liste) == 2, [g["id"] for g in liste]
assert MG.geraete_entdoppeln([{"treiber": "a"}, {"treiber": "a"}]) == [{"treiber": "a"}, {"treiber": "a"}]  # ohne Kennung nichts zusammenlegen
assert len(MG.geraete_entdoppeln([{**hm}, {**hm, "sn": "2"}])) == 2
C = open(REPO + "/custom_components/s21_heizung/const.py", encoding="utf-8").read()
assert '("speicher5_soc"' in C and '"speicher_anzahl": 0.0' in C and '"speicher5_vorzeichen"' in C
I = open(REPO + "/custom_components/s21_heizung/__init__.py", encoding="utf-8").read()
assert "geraete_entdoppeln(s[\"geraete\"])" in I and '("speicher_anzahl", 0, 5)' in I
P = open(REPO + "/custom_components/s21_heizung/frontend/s21-heizung-panel.js", encoding="utf-8").read()
assert P.count('"pv_anlagen", "Wie viele Solaranlagen') == 1 and P.count('["PV-Prognose", "pv_anlagen"') == 0
assert 'this.num("wt_vl")) ? this.num("wt_vl") : wMax' in P and "_spNSichtbar(n)" in P
S = open(REPO + "/custom_components/s21_heizung/frontend/s21-heizung-speicher.js", encoding="utf-8").read()
assert "speicher5_kwh" in S and "geraetSchluessel" in S and "gesehen.has(mm[1])" in S
print("v68 ok")
