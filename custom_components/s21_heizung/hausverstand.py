"""Hausverstand: ein gemeinsamer 48-Stunden-Plan für Speicher, Miner, Wärmepumpe und Puffer.

Bisher planen Energieplan (Speicher, WP) und Fahrplan (Miner) jeweils für sich. Der Hausverstand rechnet alles
zusammen mit dynamischer Programmierung über zwei Zustände – Ladestand des Hausspeichers und Wärme im Puffer – und
wählt je Stunde die Kombination mit den geringsten Kosten für den ganzen Zeitraum:

    Kosten = Netzbezug × Preis − Einspeisung × Vergütung − (optional) Mining-Ertrag + Öl für fehlende Wärme

Komfort ist fest: Der Wärmebedarf des Hauses wird immer gedeckt – reicht der Puffer nicht, springt (rechnerisch) die
Ölheizung bzw. der Kamin ein und kostet ihren Preis. Das Modell ist absichtlich einfach (Stundenschritte, Speicher
in 5-%-Stufen, Puffer in 12 Stufen); die echten Regler darunter bleiben für die Sicherheit zuständig.

Dasselbe Modell rechnet zum Vergleich „bisherige Regelung“ (Pläne von Energieplan und Fahrplan) und „nichts tun“
(Speicher nur Eigenverbrauch, Miner aus) – und dient der Spielwiese („Was wäre, wenn …?“) als digitaler Zwilling.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

SOC_STUFEN = 21  # 0, 5, …, 100 %
PUFFER_STUFEN = 13
AKKU = ("normal", "halten", "laden")


@dataclass
class Haus:
    """Alles, was das Modell über das Haus wissen muss (aus gelernten Werten und Einstellungen)."""

    speicher_kwh: float = 10.0
    speicher_min: float = 0.1  # Anteil, der nicht entladen wird
    lade_kw: float = 3.0
    entlade_kw: float = 3.0
    eta: float = 0.92  # je Richtung
    puffer_kwh_k: float = 1.163  # kWh je Kelvin (1000 l)
    puffer_min_t: float = 35.0
    puffer_max_t: float = 70.0
    miner_kw: float = 0.0  # Volllast aller Miner
    miner_stufen: tuple[float, ...] = (0.0, 0.5, 1.0)
    waerme_anteil: float = 0.9
    wp_kw: float = 0.0  # elektrisch bei Volllast
    wp_cop: tuple[float, float] = (3.8, 4.6)  # bei 2 °C / 7 °C
    einsp: float = 0.08
    oel_kwh: float = 0.15  # € je kWh Wärme aus Öl/Kamin
    mining_eur_kwh: float = 0.0  # Ertrag je kWh Miner-Strom (nur wenn gewünscht)
    netz_laden: bool = True
    einspeise_max_kw: float | None = None  # Einspeisegrenze (Rest wird abgeregelt)

    @property
    def puffer_max_kwh(self) -> float:
        return max(0.1, self.puffer_kwh_k * (self.puffer_max_t - self.puffer_min_t))


@dataclass
class Stunde:
    t: str
    preis: float  # €/kWh Bezug
    pv: float  # kWh
    haus: float  # kWh Strom ohne Miner/WP
    waerme: float  # kWh Wärmebedarf aus dem Puffer
    aussen: float | None = None
    plan_akku: str = "normal"  # bisherige Regelung (Energieplan)
    plan_miner_kw: float = 0.0  # bisherige Regelung (Fahrplan)


@dataclass
class Ergebnis:
    kosten: float
    stunden: list[dict[str, Any]] = field(default_factory=list)


def _cop(h: Haus, aussen: float | None) -> float:
    if aussen is None:
        return (h.wp_cop[0] + h.wp_cop[1]) / 2
    a, b = h.wp_cop
    return max(1.5, a + (b - a) * (aussen - 2) / 5)


def schritt(h: Haus, s: Stunde, soc_kwh: float, puffer_kwh: float, akku: str, miner_anteil: float, wp_an: bool) -> tuple[float, float, float, dict[str, float]]:
    """Eine Stunde: → (Kosten €, neuer Speicher kWh, neue Puffer-Wärme kWh, Details)."""
    miner = h.miner_kw * miner_anteil
    wp = h.wp_kw if wp_an else 0.0
    netto = s.pv - s.haus - miner - wp  # + Überschuss / − Bedarf
    kap = h.speicher_kwh
    unten = kap * h.speicher_min
    raum = max(0.0, kap - soc_kwh) / h.eta  # so viel Strom passt noch hinein
    vorrat = max(0.0, soc_kwh - unten) * h.eta  # so viel kommt noch heraus
    laden = entladen = 0.0
    if akku == "laden" and h.netz_laden:
        laden = min(h.lade_kw, raum)
        rest = netto - laden
    else:
        if netto > 0:
            laden = min(netto, h.lade_kw, raum)
            rest = netto - laden
        elif akku == "normal":
            entladen = min(-netto, h.entlade_kw, vorrat)
            rest = netto + entladen
        else:  # halten: nichts abgeben
            rest = netto
    bezug = max(0.0, -rest)
    einsp = max(0.0, rest)
    abgeregelt = 0.0
    if h.einspeise_max_kw is not None and einsp > h.einspeise_max_kw:
        abgeregelt = einsp - h.einspeise_max_kw
        einsp = h.einspeise_max_kw
    soc_neu = soc_kwh + laden * h.eta - entladen / h.eta
    # Wärme
    zu = miner * h.waerme_anteil + wp * _cop(h, s.aussen)
    p = puffer_kwh + zu - s.waerme
    oel = 0.0
    verschenkt = 0.0
    if p < 0:
        oel = -p
        p = 0.0
    if p > h.puffer_max_kwh:
        verschenkt = p - h.puffer_max_kwh
        p = h.puffer_max_kwh
    kosten = bezug * s.preis - einsp * h.einsp - miner * h.mining_eur_kwh + oel * h.oel_kwh
    # verschenkte Wärme ist im echten Haus nicht möglich (Miner würde abschalten) – teuer machen, damit sie vermieden wird
    kosten += verschenkt * 0.5
    return kosten, soc_neu, p, {"bezug": bezug, "einsp": einsp, "laden": laden, "entladen": entladen, "oel": oel, "miner_kw": miner, "wp_kw": wp, "abgeregelt": abgeregelt}


def _interp(wert: list[list[float]], x: float, kap: float, y: float, pmax: float) -> float:
    """Bilinear zwischen den Stufen – sonst „verschwinden“ kleine Änderungen (0,4 kWh) im Runden und der Plan hält Entladen für kostenlos."""
    S, P = len(wert), len(wert[0])
    fx = 0.0 if kap <= 0 else max(0.0, min(S - 1.0, x / kap * (S - 1)))
    fy = 0.0 if pmax <= 0 else max(0.0, min(P - 1.0, y / pmax * (P - 1)))
    i0, j0 = int(fx), int(fy)
    i1, j1 = min(S - 1, i0 + 1), min(P - 1, j0 + 1)
    ax, ay = fx - i0, fy - j0
    return (wert[i0][j0] * (1 - ax) * (1 - ay) + wert[i1][j0] * ax * (1 - ay) + wert[i0][j1] * (1 - ax) * ay + wert[i1][j1] * ax * ay)


def _idx(x: float, maxi: float, n: int) -> int:
    if maxi <= 0:
        return 0
    return max(0, min(n - 1, int(round(x / maxi * (n - 1)))))


def planen(h: Haus, stunden: list[Stunde], soc0: float, puffer0: float, fein: bool = True) -> Ergebnis:
    """Dynamische Programmierung rückwärts über (Speicher, Puffer). soc0/puffer0 in kWh."""
    n = len(stunden)
    if n == 0:
        return Ergebnis(0.0, [])
    S, P = (SOC_STUFEN, PUFFER_STUFEN) if fein else (11, 7)
    kap, pmax = max(0.01, h.speicher_kwh), h.puffer_max_kwh
    socs = [kap * i / (S - 1) for i in range(S)]
    pufs = [pmax * j / (P - 1) for j in range(P)]
    mittel = sum(s.preis for s in stunden) / n
    # Restwert am Ende: gespeicherte Energie ist etwas wert (sonst leert der Plan alles zum Schluss)
    wert = [[-(socs[i] * mittel * 0.7 + pufs[j] * h.oel_kwh * 0.7) for j in range(P)] for i in range(S)]
    miner_opts = h.miner_stufen if h.miner_kw > 0 else (0.0,)
    wp_opts = (False, True) if h.wp_kw > 0 else (False,)
    akku_opts = AKKU if kap > 0.05 else ("normal",)
    optionen = [(a, m, w) for a in akku_opts for m in miner_opts for w in wp_opts]
    werte: list[list[list[float]]] = [wert]  # werte[0] = Endwert; am Ende umgedreht: werte[k] = Wert ab Stunde k
    for k in range(n - 1, -1, -1):
        s = stunden[k]
        neu = [[0.0] * P for _ in range(S)]
        for i in range(S):
            for j in range(P):
                best = float("inf")
                for a, m, w in optionen:
                    c, sn, pn, _d = schritt(h, s, socs[i], pufs[j], a, m, w)
                    c += _interp(wert, sn, kap, pn, pmax)
                    if c < best:
                        best = c
                neu[i][j] = best
        wert = neu
        werte.append(wert)
    werte.reverse()  # werte[k]: Wert ab Stunde k, werte[n]: Endwert

    def entscheide(k: int, sk: float, pk: float) -> tuple[str, float, bool]:
        # vorwärts mit dem echten (nicht gerundeten) Zustand und einem Schritt Vorausschau
        best, bw = float("inf"), ("normal", 0.0, False)
        for a, m, w in optionen:
            c, sn, pn, _d = schritt(h, stunden[k], sk, pk, a, m, w)
            c += _interp(werte[k + 1], sn, kap, pn, pmax)
            if c < best - 1e-9:
                best, bw = c, (a, m, w)
        return bw

    return _abspielen(h, stunden, soc0, puffer0, entscheide)


def _abspielen(h: Haus, stunden: list[Stunde], soc0: float, puffer0: float, entscheide: Any) -> Ergebnis:
    soc, puf, summe = soc0, puffer0, 0.0
    out = []
    for k, s in enumerate(stunden):
        a, m, w = entscheide(k, soc, puf)
        c, soc_n, puf_n, d = schritt(h, s, soc, puf, a, m, w)
        summe += c
        out.append({"t": s.t, "akku": a, "miner_anteil": m, "wp": w, "kosten": round(c, 4), "soc_pct": round(soc_n / h.speicher_kwh * 100) if h.speicher_kwh > 0.05 else None,
                    "puffer_t": round(h.puffer_min_t + puf_n / h.puffer_kwh_k, 1), "preis": s.preis, "pv": s.pv, **{x: round(y, 3) for x, y in d.items()}})
        soc, puf = soc_n, puf_n
    return Ergebnis(round(summe, 3), out)


def bisher(h: Haus, stunden: list[Stunde], soc0: float, puffer0: float) -> Ergebnis:
    """Die bisherigen Pläne (Energieplan + Fahrplan) im selben Modell."""
    def ent(k: int, _s: float, _p: float) -> tuple[str, float, bool]:
        s = stunden[k]
        return s.plan_akku if s.plan_akku in AKKU else "normal", (min(1.0, s.plan_miner_kw / h.miner_kw) if h.miner_kw > 0 else 0.0), False
    return _abspielen(h, stunden, soc0, puffer0, ent)


def nichts_tun(h: Haus, stunden: list[Stunde], soc0: float, puffer0: float) -> Ergebnis:
    """Speicher nur Eigenverbrauch, Miner und WP aus – Wärme kommt aus Öl/Kamin."""
    return _abspielen(h, stunden, soc0, puffer0, lambda k, s, p: ("normal", 0.0, False))


def zusammenfassen(plan: Ergebnis, alt: Ergebnis, null: Ergebnis) -> dict[str, Any]:
    def summe(e: Ergebnis, k: str) -> float:
        return round(sum(x.get(k, 0.0) for x in e.stunden), 2)

    def tag(e: Ergebnis) -> float:
        heute = e.stunden[0]["t"][:10] if e.stunden else ""
        return round(sum(x["kosten"] for x in e.stunden if x["t"][:10] == heute), 2)

    return {
        "kosten": {"hausverstand": plan.kosten, "bisher": alt.kosten, "nichts": null.kosten},
        "heute": {"hausverstand": tag(plan), "bisher": tag(alt), "nichts": tag(null)},
        "vorteil_eur": round(alt.kosten - plan.kosten, 2),
        "netz_kwh": {"hausverstand": summe(plan, "bezug"), "bisher": summe(alt, "bezug"), "nichts": summe(null, "bezug")},
        "oel_kwh": {"hausverstand": summe(plan, "oel"), "bisher": summe(alt, "oel"), "nichts": summe(null, "oel")},
    }


def erklaeren(plan: Ergebnis, h: Haus) -> list[str]:
    """Kurze Sätze, was der Plan in den nächsten Stunden vorhat."""
    st = plan.stunden
    if not st:
        return []
    saetze = []
    lad = [x for x in st[:24] if x["akku"] == "laden" and x["bezug"] > 0.05]
    if lad:
        saetze.append(f"Speicher aus dem Netz laden um {', '.join(x['t'][11:13] + ' Uhr' for x in lad[:4])} – dort ist Strom am günstigsten.")
    halt = [x for x in st[:24] if x["akku"] == "halten"]
    if halt:
        saetze.append(f"Speicher {len(halt)} Stunde{'' if len(halt) == 1 else 'n'} halten, damit er für teure Stunden voll bleibt.")
    if h.miner_kw > 0:
        an = [x for x in st[:24] if x["miner_anteil"] > 0]
        if an:
            saetze.append(f"Miner {len(an)} der nächsten 24 Stunden an (ab {an[0]['t'][11:13]} Uhr), meist wenn Sonne oder billiger Strom da ist.")
        else:
            saetze.append("Miner bleibt die nächsten 24 Stunden aus – Wärme ist anders günstiger zu haben.")
    if h.wp_kw > 0:
        wp = [x for x in st[:24] if x["wp"]]
        if wp:
            saetze.append(f"Wärmepumpe {len(wp)} Stunde{'' if len(wp) == 1 else 'n'}, vor allem um {', '.join(sorted({x['t'][11:13] + ' Uhr' for x in wp})[:4])}.")
    oel = sum(x["oel"] for x in st[:24])
    if oel > 0.5:
        saetze.append(f"Etwa {oel:.0f} kWh Wärme kommen aus Öl/Kamin – das ist hier günstiger als Miner oder Wärmepumpe, oder der Puffer reicht nicht.")
    return saetze


def rollend(h: Haus, stunden: list[Stunde], soc0: float, puffer0: float, fenster: int = 48, schritt_h: int = 24) -> Ergebnis:
    """Über einen langen Zeitraum: immer 48 h vorausplanen, 24 h davon ausführen (wie im echten Betrieb)."""
    soc, puf, summe = soc0, puffer0, 0.0
    alle: list[dict[str, Any]] = []
    i = 0
    fein = len(stunden) <= 24 * 14  # lange Zeiträume etwas gröber, damit es auch auf kleiner Hardware flott bleibt
    while i < len(stunden):
        teil = stunden[i:i + fenster]
        p = planen(h, teil, soc, puf, fein)
        aus = p.stunden[:schritt_h]
        if not aus:
            break
        summe += sum(x["kosten"] for x in aus)
        alle += aus
        last = aus[-1]
        soc = (last["soc_pct"] or 0) / 100 * h.speicher_kwh if h.speicher_kwh > 0.05 else 0.0
        puf = max(0.0, (last["puffer_t"] - h.puffer_min_t) * h.puffer_kwh_k)
        i += schritt_h
    return Ergebnis(round(summe, 3), alle)


def vergleichskosten(h: Haus, e: Ergebnis, stunden: list[Stunde], soc0: float, puffer0: float) -> float:
    """Kosten, bei denen am Ende mehr oder weniger gespeicherte Energie fair mitzählt (gleiche Bewertung wie im Plan)."""
    if not e.stunden:
        return 0.0
    mittel = sum(s.preis for s in stunden) / len(stunden)
    last = e.stunden[-1]
    soc_end = (last["soc_pct"] or 0) / 100 * h.speicher_kwh if h.speicher_kwh > 0.05 else 0.0
    puf_end = max(0.0, (last["puffer_t"] - h.puffer_min_t) * h.puffer_kwh_k)
    return round(e.kosten - (soc_end - soc0) * mittel * 0.7 - (puf_end - puffer0) * h.oel_kwh * 0.7, 3)


SZENARIO_FELDER = ("speicher_kwh", "miner_kw", "wp_kw", "puffer_liter", "puffer_max_t", "pv_faktor", "oel_kwh", "preis_fest")


def szenario(h: Haus, aend: dict[str, Any]) -> Haus:
    """Kopie des Hauses mit geänderten Werten (Spielwiese)."""
    from dataclasses import replace

    neu = replace(h)
    if "speicher_kwh" in aend:
        neu.speicher_kwh = max(0.0, float(aend["speicher_kwh"]))
    if "miner_kw" in aend:
        neu.miner_kw = max(0.0, float(aend["miner_kw"]))
    if "wp_kw" in aend:
        neu.wp_kw = max(0.0, float(aend["wp_kw"]))
    if "puffer_liter" in aend:
        neu.puffer_kwh_k = max(0.05, float(aend["puffer_liter"]) * 1.163 / 1000)
    if "puffer_max_t" in aend:
        neu.puffer_max_t = max(h.puffer_min_t + 5, float(aend["puffer_max_t"]))
    if "oel_kwh" in aend:
        neu.oel_kwh = max(0.0, float(aend["oel_kwh"]))
    return neu


def stunden_anpassen(stunden: list[Stunde], aend: dict[str, Any]) -> list[Stunde]:
    from dataclasses import replace

    f = float(aend.get("pv_faktor", 1.0))
    p = aend.get("preis_fest")
    return [replace(s, pv=s.pv * f, preis=float(p) if p is not None else s.preis) for s in stunden]
