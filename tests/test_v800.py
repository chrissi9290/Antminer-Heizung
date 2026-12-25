"""8.0.0: Hausverstand (gemeinsamer 48-h-Plan), Spielwiese, Richtwerte, Rezepte, Fehlerdiagnose."""
import json, sys
REPO = "@@REPO@@"
BASE = REPO + "/custom_components/s21_heizung"
sys.path.insert(0, BASE)
import hausverstand as H, hausvergleich as V  # noqa: E402


def tag(preis_nacht=0.20, preis_abend=0.40, pv_mittag=4.0, waerme=1.5, n=48):
    out = []
    for i in range(n):
        h = i % 24
        p = preis_abend if 17 <= h <= 21 else preis_nacht if h < 6 else 0.30
        pv = max(0.0, pv_mittag - abs(h - 12) * 0.8)
        out.append(H.Stunde(t=f"2026-12-{11 + i // 24:02d}T{h:02d}:00:00+01:00", preis=p, pv=pv, haus=0.4, waerme=waerme, aussen=3.0))
    return out


# 1) Der gemeinsame Plan ist nie teurer als „bisher“ oder „nichts tun“ im selben Modell
h = H.Haus(speicher_kwh=10, miner_kw=3.5, wp_kw=2.0, oel_kwh=0.14, einsp=0.08)
st = tag()
p, a, n = H.planen(h, st, 5, 15), H.bisher(h, st, 5, 15), H.nichts_tun(h, st, 5, 15)
assert len(p.stunden) == 48 and p.kosten <= a.kosten + 0.05 and p.kosten <= n.kosten + 0.05, (p.kosten, a.kosten, n.kosten)
z = H.zusammenfassen(p, a, n)
assert z["vorteil_eur"] == round(a.kosten - p.kosten, 2) and set(z["kosten"]) == {"hausverstand", "bisher", "nichts"}
assert all(0 <= x["soc_pct"] <= 100 for x in p.stunden) and all(x["puffer_t"] <= h.puffer_max_t + 0.01 for x in p.stunden)
print("plan ok", p.kosten, a.kosten, n.kosten)

# 2) Speicher hält für den teuren Abend statt in billigen Stunden zu entladen; laden aus dem Netz, wenn sich der Abstand lohnt
h2 = H.Haus(speicher_kwh=10, eta=0.95, oel_kwh=0.14)
st2 = tag(preis_nacht=0.10, preis_abend=0.60, pv_mittag=0.0, waerme=0.0)
p2 = H.planen(h2, st2, 1, 0)
abend = [x for x in p2.stunden[:24] if 17 <= int(x["t"][11:13]) <= 21]
nacht = [x for x in p2.stunden[:24] if int(x["t"][11:13]) < 6]
assert any(x["akku"] == "laden" for x in nacht), [x["akku"] for x in nacht]
assert sum(x["entladen"] for x in abend) >= 1.9 and all(x["bezug"] < 0.01 for x in abend), abend
assert p2.kosten < H.nichts_tun(h2, st2, 1, 0).kosten
# ohne Netzladen-Erlaubnis gibt es kein Laden aus dem Netz
h3 = H.Haus(speicher_kwh=10, netz_laden=False)
assert all(x["bezug"] < 0.41 or x["akku"] != "laden" or x["laden"] == 0 for x in H.planen(h3, st2, 1, 0).stunden)
print("speicher ok")

# 3) Wärme: billiger Strom + Miner deckt den Bedarf statt Öl; teurer Strom → Öl/Kamin
h4 = H.Haus(speicher_kwh=0, miner_kw=3.0, oel_kwh=0.15)
st4 = [H.Stunde(t=f"2026-12-11T{i:02d}:00", preis=0.05, pv=0, haus=0.3, waerme=2.0) for i in range(24)]
p4 = H.planen(h4, st4, 0, 5)
assert sum(x["oel"] for x in p4.stunden) < 3 and sum(x["miner_kw"] for x in p4.stunden) > 30, p4.kosten
st5 = [H.Stunde(t=f"2026-12-11T{i:02d}:00", preis=0.45, pv=0, haus=0.3, waerme=2.0) for i in range(24)]
p5 = H.planen(h4, st5, 0, 5)
assert sum(x["miner_kw"] for x in p5.stunden) < 1 and sum(x["oel"] for x in p5.stunden) > 40
# mit Mining-Ertrag lohnt der Miner auch bei teurerem Strom
h6 = H.Haus(speicher_kwh=0, miner_kw=3.0, oel_kwh=0.15, mining_eur_kwh=0.40)
assert sum(x["miner_kw"] for x in H.planen(h6, st5, 0, 5).stunden) > 30
assert H.erklaeren(p5, h4) and "Miner bleibt" in " ".join(H.erklaeren(p5, h4))
print("waerme ok")

# 4) Spielwiese: größerer Speicher spart bei Preisunterschieden, rollend über mehrere Tage
h7 = H.Haus(speicher_kwh=5, eta=0.95)
lang = tag(preis_nacht=0.10, preis_abend=0.50, pv_mittag=6, waerme=0, n=24 * 5)
a7 = H.rollend(h7, lang, 2.5, 0)
b7 = H.rollend(H.szenario(h7, {"speicher_kwh": 15}), H.stunden_anpassen(lang, {}), 2.5, 0)
h7b = H.szenario(h7, {"speicher_kwh": 15})
ka7, kb7 = H.vergleichskosten(h7, a7, lang, 2.5, 0), H.vergleichskosten(h7b, b7, lang, 2.5, 0)
assert len(a7.stunden) == 120 and kb7 < ka7, (ka7, kb7)
c7 = H.rollend(h7, H.stunden_anpassen(lang, {"pv_faktor": 2.0}), 2.5, 0)
assert H.vergleichskosten(h7, c7, lang, 2.5, 0) < ka7
assert H.stunden_anpassen(lang, {"preis_fest": 0.3})[0].preis == 0.3
assert H.szenario(h7, {"puffer_liter": 2000}).puffer_kwh_k > h7.puffer_kwh_k
print("spielwiese ok")

# 5) Richtwerte
rw = V.richtwerte({"autarkie_pct": 70, "eigenverbrauch_pct": 30, "hat_speicher": True, "grundlast_w": 420, "pv_kwh_30": 50, "pv_soll_30": 100,
                   "modell": {"a": 60, "b": -4}, "wohnflaeche": 140, "jth": 19.5, "jth_nenn": 16, "akku_laden_kwh": 100, "akku_entladen_kwh": 90})
st_ = {x["id"]: x["stufe"] for x in rw}
assert st_ == {"autarkie": "gut", "eigen": "schlecht", "grundlast": "schlecht", "pv": "schlecht", "heizung": st_["heizung"], "miner": "mittel", "akku": "gut"}, st_
hz = next(x for x in rw if x["id"] == "heizung")
assert hz["einheit"] == "kWh/m²·a" and 40 < hz["wert"] < 200, hz
assert V.richtwerte({"modell": {"a": 60, "b": -4}})[0]["stufe"] == "info"
assert V.richtwerte({}) == []
assert V.grundlast_aus_verlauf([[0, 0.2, 0.3]] * 48, 0) == 200
print("richtwerte ok")

# 6) Rezepte: keine Geheimnisse/Anlagendaten, Vorschau, Prüfung
defaults = {"hv_steuern": 0.0, "ep_netzladen": 0.0, "tibber_token": "", "speicher_kwh": 10.0, "a1_kwp1": 0.0, "strompreis": 0.3, "fp_strategie": "regelung", "raeume": {}}
settings = {**defaults, "hv_steuern": 1.0, "tibber_token": "GEHEIM", "speicher_kwh": 15.0, "a1_kwp1": 9.5, "strompreis": 0.35, "fp_strategie": "preis", "raeume": {"x": 1}}
r = V.rezept_erstellen("Test", "", settings, defaults, "8.0.0")
assert r["werte"] == {"hv_steuern": 1.0, "fp_strategie": "preis"}, r["werte"]
assert "GEHEIM" not in json.dumps(r)
pr = V.rezept_pruefen(json.dumps({**r, "werte": {**r["werte"], "tibber_token": "x", "unbekannt": 1, "ep_netzladen": "1"}}), defaults, defaults)
assert pr["ok"] and {x["key"] for x in pr["aenderungen"]} == {"hv_steuern", "fp_strategie", "ep_netzladen"} and set(pr["ignoriert"]) == {"tibber_token", "unbekannt"}, pr
assert next(x for x in pr["aenderungen"] if x["key"] == "ep_netzladen")["neu"] == 1.0
assert not V.rezept_pruefen("kein json", defaults, defaults)["ok"] and not V.rezept_pruefen({"art": "x"}, defaults, defaults)["ok"]
for e in V.EINGEBAUT:
    assert all(V.rezept_tauglich(k, v) for k, v in e["werte"].items()), e["name"]
print("rezepte ok")

# 7) Diagnose + Lernen
mod = {"a": 60, "b": -4, "n": 30}
d = {"modell": mod, "waerme_tage": [["2026-12-08", 0, 72], ["2026-12-09", 0, 75], ["2026-12-10", 0, 73]], "grund_alt_w": 200, "grund_neu_w": 320,
     "pv_tage": [["a", 2, 10], ["b", 3, 10], ["c", 2, 9]], "akku_voll_tage": [["a", 70, 8], ["b", 75, 10], ["c", 80, 9]]}
ids = {x["id"] for x in V.diagnose(d)}
assert ids == {"waerme_hoch", "grundlast", "pv_niedrig", "akku_nicht_voll"}, ids
assert V.diagnose({"modell": mod, "waerme_tage": [["a", 0, 62], ["b", 0, 61], ["c", 0, 60]]}) == []
s = V.SCHWELLEN
for _ in range(2):
    s = V.lernen(s, "waerme_hoch")
assert s["waerme_hoch"] == 0.25 and "waerme_hoch" not in {x["id"] for x in V.diagnose(d, s)}
assert V.lernen({}, "akku_nicht_voll")["akku_nicht_voll"] == 85
print("diagnose ok")

init = open(BASE + "/__init__.py").read()
assert "def ws_hausverstand" in init and "ws_alltag, ws_hausverstand" in init
ctrl = open(BASE + "/controller.py").read()
assert "def hv_jetzt" in ctrl and "Hausverstand: Miner" in ctrl and "self.hv_diag_tick()" in ctrl
ep = open(BASE + "/energieplan.py").read()
assert "Hausverstand (gemeinsamer Plan)" in ep
const = open(BASE + "/const.py").read()
assert '"hv_steuern": 0.0' in const
pj = open(BASE + "/frontend/s21-heizung-panel.js").read()
assert "installHausverstand" in pj and '"hausverstand", "oelwp", "settings"' in pj and '"hv_steuern"' in pj
print("v800 ok")
