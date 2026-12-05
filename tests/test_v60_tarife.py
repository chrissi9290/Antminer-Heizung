"""v6.0: Tarife – Börsenpreis, aWATTar, Tibber, Endpreis, § 14a Modul 3."""
import asyncio, importlib.util, json
from datetime import datetime, timezone, timedelta
spec = importlib.util.spec_from_file_location("tarife", "@@REPO@@/custom_components/s21_heizung/tarife.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
lokal = lambda t: t.astimezone(timezone(timedelta(hours=1))).replace(tzinfo=None)
t0 = int(datetime(2026, 12, 5, 23, 0, tzinfo=timezone.utc).timestamp())  # 00:00 Ortszeit
ec = {"unix_seconds": [t0, t0 + 900, t0 + 1800, t0 + 2700, t0 + 3600], "price": [80, 100, 120, 100, -20]}
p = T.lies_energy_charts(ec, lokal)
assert p[datetime(2026, 12, 6, 0, 0)] == 0.1 and p[datetime(2026, 12, 6, 1, 0)] == -0.02, p
aw = {"data": [{"start_timestamp": t0 * 1000, "marketprice": 95.5}]}
assert T.lies_awattar(aw, lokal) == {datetime(2026, 12, 6, 0, 0): 0.0955}
tb = {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {"today": [{"total": 0.3123, "startsAt": "2026-12-06T00:00:00+01:00"}], "tomorrow": []}}}]}}}
assert list(T.lies_tibber(tb, lokal, datetime.fromisoformat).values()) == [0.3123]
try:
    T.lies_tibber({"errors": [{"message": "invalid token"}]}, lokal, datetime.fromisoformat); assert False
except RuntimeError as e:
    assert "invalid token" in str(e)
# Endpreis: 10 ct × 1,19 + 19 ct = 30,9 ct
e = T.endpreise({datetime(2026, 12, 6, 0, 0): 0.10}, {"tarif_mwst_pct": 19, "tarif_aufschlag_ct": 19})
assert abs(list(e.values())[0] - 0.309) < 1e-9
# Modul 3: 17–20 Uhr hoch (Q1, Q4), 0–6 Uhr niedrig
m3 = T.m3_pruefen({"aktiv": True, "standard_ct": 10, "hoch_ct": 16, "niedrig_ct": 2, "fenster": [{"stufe": "hoch", "von": "17:00", "bis": "20:00", "quartale": [1, 4]}, {"stufe": "niedrig", "von": "22:00", "bis": "06:00"}]})
assert T.m3_stufe(m3, datetime(2026, 12, 6, 18)) == "hoch" and T.m3_stufe(m3, datetime(2026, 7, 6, 18)) == "standard"
assert T.m3_stufe(m3, datetime(2026, 12, 6, 23)) == "niedrig" and T.m3_stufe(m3, datetime(2026, 12, 6, 3)) == "niedrig"
assert abs(T.m3_delta(m3, datetime(2026, 12, 6, 18)) - 0.06) < 1e-9 and abs(T.m3_delta(m3, datetime(2026, 12, 6, 3)) + 0.08) < 1e-9
e = T.endpreise({datetime(2026, 12, 6, 18): 0.10}, {"tarif_mwst_pct": 19, "tarif_aufschlag_ct": 19, "netz_m3": m3})
assert abs(list(e.values())[0] - 0.369) < 1e-9
try:
    T.m3_pruefen({"fenster": [{"stufe": "hoch", "von": "25:00", "bis": "1:00"}]}); assert False
except ValueError:
    pass
# Abruf mit nachgebauter Sitzung
class A:
    def __init__(s, d, st=200): s.d, s.status = d, st
    async def __aenter__(s): return s
    async def __aexit__(s, *a): return False
    async def json(s, content_type=None): return s.d
class Ses:
    def __init__(s): s.log = []
    def get(s, url, params=None, **k): s.log.append((url, params)); return A(aw if "awattar" in url else ec)
    def post(s, url, json=None, headers=None, **k): s.log.append((url, headers)); return A(tb)
async def main():
    ses = Ses(); jetzt = datetime(2026, 12, 6, 10, 0, tzinfo=timezone(timedelta(hours=1)))
    pr, q = await T.abrufen(ses, {"tarif_quelle": "boerse", "tarif_zone": "AT", "tarif_aufschlag_ct": 15, "tarif_mwst_pct": 20}, jetzt, lokal, datetime.fromisoformat)
    assert ses.log[-1][1]["bzn"] == "AT" and "Börse AT" in q and abs(pr[datetime(2026, 12, 6, 0, 0)] - (0.1 * 1.2 + 0.15)) < 1e-9
    pr, q = await T.abrufen(ses, {"tarif_quelle": "awattar", "tarif_zone": "DE-LU"}, jetzt, lokal, datetime.fromisoformat)
    assert "awattar.de" in ses.log[-1][0] and "aWATTar" in q
    pr, q = await T.abrufen(ses, {"tarif_quelle": "tibber", "tibber_token": "abc"}, jetzt, lokal, datetime.fromisoformat)
    assert ses.log[-1][1]["Authorization"] == "Bearer abc" and list(pr.values()) == [0.3123]
asyncio.run(main())
assert len({a["id"] for a in T.ANBIETER}) == len(T.ANBIETER)
print("v60 tarife ok")
