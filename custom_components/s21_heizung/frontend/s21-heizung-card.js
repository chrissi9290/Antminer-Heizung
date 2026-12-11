/* Hauszentrale – Dashboard-Karte (type: custom:antminer-heizung-card) */
const CARD_VERSION = "7.4.1";

const T = {
  de: { mint: "mint mit PV", title: "Hauszentrale", oben: "oben", unten: "unten", miner: "Miner", pv: "PV-Überschuss", hash: "Hashrate", ertrag: "Ertrag", auto: "Automatik", hand: "Hand", plan: "Fahrplan 24 h", open: "Öffnen", kein: "Kein Fahrplan", strat: { regelung: "Regelung", pv: "PV", boerse: "Strombörse", waerme: "Wärmebedarf", manuell: "Manuell" }, phase: { aus: "aus", vorlauf: "startet", laeuft: "heizt", nachlauf: "Nachlauf", notaus: "NOTAUS" } },
  en: { mint: "mining on PV", title: "Hauszentrale", oben: "top", unten: "bottom", miner: "Miner", pv: "PV surplus", hash: "Hashrate", ertrag: "Revenue", auto: "Automatic", hand: "Manual", plan: "Schedule 24 h", open: "Open", kein: "No schedule", strat: { regelung: "Control", pv: "PV", boerse: "Spot price", waerme: "Heat demand", manuell: "Manual" }, phase: { aus: "off", vorlauf: "starting", laeuft: "heating", nachlauf: "run-on", notaus: "EMERGENCY STOP" } },
};

function tempColor(t) {
  if (!Number.isFinite(t)) return "#8b93a3";
  const stops = [[25, [59, 130, 246]], [40, [34, 197, 94]], [50, [245, 158, 11]], [60, [240, 138, 36]], [70, [220, 38, 38]]];
  if (t <= stops[0][0]) return `rgb(${stops[0][1]})`;
  for (let i = 1; i < stops.length; i++) {
    if (t <= stops[i][0]) {
      const [t0, c0] = stops[i - 1];
      const [t1, c1] = stops[i];
      const f = (t - t0) / (t1 - t0);
      return `rgb(${c0.map((c, k) => Math.round(c + f * (c1[k] - c))).join(",")})`;
    }
  }
  return `rgb(${stops[stops.length - 1][1]})`;
}

class AntminerHeizungCard extends HTMLElement {
  static getStubConfig() {
    return { fahrplan: true };
  }

  setConfig(config) {
    this._config = { fahrplan: true, ...(config || {}) };
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
  }

  getCardSize() {
    return this._config && this._config.fahrplan ? 5 : 3;
  }

  set hass(h) {
    this._hass = h;
    this._lang = (() => {
      try {
        const l = localStorage.getItem("s21_lang");
        if (l) return l;
      } catch (e) {}
      return (h.language || "de").startsWith("de") ? "de" : "en";
    })();
    if (!this._ents && !this._loading) this._load();
    if (this._config.fahrplan && (!this._fpAt || Date.now() - this._fpAt > 15 * 60e3)) this._loadFp();
    this._render();
  }

  async _load() {
    this._loading = true;
    try {
      const r = await this._hass.callWS({ type: "s21_heizung/config" });
      this._ents = r.entities || {};
    } catch (e) {
      this._ents = {};
      this._err = "Hauszentrale ist nicht eingerichtet";
    }
    this._loading = false;
    this._render();
  }

  async _loadFp() {
    this._fpAt = Date.now();
    try {
      this._fp = await this._hass.callWS({ type: "s21_heizung/fahrplan" });
    } catch (e) {
      this._fp = null;
    }
    this._render();
  }

  _st(role) {
    const id = role.includes(".") ? role : (this._ents || {})[role];
    return id ? this._hass.states[id] : undefined;
  }

  _n(role) {
    const s = this._st(role);
    const v = s ? parseFloat(s.state) : NaN;
    return Number.isFinite(v) ? v : NaN;
  }

  _f(v, d = 0) {
    return Number.isFinite(v) ? v.toLocaleString(this._lang === "de" ? "de-DE" : "en-US", { minimumFractionDigits: d, maximumFractionDigits: d }) : "–";
  }

  _render() {
    if (!this.shadowRoot || !this._hass) return;
    const t = T[this._lang] || T.de;
    if (this._err) {
      this.shadowRoot.innerHTML = `<ha-card><div style="padding:16px">${this._err}</div></ha-card>`;
      return;
    }
    const status = this._hass.states["sensor.s21_heizung_status"];
    const a = (status && status.attributes) || {};
    const oben = this._n("puffer_oben");
    const unten = this._n("puffer_unten");
    const miner = this._n("sensor.s21_heizung_miner_leistung");
    const pv = this._n("pv");
    const hash = this._n("hashrate");
    const er = this._n("sensor.s21_heizung_ertrag");
    const steu = (this._st("steuerung") || {}).state || a.steuerung;
    const phase = a.phase || "aus";
    const strat = a.fahrplan_strategie || "regelung";
    let plan = "";
    if (this._config.fahrplan) {
      const st = ((this._fp && this._fp.stunden) || []).slice(0, 24);
      if (st.length) {
        const max = Math.max(1000, ...st.map((x) => Math.max(x.w, x.pv)));
        plan = `<div class="plan"><div class="ph"><span>${t.plan}</span><span>${t.strat[strat] || strat}</span></div><div class="bars">${st
          .map((x) => {
            const h = new Date(x.t).getHours();
            const pvT = Math.max(0, x.w - x.netz);
            return `<div class="b" title="${h}:00 · ${this._f(x.w)} W · ${x.grund}"><i class="pvA" style="height:${(x.pv / max) * 100}%"></i><i class="w" style="height:${(pvT / max) * 100}%"></i><i class="n" style="height:${(x.netz / max) * 100}%;bottom:${(pvT / max) * 100}%"></i><span>${h % 6 === 0 ? h : ""}</span></div>`;
          })
          .join("")}</div></div>`;
      } else plan = `<div class="plan dim">${t.kein}</div>`;
    }
    const ueb = a.anwendung === "ueberschuss";
    const tank = ueb ? `<svg viewBox="0 0 60 120" class="tank"><circle cx="30" cy="40" r="18" fill="#facc15"/><g stroke="#facc15" stroke-width="4" stroke-linecap="round">${[0, 45, 90, 135, 180, 225, 270, 315].map((d) => `<line x1="${30 + Math.cos((d * Math.PI) / 180) * 24}" y1="${40 + Math.sin((d * Math.PI) / 180) * 24}" x2="${30 + Math.cos((d * Math.PI) / 180) * 30}" y2="${40 + Math.sin((d * Math.PI) / 180) * 30}"/>`).join("")}</g><text x="30" y="100" text-anchor="middle" font-size="22">⛏️</text></svg>` : `<svg viewBox="0 0 60 120" class="tank"><defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${tempColor(oben)}"/><stop offset="1" stop-color="${tempColor(unten)}"/></linearGradient></defs><rect x="6" y="4" width="48" height="112" rx="18" fill="url(#g)" stroke="rgba(0,0,0,.15)"/></svg>`;
    const html = `<style>
      ha-card{padding:16px;font-family:var(--paper-font-body1_-_font-family,inherit)}
      .hd{display:flex;align-items:center;gap:8px;margin-bottom:12px}.hd h2{font-size:16px;margin:0;flex:1}
      .pill{padding:3px 10px;border-radius:99px;font-size:12px;font-weight:700;background:var(--secondary-background-color,#eee)}
      .pill.on{background:#F08A24;color:#fff}.pill.bad{background:#db4437;color:#fff}
      .main{display:grid;grid-template-columns:70px 1fr;gap:14px;align-items:center}
      .tankw{position:relative}.tank{width:60px;height:120px;display:block}
      .tl{position:absolute;left:0;right:0;text-align:center;font-weight:800;font-size:13px;color:#fff;text-shadow:0 1px 2px rgba(0,0,0,.5)}
      .tl.o{top:14px}.tl.u{bottom:14px}
      .kp{display:grid;grid-template-columns:1fr 1fr;gap:8px 14px}.kp div{display:flex;flex-direction:column}
      .kp span{font-size:11px;color:var(--secondary-text-color);text-transform:uppercase;letter-spacing:.4px}.kp b{font-size:18px}
      .st{font-size:13px;color:var(--secondary-text-color);margin:10px 0 0}
      .btns{display:flex;gap:8px;margin-top:10px}.btns button{flex:1;border:1px solid var(--divider-color,#ccc);background:transparent;color:var(--primary-text-color);border-radius:10px;padding:7px;font:inherit;font-weight:600;cursor:pointer}
      .btns button.sel{background:#F08A24;border-color:#F08A24;color:#fff}
      .plan{margin-top:12px}.ph{display:flex;justify-content:space-between;font-size:12px;color:var(--secondary-text-color);margin-bottom:4px}
      .bars{display:flex;gap:2px;height:56px;align-items:flex-end}.b{flex:1;position:relative;height:100%}
      .b i{position:absolute;left:0;right:0;bottom:0;border-radius:2px}.b i.pvA{background:rgba(255,200,40,.3)}.b i.w{background:#F08A24}.b i.n{background:#e2574c}
      .b span{position:absolute;bottom:-14px;left:0;font-size:9px;color:var(--secondary-text-color)}
      .dim{color:var(--secondary-text-color);font-size:12px}
    </style>
    <ha-card>
      <div class="hd"><h2>${this._config.title || t.title}</h2><span class="pill ${phase === "laeuft" ? "on" : phase === "notaus" ? "bad" : ""}">${ueb && phase === "laeuft" ? t.mint : t.phase[phase] || phase}</span></div>
      <div class="main">
        <div class="tankw">${tank}${ueb ? "" : `<div class="tl o">${this._f(oben, 0)}°</div><div class="tl u">${this._f(unten, 0)}°</div>`}</div>
        <div class="kp">
          <div><span>${t.miner}</span><b>${this._f(miner)} W</b></div>
          <div><span>${t.pv}</span><b>${this._f(pv)} W</b></div>
          <div><span>${t.hash}</span><b>${this._f(hash, 1)} TH/s</b></div>
          <div><span>${t.ertrag}</span><b>${this._f(er, 3)} €/h</b></div>
        </div>
      </div>
      <p class="st">${(status && status.state) || ""}</p>
      <div class="btns"><button data-m="Automatik" class="${steu === "Automatik" ? "sel" : ""}">${t.auto}</button><button data-m="Hand" class="${steu === "Hand" ? "sel" : ""}">${t.hand}</button><button data-open>${t.open}</button></div>
      ${plan}
    </ha-card>`;
    if (html === this._last) return;
    this._last = html;
    this.shadowRoot.innerHTML = html;
    this.shadowRoot.querySelectorAll("[data-m]").forEach((b) =>
      b.addEventListener("click", () => {
        const id = (this._ents || {}).steuerung || "select.s21_heizung_steuerung";
        this._hass.callService("select", "select_option", { entity_id: id, option: b.dataset.m });
      })
    );
    const o = this.shadowRoot.querySelector("[data-open]");
    if (o)
      o.addEventListener("click", () => {
        history.pushState(null, "", "/s21-heizung");
        window.dispatchEvent(new CustomEvent("location-changed"));
      });
  }
}

if (!customElements.get("antminer-heizung-card")) {
  customElements.define("antminer-heizung-card", AntminerHeizungCard);
  window.customCards = window.customCards || [];
  window.customCards.push({ type: "antminer-heizung-card", name: "Hauszentrale", description: "Puffer, Miner, Status und Fahrplan auf einen Blick", preview: true });
  console.info(`%c ANTMINER-HEIZUNG-CARD %c ${CARD_VERSION} `, "background:#F08A24;color:#fff;font-weight:700", "");
}

/* ---------------------------------------------------------------- Müll- und Wetter-Karte */
const WMO_IC = { 0: ["☀️", "🌙"], 1: ["🌤️", "🌙"], 2: ["⛅", "☁️"], 3: ["☁️", "☁️"], 45: ["🌫️", "🌫️"], 48: ["🌫️", "🌫️"], 51: ["🌦️", "🌧️"], 53: ["🌦️", "🌧️"], 55: ["🌧️", "🌧️"], 56: ["🌧️", "🌧️"], 57: ["🌧️", "🌧️"], 61: ["🌦️", "🌧️"], 63: ["🌧️", "🌧️"], 65: ["🌧️", "🌧️"], 66: ["🌧️", "🌧️"], 67: ["🌧️", "🌧️"], 71: ["🌨️", "🌨️"], 73: ["🌨️", "🌨️"], 75: ["❄️", "❄️"], 77: ["🌨️", "🌨️"], 80: ["🌦️", "🌧️"], 81: ["🌧️", "🌧️"], 82: ["⛈️", "⛈️"], 85: ["🌨️", "🌨️"], 86: ["❄️", "❄️"], 95: ["⛈️", "⛈️"], 96: ["⛈️", "⛈️"], 99: ["⛈️", "⛈️"] };
const ezIcon = (c, tag = 1) => (WMO_IC[c] || ["🌡️", "🌡️"])[tag ? 0 : 1];
const EZ_CSS = `ha-card{padding:14px 16px;font-family:var(--paper-font-body1_-_font-family,Roboto,sans-serif)}
.h{display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;font-weight:600}.h small{font-weight:400;color:var(--secondary-text-color)}
.z{display:grid;grid-template-columns:12px 1fr auto;gap:10px;align-items:center;padding:7px 10px;border-radius:12px;background:var(--secondary-background-color,rgba(127,127,127,.08));margin-top:6px;font-size:14px}
.z i{width:12px;height:12px;border-radius:50%;display:block}.z.bald{outline:2px solid #f7931a}.z small{color:var(--secondary-text-color)}
.dim{color:var(--secondary-text-color);font-size:13px}
.now{display:flex;align-items:center;gap:14px}.now .ic{font-size:48px;line-height:1}.now .t{font-size:38px;font-weight:700;line-height:1}
.days{display:grid;grid-template-columns:repeat(var(--n,5),1fr);gap:6px;margin-top:12px;text-align:center;font-size:12.5px}.days b{display:block;font-size:20px;margin:2px 0}
.warn{margin-top:8px;padding:6px 10px;border-radius:10px;background:rgba(229,83,75,.12);color:#c62828;font-size:13px}`;

class EzBasisCard extends HTMLElement {
  setConfig(config) {
    this._config = { ...(config || {}) };
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
  }
  set hass(h) {
    const erst = !this._hass;
    this._hass = h;
    if (erst || Date.now() - (this._at || 0) > 15 * 60000) this._laden();
  }
  async _laden() {
    this._at = Date.now();
    try {
      this._d = await this._hass.callWS({ type: "s21_heizung/zuhause", aktion: this._aktion });
      this._err = null;
    } catch (e) {
      this._err = e.message || String(e);
    }
    this._zeigen();
  }
  _loc() {
    return (this._hass && this._hass.locale && this._hass.locale.language) || (this._hass && this._hass.language) || "de";
  }
}

class EzMuellCard extends EzBasisCard {
  constructor() {
    super();
    this._aktion = "muell";
  }
  static getStubConfig() {
    return { anzahl: 4 };
  }
  getCardSize() {
    return 3;
  }
  _zeigen() {
    const de = this._loc().startsWith("de");
    const n = Number(this._config.anzahl) || 4;
    const t = ((this._d || {}).termine || []).slice(0, n);
    const wann = (x) => (x.tage === 0 ? (de ? "heute" : "today") : x.tage === 1 ? (de ? "morgen" : "tomorrow") : de ? `in ${x.tage} Tagen` : `in ${x.tage} days`);
    const esc = (s) => String(s || "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
    this.shadowRoot.innerHTML = `<style>${EZ_CSS}</style><ha-card><div class="h">🗑️ ${esc(this._config.title || (de ? "Müllabfuhr" : "Waste collection"))}</div>
      ${t.length ? t.map((x) => `<div class="z ${x.tage <= 1 ? "bald" : ""}"><i style="background:${x.farbe}"></i><span>${esc(x.name)}<br><small>${new Date(x.datum).toLocaleDateString(this._loc(), { weekday: "short", day: "2-digit", month: "2-digit" })}</small></span><b>${wann(x)}</b></div>`).join("") : `<div class="dim">${esc(this._err || (this._d || {}).fehler || (de ? "Keine Termine" : "No dates"))}</div>`}
    </ha-card>`;
  }
}

class EzWetterCard extends EzBasisCard {
  constructor() {
    super();
    this._aktion = "wetter";
  }
  static getStubConfig() {
    return { tage: 5 };
  }
  getCardSize() {
    return 4;
  }
  _zeigen() {
    const de = this._loc().startsWith("de");
    const D = this._d || {};
    const d = D.daten || {};
    const c = d.current;
    const esc = (s) => String(s || "").replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[ch]);
    if (!c) {
      this.shadowRoot.innerHTML = `<style>${EZ_CSS}</style><ha-card><div class="dim">${esc(this._err || D.fehler || "…")}</div></ha-card>`;
      return;
    }
    const dy = d.daily || {};
    const n = Math.min(7, Number(this._config.tage) || 5);
    const f = (v, k = 0) => (Number.isFinite(v) ? v.toLocaleString(this._loc(), { maximumFractionDigits: k, minimumFractionDigits: k }) : "–");
    const tage = (dy.time || []).slice(0, n).map((t, i) => `<div>${i === 0 ? (de ? "Heute" : "Today") : new Date(t).toLocaleDateString(this._loc(), { weekday: "short" })}<b>${ezIcon(dy.weather_code[i])}</b>${f(dy.temperature_2m_max[i])}° <span class="dim">${f(dy.temperature_2m_min[i])}°</span>${dy.precipitation_probability_max[i] >= 30 ? `<br><span style="color:#1e88e5">💧${dy.precipitation_probability_max[i]}%</span>` : ""}</div>`).join("");
    const warn = (D.warnungen || []).slice(0, 2).map((a) => `<div class="warn">⚠️ ${esc(a.titel)}</div>`).join("");
    this.shadowRoot.innerHTML = `<style>${EZ_CSS}</style><ha-card><div class="h">${esc(this._config.title || D.ort || (de ? "Wetter" : "Weather"))}<small>💨 ${f(c.wind_speed_10m)} km/h · 💧 ${f(c.relative_humidity_2m)} %</small></div>
      <div class="now"><span class="ic">${ezIcon(c.weather_code, c.is_day)}</span><div><div class="t">${f(c.temperature_2m, 1)}°</div><div class="dim">${de ? "gefühlt" : "feels"} ${f(c.apparent_temperature)}°</div></div></div>
      ${warn}<div class="days" style="--n:${n}">${tage}</div></ha-card>`;
  }
}

/* ---------------------------------------------------------------- Räume / Thermostate als Kacheln */
const RA_CSS = `ha-card{padding:12px 14px}
.kopf{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:10px}.kopf h3{margin:0;font-size:16px}
.kopf button{padding:6px 12px;border-radius:999px;border:1px solid var(--divider-color,#ccc);background:transparent;color:var(--primary-text-color);font:inherit;font-size:13px;cursor:pointer}
.kopf button.an{background:#1e88e5;border-color:#1e88e5;color:#fff;font-weight:600}
.g{display:grid;grid-template-columns:repeat(var(--sp,auto-fill),minmax(160px,1fr));gap:10px}
.t{border-radius:16px;padding:10px 12px;background:var(--secondary-background-color,rgba(127,127,127,.08));border:2px solid transparent;display:flex;flex-direction:column;gap:4px}
.t.heizt{border-color:rgba(240,138,36,.55)}.t.fenster{border-color:rgba(30,136,229,.6);background:rgba(30,136,229,.08)}.t.boost{border-color:#e53935}
.n{display:flex;justify-content:space-between;gap:6px;font-weight:700;font-size:14px}.n small{font-weight:400;font-size:12px}
.w{display:flex;align-items:baseline;gap:8px}.w .i{font-size:28px;font-weight:700;line-height:1}.w .s{font-size:13px;color:var(--secondary-text-color)}
.gr{font-size:12px;color:var(--secondary-text-color);min-height:15px;line-height:1.3}.kl{font-size:11.5px;color:var(--secondary-text-color)}.kl .w8{color:#e53935;font-weight:600}
.m{display:flex;gap:4px}.m button{flex:1;padding:6px 0;border-radius:10px;border:1px solid var(--divider-color,#ccc);background:var(--card-background-color,#fff);color:var(--primary-text-color);font:inherit;font-size:12.5px;cursor:pointer}
.m button.on{background:#f08a24;border-color:#f08a24;color:#fff;font-weight:600}
.m button.bo{background:#e53935;border-color:#e53935;color:#fff}`;

class EzRaeumeCard extends HTMLElement {
  static getStubConfig() {
    return { boost_min: 60 };
  }
  setConfig(c) {
    this._config = { abwesend: true, ...(c || {}) };
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
  }
  getCardSize() {
    return 4;
  }
  set hass(h) {
    this._hass = h;
    this._zeigen();
  }
  async _ws(data) {
    try {
      await this._hass.callWS({ type: "s21_heizung/raeume", ...data });
    } catch (e) {
      alert(e.message || String(e));
    }
  }
  _zeigen() {
    const h = this._hass;
    if (!h) return;
    const de = !String((h.locale && h.locale.language) || h.language || "de").startsWith("en");
    const st = h.states["sensor.s21_heizung_status"];
    const A = ((st && st.attributes) || {}).raeume || {};
    let liste = A.liste || [];
    const filt = this._config.raeume;
    if (Array.isArray(filt) && filt.length) liste = filt.map((x) => liste.find((r) => r.id === x || r.name === x)).filter(Boolean);
    const f = (v, d = 1) => (Number.isFinite(v) ? v.toLocaleString(de ? "de-DE" : "en-GB", { minimumFractionDigits: d, maximumFractionDigits: d }) : "–");
    const esc = (x) => String(x ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
    const bm = Number(this._config.boost_min) || 60;
    const kompakt = !!this._config.kompakt;
    const tiles = liste.map((r) => {
      const boost = r.boost_bis && r.boost_bis * 1000 > Date.now();
      const rest = boost ? Math.max(1, Math.round((r.boost_bis * 1000 - Date.now()) / 60000)) : 0;
      const ic = [r.fenster ? "🪟" : "", r.heizt ? "🔥" : "", Number.isFinite(r.batterie) && r.batterie < 20 ? "🪫" : "", r.offline ? "📵" : ""].join("");
      const k = r.klima || {};
      const kl = [Number.isFinite(k.rh) ? `💧 ${f(k.rh, 0)} %` : "", Number.isFinite(k.co2) ? `CO₂ ${f(k.co2, 0)}` : "", k.lueften ? `<span class="w8">🪟 ${de ? "lüften" : "ventilate"}</span>` : ""].filter(Boolean).join(" · ");
      const knoepfe = kompakt ? "" : `<div class="m">
          <button data-a="auto" data-id="${esc(r.id)}" class="${r.modus === "auto" ? "on" : ""}" title="${de ? "Zeitplan" : "Schedule"}">📅</button>
          ${r.modus === "manuell" ? `<button data-a="minus" data-id="${esc(r.id)}">−</button><button class="on" data-a="manuell" data-id="${esc(r.id)}">${f(r.manuell)}°</button><button data-a="plus" data-id="${esc(r.id)}">＋</button>` : `<button data-a="manuell" data-id="${esc(r.id)}" title="${de ? "Manuell" : "Manual"}">✋</button>`}
          <button data-a="aus" data-id="${esc(r.id)}" class="${r.modus === "aus" ? "on" : ""}" title="${de ? "Aus" : "Off"}">⏹</button>
          <button data-a="${boost ? "boost_aus" : "boost"}" data-id="${esc(r.id)}" class="${boost ? "bo" : ""}" title="Boost ${bm} min">${boost ? `🚀 ${rest}′` : "🚀"}</button>
        </div>`;
      return `<div class="t ${r.heizt ? "heizt" : ""} ${r.fenster ? "fenster" : ""} ${boost ? "boost" : ""}">
        <div class="n"><span>${esc(r.name)}</span><small>${ic}</small></div>
        <div class="w"><span class="i">${f(r.ist)}°</span><span class="s">→ ${r.soll == null ? (de ? "aus" : "off") : `${f(r.soll)}°`}</span></div>
        <div class="gr">${esc(r.grund || "")}</div>
        ${kl ? `<div class="kl">${kl}</div>` : ""}
        ${knoepfe}
      </div>`;
    }).join("");
    const abw = !!A.abwesend;
    const html = `<style>${RA_CSS}</style><ha-card><div class="kopf"><h3>${esc(this._config.title || (de ? "Räume" : "Rooms"))}</h3>${this._config.abwesend ? `<button data-a="abw" class="${abw ? "an" : ""}">🧳 ${abw ? (de ? "Abwesend" : "Away") : de ? "Zuhause" : "Home"}</button>` : ""}</div>
      ${liste.length ? `<div class="g" style="${this._config.spalten ? `--sp:${Number(this._config.spalten)}` : ""}">${tiles}</div>` : `<div class="gr">${A.aktiv === false ? (de ? "Räume-Steuerung ist aus (Hauszentrale › Räume)." : "Room control is off.") : de ? "Noch keine Räume eingerichtet (Hauszentrale › Räume)." : "No rooms yet."}</div>`}</ha-card>`;
    this._liste = liste;
    this._abw = abw;
    if (html === this._html) return;
    this._html = html;
    this.shadowRoot.innerHTML = html;
    this.shadowRoot.querySelectorAll("button[data-a]").forEach((b) => b.addEventListener("click", () => this._klick(b.dataset.a, b.dataset.id)));
  }
  _klick(a, id) {
    const r = (this._liste || []).find((x) => x.id === id) || {};
    if (a === "abw") return this._ws({ aktion: "abwesend", an: !this._abw });
    if (a === "auto" || a === "aus") return this._ws({ aktion: "modus", ziel: id, modus: a });
    if (a === "manuell") return this._ws({ aktion: "modus", ziel: id, modus: "manuell", temp: r.manuell || 21 });
    if (a === "plus" || a === "minus") return this._ws({ aktion: "modus", ziel: id, modus: "manuell", temp: Math.min(30, Math.max(5, (Number(r.manuell) || 21) + (a === "plus" ? 0.5 : -0.5))) });
    if (a === "boost") return this._ws({ aktion: "boost", ziel: id, minuten: Number(this._config.boost_min) || 60 });
    if (a === "boost_aus") return this._ws({ aktion: "boost_aus", ziel: id });
  }
}

/* ---------------------------------------------------------------- Kompakte Handy-Karte */
const KO_CSS = `ha-card{padding:14px 16px;font-family:var(--paper-font-body1_-_font-family,Roboto,sans-serif)}
.k{display:flex;align-items:center;gap:12px}.amp{width:18px;height:18px;border-radius:50%;flex:none;box-shadow:0 0 0 4px rgba(127,127,127,.12)}
.amp.ok{background:#43a047}.amp.warn{background:#f9a825}.amp.alarm{background:#e53935;animation:bl 1s infinite}.amp.idle{background:#9e9e9e}
@keyframes bl{50%{opacity:.35}}
.st{font-weight:700;font-size:15px;line-height:1.25}.st small{display:block;font-weight:400;color:var(--secondary-text-color);font-size:12.5px;margin-top:2px}
.w{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin:12px 0}.w div{background:var(--secondary-background-color,rgba(127,127,127,.08));border-radius:12px;padding:8px 6px;text-align:center}
.w span{display:block;font-size:11px;color:var(--secondary-text-color)}.w b{font-size:18px}
.hint{font-size:13px;margin:0 0 10px;padding:7px 10px;border-radius:10px;background:rgba(240,138,36,.12)}
.b{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.b button{min-height:64px;border-radius:16px;border:1px solid var(--divider-color,#ccc);background:var(--card-background-color,#fff);color:var(--primary-text-color);font:inherit;font-size:15px;font-weight:600;cursor:pointer;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px}
.b button i{font-style:normal;font-size:22px}.b button small{font-weight:400;font-size:11.5px;color:var(--secondary-text-color)}
.b button.an{background:#1e88e5;border-color:#1e88e5;color:#fff}.b button.an small{color:#e3f2fd}
.b button:disabled{opacity:.5}`;

class EzKompaktCard extends HTMLElement {
  static getStubConfig() {
    return {};
  }
  setConfig(config) {
    this._config = { ...(config || {}) };
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
  }
  getCardSize() {
    return 5;
  }
  set hass(h) {
    this._hass = h;
    if (!this._ents && !this._loading) this._load();
    this._zeigen();
  }
  async _load() {
    this._loading = true;
    try {
      this._ents = ((await this._hass.callWS({ type: "s21_heizung/config" })) || {}).entities || {};
    } catch (e) {
      this._ents = {};
    }
    this._zeigen();
  }
  _n(role) {
    const id = (this._ents || {})[role];
    const st = id && this._hass.states[id];
    const v = st ? Number(st.state) : NaN;
    return Number.isFinite(v) ? v : NaN;
  }
  async _ws(type, data) {
    try {
      await this._hass.callWS({ type, ...data });
    } catch (e) {
      alert(e.message || String(e));
    }
  }
  _zeigen() {
    if (!this._hass) return;
    const de = !String((this._hass.locale && this._hass.locale.language) || this._hass.language || "de").startsWith("en");
    const st = this._hass.states["sensor.s21_heizung_status"];
    if (!st) {
      this.shadowRoot.innerHTML = `<ha-card><div style="padding:8px">Hauszentrale ${de ? "ist nicht eingerichtet" : "is not set up"}</div></ha-card>`;
      return;
    }
    const a = st.attributes || {};
    const f = (v, d = 0) => (Number.isFinite(v) ? v.toLocaleString(de ? "de-DE" : "en-GB", { minimumFractionDigits: d, maximumFractionDigits: d }) : "–");
    const esc = (x) => String(x || "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
    const status = String(st.state || "");
    const wm = ((a.waechter || {}).meldungen || []);
    const auto = a.steuerung === "Automatik";
    const on = (a.miner || []).some((m) => m.an) || Number(a.miner_leistung) > 200;
    const amp = a.notaus || status.includes("NOTAUS") ? "alarm" : wm.length || a.ventil_warnung ? "warn" : on ? "ok" : "idle";
    const pv = (() => { const s = this._hass.states["sensor.s21_heizung_pv_ueberschuss"]; const v = s ? Number(s.state) : NaN; return v; })();
    const r = a.raeume || {};
    const abw = !!r.abwesend;
    const ka = a.kamin_assist || {};
    const rk = a.rent_kurz || {};
    let hint = "";
    if (wm.length) hint = `⚠️ ${esc(wm[0].titel.replace(/^⚠️\s*/, ""))}`;
    else if (ka.empfehlung === "nachlegen") hint = de ? "🪵 Kamin brennt aus – jetzt nachlegen" : "🪵 Stove burning down – add wood";
    else if (ka.empfehlung === "voll") hint = de ? "🛑 Puffer fast voll – kein Holz mehr" : "🛑 Buffer almost full – no more wood";
    else if (a.muell_info) hint = `🗑️ ${esc(a.muell_info)}`;
    const sonne = Number(rk.pv_anteil) > 0.01 ? ` · ☀️ ${f(Number(rk.pv_anteil) * 100)} %` : "";
    const n = (r.liste || []).length;
    const html = `<style>${KO_CSS}</style><ha-card>
      <div class="k"><span class="amp ${amp}"></span><div class="st">${esc(this._config.title || "Hauszentrale")}<small>${esc(status.slice(0, 90))}${sonne}</small></div></div>
      <div class="w">
        <div><span>${de ? "Puffer oben" : "Buffer top"}</span><b>${f(this._n("puffer_oben"))}°</b></div>
        <div><span>${de ? "Füllung" : "Charge"}</span><b>${f(Number(a.puffer_pct))} %</b></div>
        <div><span>Miner</span><b>${f(Number(a.miner_leistung) / 1000, 1)} kW</b></div>
        <div><span>PV</span><b>${f(pv / 1000, 1)} kW</b></div>
      </div>
      ${hint ? `<div class="hint">${hint}</div>` : ""}
      <div class="b">
        <button data-a="boost" ${n ? "" : "disabled"}><i>🔥</i>${de ? "Boost" : "Boost"}<small>${n ? (de ? `alle Räume, ${f(Number(this._config.boost_min) || 60)} min` : `all rooms, ${f(Number(this._config.boost_min) || 60)} min`) : de ? "keine Räume" : "no rooms"}</small></button>
        <button data-a="abw" class="${abw ? "an" : ""}"><i>🧳</i>${abw ? (de ? "Abwesend" : "Away") : de ? "Zuhause" : "Home"}<small>${abw ? (de ? "tippen = zurück" : "tap = back") : de ? "tippen = weg" : "tap = away"}</small></button>
        <button data-a="miner"><i>${on ? "⏹" : "▶"}</i>${on ? (de ? "Miner stoppen" : "Stop miner") : de ? "Miner starten" : "Start miner"}<small>${on ? `${f(Number(a.miner_leistung))} W` : de ? "aus" : "off"}</small></button>
        <button data-a="auto" class="${auto ? "an" : ""}"><i>${auto ? "🤖" : "🖐️"}</i>${auto ? (de ? "Automatik" : "Automatic") : de ? "Hand" : "Manual"}<small>${de ? "tippen = umschalten" : "tap = switch"}</small></button>
      </div></ha-card>`;
    this._z = { on, auto, abw, de };
    if (html === this._html) return;
    this._html = html;
    this.shadowRoot.innerHTML = html;
    this.shadowRoot.querySelectorAll("button[data-a]").forEach((b) => b.addEventListener("click", () => this._klick(b.dataset.a, this._z)));
  }
  async _klick(was, z) {
    const h = this._hass;
    if (was === "boost") return this._ws("s21_heizung/raeume", { aktion: "boost_alle", minuten: Number(this._config.boost_min) || 60 });
    if (was === "abw") return this._ws("s21_heizung/raeume", { aktion: "abwesend", an: !z.abw });
    if (was === "miner") {
      if (z.on) {
        if (confirm(z.de ? "Miner stoppen? Die Pumpen laufen danach noch nach." : "Stop the miner?")) h.callService("s21_heizung", "stop", {});
      } else {
        try { await h.callService("s21_heizung", "start", {}); } catch (e) { alert(e.message || e); }
      }
      return;
    }
    if (was === "auto") {
      const id = (this._ents || {}).steuerung;
      if (!id) return;
      const neu = z.auto ? "Hand" : "Automatik";
      if (neu === "Automatik" && !confirm(z.de ? "Auf Automatik umstellen?" : "Switch to automatic?")) return;
      h.callService("select", "select_option", { entity_id: id, option: neu });
    }
  }
}

if (!customElements.get("energiezentrale-muell-card")) {
  customElements.define("energiezentrale-muell-card", EzMuellCard);
  customElements.define("energiezentrale-wetter-card", EzWetterCard);
  if (!customElements.get("energiezentrale-kompakt-card")) customElements.define("energiezentrale-kompakt-card", EzKompaktCard);
  if (!customElements.get("energiezentrale-raeume-card")) customElements.define("energiezentrale-raeume-card", EzRaeumeCard);
  window.customCards = window.customCards || [];
  window.customCards.push({ type: "energiezentrale-muell-card", name: "Hauszentrale – Müllabfuhr", description: "Nächste Abholtermine mit Farben (Waste Collection Schedule oder iCal)", preview: true });
  window.customCards.push({ type: "energiezentrale-raeume-card", name: "Hauszentrale – Räume (Thermostate)", description: "Alle Räume als Kacheln: Ist/Soll, Fenster, Feuchte, Zeitplan/Manuell/Aus, Boost, Abwesend", preview: true });
  window.customCards.push({ type: "energiezentrale-kompakt-card", name: "Hauszentrale – Kompakt (Handy)", description: "Ampel, wichtigste Werte und große Knöpfe: Boost, Abwesend, Miner, Automatik", preview: true });
  window.customCards.push({ type: "energiezentrale-wetter-card", name: "Hauszentrale – Wetter", description: "Wetter jetzt, Warnungen und die nächsten Tage", preview: true });
}

// Energiefluss-Karte und „Heizung live“ (eigene Dateien, gleicher Ordner)
try {
  import(new URL(`./s21-heizung-fluss.js?v=${CARD_VERSION}`, import.meta.url).href).catch(() => {});
  import(new URL(`./s21-heizung-heizkarte.js?v=${CARD_VERSION}`, import.meta.url).href).catch(() => {});
} catch (e) {}

/* ---------- 7.2: Energie auf einen Blick (Dashboard-Karte, auch in der eigenen App) ---------- */
const EN_CSS = `ha-card{padding:14px 14px 12px}
.kopf{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:10px}.kopf b{font-size:16px}.kopf small{color:var(--secondary-text-color);font-size:12px}
.fl{display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px;align-items:center}
.k{border-radius:14px;padding:8px 10px;background:var(--secondary-background-color,rgba(127,127,127,.08));text-align:center;position:relative}
.k .i{font-size:20px;line-height:1}.k .v{font-size:17px;font-weight:700;margin-top:2px}.k .s{font-size:11.5px;color:var(--secondary-text-color)}
.k.an{box-shadow:inset 0 0 0 2px var(--c,#14b8a6)}
.haus{grid-row:span 2;align-self:stretch;display:flex;flex-direction:column;justify-content:center}
.bar{height:8px;border-radius:4px;background:rgba(127,127,127,.18);overflow:hidden;margin-top:4px}.bar i{display:block;height:100%;border-radius:4px;background:var(--c,#2e9d57)}
.unten{display:grid;grid-template-columns:repeat(auto-fit,minmax(90px,1fr));gap:8px;margin-top:10px}
.unten div{border-radius:12px;padding:6px 8px;background:var(--secondary-background-color,rgba(127,127,127,.08))}.unten span{display:block;font-size:11.5px;color:var(--secondary-text-color)}.unten b{font-size:16px}
.ampel{margin-top:10px;border-radius:12px;padding:8px 10px;font-size:13.5px;font-weight:600}
.ampel.gruen{background:rgba(46,157,87,.15)}.ampel.gelb{background:rgba(240,160,32,.16)}.ampel.rot{background:rgba(208,69,60,.13)}`;

export function energieAmpel(fl) {
  const netz = Number(fl.netz) || 0, akku = Number(fl.akku) || 0;
  if (-netz > 400 || akku > 400) return ["gruen", "☀️ Jetzt Sonnenstrom übrig – gute Zeit für Waschmaschine & Co."];
  if (netz <= 100) return ["gelb", "🔋 Das Haus läuft gerade mit Sonne und Speicher."];
  return ["rot", "🔌 Gerade Strom aus dem Netz – große Geräte lieber später."];
}

class EzEnergieCard extends HTMLElement {
  static getStubConfig() {
    return {};
  }
  setConfig(config) {
    this._config = { ...(config || {}) };
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
  }
  getCardSize() {
    return 5;
  }
  set hass(h) {
    this._hass = h;
    if (Date.now() - (this._spAt || 0) > 300000) {
      this._spAt = Date.now();
      h.callWS({ type: "s21_heizung/ersparnis" }).then((r) => { this._sp = r; this._zeigen(); }).catch(() => {});
    }
    this._zeigen();
  }
  _zeigen() {
    const h = this._hass;
    if (!h) return;
    const st = h.states["sensor.s21_heizung_status"];
    if (!st) {
      this.shadowRoot.innerHTML = `<ha-card><div style="padding:8px">Hauszentrale ist nicht eingerichtet</div></ha-card>`;
      return;
    }
    const a = st.attributes || {};
    const fl = a.fluss || {};
    const hat = fl.hat || {};
    const kw = (w) => (Number.isFinite(Number(w)) && w !== null ? (Math.abs(w) >= 1000 ? (w / 1000).toLocaleString("de-DE", { maximumFractionDigits: 1 }) + " kW" : Math.round(w) + " W") : "–");
    const netz = Number(fl.netz) || 0, akku = Number(fl.akku) || 0;
    const k = (ic, name, wert, sub, an, farbe) => `<div class="k ${an ? "an" : ""}" style="--c:${farbe}"><div class="i">${ic}</div><div class="v">${wert}</div><div class="s">${sub}</div></div>`;
    const soc = Number(fl.akku_soc);
    const [amp, ampText] = energieAmpel(fl);
    const heute = ((this._sp || {}).heute || {}).gesamt;
    const eur = (v) => (Number.isFinite(Number(v)) ? Number(v).toLocaleString("de-DE", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + " €" : "–");
    const rechts = [];
    if (hat.akku) rechts.push(k("🔋", "Speicher", Number.isFinite(soc) ? Math.round(soc) + " %" : "–", akku > 30 ? "lädt " + kw(akku) : akku < -30 ? "gibt " + kw(-akku) : "ruht", Math.abs(akku) > 30, "#2e9d57") + (Number.isFinite(soc) ? "" : ""));
    if (hat.wp) rechts.push(k("♨️", "WP", kw(fl.wp), "Wärmepumpe", Number(fl.wp) > 50, "#1f88e5"));
    if (hat.auto) rechts.push(k("🚗", "Auto", kw(fl.auto), Number(fl.v2h) > 30 ? "gibt " + kw(fl.v2h) + " ans Haus" : "E-Auto", Number(fl.auto) > 50 || Number(fl.v2h) > 30, "#9b59b6"));
    rechts.push(k("⛏️", "Miner", kw(fl.miner), "Miner", Number(fl.miner) > 50, "#f08a24"));
    this.shadowRoot.innerHTML = `<style>${EN_CSS}</style><ha-card>
      <div class="kopf"><b>${(this._config.title || "Energie").replace(/[<>&]/g, "")}</b><small>${new Date().toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" })}</small></div>
      <div class="fl">
        ${k("☀️", "PV", kw(fl.pv), "Sonne", Number(fl.pv) > 50, "#f5b400")}
        <div class="k haus an" style="--c:#5b7cfa"><div class="i">🏠</div><div class="v">${kw(fl.haus)}</div><div class="s">Haus</div></div>
        ${rechts[0] || ""}
        ${k("🔌", "Netz", kw(Math.abs(netz)), netz > 30 ? "Bezug" : netz < -30 ? "Einspeisung" : "ausgeglichen", Math.abs(netz) > 30, netz > 30 ? "#8a8f98" : "#b8bcc3")}
        ${rechts[1] || ""}
      </div>
      ${rechts.length > 2 ? `<div class="fl" style="margin-top:8px">${rechts.slice(2).join("")}</div>` : ""}
      <div class="unten">
        ${hat.akku && Number.isFinite(soc) ? `<div><span>Speicher</span><b>${Math.round(soc)} %</b><div class="bar" style="--c:#2e9d57"><i style="width:${Math.max(0, Math.min(100, soc))}%"></i></div></div>` : ""}
        ${hat.puffer ? `<div><span>Puffer</span><b>${Number.isFinite(Number(fl.puffer_oben)) && fl.puffer_oben !== null ? Number(fl.puffer_oben).toLocaleString("de-DE", { maximumFractionDigits: 0 }) + " °C" : "–"}</b><div class="bar" style="--c:#d0453c"><i style="width:${Math.max(0, Math.min(100, Number(fl.puffer_pct) || 0))}%"></i></div></div>` : ""}
        <div><span>heute gespart</span><b>${eur(heute)}</b></div>
      </div>
      <div class="ampel ${amp}">${ampText}</div>
    </ha-card>`;
  }
}
if (!customElements.get("energiezentrale-energie-card")) {
  customElements.define("energiezentrale-energie-card", EzEnergieCard);
  window.customCards = window.customCards || [];
  window.customCards.push({ type: "energiezentrale-energie-card", name: "Hauszentrale – Energie auf einen Blick", description: "PV, Haus, Netz, Speicher, Wärmepumpe, Auto, Miner, Puffer und „heute gespart“ mit Ampel", preview: true });
}
