"""v6.3: Heizkosten-Vergleich (Wärmepumpe nach COP und Außentemperatur, alle gewählten Heizungen)."""
import importlib.util
REPO = "@@REPO@@"
spec = importlib.util.spec_from_file_location("hk", REPO + "/custom_components/s21_heizung/heizkosten.py"); hk = importlib.util.module_from_spec(spec); spec.loader.exec_module(hk)

def cop(a):
    return max(1.5, 3.8 + 0.16 * (a - 2) * (0.5 if a < 2 else 1)), "Datenblatt"

cfg = {"kessel": "oel", "oel_aktiv": 1, "kamin_aktiv": 1, "wp_puffer": 1, "wp_strompreis": 0.26, "oelpreis": 1.0, "oel_kwh_liter": 10, "kesselwirkungsgrad": 80, "_miner": True}
q = hk.auswahl(cfg, lambda r: False)
assert q == ["wp", "miner", "oel", "holz"], q
k = hk.kosten(cfg, q, 30.0, -5.0, cop, 5.0)
d = {x["id"]: x for x in k}
assert abs(d["oel"]["ct"] - 12.5) < 0.01
assert abs(d["wp"]["ct"] - 26 / cop(-5)[0]) < 0.01 and d["wp"]["cop_quelle"] == "Datenblatt" and d["wp"]["fehlt"]
assert abs(d["miner"]["ct"] - (30 - 5) / 0.9) < 0.01
assert k[0]["guenstigste"] and all(k[i]["ct"] <= k[i + 1]["ct"] for i in range(len(k) - 1))
# kälter → Wärmepumpe teurer
w_kalt = hk.kosten(cfg, ["wp"], 30, -10, cop)[0]["ct"]; w_warm = hk.kosten(cfg, ["wp"], 30, 10, cop)[0]["ct"]
assert w_kalt > w_warm
# Hausstrom mit Sonne: billiger
cfg2 = {**cfg, "wp_preis_art": "haus"}
assert hk.kosten(cfg2, ["wp"], 30, 5, cop, pv_anteil=1.0, einsp_ct=8)[0]["ct"] < hk.kosten(cfg2, ["wp"], 30, 5, cop)[0]["ct"]
# eigene Auswahl
assert hk.auswahl({**cfg, "hk_vergleich": ["gas", "wp", "quatsch"]}, lambda r: False) == ["gas", "wp"]
# ohne Außentemperatur: JAZ und Hinweis
x = hk.kosten(cfg, ["wp"], 30, None, cop)[0]
assert x["cop_quelle"] == "Jahresarbeitszahl" and "Außentemperatur" in x["fehlt"]
print("v63 ok")
