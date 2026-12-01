/* Antminer Heizung – Dashboard-Karte (type: custom:antminer-heizung-card) */
const CARD_VERSION = "2.11.0";

const T = {
  de: { mint: "mint mit PV", title: "Antminer Heizung", oben: "oben", unten: "unten", miner: "Miner", pv: "PV-Überschuss", hash: "Hashrate", ertrag: "Ertrag", auto: "Automatik", hand: "Hand", plan: "Fahrplan 24 h", open: "Öffnen", kein: "Kein Fahrplan", strat: { regelung: "Regelung", pv: "PV", boerse: "Strombörse", waerme: "Wärmebedarf", manuell: "Manuell" }, phase: { aus: "aus", vorlauf: "startet", laeuft: "heizt", nachlauf: "Nachlauf", notaus: "NOTAUS" } },
  en: { mint: "mining on PV", title: "Antminer Heating", oben: "top", unten: "bottom", miner: "Miner", pv: "PV surplus", hash: "Hashrate", ertrag: "Revenue", auto: "Automatic", hand: "Manual", plan: "Schedule 24 h", open: "Open", kein: "No schedule", strat: { regelung: "Control", pv: "PV", boerse: "Spot price", waerme: "Heat demand", manuell: "Manual" }, phase: { aus: "off", vorlauf: "starting", laeuft: "heating", nachlauf: "run-on", notaus: "EMERGENCY STOP" } },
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
      this._err = "Antminer Heizung ist nicht eingerichtet";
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
  window.customCards.push({ type: "antminer-heizung-card", name: "Antminer Heizung", description: "Puffer, Miner, Status und Fahrplan auf einen Blick", preview: true });
  console.info(`%c ANTMINER-HEIZUNG-CARD %c ${CARD_VERSION} `, "background:#F08A24;color:#fff;font-weight:700", "");
}
