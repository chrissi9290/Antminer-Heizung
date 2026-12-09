/* Notfall-Mappe fürs Haus und Bericht für den Heizungsbauer – beide als Seite zum Drucken (oder „Als PDF speichern“) */

export const NOTFALL_HTML = `
      <section class="card" data-k="nf-card">
        <div class="card-head"><h3>🆘 Notfall-Mappe</h3><span class="badge" data-k="nf-badge">–</span></div>
        <div data-k="nf-body"><p class="dim small">lädt …</p></div>
      </section>`;

export const MONTEUR_HTML = `
    <section class="card">
      <div class="card-head"><h3>🧰 Bericht für den Heizungsbauer</h3></div>
      <p class="dim small">Alles, was der Monteur wissen will, auf ein paar Seiten: Anlage, Temperaturen im Zeitraum, die wirksame Heizkurve, Takten, Jahresarbeitszahl, hydraulischer Abgleich und Hinweise. Zum Ausdrucken oder als PDF speichern und mitgeben.</p>
      <div class="ed-actions static"><label class="dim small">Zeitraum <select data-k="mb-tage"><option value="7">7 Tage</option><option value="14" selected>14 Tage</option><option value="30">30 Tage</option><option value="60">60 Tage</option></select></label>
        <label class="dim small">Notiz für den Monteur <input data-k="mb-notiz" placeholder="z. B. Wärmepumpe taktet morgens, Bad wird nicht warm" style="min-width:260px"></label>
        <button class="primary" data-mbbau>🧾 Bericht erstellen</button><span class="ed-msg" data-k="mb-msg"></span></div>
    </section>`;

export const BERICHTE_CSS = `
.nf-l { display: grid; grid-template-columns: 1fr 1.4fr; gap: 4px 12px; font-size: 13.5px; }
.nf-l span:nth-child(odd) { color: var(--secondary-text-color); }
.nf-ed { display: grid; grid-template-columns: 1fr 1.3fr 1fr auto; gap: 4px 6px; align-items: center; margin-bottom: 4px; }
.nf-ed.zwei { grid-template-columns: 1fr 2fr auto; }
.nf-ed input, .nf-text { padding: 5px 8px; border-radius: 8px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: var(--primary-text-color); font: inherit; font-size: 13px; min-width: 0; }
.nf-text { width: 100%; box-sizing: border-box; min-height: 70px; }
.nf-sek { margin: 12px 0 4px; font-weight: 700; font-size: 13.5px; }
.nf-112 { background: rgba(229,83,75,.12); border-radius: 10px; padding: 6px 10px; font-weight: 700; margin-bottom: 8px; }
`;

const ORTE_VORSCHLAG = ["Hauptwasserhahn", "Gas-Absperrhahn", "Heizöl: Absperrung / Tank", "Zählerschrank / Hauptsicherung", "Sicherungskasten", "Heizungs-Notschalter", "PV-Wechselrichter / Akku abschalten", "Miner: Notaus / Strom", "Feuerlöscher", "Erste-Hilfe-Kasten"];
const KONTAKTE_VORSCHLAG = ["Heizungs-Notdienst", "Elektriker", "Installateur (Wasser)", "Schornsteinfeger", "Störung Strom (Netzbetreiber)", "Störung Gas", "Nachbarn", "Hausarzt", "Giftnotruf"];

/* Druckseite: eigenes Fenster mit schlichtem Layout */
export function drucken(titel, inhalt) {
  const w = window.open("", "_blank");
  if (!w) {
    alert("Das Druckfenster wurde blockiert – bitte Pop-ups für Home Assistant erlauben.");
    return;
  }
  w.document.write(`<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>${titel}</title><style>
    body { font: 11pt/1.4 -apple-system, "Segoe UI", Roboto, Arial, sans-serif; color: #111; margin: 18mm 16mm; }
    h1 { font-size: 18pt; margin: 0 0 2mm; } h2 { font-size: 13pt; margin: 7mm 0 2mm; border-bottom: 1.5px solid #f08a24; padding-bottom: 1mm; }
    .sub { color: #555; margin-bottom: 4mm; } table { width: 100%; border-collapse: collapse; margin: 2mm 0; font-size: 10pt; }
    th, td { border-bottom: 1px solid #ddd; padding: 3px 5px; text-align: left; vertical-align: top; } th { background: #f6f6f6; }
    td.z, th.z { text-align: right; white-space: nowrap; } .gross { font-size: 15pt; font-weight: 700; }
    .rot { background: #fde8e6; border-radius: 6px; padding: 3mm; font-weight: 700; font-size: 13pt; margin: 3mm 0; }
    .hinw { background: #fff6e5; border-radius: 6px; padding: 2mm 3mm; margin: 1.5mm 0; } .dim { color: #666; font-size: 9pt; }
    .zwei { display: grid; grid-template-columns: 1fr 1fr; gap: 6mm; } @media print { .nodruck { display: none; } h2 { break-after: avoid; } table { break-inside: auto; } tr { break-inside: avoid; } }
    button { font: inherit; padding: 6px 14px; border-radius: 8px; border: 0; background: #f08a24; color: #fff; cursor: pointer; }
  </style></head><body><div class="nodruck" style="text-align:right;margin-bottom:4mm"><button onclick="window.print()">🖨 Drucken / als PDF speichern</button></div>${inhalt}</body></html>`);
  w.document.close();
  setTimeout(() => {
    try {
      w.focus();
    } catch (e) {
      /* egal */
    }
  }, 200);
}

export function installBerichte(cls, h) {
  const { fmt, escapeHtml } = h;
  const esc = escapeHtml;
  const P = cls.prototype;

  /* ===================== Notfall-Mappe ===================== */
  P._nfDaten = function () {
    const m = (this._settings || {}).notfallmappe || {};
    return {
      kontakte: Array.isArray(m.kontakte) ? m.kontakte : [],
      orte: Array.isArray(m.orte) ? m.orte : [],
      sicherungen: Array.isArray(m.sicherungen) ? m.sicherungen : [],
      hinweise: m.hinweise || "",
      adresse: m.adresse || "",
    };
  };

  P._nfZeigen = function () {
    const body = this.$("nf-body");
    if (!body) return;
    this._nfEvents();
    if (this._nfEdit) return;
    const d = this._nfDaten();
    const n = d.kontakte.length + d.orte.length + d.sicherungen.length;
    this.$("nf-badge").textContent = n ? `${n} Einträge` : "leer";
    body.innerHTML = `
      <p class="dim small">Was Familie, Gäste oder ein Haussitter im Notfall wissen müssen – wo man Wasser, Gas und Strom abdreht, wen man anruft, welche Sicherung wofür ist. Ausgedruckt an den Kühlschrank oder in den Heizraum.</p>
      ${n ? `<div class="nf-sek">📞 Wichtige Nummern</div><div class="nf-l"><span>Notruf</span><b>112</b>${d.kontakte.map((k) => `<span>${esc(k.rolle)}</span><span>${esc(k.name)} ${k.telefon ? `· <a href="tel:${esc(k.telefon)}">${esc(k.telefon)}</a>` : ""}</span>`).join("")}</div>
        ${d.orte.length ? `<div class="nf-sek">📍 Wo ist …?</div><div class="nf-l">${d.orte.map((o) => `<span>${esc(o.was)}</span><span>${esc(o.wo)}</span>`).join("")}</div>` : ""}
        ${d.sicherungen.length ? `<div class="nf-sek">⚡ Sicherungen</div><div class="nf-l">${d.sicherungen.map((s) => `<span>${esc(s.nr)}</span><span>${esc(s.was)}</span>`).join("")}</div>` : ""}` : `<p>Noch leer – „Bearbeiten“ und die Vorschläge ausfüllen.</p>`}
      <div class="ed-actions static"><button class="ghost" data-nfedit>✏️ Bearbeiten</button><button class="primary" data-nfdruck>🖨 Drucken</button></div>`;
  };

  P._nfEditor = function () {
    const body = this.$("nf-body");
    const d = this._nfDaten();
    if (!d.kontakte.length) d.kontakte = KONTAKTE_VORSCHLAG.map((r) => ({ rolle: r, name: "", telefon: "" }));
    if (!d.orte.length) d.orte = ORTE_VORSCHLAG.map((w) => ({ was: w, wo: "" }));
    if (!d.sicherungen.length) d.sicherungen = [{ nr: "F1", was: "" }, { nr: "F2", was: "" }, { nr: "F3", was: "" }];
    const z = (arten, liste, felder, platz) =>
      liste.map((x) => `<div class="nf-ed ${felder.length === 2 ? "zwei" : ""}" data-nfz="${arten}">${felder.map((f, i) => `<input data-nff="${f}" value="${esc(x[f] || "")}" placeholder="${esc(platz[i])}">`).join("")}<button class="ghost small" data-nfweg>✕</button></div>`).join("");
    body.innerHTML = `
      <label class="dim small">Adresse (für Notdienste)<input class="nf-text" style="min-height:0" data-nfadr value="${esc(d.adresse)}" placeholder="Straße, Ort"></label>
      <div class="nf-sek">📞 Wichtige Nummern</div><div data-nfliste="kontakte">${z("kontakte", d.kontakte, ["rolle", "name", "telefon"], ["Wofür", "Name / Firma", "Telefon"])}</div><button class="ghost small" data-nfplus="kontakte">＋ Nummer</button>
      <div class="nf-sek">📍 Wo ist …?</div><div data-nfliste="orte">${z("orte", d.orte, ["was", "wo"], ["Was", "Wo genau (z. B. Keller links hinter der Tür)"])}</div><button class="ghost small" data-nfplus="orte">＋ Ort</button>
      <div class="nf-sek">⚡ Sicherungen</div><div data-nfliste="sicherungen">${z("sicherungen", d.sicherungen, ["nr", "was"], ["Nr.", "Wofür (z. B. Küche Steckdosen)"])}</div><button class="ghost small" data-nfplus="sicherungen">＋ Sicherung</button>
      <div class="nf-sek">📝 Sonstiges</div><textarea class="nf-text" data-nfhinw placeholder="z. B. Schlüssel beim Nachbarn, Heizung nie ganz ausschalten (Frost), Miner nur über die Hauszentrale ausschalten …">${esc(d.hinweise)}</textarea>
      <div class="ed-actions static"><button class="primary" data-nfsave>Speichern</button><button class="ghost" data-nfabbr>Abbrechen</button><span class="ed-msg" data-k="nf-msg"></span></div>
      <p class="dim small">Leere Zeilen werden nicht gespeichert.</p>`;
  };

  P._nfLesen = function () {
    const body = this.$("nf-body");
    const liste = (art, felder) =>
      [...body.querySelectorAll(`[data-nfz="${art}"]`)]
        .map((z) => Object.fromEntries(felder.map((f) => [f, z.querySelector(`[data-nff="${f}"]`).value.trim()])))
        .filter((x) => felder.slice(1).some((f) => x[f]));
    return {
      adresse: body.querySelector("[data-nfadr]").value.trim(),
      kontakte: liste("kontakte", ["rolle", "name", "telefon"]),
      orte: liste("orte", ["was", "wo"]),
      sicherungen: liste("sicherungen", ["nr", "was"]),
      hinweise: body.querySelector("[data-nfhinw]").value.trim(),
    };
  };

  P._nfDrucken = function () {
    const d = this._nfDaten();
    const s = this._settings || {};
    const o = (((this._hh || {}).vorrat || {}).oel) || {};
    const anlage = [
      s.kessel ? ["Heizung", { oel: "Ölheizung", gas: "Gasheizung", wp: "Wärmepumpe", pellets: "Pelletheizung", fernwaerme: "Fernwärme" }[s.kessel] || s.kessel] : null,
      o.aktiv && o.stand_l != null ? ["Heizöl", `${fmt(o.stand_l)} l von ${fmt(o.tank_l)} l (Stand ${o.datum ? new Date(o.datum + "T12:00").toLocaleDateString("de-DE") : "–"})`] : null,
      Number(s.speicher_kwh) ? ["Batteriespeicher", `${fmt(s.speicher_kwh, 1)} kWh`] : null,
    ].filter(Boolean);
    drucken("Notfall-Mappe", `<h1>🆘 Notfall-Mappe</h1><div class="sub">${esc(d.adresse || "")} · Stand ${new Date().toLocaleDateString("de-DE")}</div>
      <div class="rot">Notruf Feuerwehr / Rettungsdienst: 112 · Polizei: 110</div>
      <h2>📞 Wichtige Nummern</h2><table>${d.kontakte.map((k) => `<tr><th style="width:35%">${esc(k.rolle)}</th><td>${esc(k.name)}</td><td class="z gross">${esc(k.telefon)}</td></tr>`).join("") || "<tr><td>–</td></tr>"}</table>
      <h2>📍 Wo ist …?</h2><table>${d.orte.map((x) => `<tr><th style="width:35%">${esc(x.was)}</th><td>${esc(x.wo)}</td></tr>`).join("") || "<tr><td>–</td></tr>"}</table>
      ${d.sicherungen.length ? `<h2>⚡ Sicherungen</h2><table>${d.sicherungen.map((x) => `<tr><th style="width:15%">${esc(x.nr)}</th><td>${esc(x.was)}</td></tr>`).join("")}</table>` : ""}
      ${anlage.length ? `<h2>🏠 Anlage</h2><table>${anlage.map(([a, b]) => `<tr><th style="width:35%">${a}</th><td>${esc(b)}</td></tr>`).join("")}</table>` : ""}
      ${d.hinweise ? `<h2>📝 Hinweise</h2><div class="hinw">${esc(d.hinweise).replace(/\n/g, "<br>")}</div>` : ""}
      <p class="dim">Erstellt mit der Hauszentrale.</p>`);
  };

  P._nfEvents = function () {
    const card = this.$("nf-card");
    if (!card || card._ok) return;
    card._ok = true;
    card.addEventListener("click", async (ev) => {
      const t = ev.target;
      if (t.closest("[data-nfedit]")) {
        this._nfEdit = true;
        return this._nfEditor();
      }
      if (t.closest("[data-nfabbr]")) {
        this._nfEdit = false;
        return this._nfZeigen();
      }
      if (t.closest("[data-nfdruck]")) return this._nfDrucken();
      if (t.closest("[data-nfweg]")) return t.closest(".nf-ed").remove();
      const plus = t.closest("[data-nfplus]");
      if (plus) {
        const art = plus.dataset.nfplus;
        const felder = { kontakte: [["rolle", "Wofür"], ["name", "Name / Firma"], ["telefon", "Telefon"]], orte: [["was", "Was"], ["wo", "Wo genau"]], sicherungen: [["nr", "Nr."], ["was", "Wofür"]] }[art];
        this.$("nf-body").querySelector(`[data-nfliste="${art}"]`).insertAdjacentHTML("beforeend", `<div class="nf-ed ${felder.length === 2 ? "zwei" : ""}" data-nfz="${art}">${felder.map(([f, p]) => `<input data-nff="${f}" placeholder="${p}">`).join("")}<button class="ghost small" data-nfweg>✕</button></div>`);
        return;
      }
      if (t.closest("[data-nfsave]")) {
        if (await this._putSettings({ notfallmappe: this._nfLesen() })) {
          this._nfEdit = false;
          this._nfZeigen();
        }
      }
    });
  };

  /* ===================== Bericht für den Heizungsbauer ===================== */
  P._mbEvents = function () {
    const root = this.shadowRoot.querySelector('.view[data-view="heizopt"]');
    if (!root || root._mbOk) return;
    root._mbOk = true;
    root.addEventListener("click", (ev) => {
      if (ev.target.closest("[data-mbbau]")) this._mbBauen();
    });
  };

  P._mbBauen = async function () {
    const msg = this.$("mb-msg");
    const tage = Number(this.$("mb-tage").value) || 14;
    const notiz = this.$("mb-notiz").value.trim();
    msg.textContent = "Sammle Daten …";
    const cfg = this._cfg || {};
    const st = this._hass.states;
    const ende = new Date();
    const start = new Date(ende.getTime() - tage * 86400000);
    const ROLLEN = [
      ["aussentemp", "Außentemperatur"], ["hk_vorlauf", "Heizkreis Vorlauf"], ["hk_ruecklauf", "Heizkreis Rücklauf"], ["heiz_vorlauf", "Heizung Vorlauf"], ["heiz_ruecklauf", "Heizung Rücklauf"],
      ["hk2_vorlauf", "Heizkreis 2 Vorlauf"], ["hk3_vorlauf", "Heizkreis 3 Vorlauf"], ["wp_vorlauf", "Wärmepumpe Vorlauf"], ["wp_ruecklauf", "Wärmepumpe Rücklauf"], ["wp_leistung", "Wärmepumpe Leistung"],
      ["puffer_oben", "Puffer oben"], ["puffer_unten", "Puffer unten"], ["ww_temp", "Warmwasser"], ["oel_vorlauf", "Ölkessel Vorlauf"], ["oel_ruecklauf", "Ölkessel Rücklauf"], ["leistung", "Miner Leistung"],
    ].filter(([r]) => cfg[r]);
    let stat = {};
    try {
      stat = await this._hass.callWS({ type: "recorder/statistics_during_period", start_time: start.toISOString(), end_time: ende.toISOString(), statistic_ids: ROLLEN.map(([r]) => cfg[r]), period: "day", types: ["mean", "min", "max"] });
    } catch (e) {
      stat = {};
    }
    let ho = this._ho;
    try {
      ho = await this._hass.callWS({ type: "s21_heizung/heizopt", aktion: "daten" });
    } catch (e) {
      /* vorhandene Daten nehmen */
    }
    const einheit = (eid) => ((st[eid] || {}).attributes || {}).unit_of_measurement || "";
    const z = (x, n = 1) => (x == null || !Number.isFinite(Number(x)) ? "–" : fmt(Number(x), n));
    const zus = ROLLEN.map(([r, n]) => {
      const p = (stat[cfg[r]] || []).filter((x) => Number.isFinite(x.mean));
      if (!p.length) return null;
      const mean = p.reduce((a, x) => a + x.mean, 0) / p.length;
      return { n, e: einheit(cfg[r]), min: Math.min(...p.map((x) => (Number.isFinite(x.min) ? x.min : x.mean))), mean, max: Math.max(...p.map((x) => (Number.isFinite(x.max) ? x.max : x.mean))), jetzt: Number((st[cfg[r]] || {}).state) };
    }).filter(Boolean);
    // wirksame Heizkurve: je Tag Außen-Ø gegen Vorlauf-Ø
    const vlRolle = ["hk_vorlauf", "heiz_vorlauf", "wp_vorlauf"].find((r) => cfg[r] && (stat[cfg[r]] || []).length);
    const tagKey = (x) => new Date(typeof x.start === "number" ? x.start : Date.parse(x.start)).toISOString().slice(0, 10);
    let kurve = [];
    if (vlRolle && cfg.aussentemp) {
      const vl = new Map((stat[cfg[vlRolle]] || []).map((x) => [tagKey(x), x.mean]));
      kurve = (stat[cfg.aussentemp] || []).map((x) => [x.mean, vl.get(tagKey(x))]).filter(([a, b]) => Number.isFinite(a) && Number.isFinite(b)).sort((a, b) => a[0] - b[0]);
    }
    const s = this._settings || {};
    const o = ho || {};
    const NAMEN = { jaz_30: "JAZ letzte 30 Tage", jaz_365: "JAZ letzte 12 Monate", abweichung_pct: "Abweichung vom Datenblatt (%)", abtau_pct: "Abtau-Anteil (%)", trend_pct: "Trend (%)", n: "Messtage", h_wk: "Wärmeverlust (W/K)", heizgrenze: "Heizgrenze (°C)", heizlast_kw: "Heizlast (kW)", normtemp: "Norm-Außentemperatur (°C)", innen: "Innentemperatur (°C)", jahr_kwh: "Wärmebedarf im Jahr (kWh)", kwh_m2: "kWh je m² Wohnfläche" };
    const name = (k) => NAMEN[k] || k.replace(/_/g, " ");
    const liste = (arr) => (arr || []).map((x) => `<div class="hinw"><b>${esc(x.titel || "")}</b> ${esc(x.text || "")}</div>`).join("");
    const steck = o.steckbrief && o.steckbrief.ok !== false ? Object.entries(o.steckbrief).filter(([k, v]) => typeof v === "number" && !/^_/.test(k)).slice(0, 14) : [];
    const abg = (o.abgleich && o.abgleich.raeume) || [];
    msg.textContent = "";
    drucken("Bericht für den Heizungsbauer", `<h1>🧰 Bericht für den Heizungsbauer</h1>
      <div class="sub">${new Date().toLocaleDateString("de-DE")} · Zeitraum: letzte ${tage} Tage (${start.toLocaleDateString("de-DE")} – ${ende.toLocaleDateString("de-DE")})${(s.notfallmappe || {}).adresse ? ` · ${esc(s.notfallmappe.adresse)}` : ""}</div>
      ${notiz ? `<div class="hinw"><b>Anliegen:</b> ${esc(notiz)}</div>` : ""}
      <h2>Anlage</h2><table>
        <tr><th>Wärmeerzeuger</th><td>${esc({ oel: "Ölkessel", gas: "Gaskessel", wp: "Wärmepumpe", pellets: "Pelletkessel", fernwaerme: "Fernwärme", keiner: "–" }[s.kessel] || s.kessel || "–")}${o.hat_wp && s.kessel !== "wp" ? " + Wärmepumpe" : ""}${cfg.leistung ? " + Miner-Abwärme" : ""}</td></tr>
        <tr><th>Pufferspeicher</th><td>${s.puffer_liter ? fmt(s.puffer_liter) + " l" : "–"}</td></tr>
        <tr><th>Räume mit Thermostat</th><td>${fmt((o.raeume || []).length)}</td></tr>
      </table>
      <h2>Temperaturen und Leistung im Zeitraum</h2>
      ${zus.length ? `<table><tr><th>Messstelle</th><th class="z">min</th><th class="z">Ø</th><th class="z">max</th><th class="z">jetzt</th></tr>${zus.map((x) => `<tr><td>${x.n}</td><td class="z">${z(x.min)} ${x.e}</td><td class="z">${z(x.mean)} ${x.e}</td><td class="z">${z(x.max)} ${x.e}</td><td class="z">${z(x.jetzt)} ${x.e}</td></tr>`).join("")}</table>` : `<p class="dim">Keine Langzeit-Statistik verfügbar.</p>`}
      ${kurve.length >= 3 ? `<h2>Wirksame Heizkurve (Tagesmittel)</h2><table><tr><th>Außen Ø</th><th>Vorlauf Ø</th></tr>${kurve.map(([a, v]) => `<tr><td>${z(a)} °C</td><td>${z(v)} °C</td></tr>`).join("")}</table><p class="dim">Jede Zeile ein Tag – so heizt die Anlage tatsächlich, unabhängig von der eingestellten Kurve.</p>` : ""}
      ${o.vorlauf && o.vorlauf.ok ? `<h2>Vorlauftemperatur</h2><div class="hinw">${esc(o.vorlauf.text || "")}</div>` : ""}
      ${(o.takt || []).length ? `<h2>Wärmepumpe: Takten</h2>${liste(o.takt)}` : ""}
      ${o.jaz && o.jaz.ok !== false ? `<h2>Wärmepumpe: Effizienz</h2><table>${Object.entries(o.jaz).filter(([k, v]) => typeof v === "number").map(([k, v]) => `<tr><th>${esc(name(k))}</th><td class="z">${z(v, 2)}</td></tr>`).join("")}</table>` : ""}
      ${abg.length ? `<h2>Hydraulischer Abgleich je Raum</h2><table><tr><th>Raum</th><th>Urteil</th><th>Empfehlung</th></tr>${abg.map((r) => `<tr><td>${esc(r.name || "")}</td><td>${esc(r.urteil || "")}</td><td>${esc(r.rat || "")}</td></tr>`).join("")}</table><p class="dim">${esc(o.abgleich.text || "")}</p>` : ""}
      ${steck.length ? `<h2>Gebäude</h2><table>${steck.map(([k, v]) => `<tr><th>${esc(name(k))}</th><td class="z">${z(v, 1)}</td></tr>`).join("")}</table>` : ""}
      ${(o.hinweise || []).length ? `<h2>Hinweise der Hauszentrale</h2>${(o.hinweise || []).slice(0, 10).map((x) => `<div class="hinw">${esc(x.text || x.titel || String(x))}</div>`).join("")}` : ""}
      <p class="dim">Erstellt mit der Hauszentrale (Home Assistant). Werte aus der Langzeit-Statistik von Home Assistant, Tagesmittel.</p>`);
  };
}
