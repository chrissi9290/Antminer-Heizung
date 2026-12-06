"""v6.4: Effizienz – Grundlast, Autarkie-Ziel, Was wäre wenn."""
import sys, types, importlib.util
from datetime import datetime
REPO = "@@REPO@@"
pkg = types.ModuleType("s21p"); pkg.__path__ = [REPO + "/custom_components/s21_heizung"]; sys.modules["s21p"] = pkg
def lade(n):
    spec = importlib.util.spec_from_file_location("s21p." + n, f"{REPO}/custom_components/s21_heizung/{n}.py"); m = importlib.util.module_from_spec(spec); sys.modules["s21p." + n] = m; spec.loader.exec_module(m); return m
lade("speicherrechner"); E = lade("effizienz")
assert E.grundlast_wert([100] * 10) is None
assert E.grundlast_wert([100] * 30 + [900] * 10) == 100
g = E.Grundlast()
for m in range(0, 240):
    g.tick(datetime(2026, 12, 6, 1 + m // 60, m % 60), 120 + (500 if m % 17 == 0 else 0), {"NAS": 25.0})
g.tick(datetime(2026, 12, 6, 6, 0), 300, {})
assert g.naechte == [["2026-12-06", 120]] and g.geraete["NAS"][0][1] == 25.0, (g.naechte, g.geraete)
a = g.anzeige(0.30)
assert a["w"] == 120 and a["kwh_jahr"] == round(120 * 8.76) and a["geraete"][0]["name"] == "NAS"
g2 = E.Grundlast(); g2.laden(g.daten()); assert g2.naechte == g.naechte
class B:
    def zeitraum(self, art):
        return {"autarkie_pct": {"tag": 30, "monat": 40, "jahr": 65}[art], "quellen": {"netz": 10.0}, "fluesse": {"netz>wp": 6.0, "netz>haus": 3.0, "pv>haus": 9.0}, "tage": 1}
z = E.autarkie_ziel(B(), 70)
assert z["jahr"]["autarkie"] == 65 and z["fehlt_pct"] == 5 and not z["erreicht"] and z["netz_verbraucher"][0]["name"].endswith("Wärmepumpe")
tag = [[max(0.0, 3 - abs(h - 13) * 0.6), 0.5, 0.3 if h > 6 else 0.15] for h in range(24)]
r = E.was_waere(tag * 10, 5, 0.9, 0.08, 30, 5, 10, 15000, 12.0, lambda t: 3.0 + 0.1 * t, 26)
assert r["pv"]["ersparnis_eur"] > 0 and "tarif" in r and abs(r["wp"]["ersparnis_eur"] - (15000 * 0.12 - 15000 / r["wp"]["jaz"] * 0.26)) < 5, r
assert E.heizbedarf_jahr(lambda t: max(0, 15 - t) * 3) > 0 and E.heizbedarf_jahr(lambda t: None) is None
print("v64 ok")
