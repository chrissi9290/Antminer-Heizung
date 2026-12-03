/* Energiezentrale – Energiefluss live (Panel und Dashboard-Karte „custom:energiezentrale-fluss-card“) */

export const FLUSS_CSS = `
.ef { width: 100%; height: auto; display: block; }
.ef .ln { fill: none; stroke: rgba(127,127,127,.18); stroke-width: 3; }
.ef .fl { fill: none; stroke-width: 3.5; stroke-linecap: round; stroke-dasharray: 2 12; animation: ef-lauf linear infinite; }
.ef .fl.aus { display: none; }
.ef .fl.rueck { animation-direction: reverse; }
.ef .fl.waerme { stroke-dasharray: 6 8; stroke-width: 3; }
@keyframes ef-lauf { to { stroke-dashoffset: -28; } }
.ef .kn circle { fill: var(--card-background-color, #fff); stroke-width: 2.5; }
.ef .kn text { font-size: 12px; text-anchor: middle; fill: var(--primary-text-color, #222); font-family: inherit; }
.ef .kn .ico { font-size: 22px; }
.ef .kn .w { font-weight: 700; font-size: 13px; }
.ef .kn .s { font-size: 10.5px; fill: var(--secondary-text-color, #777); }
.ef .kn.leer { opacity: .35; }
.ef .hub { fill: var(--primary-color, #f08a24); opacity: .9; }
@media (prefers-reduced-motion: reduce) { .ef .fl { animation: none; stroke-dasharray: none; } }
`;

const FARBE = { pv: "#f5b400", netz: "#8a8f98", akku: "#2e9d57", haus: "#5b7cfa", miner: "#f08a24", wp: "#1f88e5", auto: "#9b59b6", km: "#e05fa0", puffer: "#d0453c" };

function kw(w) {
  if (w == null || !Number.isFinite(w)) return "–";
  const a = Math.abs(w);
  return a >= 1000 ? `${(a / 1000).toFixed(a >= 10000 ? 0 : 1).replace(".", ",")} kW` : `${Math.round(a)} W`;
}

function dauer(w) {
  const a = Math.abs(w || 0);
  if (a < 20) return 0;
  return Math.max(0.35, Math.min(4, 2200 / a)); // mehr Leistung = schneller
}

/** SVG-Text für den Energiefluss. d = Status-Attribut „fluss“. */
export function flussSvg(d, opt = {}) {
  d = d || {};
  const hat = d.hat || {};
  const kompakt = !!opt.kompakt;
  const W = 640, H = kompakt ? 340 : 395;
  const hub = [320, 175];
  const K = {
    pv: { p: [320, 46], ico: "☀️", n: "PV", w: d.pv, da: hat.pv || d.pv != null },
    netz: { p: [78, 175], ico: "🔌", n: d.netz > 0 ? "Bezug" : "Einspeisung", w: d.netz, da: d.netz != null },
    akku: { p: [130, 300], ico: "🔋", n: d.akku_soc != null ? `Akku ${Math.round(d.akku_soc)} %` : "Akku", w: d.akku, da: hat.akku },
    haus: { p: [562, 175], ico: "🏠", n: "Haus", w: d.haus, da: d.haus != null },
    miner: { p: [420, 300], ico: "⛏️", n: "Miner", w: d.miner, da: true },
    wp: { p: [240, 300], ico: "♨️", n: "Wärmepumpe", w: d.wp, da: hat.wp },
    auto: { p: [520, 62], ico: "🚗", n: "E-Auto", w: d.auto, da: hat.auto },
    km: { p: [120, 62], ico: "🎰", n: "kleine Miner", w: d.km, da: hat.km },
  };
  const puffer = { p: [330, kompakt ? 300 : 335], da: hat.puffer && (hat.wp || d.miner_th != null) };
  let linien = "";
  let knoten = "";
  const linie = (id, a, b, w, rueck, farbe, waerme = false) => {
    const pfad = `M${a[0]},${a[1]} L${b[0]},${b[1]}`;
    const t = dauer(w);
    linien += `<path class="ln" d="${pfad}"/><path class="fl ${waerme ? "waerme" : ""} ${t ? "" : "aus"} ${rueck ? "rueck" : ""}" d="${pfad}" stroke="${farbe}" style="animation-duration:${t || 1}s"><title>${id}: ${kw(w)}</title></path>`;
  };
  Object.entries(K).forEach(([id, k]) => {
    if (!k.da) return;
    // Richtung: PV → Mitte; Netz: Bezug → Mitte, Einspeisung → raus; Akku: Laden raus, Entladen rein; Verbraucher: raus
    let zurMitte = id === "pv" || (id === "netz" && (k.w || 0) > 0) || (id === "akku" && (k.w || 0) < 0);
    linie(id, zurMitte ? k.p : hub, zurMitte ? hub : k.p, k.w, false, FARBE[id]);
    const leer = !Number.isFinite(k.w) || Math.abs(k.w) < 20;
    knoten += `<g class="kn ${leer ? "leer" : ""}" transform="translate(${k.p[0]},${k.p[1]})"><circle r="30" stroke="${FARBE[id]}"/><text class="ico" y="2">${k.ico}</text><text class="w" y="48">${kw(k.w)}</text><text class="s" y="62">${k.n}</text></g>`;
  });
  if (puffer.da && !kompakt) {
    const pp = puffer.p;
    if (hat.wp) linie("Wärme WP", K.wp.p, pp, d.wp_th, false, FARBE.puffer, true);
    if (d.miner_th) linie("Wärme Miner", K.miner.p, pp, d.miner_th, false, FARBE.puffer, true);
    const pct = Number.isFinite(d.puffer_pct) ? Math.max(0, Math.min(100, d.puffer_pct)) : null;
    knoten += `<g class="kn" transform="translate(${pp[0]},${pp[1]})"><rect x="-26" y="-20" width="52" height="40" rx="10" fill="var(--card-background-color,#fff)" stroke="${FARBE.puffer}" stroke-width="2.5"/>${pct != null ? `<rect x="-24" y="${18 - (36 * pct) / 100}" width="48" height="${(36 * pct) / 100}" rx="7" fill="${FARBE.puffer}" opacity=".25"/>` : ""}<text class="w" y="5">${pct != null ? `${Math.round(pct)} %` : "–"}</text><text class="s" y="34">Puffer${Number.isFinite(d.puffer_oben) ? ` · ${String(Math.round(d.puffer_oben * 10) / 10).replace(".", ",")} °C` : ""}</text></g>`;
  }
  return `<svg class="ef" viewBox="0 0 ${W} ${H}" role="img" aria-label="Energiefluss">${linien}<circle class="hub" cx="${hub[0]}" cy="${hub[1]}" r="9"/>${knoten}</svg>`;
}

/* ---------- Dashboard-Karte ---------- */
class EzFlussCard extends HTMLElement {
  setConfig(config) {
    this._config = config || {};
  }
  set hass(h) {
    this._hass = h;
    const st = h.states[(this._config && this._config.entity) || "sensor.s21_heizung_status"];
    const d = (st && st.attributes && st.attributes.fluss) || {};
    const key = JSON.stringify(d);
    if (key === this._last) return;
    this._last = key;
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
    this.shadowRoot.innerHTML = `<style>${FLUSS_CSS} ha-card{padding:8px 10px 4px}.t{font-weight:600;font-size:15px;margin:6px 8px 0}</style><ha-card>${this._config.title === false ? "" : `<div class="t">${this._config.title || "⚡ Energiefluss"}</div>`}${flussSvg(d, { kompakt: !!this._config.kompakt })}</ha-card>`;
  }
  getCardSize() {
    return 5;
  }
  static getStubConfig() {
    return { title: "⚡ Energiefluss" };
  }
}

if (!customElements.get("energiezentrale-fluss-card")) {
  customElements.define("energiezentrale-fluss-card", EzFlussCard);
  window.customCards = window.customCards || [];
  window.customCards.push({ type: "energiezentrale-fluss-card", name: "Energiezentrale – Energiefluss", description: "PV, Netz, Akku, Haus, Miner, Wärmepumpe, E-Auto und Puffer live animiert", preview: true });
}
