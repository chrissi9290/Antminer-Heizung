"""Verbrauchs-Auswertung für Öl, Gas, Strom, Wärmepumpe, Wasser …

Eingabe sind Zeiträume mit einer Verbrauchsmenge – aus Zählerständen (Ablesungen) oder aus Öl-Messungen.
Daraus entstehen:
- Zeiträume zwischen zwei Eingaben (Tage, Menge, Ø je Tag, Kosten, je Gradtag)
- Monate (gleichmäßig auf die Tage verteilt) mit Vorjahresmonat
- Jahre, Kennzahlen und Trend

Gradtage (VDI 3807, 20/15): für jeden Tag mit einer Durchschnitts-Außentemperatur unter 15 °C zählt 20 − T.
Verbrauch je Gradtag macht milde und kalte Monate vergleichbar.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any


def gradtag(t: float | None) -> float | None:
    if t is None:
        return None
    return max(0.0, 20.0 - t) if t < 15.0 else 0.0


def _regression(werte: list[tuple[float, float, float]]) -> tuple[float, float] | None:
    """Menge = a·Tage + b·Gradtage, a und b ≥ 0. Braucht genug Spreizung zwischen warmen und kalten Zeiträumen."""
    if len(werte) < 3:
        return None
    stt = sum(t * t for t, _g, _m in werte)
    sgg = sum(g * g for _t, g, _m in werte)
    stg = sum(t * g for t, g, _m in werte)
    stm = sum(t * m for t, _g, m in werte)
    sgm = sum(g * m for _t, g, m in werte)
    det = stt * sgg - stg * stg
    if det <= 1e-9 or sgg <= 0:
        return None
    a = (stm * sgg - sgm * stg) / det
    b = (sgm * stt - stm * stg) / det
    if a < 0:
        a, b = 0.0, sgm / sgg
    if b < 0:
        return None
    # nur, wenn die Gradtage wirklich etwas erklären (Wasser, Haushaltsstrom → keine Heizabhängigkeit)
    if b * sum(g for _t, g, _m in werte) < 0.15 * sum(m for _t, _g, m in werte):
        return None
    return a, b


def perioden_aus_ablesungen(abl: list[list[Any]]) -> list[tuple[date, date, float]]:
    """Zählerstände → Zeiträume. Ein kleinerer Stand gilt als Zählertausch und beginnt neu."""
    p = sorted((a for a in abl if isinstance(a, (list, tuple)) and len(a) >= 2), key=lambda a: a[0])
    out = []
    for a, b in zip(p, p[1:]):
        try:
            d0, d1 = date.fromisoformat(str(a[0])[:10]), date.fromisoformat(str(b[0])[:10])
        except ValueError:
            continue
        menge = float(b[1]) - float(a[1])
        if (d1 - d0).days <= 0 or menge < 0:
            continue
        out.append((d0, d1, menge))
    return out


def perioden_aus_messungen(mess: list[list[Any]]) -> list[tuple[date, date, float]]:
    """Öl-Messungen [datum, cm, liter, verbrauch_seit_davor] → Zeiträume."""
    out = []
    for a, b in zip(mess, mess[1:]):
        if b[3] is None:
            continue
        try:
            d0, d1 = date.fromisoformat(str(a[0])[:10]), date.fromisoformat(str(b[0])[:10])
        except ValueError:
            continue
        if (d1 - d0).days > 0:
            out.append((d0, d1, float(b[3])))
    return out


def auswerten(perioden: list[tuple[date, date, float]], *, preis: float = 0.0, kwh_je: float = 0.0, temps: dict[str, float] | None = None,
              heute: date | None = None, gradtage_jahr: float | None = None) -> dict[str, Any] | None:
    """preis: € je Einheit; kwh_je: kWh je Einheit (0 = keine Umrechnung); temps: {JJJJ-MM-TT: Tagesmittel °C}."""
    if not perioden:
        return None
    heute = heute or date.today()
    temps = temps or {}
    tage_menge: dict[date, float] = {}
    zr = []
    for d0, d1, menge in sorted(perioden):
        n = (d1 - d0).days
        je = menge / n
        tage_iso = [(d0 + timedelta(days=i + 1)).isoformat() for i in range(n)]
        hgt = [gradtag(temps.get(x)) for x in tage_iso]
        hgt_ok = [x for x in hgt if x is not None]
        hgt_sum = sum(hgt_ok) / len(hgt_ok) * n if len(hgt_ok) >= n * 0.8 else None
        for i in range(n):
            tage_menge[d0 + timedelta(days=i + 1)] = je
        zr.append({
            "von": d0.isoformat(), "bis": d1.isoformat(), "tage": n, "menge": round(menge, 2), "je_tag": round(je, 3),
            "kosten": round(menge * preis, 2) if preis else None, "kwh": round(menge * kwh_je, 1) if kwh_je else None,
            "gradtage": round(hgt_sum) if hgt_sum is not None else None, "je_gradtag": round(menge / hgt_sum, 3) if hgt_sum else None,
            "t_mittel": round(sum(tt) / len(tt), 1) if (tt := [temps[x] for x in tage_iso if x in temps]) else None,
        })
    # Grundlast und Heizanteil: Menge = a·Tage + b·Gradtage (kleinste Quadrate über die Zeiträume)
    reg = _regression([(p["tage"], p["gradtage"], p["menge"]) for p in zr if p["gradtage"] is not None])
    grund = reg[0] if reg else 0.0
    if reg:
        for p in zr:
            if p["gradtage"]:
                p["je_gradtag"] = round(max(0.0, p["menge"] - grund * p["tage"]) / p["gradtage"], 3) if p["gradtage"] >= 10 else None
    # Monate
    mon: dict[str, dict[str, float]] = {}
    for d, m in tage_menge.items():
        k = d.strftime("%Y-%m")
        x = mon.setdefault(k, {"menge": 0.0, "tage": 0, "hgt": 0.0, "hgt_tage": 0})
        x["menge"] += m
        x["tage"] += 1
        g = gradtag(temps.get(d.isoformat()))
        if g is not None:
            x["hgt"] += g
            x["hgt_tage"] += 1
    monate = []
    for k in sorted(mon):
        x = mon[k]
        j, mo = map(int, k.split("-"))
        tage_im_monat = ((date(j + (mo == 12), mo % 12 + 1, 1)) - date(j, mo, 1)).days
        vj = mon.get(f"{j - 1}-{mo:02d}")
        hgt = x["hgt"] / x["hgt_tage"] * x["tage"] if x["hgt_tage"] >= x["tage"] * 0.8 and x["hgt_tage"] else None
        monate.append({
            "monat": k, "menge": round(x["menge"], 2), "tage": x["tage"], "voll": x["tage"] >= tage_im_monat,
            "je_tag": round(x["menge"] / x["tage"], 3), "kosten": round(x["menge"] * preis, 2) if preis else None,
            "kwh": round(x["menge"] * kwh_je, 1) if kwh_je else None,
            "je_gradtag": round(max(0.0, x["menge"] - grund * x["tage"]) / hgt, 3) if hgt and hgt >= 10 else None,
            "vorjahr": round(vj["menge"], 2) if vj and vj["tage"] >= x["tage"] * 0.9 else None,
        })
    # Jahre
    jahre_d: dict[int, dict[str, float]] = {}
    for d, m in tage_menge.items():
        x = jahre_d.setdefault(d.year, {"menge": 0.0, "tage": 0})
        x["menge"] += m
        x["tage"] += 1
    jahre = [{"jahr": j, "menge": round(x["menge"], 1), "tage": x["tage"], "je_tag": round(x["menge"] / x["tage"], 3),
              "kosten": round(x["menge"] * preis, 0) if preis else None, "kwh": round(x["menge"] * kwh_je) if kwh_je else None} for j, x in sorted(jahre_d.items())]
    # Kennzahlen
    letzter = max(tage_menge)
    def summe_tage(ab: date) -> tuple[float, int]:
        werte = [m for d, m in tage_menge.items() if d > ab]
        return sum(werte), len(werte)
    s30, n30 = summe_tage(letzter - timedelta(days=30))
    s365, n365 = summe_tage(letzter - timedelta(days=365))
    gesamt = sum(tage_menge.values())
    k: dict[str, Any] = {
        "je_tag_letzte": zr[-1]["je_tag"], "je_tag_30": round(s30 / n30, 3) if n30 else None,
        "je_tag_gesamt": round(gesamt / len(tage_menge), 3), "erfasst_tage": len(tage_menge),
        "erfasst_von": min(tage_menge).isoformat(), "erfasst_bis": letzter.isoformat(),
        "jahr_menge": round(s365, 1) if n365 >= 350 else None,
    }
    # Hochrechnung aufs Jahr: ein ganzes Jahr erfasst → das; sonst bei Heizung über Grundlast + Gradtage
    if n365 >= 350:
        k["jahr_hoch"] = round(s365, 0)
        k["hoch_art"] = "jahr"
    elif reg and gradtage_jahr:
        k["jahr_hoch"] = round(reg[0] * 365 + reg[1] * gradtage_jahr, 0)
        k["hoch_art"] = "gradtage"
    else:
        k["jahr_hoch"] = round(gesamt / len(tage_menge) * 365, 0)
        k["hoch_art"] = "tage"
    if reg:
        k["grundlast_tag"] = round(reg[0], 3)
        k["je_gradtag"] = round(reg[1], 4)
    if preis:
        k["kosten_jahr_hoch"] = round(k["jahr_hoch"] * preis, 0)
        k["kosten_tag"] = round(k["je_tag_letzte"] * preis, 2)
    if kwh_je:
        k["kwh_tag"] = round(k["je_tag_letzte"] * kwh_je, 1)
    voll = [m for m in monate if m["voll"]]
    if voll:
        k["max_monat"] = max(voll, key=lambda m: m["menge"])["monat"]
        k["min_monat"] = min(voll, key=lambda m: m["menge"])["monat"]
    # Trend: letzte 12 Monate gegen die 12 davor (witterungsbereinigt, wenn möglich)
    if len(tage_menge) >= 600:
        a, na = summe_tage(letzter - timedelta(days=365))
        b_werte = [m for d, m in tage_menge.items() if letzter - timedelta(days=730) < d <= letzter - timedelta(days=365)]
        if na >= 330 and len(b_werte) >= 330 and sum(b_werte) > 0:
            k["trend_pct"] = round((a / na) / (sum(b_werte) / len(b_werte)) * 100 - 100)
    return {"perioden": zr[::-1][:24], "monate": monate[-25:], "jahre": jahre[-6:], "kennzahlen": k}
