/* Dashboard-Karte „Heizung live“ (type: custom:energiezentrale-heizung-card) – gleiche Ansicht wie in der Übersicht. */
import { installDesign, DESIGN_CSS, HZW_HTML } from "./s21-heizung-design.js?v=7.2.1";

const fmt = (v, d = 0) => (Number.isFinite(Number(v)) ? Number(v).toLocaleString("de-DE", { minimumFractionDigits: d, maximumFractionDigits: d }) : "–");
const escapeHtml = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

class EzHeizungCard extends HTMLElement {
  static getStubConfig() {
    return {};
  }

  setConfig(config) {
    this._config = { ...(config || {}) };
    if (!this.shadowRoot) {
      this.attachShadow({ mode: "open" });
      this.shadowRoot.innerHTML = `<style>
        :host { display: block; --hz-akzent: #14b8a6; --hz-akzent2: #6366f1; }
        ha-card { padding: 14px 16px; overflow: hidden; }
        .card { padding: 0; border: none; box-shadow: none; background: transparent; }
        .card-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
        h3 { margin: 0; font-size: 16px; font-weight: 700; }
        .badge { font-size: 12px; padding: 3px 10px; border-radius: 999px; background: rgba(127,127,127,.15); }
        .badge.ok { background: color-mix(in srgb, var(--hz-akzent) 16%, transparent); color: var(--hz-akzent); }
        .hzw { grid-template-columns: 1fr 1.4fr !important; }
        .hzw > .hzw-spalte:nth-child(3) { grid-column: 1/-1; display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); }
        .hzw > .hzw-spalte:nth-child(3) > small { grid-column: 1/-1; }
        @media (max-width: 500px) { .hzw { grid-template-columns: 1fr !important; } }
        ${DESIGN_CSS}
      </style><ha-card>${HZW_HTML}</ha-card>`;
    }
  }

  set hass(h) {
    this._hass = h;
    if (!this._geladen) {
      this._geladen = true;
      h.callWS({ type: "s21_heizung/config" }).then((r) => {
        this._cfg = (r && r.entities) || {};
        this._settings = (r && r.settings) || {};
        const a = { teal: ["#14b8a6", "#6366f1"], blau: ["#3b82f6", "#06b6d4"], violett: ["#8b5cf6", "#ec4899"], gruen: ["#22c55e", "#14b8a6"], orange: ["#f97316", "#ef4444"], rose: ["#f43f5e", "#a855f7"] }[this._settings.akzent] || ["#14b8a6", "#6366f1"];
        this.style.setProperty("--hz-akzent", a[0]);
        this.style.setProperty("--hz-akzent2", a[1]);
        this._zeichnen();
      }).catch(() => {
        this.shadowRoot.querySelector('[data-k="hzw"]').innerHTML = `<p style="opacity:.7">Hauszentrale nicht gefunden.</p>`;
      });
    }
    if (this._cfg && (!this._t || Date.now() - this._t > 3000)) this._zeichnen();
  }

  _zeichnen() {
    this._t = Date.now();
    try {
      this._hzwRender();
    } catch (e) {
      console.warn("Hauszentrale Heizung-Karte", e);
    }
  }

  /* kleine Helfer wie in der Seite */
  $(k) {
    return this.shadowRoot.querySelector(`[data-k="${k}"]`);
  }
  id(r) {
    return (this._cfg || {})[r] || "";
  }
  st(r) {
    const id = this.id(r);
    return id && this._hass ? this._hass.states[id] : undefined;
  }
  num(r) {
    const s = this.st(r);
    const v = s ? parseFloat(s.state) : NaN;
    if (!Number.isFinite(v)) return NaN;
    const u = String((s.attributes || {}).unit_of_measurement || "").toLowerCase();
    return u === "kw" ? v * 1000 : v;
  }
  on(r) {
    const s = this.st(r);
    return !!s && s.state === "on";
  }
  avail(r) {
    const s = this.st(r);
    return !!s && !["unavailable", "unknown"].includes(s.state);
  }
  _pMin() {
    const s = this._settings || {};
    const o = Number(s.puffer_min_nutz), u = Number(s.puffer_min_unten);
    return { o: Number.isFinite(o) ? o : 35, u: Number.isFinite(u) ? u : 25 };
  }
  _pFill(o, u, aus) {
    if (!Number.isFinite(o) || !Number.isFinite(u)) return NaN;
    const m = this._pMin();
    const teil = (t, min) => Math.max(0, Math.min(1, (t - min) / Math.max(1, aus - min)));
    return ((teil(o, m.o) + teil(u, m.u)) / 2) * 100;
  }
  _hzwTxt(k) {
    if (k === "s-leistung") {
      const w = this.num("leistung");
      return Number.isFinite(w) ? `${fmt(w)} W` : "";
    }
    if (k === "s-mlbl") return "Miner";
    if (k === "bedarf") return "";
    return "";
  }
}

installDesign(EzHeizungCard, { fmt, escapeHtml });

if (!customElements.get("energiezentrale-heizung-card")) {
  customElements.define("energiezentrale-heizung-card", EzHeizungCard);
  window.customCards = window.customCards || [];
  window.customCards.push({ type: "energiezentrale-heizung-card", name: "Hauszentrale – Heizung live", description: "Alle Heizungen, Puffer und Warmwasser auf einen Blick (wie in der Übersicht)", preview: true });
}
