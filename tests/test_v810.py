"""8.1.0: Öl & Wärmepumpe nach Puffer Mitte – Schaltlogik, Mindestzeiten, Frostschutz, Neustart, Meldungen."""
import sys
sys.path.insert(0, "@@REPO@@/custom_components/s21_heizung")
import oelwp as O  # noqa: E402

W = dict(O.VORGABEN)
def z(mitte, wp_an=False, oel=False, **k):
    d = {"mitte": mitte, "wp_an": wp_an, "oel_frei": oel, "wp_vorhanden": True, "oel_vorhanden": True, "aussen": 3.0, "oben_max": (mitte or 40) + 5, "unten_max": (mitte or 40) - 5}
    d.update(k); return d
M = 60.0

# Mitte aus Fühlern bzw. oben/unten
assert O.mitte_aus([{"oben": 60, "unten": 40, "mitte": None}, {"oben": 50, "unten": 30, "mitte": 44}]) == (47.0, "Fühler + aus oben/unten gemittelt")
assert O.mitte_aus([{"oben": None, "unten": 40, "mitte": None}])[0] is None

# Neustart: Öl frei (sicher), Mindestzeit startet
mem = {}
e = O.entscheiden(z(52, oel=False), W, mem, 0)
assert e["oel"] is True and "Neustart" in " ".join(e["gruende"]) and e["meldungen"][0][0] == "ow_oel"
# … danach entscheidet die Automatik: über 50 → nach 30 min sperren, vorher nicht
e = O.entscheiden(z(52, oel=True), W, mem, 10 * M); assert e["oel"] is True and "Mindestzeit" in " ".join(e["gruende"])
e = O.entscheiden(z(52, oel=True), W, mem, 31 * M); assert e["oel"] is False

# Wärmepumpe: ein unter 45, aus erst bei Soll 50 nach Mindestlaufzeit, Hysterese dazwischen
mem = {"gestartet": True}
assert O.entscheiden(z(46), W, mem, 0)["wp"] is False          # 46 > 45: bleibt aus
e = O.entscheiden(z(44.5), W, mem, 60); assert e["wp"] is True  # ein
assert O.entscheiden(z(48, wp_an=True), W, mem, 120)["wp"] is True   # dazwischen: läuft weiter
e = O.entscheiden(z(50.2, wp_an=True), W, mem, 10 * M); assert e["wp"] is True and "Mindestlaufzeit" in " ".join(e["gruende"])
assert O.entscheiden(z(50.2, wp_an=True), W, mem, 21 * M)["wp"] is False
# Sperre sofort (auch innerhalb der Mindestlaufzeit): Mitte ≥ 55 oder unten/Rücklauf ≥ 55 (Kamin lädt auf 80 °C)
mem = {"gestartet": True, "wp_seit": 0}
assert O.entscheiden(z(55.5, wp_an=True), W, mem, 60)["wp"] is False
mem = {"gestartet": True, "wp_seit": 0}
e = O.entscheiden(z(44, wp_an=True, unten_max=40, wp_ruecklauf=56), W, mem, 60)
assert e["wp"] is False and e["wp_gesperrt"] and "Schutz" in " ".join(e["gruende"])
assert O.entscheiden(z(44, wp_an=False, unten_max=57), W, {"gestartet": True}, 0)["wp"] is False

# Öl: unter 45 nur, wenn die Wärmepumpe nicht hält
mem = {"gestartet": True}
assert O.entscheiden(z(44, wp_an=True), W, mem, 0)["oel"] is False               # WP läuft, warm draußen → kein Öl
assert O.entscheiden(z(44, wp_an=True, aussen=-6), W, {"gestartet": True}, 0)["oel"] is True   # zu kalt
assert O.entscheiden(z(44, wp_vorhanden=False, wp_an=None), W, {"gestartet": True}, 0)["oel"] is True  # keine WP
assert O.entscheiden(z(44, wp_an=None), W, {"gestartet": True}, 0)["oel"] is True  # WP nicht erreichbar
# Puffer fällt trotz laufender WP: 44.9 → 43.5 in 30 min
mem = {"gestartet": True}
for i, t in enumerate([44.9, 44.6, 44.2, 43.9, 43.5]):
    e = O.entscheiden(z(t, wp_an=True), W, mem, i * 7.5 * M)
assert e["oel"] is True and any("fällt" in x for x in e["haelt_nicht"]), e
# Frostschutz: immer frei – auch in der Sperr-Logik
e = O.entscheiden(z(34, wp_an=True, oel=False), W, {"gestartet": True}, 0)
assert e["oel"] is True and "Frostschutz" in " ".join(e["gruende"])
# Fühler weg → Öl frei, WP unverändert
e = O.entscheiden(z(None, wp_an=True, oel=False), W, {"gestartet": True}, 0)
assert e["oel"] is True and e["wp"] is None
# Werte aus dem Dashboard wirken
W2 = {**W, "ow_wp_ein": 40}
assert O.entscheiden(z(42), W2, {"gestartet": True}, 0)["wp"] is False

# Meldungen: heiß (höchstens alle 6 h), kalt
mem = {"gestartet": True}
e = O.entscheiden(z(70, oben_max=78, oel=False), W, mem, 0); assert ("ow_heiss" in [m[0] for m in e["meldungen"]])
e = O.entscheiden(z(70, oben_max=79, oel=False), W, mem, 3600); assert "ow_heiss" not in [m[0] for m in e["meldungen"]]
e = O.entscheiden(z(70, oben_max=79, oel=False), W, mem, 7 * 3600); assert "ow_heiss" in [m[0] for m in e["meldungen"]]
e = O.entscheiden(z(33, oel=True), W, mem, 8 * 3600); assert "ow_kalt" in [m[0] for m in e["meldungen"]]

src = open("@@REPO@@/custom_components/s21_heizung/strategie.py").read()
assert "oelwp_aktiv()" in src
pj = open("@@REPO@@/custom_components/s21_heizung/frontend/s21-heizung-panel.js").read()
assert '"oelwp", "settings"' in pj and "ow_aktiv" in pj
print("v810 ok")
