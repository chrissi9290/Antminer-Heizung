/* Seiten „☀️ Heute“ (Plan & Wirklichkeit, Autarkie-Uhr, Puffer, Wochenvergleich) und „👪 Familie“ (einfache Ansicht).
   Präfixe ht- und fam-. Daten: s21_heizung/heute, s21_heizung/eigene_energie, s21_heizung/ersparnis und der Status-Sensor. */

export const HEUTE_NAV = `<button data-view="heute">☀️ Heute</button><button data-view="familie">👪 Familie</button>`;

export const HEUTE_HTML = `
  <div class="view" data-view="heute">
    <section class="card"><div class="card-head"><h3>📆 Heute – Plan &amp; Wirklichkeit</h3><span class="badge" data-k="ht-tag-badge">–</span></div><div data-k="ht-tag"><p class="dim small">lädt …</p></div></section>
    <div class="grid two">
      <section class="card"><div class="card-head"><h3>🕐 Autarkie-Uhr</h3><span class="badge" data-k="ht-uhr-badge">–</span></div><div data-k="ht-uhr"></div></section>
      <section class="card"><div class="card-head"><h3>🛢️ Puffer</h3><span class="badge" data-k="ht-pu-badge">–</span></div><div data-k="ht-pu"></div></section>
    </div>
    <section class="card"><div class="card-head"><h3>💡 Was kostet mich …?</h3><span class="badge" data-k="ht-wk-badge">–</span></div><div data-k="ht-wk"></div></section>
    <section class="card"><div class="card-head"><h3>📊 Diese Woche gegen letzte Woche</h3><span class="badge" data-k="ht-wo-badge">–</span></div><div data-k="ht-wo"></div></section>
  </div>
  <div class="view" data-view="familie">
    <div data-k="fam-body"><p class="dim">lädt …</p></div>
    <section class="card" style="margin-top:14px"><div class="card-head"><h3>📌 Pinnwand</h3></div><div data-k="fam-pin"></div></section>
  </div>`;

export const HEUTE_CSS = `
.ht-chart { width: 100%; height: auto; display: block; }
.ht-chart text { fill: var(--secondary-text-color); font-size: 10px; }
.ht-kz { display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 8px; margin-bottom: 10px; }
.ht-kz div { background: var(--hz-flaeche, rgba(127,127,127,.06)); border-radius: 14px; padding: 8px 12px; }
.ht-kz small { display: block; color: var(--secondary-text-color); font-size: 12px; }
.ht-kz b { font-size: 18px; }
.ht-liste { display: flex; flex-wrap: wrap; gap: 6px; margin: 6px 0; }
.ht-liste span { background: rgba(127,127,127,.1); border-radius: 999px; padding: 4px 10px; font-size: 13px; }
.ht-uhr { display: flex; gap: 16px; align-items: center; flex-wrap: wrap; }
.ht-uhr svg { width: 210px; height: 210px; flex: none; }
.ht-uhr text { fill: var(--primary-text-color); }
.ht-pu { display: flex; gap: 18px; flex-wrap: wrap; align-items: flex-end; }
.ht-pu svg { width: 74px; height: 190px; flex: none; }
.ht-pu text { fill: var(--primary-text-color); font-size: 11px; }
.ht-tab { width: 100%; border-collapse: collapse; font-size: 13.5px; }
.ht-tab td, .ht-tab th { padding: 5px 6px; border-bottom: 1px solid rgba(127,127,127,.15); text-align: right; }
.ht-tab td:first-child, .ht-tab th:first-child { text-align: left; }
.ht-tab .plus { color: #2e9d57; font-weight: 600; } .ht-tab .minus { color: #d0453c; font-weight: 600; }
.fam { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 14px; }
.fam-k { border-radius: 22px; padding: 18px 20px; background: var(--ha-card-background, var(--card-background-color, #fff)); box-shadow: 0 2px 10px rgba(0,0,0,.06); }
.fam-k .i { font-size: 38px; line-height: 1; }
.fam-k .t { font-size: 15px; color: var(--secondary-text-color); margin-top: 6px; }
.fam-k .w { font-size: 30px; font-weight: 800; margin-top: 2px; }
.fam-k .s { font-size: 14.5px; margin-top: 6px; line-height: 1.4; }
.fam-ampel { grid-column: 1 / -1; border-radius: 22px; padding: 22px 24px; font-size: 22px; font-weight: 700; line-height: 1.35; }
.fam-ampel small { display: block; font-size: 15px; font-weight: 400; margin-top: 6px; }
.fam-ampel.gruen { background: rgba(46,157,87,.18); } .fam-ampel.gelb { background: rgba(240,160,32,.2); } .fam-ampel.rot { background: rgba(208,69,60,.15); }
.ht-wk-g { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 8px; margin: 8px 0; }
.ht-wk-g button { text-align: left; padding: 8px 10px; border-radius: 12px; }
.ht-wk-g button.an { box-shadow: inset 0 0 0 2px var(--hz-akzent, #14b8a6); }
.fam-pin { list-style: none; margin: 0; padding: 0; display: grid; gap: 8px; }
.fam-pin li { background: rgba(240,200,60,.18); border-radius: 12px; padding: 10px 12px; font-size: 17px; display: flex; gap: 10px; align-items: flex-start; }
.fam-pin li small { display: block; color: var(--secondary-text-color); font-size: 12px; }
.fam-pin li button { margin-left: auto; }
.fam-bar { height: 12px; border-radius: 6px; background: rgba(127,127,127,.18); overflow: hidden; margin-top: 8px; } .fam-bar i { display: block; height: 100%; border-radius: 6px; }
`;

/* ---------- reine Rechenhilfen (auch für Tests) ---------- */
export function stundeAutarkie(h) {
  if (!Array.isArray(h)) return null;
  const [pv, bezug, einsp, laden, entladen] = h.map((x) => Number(x) || 0);
  const verbrauch = pv + bezug + entladen - einsp - laden;
  if (verbrauch < 0.01) return null;
  return Math.max(0, Math.min(1, 1 - bezug / verbrauch));
}

/* längste und aktuelle netzfreie Strecke (Stunden mit < 20 Wh Bezug) über alle aufgezeichneten Tage */
export function netzfreiStrecken(tage, jetztIso, jetztH) {
  let lang = 0, aktuell = 0, langEnde = null;
  for (const d of Object.keys(tage || {}).sort()) {
    const h = (tage[d] || {}).h;
    if (!h) { aktuell = 0; continue; }
    for (let i = 0; i < 24; i++) {
      if (d === jetztIso && i > jetztH) break;
      const x = h[String(i)];
      if (!x) { if (!(d === jetztIso && i === jetztH)) aktuell = 0; continue; }
      if ((Number(x[1]) || 0) < 0.02 && (Number(x[0]) + Number(x[4]) > 0.005 || stundeAutarkie(x) !== null)) {
        aktuell++;
        if (aktuell > lang) { lang = aktuell; langEnde = `${d} ${i}`; }
      } else aktuell = 0;
    }
  }
  return { lang, aktuell, langEnde };
}

export function wocheSummen(tage, sparTage, von, bis) {
  const s = { pv: 0, bezug: 0, einsp: 0, laden: 0, entladen: 0, eur: 0, auto_eur: 0, miner_eur: 0, n: 0 };
  for (const [d, t] of Object.entries(tage || {})) {
    if (d < von || d > bis) continue;
    const w = t.t || [0, 1, 2, 3, 4].map((i) => Object.values(t.h || {}).reduce((a, x) => a + (Number(x[i]) || 0), 0));
    s.pv += w[0]; s.bezug += w[1]; s.einsp += w[2]; s.laden += w[3]; s.entladen += w[4]; s.n++;
  }
  for (const [d, t] of Object.entries(sparTage || {})) {
    if (d < von || d > bis) continue;
    s.eur += Number(t.gesamt) || 0; s.auto_eur += Number(t.auto) || 0; s.miner_eur += Number(t.miner) || 0;
  }
  const verbrauch = s.pv + s.bezug + s.entladen - s.einsp - s.laden;
  s.autarkie = verbrauch > 0.1 ? Math.max(0, Math.min(100, (1 - s.bezug / verbrauch) * 100)) : null;
  return s;
}

const iso = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
const tempFarbe = (t) => {
  if (!Number.isFinite(t)) return "#999";
  const x = Math.max(0, Math.min(1, (t - 20) / 45));
  const r = Math.round(40 + x * 200), g = Math.round(120 + (x < 0.5 ? x * 120 : (1 - x) * 160)), b = Math.round(220 - x * 190);
  return `rgb(${r},${g},${b})`;
};

export function installHeute(cls, h) {
  const { fmt, escapeHtml } = h;
  const esc = escapeHtml;
  const P = cls.prototype;
  const kwh = (v, d = 1) => `${fmt(v || 0, d)} kWh`;
  const uhr = (s) => (s ? new Date(s).toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" }) : "–");

  P._htDaten = async function (neu = false) {
    if (!this._hass) return;
    if (!neu && this._htAt && Date.now() - this._htAt < 120000) return;
    this._htAt = Date.now();
    const [heute, energie, spar, dusche] = await Promise.all([
      this._hass.callWS({ type: "s21_heizung/heute" }).catch(() => null),
      this._hass.callWS({ type: "s21_heizung/eigene_energie" }).catch(() => null),
      this._hass.callWS({ type: "s21_heizung/ersparnis" }).catch(() => null),
      this._hass.callWS({ type: "s21_heizung/alltag", aktion: "duschen" }).catch(() => null),
    ]);
    this._ht = { heute, energie, spar, dusche };
  };

  P._htTimer = function () {
    if (this._htIv) return;
    this._htIv = setInterval(() => {
      if (!this.isConnected) { clearInterval(this._htIv); this._htIv = null; return; }
      if (this._view === "heute") this._htZeigen();
      else if (this._view === "familie") this._famZeigen();
    }, 60000);
  };

  P._htZeigen = async function () {
    this._htTimer();
    await this._htDaten();
    const d = this._ht || {};
    this._htTag(d.heute);
    this._htUhr(d.energie);
    this._htPuffer(d.heute);
    this._htWoche(d.energie, d.spar);
    if (!this.$("ht-wk").contains(this.shadowRoot.activeElement)) this._htKosten();
  };

  /* ---------- 1 Tageskarte ---------- */
  P._htTag = function (r) {
    const box = this.$("ht-tag");
    if (!box) return;
    if (!r) { box.innerHTML = `<p class="dim">Keine Daten.</p>`; return; }
    const b = this.$("ht-tag-badge");
    b.textContent = r.abweichung_pct == null ? `Prognose ${kwh(r.pv_prog_tag, 0)}` : `${r.abweichung_pct >= 0 ? "+" : ""}${r.abweichung_pct} % gegen Prognose`;
    b.className = `badge ${r.abweichung_pct == null ? "" : r.abweichung_pct >= -10 ? "ok" : "warn"}`;
    const st = r.stunden || [];
    const W = 760, H = 190, L = 34, R = 8, T = 10, B = 22, bw = (W - L - R) / 24;
    const max = Math.max(0.5, ...st.map((s) => Math.max(s.pv_prog || 0, s.pv || 0, s.bezug || 0)));
    const y = (v) => T + (H - T - B) * (1 - v / max);
    const preise = st.map((s) => s.preis).filter((p) => p != null);
    const pmin = Math.min(...preise), pmax = Math.max(...preise);
    let svg = `<svg class="ht-chart" viewBox="0 0 ${W} ${H}">`;
    for (let i = 0; i <= 4; i++) {
      const v = (max * i) / 4;
      svg += `<line x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}" stroke="rgba(127,127,127,.15)"/><text x="${L - 4}" y="${y(v) + 3}" text-anchor="end">${fmt(v, 1)}</text>`;
    }
    st.forEach((s, i) => {
      const x = L + i * bw;
      if ((r.beste || []).includes(s.h)) svg += `<rect x="${x}" y="${T}" width="${bw}" height="${H - T - B}" fill="rgba(46,157,87,.10)"/>`;
      if (s.preis != null && preise.length > 1 && pmax > pmin) {
        const a = (s.preis - pmin) / (pmax - pmin);
        svg += `<rect x="${x + 1}" y="${H - B + 2}" width="${bw - 2}" height="4" rx="2" fill="hsl(${120 - a * 120},60%,45%)"><title>${fmt(s.preis, 1)} ct</title></rect>`;
      }
      if (s.pv != null) svg += `<rect x="${x + bw * 0.18}" y="${y(s.pv)}" width="${bw * 0.64}" height="${Math.max(0, y(0) - y(s.pv))}" rx="2" fill="#f5b400" opacity=".85"><title>${s.h}:00 PV ${fmt(s.pv, 2)} kWh</title></rect>`;
      if (s.bezug) svg += `<rect x="${x + bw * 0.18}" y="${y(s.bezug)}" width="${bw * 0.64}" height="${Math.max(0, y(0) - y(s.bezug))}" rx="2" fill="#8a8f98" opacity=".55"><title>${s.h}:00 Netz ${fmt(s.bezug, 2)} kWh</title></rect>`;
      if (s.miner_w > 50 && s.h >= r.jetzt_h) svg += `<circle cx="${x + bw / 2}" cy="${T + 5}" r="3.5" fill="#f08a24"><title>Miner geplant ${fmt(s.miner_w / 1000, 1)} kW</title></circle>`;
      if (s.akku === "laden" || s.akku === "halten") svg += `<rect x="${x + 2}" y="${T + 12}" width="${bw - 4}" height="4" rx="2" fill="${s.akku === "laden" ? "#2e9d57" : "#9aa6b4"}"><title>Speicher: ${esc(s.akku)} ${esc(s.akku_grund || "")}</title></rect>`;
      if (s.h % 3 === 0) svg += `<text x="${x + bw / 2}" y="${H - 4}" text-anchor="middle">${s.h}</text>`;
    });
    const linie = st.map((s, i) => `${i ? "L" : "M"}${L + i * bw + bw / 2},${y(s.pv_prog || 0)}`).join(" ");
    svg += `<path d="${linie}" fill="none" stroke="#f5b400" stroke-width="2" stroke-dasharray="4 3"/>`;
    const xj = L + (r.jetzt_h + new Date().getMinutes() / 60) * bw;
    svg += `<line x1="${xj}" x2="${xj}" y1="${T}" y2="${H - B}" stroke="var(--primary-text-color)" stroke-width="1.5" opacity=".6"/></svg>`;
    const beste = (r.beste || []).map((x) => `${x}–${x + 1} Uhr`).join(", ");
    const ger = (r.geraete || []).map((g) => `<span>${esc(g.icon || "")} ${esc(g.name)}: ${g.status === "wartet" ? "startet " + uhr(g.start) : esc(g.status || "")}</span>`).join("");
    const akku = (r.akku_bloecke || []).map((x) => `<span>🔋 ${esc(x.aktion)} ${uhr(x.von)}–${uhr(x.bis)}${x.grund ? " · " + esc(x.grund) : ""}</span>`).join("");
    box.innerHTML = `
      <div class="ht-kz">
        <div><small>PV bisher / Prognose bisher</small><b>${kwh(r.pv_ist_bisher)}</b> <span class="dim">/ ${kwh(r.pv_prog_bisher)}</span></div>
        <div><small>PV noch erwartet</small><b>${r.pv_rest != null ? kwh(r.pv_rest) : "–"}</b></div>
        <div><small>aus dem Netz heute</small><b>${kwh(r.bezug_bisher)}</b></div>
        <div><small>eingespeist heute</small><b>${kwh(r.einsp_bisher)}</b></div>
        <div><small>Puffer voll um</small><b>${r.puffer_voll_um ? uhr(r.puffer_voll_um) : "–"}</b></div>
        <div><small>nachheizen ab</small><b>${r.nachheizen_ab ? uhr(r.nachheizen_ab) : "nicht nötig"}</b></div>
      </div>
      ${svg}
      <p class="dim small">Balken: gemessene PV (gelb) und Netzbezug (grau) je Stunde · gestrichelt: PV-Prognose · grün hinterlegt: beste Stunden für große Geräte · oranger Punkt: Miner geplant · Streifen oben: Speicher lädt/hält · unten: Strompreis (grün günstig, rot teuer).</p>
      <div class="ht-liste">${beste ? `<span>✅ Beste Zeit für Waschen, Trocknen, Spülen: <b>${beste}</b></span>` : ""}${r.spitze && r.spitze.aktiv ? `<span>🌞 Mittagsspitze aktiv – Speicher lädt erst mit der Spitze</span>` : ""}${ger}${akku}</div>`;
  };

  /* ---------- 2 Autarkie-Uhr ---------- */
  P._htUhr = function (en) {
    const box = this.$("ht-uhr");
    if (!box) return;
    const tage = (en || {}).tage || {};
    const alle = Object.keys(tage).sort();
    if (!alle.length) { box.innerHTML = `<p class="dim">Noch keine Aufzeichnung – zählt ab dem Neustart bei null, Stunde für Stunde.</p>`; return; }
    const jetzt = new Date();
    const heute = iso(jetzt);
    if (!this._htUhrTag || !alle.includes(this._htUhrTag)) this._htUhrTag = alle.includes(heute) ? heute : alle[alle.length - 1];
    const tag = this._htUhrTag;
    const hh = (tage[tag] || {}).h || {};
    const cx = 105, cy = 105, r1 = 62, r2 = 96;
    let svg = `<svg viewBox="0 0 210 210">`;
    let sumB = 0, sumV = 0;
    for (let i = 0; i < 24; i++) {
      const x = hh[String(i)];
      const a = stundeAutarkie(x);
      if (x) {
        const [pv, bezug, einsp, laden, entladen] = x.map(Number);
        sumB += bezug; sumV += Math.max(0, pv + bezug + entladen - einsp - laden);
      }
      const farbe = a == null ? "rgba(127,127,127,.15)" : a >= 0.95 ? "#2e9d57" : a >= 0.5 ? "#f0a020" : "#d0453c";
      const w0 = ((i / 24) * 360 - 90) * (Math.PI / 180) + 0.02, w1 = (((i + 1) / 24) * 360 - 90) * (Math.PI / 180) - 0.02;
      const p = (rr, w) => `${cx + rr * Math.cos(w)},${cy + rr * Math.sin(w)}`;
      svg += `<path d="M${p(r1, w0)} L${p(r2, w0)} A${r2},${r2} 0 0 1 ${p(r2, w1)} L${p(r1, w1)} A${r1},${r1} 0 0 0 ${p(r1, w0)} Z" fill="${farbe}"><title>${i}–${i + 1} Uhr: ${a == null ? "keine Daten" : Math.round(a * 100) + " % ohne Netz"}</title></path>`;
      if (i % 6 === 0) {
        const w = ((i / 24) * 360 - 90) * (Math.PI / 180);
        svg += `<text x="${cx + (r1 - 12) * Math.cos(w)}" y="${cy + (r1 - 12) * Math.sin(w) + 4}" text-anchor="middle" font-size="11" opacity=".7">${i}</text>`;
      }
    }
    const aut = sumV > 0.05 ? Math.round((1 - sumB / sumV) * 100) : null;
    if (tag === heute) {
      const w = (((jetzt.getHours() + jetzt.getMinutes() / 60) / 24) * 360 - 90) * (Math.PI / 180);
      svg += `<line x1="${cx}" y1="${cy}" x2="${cx + (r2 + 4) * Math.cos(w)}" y2="${cy + (r2 + 4) * Math.sin(w)}" stroke="var(--primary-text-color)" stroke-width="2" opacity=".55"/>`;
    }
    svg += `<circle cx="${cx}" cy="${cy}" r="40" fill="var(--ha-card-background, var(--card-background-color, #fff))"/><text x="${cx}" y="${cy + 6}" text-anchor="middle" font-size="24" font-weight="800">${aut != null ? aut + "%" : "–"}</text><text x="${cx}" y="${cy + 22}" text-anchor="middle" font-size="10" opacity=".7">ohne Netz</text></svg>`;
    const s = netzfreiStrecken(tage, heute, jetzt.getHours());
    this.$("ht-uhr-badge").textContent = aut != null ? `${aut} % autark` : "–";
    this.$("ht-uhr-badge").className = `badge ${aut >= 80 ? "ok" : ""}`;
    const i0 = alle.indexOf(tag);
    box.innerHTML = `<div class="ht-uhr">${svg}<div>
      <div class="sk-nav" style="margin-bottom:8px"><button class="ghost small" data-htuhr="-1" ${i0 <= 0 ? "disabled" : ""}>◀</button> <b>${tag === heute ? "heute" : new Date(tag).toLocaleDateString("de-DE", { weekday: "short", day: "2-digit", month: "2-digit" })}</b> <button class="ghost small" data-htuhr="1" ${i0 >= alle.length - 1 ? "disabled" : ""}>▶</button></div>
      <div class="ht-kz" style="grid-template-columns:1fr"><div><small>gerade am Stück ohne Netz</small><b>${s.aktuell} h</b></div>
      <div><small>Rekord am Stück</small><b>${s.lang} h</b>${s.langEnde ? `<small>bis ${esc(new Date(s.langEnde.split(" ")[0]).toLocaleDateString("de-DE"))} ${esc(s.langEnde.split(" ")[1])}:59 Uhr</small>` : ""}</div></div>
      <p class="dim small">Jedes Stück ist eine Stunde: grün = ohne Netz, gelb = teilweise, rot = überwiegend aus dem Netz.</p></div></div>`;
    box.querySelectorAll("[data-htuhr]").forEach((b) => b.addEventListener("click", () => {
      const j = Math.max(0, Math.min(alle.length - 1, i0 + Number(b.dataset.htuhr)));
      this._htUhrTag = alle[j];
      this._htUhr(en);
    }));
  };

  /* ---------- 3 Puffer ---------- */
  P._htPuffer = function (heute) {
    const box = this.$("ht-pu");
    if (!box) return;
    const s = this._settings || {};
    const stA = (this.st("status") || {}).attributes || {};
    const fl = stA.fluss || {};
    const puffer = [
      ["Puffer 1", this.num("puffer1_oben"), this.num("puffer1_unten")],
      [Number.isFinite(this.num("puffer1_oben")) ? "Puffer 2 (Miner)" : "Puffer", this.num("puffer_oben"), this.num("puffer_unten")],
    ].filter((p) => Number.isFinite(p[1]) || Number.isFinite(p[2]));
    if (!puffer.length) {
      this.$("ht-pu-badge").textContent = "–";
      box.innerHTML = `<p class="dim">Puffer-Fühler unter ⚙ › Sensoren zuordnen (Puffer oben/unten).</p>`;
      return;
    }
    const liter = Number(s.puffer_liter) || 1000;
    const nutz = Number(s.puffer_min_nutz) || 35;
    const jeLiter = liter / puffer.length;
    let kwhSumme = 0;
    const svgs = puffer.map(([name, o, u]) => {
      const oben = Number.isFinite(o) ? o : u, unten = Number.isFinite(u) ? u : o;
      const mittel = (oben + unten) / 2;
      const kw = Math.max(0, (jeLiter * 1.163 * (mittel - nutz)) / 1000);
      kwhSumme += kw;
      const id = `g${name.replace(/\W/g, "")}`;
      const fuell = Math.max(0, Math.min(1, (mittel - nutz) / Math.max(5, (Number(s.puffer_aus) || 70) - nutz)));
      return `<div style="text-align:center"><svg viewBox="0 0 74 190"><defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${tempFarbe(oben)}"/><stop offset="1" stop-color="${tempFarbe(unten)}"/></linearGradient></defs>
        <rect x="14" y="8" width="46" height="170" rx="18" fill="rgba(127,127,127,.12)" stroke="rgba(127,127,127,.35)"/>
        <rect x="18" y="${12 + 162 * (1 - fuell)}" width="38" height="${162 * fuell}" rx="15" fill="url(#${id})"/>
        <text x="37" y="28" text-anchor="middle" font-weight="700">${Number.isFinite(oben) ? fmt(oben, 0) + "°" : "–"}</text>
        <text x="37" y="170" text-anchor="middle" font-weight="700">${Number.isFinite(unten) ? fmt(unten, 0) + "°" : "–"}</text></svg>
        <div class="small"><b>${esc(name)}</b><br><span class="dim">${fmt(kw, 1)} kWh nutzbar</span></div></div>`;
    });
    const lernH = Number(stA.reicht_h);
    const gelernt = Number(stA.abkuehlung_messungen) >= 2 && stA.reicht_h != null && Number.isFinite(lernH);
    const bis = gelernt ? new Date(Date.now() + lernH * 3600e3) : null;
    this.$("ht-pu-badge").textContent = Number.isFinite(Number(fl.puffer_pct)) && fl.puffer_pct != null ? `${Math.round(fl.puffer_pct)} % voll` : `${fmt(kwhSumme, 1)} kWh`;
    box.innerHTML = `<div class="ht-pu">${svgs.join("")}<div style="flex:1;min-width:180px">
      <div class="ht-kz" style="grid-template-columns:1fr">
        <div><small>Wärme über ${fmt(nutz)} °C</small><b>${fmt(kwhSumme, 1)} kWh</b></div>
        <div><small>reicht ohne Nachheizen bis</small><b>${bis ? (lernH > 48 ? "> 2 Tage" : bis.toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" }) + (bis.toDateString() !== new Date().toDateString() ? " (morgen)" : "")) : "lernt noch"}</b>${gelernt ? `<small>gelernt: ${fmt(Number(stA.abkuehlung_k_h), 1)} K/h Abkühlung</small>` : ""}</div>
        ${(this._ht || {}).dusche && this._ht.dusche.anzahl != null ? `<div><small>warme Duschen</small><b>ca. ${this._ht.dusche.anzahl}</b><small>à ${fmt(this._ht.dusche.je_dusche_l || 0, 0)} l Puffer-Wasser</small></div>` : ""}
        ${heute && heute.puffer_voll_um ? `<div><small>laut Fahrplan voll um</small><b>${uhr(heute.puffer_voll_um)}</b></div>` : ""}
        ${heute && heute.nachheizen_ab ? `<div><small>Miner/Kamin muss ran ab</small><b>${uhr(heute.nachheizen_ab)}</b></div>` : ""}
      </div></div></div>`;
  };

  /* ---------- 4 Wochenvergleich ---------- */
  P._htWoche = function (en, spar) {
    const box = this.$("ht-wo");
    if (!box) return;
    const tage = (en || {}).tage || {};
    const sp = (spar || {}).tage || {};
    const jetzt = new Date();
    const mo = new Date(jetzt); mo.setDate(jetzt.getDate() - ((jetzt.getDay() + 6) % 7));
    const vmo = new Date(mo); vmo.setDate(mo.getDate() - 7);
    const vbis = new Date(jetzt); vbis.setDate(jetzt.getDate() - 7);
    const a = wocheSummen(tage, sp, iso(mo), iso(jetzt));
    const b = wocheSummen(tage, sp, iso(vmo), iso(vbis));
    const b2 = this.$("ht-wo-badge");
    if (!a.n) { b2.textContent = "–"; box.innerHTML = `<p class="dim">Noch keine Aufzeichnung in dieser Woche.</p>`; return; }
    const diff = a.eur - b.eur;
    b2.textContent = b.n ? `${diff >= 0 ? "+" : "−"}${fmt(Math.abs(diff), 2)} € gegen Vorwoche` : "erste Woche";
    b2.className = `badge ${b.n && diff >= 0 ? "ok" : ""}`;
    const zeile = (name, x, y, einheit, gutHoch, d = 1) => {
      const dd = x - y;
      const klasse = !b.n || Math.abs(dd) < 0.05 ? "" : (dd > 0) === gutHoch ? "plus" : "minus";
      return `<tr><td>${name}</td><td><b>${x == null ? "–" : fmt(x, d) + einheit}</b></td><td>${b.n && y != null ? fmt(y, d) + einheit : "–"}</td><td class="${klasse}">${b.n && x != null && y != null && Math.abs(dd) >= 0.5 * Math.pow(10, -d) ? (dd >= 0 ? "▲ +" : "▼ −") + fmt(Math.abs(dd), d) + einheit : b.n ? "=" : ""}</td></tr>`;
    };
    const warum = [];
    if (b.n) {
      if (Math.abs(a.pv - b.pv) >= 2) warum.push(`${fmt(Math.abs(a.pv - b.pv), 0)} kWh ${a.pv > b.pv ? "mehr" : "weniger"} Sonne`);
      if (Math.abs(a.auto_eur - b.auto_eur) >= 0.5) warum.push(`Auto hat ${fmt(Math.abs(a.auto_eur - b.auto_eur), 2)} € ${a.auto_eur > b.auto_eur ? "mehr" : "weniger"} Strom ins Haus gebracht`);
      if (Math.abs(a.miner_eur - b.miner_eur) >= 0.5) warum.push(`Miner-Wärme ${a.miner_eur > b.miner_eur ? "+" : "−"}${fmt(Math.abs(a.miner_eur - b.miner_eur), 2)} €`);
      if (Math.abs(a.bezug - b.bezug) >= 2) warum.push(`${fmt(Math.abs(a.bezug - b.bezug), 0)} kWh ${a.bezug > b.bezug ? "mehr" : "weniger"} aus dem Netz`);
    }
    box.innerHTML = `<table class="ht-tab"><tr><th>${a.n} Tag${a.n === 1 ? "" : "e"} (Mo – heute)</th><th>diese Woche</th><th>Vorwoche</th><th></th></tr>
      ${zeile("☀️ PV", a.pv, b.pv, " kWh", true)}
      ${zeile("🔌 aus dem Netz", a.bezug, b.bezug, " kWh", false)}
      ${zeile("↗ eingespeist", a.einsp, b.einsp, " kWh", true)}
      ${zeile("🎯 Autarkie", a.autarkie, b.autarkie, " %", true, 0)}
      ${zeile("💶 gespart", a.eur, b.eur, " €", true, 2)}
    </table>
    <p class="small" style="margin-top:8px">${b.n ? (warum.length ? "Warum: " + esc(warum.join(" · ")) + "." : "Kaum Unterschied zur Vorwoche.") : "Ab nächster Woche gibt es den Vergleich."}</p>
    <p class="dim small">Verglichen werden gleich viele Tage (Montag bis heute gegen Montag bis gleicher Wochentag der Vorwoche), nur aus der eigenen Aufzeichnung.</p>`;
  };

  /* ---------- 16 Familienansicht ---------- */
  P._famZeigen = async function () {
    this._htTimer();
    await this._htDaten();
    const box = this.$("fam-body");
    if (!box) return;
    const d = this._ht || {};
    const r = d.heute || {};
    const stA = (this.st("status") || {}).attributes || {};
    const fl = stA.fluss || {};
    const netz = Number(fl.netz) || 0, akku = Number(fl.akku) || 0;
    const jetztH = new Date().getHours();
    const naechste = (r.beste || []).find((x) => x > jetztH) ?? (r.beste || [])[0];
    let amp, text, sub;
    if (-netz > 400 || akku > 400) [amp, text, sub] = ["gruen", "☀️ Jetzt ist Sonnenstrom übrig!", "Waschen, trocknen, föhnen, zocken – alles kostet gerade fast nichts."];
    else if (netz <= 100) [amp, text, sub] = ["gelb", "🔋 Das Haus läuft gerade mit Sonne und Speicher.", "Kleine Geräte sind kein Problem. Große Geräte lieber " + (naechste != null ? `um ${naechste} Uhr` : "wenn die Sonne scheint") + "."];
    else [amp, text, sub] = ["rot", "🔌 Gerade kommt Strom aus dem Netz.", "Große Geräte bitte später" + (naechste != null ? ` – am besten um ${naechste} Uhr` : "") + "."];
    const ww = [this.num("ww_temp"), this.num("puffer1_oben"), this.num("puffer_oben")].find((x) => Number.isFinite(x));
    const wwTxt = !Number.isFinite(ww) ? "" : ww >= 45 ? "Genug warmes Wasser zum Duschen 🚿" : ww >= 38 ? "Warmes Wasser wird knapp – kurz duschen" : "Wasser ist gerade nicht richtig warm";
    const soc = Number(fl.akku_soc);
    const aussen = this.num("aussentemp");
    const gespart = ((d.spar || {}).heute || {}).gesamt;
    const prog = Number(r.pv_prog_tag);
    const kachel = (i, t, w, s, extra = "") => `<div class="fam-k"><div class="i">${i}</div><div class="t">${t}</div><div class="w">${w}</div>${s ? `<div class="s">${s}</div>` : ""}${extra}</div>`;
    box.innerHTML = `<div class="fam">
      <div class="fam-ampel ${amp}">${text}<small>${esc(sub)}</small></div>
      ${d.dusche && d.dusche.anzahl != null ? kachel("🚿", "Warme Duschen", d.dusche.anzahl >= 1 ? `ca. ${d.dusche.anzahl}` : "knapp", Number.isFinite(ww) ? `${fmt(ww, 0)} °C – ${wwTxt}` : "") : Number.isFinite(ww) ? kachel("🚿", "Warmes Wasser", `${fmt(ww, 0)} °C`, wwTxt) : ""}
      ${Number.isFinite(soc) && fl.akku_soc != null ? kachel("🔋", "Hausspeicher", `${Math.round(soc)} %`, akku > 30 ? "wird gerade geladen" : akku < -30 ? "versorgt gerade das Haus" : "ruht", `<div class="fam-bar"><i style="width:${Math.max(0, Math.min(100, soc))}%;background:#2e9d57"></i></div>`) : ""}
      ${kachel("☀️", "Sonne heute", Number.isFinite(prog) && r.pv_prog_tag != null ? `${fmt(prog, 0)} kWh` : "–", Number.isFinite(prog) ? (prog >= 20 ? "Ein richtiger Sonnentag!" : prog >= 8 ? "Ganz ordentlich Sonne" : "Heute eher wenig Sonne") : "")}
      ${naechste != null ? kachel("⏰", "Beste Zeit für große Geräte", `${naechste} Uhr`, (r.beste || []).length > 1 ? `auch gut: ${(r.beste || []).filter((x) => x !== naechste).map((x) => x + " Uhr").join(", ")}` : "") : ""}
      ${Number.isFinite(Number(gespart)) ? kachel("💶", "Heute gespart", `${fmt(Number(gespart), 2)} €`, "durch Sonne, Speicher und Miner-Wärme") : ""}
      ${Number.isFinite(aussen) ? kachel("🌡️", "Draußen", `${fmt(aussen, 1)} °C`, aussen < 0 ? "Frostig – warm anziehen!" : aussen < 10 ? "Jacke nicht vergessen" : "") : ""}
    </div>
    <p class="dim small" style="margin-top:12px">Diese Seite ist zum Anschauen – hier kann man nichts verstellen.</p>`;
    this._famPin();
  };

  /* ---------- 50 Pinnwand (jeder in der Familie darf schreiben) ---------- */
  P._famPin = async function (r) {
    const box = this.$("fam-pin");
    if (!box) return;
    if (!r) {
      try { r = await this._hass.callWS({ type: "s21_heizung/alltag", aktion: "pinnwand" }); } catch (e) { box.innerHTML = `<p class="dim">${esc(e.message || e)}</p>`; return; }
    }
    if (box.contains(this.shadowRoot.activeElement) && box.querySelector("input")?.value) return;
    const n = r.notizen || [];
    box.innerHTML = `${n.length ? `<ul class="fam-pin">${n.map((x) => `<li><span>📌</span><div>${esc(x.text)}<small>${esc(x.von || "")} · ${new Date(x.t * 1000).toLocaleDateString("de-DE", { day: "2-digit", month: "2-digit" })}${x.bis ? ` · bis ${esc(new Date(x.bis).toLocaleDateString("de-DE"))}` : ""}</small></div><button class="ghost small" data-pinweg="${esc(x.id)}" title="erledigt">✓</button></li>`).join("")}</ul>` : `<p class="dim">Keine Notizen.</p>`}
      <div class="ed-actions static" style="margin-top:10px"><input data-pintext placeholder="Neue Notiz, z. B. „Restmüll rausstellen“" style="flex:1;min-width:200px"><input type="date" data-pinbis title="optional: verschwindet nach diesem Tag"><button class="primary small" data-pinadd>Anheften</button></div>`;
    const sende = async (daten) => {
      try { this._famPin(await this._hass.callWS({ type: "s21_heizung/alltag", ...daten })); } catch (e) { alert(e.message || e); }
    };
    box.querySelector("[data-pinadd]").addEventListener("click", () => {
      const t = box.querySelector("[data-pintext]").value.trim();
      if (t) sende({ aktion: "notiz", text: t, ...(box.querySelector("[data-pinbis]").value ? { bis: box.querySelector("[data-pinbis]").value } : {}) });
    });
    box.querySelector("[data-pintext]").addEventListener("keydown", (e) => { if (e.key === "Enter") box.querySelector("[data-pinadd]").click(); });
    box.querySelectorAll("[data-pinweg]").forEach((b) => b.addEventListener("click", () => sende({ aktion: "notiz_weg", ziel: b.dataset.pinweg })));
  };

  /* ---------- 45 Was kostet mich …? ---------- */
  const VORGAENGE = [
    ["🧺 Waschmaschine", 1.0, 2], ["🌀 Trockner", 2.5, 2], ["🍽️ Spülmaschine", 1.1, 3], ["🚗 Auto 30 kWh", 30, 6],
    ["🍕 Backofen 1 h", 1.5, 1], ["⛏️ Miner 1 h", 3.5, 1], ["🧖 Sauna", 9, 3], ["🔥 Heizlüfter 1 h", 2, 1],
  ];
  P._htKosten = async function () {
    const box = this.$("ht-wk");
    if (!box) return;
    const i = this._htWk ?? 0;
    const eigen = this._htWkEigen;
    const [name, kwh, h] = eigen || VORGAENGE[i];
    let r;
    try { r = await this._hass.callWS({ type: "s21_heizung/alltag", aktion: "was_kostet", kwh, dauer_h: h }); } catch (e) { box.innerHTML = `<p class="bad-line">${esc(e.message || e)}</p>`; return; }
    const eur = (v) => `${fmt(v * 100, 0)} ct`;
    const uhr = (t) => new Date(t).toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" });
    const tag = (t) => (new Date(t).toDateString() === new Date().toDateString() ? "heute" : "morgen");
    const j = r.jetzt, b = r.beste, bh = r.beste_heute;
    this.$("ht-wk-badge").textContent = j ? `jetzt ${eur(j.eur)}` : "–";
    box.innerHTML = `<div class="ht-wk-g">${VORGAENGE.map((v, k) => `<button class="ghost ${!eigen && k === i ? "an" : ""}" data-htwk="${k}">${v[0]}<br><span class="dim small">${fmt(v[1], 1)} kWh · ${v[2]} h</span></button>`).join("")}</div>
      <div class="ed-actions static"><span class="small">eigenes:</span><input type="number" step="0.1" min="0.1" data-htwk-kwh value="${eigen ? eigen[1] : ""}" placeholder="kWh" style="width:80px"><input type="number" step="0.5" min="0.5" data-htwk-h value="${eigen ? eigen[2] : ""}" placeholder="Stunden" style="width:80px"><button class="ghost small" data-htwk-los>rechnen</button></div>
      ${j ? `<div class="ht-kz" style="margin-top:10px">
        <div><small>${esc(name)} jetzt starten</small><b>${eur(j.eur)}</b><small>${j.sonne_pct} % Sonne</small></div>
        ${bh ? `<div><small>beste Zeit heute</small><b>${uhr(bh.t)}</b><small>${eur(bh.eur)} · ${bh.sonne_pct} % Sonne</small></div>` : ""}
        <div><small>beste Zeit bis morgen</small><b>${tag(b.t)} ${uhr(b.t)}</b><small>${eur(b.eur)}${j.eur - b.eur >= 0.01 ? ` · spart ${eur(j.eur - b.eur)}` : ""}</small></div>
      </div>
      <p class="dim small">Sonnenstrom zählt nur mit der entgangenen Einspeisevergütung, der Rest mit dem ${r.dyn ? "Börsenstrompreis je Stunde" : "Strompreis"}. PV-Überschuss aus Prognose minus gelerntem Hausverbrauch.</p>` : `<p class="dim">Keine Preise/Prognose verfügbar.</p>`}`;
    box.querySelectorAll("[data-htwk]").forEach((x) => x.addEventListener("click", () => { this._htWk = Number(x.dataset.htwk); this._htWkEigen = null; this._htKosten(); }));
    box.querySelector("[data-htwk-los]").addEventListener("click", () => {
      const k = Number(box.querySelector("[data-htwk-kwh]").value), hh = Number(box.querySelector("[data-htwk-h]").value);
      if (k > 0 && hh > 0) { this._htWkEigen = ["Eigenes Gerät", k, hh]; this._htKosten(); }
    });
  };
}
