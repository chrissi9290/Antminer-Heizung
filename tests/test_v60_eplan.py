"""v6.0: Energieplan – E-Auto/Warmwasser mit Frist, Hausakku nicht ins Auto, Einstellungen, Fristen."""
import importlib.util
from datetime import datetime, timedelta
spec = importlib.util.spec_from_file_location("ep", "@@REPO@@/custom_components/s21_heizung/energieplan.py")
E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)
t0 = datetime(2026, 12, 5, 17, 0)
def preis(h): return 0.16 if 1 <= h <= 5 else 0.40 if 17 <= h <= 20 else 0.28
st = [{"t": t0 + timedelta(hours=i), "dauer": 1.0, "preis": preis((t0 + timedelta(hours=i)).hour), "einsp": 0.08, "pv": 0.0, "haus": 0.5, "wp0": 0.0, "miner": 0.0} for i in range(20)]
cfg = {"kap": 10, "min_soc": 10, "ziel_soc": 90, "lade_w": 3000, "entlade_w": 5000, "wirkungsgrad": 90, "verschleiss_ct": 2, "netzladen": True, "halten": True, "wp_aktiv": False,
       "lasten": [{"id": "auto", "name": "E-Auto", "kwh": 22, "kw": 11, "ab": t0, "bis": t0.replace(hour=7) + timedelta(days=1), "ohne_akku": True}]}
r = E.planen([dict(x) for x in st], 80, cfg)
L = r["lasten"][0]
stunden = [datetime.fromisoformat(x).hour for x in L["stunden"]]
assert sorted(stunden) == [1, 2], stunden
assert L["ct"] == 16.0 and L["ct_sofort"] == 40.0 and "Ø 16,0 ct statt 40,0 ct" in L["grund"], L
# Hausakku entlädt in den Auto-Stunden nicht ins Auto
for h in r["stunden"]:
    if h["lasten"] > 0:
        assert h["bezug"] >= h["lasten"] - 0.01, h
assert r["ersparnis"] > 4, r["ersparnis"]
# Schritt: Auto-Last wird nicht aus dem Akku gedeckt, Haus schon
p = {"kap": 10, "min": 1, "ziel": 9, "lade_kw": 3, "entlade_kw": 5, "eta_l": 1, "eta_e": 1}
s, bezug, einsp, ent = E.schritt(5, "normal", 0, 11.5, 1, p, ohne_akku=11)
assert abs(ent - 0.5) < 1e-9 and abs(bezug - 11) < 1e-9
s, bezug, einsp, ent = E.schritt(5, "normal", 3, 11.5, 1, p, ohne_akku=11)  # Sonne deckt erst das Haus
assert ent == 0 and abs(bezug - 8.5) < 1e-9
# Frist zu klein
cfg2 = dict(cfg, lasten=[{"id": "ww", "name": "Warmwasser", "kwh": 8, "kw": 2, "ab": t0, "bis": t0 + timedelta(hours=2), "ohne_akku": False}])
r2 = E.planen([dict(x) for x in st], 50, cfg2)
assert r2["lasten"][0]["fehlt_kwh"] == 4.0 and "passen nicht" in r2["lasten"][0]["grund"]
# Einstellungen und Fristen
l = E.lasten_pruefen([{"art": "auto", "bis": "07:30", "ab": "17:00", "tage": [0, 1, 2, 3, 4]}, {"art": "ww", "bis": "18:00", "legio_tag": 6}, {"art": "nix"}])
assert [x["id"] for x in l] == ["auto", "ww"] and l[0]["aus_hausakku"] is False and l[1]["aus_hausakku"] is True and l[1]["legio_tag"] == 6
ab, bis = E.naechste_frist(l[0], datetime(2026, 12, 4, 20, 0))  # Freitag 20 Uhr → Montag 07:30, ab So 17:00
assert bis == datetime(2026, 12, 7, 7, 30) and ab == datetime(2026, 12, 6, 17, 0), (ab, bis)
ab, bis = E.naechste_frist(l[1], datetime(2026, 12, 5, 19, 0))
assert bis == datetime(2026, 12, 6, 18, 0) and ab == datetime(2026, 12, 5, 19, 0)
try:
    E.lasten_pruefen([{"art": "ww", "bis": "25:00"}]); assert False
except ValueError:
    pass
print("v60 eplan ok")
