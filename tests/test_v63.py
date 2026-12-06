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

# ---------- Hoymiles: Anmeldung probiert mehrere Wege, lange Cloud-Antworten
import asyncio, json, sys, types, importlib
pkg = types.ModuleType("hzg3"); pkg.__path__ = [REPO + "/custom_components/s21_heizung/geraete"]; sys.modules["hzg3"] = pkg
S = importlib.import_module("hzg3.speicher"); MG = importlib.import_module("hzg3.manager")
class A:
    def __init__(s, d): s.d, s.status = d, 200
    async def __aenter__(s): return s
    async def __aexit__(s, *a): return False
    async def text(s): return json.dumps(s.d)
class Ses:
    def __init__(s): s.log = []
    def post(s, url, **kw):
        s.log.append((url, kw.get("headers", {}).get("User-Agent")))
        ua = kw.get("headers", {}).get("User-Agent", "")
        if "pre-insp" in url:
            return A({"status": "0", "data": {"n": "N", "a": None}})
        if "/3/auth/login" in url:
            ok = ua.startswith("sma/ad")  # nur das S-Miles-Home-Profil klappt
            return A({"status": "0", "message": "success", "data": {"token": "T"}} if ok else {"status": "7", "message": "invalid credentials"})
        return A({"status": "1", "message": "?"})
async def t():
    ses = Ses(); hc = S.HoymilesCloud({"benutzer": "a@b.de", "passwort": "x"}, MG.Umgebung(http=lambda: ses))
    await hc._anmelden()
    assert hc._token == "T" and hc.werte["anmeldung"].startswith("home"), hc.werte
    assert any("euapi" in u for u, _ in ses.log)
    ses2 = Ses(); ses2.post = lambda url, **kw: A({"status": "0", "data": {"n": "N"}}) if "pre-insp" in url else A({"status": "7", "message": "invalid credentials"})
    hc2 = S.HoymilesCloud({"benutzer": "a@b.de", "passwort": "x"}, MG.Umgebung(http=lambda: ses2))
    try:
        await hc2._anmelden(); assert False
    except S.GeraetFehler as e:
        assert "Passwort" in str(e) and "Versuche" in str(e)
    assert S.HoymilesCloud.zeitlimit >= 45
asyncio.run(t())
print("v63 hoymiles ok")
