/* Hauszentrale – Öl & Wärmepumpe (Version 8.1)
   Dashboard-Karte:  type: custom:hauszentrale-oelwp-card
   Optionen:         verlauf: true|false (24-h-Verlauf), werte: true|false (Wert-Eintragungen), titel: "…" */

const OW_VERSION = "8.1.0";

// Farben wie gewünscht: < 45 blau, 45–60 grün, > 60 orange, > 75 rot
function owFarbe(t) {
  if (!Number.isFinite(t)) return "#8b93a3";
  if (t > 75) return "#dc2626";
  if (t > 60) return "#f08a24";
  if (t >= 45) return "#22a05a";
  return "#3b82f6";
}

const OW_WERTE = [
  ["ow_wp_soll", "Wärmepumpe Puffer-Soll", "°C"],
  ["ow_wp_ein", "Wärmepumpe wieder ein unter", "°C"],
  ["ow_wp_sperre", "Wärmepumpe Sperre über Puffer Mitte", "°C"],
  ["ow_wp_max_unten", "Wärmepumpe Sperre über Puffer unten / Rücklauf", "°C"],
  ["ow_oel_ein", "Öl freigeben unter Puffer Mitte", "°C"],
  ["ow_oel_aus", "Öl sperren über Puffer Mitte", "°C"],
  ["ow_frost", "Frostschutz: Öl immer frei unter", "°C"],
  ["ow_wp_min", "Mindestlaufzeit Wärmepumpe", "min"],
  ["ow_oel_min", "Mindestzeit Öl-Freigabe", "min"],
  ["ow_heiss", "Meldung Puffer heiß über", "°C"],
];

const OW_CSS = `
  :host { display: block; }
  ha-card, .karte { padding: 14px 16px 16px; display: block; }
  h2 { margin: 0 0 10px; font-size: 18px; display: flex; align-items: center; gap: 8px; justify-content: space-between; }
  h3 { margin: 16px 0 8px; font-size: 15px; }
  .dim { color: var(--secondary-text-color); font-size: 12.5px; }
  .puffer { display: grid; grid-template-columns: repeat(auto-fit, minmax(120px, 1fr)); gap: 10px; }
  .t { border-radius: 14px; padding: 10px 12px; color: #fff; text-align: center; }
  .t .n { font-size: 12.5px; opacity: .92; }
  .t .w { font-size: 34px; font-weight: 800; line-height: 1.15; }
  .t.regel { outline: 3px solid rgba(255,255,255,.65); outline-offset: -6px; }
  .zeile { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
  .wert { background: rgba(127,127,127,.1); border-radius: 10px; padding: 6px 10px; font-size: 13px; }
  .wert b { font-size: 15px; }
  button.gross { border: 0; border-radius: 12px; padding: 10px 16px; font-size: 15px; font-weight: 700; color: #fff; cursor: pointer; }
  button.gross[disabled] { opacity: .55; cursor: not-allowed; }
  .gruen { background: #22a05a; } .rot { background: #d0453c; } .grau { background: #6b7280; } .blau { background: #2563eb; }
  .modus { display: inline-flex; border-radius: 12px; overflow: hidden; border: 1px solid rgba(127,127,127,.35); }
  .modus button { border: 0; padding: 8px 14px; font-size: 14px; background: transparent; color: inherit; cursor: pointer; }
  .modus button.an { background: #2563eb; color: #fff; font-weight: 700; }
  .gruende { margin: 8px 0 0; padding-left: 18px; font-size: 13px; }
  .werte { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 8px 14px; }
  .werte label { display: flex; justify-content: space-between; align-items: center; gap: 8px; font-size: 13px; }
  .werte label > span { white-space: nowrap; }
  #verlauf { overflow-x: auto; }
  #verlauf svg { min-width: 520px; }
  .werte input { width: 76px; padding: 4px 6px; font-size: 14px; border-radius: 8px; border: 1px solid rgba(127,127,127,.4); background: transparent; color: inherit; text-align: right; }
  svg { width: 100%; height: auto; display: block; }
  .leg { display: flex; flex-wrap: wrap; gap: 10px; font-size: 12px; color: var(--secondary-text-color); }
  .leg i { display: inline-block; width: 10px; height: 3px; margin-right: 4px; vertical-align: 3px; }
  .hinweis { background: rgba(240,160,32,.14); border-radius: 10px; padding: 8px 10px; font-size: 13px; margin: 8px 0; }
`;

class HzOelWpCard extends HTMLElement {
  static getStubConfig() { return { verlauf: true, werte: true }; }

  setConfig(config) {
    this._config = { verlauf: true, werte: true, ...(config || {}) };
  }

  getCardSize() { return 10; }

  set hass(hass) {
    const erstes = !this._hass;
    this._hass = hass;
    if (!this.shadowRoot) {
      this.attachShadow({ mode: "open" });
      this.shadowRoot.innerHTML = `<style>${OW_CSS}</style><ha-card><div class="karte" id="k"><div class="dim">lädt …</div></div></ha-card>`;
    }
    if (erstes) {
      this._laden();
      this._timer = setInterval(() => this._laden(), 30000);
    } else if (this._info) {
      this._malen();
    }
  }

  disconnectedCallback() { if (this._timer) clearInterval(this._timer); this._timer = null; }
  connectedCallback() { if (this._hass && !this._timer) { this._laden(); this._timer = setInterval(() => this._laden(), 30000); } }

  _f(eid) {
    const st = eid && this._hass.states[eid];
    if (!st) return null;
    const v = parseFloat(st.state);
    return Number.isFinite(v) ? v : null;
  }

  _fmt(v, d = 1) { return v == null ? "–" : v.toLocaleString("de-DE", { minimumFractionDigits: d, maximumFractionDigits: d }); }

  async _laden() {
    try {
      this._info = await this._hass.callWS({ type: "s21_heizung/oelwp" });
    } catch (e) {
      this.shadowRoot.getElementById("k").innerHTML = `<div class="dim">Hauszentrale nicht erreichbar: ${e.message || e}</div>`;
      return;
    }
    this._malen();
    if (this._config.verlauf && (!this._vz || Date.now() - this._vz > 300000)) this._verlauf();
  }

  _malen() {
    const k = this.shadowRoot.getElementById("k");
    const I = this._info, S = I.status || {}, R = I.rollen || {}, h = this._hass;
    if (!I.aktiv) {
      k.innerHTML = `<h2>🔥 Öl & Wärmepumpe</h2><div class="hinweis">Noch ausgeschaltet. In der Hauszentrale unter ⚙ Einstellungen › Heizung › „Öl & Wärmepumpe nach Puffer Mitte regeln“ einschalten.</div>`;
      return;
    }
    const modusSt = h.states[I.betrieb];
    const auto = !modusSt || modusSt.state !== "Hand";
    const kachel = (name, eid, wert, regel) => {
      const v = wert !== undefined ? wert : this._f(eid);
      return `<div class="t ${regel ? "regel" : ""}" style="background:${owFarbe(v)}"><div class="n">${name}</div><div class="w">${this._fmt(v, 1)}°</div></div>`;
    };
    const puffer = [];
    const p1 = R.puffer1_oben || R.puffer1_mitte || R.puffer1_unten, p2 = R.puffer_oben || R.puffer_mitte || R.puffer_unten;
    const zwei = p1 && p2;
    const gruppe = (pre, o, m, u) => {
      if (o) puffer.push(kachel(`${pre}oben`, o));
      if (m) puffer.push(kachel(`${pre}Mitte`, m));
      if (u) puffer.push(kachel(`${pre}unten`, u));
    };
    if (p1) gruppe(zwei ? "P1 " : "", R.puffer1_oben, R.puffer1_mitte, R.puffer1_unten);
    if (p2) gruppe(zwei ? "P2 " : "", R.puffer_oben, R.puffer_mitte, R.puffer_unten);
    const regel = kachel("Puffer Mitte (Regelwert)", null, S.mitte ?? null, true);

    const wpAn = S.wp_an, oelFrei = S.oel_frei;
    const vl = this._f(R.wp_vorlauf), rl = this._f(R.wp_ruecklauf), au = this._f(R.aussentemp), pw = this._f(R.wp_leistung), qw = this._f(R.wp_waerme);
    const pwW = pw == null ? null : pw < 50 ? pw * 1000 : pw; // kW oder W
    const qwW = qw == null ? null : qw < 50 ? qw * 1000 : qw;
    const cop = pwW && qwW && pwW > 50 ? qwW / pwW : null;
    const wert = (n, v, e, d = 1) => (v == null ? "" : `<span class="wert">${n} <b>${this._fmt(v, d)}</b> ${e}</span>`);

    const sperrHinweis = auto ? `title="In Automatik schaltet die Hauszentrale – zum selbst Schalten auf „Hand“ stellen"` : "";
    const zahlen = I.zahlen || {};
    k.innerHTML = `
      <h2><span>${this._config.titel || "🔥 Öl & Wärmepumpe"}</span>
        <span class="modus"><button data-m="Automatik" class="${auto ? "an" : ""}">🤖 Automatik</button><button data-m="Hand" class="${auto ? "" : "an"}">✋ Hand</button></span></h2>
      <div class="puffer">${puffer.join("")}${regel}</div>
      <div class="dim" style="margin-top:4px">Regelwert: ${S.mitte_herkunft || "–"}</div>
      <div id="verlauf"></div>

      <h3>♨️ Wärmepumpe ${S.wp_gesperrt ? `<span class="dim">· gesperrt (Puffer zu warm)</span>` : ""}</h3>
      ${R.wp_freigabe ? `<div class="zeile">
        <button class="gross ${wpAn ? "gruen" : wpAn === false ? "grau" : "rot"}" data-a="wp" ${auto ? "disabled" : ""} ${sperrHinweis}>${wpAn ? "⏻ Wärmepumpe EIN" : wpAn === false ? "⏻ Wärmepumpe AUS" : "Wärmepumpe nicht erreichbar"}</button>
        ${wert("Vorlauf", vl, "°C")}${wert("Rücklauf", rl, "°C")}${wert("Außen", au, "°C")}${wert("Leistung", pwW, "W", 0)}${wert("COP", cop, "", 2)}
      </div>` : `<div class="hinweis">Noch keine Wärmepumpe eingetragen (⚙ › Sensoren › „Wärmepumpe Ein/Aus“, z. B. climate.foxair aus ha-foxair).</div>`}

      <h3>🛢️ Ölheizung (Reserve)</h3>
      ${R.oel_freigabe ? `<div class="zeile">
        <button class="gross ${oelFrei ? "gruen" : oelFrei === false ? "rot" : "grau"}" data-a="oel" ${auto ? "disabled" : ""} ${sperrHinweis}>${oelFrei ? "✔ Öl FREIGEGEBEN" : oelFrei === false ? "✖ Öl GESPERRT" : "Öl-Shelly nicht erreichbar"}</button>
        ${R.oel_brenner ? `<span class="wert">Brenner <b>${h.states[R.oel_brenner]?.state === "on" ? "läuft" : "aus"}</b></span>` : ""}
      </div>` : `<div class="hinweis">Noch kein Öl-Shelly eingetragen (⚙ › Sensoren › „Öl-Freigabe“). Bis dahin wird Öl nicht geschaltet.</div>`}
      ${auto ? `<div class="dim" style="margin-top:6px">Automatik aktiv – die Knöpfe sind gesperrt. Zum selbst Schalten oben auf „Hand“.</div>` : `<div class="hinweis">✋ Handbetrieb: die Automatik schaltet nichts. Meldungen „Puffer heiß/kalt“ kommen trotzdem.</div>`}
      ${(S.gruende || []).length ? `<ul class="gruende">${S.gruende.map((g) => `<li>${g}</li>`).join("")}</ul>` : ""}

      ${this._config.werte ? `<h3>⚙️ Wert-Eintragungen</h3><div class="werte">${OW_WERTE.map(([key, name, e]) => {
        const eid = zahlen[key], st = h.states[eid];
        return `<label>${name}<span><input type="number" step="${e === "min" ? 1 : 0.5}" data-n="${eid}" value="${st ? st.state : ""}" ${st ? "" : "disabled"}> ${e}</span></label>`;
      }).join("")}</div>` : ""}`;
    if (this._svg) k.querySelector("#verlauf").innerHTML = this._svg;
    k.querySelectorAll("[data-m]").forEach((b) => b.addEventListener("click", () => h.callService("select", "select_option", { entity_id: I.betrieb, option: b.dataset.m }).then(() => setTimeout(() => this._laden(), 800))));
    k.querySelectorAll("[data-a]").forEach((b) => b.addEventListener("click", () => this._schalten(b.dataset.a)));
    k.querySelectorAll("[data-n]").forEach((inp) => inp.addEventListener("change", () => {
      const v = parseFloat(String(inp.value).replace(",", "."));
      if (Number.isFinite(v)) h.callService("number", "set_value", { entity_id: inp.dataset.n, value: v });
    }));
  }

  async _schalten(was) {
    const I = this._info, S = I.status || {}, h = this._hass;
    const eid = was === "wp" ? I.rollen.wp_freigabe : I.rollen.oel_freigabe;
    const an = was === "wp" ? !S.wp_an : !S.oel_frei;
    if (!eid) return;
    if (was === "oel" && !an && !confirm("Öl wirklich sperren? Dann heizt nur noch Puffer/Wärmepumpe.")) return;
    if (eid.startsWith("climate.")) await h.callService("climate", "set_hvac_mode", { entity_id: eid, hvac_mode: an ? "heat" : "off" });
    else await h.callService(eid.split(".")[0], an ? "turn_on" : "turn_off", { entity_id: eid });
    setTimeout(() => this._laden(), 1200);
  }

  async _verlauf() {
    this._vz = Date.now();
    const R = this._info.rollen || {};
    const linien = [
      [R.puffer1_oben || R.puffer_oben, "oben", "#dc2626"],
      [R.puffer1_mitte || R.puffer_mitte, "Mitte", "#22a05a"],
      [R.puffer1_unten || R.puffer_unten, "unten", "#3b82f6"],
      [R.puffer1_oben && R.puffer_oben ? R.puffer_oben : null, "P2 oben", "#f08a24"],
      [R.puffer1_unten && R.puffer_unten ? R.puffer_unten : null, "P2 unten", "#60a5fa"],
    ].filter((x) => x[0]);
    if (!linien.length) return;
    const start = new Date(Date.now() - 24 * 3600 * 1000).toISOString();
    let daten;
    try {
      daten = await this._hass.callApi("GET", `history/period/${start}?filter_entity_id=${linien.map((x) => x[0]).join(",")}&minimal_response&no_attributes`);
    } catch (e) { return; }
    const W = 700, H = 170, L = 30, T = 8, B = 20, t0 = Date.now() - 24 * 3600 * 1000;
    const reihen = linien.map(([eid, name, farbe]) => {
      const r = (Array.isArray(daten) ? daten : []).find((a) => a.length && a[0].entity_id === eid) || [];
      return { name, farbe, p: r.map((x) => [new Date(x.last_changed || x.lu * 1000).getTime(), parseFloat(x.state ?? x.s)]).filter((x) => Number.isFinite(x[1])) };
    });
    const alle = reihen.flatMap((r) => r.p.map((x) => x[1]));
    if (!alle.length) return;
    const lo = Math.floor(Math.min(30, ...alle) / 5) * 5, hi = Math.ceil(Math.max(60, ...alle) / 5) * 5;
    const X = (t) => L + ((t - t0) / (24 * 3600 * 1000)) * (W - L - 4), Y = (v) => T + (1 - (v - lo) / (hi - lo)) * (H - T - B);
    let s = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Puffer 24 Stunden">`;
    for (const g of [45, 60, 75]) if (g > lo && g < hi) s += `<line x1="${L}" x2="${W - 4}" y1="${Y(g)}" y2="${Y(g)}" stroke="${owFarbe(g + 0.1)}" stroke-dasharray="4 4" opacity=".5"/><text x="2" y="${Y(g) + 4}" font-size="10" fill="currentColor" opacity=".6">${g}°</text>`;
    for (let hh = 0; hh <= 24; hh += 6) { const t = t0 + hh * 3600000; s += `<text x="${X(t) - 10}" y="${H - 4}" font-size="10" fill="currentColor" opacity=".6">${new Date(t).getHours()} h</text>`; }
    for (const r of reihen) if (r.p.length) s += `<polyline fill="none" stroke="${r.farbe}" stroke-width="2" points="${r.p.map(([t, v]) => `${X(Math.max(t, t0)).toFixed(1)},${Y(v).toFixed(1)}`).join(" ")} ${X(Date.now()).toFixed(1)},${Y(r.p[r.p.length - 1][1]).toFixed(1)}"/>`;
    s += `</svg><div class="leg">${reihen.map((r) => `<span><i style="background:${r.farbe}"></i>${r.name}</span>`).join("")}<span>24 h</span></div>`;
    this._svg = s;
    const box = this.shadowRoot.getElementById("verlauf");
    if (box) box.innerHTML = s;
  }
}

if (!customElements.get("hauszentrale-oelwp-card")) {
  customElements.define("hauszentrale-oelwp-card", HzOelWpCard);
  window.customCards = window.customCards || [];
  window.customCards.push({ type: "hauszentrale-oelwp-card", name: "Hauszentrale – Öl & Wärmepumpe", description: "Puffer oben/Mitte/unten, Wärmepumpe, Öl-Freigabe, Automatik/Hand, Wert-Eintragungen, 24-h-Verlauf", preview: true });
  console.info(`%c HAUSZENTRALE ÖL & WP %c ${OW_VERSION} `, "background:#d0453c;color:#fff", "background:#333;color:#fff");
}
