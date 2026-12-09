"""„Heute“: Plan und Wirklichkeit für den laufenden Tag an einer Stelle.

Je Stunde: PV-Prognose und gemessene PV, Netzbezug/Einspeisung, Speicher (Plan + gemessen), Miner-Plan, Strompreis.
Dazu: wann der Puffer voll ist bzw. nachgeheizt werden muss, geplante Haushaltsgeräte, die besten Stunden für
große Verbraucher und ein Abgleich Prognose ↔ Messung.
"""

from __future__ import annotations

from datetime import timedelta
from typing import Any


def beste_stunden(stunden: list[dict[str, Any]], ab: int, n: int = 3) -> list[int]:
    """Die n besten kommenden Stunden für große Verbraucher: viel PV-Überschuss, sonst günstiger Preis."""
    kand = [s for s in stunden if s["h"] >= ab]
    if not kand:
        return []

    def wert(s: dict[str, Any]) -> float:
        pv = float(s.get("pv_prog") or 0)
        preis = s.get("preis")
        # 1 kWh PV-Überschuss zählt wie 30 ct Ersparnis; Preis (ct) bestraft
        return pv * 30 - (float(preis) if preis is not None else 30.0)

    return sorted(s["h"] for s in sorted(kand, key=wert, reverse=True)[:n])


def zusammenbauen(
    datum: str, jetzt_h: int, prog_w: dict[int, float], ist_h: dict[str, list[float]], fahrplan: dict[str, Any] | None,
    eplan: dict[str, Any] | None, geraete: list[dict[str, Any]],
) -> dict[str, Any]:
    """Reine Funktion: alle Quellen → Tagesansicht. prog_w: Stunde (0–23) → mittlere PV-Leistung (W)."""
    fp_h: dict[int, dict[str, Any]] = {}
    for s in (fahrplan or {}).get("stunden") or []:
        t = str(s.get("t") or "")
        if t[:10] == datum:
            fp_h.setdefault(int(t[11:13]), s)
    ep_h: dict[int, dict[str, Any]] = {}
    for s in (eplan or {}).get("stunden") or []:
        t = str(s.get("t") or "")
        if t[:10] == datum:
            ep_h.setdefault(int(t[11:13]), s)
    stunden = []
    for h in range(24):
        ist = ist_h.get(str(h))
        fp, ep = fp_h.get(h, {}), ep_h.get(h, {})
        preis = ep.get("preis") if ep.get("preis") is not None else fp.get("preis")
        stunden.append({
            "h": h,
            "pv_prog": round(prog_w.get(h, 0.0) / 1000, 2),
            "pv": round(ist[0], 2) if ist else None, "bezug": round(ist[1], 2) if ist else None, "einsp": round(ist[2], 2) if ist else None,
            "laden": round(ist[3], 2) if ist else None, "entladen": round(ist[4], 2) if ist else None,
            "miner_w": fp.get("w"), "miner_grund": fp.get("grund") or "",
            "akku": ep.get("akku") or "", "akku_grund": ep.get("akku_grund") or "", "soc": ep.get("soc"),
            "preis": preis,
        })
    bis = [s for s in stunden if s["h"] < jetzt_h]
    pv_prog_bisher = sum(s["pv_prog"] for s in bis)
    pv_ist_bisher = sum(s["pv"] or 0 for s in bis)
    out = {
        "datum": datum, "jetzt_h": jetzt_h, "stunden": stunden,
        "pv_prog_tag": round(sum(s["pv_prog"] for s in stunden), 1),
        "pv_prog_bisher": round(pv_prog_bisher, 1), "pv_ist_bisher": round(pv_ist_bisher, 1),
        "abweichung_pct": round((pv_ist_bisher - pv_prog_bisher) / pv_prog_bisher * 100) if pv_prog_bisher >= 1 else None,
        "bezug_bisher": round(sum(s["bezug"] or 0 for s in stunden), 2),
        "einsp_bisher": round(sum(s["einsp"] or 0 for s in stunden), 2),
        "puffer_voll_um": (fahrplan or {}).get("voll_um"), "nachheizen_ab": (fahrplan or {}).get("kamin_ab"),
        "miner_kwh_plan": round(sum((s["miner_w"] or 0) for s in stunden if s["h"] >= jetzt_h) / 1000, 1),
        "akku_bloecke": [b for b in (eplan or {}).get("akku_bloecke") or [] if str(b.get("von") or "")[:10] == datum and b.get("aktion") != "normal"],
        "geraete": geraete,
        "beste": beste_stunden(stunden, jetzt_h),
    }
    return out


def heute(ctrl: Any) -> dict[str, Any]:
    from homeassistant.util import dt as dt_util

    jetzt = dt_util.now()
    datum = jetzt.date().isoformat()
    prog_w: dict[int, float] = {}
    pg = getattr(ctrl, "prognose", None)
    if pg is not None and getattr(pg, "roh", None):
        t0 = jetzt.replace(hour=0, minute=0, second=0, microsecond=0)
        for ts, w in pg.stunden().items():
            t = dt_util.as_local(dt_util.utc_from_timestamp(ts))
            if t0 <= t < t0 + timedelta(days=1):
                prog_w[t.hour] = float(w)
    tag = (getattr(ctrl, "flussbilanz", None).tage if getattr(ctrl, "flussbilanz", None) else {}).get(datum) or {}
    geraete = []
    sp = getattr(ctrl, "sparen", None)
    if sp is not None:
        namen = {g["id"]: g for g in sp.cfg().get("geraete", [])}
        for gid, job in (sp.jobs or {}).items():
            g = namen.get(gid)
            if g:
                geraete.append({"name": g["name"], "icon": g.get("icon", ""), "start": job.get("start"), "status": job.get("status")})
    ep = getattr(ctrl, "eplan", None)
    out = zusammenbauen(datum, jetzt.hour, prog_w, tag.get("h") or {}, getattr(ctrl, "fahrplan", None), getattr(ep, "plan", None) if ep else None, geraete)
    out["pv_rest"] = ctrl.prog("rest") if hasattr(ctrl, "prog") else None
    out["spitze"] = getattr(ctrl, "spitze", None) or {}
    return out
