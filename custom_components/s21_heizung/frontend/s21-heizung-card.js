/* Energiezentrale – Dashboard-Karte (type: custom:antminer-heizung-card) */
const CARD_VERSION = "3.0.1";

const T = {
  de: { mint: "mint mit PV", title: "Energiezentrale", oben: "oben", unten: "unten", miner: "Miner", pv: "PV-Überschuss", hash: "Hashrate", ertrag: "Ertrag", auto: "Automatik", hand: "Hand", plan: "Fahrplan 24 h", open: "Öffnen", kein: "Kein Fahrplan", strat: { regelung: "Regelung", pv: "PV", boerse: "Strombörse", waerme: "Wärmebedarf", manuell: "Manuell" }, phase: { aus: "aus", vorlauf: "startet", laeuft: "heizt", nachlauf: "Nachlauf", notaus: "NOTAUS" } },
  en: { mint: "mining on PV", title: "Energiezentrale", oben: "top", unten: "bottom", miner: "Miner", pv: "PV surplus", hash: "Hashrate", ertrag: "Revenue", auto: "Automatic", hand: "Manual", plan: "Schedule 24 h", open: "Open", kein: "No schedule", strat: { regelung: "Control", pv: "PV", boerse: "Spot price", waerme: "Heat demand", manuell: "Manual" }, phase: { aus: "off", vorlauf: "starting", laeuft: "heating", nachlauf: "run-on", notaus: "EMERGENCY STOP" } },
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
      this._err = "Energiezentrale ist nicht eingerichtet";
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
  window.customCards.push({ type: "antminer-heizung-card", name: "Energiezentrale", description: "Puffer, Miner, Status und Fahrplan auf einen Blick", preview: true });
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

if (!customElements.get("energiezentrale-muell-card")) {
  customElements.define("energiezentrale-muell-card", EzMuellCard);
  customElements.define("energiezentrale-wetter-card", EzWetterCard);
  window.customCards = window.customCards || [];
  window.customCards.push({ type: "energiezentrale-muell-card", name: "Energiezentrale – Müllabfuhr", description: "Nächste Abholtermine mit Farben (Waste Collection Schedule oder iCal)", preview: true });
  window.customCards.push({ type: "energiezentrale-wetter-card", name: "Energiezentrale – Wetter", description: "Wetter jetzt, Warnungen und die nächsten Tage", preview: true });
}
