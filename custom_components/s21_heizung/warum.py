"""„Warum?“ – erklärt in Klartext, warum Miner, Wärmepumpe, kleine Miner, Pumpen und Verbraucher
gerade so laufen. Ohne Sprachmodell: es liest die echten Entscheidungsgrößen aus."""

from __future__ import annotations

from typing import Any


def _f(v: Any) -> float | None:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if x == x else None


def _de(x: float | None, n: int = 0, e: str = "") -> str:
    if x is None:
        return "–"
    return (f"{x:.{n}f}".replace(".", ",") + (f" {e}" if e else "")).strip()


def erklaeren(c: Any) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    from . import beobachten

    if beobachten.aktiv() or c.cfg("beobachten"):
        out.append({"geraet": "👁️ Nur beobachten", "zustand": "an", "gruende": ["Alle Entscheidungen werden berechnet, aber nichts wird geschaltet."], "art": "info"})

    # ---------------- großer Miner
    wd = getattr(c, "warum_daten", {}) or {}
    i, d = wd.get("i") or {}, wd.get("d") or {}
    g: list[str] = []
    steuerung = c.s("steuerung") if c.ent("steuerung") else None
    if c.notaus:
        g.append("⛔ NOTAUS ist aktiv – erst die Ursache beheben und quittieren.")
    if steuerung and str(steuerung).lower().startswith("hand"):
        g.append("✋ Steuerung steht auf Handbetrieb – die Automatik entscheidet nicht.")
    if d:
        g.append(f"Entscheidung der Regelung: {d.get('grund', '–')} → {_de(_f(d.get('watt')), 0, 'W')}")
    if i:
        if i.get("oben") is not None or i.get("unten") is not None:
            g.append(f"Puffer oben {_de(_f(i.get('oben')), 1, '°C')}, unten {_de(_f(i.get('unten')), 1, '°C')} – Miner aus ab unten {_de(_f(i.get('aus')), 0, '°C')}, wieder an unter {_de(_f(i.get('ein')), 0, '°C')}.")
        if i.get("pv") is not None:
            g.append(f"Verfügbarer Überschuss für den Miner: {_de(_f(i.get('pv')), 0, 'W')} (Schwelle zum Starten {_de(_f(i.get('schwelle')), 0, 'W')}).")
        if i.get("w2") is not None:
            g.append(f"Wasser aus dem Miner {_de(_f(i.get('w2')), 1, '°C')} (Grenze {_de(_f(i.get('wmax')), 0, '°C')}).")
        if i.get("kamin_stop"):
            g.append("🔥 Der Kamin heizt – der Miner pausiert (Einstellung „Kamin stoppt Miner“).")
        if i.get("p14a_w"):
            g.append(f"⚡ Netzbetreiber dimmt (§14a) auf {_de(_f(i.get('p14a_w')), 0, 'W')}.")
        if i.get("netz_max"):
            g.append(f"🏠 Hausanschluss-Grenze aktiv ({_de(_f(i.get('netz_max')), 0, 'W')}).")
        if i.get("modus"):
            g.append(f"Betriebsart: {i['modus']}.")
    st = getattr(c, "strat", None)
    if st is not None and st.aktiv() and c.cfg("strat_aktiv") and st.reserve_w() > 0:
        g.append(f"♨️ {_de(st.reserve_w(), 0, 'W')} Überschuss sind für die Wärmepumpe freigehalten (Strategie: {st.grund}).")
    em = getattr(c, "em", None)
    if c.cfg("em_aktiv") and em is not None and em.miner_w is not None:
        g.append(f"🔀 Energiemanager teilt dem Miner {_de(em.miner_w, 0, 'W')} zu (Reihenfolge: {' → '.join(getattr(em, 'rang_jetzt', []) or em.cfg()['rang'])}).")
    out.append({"geraet": "⛏️ Miner", "zustand": f"{_de(c.total_power(), 0, 'W')}" + (" · läuft" if c.running() else " · aus"), "gruende": g or ["Noch keine Entscheidung seit dem Start."], "art": "miner"})

    # ---------------- Wärmepumpe
    if st is not None and st.aktiv():
        g = []
        live = st.live()
        if not c.cfg("strat_aktiv"):
            g.append("Strategie steuert nicht (nur Empfehlung) – die Wärmepumpe folgt ihrer eigenen Regelung.")
        else:
            g.append(f"Strategie: {st.grund or '–'}.")
            heute = (st.plan[0].get("opt") or {}) if st.plan else {}
            if heute:
                g.append(f"Plan für heute: Überschuss {_de(heute.get('s'), 1, 'kWh')}, COP tagsüber {_de(heute.get('cop'), 1)} – Miner {_de(heute.get('x'), 1, 'kWh')}, Wärmepumpe {_de(heute.get('y'), 1, 'kWh')}.")
            if st.ueber:
                g.append("🔋 Puffer wird über die normale Grenze geladen (Sonne übrig, COP reicht).")
            if st.netz_jetzt:
                g.append(f"💶 Diese Stunde gehört zu den günstigsten – Puffer wird mit Netzstrom vorgeladen ({_de(st.netz_ct, 1, 'ct')}).")
            if st.vs:
                g.append(f"❄️ Kälte-Vorsorge: {st.vs['grund']}.")
            sg = getattr(c.wq, "sg", None)
            if sg is not None and (c.ent("wp_sg1") or c.ent("wp_sg2")):
                g.append(f"SG-Ready-Stufe {sg} ({c.wq.sg_grund or '–'}).")
        if live.get("cop") is not None:
            g.append(f"COP gerade {_de(live['cop'], 2)}.")
        ki = getattr(c, "ki", None)
        if ki is not None and ki.bias():
            g.append(f"🧠 Gelernte Vorliebe heute: Wärmepumpe {'+' if ki.bias() > 0 else ''}{_de(ki.bias() * 100, 0, '%')} (selbstlernende Strategie).")
        out.append({"geraet": "♨️ Wärmepumpe", "zustand": ("läuft" if live.get("laeuft") else "aus") + (f" · {_de(st.el_w(), 0, 'W')}" if st.el_w() else ""), "gruende": g, "art": "wp"})

    # ---------------- kleine Miner
    km = getattr(c, "km", None)
    if km is not None and km.cfg()["liste"]:
        g = []
        for m in km.cfg()["liste"]:
            z = km.z.get(m["id"]) or {}
            grund = z.get("grund") or "–"
            extra = km.auto_grund.get(m["id"]) if hasattr(km, "auto_grund") else ""
            g.append(f"{m['name']}: {grund}{f' · {extra}' if extra else ''} (Profil {km.akt_profil(m['id'])})")
        out.append({"geraet": "🎰 Kleine Miner", "zustand": f"{len(km.cfg()['liste'])} Geräte", "gruende": g, "art": "km"})

    # ---------------- Energiemanager-Verbraucher
    if c.cfg("em_aktiv") and em is not None:
        g = []
        for e in em.cfg()["liste"]:
            z = em.zustand.get(e["id"]) or {}
            g.append(f"{e['name']}: {'an' if z.get('an') else 'aus'}, Zuteilung {_de(em.zuteilung.get(e['id'], 0.0), 0, 'W')}" + (f" – {z['grund']}" if z.get("grund") else "") + (" – Ziel eilt" if z.get("eilt") else ""))
        if g:
            out.append({"geraet": "🔀 Energiemanager", "zustand": f"verfügbar {_de(em.verfuegbar, 0, 'W')}", "gruende": g, "art": "em"})

    # ---------------- Pumpen
    g = []
    for rolle, name in (("kuehlpumpe", "Miner-Pumpe"), ("pumpe2", "Pumpe 2"), ("pumpe_kuehler", "Notkühler-Pumpe")):
        if c.ent(rolle):
            an = c.s(rolle) == "on"
            hand = c.handb.aktiv(rolle) if hasattr(c, "handb") else False
            g.append(f"{name}: {'an' if an else 'aus'}" + (" (Handbetrieb)" if hand else " – folgt dem Miner (Vorlauf/Nachlauf)"))
    if g:
        n_an = sum(1 for x in g if ": an" in x)
        out.append({"geraet": "💧 Pumpen", "zustand": f"{n_an} von {len(g)} an", "gruende": g, "art": "pumpe"})

    # ---------------- Hauszentrale
    hs = getattr(c, "zentrale", None)
    if hs is not None and c.modul("haus") and hs.cfg()["aktiv"]:
        name = {"zuhause": "jemand zu Hause", "abwesend": "alle weg", "urlaub": "Urlaub", "schlaf": "Nachtruhe"}.get(hs.zustand, hs.zustand)
        g = [hs.grund or "–"]
        if hs.modus != "auto":
            g.append("Von Hand eingestellt")
        if hs.miner_frei() and c.cfg("leise_aktiv"):
            g.append("Niemand zu Hause → Leise-Modus der Miner ausgesetzt")
        if hs.wir_sparen:
            g.append("Heizung im Abwesend-Betrieb")
        out.append({"geraet": "🛋️ Anwesenheit", "zustand": name, "gruende": g, "art": "info"})
    wa = getattr(c, "wache", None)
    if wa is not None and c.modul("sicherheit"):
        wk = wa.wirksam()
        g = [{"aus": "Nichts scharf", "aussen": "Nur Außen-Melder lösen Alarm aus", "voll": "Jede Bewegung, Tür und jedes Fenster löst Alarm aus"}[wk]]
        if wa.modus == "auto":
            g.append("Automatisch nach Anwesenheit")
        if wa.alarm:
            g.insert(0, f"🚨 Offener Alarm: {wa.alarm.get('text')}")
        out.append({"geraet": "📹 Überwachung", "zustand": {"aus": "aus", "aussen": "nur außen", "voll": "voll scharf"}[wk], "gruende": g, "art": "warn" if wa.alarm else "info"})

    # ---------------- 7.3: Speicher, Autos, Räume, Sicherheit – mit „Ändern“-Ziel
    try:
        out.extend(_energie_punkte(c))
    except Exception:  # noqa: BLE001 – Erklärungen dürfen nie stören
        pass

    # ---------------- Notbetrieb / Ziele
    nb = getattr(c, "notbetrieb", None)
    if nb is not None and nb.aktiv:
        out.insert(0, {"geraet": "🛟 Notbetrieb", "zustand": "Ersatzregel aktiv", "gruende": list(nb.aktiv.values()), "art": "warn"})
    zi = getattr(c, "ziele", None)
    if zi is not None and zi.eingriff:
        out.append({"geraet": "🎯 Ziel-Autopilot", "zustand": "greift ein", "gruende": [zi.eingriff], "art": "info"})

    # ---------------- Auffälligkeiten
    ki = getattr(c, "ki", None)
    if ki is not None and ki.auffaellig:
        out.append({"geraet": "📉 Ungewöhnlich", "zustand": f"{len(ki.auffaellig)} Auffälligkeit" + ("en" if len(ki.auffaellig) > 1 else ""), "gruende": [f"{a['text']}: {_de(a['pct'], 1, '%')} gegenüber normal (seit {a['seit_min']} min)" for a in ki.auffaellig.values()], "art": "warn"})
    return out


def _energie_punkte(c: Any) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    gm = getattr(c, "geraete", None)
    ep = getattr(c, "eplan", None)
    akt = None
    if ep is not None and getattr(ep, "plan", None):
        from datetime import datetime

        jetzt = datetime.now().strftime("%Y-%m-%dT%H")
        akt = next((h for h in ep.plan.get("stunden") or [] if str(h.get("t") or "")[:13] == jetzt), None)
    if gm is not None:
        a = gm.anzeige()
        sp = [g for g in a.get("geraete") or [] if g["art"] == "speicher"]
        if sp:
            g: list[str] = []
            if gm.ausfall:
                g.append("⚡ Stromausfall – Speicher versorgt das Haus, große Verbraucher sind gesperrt.")
            if a.get("konflikt"):
                g.append("⚠️ " + str(a["konflikt"].get("text") or "Speicher laden sich gegenseitig"))
            if akt:
                g.append(f"Plan für diese Stunde: {akt.get('akku') or 'normal'} – {akt.get('akku_grund') or ''}".rstrip(" –"))
            if a.get("spitze_grenze") is not None:
                g.append(f"🌞 Mittagsspitze: lädt erst mit dem Teil über {a['spitze_grenze']:.0f} W Einspeisung – mittags soll Platz bleiben.")
            for x in sp:
                w = x.get("werte") or {}
                soc = w.get("soc")
                teil = f"{x['name']}: " + (f"{soc:.0f} %" if isinstance(soc, (int, float)) else "–")
                if not x.get("steuern"):
                    teil += " · regelt sich selbst (nicht von der Hauszentrale gesteuert)"
                elif x.get("aktion"):
                    teil += f" · {x['aktion']}"
                if x.get("fehler"):
                    teil += f" · ⚠️ {x['fehler']}"
                g.append(teil)
            out.append({"geraet": "🔋 Speicher", "zustand": str(a.get("aktion") or "normal"), "gruende": g, "art": "warn" if a.get("konflikt") else "info",
                        "wo": {"view": "speicher", "text": "Speicher-Seite"}})
        for x in [g for g in a.get("geraete") or [] if g["art"] in ("wallbox", "bidi")]:
            g = [str(x.get("aktion") or "keine Aktion")]
            if gm.p14a is not None:
                g.append(f"§14a: Netzbetreiber dimmt – höchstens {gm.p14a:.0f} W für steuerbare Verbraucher.")
            if getattr(gm, "notfall", False):
                g.append("🔥 Rauch-/Gasmelder hat ausgelöst – Laden gesperrt.")
            if x["art"] == "bidi":
                b = x.get("bidi") or {}
                g.append(f"Ziel {b.get('ziel_soc') or '–'} % bis {b.get('abfahrt') or '–'} Uhr" + (" · lädt zu Hause nie aus dem Netz" if b.get("extern_laden") else ""))
            out.append({"geraet": ("🚗 " if x["art"] == "wallbox" else "🔁 ") + x["name"], "zustand": str(x.get("wb_modus") or x.get("bidi_modus") or ""), "gruende": g, "art": "info",
                        "wo": {"view": "geraete", "text": "Geräte"}})
    rr = getattr(c, "raeume", None)
    if rr is not None:
        try:
            liste = rr.anzeige().get("liste") or []
        except Exception:  # noqa: BLE001
            liste = []
        auff = [r for r in liste if r.get("fenster") or (isinstance(r.get("ist"), (int, float)) and isinstance(r.get("soll"), (int, float)) and r["ist"] < r["soll"] - 1)]
        if auff:
            g = []
            for r in auff[:6]:
                if r.get("fenster"):
                    g.append(f"{r['name']}: {r.get('grund') or 'Fenster offen'}" + (" – vermutet aus Temperatursturz; „War nicht offen“ in der Raumkachel, falls falsch" if r.get("fenster_vermutet") else ""))
                else:
                    g.append(f"{r['name']}: {_de(r['ist'], 1, '°C')} statt {_de(r['soll'], 1, '°C')} – {r.get('grund') or ''}".rstrip(" –") + (" · heizt" if r.get("heizt") else " · Ventil zu? Thermostat prüfen"))
            out.append({"geraet": "🌡️ Räume", "zustand": f"{len(auff)} auffällig", "gruende": g, "art": "info", "wo": {"view": "raeume", "text": "Räume"}})
    return out
