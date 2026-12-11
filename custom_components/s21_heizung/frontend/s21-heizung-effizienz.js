import { drucken } from "./s21-heizung-berichte.js?v=7.5.0";
/* Seite „📈 Effizienz“: Autarkie-Ziel, Dauerverbraucher, PV-Gesundheit, Wärmepumpe (Takten, Abtauen, COP, Heizkurve),
   Warmwasser mit Sonnenstrom und „Was wäre wenn?“. Präfix efz-. */

export const EFZ_NAV = `<button data-view="effizienz">📈 Effizienz</button>`;

export const EFZ_HTML = `
  <div class="view" data-view="effizienz">
    <section class="card"><div class="card-head"><h3>💶 Ersparnis seit dem Neustart</h3><span class="badge" data-k="efz-sp-badge">–</span></div><div data-k="efz-sp"><p class="dim small">lädt …</p></div></section>
    <section class="card"><div class="card-head"><h3>⛏️ Mining-Abwärme-Bilanz</h3><span class="badge" data-k="efz-mb-badge">–</span></div><div data-k="efz-mb"></div></section>
    <div class="grid two">
      <section class="card"><div class="card-head"><h3>🩺 Miner-Gesundheit</h3><span class="badge" data-k="efz-mg-badge">–</span></div><div data-k="efz-mg"></div></section>
      <section class="card"><div class="card-head"><h3>🚗 Kostenlos laden – was bringt's?</h3></div><div data-k="efz-auto"></div></section>
    </div>
    <section class="card"><div class="card-head"><h3>🎉 Jahresrückblick</h3><span class="badge" data-k="efz-jr-badge">–</span></div><div data-k="efz-jr"></div></section>
    <div class="grid two">
      <section class="card"><div class="card-head"><h3>🎯 Autarkie-Ziel</h3><span class="badge" data-k="efz-a-badge">–</span></div><div data-k="efz-a"><p class="dim small">lädt …</p></div></section>
      <section class="card"><div class="card-head"><h3>🔌 Dauerverbraucher (Grundlast)</h3><span class="badge" data-k="efz-g-badge">–</span></div><div data-k="efz-g"></div></section>
    </div>
    <div class="grid two">
      <section class="card"><div class="card-head"><h3>☀️ PV-Gesundheit</h3><span class="badge" data-k="efz-p-badge">–</span></div><div data-k="efz-p"></div></section>
      <section class="card"><div class="card-head"><h3>🚿 Warmwasser mit Sonnenstrom</h3><span class="badge" data-k="efz-w-badge">–</span></div><div data-k="efz-w"></div></section>
    </div>
    <div class="grid two">
      <section class="card"><div class="card-head"><h3>💶 Stromrechnung im Voraus</h3><span class="badge" data-k="efz-r-badge">–</span></div><div data-k="efz-r"></div></section>
      <section class="card"><div class="card-head"><h3>🔌 Einspeisung & Bezug prüfen</h3><span class="badge" data-k="efz-e-badge">–</span></div><div data-k="efz-e"></div></section>
    </div>
    <section class="card"><div class="card-head"><h3>🔁 Wärmetauscher Miner → Puffer</h3><span class="badge" data-k="efz-wt-badge">–</span></div><div data-k="efz-wt"></div></section>
    <section class="card"><div class="card-head"><h3>⚖️ Tarif-Vergleich</h3><span class="badge" data-k="efz-t-badge">–</span></div><div data-k="efz-t"><p class="dim small">wird gerechnet …</p></div></section>
    <section class="card"><div class="card-head"><h3>🚰 Hydraulischer Abgleich</h3><span class="badge" data-k="efz-ab-badge">–</span></div><div data-k="efz-ab"></div></section>
    <section class="card"><div class="card-head"><h3>♨️ Wärmepumpe & Heizkurve</h3><span class="badge" data-k="efz-h-badge">–</span></div><div data-k="efz-h"></div></section>
    <section class="card"><div class="card-head"><h3>🔮 Was wäre wenn?</h3></div><div data-k="efz-x"></div></section>
  </div>`;

export const BRIEF_HTML = `
  <section class="card brief-card" data-ub="briefing"><div class="card-head"><h3 data-k="brief-t">☀️ Guten Morgen</h3><button class="ghost small" data-gehe="effizienz">📈 Effizienz</button></div><div data-k="brief"></div></section>`;

export const EFZ_CSS = `
.brief-card { background: linear-gradient(135deg, color-mix(in srgb, var(--hz-akzent, #14b8a6) 12%, var(--card-background-color, #fff)), var(--card-background-color, #fff)) !important; }
.brief-chips { display: flex; flex-wrap: wrap; gap: 6px; }
.brief-chips span { background: var(--hz-flaeche, rgba(127,127,127,.08)); border-radius: 999px; padding: 5px 12px; font-size: 13px; }
.brief-todo { display: grid; gap: 4px; margin-top: 10px; font-size: 14px; }
.efz-ring { display: flex; gap: 18px; align-items: center; flex-wrap: wrap; }
.efz-ring svg { width: 150px; height: 150px; flex: none; }
.efz-ring .bg { fill: none; stroke: rgba(127,127,127,.15); stroke-width: 14; }
.efz-ring .fg { fill: none; stroke: var(--hz-akzent, #14b8a6); stroke-width: 14; stroke-linecap: round; transition: stroke-dasharray 1s; }
.efz-ring .ziel { stroke: var(--primary-text-color); stroke-width: 3; }
.efz-ring text { fill: var(--primary-text-color); }
.efz-kz { display: grid; grid-template-columns: repeat(auto-fit, minmax(110px, 1fr)); gap: 8px; flex: 1; min-width: 220px; }
.efz-kz div { background: var(--hz-flaeche, rgba(127,127,127,.06)); border-radius: 14px; padding: 10px 12px; }
.efz-kz span { display: block; font-size: 12px; color: var(--secondary-text-color); }
.efz-kz b { font-size: 20px; font-variant-numeric: tabular-nums; }
.efz-kz small { display: block; font-size: 11.5px; color: var(--secondary-text-color); }
.efz-l { display: grid; gap: 6px; margin-top: 10px; }
.efz-l div { display: grid; grid-template-columns: 1fr 2fr auto; gap: 10px; align-items: center; font-size: 13.5px; }
.efz-l i { display: block; height: 8px; border-radius: 6px; background: linear-gradient(90deg, var(--hz-akzent, #14b8a6), var(--hz-akzent2, #6366f1)); }
.efz-bars { display: flex; gap: 3px; align-items: flex-end; height: 60px; margin: 8px 0; }
.efz-bars span { flex: 1; background: color-mix(in srgb, var(--hz-akzent, #14b8a6) 65%, transparent); border-radius: 3px 3px 0 0; min-height: 2px; }
.efz-bars span.warn { background: #f59e0b; }
.efz-tab { width: 100%; border-collapse: collapse; font-size: 13px; margin: 6px 0; }
.efz-tab th { text-align: left; color: var(--secondary-text-color); font-weight: 600; font-size: 12px; }
.efz-tab td, .efz-tab th { padding: 5px 6px; border-bottom: 1px solid rgba(127,127,127,.15); font-variant-numeric: tabular-nums; }
.efz-hin { background: color-mix(in srgb, var(--hz-akzent, #14b8a6) 9%, transparent); border-radius: 12px; padding: 10px 12px; font-size: 13.5px; margin: 8px 0; }
.efz-hin.warn { background: rgba(245,158,11,.12); }
.efz-form { display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 8px 12px; margin: 10px 0; }
.efz-form label { display: flex; flex-direction: column; gap: 4px; font-size: 12.5px; color: var(--secondary-text-color); }
.efz-form label.ck { flex-direction: row; align-items: center; gap: 8px; color: var(--primary-text-color); font-size: 14px; grid-column: 1/-1; }
.efz-form input { padding: 7px 10px; border-radius: 10px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: var(--primary-text-color); font: inherit; font-size: 14px; }
.efz-x { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 12px; margin-top: 10px; }
.efz-x > div { background: var(--hz-flaeche, rgba(127,127,127,.06)); border-radius: 16px; padding: 12px 14px; }
.efz-x b.gross { font-size: 24px; display: block; margin: 4px 0; }
`;

export function installEffizienz(cls, h) {
  const { fmt, escapeHtml } = h;
  const esc = escapeHtml;
  const P = cls.prototype;
  const eur = (v) => (v == null ? "–" : `${fmt(v, 0)} €`);

  P._efzZeigen = async function () {
    this._efzEvents();
    try {
      this._efz = await this._hass.callWS({ type: "s21_heizung/effizienz", aktion: "daten" });
    } catch (e) {
      this.$("efz-a").innerHTML = `<p class="bad-line">${esc(e.message || String(e))}</p>`;
      return;
    }
    this._efzAutarkie();
    this._efzGrund();
    this._efzPv();
    this._efzWw();
    this._efzWp();
    this._efzX();
    this._efzRech();
    this._efzEin();
    this._efzAb();
    this._efzTarife();
    this._efzWt();
    this._efzSpar();
    this._efzMg();
    this._efzAuto();
    this._efzJr();
  };

  /* ---------- 44 Miner-Gesundheit ---------- */
  P._efzMg = async function () {
    const box = this.$("efz-mg");
    if (!box) return;
    let r;
    try { r = await this._hass.callWS({ type: "s21_heizung/alltag", aktion: "miner_gesund" }); } catch (e) { box.innerHTML = `<p class="bad-line">${esc(e.message || e)}</p>`; return; }
    const m = Object.entries(r.miner || {});
    const sg = r.sensoren || [];
    const b = this.$("efz-mg-badge");
    const warn = m.some(([, x]) => x.bewertung.stufe === "warn") || sg.length;
    b.textContent = warn ? "auffällig ⚠️" : m.length ? "gut" : "lernt";
    b.className = `badge ${warn ? "warn" : m.length ? "ok" : ""}`;
    const spark = (v) => {
      const w = v.filter((x) => x != null);
      if (w.length < 2) return "";
      const mn = Math.min(...w), mx = Math.max(...w), sp = Math.max(0.001, mx - mn);
      return `<svg viewBox="0 0 120 26" style="width:120px;height:26px;vertical-align:middle"><polyline fill="none" stroke="var(--hz-akzent,#14b8a6)" stroke-width="2" points="${v.map((x, i) => (x == null ? "" : `${(i / (v.length - 1)) * 118 + 1},${24 - ((x - mn) / sp) * 22}`)).filter(Boolean).join(" ")}"/></svg>`;
    };
    box.innerHTML = `${sg.length ? `<div class="efz-hin warn">🧊 ${sg.map((x) => `${esc(x.name)} seit ${fmt(x.alt_min)} min unverändert`).join(" · ")}</div>` : ""}
      ${m.length ? m.map(([name, x]) => {
        const bw = x.bewertung, v = x.verlauf || [], j = bw.jetzt || {};
        return `<div style="margin:6px 0 10px"><b>${esc(name)}</b> <span class="dim small">${bw.stufe === "lernt" ? `lernt (${bw.tage} Tage, ab 4 Tagen)` : bw.stufe === "gut" ? "✓ unauffällig" : "⚠️ auffällig"}</span>
          <table class="efz-tab" style="width:100%;margin-top:4px">
            <tr><td>Hashrate</td><td>${j.ths != null ? fmt(j.ths, 1) + " TH/s" : "–"}</td><td>${spark(v.map((t) => t.ths))}</td></tr>
            <tr><td>Effizienz</td><td>${j.jth != null ? fmt(j.jth, 1) + " J/TH" : "–"}</td><td>${spark(v.map((t) => t.jth))}</td></tr>
            <tr><td>heißester Chip</td><td>${j.chip != null ? fmt(j.chip, 0) + " °C" : "–"}</td><td>${spark(v.map((t) => t.chip))}</td></tr>
            ${(v[v.length - 1]?.boards || []).length ? `<tr><td>Boards</td><td colspan="2">${(v[v.length - 1].boards || []).map((t, i) => `B${i + 1}: ${t != null ? fmt(t, 1) : "–"}`).join(" · ")} TH/s</td></tr>` : ""}
          </table>${(bw.punkte || []).map((p) => `<div class="efz-hin warn" style="margin-top:4px">⚠️ ${esc(p.text)}</div>`).join("")}</div>`;
      }).join("") : `<p class="dim">Noch keine Daten – braucht Braiins-OS-Miner, die direkt angebunden sind. Je Tag zählt mindestens eine halbe Stunde Betrieb.</p>`}
      <p class="dim small">Verglichen werden die letzten 3 Tage mit den 30 Tagen davor: Hashrate −5 %, Verbrauch je TH +5 %, Chips +5 K bei gleicher Wassertemperatur oder ein Board 15 % unter den anderen → Hinweis (höchstens einmal je Woche als Push).</p>`;
  };

  /* ---------- 9 Kostenlos laden (z. B. auf der Arbeit) ---------- */
  P._efzAuto = async function () {
    const box = this.$("efz-auto");
    if (!box || box.contains(this.shadowRoot.activeElement)) return;
    let r = {};
    try { r = await this._hass.callWS({ type: "s21_heizung/alltag", aktion: "auto" }); } catch (e) {}
    const z = Object.values(r.zaehler || {});
    const tage = z.flatMap((x) => Object.entries(x.tage || {}));
    const n = new Set(tage.map(([d]) => d)).size;
    const haus = tage.reduce((a, [, w]) => a + (w[0] || 0), 0);
    const preis = Number(r.festpreis || r.strompreis || 0.3);
    const v = this._efzAutoWerte || { kwh: 15, tage: 3, eta: 85 };
    const rechne = () => {
      const woche = v.kwh * v.tage * (v.eta / 100);
      return { woche, monat: woche * 4.33, jahr: woche * 52, eur_monat: woche * 4.33 * preis, eur_jahr: woche * 52 * preis };
    };
    const x = rechne();
    box.innerHTML = `${n ? `<div class="efz-hin">Gemessen: in ${n} Tag${n === 1 ? "" : "en"} <b>${fmt(haus, 1)} kWh</b> vom Auto ins Haus = <b>${fmt(haus * preis, 2)} €</b>${n >= 7 ? `, hochgerechnet ${fmt((haus / n) * 30 * preis, 0)} € im Monat` : ""}.</div>` : ""}
      <div class="ht-kz" style="grid-template-columns:repeat(3,1fr);margin-top:8px">
        <div><small>kostenlos geladen je Tag</small><input type="number" step="1" min="0" data-efzau="kwh" value="${v.kwh}" style="width:70px"> kWh</div>
        <div><small>Tage je Woche</small><input type="number" step="1" min="0" max="7" data-efzau="tage" value="${v.tage}" style="width:60px"></div>
        <div><small>Wirkungsgrad Auto → Haus</small><input type="number" step="1" min="50" max="100" data-efzau="eta" value="${v.eta}" style="width:60px"> %</div>
      </div>
      <div class="ht-kz" style="margin-top:8px"><div><small>ins Haus je Monat</small><b>${fmt(x.monat, 0)} kWh</b></div><div><small>spart je Monat</small><b>${fmt(x.eur_monat, 0)} €</b></div><div><small>im Jahr</small><b>${fmt(x.eur_jahr, 0)} €</b></div></div>
      <p class="dim small">Gerechnet mit ${fmt(preis * 100, 1)} ct/kWh. Nur sinnvoll, wenn das Auto zu Hause nicht aus dem Netz nachlädt (Einstellung „nie zu Hause aus dem Netz laden“ beim bidirektionalen Laden) und die Akku-Garantie das erlaubt.</p>`;
    box.querySelectorAll("[data-efzau]").forEach((i) => i.addEventListener("change", () => {
      this._efzAutoWerte = { ...v, [i.dataset.efzau]: Number(i.value) || 0 };
      i.blur();
      this._efzAuto();
    }));
  };

  /* ---------- 55 Jahresrückblick ---------- */
  P._efzJr = async function (jahr) {
    const box = this.$("efz-jr");
    if (!box) return;
    let r;
    try { r = await this._hass.callWS({ type: "s21_heizung/alltag", aktion: "rueckblick", ...(jahr ? { jahr } : {}) }); } catch (e) { box.innerHTML = `<p class="bad-line">${esc(e.message || e)}</p>`; return; }
    const b = this.$("efz-jr-badge");
    if (!r.tage) { b.textContent = "–"; box.innerHTML = `<p class="dim">Noch keine Aufzeichnung in ${esc(r.jahr)}.</p>`; return; }
    b.textContent = `${r.jahr}: ${fmt(r.eur, 0)} € gespart`;
    b.className = "badge ok";
    const dat = (d) => new Date(d).toLocaleDateString("de-DE", { day: "numeric", month: "long" });
    const html = `<div class="ht-kz">
        <div><small>gespart (${r.tage} Tage)</small><b>${fmt(r.eur, 2)} €</b></div>
        <div><small>Sonnenstrom</small><b>${fmt(r.pv, 0)} kWh</b></div>
        <div><small>aus dem Netz</small><b>${fmt(r.bezug, 0)} kWh</b></div>
        <div><small>Miner-Wärme</small><b>${fmt(r.miner_waerme, 0)} kWh</b></div>
        <div><small>☀️ sonnigster Tag</small><b>${dat(r.sonnigster.d)}</b><small>${fmt(r.sonnigster.pv, 1)} kWh</small></div>
        <div><small>💶 bester Tag</small><b>${dat(r.bester_tag.d)}</b><small>${fmt(r.bester_tag.eur, 2)} €</small></div>
        ${r.beste_woche ? `<div><small>🏆 beste Woche</small><b>${dat(r.beste_woche.von)}</b><small>bis ${dat(r.beste_woche.bis)} · ${fmt(r.beste_woche.eur, 2)} €</small></div>` : ""}
        <div><small>🎯 Tage ganz ohne Netz</small><b>${r.autark_tage}</b></div>
      </div>`;
    box.innerHTML = html + `<div class="ed-actions static" style="margin-top:8px"><button class="ghost small" data-efzjr-druck>🖨️ Drucken / als PDF</button><span class="dim small">Seit dem Neustart bei null (${new Date(r.von).toLocaleDateString("de-DE")} – ${new Date(r.bis).toLocaleDateString("de-DE")}).</span></div>`;
    box.querySelector("[data-efzjr-druck]").addEventListener("click", () => drucken(`Hauszentrale – Jahresrückblick ${r.jahr}`, `<h1>🎉 Jahresrückblick ${r.jahr}</h1><div class="sub">${r.tage} Tage aufgezeichnet</div>${html.replace(/class="ht-kz"/, 'class="zwei"').replace(/<small>/g, '<span class="dim">').replace(/<\/small>/g, "</span>").replace(/<b>/g, '<div class="gross">').replace(/<\/b>/g, "</div>")}
      <h2>Je Monat</h2><table><tr><th>Monat</th><th class="z">Sonne kWh</th><th class="z">Netz kWh</th><th class="z">gespart</th></tr>${Object.entries(r.monate || {}).map(([m, x]) => `<tr><td>${new Date(m + "-15").toLocaleDateString("de-DE", { month: "long" })}</td><td class="z">${fmt(x.pv, 0)}</td><td class="z">${fmt(x.bezug, 0)}</td><td class="z">${fmt(x.eur, 2)} €</td></tr>`).join("")}</table>`));
  };

  const SP_TEIL = [
    ["solar", "☀️ Solar direkt", "PV-Strom, den das Haus sofort genutzt hat × Strompreis"],
    ["speicher", "🔋 Speicher", "Strom aus dem Akku × Strompreis, abzüglich Netzstrom zum Laden"],
    ["einspeisung", "↗ Einspeisung", "eingespeister Strom × Vergütung"],
    ["auto", "🚗 Auto → Haus", "Strom aus dem Auto ins Haus × Strompreis (z. B. auf der Arbeit kostenlos geladen)"],
    ["miner", "⛏️ Miner-Wärme", "Wärme vom Miner × Öl-Preis je kWh Wärme, abzüglich Netzstrom des Miners"],
    ["wp", "♨️ Wärmepumpe", "Wärme der WP × Öl-Preis je kWh Wärme, abzüglich Netzstrom der WP"],
  ];

  P._efzSpar = async function () {
    const box = this.$("efz-sp");
    if (!box) return;
    let r;
    try {
      r = await this._hass.callWS({ type: "s21_heizung/ersparnis" });
    } catch (e) {
      box.innerHTML = `<p class="bad-line">${esc(e.message || String(e))}</p>`;
      return;
    }
    const b = this.$("efz-sp-badge");
    if (!r.tage_anzahl) {
      b.textContent = "misst noch";
      box.innerHTML = `<p class="dim">Noch keine Aufzeichnung. Die Ersparnis zählt ab dem Neustart bei null – jede Minute aus dem eigenen Energiefluss, nichts rückwirkend.</p>`;
      return;
    }
    const e2 = (v) => `${v < 0 ? "−" : ""}${fmt(Math.abs(v || 0), 2)} €`;
    b.textContent = `${e2(r.gesamt)} seit ${new Date(r.seit).toLocaleDateString("de-DE")}`;
    b.className = `badge ${r.gesamt > 0 ? "ok" : ""}`;
    const s = r.summe || {}, h = r.heute || {};
    const teile = SP_TEIL.filter(([k]) => Math.abs(s[k] || 0) >= 0.005 || Math.abs(h[k] || 0) >= 0.005);
    const max = Math.max(0.01, ...teile.map(([k]) => Math.abs(s[k] || 0)));
    const tage = Object.entries(r.tage || {}).slice(-30);
    const tmax = Math.max(0.01, ...tage.map(([, t]) => Math.abs(t.gesamt)));
    const p = r.preise || {};
    box.innerHTML = `
      <div class="efz-kz" style="margin-bottom:10px">
        <div><small class="dim">gesamt (${r.tage_anzahl} Tag${r.tage_anzahl === 1 ? "" : "e"})</small><br><b style="font-size:22px">${e2(r.gesamt)}</b></div>
        <div><small class="dim">heute</small><br><b style="font-size:22px">${e2(h.gesamt)}</b></div>
        <div><small class="dim">im Schnitt je Tag</small><br><b style="font-size:22px">${e2(r.pro_tag)}</b></div>
        <div><small class="dim">aufs Jahr</small><br><b style="font-size:22px">${r.jahr_hochgerechnet != null ? fmt(r.jahr_hochgerechnet, 0) + " €" : "–"}</b>${r.jahr_hochgerechnet == null ? `<br><small class="dim">ab 14 Tagen</small>` : ""}</div>
      </div>
      <table class="tbl" style="width:100%">
        <tr><th style="text-align:left">Baustein</th><th style="text-align:right">heute</th><th style="text-align:right">seit Start</th><th></th></tr>
        ${teile.map(([k, n, t]) => `<tr title="${esc(t)}"><td>${n}</td><td style="text-align:right">${e2(h[k])}</td><td style="text-align:right"><b>${e2(s[k])}</b></td>
          <td style="width:35%"><div style="height:8px;border-radius:4px;background:${(s[k] || 0) < 0 ? "#d0453c" : "var(--hz-akzent,#14b8a6)"};width:${Math.round((Math.abs(s[k] || 0) / max) * 100)}%"></div></td></tr>`).join("")}
      </table>
      ${tage.length > 1 ? `<div style="display:flex;align-items:flex-end;gap:2px;height:60px;margin-top:12px" title="letzte ${tage.length} Tage">${tage.map(([d, t]) => `<div title="${esc(d)}: ${e2(t.gesamt)}" style="flex:1;height:${Math.max(2, Math.round((Math.abs(t.gesamt) / tmax) * 100))}%;background:${t.gesamt < 0 ? "#d0453c" : "var(--hz-akzent,#14b8a6)"};border-radius:3px 3px 0 0"></div>`).join("")}</div>` : ""}
      <div class="ed-actions static" style="margin-top:8px"><button class="ghost small" data-efzjb>🧾 Jahresübersicht drucken / als PDF</button></div>
      <p class="dim small">Vergleich: ohne Anlage käme aller Hausstrom aus dem Netz (${fmt(p.strom, 2)} €/kWh) und die Wärme aus der Ölheizung (${fmt(p.oel_kwh, 3)} €/kWh Wärme); Einspeisung mit ${fmt(p.einspeisung, 3)} €/kWh. Preise unter ⚙ Einstellungen. Mining-Erträge sind nicht eingerechnet. Fahre mit der Maus über einen Baustein für die Rechnung.</p>`;
    this._efzSp = r;
    const jb = box.querySelector("[data-efzjb]");
    if (jb) jb.addEventListener("click", () => this._efzJahresbericht());
    this._efzMiner(r);
  };

  /* Mining-Abwärme-Bilanz je Monat: Ertrag + eingesparte Öl-Wärme − Stromkosten */
  P._efzMiner = function (r) {
    const box = this.$("efz-mb");
    if (!box) return;
    const mon = (r || {}).miner_monate || [];
    const b = this.$("efz-mb-badge");
    const relevant = mon.filter((m) => m.strom_kwh > 0.1 || m.sats > 0);
    if (!relevant.length) {
      b.textContent = "–";
      box.innerHTML = `<p class="dim">Noch keine Miner-Daten seit dem Neustart.</p>`;
      return;
    }
    const sum = relevant.reduce((a, m) => ({ e: a.e + m.ergebnis_eur, s: a.s + m.sats }), { e: 0, s: 0 });
    const e2 = (v) => `${v < 0 ? "−" : ""}${fmt(Math.abs(v || 0), 2)} €`;
    b.textContent = `${sum.e >= 0 ? "+" : ""}${e2(sum.e)} gegen Öl`;
    b.className = `badge ${sum.e >= 0 ? "ok" : "warn"}`;
    const mn = (x) => new Date(x + "-15").toLocaleDateString("de-DE", { month: "long", year: "numeric" });
    const letzter = relevant[relevant.length - 1];
    box.innerHTML = `
      <div class="efz-hin ${letzter.ergebnis_eur < 0 ? "warn" : ""}">${letzter.ergebnis_eur >= 0 ? "👍" : "⚠️"} Heizen mit dem Miner hat im ${mn(letzter.monat)} <b>${e2(Math.abs(letzter.ergebnis_eur))} ${letzter.ergebnis_eur >= 0 ? "besser" : "schlechter"}</b> abgeschnitten als nur mit Öl zu heizen.</div>
      <table class="efz-tab" style="width:100%;margin-top:8px"><tr><th style="text-align:left">Monat</th><th>Sats</th><th>Ertrag</th><th>Strom</th><th>Stromkosten</th><th>Wärme</th><th>statt Öl</th><th>Ergebnis</th></tr>
      ${relevant.map((m) => `<tr><td style="text-align:left">${mn(m.monat)}${m.tage < 28 ? ` <span class="dim small">(${m.tage} T.)</span>` : ""}</td><td>${fmt(m.sats, 0)}</td><td>${e2(m.ertrag_eur)}</td><td>${fmt(m.strom_kwh, 0)} kWh<br><span class="dim small">${fmt(m.pv_kwh, 0)} Sonne</span></td><td>${e2(m.strom_eur)}</td><td>${fmt(m.waerme_kwh, 0)} kWh</td><td>${e2(m.oel_eur)}<br><span class="dim small">${fmt(m.oel_liter, 0)} l</span></td><td><b style="color:${m.ergebnis_eur >= 0 ? "#2e9d57" : "#c2554d"}">${e2(m.ergebnis_eur)}</b></td></tr>`).join("")}
      </table>
      <p class="dim small">Ergebnis = Mining-Ertrag + Öl, das die Miner-Wärme ersetzt hat − Stromkosten (Netzstrom × Strompreis, Sonnen- und Speicherstrom × entgangene Einspeisevergütung). Nur seit dem Neustart bei null.</p>`;
  };

  /* Jahresübersicht zum Drucken (Einspeisung, Eigenverbrauch, Ersparnis je Monat) – z. B. für Steuer oder Unterlagen */
  P._efzJahresbericht = function () {
    const r = this._efzSp || {};
    const em = r.energie_monate || {};
    const sm = r.monate || {};
    const jahre = [...new Set(Object.keys(em).map((m) => m.slice(0, 4)))].sort();
    const jahr = jahre[jahre.length - 1] || String(new Date().getFullYear());
    const monate = Object.keys(em).filter((m) => m.startsWith(jahr)).sort();
    const f1 = (v) => fmt(v || 0, 1), e2 = (v) => fmt(v || 0, 2) + " €";
    const summe = monate.reduce((a, m) => { const x = em[m]; return a.map((v, i) => v + (x[i] || 0)); }, [0, 0, 0, 0, 0]);
    const eigen = (x) => Math.max(0, x[0] - x[2]);
    const zeilen = monate.map((m) => {
      const x = em[m], s = sm[m] || {};
      return `<tr><td>${new Date(m + "-15").toLocaleDateString("de-DE", { month: "long" })}</td><td class="z">${f1(x[0])}</td><td class="z">${f1(eigen(x))}</td><td class="z">${f1(x[2])}</td><td class="z">${f1(x[1])}</td><td class="z">${f1(x[3])}</td><td class="z">${f1(x[4])}</td><td class="z">${e2(s.einspeisung)}</td><td class="z">${e2(s.gesamt)}</td></tr>`;
    }).join("");
    const sEur = monate.reduce((a, m) => ({ e: a.e + ((sm[m] || {}).einspeisung || 0), g: a.g + ((sm[m] || {}).gesamt || 0) }), { e: 0, g: 0 });
    const p = r.preise || {};
    drucken(`Hauszentrale – Jahresübersicht ${jahr}`, `
      <h1>Jahresübersicht ${jahr}</h1><div class="sub">PV-Anlage, Speicher und Netz – aus der eigenen Aufzeichnung der Hauszentrale${r.seit ? ` (seit ${new Date(r.seit).toLocaleDateString("de-DE")})` : ""}. Erstellt am ${new Date().toLocaleDateString("de-DE")}.</div>
      <div class="zwei"><div><span class="dim">PV-Erzeugung</span><div class="gross">${f1(summe[0])} kWh</div></div><div><span class="dim">Einspeisung</span><div class="gross">${f1(summe[2])} kWh</div></div>
      <div><span class="dim">Eigenverbrauch (PV − Einspeisung)</span><div class="gross">${f1(Math.max(0, summe[0] - summe[2]))} kWh${summe[0] > 0 ? ` (${fmt((Math.max(0, summe[0] - summe[2]) / summe[0]) * 100, 0)} %)` : ""}</div></div><div><span class="dim">Netzbezug</span><div class="gross">${f1(summe[1])} kWh</div></div></div>
      <h2>Je Monat</h2>
      <table><tr><th>Monat</th><th class="z">PV kWh</th><th class="z">Eigenverbr. kWh</th><th class="z">Einspeisung kWh</th><th class="z">Bezug kWh</th><th class="z">Akku geladen</th><th class="z">Akku entladen</th><th class="z">Vergütung</th><th class="z">gespart gesamt</th></tr>
      ${zeilen}<tr><th>Summe</th><th class="z">${f1(summe[0])}</th><th class="z">${f1(Math.max(0, summe[0] - summe[2]))}</th><th class="z">${f1(summe[2])}</th><th class="z">${f1(summe[1])}</th><th class="z">${f1(summe[3])}</th><th class="z">${f1(summe[4])}</th><th class="z">${e2(sEur.e)}</th><th class="z">${e2(sEur.g)}</th></tr></table>
      <p class="dim">Vergütung gerechnet mit ${fmt(p.einspeisung || 0, 3)} €/kWh, Strompreis ${fmt(p.strom || 0, 2)} €/kWh. Gemessen mit den zugeordneten Sensoren der Hauszentrale (Minutenwerte, aufsummiert). Für die Abrechnung mit dem Netzbetreiber gelten die Werte des geeichten Stromzählers.</p>`);
  };

  P._efzWt = function () {
    const box = this.$("efz-wt");
    if (!box) return;
    const w = (this._efz || {}).wt || {};
    const b = this.$("efz-wt-badge");
    const be = w.bewertung || {};
    b.textContent = !w.eingerichtet ? "Fühler fehlen" : be.stufe === "reinigen" ? "reinigen" : be.stufe === "beobachten" ? "beobachten" : (w.tage || []).length ? "in Ordnung" : "misst noch";
    b.className = `badge ${be.stufe === "reinigen" ? "warn" : be.stufe === "gut" ? "ok" : ""}`;
    if (!w.eingerichtet) {
      box.innerHTML = `<p class="dim">Ordne unter ⚙ „Miner Vorlauf → Wärmetauscher“ und „Miner Rücklauf ← Wärmetauscher“ zu. Die Puffer-Seite kommt aus „Wasser Miner 1/2“ oder den eigenen Fühlern „Wärmetauscher → Puffer“. Dann misst die Hauszentrale im ruhigen Betrieb, wie gut der Wärmetauscher überträgt – und meldet, wenn er verkalkt oder verschmutzt.</p>`;
      return;
    }
    const j = w.jetzt;
    const tage = w.tage || [];
    const maxUa = Math.max(1, ...tage.map((t) => t[1]), w.neu_ua || 0);
    box.innerHTML = `
      ${j ? `<div class="efz-kpis" style="display:flex;gap:18px;flex-wrap:wrap">
        <div><div class="dim small">Abstand warm</div><b style="font-size:20px">${fmt(j.dt_warm, 1)} K</b></div>
        <div><div class="dim small">Abstand kalt</div><b style="font-size:20px">${fmt(j.dt_kalt, 1)} K</b></div>
        <div><div class="dim small">übertragen</div><b style="font-size:20px">${fmt(j.q_w / 1000, 2)} kW</b></div>
        <div><div class="dim small">Übertragung</div><b style="font-size:20px">${fmt(j.ua)} W/K</b></div></div>` : `<p class="small">Gerade keine Messung (Miner aus oder Werte fehlen).</p>`}
      ${be.mehr_k != null ? `<div class="efz-hin ${be.stufe === "reinigen" ? "warn" : ""}">${be.stufe === "reinigen" ? "⚠️" : be.stufe === "beobachten" ? "👀" : "✅"} Gegenüber dem Neuzustand braucht der Tauscher bei gleicher Leistung <b>${fmt(Math.max(0, be.mehr_k), 1)} K</b> mehr Temperaturabstand${be.verlust_pct > 0 ? ` (Übertragung −${fmt(be.verlust_pct, 0)} %)` : ""}. Hinweis ab ${fmt(be.grenze_k, 1)} K.${be.stufe === "reinigen" ? " Spülen (z. B. mit Zitronensäure) und Kreis entlüften." : ""}</div>` : `<p class="dim small">${tage.length < 7 ? `Neuzustand wird aus den ersten 7 Tagen ermittelt – bisher ${tage.length} Tage${w.heute_n ? `, heute ${w.heute_n} Messungen` : ""}.` : ""}</p>`}
      ${tage.length ? `<div class="efz-bars" title="Übertragung je Tag (W/K)">${tage.map((t) => `<span class="${w.neu_ua && t[1] < w.neu_ua * 0.85 ? "warn" : ""}" style="height:${Math.max(4, (t[1] / maxUa) * 100)}%" title="${esc(t[0])}: ${fmt(t[1])} W/K bei ${fmt(t[3] / 1000, 1)} kW, Abstand ${fmt(t[2], 1)} K"></span>`).join("")}</div>` : ""}
      <p class="dim small">Leistung aus ${esc(w.quelle_q || "")}, Puffer-Seite aus ${esc(w.puffer_quelle || "")}. Gemessen nur, wenn der Miner über 10 min ruhig läuft.
        <button class="ghost small" data-efzwtneu>Jetzt als Neuzustand (z. B. nach dem Spülen)</button></p>`;
  };

  P._efzRech = function () {
    const r = (this._efz || {}).abrechnung;
    const b = this.$("efz-r-badge");
    if (!r || (!r.summe_strom && !r.summe_heiz)) {
      b.textContent = "–";
      this.$("efz-r").innerHTML = `<p class="dim">Braucht ein paar Tage Verbrauchsdaten. Abschläge und Abrechnungsmonat trägst du unter 🔧 Heizung optimieren › Kosten ein.</p>`;
      return;
    }
    const d = r.differenz;
    b.textContent = d == null ? "kein Abschlag" : d >= 0 ? `+${fmt(d)} € Guthaben` : `${fmt(d)} € Nachzahlung`;
    b.className = `badge ${d == null ? "" : d >= 0 ? "ok" : "warn"}`;
    this.$("efz-r").innerHTML = `<div class="efz-kz"><div><span>Strom (hochgerechnet)</span><b>${eur(r.summe_strom)}</b><small>${esc(r.jahr_von || "")} – ${esc(r.jahr_bis || "")}</small></div><div><span>Heizung (${esc(r.waerme || "")})</span><b>${eur(r.summe_heiz)}</b><small>hochgerechnet</small></div><div><span>Abschläge</span><b>${r.abschlag_jahr ? eur(r.abschlag_jahr) : "–"}</b><small>im Abrechnungsjahr</small></div></div>
      ${d != null ? `<div class="efz-hin ${d < 0 ? "warn" : ""}">${d < 0 ? `⚠️ Es droht eine Nachzahlung von ca. <b>${eur(-d)}</b> – Abschlag um ca. ${eur(Math.ceil(-d / 12))}/Monat erhöhen oder gegensteuern.` : `👍 Voraussichtlich ca. <b>${eur(d)}</b> Guthaben.`}</div>` : `<p class="dim small">Trag deine Abschläge ein (🔧 Heizung optimieren › Kosten), dann siehst du, ob eine Nachzahlung droht.</p>`}
      <p class="dim small">Bisherige Monate gemessen, restliche Monate aus Verbrauch je Tag und Wärmebedarf je Außentemperatur geschätzt.</p>`;
  };

  P._efzEin = function () {
    const e = (this._efz || {}).einspeisung;
    const b = this.$("efz-e-badge");
    if (!e) {
      b.textContent = "–";
      this.$("efz-e").innerHTML = `<p class="dim">Braucht die Energiebilanz (Netz-Zähler zuordnen).</p>`;
      return;
    }
    b.textContent = e.warn ? "Abweichung ⚠️" : e.zaehler ? "passt" : "ohne Zählerstand";
    b.className = `badge ${e.warn ? "warn" : e.zaehler ? "ok" : ""}`;
    const zeile = (nm, x) => x ? `<tr><td>${nm}</td><td>${fmt(x.hz_einsp, 1)} kWh</td><td>${x.z_einsp != null ? fmt(x.z_einsp, 1) + " kWh" : "–"}</td><td>${x.abw_einsp_pct != null ? `${x.abw_einsp_pct > 0 ? "+" : ""}${fmt(x.abw_einsp_pct, 1)} %` : "–"}</td><td><b>${eur(x.eur_einsp)}</b></td></tr>
      <tr><td></td><td class="dim">Bezug ${fmt(x.hz_bezug, 1)} kWh</td><td class="dim">${x.z_bezug != null ? fmt(x.z_bezug, 1) + " kWh" : "–"}</td><td class="dim">${x.abw_bezug_pct != null ? `${x.abw_bezug_pct > 0 ? "+" : ""}${fmt(x.abw_bezug_pct, 1)} %` : "–"}</td><td class="dim">${eur(x.eur_bezug)}</td></tr>` : "";
    this.$("efz-e").innerHTML = `<table class="efz-tab"><tr><th></th><th>Hauszentrale</th><th>Zähler</th><th>Abweichung</th><th>Geld</th></tr>${zeile("Monat", e.monat)}${zeile("Jahr", e.jahr)}</table>
      <p class="dim small">Einspeisevergütung ${fmt(e.verguetung_ct, 2)} ct/kWh. ${e.zaehler ? "Weicht die Rechnung der Hauszentrale mehr als 10 % vom Zählerstand ab, stimmt ein Sensor nicht (Vorzeichen, kW statt W) – oder der Zähler." : "Mit einem Lesekopf am Stromzähler (🔧 ESP-Sensoren) und den Rollen „Stromzähler Bezug/Einspeisung“ vergleicht die Hauszentrale ihre Rechnung mit dem echten Zählerstand – so fällt auf, wenn etwas nicht stimmt."}</p>`;
  };

  P._efzAb = function () {
    const a = (this._efz || {}).abgleich;
    const b = this.$("efz-ab-badge");
    const z = (a && a.raeume) || [];
    if (!z.length) {
      b.textContent = "–";
      this.$("efz-ab").innerHTML = `<p class="dim">Braucht Räume mit Thermostaten (🌡️ Räume). Nach ein paar Heiztagen zeigt die Hauszentrale, welche Räume zu langsam warm werden und welche zu viel bekommen.</p>`;
      return;
    }
    const auff = z.filter((x) => x.urteil === "zu wenig" || x.urteil === "zu viel");
    b.textContent = auff.length ? `${auff.length} Räume auffällig` : "ausgeglichen";
    b.className = `badge ${auff.length ? "warn" : "ok"}`;
    this.$("efz-ab").innerHTML = `<p class="small">${esc(a.text || "")}</p><table class="efz-tab"><tr><th>Raum</th><th>Aufheizen</th><th>Ventil offen</th><th>Ziel erreicht</th><th>Einschätzung</th></tr>
      ${z.map((x) => `<tr><td>${esc(x.name)}</td><td>${x.rate != null ? fmt(x.rate, 2) + " K/h" : "–"}</td><td>${x.ventil != null ? fmt(x.ventil) + " %" : "–"}</td><td>${x.erreicht != null ? fmt(x.erreicht) + " %" : "–"}</td><td>${x.urteil === "ok" ? "✅" : x.urteil === "?" ? "…" : `⚠️ <b>${esc(x.urteil)}</b><br><span class="dim">${esc(x.rat)}</span>`}</td></tr>`).join("")}</table>
      <p class="dim small">Danach die Heizkurve um 1–2 K senken – das Haus wird gleichmäßiger warm und die Wärmepumpe/der Kessel läuft effizienter. Mehr unter 🔧 Heizung optimieren.</p>`;
  };

  P._efzTarife = async function (neu) {
    const box = this.$("efz-t");
    if (!box || (box.contains(this.shadowRoot.activeElement) && !neu)) return;
    let r;
    try {
      r = await this._hass.callWS({ type: "s21_heizung/effizienz", aktion: "tarife" });
    } catch (e) {
      box.innerHTML = `<p class="bad-line">${esc(e.message || String(e))}</p>`;
      return;
    }
    const b = this.$("efz-t-badge");
    if (!r.ok) {
      b.textContent = "–";
      box.innerHTML = `<p class="dim">${esc(r.grund)}</p>`;
      return;
    }
    b.textContent = r.guenstigste ? `günstigster: ${r.guenstigste}` : "–";
    b.className = "badge ok";
    const z = r.zeilen || [];
    const min = Math.min(...z.filter((x) => x.eur != null).map((x) => x.eur));
    this._efzTar = z.map((x) => ({ name: x.name, art: x.art, ct: x.ct || 0, aufschlag_ct: x.aufschlag_ct || 0, grund_eur_monat: x.grund_eur_monat || 0 }));
    box.innerHTML = `<p class="small">Dein Netzbezug: <b>${fmt(r.bezug_kwh)} kWh/Jahr</b> <span class="dim">(${esc(r.quelle)})</span>${r.spot_mittel_ct != null ? ` · Börse gewichtet mit deinem Verbrauch: ${fmt(r.spot_mittel_ct, 1)} ct netto` : ""}</p>
      <table class="efz-tab"><tr><th>Tarif</th><th>Art</th><th>Arbeitspreis / Aufschlag</th><th>Grundpreis</th><th>Ø je kWh</th><th>im Jahr</th><th></th></tr>
      ${z.map((x, i) => `<tr><td><input data-efzt="${i}:name" value="${esc(x.name)}" style="width:100%"></td><td><select data-efzt="${i}:art"><option value="fest" ${x.art !== "dynamisch" ? "selected" : ""}>fest</option><option value="dynamisch" ${x.art === "dynamisch" ? "selected" : ""}>dynamisch</option></select></td>
        <td>${x.art === "dynamisch" ? `<input type="number" step="0.1" data-efzt="${i}:aufschlag_ct" value="${x.aufschlag_ct || 0}" style="width:80px"> ct Aufschlag` : `<input type="number" step="0.1" data-efzt="${i}:ct" value="${x.ct || 0}" style="width:80px"> ct`}</td>
        <td><input type="number" step="0.5" data-efzt="${i}:grund_eur_monat" value="${x.grund_eur_monat || 0}" style="width:70px"> €/M</td><td>${x.ct_mittel != null ? fmt(x.ct_mittel, 1) + " ct" : "–"}</td>
        <td><b>${x.eur != null ? eur(x.eur) : esc(x.hinweis || "–")}</b>${x.eur != null && x.eur > min ? `<br><span class="dim">+${eur(x.eur - min)}</span>` : x.eur === min ? "<br>✅" : ""}</td><td><button class="ghost small" data-efztweg="${i}">✕</button></td></tr>`).join("")}</table>
      <div class="ed-actions static"><button class="ghost small" data-efztneu>＋ Tarif</button><button class="primary small" data-efztsave>Speichern & rechnen</button></div>
      ${r.profil ? `<p class="dim small">Verbrauchsprofil: ${esc(r.profil)}.</p>` : ""}
      ${r.einspeisung ? (() => {
        const e = r.einspeisung;
        const besser = e.markt_eur != null && e.markt_eur > e.fest_eur;
        return `<h4 style="margin:12px 0 4px">↗ Einspeisung: feste Vergütung oder Börse?</h4>
          <table class="efz-tab"><tr><th>Modell</th><th>je kWh</th><th>im Jahr (${fmt(e.kwh_jahr)} kWh, aus ${e.tage} Tagen hochgerechnet)</th></tr>
          <tr><td>Feste Vergütung (EEG)</td><td>${fmt(e.fest_ct, 2)} ct</td><td><b>${eur(e.fest_eur)}</b>${!besser ? " ✅" : ""}</td></tr>
          ${e.markt_ct != null ? `<tr><td>Börsenwert deiner Einspeisung</td><td>${fmt(e.markt_ct, 2)} ct <span class="dim small">(Tagesmittel ${fmt(e.spot_tag_ct, 1)} ct)</span></td><td><b>${eur(e.markt_eur)}</b>${besser ? " ✅" : ""}</td></tr>` : ""}</table>
          <p class="dim small">Börsenwert = Börsenpreis der letzten 4 Wochen zu den Uhrzeiten, in denen du wirklich einspeist (mittags ist er meist am niedrigsten). Bei Direktvermarktung kommen noch Gebühren dazu; über 100 kWp gelten andere Regeln.</p>`;
      })() : ""}
      <p class="dim small">${esc(r.hinweis || "")} Dynamischer Aufschlag = alles außer Börsenpreis: Netzentgelt, Steuern, Umlagen, Marge (meist 15–22 ct brutto). Börsenpreise: energy-charts.info (Fraunhofer ISE, CC BY 4.0).</p>`;
  };

  /* ---------- Morgen-Briefing (Übersicht) ---------- */
  P._briefZeigen = async function () {
    const box = this.$("brief");
    if (!box) return;
    if (this._briefAt && Date.now() - this._briefAt < 15 * 60e3 && box.innerHTML) return;
    this._briefAt = Date.now();
    let b;
    try {
      b = await this._hass.callWS({ type: "s21_heizung/effizienz", aktion: "briefing" });
    } catch (e) {
      return;
    }
    const h = new Date().getHours();
    const gruss = h < 11 ? "Guten Morgen" : h < 17 ? "Hallo" : "Guten Abend";
    const chips = [];
    if (b.wetter) chips.push(`🌡️ ${fmt(b.wetter.min)}–${fmt(b.wetter.max)} °C`);
    if (b.pv_kwh != null) chips.push(`☀️ ca. ${fmt(b.pv_kwh, 0)} kWh PV`);
    if (b.preise) chips.push(`⚡ Ø ${fmt(b.preise.mittel, 1)} ct · günstig ${b.preise.billig.map((x) => x[0] + " Uhr").join(", ")}`);
    const plan = (b.plan || []).map((p) => `${p.aktion === "laden" ? "🔌" : "⏸"} ${esc(p.von)}–${esc(p.bis)} ${p.aktion === "laden" ? "Speicher laden" : "Speicher halten"}`);
    this.$("brief-t").textContent = `${gruss}${b.satz ? " – " + b.satz : ""}`;
    box.innerHTML = `<div class="brief-chips">${chips.map((c) => `<span>${c}</span>`).join("")}${plan.map((c) => `<span>${c}</span>`).join("")}</div>
      ${(b.punkte || []).length ? `<div class="brief-todo">${b.punkte.map((p) => `<div>${p.ic} ${esc(p.t)}</div>`).join("")}</div>` : `<div class="dim small">✅ Nichts zu tun – alles läuft.</div>`}`;
  };

  P._efzAutarkie = function () {
    const box = this.$("efz-a");
    if (box.contains(this.shadowRoot.activeElement)) return;
    const a = (this._efz || {}).autarkie || {};
    const ziel = Number((this._settings || {}).autarkie_ziel) || 0;
    const j = (a.jahr || {}).autarkie;
    const r = 60, U = 2 * Math.PI * r;
    const pct = Number.isFinite(j) ? Math.max(0, Math.min(100, j)) : 0;
    const zw = (ziel / 100) * 2 * Math.PI - Math.PI / 2;
    this.$("efz-a-badge").textContent = ziel ? (a.erreicht ? "Ziel erreicht 🎉" : `noch ${fmt(a.fehlt_pct, 0)} %`) : "kein Ziel";
    this.$("efz-a-badge").className = `badge ${a.erreicht ? "ok" : ""}`;
    const kz = [["Heute", a.tag], ["Monat", a.monat], ["Jahr", a.jahr]].map(([n, x]) => `<div><span>${n}</span><b>${x && x.autarkie != null ? fmt(x.autarkie, 0) + " %" : "–"}</b><small>Netz ${x ? fmt(x.netz_kwh, 1) : "–"} kWh</small></div>`).join("");
    const nv = (a.netz_verbraucher || []);
    const mx = Math.max(1, ...nv.map((x) => x.kwh));
    box.innerHTML = `<div class="efz-ring"><svg viewBox="0 0 150 150"><circle cx="75" cy="75" r="${r}" class="bg"/><circle cx="75" cy="75" r="${r}" class="fg" stroke-dasharray="${(U * pct) / 100} ${U}" transform="rotate(-90 75 75)"/>
        ${ziel ? `<line class="ziel" x1="${75 + Math.cos(zw) * 50}" y1="${75 + Math.sin(zw) * 50}" x2="${75 + Math.cos(zw) * 70}" y2="${75 + Math.sin(zw) * 70}"/>` : ""}
        <text x="75" y="78" text-anchor="middle" style="font-size:28px;font-weight:800">${Number.isFinite(j) ? fmt(j, 0) + " %" : "–"}</text><text x="75" y="98" text-anchor="middle" style="font-size:11px;fill:var(--secondary-text-color)">autark ${new Date().getFullYear()}</text></svg>
        <div class="efz-kz">${kz}</div></div>
      ${nv.length ? `<p class="small" style="margin:12px 0 0"><b>Wer zieht diesen Monat Netzstrom?</b></p><div class="efz-l">${nv.map((x) => `<div><span>${esc(x.name)}</span><i style="width:${(x.kwh / mx) * 100}%"></i><b>${fmt(x.kwh, 1)} kWh</b></div>`).join("")}</div>` : ""}
      <div class="efz-form"><label>Mein Ziel (Autarkie im Jahr)<input type="number" min="0" max="100" step="5" data-efzset="autarkie_ziel" value="${ziel || ""}" placeholder="z. B. 70"></label></div>
      <p class="dim small">Autarkie = Anteil des Verbrauchs, der nicht aus dem Netz kommt (Sonne und Speicher). Gerechnet aus der Energiebilanz der Hauszentrale.</p>`;
  };

  P._efzGrund = function () {
    const g = (this._efz || {}).grundlast || {};
    const b = this.$("efz-g-badge");
    b.textContent = g.w != null ? `${fmt(g.w)} W · ${esc(g.urteil || "")}` : "misst noch";
    b.className = `badge ${g.urteil === "hoch" || g.urteil === "sehr hoch" ? "warn" : g.w != null ? "ok" : ""}`;
    if (g.w == null) {
      this.$("efz-g").innerHTML = `<p class="dim">Die Grundlast wird nachts zwischen 1 und 5 Uhr gemessen – nach der ersten Nacht steht hier, was dauernd Strom zieht. ${g.n ? "" : "Dafür braucht es einen Netz-Zähler (und PV-Erzeugung, falls vorhanden)."}</p>`;
      return;
    }
    const n = (g.naechte || []).slice(-30);
    const mx = Math.max(1, ...n.map((x) => x[1]));
    const gr = g.geraete || [];
    const gmx = Math.max(1, ...gr.map((x) => x.w));
    this.$("efz-g").innerHTML = `<div class="efz-kz"><div><span>Grundlast</span><b>${fmt(g.w)} W</b><small>läuft immer</small></div><div><span>Im Jahr</span><b>${fmt(g.kwh_jahr)} kWh</b><small>8 760 Stunden</small></div><div><span>Kostet</span><b>${eur(g.eur_jahr)}</b><small>pro Jahr</small></div>${g.trend_w != null ? `<div><span>ggü. vor 2 Wochen</span><b>${g.trend_w > 0 ? "+" : ""}${fmt(g.trend_w)} W</b><small>${g.trend_w > 15 ? "gestiegen – neues Gerät?" : g.trend_w < -15 ? "gesunken 👍" : "gleich"}</small></div>` : ""}</div>
      <div class="efz-bars" title="Grundlast je Nacht">${n.map((x) => `<span style="height:${(x[1] / mx) * 100}%" title="${esc(x[0])}: ${fmt(x[1])} W"></span>`).join("")}</div>
      ${gr.length ? `<p class="small"><b>Gemessene Geräte (nachts)</b></p><div class="efz-l">${gr.map((x) => `<div><span>${esc(x.name)}</span><i style="width:${(x.w / gmx) * 100}%"></i><b>${fmt(x.w, 1)} W · ${eur(x.eur_jahr)}/J</b></div>`).join("")}</div>` : `<p class="dim small">Tipp: Mit Shelly- oder Tasmota-Steckdosen (🧩 Geräte › Direkt verbunden) siehst du hier jedes Gerät einzeln.</p>`}
      ${g.urteil === "hoch" || g.urteil === "sehr hoch" ? `<div class="efz-hin warn">💡 Typisch sind 60–150 W. Häufige Stromfresser: alte Kühl-/Gefriergeräte, Umwälzpumpen ohne Regelung, Server/NAS, Aquarien, Router-Netzteile, Standby von TV/Receiver. Mit einer Messsteckdose nacheinander abklemmen.</div>` : ""}`;
  };

  P._efzPv = function () {
    const p = (this._efz || {}).pv || {};
    const b = this.$("efz-p-badge");
    const l = p.letzte || [];
    b.textContent = p.status === "warn" ? "Auffällig" : l.length ? "in Ordnung" : "misst noch";
    b.className = `badge ${p.status === "warn" ? "warn" : l.length ? "ok" : ""}`;
    const basis = p.ratio_ueblich;
    this.$("efz-p").innerHTML = l.length ? `${p.text ? `<div class="efz-hin warn">⚠️ ${esc(p.text)}</div>` : `<p class="small">Die Anlage liefert wie üblich${basis ? ` (ca. ${basis} % der Prognose)` : ""}.</p>`}
      <div class="efz-bars" title="Ertrag im Verhältnis zur Prognose, je Tag">${l.map((x) => `<span class="${basis && x.pct < basis * 0.65 ? "warn" : ""}" style="height:${Math.min(100, x.pct / 1.5)}%" title="${esc(x.d)}: ${fmt(x.ist, 1)} von ${fmt(x.prog, 1)} kWh (${x.pct} %)"></span>`).join("")}</div>
      ${p.profil_text ? `<p class="small">🕐 ${esc(p.profil_text)}</p>` : ""}${p.trend_text ? `<p class="small">${esc(p.trend_text)}</p>` : ""}
      <p class="dim small">Vergleicht den Ertrag jeden Tag mit der Prognose. Liegt er mehrere Tage deutlich darunter (Schnee, Schmutz, Ausfall eines Strangs), kommt eine Meldung.</p>`
      : `<p class="dim">Braucht PV-Erzeugung (Sensor) und die PV-Prognose – nach einigen Tagen steht hier, ob die Anlage normal liefert.</p>`;
  };

  P._efzWw = function () {
    const box = this.$("efz-w");
    if (box.contains(this.shadowRoot.activeElement)) return;
    const s = this._settings || {};
    const st = (this._efz || {}).ww_sonne || {};
    const an = !!Number(s.ww_sonne_aktiv);
    this.$("efz-w-badge").textContent = !an ? "aus" : st.an ? "lädt ☀️" : "wacht";
    this.$("efz-w-badge").className = `badge ${st.an ? "ok" : ""}`;
    const n = (k, l, d, step = 1) => `<label>${l}<input type="number" step="${step}" data-efzset="${k}" value="${esc(String(s[k] ?? d))}"></label>`;
    const ents = Object.keys(this._hass.states).filter((x) => /^(switch|input_boolean)\./.test(x)).sort();
    box.innerHTML = `<p class="small">Mittags mit Sonnenstrom das Warmwasser höher laden – dann braucht es abends keinen Netzstrom dafür.</p>
      ${an && st.grund ? `<div class="efz-hin">${st.an ? "☀️" : "⏳"} ${esc(st.grund)}${st.ww != null ? ` · Warmwasser ${fmt(st.ww, 1)} °C → ${fmt(st.ziel)} °C` : ""}</div>` : ""}
      ${an && st.hinweis ? `<div class="efz-hin warn">💡 ${esc(st.hinweis)}</div>` : ""}
      <div class="efz-form"><label class="ck"><input type="checkbox" data-efzset="ww_sonne_aktiv" ${an ? "checked" : ""}> einschalten</label>
        ${n("ww_sonne_ziel", "Warmwasser bis (°C)", 55)}${n("ww_sonne_ab_w", "ab Überschuss (W)", 1500, 100)}${n("ww_sonne_von", "von (Uhr)", 10)}${n("ww_sonne_bis", "bis (Uhr)", 16)}
        <label>Heizstab-Schalter (leer = Wärmepumpe)<input list="efz-dl" data-efzset="ww_sonne_schalter" value="${esc(s.ww_sonne_schalter || "")}" placeholder="switch.heizstab"><datalist id="efz-dl">${ents.map((x) => `<option value="${x}">`).join("")}</datalist></label>
        ${n("ww_sonne_leistung_w", "Leistung Heizstab (W)", 2000, 100)}</div>
      <p class="dim small">Mit Heizstab: an bei genug Überschuss (2 min), aus bei Netzbezug (3 min) oder am Ziel. Ohne Heizstab: einmal am Tag „Warmwasser einmal laden“ der Wärmepumpe (Rolle unter ⚙ Sensoren zuordnen).</p>`;
  };

  P._efzWp = function () {
    const d = this._efz || {};
    const wp = d.wp;
    const hk = wp ? wp.berater : d.heizkurve;
    const b = this.$("efz-h-badge");
    let html = "";
    if (wp) {
      const t = wp.takt || {};
      b.textContent = t.urteil === "taktet" ? "taktet ⚠️" : t.urteil === "oft" ? "startet oft" : wp.jaz ? `JAZ ${fmt(wp.jaz.cop, 2)}` : "misst";
      b.className = `badge ${t.urteil === "taktet" ? "warn" : "ok"}`;
      html += `<div class="efz-kz"><div><span>Starts letzte Stunde</span><b>${t.jetzt_h ?? "–"}</b><small>heute ${t.heute ?? "–"}</small></div><div><span>Ø Laufzeit</span><b>${t.lauf_min != null ? fmt(t.lauf_min) + " min" : "–"}</b><small>letzte 7 Tage</small></div><div><span>Kurzläufe</span><b>${t.kurz_anteil != null ? fmt(t.kurz_anteil) + " %" : "–"}</b><small>der Starts</small></div><div><span>Arbeitszahl 30 Tage</span><b>${wp.jaz ? fmt(wp.jaz.cop, 2) : "–"}</b><small>${wp.jaz ? `${fmt(wp.jaz.th)} kWh Wärme / ${fmt(wp.jaz.el)} kWh Strom` : "braucht Strom- und Wärmewerte"}</small></div></div>
        ${t.rat ? `<div class="efz-hin warn">🔁 ${esc(t.rat)}</div>` : ""}`;
      const m = wp.monate || [];
      if (m.length) html += `<p class="small" style="margin-top:12px"><b>Effizienz und Abtauen je Monat</b></p><table class="efz-tab"><tr><th>Monat</th><th>Strom</th><th>Wärme</th><th>COP</th><th>Starts/Tag</th><th>Ø Lauf</th><th>Abtauungen</th><th>Abtau-Anteil</th></tr>
        ${m.slice().reverse().map((x) => `<tr><td>${esc(x.monat)}</td><td>${fmt(x.el)} kWh</td><td>${fmt(x.th)} kWh</td><td><b>${x.cop != null ? fmt(x.cop, 2) : "–"}</b></td><td>${fmt(x.starts_tag, 1)}</td><td>${x.lauf_min != null ? fmt(x.lauf_min) + " min" : "–"}</td><td>${fmt(x.abtau_n)}</td><td>${x.abtau_anteil != null ? fmt(x.abtau_anteil, 1) + " %" : "–"}</td></tr>`).join("")}</table>
        <p class="dim small">Abtau-Anteil = Wärme, die fürs Abtauen draufgeht. Über 10 % bei Temperaturen um 0 °C: Verdampfer reinigen lassen oder Aufstellort prüfen (Luftkurzschluss, Schnee).</p>`;
    } else {
      b.textContent = hk && hk.kurve_neu ? "Vorschlag da" : "–";
      b.className = "badge";
    }
    if (hk) {
      const bins = (hk.bins || []).filter((x) => x.vl_neu != null);
      html += `<p class="small" style="margin-top:12px"><b>📉 Heizkurve automatisch einstellen</b></p>
        ${hk.hinweis ? `<p class="dim small">${esc(hk.hinweis)}</p>` : ""}
        ${bins.length ? `<table class="efz-tab"><tr><th>Außen</th><th>Vorlauf heute</th><th>reicht auch</th><th>kältester Raum</th></tr>${bins.map((x) => `<tr><td>${fmt(x.aussen)} °C</td><td>${fmt(x.vl, 1)} °C</td><td><b>${fmt(x.vl_neu, 1)} °C</b></td><td>${x.raum ? `${esc(x.raum)} (${x.kalt >= 0 ? "+" : ""}${fmt(x.kalt, 1)} K)` : "–"}</td></tr>`).join("")}</table>` : ""}
        ${hk.kurve_neu ? `<div class="efz-hin">💡 Vorschlag: Heizkurve ${hk.steigung ? `von Steigung ${fmt(hk.steigung[0], 2)} auf <b>${fmt(hk.steigung[1], 2)}</b>` : "etwas flacher"} – ${hk.cop_plus_pct ? `die Wärmepumpe arbeitet dann ca. <b>${fmt(hk.cop_plus_pct, 1)} %</b> effizienter` : "weniger Vorlauf heißt weniger Verluste"}${hk.eur_jahr ? `, spart rund <b>${eur(hk.eur_jahr)}</b> im Jahr` : ""}. Am Regler in kleinen Schritten (−1 bis −2 K) umstellen und ein paar Tage beobachten.</div>` : ""}
        ${hk.puffer ? `<p class="small">🛢️ Der Puffer müsste heute nur ${fmt(hk.puffer.noetig, 1)} °C haben (eingestellt ${fmt(hk.puffer.eingestellt)} °C)${hk.puffer.cop_plus_pct > 0 ? ` – ${fmt(hk.puffer.cop_plus_pct, 1)} % mehr COP` : ""}.</p>` : ""}`;
    }
    if (!html) html = `<p class="dim">Keine Wärmepumpe mit Messwerten und noch keine Heizkurven-Daten. Ordne Wärmepumpe Leistung (oder Strom-/Wärmezähler), Außentemperatur und Heizkreis-Vorlauf zu.</p>`;
    this.$("efz-h").innerHTML = html;
  };

  P._efzX = function (r) {
    const box = this.$("efz-x");
    if (box.contains(this.shadowRoot.activeElement) && !r) return;
    if (r) this._efzXr = r;
    r = this._efzXr;
    const plus = this._efzPlus || 5;
    let erg = "";
    if (r) {
      const t = [];
      if (r.pv) t.push(`<div><span class="dim small">☀️ ${fmt(r.pv.plus_kwp, 1)} kWp mehr PV</span><b class="gross">${eur(r.pv.ersparnis_eur)}/Jahr</b><small class="dim">ca. ${fmt(r.pv.mehr_kwh)} kWh mehr Erzeugung · bei ${fmt(r.kwp, 1)} kWp heute</small></div>`);
      else if (r.tage < 7) t.push(`<div><span class="dim small">☀️ Mehr PV</span><p class="dim small">Noch ${fmt(r.tage, 1)} von 7 Messtagen – der Energieplan muss eingeschaltet sein.</p></div>`);
      if (r.tarif) t.push(`<div><span class="dim small">⚡ Dynamischer Tarif statt Festpreis</span><b class="gross">${r.tarif.vorteil_dyn_eur >= 0 ? "spart " : "kostet "}${eur(Math.abs(r.tarif.vorteil_dyn_eur))}/Jahr</b><small class="dim">fest ${eur(r.tarif.fest_eur)} · dynamisch ${eur(r.tarif.dyn_eur)} (mit deinem Verbrauch${r.kap ? " und Speicher" : ""})</small></div>`);
      if (r.wp) t.push(`<div><span class="dim small">♨️ ${r.hat_wp ? "Wärmepumpe statt Kessel" : "Wärmepumpe statt Öl/Gas"}</span><b class="gross">${r.wp.ersparnis_eur >= 0 ? "spart " : "kostet "}${eur(Math.abs(r.wp.ersparnis_eur))}/Jahr</b><small class="dim">${fmt(r.wp.waerme_kwh)} kWh Wärme/Jahr · JAZ ca. ${fmt(r.wp.jaz, 2)} · Wärmepumpe ${eur(r.wp.wp_eur)} statt ${eur(r.wp.oel_eur)}</small></div>`);
      erg = t.length ? `<div class="efz-x">${t.join("")}</div><p class="dim small">Hochgerechnet aus deinen gemessenen Stunden (Jahreszeit der Messung prägt das Ergebnis) bzw. aus dem gelernten Wärmebedarf und typischen Monatstemperaturen. Ohne Anschaffungskosten und Förderung.</p>` : `<p class="dim small">Für die Rechnung fehlen noch Daten: gemessene Tage (Energieplan an) bzw. der gelernte Wärmebedarf des Hauses.</p>`;
    }
    box.innerHTML = `<div class="efz-form" style="grid-template-columns:repeat(auto-fit,minmax(180px,max-content));align-items:end"><label>Mehr PV (kWp)<input type="number" min="0" max="50" step="0.5" data-efzplus value="${plus}"></label><button class="primary" data-efzrech>Rechnen</button></div>${erg}
      <p class="dim small">Auch: „Lohnt sich ein größerer Speicher?“ auf der Seite 🔋 Speicher.</p>`;
  };

  P._efzEvents = function () {
    const root = this.shadowRoot.querySelector('.view[data-view="effizienz"]');
    if (!root || root._ok) return;
    root._ok = true;
    root.addEventListener("change", async (ev) => {
      const t = ev.target;
      if (t.dataset.efzplus !== undefined) this._efzPlus = Number(t.value) || 0;
      const k = t.dataset.efzset;
      if (!k) return;
      const v = t.type === "checkbox" ? (t.checked ? 1 : 0) : t.type === "number" ? Number(t.value) || 0 : t.value.trim();
      if (await this._putSettings({ [k]: v })) setTimeout(() => this._efzZeigen(), 600);
    });
    root.addEventListener("input", (ev) => {
      const t = ev.target;
      if (!t.dataset.efzt || !this._efzTar) return;
      const [i, k] = t.dataset.efzt.split(":");
      this._efzTar[Number(i)][k] = t.type === "number" ? Number(t.value) || 0 : t.value;
    });
    root.addEventListener("click", async (ev) => {
      if (ev.target.closest("[data-efzwtneu]")) {
        try {
          this._efz = await this._hass.callWS({ type: "s21_heizung/effizienz", aktion: "wt_neu" });
          this._efzWt();
        } catch (e) {
          this.$("efz-wt").insertAdjacentHTML("beforeend", `<p class="bad-line small">${esc(e.message || String(e))}</p>`);
        }
        return;
      }
      const tn = ev.target.closest("[data-efztneu],[data-efztweg],[data-efztsave]");
      if (tn) {
        root.querySelectorAll("[data-efzt]").forEach((x) => {
          const [i, k] = x.dataset.efzt.split(":");
          if (this._efzTar[Number(i)]) this._efzTar[Number(i)][k] = x.type === "number" ? Number(x.value) || 0 : x.value;
        });
        if (tn.dataset.efztweg !== undefined) this._efzTar.splice(Number(tn.dataset.efztweg), 1);
        if (tn.hasAttribute("data-efztneu")) this._efzTar.push({ name: `Tarif ${this._efzTar.length + 1}`, art: "fest", ct: 30, aufschlag_ct: 18, grund_eur_monat: 12 });
        if (await this._putSettings({ tarif_vergleich: this._efzTar })) setTimeout(() => this._efzTarife(true), 400);
        return;
      }
      const b = ev.target.closest("[data-efzrech]");
      if (!b) return;
      this._efzPlus = Number((root.querySelector("[data-efzplus]") || {}).value) || 0;
      b.disabled = true;
      try {
        this._efzX(await this._hass.callWS({ type: "s21_heizung/effizienz", aktion: "waswaere", plus_kwp: this._efzPlus }));
      } catch (e) {
        alert(e.message || String(e));
      }
      b.disabled = false;
    });
  };
}
