/* Hauszentrale – Solar-Seite (PV, Verbrauch, Speicher 1–3, Prognose, Verlauf, Amortisation) */

export const SOLAR_NAV = `<button data-view="solar" class="nur-solar">☀️ Solar</button>`;

export const SOLAR_HTML = `
  <div class="view" data-view="solar">
    <div class="sl-tipp" data-k="sl-tipp" hidden></div>
    <section class="card">
      <div class="card-head"><h3>Jetzt</h3><span class="badge" data-k="sl-badge">–</span></div>
      <div class="sl-live">
        <svg class="sl-flow" viewBox="0 0 700 380" data-k="sl-flow">
          <defs>
            <radialGradient id="slSun" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#ffd54f"/><stop offset="100%" stop-color="#f7931a"/></radialGradient>
          </defs>
          <path class="sl-line" data-sl="pv" d="M350 92 L350 168"/>
          <path class="sl-line" data-sl="netz" d="M132 190 L330 190"/>
          <path class="sl-line" data-sl="haus" d="M370 190 L568 190"/>
          <path class="sl-line" data-sl="akku" d="M232 300 L338 204"/>
          <path class="sl-line" data-sl="miner" d="M468 300 L362 204"/>
          <circle cx="350" cy="190" r="20" class="sl-hub"/>
          <g class="sl-node" data-sn="pv"><circle cx="350" cy="50" r="42" fill="url(#slSun)"/><text x="350" y="60" text-anchor="middle" class="sl-ico">☀️</text><text x="350" y="118" text-anchor="middle" class="sl-val" data-k="sl-v-pv">–</text><text x="430" y="40" class="sl-lbl">Sonne</text><text x="430" y="60" class="sl-sub" data-k="sl-v-pv-sub"></text></g>
          <g class="sl-node" data-sn="netz"><circle cx="90" cy="190" r="42" class="sl-c-netz"/><text x="90" y="200" text-anchor="middle" class="sl-ico">🔌</text><text x="90" y="256" text-anchor="middle" class="sl-val" data-k="sl-v-netz">–</text><text x="90" y="276" text-anchor="middle" class="sl-lbl" data-k="sl-v-netz-l">Netz</text></g>
          <g class="sl-node" data-sn="haus"><circle cx="610" cy="190" r="42" class="sl-c-haus"/><text x="610" y="200" text-anchor="middle" class="sl-ico">🏠</text><text x="610" y="256" text-anchor="middle" class="sl-val" data-k="sl-v-haus">–</text><text x="610" y="276" text-anchor="middle" class="sl-lbl">Haus</text></g>
          <g class="sl-node" data-sn="akku"><circle cx="200" cy="320" r="42" class="sl-c-akku"/><circle cx="200" cy="320" r="42" class="sl-ring" data-k="sl-ring" pathLength="100" stroke-dasharray="0 100" transform="rotate(-90 200 320)"/><text x="200" y="330" text-anchor="middle" class="sl-ico">🔋</text><text x="120" y="316" text-anchor="end" class="sl-val" data-k="sl-v-akku">–</text><text x="120" y="336" text-anchor="end" class="sl-lbl" data-k="sl-v-akku-l">Speicher</text></g>
          <g class="sl-node" data-sn="miner"><circle cx="500" cy="320" r="42" class="sl-c-miner"/><text x="500" y="330" text-anchor="middle" class="sl-ico">⛏️</text><text x="580" y="316" class="sl-val" data-k="sl-v-miner">–</text><text x="580" y="336" class="sl-lbl">Miner</text></g>
        </svg>
        <div class="sl-kpis">
          <div><span>Eigenverbrauch jetzt</span><b data-k="sl-k-ev">–</b></div>
          <div><span>Autarkie jetzt</span><b data-k="sl-k-aut">–</b></div>
          <div><span>Haus ohne Miner</span><b data-k="sl-k-haus">–</b></div>
          <div><span>Auslastung der Anlage</span><b data-k="sl-k-last">–</b></div>
          <div><span>Prognose jetzt</span><b data-k="sl-k-prog">–</b></div>
          <div><span>Sonne</span><b data-k="sl-k-sonne">–</b></div>
        </div>
      </div>
    </section>

<!--EM-->
    <section class="card">
      <div class="card-head"><h3>Heute</h3><span class="dim small" data-k="sl-quelle"></span></div>
      <div class="gw-stats sl-stats">
        <div class="gw-stat"><span>Erzeugt</span><b data-k="sl-t-pv">–</b><small data-k="sl-t-pv-s"></small></div>
        <div class="gw-stat"><span>Verbraucht</span><b data-k="sl-t-verb">–</b><small data-k="sl-t-verb-s"></small></div>
        <div class="gw-stat"><span>Eigenverbrauch</span><b data-k="sl-t-ev">–</b><small>vom Sonnenstrom selbst genutzt</small></div>
        <div class="gw-stat"><span>Autarkie</span><b data-k="sl-t-aut">–</b><small>vom Verbrauch selbst erzeugt</small></div>
        <div class="gw-stat"><span>Eingespeist</span><b data-k="sl-t-einsp">–</b><small data-k="sl-t-einsp-s"></small></div>
        <div class="gw-stat"><span>Aus dem Netz</span><b data-k="sl-t-bezug">–</b><small data-k="sl-t-bezug-s"></small></div>
        <div class="gw-stat"><span>Ersparnis heute</span><b data-k="sl-t-eur" class="pos">–</b><small>Eigenverbrauch + Einspeisung</small></div>
        <div class="gw-stat"><span>CO₂ vermieden</span><b data-k="sl-t-co2">–</b><small>gegenüber Netzstrom</small></div>
      </div>
      <div class="sl-split" data-k="sl-split"></div>
      <div class="chart" data-k="sl-chart"><svg class="chart-svg" viewBox="0 0 1200 280"></svg><div class="legend"></div><div class="tip"></div></div>
    </section>

    <div class="grid sl-grid">
      <section class="card">
        <h3>Prognose</h3>
        <div class="gw-stats">
          <div class="gw-stat"><span>Heute gesamt</span><b data-k="sl-p-heute">–</b><small data-k="sl-p-heute-s"></small></div>
          <div class="gw-stat"><span>Heute noch</span><b data-k="sl-p-rest">–</b><small data-k="sl-p-rest-s"></small></div>
          <div class="gw-stat"><span>Morgen</span><b data-k="sl-p-morgen">–</b><small data-k="sl-p-morgen-s"></small></div>
        </div>
        <div data-k="sl-fenster"></div>
        <div class="sl-hbars" data-k="sl-pbars"></div>
        <p class="dim small" data-k="sl-p-hinweis"></p>
      </section>
      <section class="card" data-k="sl-akku-card">
        <h3>Speicher</h3>
        <div data-k="sl-akkus"></div>
        <div data-k="sl-netzladen"></div>
        <div class="chart" data-k="sl-soc"><svg class="chart-svg" viewBox="0 0 600 200"></svg><div class="legend"></div><div class="tip"></div></div>
      </section>
    </div>

    <section class="card">
      <div class="card-head"><h3>Verlauf</h3><div class="tabs" data-k="sl-tabs"><button data-sltab="7">7 Tage</button><button data-sltab="30">30 Tage</button><button data-sltab="12">12 Monate</button></div></div>
      <div data-k="sl-verlauf"><p class="dim">Lädt …</p></div>
    </section>

    <section class="card">
      <h3>Bilanz & Amortisation</h3>
      <div data-k="sl-bilanz"><p class="dim">Lädt …</p></div>
    </section>
<!--EXTRA-->
  </div>`;

export const SOLAR_CSS = `
.sl-tipp { margin: 0 0 14px; padding: 12px 16px; border-radius: 14px; background: linear-gradient(90deg, rgba(247,147,26,.18), rgba(255,213,79,.18)); font-weight: 500; }
.sl-live { display: grid; grid-template-columns: minmax(0, 1.6fr) minmax(220px, 1fr); gap: 18px; align-items: center; }
@media (max-width: 860px) { .sl-live { grid-template-columns: 1fr; } }
.sl-flow { width: 100%; height: auto; }
.sl-line { fill: none; stroke: var(--divider-color, #ccc); stroke-width: 3; stroke-linecap: round; opacity: .35; }
.sl-line.on { opacity: 1; stroke-dasharray: 7 9; animation: sl-dash 1.1s linear infinite; }
.sl-line.on.rev { animation-direction: reverse; }
.sl-line[data-sl="pv"].on { stroke: #f7931a; }
.sl-line[data-sl="netz"].on { stroke: #e5534b; }
.sl-line[data-sl="netz"].on.exp { stroke: #3fb950; }
.sl-line[data-sl="haus"].on { stroke: #4a90e2; }
.sl-line[data-sl="akku"].on { stroke: #2fb7a5; }
.sl-line[data-sl="miner"].on { stroke: #c678dd; }
@keyframes sl-dash { to { stroke-dashoffset: -32; } }
.sl-hub { fill: var(--card-background-color, #fff); stroke: var(--divider-color, #ccc); stroke-width: 3; }
.sl-node circle { stroke-width: 0; }
.sl-c-netz { fill: rgba(229,83,75,.16); }
.sl-c-haus { fill: rgba(74,144,226,.16); }
.sl-c-akku { fill: rgba(47,183,165,.14); }
.sl-c-miner { fill: rgba(198,120,221,.16); }
.sl-ring { fill: none; stroke: #2fb7a5 !important; stroke-width: 6 !important; stroke-linecap: round; }
.sl-ico { font-size: 30px; }
.sl-val { font-size: 20px; font-weight: 700; fill: var(--primary-text-color); }
.sl-lbl { font-size: 14px; fill: var(--secondary-text-color); }
.sl-sub { font-size: 13px; fill: var(--secondary-text-color); }
.sl-kpis { display: grid; gap: 10px; }
.sl-kpis div { display: flex; justify-content: space-between; gap: 10px; padding: 8px 12px; border-radius: 12px; background: var(--secondary-background-color, rgba(127,127,127,.08)); }
.sl-kpis span { color: var(--secondary-text-color); }
.sl-stats { grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); }
.sl-split { margin: 12px 0 6px; }
.sl-split .bar { display: flex; height: 16px; border-radius: 8px; overflow: hidden; background: var(--secondary-background-color, rgba(127,127,127,.1)); }
.sl-split .bar i { display: block; height: 100%; }
.sl-split .leg { display: flex; flex-wrap: wrap; gap: 6px 16px; font-size: 12.5px; color: var(--secondary-text-color); margin-top: 6px; }
.sl-split .leg i { display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: 5px; vertical-align: -1px; }
.sl-grid { grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); }
.sl-fenster { display: grid; gap: 6px; margin: 10px 0; }
.sl-fenster div { padding: 8px 12px; border-radius: 12px; background: rgba(247,147,26,.12); }
.sl-hbars { display: flex; align-items: flex-end; gap: 3px; height: 90px; margin-top: 10px; }
.sl-hbars .h { flex: 1; display: flex; flex-direction: column; justify-content: flex-end; align-items: center; height: 100%; font-size: 10px; color: var(--secondary-text-color); }
.sl-hbars .h i { display: block; width: 100%; border-radius: 3px 3px 0 0; background: #f7931a; min-height: 1px; }
.sl-hbars .h.m i { background: #ffd54f; }
.sl-hbars .h.jetzt i { outline: 2px solid var(--primary-text-color); }
.sl-akku { display: grid; grid-template-columns: 90px 1fr auto; gap: 10px; align-items: center; margin: 8px 0; font-size: 14px; }
.sl-akku .soc { height: 18px; border-radius: 9px; background: var(--secondary-background-color, rgba(127,127,127,.12)); overflow: hidden; position: relative; }
.sl-akku .soc i { display: block; height: 100%; background: linear-gradient(90deg, #2fb7a5, #3fb950); }
.sl-akku .soc b { position: absolute; inset: 0; text-align: center; font-size: 12px; line-height: 18px; }
.sl-akku small { display: block; color: var(--secondary-text-color); font-size: 12px; }
.sl-vbars { display: flex; align-items: flex-end; gap: 6px; height: 180px; margin: 10px 0 4px; }
.sl-vbars .d { flex: 1; display: flex; align-items: flex-end; gap: 1px; height: 100%; position: relative; }
.sl-vbars .d i { flex: 1; display: block; border-radius: 3px 3px 0 0; min-height: 1px; }
.sl-vlbl { display: flex; gap: 6px; font-size: 11px; color: var(--secondary-text-color); }
.sl-vlbl span { flex: 1; text-align: center; overflow: hidden; white-space: nowrap; }
.sl-tblw { overflow-x: auto; margin-top: 12px; }
.sl-tbl { width: 100%; border-collapse: collapse; font-size: 13px; }
.sl-tbl th, .sl-tbl td { padding: 6px 8px; text-align: right; border-bottom: 1px solid var(--divider-color, rgba(127,127,127,.2)); white-space: nowrap; }
.sl-tbl th { color: var(--secondary-text-color); font-weight: 500; }
.sl-tbl th:first-child, .sl-tbl td:first-child { text-align: left; }
@media (max-width: 600px) {
  .sl-val { font-size: 30px; }
  .sl-lbl { font-size: 22px; }
  .sl-sub { display: none; }
  .sl-ico { font-size: 40px; }
  .sl-akku { grid-template-columns: 70px 1fr; }
  .sl-akku > div:last-child { grid-column: 1 / -1; text-align: left !important; }
}
.sl-prog { height: 14px; border-radius: 7px; background: var(--secondary-background-color, rgba(127,127,127,.12)); overflow: hidden; margin: 8px 0; }
.sl-prog i { display: block; height: 100%; background: linear-gradient(90deg, #f7931a, #3fb950); }
`;

const FARBEN = { pv: "#f7931a", verb: "#4a90e2", einsp: "#3fb950", bezug: "#e5534b", akku: "#2fb7a5", miner: "#c678dd", prog: "#ffb74d" };
/* je Speicher: Sensor meldet Laden negativ? (Einstellungen › Hausspeicher) */
const LOCALE_DE = "de-DE";
const VZ = (s, i) => Number((s || {})[i ? `speicher${i + 1}_vorzeichen` : "speicher_vorzeichen"]) === 1;
const SPEICHER = [
  ["speicher_soc", "speicher_leistung", "speicher_kwh"],
  ["speicher2_soc", "speicher2_leistung", "speicher2_kwh"],
  ["speicher3_soc", "speicher3_leistung", "speicher3_kwh"],
  ["speicher4_soc", "speicher4_leistung", "speicher4_kwh"],
  ["speicher5_soc", "speicher5_leistung", "speicher5_kwh"],
];

export function installSolar(cls, h) {
  const { fmt, escapeHtml } = h;
  const loc = () => h.locale();
  const kw = (w) => (!Number.isFinite(w) ? "–" : Math.abs(w) >= 1000 ? `${fmt(w / 1000, 2)} kW` : `${fmt(w)} W`);
  const kwh = (v, d) => (!Number.isFinite(v) ? "–" : `${fmt(v, d ?? (Math.abs(v) < 10 ? 1 : 0))} kWh`);
  const pct = (v) => (!Number.isFinite(v) ? "–" : `${fmt(Math.max(0, Math.min(100, v)))} %`);
  const uhr = (t) => new Date(t).toLocaleTimeString(loc(), { hour: "2-digit", minute: "2-digit" });
  const mitternacht = (tage = 0) => {
    const d = new Date();
    d.setHours(0, 0, 0, 0);
    d.setDate(d.getDate() + tage);
    return d;
  };

  const P = cls.prototype;

  P._solarAn = function () {
    return !!Number((this._settings || {}).solar_seite);
  };

  /* Leistung einer Rolle in W (kW wird umgerechnet) */
  P._sW = function (role) {
    const s = this.st(role);
    if (!s || !(this._cfg || {})[role]) return NaN;
    let v = parseFloat(s.state);
    if (!Number.isFinite(v)) return NaN;
    if (String((s.attributes || {}).unit_of_measurement || "").toLowerCase() === "kw") v *= 1000;
    return v;
  };

  const PV_ROLLEN = ["pv_erzeugung", "pv2_erzeugung", "pv3_erzeugung", "pv4_erzeugung", "pv5_erzeugung"];

  P._kwpGesamt = function () {
    const st = this._settings || {};
    let summe = 0;
    for (let n = 1; n <= Math.min(5, Number(st.pv_anlagen) || 1); n++) {
      summe += Number(st[`a${n}_kwp1`]) || 0;
      if (Number(st[`a${n}_richtungen`]) >= 2) summe += Number(st[`a${n}_kwp2`]) || 0;
    }
    return summe;
  };

  P._pvW = function () {
    const w = PV_ROLLEN.map((r) => this._sW(r)).filter(Number.isFinite);
    return w.length ? Math.max(0, w.reduce((a, x) => a + x, 0)) : NaN;
  };

  /* Alle eingerichteten Speicher: Ladestand, Leistung (Laden positiv), nutzbare kWh */
  P._akkuList = function () {
    const s = this._settings || {};
    const cfg = this._cfg || {};
    return SPEICHER.map(([socR, wR, kwhK], i) => {
      if (!cfg[socR] && !cfg[wR]) return null;
      let w = this._sW(wR);
      if (Number.isFinite(w) && VZ(s, i)) w = -w;
      return { nr: i + 1, soc: this.num(socR), w, kwh: Number(s[kwhK]) || 10 };
    }).filter(Boolean);
  };

  P._akkuW = function () {
    const l = this._akkuList().filter((a) => Number.isFinite(a.w));
    return l.length ? l.reduce((x, a) => x + a.w, 0) : NaN;
  };

  P._socGesamt = function () {
    const l = this._akkuList().filter((a) => Number.isFinite(a.soc));
    const kap = l.reduce((x, a) => x + a.kwh, 0);
    return kap ? l.reduce((x, a) => x + Math.max(0, Math.min(100, a.soc)) * a.kwh, 0) / kap : NaN;
  };

  P._minerW = function () {
    const ml = this._hass.states["sensor.s21_heizung_miner_leistung"];
    const v = ml && Number.isFinite(parseFloat(ml.state)) ? parseFloat(ml.state) : this.num("leistung");
    return Number.isFinite(v) ? Math.max(0, v) : 0;
  };

  /* Momentaufnahme: PV, Netz (+ Bezug), Speicher (+ Laden), Miner, Haus gesamt */
  P._solarJetzt = function () {
    const pv = this._pvW();
    const netz = this._netzImport();
    const akku = this._akkuW();
    const miner = this._minerW();
    let haus = this._sW("haus_verbrauch");
    if (!Number.isFinite(haus) && Number.isFinite(netz)) haus = (Number.isFinite(pv) ? pv : 0) + netz - (Number.isFinite(akku) ? akku : 0);
    return { pv, netz, akku, miner, haus, soc: this._socGesamt() };
  };

  /* ---------------------------------------------------------------- Live-Teil (bei jedem Update) */
  P._renderSolar = function () {
    if (!this.$("sl-flow")) return;
    const j = this._solarJetzt();
    const s = this._settings || {};
    const sw = (w) => Math.max(2.5, Math.min(11, 2.5 + (Math.abs(w) / 1000) * 1.6));
    const line = (k, on, rev, w, extra) => {
      const el = this.shadowRoot.querySelector(`[data-sl="${k}"]`);
      if (!el) return;
      el.classList.toggle("on", !!on);
      el.classList.toggle("rev", !!rev);
      if (extra) Object.entries(extra).forEach(([c, b]) => el.classList.toggle(c, !!b));
      el.style.strokeWidth = on ? sw(w) : "";
    };
    const imp = Math.max(0, j.netz || 0);
    const exp = Math.max(0, -(j.netz || 0));
    const hausOhne = Number.isFinite(j.haus) ? Math.max(0, j.haus - j.miner) : NaN;
    line("pv", j.pv > 30, false, j.pv);
    line("netz", Math.abs(j.netz) > 30, exp > 30, j.netz, { exp: exp > 30 });
    line("haus", hausOhne > 30, true, hausOhne);
    line("miner", j.miner > 30, true, j.miner);
    line("akku", Math.abs(j.akku) > 30, j.akku > 30, j.akku);
    this._set("sl-v-pv", kw(j.pv));
    const einzeln = PV_ROLLEN.map((r) => this._sW(r)).filter(Number.isFinite);
    this._set("sl-v-pv-sub", einzeln.length > 1 ? einzeln.map(kw).join(" + ") : this._kwpGesamt() > 0 && Number.isFinite(j.pv) ? `${fmt(this._kwpGesamt(), 1)} kWp` : "");
    this._set("sl-v-netz", exp > 30 ? kw(exp) : kw(imp));
    this._set("sl-v-netz-l", !Number.isFinite(j.netz) ? "Netz" : exp > 30 ? "Einspeisung" : "Netzbezug");
    this._set("sl-v-haus", kw(hausOhne));
    this._set("sl-v-miner", kw(j.miner));
    const akkus = this._akkuList();
    this.shadowRoot.querySelector('[data-sn="akku"]').style.display = akkus.length ? "" : "none";
    this.shadowRoot.querySelector('[data-sl="akku"]').style.display = akkus.length ? "" : "none";
    this._set("sl-v-akku", Number.isFinite(j.soc) ? `${fmt(j.soc)} %` : kw(j.akku));
    this._set("sl-v-akku-l", !Number.isFinite(j.akku) ? (akkus.length > 1 ? `${akkus.length} Speicher` : "Speicher") : j.akku > 30 ? `lädt ${kw(j.akku)}` : j.akku < -30 ? `entlädt ${kw(-j.akku)}` : "Ruhe");
    const ring = this.$("sl-ring");
    if (ring) ring.setAttribute("stroke-dasharray", `${Number.isFinite(j.soc) ? Math.max(0, Math.min(100, j.soc)) : 0} 100`);
    /* Kennzahlen jetzt */
    const pvH = Number.isFinite(j.pv) ? j.pv : 0;
    const ev = pvH > 30 ? ((pvH - exp) / pvH) * 100 : NaN;
    const aut = j.haus > 30 ? ((j.haus - imp) / j.haus) * 100 : NaN;
    this._set("sl-k-ev", pct(ev));
    this._set("sl-k-aut", pct(aut));
    this._set("sl-k-haus", kw(hausOhne));
    const kwp = this._kwpGesamt();
    this._set("sl-k-last", kwp > 0 && Number.isFinite(j.pv) ? `${fmt((j.pv / (kwp * 1000)) * 100)} % von ${fmt(kwp, 1)} kWp` : "–");
    const pj = this._progWert("jetzt");
    const fc = Number.isFinite(pj) ? pj : this._solarFcJetzt();
    this._set("sl-k-prog", Number.isFinite(fc) ? `${kw(fc)}${Number.isFinite(j.pv) && fc > 200 ? ` · ${fmt((j.pv / fc) * 100)} % erreicht` : ""}` : "–");
    const sun = this._hass.states["sun.sun"];
    if (sun) {
      const a = sun.attributes || {};
      const auf = a.next_rising ? new Date(a.next_rising) : null;
      const unter = a.next_setting ? new Date(a.next_setting) : null;
      this._set("sl-k-sonne", sun.state === "above_horizon" && unter ? `untergang ${uhr(unter)}` : auf ? `aufgang ${uhr(auf)}` : "–");
    }
    this._set("sl-badge", Number.isFinite(j.pv) ? (j.pv > 30 ? (exp > 30 ? `☀️ ${kw(exp)} Überschuss` : "☀️ Sonne wird genutzt") : "🌙 keine PV") : "PV-Sensor fehlt");
    /* Tipp: jetzt Großverbraucher einschalten */
    const tipp = this.$("sl-tipp");
    const grenze = Number(s.solar_tipp_w) || 1500;
    const akkuVoll = !akkus.length || !Number.isFinite(j.soc) || j.soc >= 90;
    const zeig = Number(s.solar_tipp ?? 1) && exp >= grenze && akkuVoll;
    tipp.hidden = !zeig;
    if (zeig) this._set("sl-tipp", `☀️ Gerade ${kw(exp)} Überschuss${akkus.length ? " und der Speicher ist voll" : ""} – guter Moment für Waschmaschine, Spülmaschine, Trockner oder E-Auto.`);
    /* Speicher-Details */
    this._renderAkkus(akkus);
    if (!this._slAt || Date.now() - this._slAt > 5 * 60e3) this._loadSolar();
  };

  P._renderAkkus = function (akkus) {
    const box = this.$("sl-akkus");
    if (!box) return;
    this.$("sl-akku-card").hidden = !akkus.length;
    if (!akkus.length) return;
    const zeile = (a, name) => {
      let eta = "";
      if (Number.isFinite(a.w) && Number.isFinite(a.soc)) {
        if (a.w > 50 && a.soc < 99.5) eta = `voll ca. ${uhr(Date.now() + (((100 - a.soc) / 100) * a.kwh / (a.w / 1000)) * 3600e3)}`;
        else if (a.w < -50 && a.soc > 0.5) eta = `leer ca. ${uhr(Date.now() + ((a.soc / 100) * a.kwh / (-a.w / 1000)) * 3600e3)}`;
      }
      const inhalt = Number.isFinite(a.soc) ? (a.soc / 100) * a.kwh : NaN;
      return `<div class="sl-akku"><div><b>${escapeHtml(name)}</b><small>${fmt(a.kwh, 1)} kWh</small></div><div class="soc"><i style="width:${Number.isFinite(a.soc) ? Math.max(0, Math.min(100, a.soc)) : 0}%"></i><b>${Number.isFinite(a.soc) ? fmt(a.soc) + " %" : "–"}</b></div><div style="text-align:right"><b>${Number.isFinite(a.w) ? (a.w > 30 ? "+" : "") + kw(a.w) : "–"}</b><small>${Number.isFinite(inhalt) ? kwh(inhalt) : ""}${eta ? " · " + eta : ""}</small></div></div>`;
    };
    let html = akkus.map((a) => zeile(a, `Speicher ${a.nr}`)).join("");
    if (akkus.length > 1) {
      const kap = akkus.reduce((x, a) => x + a.kwh, 0);
      html += zeile({ soc: this._socGesamt(), w: this._akkuW(), kwh: kap }, "Gesamt");
    }
    if (box.innerHTML !== html) box.innerHTML = html;
  };

  /* Prognose für die laufende Stunde aus der Stundenkurve (W) */
  P._solarFcJetzt = function () {
    const f = this._slFc || {};
    const t = new Date();
    t.setMinutes(0, 0, 0);
    const v = f[t.getTime()];
    return Number.isFinite(v) ? v : NaN;
  };

  /* ---------------------------------------------------------------- Daten laden (alle 5 Minuten) */
  P._energyQuellen = async function () {
    if (this._slEq !== undefined && Date.now() - (this._slEqAt || 0) < 3600e3) return this._slEq;
    this._slEqAt = Date.now();
    try {
      const prefs = await this._hass.callWS({ type: "energy/get_prefs" });
      const q = { pv: [], bezug: [], einsp: [], laden: [], entladen: [], fc: false };
      (prefs.energy_sources || []).forEach((src) => {
        if (src.type === "solar") {
          if (src.stat_energy_from) q.pv.push(src.stat_energy_from);
          if ((src.config_entry_solar_forecast || []).length) q.fc = true;
        } else if (src.type === "grid") {
          (src.flow_from || []).forEach((f) => f.stat_energy_from && q.bezug.push(f.stat_energy_from));
          (src.flow_to || []).forEach((f) => f.stat_energy_to && q.einsp.push(f.stat_energy_to));
          if (src.stat_energy_from) q.bezug.push(src.stat_energy_from);
          if (src.stat_energy_to) q.einsp.push(src.stat_energy_to);
        } else if (src.type === "battery") {
          if (src.stat_energy_to) q.laden.push(src.stat_energy_to);
          if (src.stat_energy_from) q.entladen.push(src.stat_energy_from);
        }
      });
      this._slEq = q.pv.length || q.bezug.length ? q : null;
    } catch (e) {
      this._slEq = null;
    }
    return this._slEq;
  };

  /* Energie je Zeitabschnitt: {t: {pv, bezug, einsp, laden, entladen}} in kWh – aus der eigenen Aufzeichnung der
     Hauszentrale (ab dem Neustart bei null). Das Energie-Dashboard von Home Assistant wird nicht mehr verwendet:
     falsch eingerichtete Geräte-Zähler (z. B. Wh als kWh) haben dort unsinnige Summen ergeben. */
  P._solarEnergie = async function (start, period) {
    const out = {};
    let d;
    try {
      d = await this._hass.callWS({ type: "s21_heizung/eigene_energie" });
    } catch (e) {
      return { daten: out, quelle: "eigene Aufzeichnung (noch nicht verfügbar)" };
    }
    const KEYS = ["pv", "bezug", "einsp", "laden", "entladen"];
    const add = (t, arr) => {
      if (t < start.getTime()) return;
      out[t] = out[t] || { pv: 0, bezug: 0, einsp: 0, laden: 0, entladen: 0 };
      KEYS.forEach((k, i) => (out[t][k] += Number(arr[i]) || 0));
    };
    Object.entries(d.tage || {}).forEach(([tag, v]) => {
      const [y, m, dd] = tag.split("-").map(Number);
      const tagT = new Date(y, m - 1, dd).getTime();
      const monT = new Date(y, m - 1, 1).getTime();
      const stunden = v.h ? Object.entries(v.h) : null;
      if (period === "hour" || period === "5minute") {
        (stunden || []).forEach(([h, arr]) => add(new Date(y, m - 1, dd, Number(h)).getTime(), arr));
      } else {
        const summe = stunden ? stunden.reduce((a, [, arr]) => a.map((x, i) => x + (Number(arr[i]) || 0)), [0, 0, 0, 0, 0]) : v.t || [0, 0, 0, 0, 0];
        if (period === "month") {
          if (tagT >= start.getTime()) add(monT >= start.getTime() ? monT : start.getTime(), summe);
        } else add(tagT, summe);
      }
    });
    const ab = d.erster_tag ? new Date(d.erster_tag).toLocaleDateString(LOCALE_DE, { day: "numeric", month: "long", year: "numeric" }) : "heute";
    return { daten: out, quelle: `eigene Aufzeichnung der Hauszentrale (seit ${ab})`, erster_tag: d.erster_tag };
  };

  /* alt: Energie-Dashboard / Leistungs-Sensoren – nicht mehr benutzt */
  P._solarEnergieHa = async function (start, period) {
    const q = await this._energyQuellen();
    const out = {};
    const add = (t, k, v) => {
      if (!Number.isFinite(v)) return;
      out[t] = out[t] || { pv: 0, bezug: 0, einsp: 0, laden: 0, entladen: 0 };
      out[t][k] += v;
    };
    if (q) {
      const ids = [...q.pv, ...q.bezug, ...q.einsp, ...q.laden, ...q.entladen];
      const res = await this._hass.callWS({ type: "recorder/statistics_during_period", start_time: start.toISOString(), statistic_ids: ids, period, types: ["change"], units: { energy: "kWh" } });
      const art = (id) => (q.pv.includes(id) ? "pv" : q.bezug.includes(id) ? "bezug" : q.einsp.includes(id) ? "einsp" : q.laden.includes(id) ? "laden" : "entladen");
      Object.entries(res || {}).forEach(([id, arr]) => arr.forEach((p) => add(this._ts(p.start), art(id), p.change)));
      return { daten: out, quelle: "Energie-Dashboard" };
    }
    /* Ohne Energie-Dashboard: aus den Leistungs-Sensoren (Mittelwerte) */
    const cfg = this._cfg || {};
    const ids = [...PV_ROLLEN, "netz", ...SPEICHER.map((x) => x[1])].map((r) => cfg[r]).filter(Boolean);
    const p2 = period === "day" || period === "month" ? "hour" : period;
    const res = await this._hass.callWS({ type: "recorder/statistics_during_period", start_time: start.toISOString(), statistic_ids: ids, period: p2, types: ["mean"] });
    const h = p2 === "5minute" ? 1 / 12 : 1;
    const faktor = (id) => (String(((this._hass.states[id] || {}).attributes || {}).unit_of_measurement || "W").toLowerCase() === "kw" ? 1 : 0.001);
    const bucket = (t) => {
      if (period === "day") {
        const d = new Date(t);
        d.setHours(0, 0, 0, 0);
        return d.getTime();
      }
      if (period === "month") {
        const d = new Date(t);
        return new Date(d.getFullYear(), d.getMonth(), 1).getTime();
      }
      return t;
    };
    const s = this._settings || {};
    Object.entries(res || {}).forEach(([id, arr]) =>
      arr.forEach((p) => {
        const t = bucket(this._ts(p.start));
        const e = p.mean * faktor(id) * h;
        if (PV_ROLLEN.some((r) => cfg[r] === id)) add(t, "pv", Math.max(0, e));
        else if (id === cfg.netz) {
          const imp = Number(s.netz_negativ) ? e : -e;
          add(t, imp >= 0 ? "bezug" : "einsp", Math.abs(imp));
        } else {
          const l = VZ(s, Math.max(0, SPEICHER.findIndex((x) => cfg[x[1]] === id))) ? -e : e;
          add(t, l >= 0 ? "laden" : "entladen", Math.abs(l));
        }
      })
    );
    return { daten: out, quelle: "Leistungs-Sensoren (Näherung – genauer mit dem Energie-Dashboard)" };
  };

  P._solarSumme = function (daten, von = -Infinity, bis = Infinity) {
    const z = { pv: 0, bezug: 0, einsp: 0, laden: 0, entladen: 0 };
    Object.entries(daten).forEach(([t, v]) => {
      if (t >= von && t < bis) Object.keys(z).forEach((k) => (z[k] += v[k] || 0));
    });
    z.verb = Math.max(0, z.pv + z.bezug + z.entladen - z.einsp - z.laden);
    z.selbst = Math.max(0, z.pv - z.einsp);
    z.ev = z.pv > 0.01 ? (z.selbst / z.pv) * 100 : NaN;
    z.aut = z.verb > 0.01 ? ((z.verb - z.bezug) / z.verb) * 100 : NaN;
    return z;
  };

  /* Stundenprognose (W je Stundenbeginn) aus Forecast.Solar/Solcast über das Energie-Dashboard oder Solcast-Attribute */
  P._solarPrognose = async function () {
    const fc = {};
    const eigen = this._progAttr();
    if (eigen.stunden && (eigen.eigen !== false || !Number.isFinite(this.num("pv_prognose_rest")))) {
      Object.entries(eigen.stunden).forEach(([t, wh]) => (fc[Number(t)] = Number(wh)));
      this._slFc = fc;
      return fc;
    }
    const q = await this._energyQuellen();
    if (q && q.fc) {
      try {
        const r = await this._hass.callWS({ type: "energy/solar_forecast" });
        Object.values(r || {}).forEach((e) =>
          Object.entries(e.wh_hours || {}).forEach(([iso, wh]) => {
            const t = new Date(iso).getTime();
            fc[t] = (fc[t] || 0) + Number(wh);
          })
        );
      } catch (e) {}
    }
    if (!Object.keys(fc).length) {
      const cfg = this._cfg || {};
      ["pv_prognose_heute", "pv_prognose_morgen", "pv_prognose_rest"].forEach((r) => {
        const a = ((this._hass.states[cfg[r]] || {}).attributes) || {};
        const liste = a.detailedHourly || a.detailedForecast || [];
        const halb = !a.detailedHourly && liste.length > 30;
        liste.forEach((p) => {
          const t0 = new Date(p.period_start).getTime();
          if (!Number.isFinite(t0)) return;
          const d = new Date(t0);
          d.setMinutes(0, 0, 0);
          const t = d.getTime();
          const w = Number(p.pv_estimate) * 1000 * (halb ? 0.5 : 1);
          if (Number.isFinite(w)) fc[t] = (fc[t] || 0) + w;
        });
      });
    }
    this._slFc = fc;
    return fc;
  };

  P._loadSolar = async function (force = false) {
    if (this._slBusy || (!force && this._slAt && Date.now() - this._slAt < 5 * 60e3)) return;
    this._slBusy = true;
    this._slAt = Date.now();
    try {
      const heute = mitternacht();
      const [e, fc] = await Promise.all([this._solarEnergie(heute, "hour"), this._solarPrognose()]);
      this._slHeute = e;
      this._renderSolarHeute(e, fc);
      this._renderSolarPrognose(fc, e);
      await this._renderSolarChart(fc);
      await this._renderSolarVerlauf(this._slTab || "7");
      await this._renderSolarBilanz();
    } catch (err) {
      console.warn("Solar", err);
    } finally {
      this._slBusy = false;
    }
  };

  P._renderSolarHeute = function (e) {
    const s = this._settings || {};
    const z = this._solarSumme(e.daten);
    const preis = Number(s.strompreis) || 0;
    const eins = Number(s.einspeiseverguetung) || 0;
    this._set("sl-quelle", `Quelle: ${e.quelle}`);
    this._set("sl-t-pv", kwh(z.pv));
    const kwp = this._kwpGesamt();
    this._set("sl-t-pv-s", kwp > 0 ? `${fmt(z.pv / kwp, 2)} kWh je kWp` : "");
    this._set("sl-t-verb", kwh(z.verb));
    const lab = (((this.st("status") || {}).attributes || {}).labor || {}).heute || {};
    this._set("sl-t-verb-s", Number.isFinite(lab.strom_kwh) ? `davon Miner ${kwh(lab.strom_kwh)}` : "");
    this._set("sl-t-ev", pct(z.ev));
    this._set("sl-t-aut", pct(z.aut));
    this._set("sl-t-einsp", kwh(z.einsp));
    this._set("sl-t-einsp-s", `${fmt(z.einsp * eins, 2)} € Vergütung`);
    this._set("sl-t-bezug", kwh(z.bezug));
    this._set("sl-t-bezug-s", `${fmt(z.bezug * preis, 2)} € Kosten`);
    this._set("sl-t-eur", `${fmt(z.selbst * preis + z.einsp * eins, 2)} €`);
    this._set("sl-t-co2", `${fmt((z.selbst * (Number(s.co2_g_kwh) || 380)) / 1000, 1)} kg`);
    /* Wohin ging der Sonnenstrom? */
    const minerPv = Math.min(z.selbst, Number(lab.pv_kwh) || 0);
    const akku = Math.min(z.laden, Math.max(0, z.selbst - minerPv));
    const haus = Math.max(0, z.selbst - minerPv - akku);
    const teile = [["Haus direkt", haus, FARBEN.verb], ["Speicher", akku, FARBEN.akku], ["Miner", minerPv, FARBEN.miner], ["Netz", z.einsp, FARBEN.einsp]].filter(([, v]) => v > 0.005);
    const summe = teile.reduce((x, [, v]) => x + v, 0);
    this.$("sl-split").innerHTML = summe > 0.01
      ? `<div class="dim small" style="margin-bottom:6px">Wohin ging der Sonnenstrom heute?</div><div class="bar">${teile.map(([, v, c]) => `<i style="width:${(v / summe) * 100}%;background:${c}"></i>`).join("")}</div><div class="leg">${teile.map(([n, v, c]) => `<span><i style="background:${c}"></i>${n} ${kwh(v)} (${fmt((v / summe) * 100)} %)</span>`).join("")}</div>`
      : "";
  };

  P._renderSolarPrognose = function (fc, e) {
    const s = this._settings || {};
    const n0 = mitternacht().getTime();
    const n1 = mitternacht(1).getTime();
    const n2 = mitternacht(2).getTime();
    const jetzt = Date.now();
    const summe = (von, bis) => Object.entries(fc).reduce((x, [t, w]) => (t >= von && t < bis ? x + w / 1000 : x), 0);
    const hatFc = Object.keys(fc).length > 0;
    const sensor = (r) => this._kwh(r);
    const heute = Number.isFinite(sensor("pv_prognose_heute")) ? sensor("pv_prognose_heute") : hatFc ? summe(n0, n1) : NaN;
    const stunde = new Date();
    stunde.setMinutes(0, 0, 0);
    const restFc = hatFc ? summe(stunde.getTime(), n1) - ((fc[stunde.getTime()] || 0) / 1000) * (new Date().getMinutes() / 60) : NaN;
    const rest = Number.isFinite(sensor("pv_prognose_rest")) ? sensor("pv_prognose_rest") : restFc;
    const morgen = Number.isFinite(sensor("pv_prognose_morgen")) ? sensor("pv_prognose_morgen") : hatFc ? summe(n1, n2) : NaN;
    const ist = this._solarSumme(e.daten).pv;
    this._set("sl-p-heute", kwh(heute));
    this._set("sl-p-heute-s", Number.isFinite(heute) && heute > 0 ? `${fmt((ist / heute) * 100)} % schon erzeugt` : "");
    this._set("sl-p-rest", kwh(rest));
    this._set("sl-p-rest-s", Number.isFinite(heute) && Number.isFinite(rest) ? `Erwartet gesamt ${kwh(ist + rest)}` : "");
    this._set("sl-p-morgen", kwh(morgen));
    const kwp = this._kwpGesamt();
    this._set("sl-p-morgen-s", Number.isFinite(morgen) && Number.isFinite(heute) && heute > 0 ? `${morgen >= heute ? "▲" : "▼"} ${fmt(Math.abs(morgen / heute - 1) * 100)} % ggü. heute` : kwp > 0 && Number.isFinite(morgen) ? `${fmt(morgen / kwp, 1)} kWh je kWp` : "");
    /* beste 3-Stunden-Fenster */
    const fenster = (von, bis) => {
      let best = null;
      for (let t = Math.max(von, stunde.getTime()); t + 3 * 3600e3 <= bis; t += 3600e3) {
        const v = [0, 1, 2].reduce((x, i) => x + (fc[t + i * 3600e3] || 0), 0) / 1000;
        if (!best || v > best.v) best = { t, v };
      }
      return best && best.v > 0.3 ? best : null;
    };
    const fh = fenster(n0, n1);
    const fm = fenster(n1, n2);
    const zeile = (txt, f) => `<div>⏰ <b>${txt}: ${new Date(f.t).getHours()}–${new Date(f.t + 3 * 3600e3).getHours()} Uhr</b> · etwa ${kwh(f.v)} Sonnenstrom</div>`;
    this.$("sl-fenster").innerHTML = fh || fm ? `<div class="sl-fenster">${fh ? zeile("Beste Zeit heute", fh) : ""}${fm ? zeile("Beste Zeit morgen", fm) : ""}</div>` : "";
    /* Stundenbalken heute + morgen */
    if (hatFc) {
      const stunden = [];
      for (let t = n0; t < n2; t += 3600e3) if (fc[t] > 0) stunden.push(t);
      const max = Math.max(1, ...stunden.map((t) => fc[t]));
      this.$("sl-pbars").innerHTML = stunden
        .map((t) => {
          const d = new Date(t);
          return `<div class="h ${t >= n1 ? "m" : ""} ${t === stunde.getTime() ? "jetzt" : ""}" title="${d.toLocaleDateString(loc(), { weekday: "short" })} ${d.getHours()}:00 · ${kw(fc[t])}"><i style="height:${(fc[t] / max) * 100}%"></i>${d.getHours() % 3 === 0 ? d.getHours() : ""}</div>`;
        })
        .join("");
      const pa = this._progAttr();
      this._set(
        "sl-p-hinweis",
        pa.stunden && pa.eigen !== false
          ? `Stundenprognose: heute orange, morgen gelb. Eigene Berechnung · ${pa.quelle || ""}${pa.lern_tage ? ` · gelernt aus ${pa.lern_tage} Tagen (Faktor ${fmt(pa.faktor, 2)})` : " · lernt noch"}${pa.fehler ? ` · ⚠ ${pa.fehler}` : ""}`
          : "Stundenprognose: heute orange, morgen gelb. Quelle: Prognose aus dem Energie-Dashboard (Forecast.Solar/Solcast)."
      );
    } else {
      this.$("sl-pbars").innerHTML = "";
      const pa = this._progAttr();
      this._set("sl-p-hinweis", pa.fehler ? `⚠ Eigene Prognose: ${pa.fehler}` : pa.eigen !== false ? "Die eigene Prognose wird gerade berechnet – Leistung, Neigung und Ausrichtung stellst du unter ⚙ Einstellungen › PV-Prognose ein." : "Für die Stundenkurve die PV-Prognose (z. B. Forecast.Solar) im Energie-Dashboard eintragen – oder unter ⚙ Einstellungen › PV-Prognose auf „Eigene Berechnung“ stellen.");
    }
    void jetzt;
  };

  P._renderSolarChart = async function (fc) {
    const cfg = this._cfg || {};
    const rollen = [...PV_ROLLEN, "netz", "haus_verbrauch", ...SPEICHER.map((x) => x[1]), ...SPEICHER.map((x) => x[0])];
    const ids = rollen.map((r) => cfg[r]).filter(Boolean);
    const miner = this._hass.states["sensor.s21_heizung_miner_leistung"] ? "sensor.s21_heizung_miner_leistung" : cfg.leistung;
    if (miner) ids.push(miner);
    const t0 = mitternacht().getTime();
    let r = {};
    try {
      r = await this._statSeries(ids, new Date(t0), "5minute", "mean");
    } catch (e) {}
    const s = this._settings || {};
    const conv = (id, v) => (String(((this._hass.states[id] || {}).attributes || {}).unit_of_measurement || "W").toLowerCase() === "kw" ? v * 1000 : v);
    const ser = (role) => {
      const id = cfg[role];
      return id && r[id] ? r[id].map(([t, v]) => [t, conv(id, v)]) : [];
    };
    const map = (arr) => new Map(arr.map(([t, v]) => [t, v]));
    const pv1 = ser("pv_erzeugung");
    const weitere = PV_ROLLEN.slice(1).map((r) => map(ser(r)));
    const pv = pv1.map(([t, v]) => [t, Math.max(0, v + weitere.reduce((a, m) => a + (m.get(t) || 0), 0))]);
    const netzRaw = ser("netz").map(([t, v]) => [t, Number(s.netz_negativ) ? v : -v]);
    const akkuM = new Map();
    SPEICHER.forEach(([, wR], i) => ser(wR).forEach(([t, v]) => akkuM.set(t, (akkuM.get(t) || 0) + (VZ(s, i) ? -v : v))));
    const pvM = map(pv);
    let verb = ser("haus_verbrauch");
    if (!verb.length) verb = netzRaw.map(([t, n]) => [t, Math.max(0, (pvM.get(t) || 0) + n - (akkuM.get(t) || 0))]);
    const series = [];
    if (pv.length) series.push({ name: "PV", color: FARBEN.pv, pts: pv });
    if (verb.length) series.push({ name: "Verbrauch", color: FARBEN.verb, pts: verb });
    if (netzRaw.length) series.push({ name: "Netz (+ Bezug / − Einspeisung)", color: FARBEN.bezug, pts: netzRaw });
    if (akkuM.size) series.push({ name: "Speicher (+ Laden)", color: FARBEN.akku, pts: [...akkuM.entries()].sort((a, b) => a[0] - b[0]) });
    if (miner && r[miner]) series.push({ name: "Miner", color: FARBEN.miner, pts: r[miner].map(([t, v]) => [t, conv(miner, v)]) });
    const fcPts = Object.entries(fc)
      .map(([t, w]) => [Number(t) + 1800e3, w])
      .filter(([t]) => t >= t0 && t < t0 + 864e5)
      .sort((a, b) => a[0] - b[0]);
    if (fcPts.length) series.push({ name: "Prognose", color: FARBEN.prog, pts: fcPts, dash: "6 5" });
    this._chart("sl-chart", series, "W", 0, { t0, t1: t0 + 864e5, line: true });
    /* Ladestand */
    const socSer = SPEICHER.map(([socR], i) => ({ name: `Speicher ${i + 1}`, color: ["#2fb7a5", "#3fb950", "#8bc34a", "#e0a03d", "#7e57c2"][i], pts: cfg[socR] && r[cfg[socR]] ? r[cfg[socR]] : [] })).filter((x) => x.pts.length);
    if (socSer.length) this._chart("sl-soc", socSer, "%", 0, { t0, t1: t0 + 864e5, line: true });
  };

  P._renderSolarVerlauf = async function (tab) {
    this._slTab = tab;
    this.$("sl-tabs").querySelectorAll("[data-sltab]").forEach((b) => b.classList.toggle("sel", b.dataset.sltab === tab));
    const box = this.$("sl-verlauf");
    const monate = tab === "12";
    const start = monate ? new Date(new Date().getFullYear(), new Date().getMonth() - 11, 1) : mitternacht(-(Number(tab) - 1));
    const e = await this._solarEnergie(start, monate ? "month" : "day");
    const keys = Object.keys(e.daten).map(Number).filter((t) => t >= start.getTime()).sort((a, b) => a - b);
    if (!keys.length) {
      box.innerHTML = `<p class="dim">Noch keine Daten für diesen Zeitraum.</p>`;
      return;
    }
    const zeilen = keys.map((t) => ({ t, ...this._solarSumme({ [t]: e.daten[t] }) }));
    const max = Math.max(0.1, ...zeilen.map((z) => Math.max(z.pv || 0, z.verb || 0, z.einsp || 0, z.bezug || 0)));
    const lbl = (t) => {
      const d = new Date(t);
      return monate ? d.toLocaleDateString(loc(), { month: "short" }) : tab === "7" ? d.toLocaleDateString(loc(), { weekday: "short", day: "numeric" }) : `${d.getDate()}.`;
    };
    const bars = zeilen
      .map((z) => `<div class="d" title="${lbl(z.t)}: PV ${kwh(z.pv)} · Verbrauch ${kwh(z.verb)} · Einspeisung ${kwh(z.einsp)} · Bezug ${kwh(z.bezug)}">${[[z.pv, FARBEN.pv], [z.verb, FARBEN.verb], [z.einsp, FARBEN.einsp], [z.bezug, FARBEN.bezug]].map(([v, c]) => `<i style="height:${Math.max(0, Math.min(100, ((v || 0) / max) * 100))}%;background:${c}"></i>`).join("")}</div>`)
      .join("");
    const ges = this._solarSumme(Object.fromEntries(keys.map((t) => [t, e.daten[t]])));
    const s = this._settings || {};
    const eur = ges.selbst * (Number(s.strompreis) || 0) + ges.einsp * (Number(s.einspeiseverguetung) || 0);
    const tabelle = tab === "30" ? "" : `<div class="sl-tblw"><table class="sl-tbl"><tr><th></th><th>PV</th><th>Verbrauch</th><th>Eingespeist</th><th>Netzbezug</th><th>Eigenverbr.</th><th>Autarkie</th></tr>${zeilen
      .slice()
      .reverse()
      .map((z) => `<tr><td>${lbl(z.t)}</td><td>${kwh(z.pv)}</td><td>${kwh(z.verb)}</td><td>${kwh(z.einsp)}</td><td>${kwh(z.bezug)}</td><td>${pct(z.ev)}</td><td>${pct(z.aut)}</td></tr>`)
      .join("")}</table></div>`;
    box.innerHTML = `<div class="gw-stats">
        <div class="gw-stat"><span>PV erzeugt</span><b>${kwh(ges.pv)}</b><small>Ø ${kwh(ges.pv / keys.length)} je ${monate ? "Monat" : "Tag"}</small></div>
        <div class="gw-stat"><span>Verbraucht</span><b>${kwh(ges.verb)}</b><small>Autarkie ${pct(ges.aut)}</small></div>
        <div class="gw-stat"><span>Eigenverbrauch</span><b>${pct(ges.ev)}</b><small>${kwh(ges.selbst)} selbst genutzt</small></div>
        <div class="gw-stat"><span>Ersparnis</span><b class="pos">${fmt(eur, 2)} €</b><small>Eigenverbrauch + Einspeisung</small></div>
      </div>
      <div class="sl-vbars">${bars}</div><div class="sl-vlbl">${zeilen.map((z) => `<span>${tab === "30" && new Date(z.t).getDate() % 5 !== 1 ? "" : lbl(z.t)}</span>`).join("")}</div>
      <div class="gw-legend"><span><i style="background:${FARBEN.pv}"></i>PV</span><span><i style="background:${FARBEN.verb}"></i>Verbrauch</span><span><i style="background:${FARBEN.einsp}"></i>Einspeisung</span><span><i style="background:${FARBEN.bezug}"></i>Netzbezug</span></div>
      ${tabelle}<p class="dim small">Quelle: ${escapeHtml(e.quelle)}</p>`;
  };

  P._renderSolarBilanz = async function () {
    const box = this.$("sl-bilanz");
    const s = this._settings || {};
    const seit = Number(s.pv_seit) > 0 ? new Date(Number(s.pv_seit) * 1000) : null;
    const start = seit || new Date(new Date().getFullYear(), new Date().getMonth() - 11, 1);
    if (!this._slBil || Date.now() - this._slBilAt > 6 * 3600e3) {
      this._slBil = await this._solarEnergie(start, "month");
      this._slBilAt = Date.now();
    }
    const z = this._solarSumme(this._slBil.daten, start.getTime());
    const preis = Number(s.strompreis) || 0;
    const eins = Number(s.einspeiseverguetung) || 0;
    const eur = z.selbst * preis + z.einsp * eins;
    const kosten = Number(s.pv_kosten) || 0;
    const erster = this._slBil.erster_tag ? new Date(this._slBil.erster_tag) : null;
    const ab = erster && erster > start ? erster : start;
    const monate = Math.max(1 / 30, (Date.now() - ab.getTime()) / (30.44 * 864e5));
    const jeJahr = (eur / monate) * 12;
    const rest = kosten > 0 && jeJahr > 0 ? (kosten - eur) / jeJahr : NaN;
    const co2 = (z.selbst * (Number(s.co2_g_kwh) || 380)) / 1e6;
    const amort = kosten > 0
      ? `<div class="sl-prog"><i style="width:${Math.min(100, (eur / kosten) * 100)}%"></i></div><p>${eur >= kosten ? `🎉 <b>Die Anlage hat sich bezahlt gemacht</b> – ${fmt(eur - kosten, 0)} € Gewinn bisher.` : `<b>${fmt((eur / kosten) * 100)} %</b> der Anschaffung (${fmt(kosten, 0)} €) sind wieder drin${Number.isFinite(rest) ? ` – bei gleichem Tempo in etwa <b>${fmt(rest, 1)} Jahren</b> abbezahlt` : ""}.`}</p>`
      : `<p class="dim small">Trage unter ⚙ Einstellungen › Solar die Anschaffungskosten und das Datum der Inbetriebnahme ein, dann rechnet die Seite die Amortisation.</p>`;
    box.innerHTML = `<div class="gw-stats">
        <div class="gw-stat"><span>${erster && erster > start ? `Seit ${erster.toLocaleDateString(loc(), { day: "numeric", month: "short", year: "numeric" })}` : seit ? "Seit Inbetriebnahme" : "Letzte 12 Monate"}</span><b>${kwh(z.pv)}</b><small>Sonnenstrom erzeugt</small></div>
        <div class="gw-stat"><span>Selbst genutzt</span><b>${kwh(z.selbst)}</b><small>${pct(z.ev)} Eigenverbrauch</small></div>
        <div class="gw-stat"><span>Ersparnis + Vergütung</span><b class="pos">${fmt(eur, 0)} €</b><small>${monate >= 1 ? `≈ ${fmt(jeJahr, 0)} € je Jahr` : "Hochrechnung aufs Jahr ab 1 Monat Aufzeichnung"}</small></div>
        <div class="gw-stat"><span>CO₂ vermieden</span><b>${fmt(co2, co2 < 10 ? 2 : 1)} t</b><small>${fmt(Number(s.co2_g_kwh) || 380)} g je kWh Netzstrom</small></div>
      </div>${amort}<p class="dim small">Ersparnis = selbst genutzter Sonnenstrom × Strompreis (${fmt(preis * 100, 1)} ct) + Einspeisung × Vergütung (${fmt(eins * 100, 1)} ct). Sonnenstrom für den Miner zählt als Eigenverbrauch. Quelle: ${escapeHtml(this._slBil.quelle || "")}.</p>`;
  };

  P._solarSetup = function () {
    const tabs = this.$("sl-tabs");
    if (!tabs || tabs._ok) return;
    tabs._ok = true;
    tabs.querySelectorAll("[data-sltab]").forEach((b) => b.addEventListener("click", () => this._renderSolarVerlauf(b.dataset.sltab)));
  };
}
