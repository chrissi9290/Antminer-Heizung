/* Hauszentrale: Zuhause (Räume, Licht & Geräte, Szenen, Anwesenheit) und Überwachung (Kameras, Scharf, Ereignisse) */
import { KAL_HTML } from "./s21-heizung-mehr.js?v=7.4.0";

export const ZENTRALE_NAV = `<button data-view="haus">🛋️ Zuhause</button><button data-view="sicherheit">📹 Überwachung</button>`;

export const ZENTRALE_HTML = `
  <!-- ===================== ZUHAUSE ===================== -->
  <div class="view" data-view="haus">
    <section class="card hz-anw" data-k="hz-anw"><p class="dim">Lädt …</p></section>
    <div class="hz-szenen" data-k="hz-szenen"></div>
    <div class="hz-raeume" data-k="hz-raeume"></div>
    <section class="card" data-k="hz-familie-card" hidden><div class="card-head"><h3>👨‍👩‍👧 Familie – die letzten 7 Tage</h3></div><div data-k="hz-familie"></div></section>
    <section class="card"><div class="card-head"><h3>🏗️ Räume & Personen einrichten</h3><span class="dim small" data-k="hz-ed-quelle"></span></div><div data-k="hz-editor"></div></section>
    ${KAL_HTML}
    <div class="hz-zwei">
      <section class="card"><div class="card-head"><h3>📜 Was im Haus passiert ist</h3></div><div data-k="hz-ereignisse"></div></section>
      <section class="card"><div class="card-head"><h3>⚙️ Anwesenheit & Automatik</h3></div><div data-k="hz-einst"></div></section>
    </div>
  </div>

  <!-- ===================== ÜBERWACHUNG ===================== -->
  <div class="view" data-view="sicherheit">
    <div data-k="uw-alarm"></div>
    <section class="card uw-kopf" data-k="uw-kopf"><p class="dim">Lädt …</p></section>
    <div class="uw-grid" data-k="uw-kams"></div>
    <div class="hz-zwei">
      <section class="card"><div class="card-head"><h3>📜 Ereignisse</h3><div class="r-kopf"><button class="ghost small sel" data-uwf="alle">Alle</button><button class="ghost small" data-uwf="alarm">Nur Alarme</button><button class="ghost small" data-uwf="klingel">🔔 Klingel</button><button class="ghost small" data-k="uw-loeschen">Löschen</button></div></div><div data-k="uw-ereignisse"></div></section>
      <section class="card"><div class="card-head"><h3>🎯 Auslöser</h3><button class="ghost small" data-k="uw-test">📸 Test</button></div><div data-k="uw-ausloeser"></div></section>
    </div>
    <section class="card"><div class="card-head"><h3>🧯 Notfall & Melder</h3><button class="ghost small" data-k="nf-test">Test-Mitteilung</button></div><div data-k="nf-body"></div></section>
    <section class="card"><div class="card-head"><h3>⚙️ Einstellungen der Überwachung</h3></div><div data-k="uw-einst"></div></section>
  </div>
  <div class="modal" data-k="kl-modal" hidden><div class="modal-box kl-box"><div class="card-head"><h3>🔔 Es klingelt</h3><button class="ghost small" data-k="kl-zu">✕</button></div><img data-k="kl-bild" alt=""><div class="ed-actions static"><button class="primary" data-k="kl-live">Live-Bild öffnen</button><span class="dim small" data-k="kl-zeit"></span></div></div></div>
`;

export const ZENTRALE_CSS = `
.hz-anw { display: grid; grid-template-columns: auto 1fr auto; gap: 18px; align-items: center; }
@media (max-width: 860px) { .hz-anw { grid-template-columns: 1fr; } }
.hz-status { display: flex; align-items: center; gap: 14px; }
.hz-status .ic { font-size: 44px; line-height: 1; }
.hz-status b { font-size: 22px; display: block; }
.hz-pers { display: flex; flex-wrap: wrap; gap: 10px; }
.hz-p { display: flex; align-items: center; gap: 8px; background: rgba(127,127,127,.08); border-radius: 999px; padding: 4px 12px 4px 4px; font-size: 14px; }
.hz-p .av { width: 32px; height: 32px; border-radius: 50%; background: #9aa0a6 center/cover; display: grid; place-items: center; color: #fff; font-weight: 700; }
.hz-p.da .av { box-shadow: 0 0 0 3px #2e9d57; }
.hz-p small { display: block; color: var(--secondary-text-color); font-size: 11.5px; }
.hz-modi { display: flex; flex-wrap: wrap; gap: 6px; justify-content: flex-end; }
.hz-modi button.sel { background: var(--primary-color, #f08a24); color: #fff; border-color: transparent; }
.hz-chips { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 6px; }
.hz-chip { font-size: 12px; padding: 2px 9px; border-radius: 999px; background: rgba(127,127,127,.12); }
.hz-chip.gruen { background: rgba(46,157,87,.14); color: #2e9d57; } .hz-chip.rot { background: rgba(194,85,77,.14); color: #c2554d; } .hz-chip.blau { background: rgba(31,136,229,.12); color: #1f88e5; }
.hz-szenen { display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 16px; }
.hz-szenen button { border-radius: 14px; padding: 10px 14px; font-size: 14px; display: flex; align-items: center; gap: 8px; }
.hz-szenen .x { opacity: .45; font-size: 12px; margin-left: 4px; }
.hz-raeume { display: grid; grid-template-columns: repeat(auto-fill, minmax(290px, 1fr)); gap: 16px; margin-bottom: 16px; }
.hz-raum { display: flex; flex-direction: column; gap: 10px; margin: 0 !important; }
.hz-raum .card-head h3 { display: flex; align-items: center; gap: 8px; }
.hz-raum .an-zahl { font-size: 12px; color: var(--secondary-text-color); font-weight: 600; }
.hz-werte { display: flex; flex-wrap: wrap; gap: 6px 12px; font-size: 13px; color: var(--secondary-text-color); }
.hz-werte b { color: var(--primary-text-color); }
.hz-geraete { display: grid; grid-template-columns: repeat(auto-fill, minmax(118px, 1fr)); gap: 8px; }
.hz-g { border: 1px solid rgba(127,127,127,.22); border-radius: 14px; padding: 9px 10px; background: var(--card-background-color, #fff); cursor: pointer; text-align: left; display: flex; flex-direction: column; gap: 3px; min-height: 64px; font: inherit; color: inherit; }
.hz-g .gi { font-size: 20px; line-height: 1; }
.hz-g .gn { font-size: 13px; font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.hz-g .gz { font-size: 11.5px; color: var(--secondary-text-color); }
.hz-g.an { background: rgba(245,180,0,.16); border-color: rgba(245,180,0,.55); }
.hz-g.an.switch, .hz-g.an.fan, .hz-g.an.media_player { background: rgba(31,136,229,.10); border-color: rgba(31,136,229,.45); }
.hz-g.weg { opacity: .45; cursor: default; }
.hz-g input[type=range] { width: 100%; margin: 2px 0 0; }
.hz-g .cov { display: flex; gap: 4px; margin-top: 2px; } .hz-g .cov button { padding: 2px 8px; min-width: 0; flex: 1; }
.hz-kam { width: 100%; border-radius: 10px; aspect-ratio: 16/9; object-fit: cover; background: #222; cursor: pointer; display: block; }
.hz-zwei { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 16px; }
@media (max-width: 1000px) { .hz-zwei { grid-template-columns: 1fr; } }
.hz-ev { display: flex; flex-direction: column; gap: 2px; max-height: 420px; overflow: auto; }
.hz-ev > div { display: grid; grid-template-columns: 64px 1fr; gap: 10px; padding: 5px 0; border-bottom: 1px solid rgba(127,127,127,.12); font-size: 13px; align-items: start; }
.hz-ev .zeit { color: var(--secondary-text-color); font-variant-numeric: tabular-nums; }
.hz-form { display: flex; flex-direction: column; gap: 10px; font-size: 14px; }
.hz-form .zeile { display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; }
.hz-form input[type=number] { width: 80px; } .hz-form input[type=time] { width: 110px; }
.hz-form details { border: 1px solid rgba(127,127,127,.2); border-radius: 10px; padding: 6px 10px; }
.hz-form summary { cursor: pointer; font-weight: 600; }
.hz-pick { max-height: 220px; overflow: auto; display: flex; flex-direction: column; gap: 2px; margin-top: 6px; }
.hz-pick label { display: flex; gap: 8px; align-items: center; font-size: 13px; }
.hz-pick input[type=search] { margin-bottom: 4px; flex: 1; }
.hz-pick-kopf { display: flex; gap: 8px; align-items: center; position: sticky; top: 0; background: var(--card-background-color, #fff); z-index: 1; padding-bottom: 2px; }
.hz-pick-kopf label { white-space: nowrap; }
.uw-kopf { display: grid; grid-template-columns: auto 1fr; gap: 18px; align-items: center; }
@media (max-width: 860px) { .uw-kopf { grid-template-columns: 1fr; } }
.uw-schild { display: flex; align-items: center; gap: 14px; }
.uw-schild .ic { font-size: 46px; line-height: 1; }
.uw-schild b { font-size: 22px; display: block; }
.uw-modi { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; }
@media (max-width: 600px) { .uw-modi { grid-template-columns: repeat(2, 1fr); } }
.uw-modi button { padding: 12px 8px; border-radius: 14px; display: flex; flex-direction: column; align-items: center; gap: 2px; font-size: 13px; }
.uw-modi button span { font-size: 22px; }
.uw-modi button.sel { background: var(--primary-color, #f08a24); color: #fff; border-color: transparent; }
.uw-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 14px; margin-bottom: 16px; }
.uw-kam { background: #111; border-radius: 14px; overflow: hidden; position: relative; cursor: pointer; aspect-ratio: 16/9; }
.uw-kam img { width: 100%; height: 100%; object-fit: cover; display: block; }
.uw-kam .nm { position: absolute; left: 0; right: 0; bottom: 0; padding: 18px 10px 7px; color: #fff; font-size: 13px; font-weight: 600; background: linear-gradient(transparent, rgba(0,0,0,.7)); display: flex; justify-content: space-between; }
.uw-kam .live { position: absolute; top: 8px; left: 8px; font-size: 11px; background: rgba(0,0,0,.55); color: #fff; border-radius: 6px; padding: 1px 6px; }
.uw-kam .live.bew { background: #c2554d; }
.uw-kam .leer { color: #bbb; display: grid; place-items: center; height: 100%; font-size: 13px; }
.uw-alarm { background: #c2554d; color: #fff; border-radius: 16px; padding: 14px 18px; margin-bottom: 16px; display: flex; gap: 14px; align-items: center; flex-wrap: wrap; animation: uwblink 1.2s ease-in-out infinite alternate; }
.uw-alarm img { height: 90px; border-radius: 10px; }
.uw-alarm b { font-size: 18px; }
@keyframes uwblink { from { box-shadow: 0 0 0 0 rgba(194,85,77,.6); } to { box-shadow: 0 0 0 10px rgba(194,85,77,0); } }
.uw-ev { display: flex; flex-direction: column; max-height: 520px; overflow: auto; }
.uw-ev > div { display: grid; grid-template-columns: 96px 1fr; gap: 10px; padding: 7px 0; border-bottom: 1px solid rgba(127,127,127,.12); font-size: 13px; align-items: center; }
.uw-ev img, .uw-ev .ohne { width: 96px; height: 54px; object-fit: cover; border-radius: 8px; background: rgba(127,127,127,.15); cursor: zoom-in; }
.uw-ev .ev-alarm b { color: #c2554d; }
.uw-ausl { display: flex; flex-direction: column; gap: 4px; font-size: 13px; }
.uw-ausl > div { display: flex; justify-content: space-between; gap: 8px; padding: 4px 0; border-bottom: 1px solid rgba(127,127,127,.1); align-items: center; }
.hz-ed { display: flex; flex-direction: column; gap: 10px; }
.hz-ed-r { border: 1px solid rgba(127,127,127,.22); border-radius: 12px; padding: 8px 12px; }
.hz-ed-r > summary { cursor: pointer; display: flex; align-items: center; gap: 8px; font-weight: 600; list-style: none; }
.hz-ed-r > summary::-webkit-details-marker { display: none; }
.hz-ed-r > summary .dim { font-weight: 400; }
.hz-ed-r > summary .rechts { margin-left: auto; display: flex; gap: 4px; }
.hz-ed-grid { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 12px; margin-top: 10px; }
@media (max-width: 900px) { .hz-ed-grid { grid-template-columns: 1fr; } }
.hz-ed-grid h4 { margin: 0 0 4px; font-size: 13px; }
.hz-ed input[type=text] { width: 180px; }
.hz-ed .knoepfe { display: flex; flex-wrap: wrap; gap: 8px; }
.hz-tage label { display: inline-flex; gap: 2px; margin-right: 6px; font-size: 12px; }
.fam { display: grid; grid-template-columns: 110px repeat(7, minmax(0, 1fr)); gap: 4px; font-size: 12px; align-items: end; }
.fam .kopf { color: var(--secondary-text-color); text-align: center; }
.fam .nm { font-weight: 600; align-self: center; }
.fam .tg { display: flex; flex-direction: column; align-items: center; gap: 2px; }
.fam .bal { width: 70%; max-width: 34px; background: rgba(46,157,87,.55); border-radius: 4px 4px 0 0; min-height: 2px; }
.fam .zt { color: var(--secondary-text-color); font-size: 10.5px; line-height: 1.2; text-align: center; }
.nf-aktiv { background: #c2554d; color: #fff; border-radius: 12px; padding: 10px 14px; font-weight: 700; margin-bottom: 10px; }
.nf-tab { width: 100%; border-collapse: collapse; font-size: 13px; }
.nf-tab td, .nf-tab th { padding: 5px 6px; border-bottom: 1px solid rgba(127,127,127,.12); text-align: left; }
.nf-tab .prob { color: #c2554d; font-weight: 600; }
.kl-box { max-width: 720px; } .kl-box img { width: 100%; border-radius: 12px; background: #111; aspect-ratio: 16/9; object-fit: cover; }
.uw-gross { position: fixed; inset: 0; background: rgba(0,0,0,.85); z-index: 50; display: grid; place-items: center; cursor: zoom-out; }
.uw-gross img { max-width: 94vw; max-height: 90vh; border-radius: 10px; }
`;

const ICON = { light: "💡", switch: "🔌", fan: "🌀", cover: "🪟", media_player: "📺", lock: "🔒", climate: "🌡️", input_boolean: "🔘", scene: "✨", script: "▶️", vacuum: "🧹", valve: "🚰", humidifier: "💧", water_heater: "🚿", button: "⏺", camera: "📹" };
const ZUSTAND = {
  zuhause: ["🏠", "Jemand ist zu Hause"],
  abwesend: ["🚪", "Alle sind weg"],
  urlaub: ["🧳", "Urlaub"],
  schlaf: ["🌙", "Nachtruhe"],
};
const UW = { aus: ["🔓", "Aus", "Nichts ist scharf"], aussen: ["🌙", "Nur außen", "Außen-Kameras und Melder lösen Alarm aus"], voll: ["🔒", "Voll scharf", "Jede Bewegung, Tür und jedes Fenster löst Alarm aus"], auto: ["🤖", "Automatisch", "Voll bei Abwesenheit, außen nachts"] };

export function installZentrale(cls, h) {
  const { fmt, escapeHtml } = h;
  const P = cls.prototype;
  const esc = escapeHtml;
  const uhr = (t) => (t ? new Date(t * 1000).toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" }) : "");
  const tagUhr = (t) => {
    if (!t) return "";
    const d = new Date(t * 1000);
    const heute = new Date().toDateString() === d.toDateString();
    return heute ? uhr(t) : d.toLocaleDateString("de-DE", { day: "2-digit", month: "2-digit" }) + " " + uhr(t);
  };
  const seit = (t) => {
    if (!t) return "";
    const m = Math.round((Date.now() / 1000 - t) / 60);
    if (m < 60) return `seit ${m} min`;
    if (m < 1440) return `seit ${Math.floor(m / 60)} h ${m % 60} min`;
    return `seit ${Math.floor(m / 1440)} Tag${m >= 2880 ? "en" : ""}`;
  };

  const st = (self, id) => (self._hass && self._hass.states[id]) || null;
  const nameVon = (self, id) => {
    const s = st(self, id);
    return (s && s.attributes.friendly_name) || id;
  };
  const anIst = (s) => s && ["on", "open", "opening", "playing", "unlocked", "heat", "cool", "auto", "heat_cool", "cleaning"].includes(s.state);

  /* ================= ZUHAUSE ================= */
  P._hzLaden = async function (aktion, extra = {}) {
    try {
      const r = await this._hass.callWS({ type: "s21_heizung/haus", aktion: aktion || "daten", ...extra });
      this._hz = r.haus;
      if (r.info) this._hzInfo = r.info;
    } catch (e) {
      this._hzFehler = e.message || String(e);
      if (aktion && aktion !== "daten") alert(this._hzFehler);
    }
    this._hzRender(true);
  };

  P._hzSig = function () {
    const z = this._hz;
    if (!z || !this._hass) return "";
    let s = "";
    for (const r of z.raeume || []) for (const e of r.entities) {
      const x = this._hass.states[e.id];
      s += x ? x.state + (x.attributes.brightness || "") + (x.attributes.current_position ?? "") + (x.attributes.temperature ?? "") : "-";
    }
    return s;
  };

  P._hzRender = function (frisch = false) {
    const z = this._hz;
    if (!z || !this.$("hz-anw")) return;
    // nur neu zeichnen, wenn sich ein Zustand geändert hat und gerade nichts bedient wird
    const sig = this._hzSig();
    if (!frisch && sig === this._hzSigAlt) return;
    if (this._hzZiehen) return;
    this._hzSigAlt = sig;
    const zs = ZUSTAND[z.zustand] || ZUSTAND.zuhause;
    const pers = (z.personen || []).map((p) => {
      const ini = esc((p.name || "?").slice(0, 1).toUpperCase());
      const ort = p.zuhause ? "zu Hause" : p.zustand === "not_home" ? "unterwegs" : p.zustand;
      return `<div class="hz-p ${p.zuhause ? "da" : ""}"><span class="av" style="${p.bild ? `background-image:url('${esc(p.bild)}')` : ""}">${p.bild ? "" : ini}</span><span>${esc(p.name)}<small>${esc(ort)} · ${seit(p.seit)}</small></span></div>`;
    }).join("");
    const modi = [["auto", "🤖 Automatisch"], ["zuhause", "🏠 Bin da"], ["abwesend", "🚪 Weg"], ["urlaub", "🧳 Urlaub"]]
      .map(([m, t]) => `<button class="ghost small ${z.modus === m ? "sel" : ""}" data-hzmodus="${m}">${t}</button>`).join("");
    const chips = [];
    if (z.heizung_spart) chips.push(`<span class="hz-chip blau">🌡️ Heizung spart</span>`);
    if (z.strom_aktiv) chips.push(`<span class="hz-chip">⚡ Verbrauch wie bei Anwesenheit</span>`);
    if (z.tuer_zuletzt) chips.push(`<span class="hz-chip">🚪 Haustür zuletzt ${tagUhr(z.tuer_zuletzt)}</span>`);
    const w = this._uw;
    if (w) chips.push(`<span class="hz-chip ${w.wirksam === "aus" ? "" : "rot"}" data-hzgehe="sicherheit" style="cursor:pointer">${UW[w.wirksam][0]} Überwachung: ${UW[w.wirksam][1]}</span>`);
    if (z.modus !== "auto" && z.modus_bis) chips.push(`<span class="hz-chip">von Hand bis ${tagUhr(z.modus_bis)}</span>`);
    this.$("hz-anw").innerHTML = `
      <div class="hz-status"><span class="ic">${zs[0]}</span><div><b>${zs[1]}</b><span class="dim small">${esc(z.grund || "")} · ${seit(z.seit)}</span></div></div>
      <div><div class="hz-pers">${pers || `<span class="dim small">Keine Personen in Home Assistant gefunden – erkannt wird dann über Haustür und Stromverbrauch.</span>`}</div><div class="hz-chips">${chips.join("")}</div></div>
      <div class="hz-modi">${modi}</div>`;

    // Szenen
    const sz = (z.cfg && z.cfg.szenen) || [];
    this.$("hz-szenen").innerHTML = `<button class="ghost" data-hzszene="_alles_aus">💡 <span>Alles Licht aus</span></button>` +
      sz.map((s) => `<button class="ghost" data-hzszene="${esc(s.id)}">${esc(s.icon || "✨")} <span>${esc(s.name)}</span><span class="x" data-hzszweg="${esc(s.id)}" title="Szene löschen">✕</span></button>`).join("") +
      `<button class="ghost" data-k="hz-szneu">＋ Szene aus jetzigem Zustand</button>${this._hzInfo ? `<span class="dim small" style="align-self:center">${esc(this._hzInfo)}</span>` : ""}`;

    // Räume
    const raeume = z.raeume || [];
    this.$("hz-raeume").innerHTML = raeume.length ? raeume.map((r) => this._hzRaum(r)).join("") :
      `<section class="card"><p>Noch keine Räume. Die Hauszentrale nimmt die <b>Bereiche aus Home Assistant</b> (Einstellungen › Bereiche & Zonen): Lampen, Steckdosen, Rollläden, Kameras und Sensoren, die dort einem Bereich zugeordnet sind, erscheinen hier automatisch im passenden Raum.</p></section>`;
    this._hzKamBilder();

    // Ereignisse
    const evIcon = { kommt: "👋", geht: "🚶", tuer: "🚪", szene: "✨", zustand: "🏠", modus: "✋", sim: "🎭" };
    this.$("hz-ereignisse").innerHTML = (z.ereignisse || []).length
      ? `<div class="hz-ev">${z.ereignisse.slice(0, 60).map((e) => `<div><span class="zeit">${tagUhr(e.t)}</span><span>${evIcon[e.art] || "•"} ${esc(e.text)}</span></div>`).join("")}</div>`
      : `<p class="dim">Noch nichts passiert.</p>`;
    if (frisch || !this._hzEinstGezeigt) this._hzEinst();
    this._hzFamilie();
    if (frisch || !this._hzEdGezeigt) this._hzEditor();
  };

  P._hzRaum = function (r) {
    const ents = r.entities || [];
    const werte = [];
    const zust = [];
    let an = 0;
    const geraete = [];
    for (const e of ents) {
      const s = st(this, e.id);
      if (!s) continue;
      const nm = esc((s.attributes.friendly_name || e.id).replace(new RegExp("^" + (r.name || "").replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "\\s*", "i"), "") || s.attributes.friendly_name || e.id);
      if (e.dom === "sensor") {
        const u = s.attributes.unit_of_measurement || "";
        const ic = { temperature: "🌡️", humidity: "💧", power: "⚡", illuminance: "☀️", carbon_dioxide: "🫁", battery: "🔋" }[e.klasse] || "";
        if (e.klasse === "battery" && Number(s.state) > 20) continue;
        werte.push(`<span>${ic} <b>${esc(isNaN(Number(s.state)) ? s.state : fmt(Number(s.state), e.klasse === "temperature" ? 1 : 0))}</b> ${esc(u)}</span>`);
        continue;
      }
      if (e.dom === "binary_sensor") {
        const offen = s.state === "on";
        const t = { door: ["🚪", "Tür offen", "Tür zu"], window: ["🪟", "Fenster offen", ""], garage_door: ["🚗", "Tor offen", ""], motion: ["🏃", "Bewegung", ""], occupancy: ["🧍", "jemand da", ""], presence: ["🧍", "jemand da", ""], opening: ["↔", "offen", ""], smoke: ["🔥", "RAUCH!", ""], moisture: ["💦", "Wasser!", ""], gas: ["⚠️", "GAS!", ""] }[e.klasse] || ["•", "an", ""];
        if (offen) zust.push(`<span class="hz-chip ${["smoke", "moisture", "gas"].includes(e.klasse) ? "rot" : "blau"}" title="${nm}">${t[0]} ${t[1]}</span>`);
        continue;
      }
      if (e.dom === "camera") {
        geraete.unshift(`<img class="hz-kam" data-hzkam="${esc(e.id)}" alt="${nm}" title="${nm} – antippen für Live-Bild">`);
        continue;
      }
      const istAn = anIst(s);
      const weg = s.state === "unavailable";
      if (istAn && ["light", "switch", "fan", "media_player"].includes(e.dom)) an++;
      let z = istAn ? "an" : "aus";
      let extra = "";
      if (e.dom === "light" && istAn && s.attributes.brightness != null) {
        z = `${Math.round((s.attributes.brightness / 255) * 100)} %`;
      }
      if (e.dom === "light" && (s.attributes.supported_color_modes || []).some((m) => m !== "onoff")) {
        extra = `<input type="range" min="1" max="100" value="${s.attributes.brightness ? Math.round((s.attributes.brightness / 255) * 100) : 0}" data-hzhell="${esc(e.id)}">`;
      }
      if (e.dom === "cover") {
        z = s.attributes.current_position != null ? `${s.attributes.current_position} % offen` : s.state === "open" ? "offen" : s.state === "closed" ? "zu" : s.state;
        extra = `<span class="cov"><button class="ghost small" data-hzcov="open_cover" data-e="${esc(e.id)}">▲</button><button class="ghost small" data-hzcov="stop_cover" data-e="${esc(e.id)}">■</button><button class="ghost small" data-hzcov="close_cover" data-e="${esc(e.id)}">▼</button></span>`;
      }
      if (e.dom === "climate") {
        z = `${s.attributes.current_temperature != null ? fmt(s.attributes.current_temperature, 1) + " °C" : ""}${s.attributes.temperature != null ? " → " + fmt(s.attributes.temperature, 1) + " °C" : ""}`;
      }
      if (e.dom === "media_player" && s.attributes.media_title) z = esc(s.attributes.media_title);
      if (e.dom === "lock") z = s.state === "locked" ? "zu" : s.state === "unlocked" ? "offen" : s.state;
      if (weg) z = "nicht erreichbar";
      geraete.push(`<div class="hz-g ${e.dom} ${istAn ? "an" : ""} ${weg ? "weg" : ""}" ${weg ? "" : `data-hzg="${esc(e.id)}" role="button" tabindex="0"`} title="${nm} – antippen zum Schalten, lange drücken für Details"><span class="gi">${ICON[e.dom] || "•"}</span><span class="gn">${nm}</span><span class="gz">${z}</span>${extra}</div>`);
    }
    if (!geraete.length && !werte.length && !zust.length) return "";
    return `<section class="card hz-raum">
      <div class="card-head"><h3>${esc(r.icon && !r.icon.startsWith("mdi:") ? r.icon + " " : "")}${esc(r.name)} ${an ? `<span class="an-zahl">· ${an} an</span>` : ""}</h3>${an ? `<button class="ghost small" data-hzszene="_aus:${esc(r.id)}">Alles aus</button>` : ""}</div>
      ${werte.length || zust.length ? `<div class="hz-werte">${werte.join("")}${zust.join("")}</div>` : ""}
      <div class="hz-geraete">${geraete.join("")}</div>
    </section>`;
  };

  P._hzKamBilder = function () {
    this.shadowRoot.querySelectorAll("img[data-hzkam], .uw-kam img[data-uwkam]").forEach((img) => {
      const id = img.dataset.hzkam || img.dataset.uwkam;
      const s = st(this, id);
      if (!s || !s.attributes.access_token) return;
      const url = `/api/camera_proxy/${id}?token=${s.attributes.access_token}&t=${Math.floor(Date.now() / 5000)}`;
      if (img.getAttribute("src") !== url) img.setAttribute("src", url);
    });
  };

  P._hzMehrInfo = function (id) {
    this.dispatchEvent(new CustomEvent("hass-more-info", { detail: { entityId: id }, bubbles: true, composed: true }));
  };

  P._hzToggle = async function (id) {
    const s = st(this, id);
    if (!s) return;
    const dom = id.split(".")[0];
    const an = anIst(s);
    let dienst = an ? "turn_off" : "turn_on";
    if (dom === "lock") dienst = s.state === "locked" ? "unlock" : "lock";
    if (dom === "cover") dienst = "toggle";
    if (dom === "climate" || dom === "camera" || dom === "water_heater") return this._hzMehrInfo(id);
    if (dom === "scene" || dom === "script" || dom === "button") dienst = dom === "button" ? "press" : "turn_on";
    if (dom === "vacuum") dienst = an ? "return_to_base" : "start";
    if (dom === "lock" && !confirm(`${nameVon(this, id)}: ${dienst === "unlock" ? "aufschließen" : "abschließen"}?`)) return;
    try {
      await this._hass.callService(dom, dienst, { entity_id: id });
    } catch (e) {
      alert(e.message || String(e));
    }
  };

  /* ---- Einstellungen Zuhause ---- */
  /* Auswahl-Liste: mit Filter werden passende Vorschläge gezeigt, „Alle anzeigen“ öffnet jede Entität der Domänen.
     Gewählte stehen immer oben. */
  const pick = (self, key, doms, gewaehlt, filter) => {
    const sel = new Set(gewaehlt || []);
    const passt = (id) => !filter || filter({ ...self._hass.states[id], attributes: self._hass.states[id].attributes || {}, entity_id: id });
    const alle = Object.keys(self._hass.states).filter((id) => doms.includes(id.split(".")[0]));
    const sortiert = alle.sort((a, b) => (sel.has(b) - sel.has(a)) || (passt(b) - passt(a)) || nameVon(self, a).localeCompare(nameVon(self, b)));
    const nPasst = sortiert.filter((id) => sel.has(id) || passt(id)).length;
    return `<div class="hz-pick" data-pick="${key}">
      <div class="hz-pick-kopf"><input type="search" placeholder="Suchen … (alle ${alle.length})" data-pickfilter>${filter ? `<label class="dim small"><input type="checkbox" data-pickalle> alle anzeigen</label>` : ""}</div>
      ${sortiert.map((id) => {
        const neben = filter && !sel.has(id) && !passt(id);
        return `<label data-name="${esc((nameVon(self, id) + " " + id).toLowerCase())}" ${neben ? "data-neben hidden" : ""}><input type="checkbox" value="${esc(id)}" ${sel.has(id) ? "checked" : ""}> ${esc(nameVon(self, id))} <span class="dim small">${esc(id)}</span></label>`;
      }).join("")}
      ${filter && !nPasst ? `<span class="dim small" data-pickleer>Keine Vorschläge – „alle anzeigen“ oder suchen.</span>` : ""}</div>`;
  };
  const pickWert = (root, key) => [...root.querySelectorAll(`[data-pick="${key}"] input[type=checkbox][value]:checked`)].map((i) => i.value);

  P._hzEinst = function () {
    const z = this._hz;
    if (!z || !this.$("hz-einst")) return;
    const box = this.$("hz-einst");
    if (box.contains(this.shadowRoot.activeElement)) return;
    this._hzEinstGezeigt = true;
    const c = z.cfg || {};
    const a = c.aktionen || {};
    const chk = (k, v, t) => `<label class="zeile"><span>${t}</span><input type="checkbox" data-hzc="${k}" ${v ? "checked" : ""}></label>`;
    const offen = [...box.querySelectorAll("details[open]")].map((d) => d.dataset.d);
    box.innerHTML = `<div class="hz-form">
      ${chk("aktiv", c.aktiv, "Anwesenheit erkennen und danach handeln")}
      <div class="zeile"><span>Als „weg“ gilt es nach</span><span><input type="number" min="1" max="120" data-hzn="weg_min" value="${c.weg_min}"> min <span class="dim small">(nach Haustür: 2 min)</span></span></div>
      <div class="zeile"><span>Urlaub ab</span><span><input type="number" min="6" max="240" data-hzn="urlaub_h" value="${c.urlaub_h}"> h abwesend</span></div>
      <div class="zeile"><span>Nachtruhe</span><span><input type="time" data-hzt="schlaf_von" value="${c.schlaf_von}"> – <input type="time" data-hzt="schlaf_bis" value="${c.schlaf_bis}"></span></div>
      ${chk("strom", c.strom, "Stromverbrauch als Hinweis auf Anwesenheit nutzen")}
      <b>Wenn alle weg sind</b>
      ${chk("a_licht_aus", a.licht_aus, "💡 Alle Lichter aus")}
      ${chk("a_heizung_sparen", a.heizung_sparen, "🌡️ Heizung auf Abwesend (Räume sparen)")}
      ${chk("a_miner_frei", a.miner_frei, "⛏️ Miner ohne Leise-Modus (stört ja keinen)")}
      ${chk("a_simulation", a.simulation, "🎭 Anwesenheit simulieren (abends Licht an/aus)")}
      ${chk("a_push", a.push, "🔔 Push beim Gehen und Kommen")}
      <b>Nachts</b>
      ${chk("a_schlaf_licht_aus", a.schlaf_licht_aus, "💡 Zur Nachtruhe alle Lichter aus")}
      <details data-d="pers"><summary>👥 Personen (${(c.personen || []).length || "alle"})</summary><p class="dim small">Leer = alle Personen aus Home Assistant. Handys über die HA-App oder den Router einer Person zuordnen (Einstellungen › Personen).</p>${pick(this, "personen", ["person", "device_tracker"], c.personen)}</details>
      <details data-d="tuer"><summary>🚪 Haustür-Kontakte (${(c.tueren || []).length || "automatisch"})</summary><p class="dim small">Leer = Türkontakte mit „Haustür“, „Eingang“, „Garage“ … im Namen. Gerade erkannt: ${esc((z.tueren || []).map((x) => nameVon(this, x)).join(", ") || "keine")}</p>${pick(this, "tueren", ["binary_sensor"], c.tueren, (s) => ["door", "garage_door", "opening"].includes(s.attributes.device_class))}</details>
      <details data-d="geraete"><summary>🔌 Beim Gehen ausschalten (${(a.geraete_aus || []).length})</summary>${pick(this, "geraete_aus", ["switch", "media_player", "fan", "input_boolean", "climate", "humidifier"], a.geraete_aus)}</details>
      <details data-d="kommen"><summary>👋 Licht zur Begrüßung, wenn es dunkel ist (${(a.kommen_licht || []).length})</summary>${pick(this, "kommen_licht", ["light", "switch"], a.kommen_licht)}</details>
      <details data-d="sim"><summary>🎭 Lichter für die Simulation (${(a.sim_lichter || []).length || "die ersten 6"})</summary>${pick(this, "sim_lichter", ["light"], a.sim_lichter)}</details>
      <details data-d="raeume"><summary>🙈 Räume ausblenden (${(c.versteckt || []).length})</summary><div class="hz-pick">${(z.raeume_alle || z.raeume || []).map((r) => `<label><input type="checkbox" data-hzvers="${esc(r.id)}" ${(c.versteckt || []).includes(r.id) ? "checked" : ""}> ${esc(r.name)}</label>`).join("")}${(c.versteckt || []).filter((v) => !(z.raeume || []).some((r) => r.id === v)).map((v) => `<label><input type="checkbox" data-hzvers="${esc(v)}" checked> ${esc(v === "_ohne" ? "Ohne Raum" : v)}</label>`).join("")}</div></details>
      <div class="ed-actions static"><button class="primary" data-k="hz-speichern">Speichern</button><span class="ed-msg" data-k="hz-msg"></span></div>
    </div>`;
    offen.forEach((d) => {
      const x = box.querySelector(`details[data-d="${d}"]`);
      if (x) x.open = true;
    });
  };

  P._hzSpeichern = async function () {
    const box = this.$("hz-einst");
    const alt = (this._hz && this._hz.cfg) || {};
    const ch = (k) => !!(box.querySelector(`[data-hzc="${k}"]`) || {}).checked;
    const neu = {
      ...alt,
      aktiv: ch("aktiv"), strom: ch("strom"),
      weg_min: Number(box.querySelector('[data-hzn="weg_min"]').value) || 10,
      urlaub_h: Number(box.querySelector('[data-hzn="urlaub_h"]').value) || 24,
      schlaf_von: box.querySelector('[data-hzt="schlaf_von"]').value || "23:00",
      schlaf_bis: box.querySelector('[data-hzt="schlaf_bis"]').value || "06:30",
      personen: pickWert(box, "personen"), tueren: pickWert(box, "tueren"),
      versteckt: [...box.querySelectorAll("[data-hzvers]:checked")].map((i) => i.dataset.hzvers),
      aktionen: {
        ...(alt.aktionen || {}),
        licht_aus: ch("a_licht_aus"), heizung_sparen: ch("a_heizung_sparen"), miner_frei: ch("a_miner_frei"), simulation: ch("a_simulation"), push: ch("a_push"), schlaf_licht_aus: ch("a_schlaf_licht_aus"),
        geraete_aus: pickWert(box, "geraete_aus"), kommen_licht: pickWert(box, "kommen_licht"), sim_lichter: pickWert(box, "sim_lichter"),
      },
    };
    if (await this._putSettings({ haus: neu })) {
      this.$("hz-msg").textContent = "✓ gespeichert";
      this._hzLaden();
    }
  };


  /* ---- Familie: Wochenübersicht ---- */
  P._hzFamilie = function () {
    const z = this._hz;
    const card = this.$("hz-familie-card");
    if (!card || !z) return;
    const wo = z.woche || [];
    card.hidden = !wo.length;
    if (!wo.length) return;
    const tage = (wo[0].tage || []).map((t) => new Date(t.datum + "T12:00").toLocaleDateString("de-DE", { weekday: "short", day: "2-digit" }));
    let html = `<div class="fam"><span></span>${tage.map((t) => `<span class="kopf">${t}</span>`).join("")}`;
    wo.forEach((p) => {
      html += `<span class="nm">${p.typ === "kind" ? "🧒" : "🧑"} ${esc(p.name)}</span>`;
      p.tage.forEach((t) => {
        const hgt = Math.round(Math.min(24, t.h) / 24 * 60);
        html += `<span class="tg" title="${fmt(t.h, 1)} h zu Hause"><span class="bal" style="height:${hgt}px"></span><span class="zt">${fmt(t.h, 0)} h${t.geht ? `<br>↗ ${uhr(t.geht)}` : ""}${t.kommt ? `<br>↘ ${uhr(t.kommt)}` : ""}</span></span>`;
      });
    });
    this.$("hz-familie").innerHTML = html + `</div><p class="dim small">Balken = Stunden zu Hause, ↗ zuerst gegangen, ↘ zuletzt gekommen. Push beim Heimkommen und die „Bis-dann-zu-Hause“-Zeit stellst du je Person unten ein.</p>`;
  };

  /* ---- Räume & Personen selbst einrichten ---- */
  const ARTEN_GERAETE = ["light", "switch", "fan", "cover", "lock", "valve", "media_player", "climate", "camera", "sensor", "binary_sensor", "input_boolean", "scene", "script", "vacuum", "siren", "humidifier", "water_heater"];
  const TAGE = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"];
  P._hzEntwurf = function () {
    if (!this._hzDraft) {
      const c = (this._hz && this._hz.cfg) || {};
      this._hzDraft = { raeume_eigen: JSON.parse(JSON.stringify(c.raeume_eigen || [])), personen_eigen: JSON.parse(JSON.stringify(c.personen_eigen || [])) };
    }
    return this._hzDraft;
  };

  P._hzEditor = function () {
    const box = this.$("hz-editor");
    if (!box || !this._hz || box.contains(this.shadowRoot.activeElement)) return;
    this._hzEdGezeigt = true;
    const d = this._hzEntwurf();
    const z = this._hz;
    this.$("hz-ed-quelle").textContent = `Räume: ${z.quelle_raeume === "eigen" ? "eigene" : "aus Home Assistant (Vorschau)"} · Personen: ${z.quelle_personen === "eigen" ? "eigene" : "aus Home Assistant"} · Geräte über ${z.adapter || "Home Assistant"}`;
    const offen = new Set([...box.querySelectorAll("details[open]")].map((x) => x.dataset.d));
    const raum = (r, i) => {
      const b = r.bewegung || {};
      return `<details class="hz-ed-r" data-d="r${i}" ${offen.has("r" + i) ? "open" : ""}>
        <summary>${esc(r.icon || "🚪")} ${esc(r.name)} <span class="dim small">${(r.geraete || []).length} Geräte${b.aktiv ? " · 🏃 Bewegungslicht" : ""}</span>
          <span class="rechts"><button class="ghost small" data-edrauf="${i}" title="nach oben">▲</button><button class="ghost small" data-edrweg="${i}" title="Raum löschen">✕</button></span></summary>
        <div class="zeile" style="margin-top:8px"><span>Name</span><span><input type="text" value="${esc(r.name)}" data-edr="${i}" data-f="name"> Symbol <input type="text" value="${esc(r.icon || "")}" data-edr="${i}" data-f="icon" style="width:48px" placeholder="🛋️"></span></div>
        <div class="hz-ed-grid">
          <div><h4>Geräte in diesem Raum</h4>${pick(this, "r" + i + "_geraete", ARTEN_GERAETE, r.geraete)}</div>
          <div><h4>🏃 Bewegungslicht</h4>
            <div class="hz-form">
              <label class="zeile"><span>Licht bei Bewegung</span><input type="checkbox" data-edr="${i}" data-f="b_aktiv" ${b.aktiv ? "checked" : ""}></label>
              <div class="zeile"><span>Aus nach</span><span><input type="number" min="1" max="120" data-edr="${i}" data-f="b_aus_min" value="${b.aus_min ?? 3}"> min ohne Bewegung</span></div>
              <div class="zeile"><span>Helligkeit tags / nachts</span><span><input type="number" min="1" max="100" data-edr="${i}" data-f="b_tag_hell" value="${b.tag_hell ?? 100}"> % / <input type="number" min="1" max="100" data-edr="${i}" data-f="b_nacht_hell" value="${b.nacht_hell ?? 20}"> %</span></div>
              <label class="zeile"><span>Nur wenn es dunkel ist</span><input type="checkbox" data-edr="${i}" data-f="b_nur_dunkel" ${b.nur_dunkel !== false ? "checked" : ""}></label>
              <div class="zeile"><span>… dunkel heißt unter</span><span><input type="number" min="0" max="2000" data-edr="${i}" data-f="b_lux_max" value="${b.lux_max ?? 30}"> lx</span></div>
              <details><summary>Bewegungsmelder (${(b.sensoren || []).length})</summary>${pick(this, "r" + i + "_bsens", ["binary_sensor"], b.sensoren, (x) => ["motion", "occupancy", "presence"].includes(x.attributes.device_class) || (b.sensoren || []).includes(x.entity_id))}</details>
              <details><summary>Lichter (${(b.lichter || []).length})</summary>${pick(this, "r" + i + "_blicht", ["light", "switch"], b.lichter)}</details>
              <details><summary>Helligkeitssensor (${(b.lux || []).length ? "ja" : "Sonnenstand"})</summary>${pick(this, "r" + i + "_blux", ["sensor"], b.lux, (x) => x.attributes.device_class === "illuminance" || (b.lux || []).includes(x.entity_id))}</details>
              <p class="dim small">Nachts = Nachtruhe-Zeit. Ist das Licht schon an (von Hand), wird es nicht angefasst. Sind alle weg, bleibt es aus.</p>
            </div>
          </div>
        </div>
      </details>`;
    };
    const person = (p, i) => `<details class="hz-ed-r" data-d="p${i}" ${offen.has("p" + i) ? "open" : ""}>
        <summary>${p.typ === "kind" ? "🧒" : "🧑"} ${esc(p.name)} <span class="dim small">${(p.tracker || []).length ? (p.tracker || []).map((t) => esc(nameVon(this, t))).join(", ") : "kein Handy"}</span>
          <span class="rechts"><button class="ghost small" data-edpweg="${i}" title="Person löschen">✕</button></span></summary>
        <div class="hz-ed-grid">
          <div class="hz-form">
            <div class="zeile"><span>Name</span><input type="text" value="${esc(p.name)}" data-edp="${i}" data-f="name"></div>
            <div class="zeile"><span>Art</span><select data-edp="${i}" data-f="typ"><option value="erwachsen" ${p.typ !== "kind" ? "selected" : ""}>Erwachsen</option><option value="kind" ${p.typ === "kind" ? "selected" : ""}>Kind</option></select></div>
            <label class="zeile"><span>👋 Push, wenn ${esc(p.name || "die Person")} heimkommt</span><input type="checkbox" data-edp="${i}" data-f="heim_push" ${p.heim_push ? "checked" : ""}></label>
            <label class="zeile"><span>🚶 Push, wenn ${esc(p.name || "die Person")} losgeht</span><input type="checkbox" data-edp="${i}" data-f="weg_push" ${p.weg_push ? "checked" : ""}></label>
            <div class="zeile"><span>🕙 Spätestens zu Hause um</span><span><input type="time" data-edp="${i}" data-f="sperr" value="${esc(p.sperr || "")}"> <span class="dim small">(leer = aus)</span></span></div>
            <div class="zeile hz-tage"><span>an</span><span>${TAGE.map((t, n) => `<label><input type="checkbox" data-edp="${i}" data-f="tag${n}" ${(p.sperr_tage || [0, 1, 2, 3, 4, 5, 6]).includes(n) ? "checked" : ""}>${t}</label>`).join("")}</span></div>
          </div>
          <div><h4>📱 Woran erkennt man, dass ${esc(p.name || "die Person")} zu Hause ist?</h4>${pick(this, "p" + i + "_tracker", ["device_tracker", "person", "binary_sensor"], p.tracker, (x) => x.entity_id.startsWith("device_tracker.") || x.entity_id.startsWith("person.") || ["presence", "occupancy", "connectivity"].includes(x.attributes.device_class) || (p.tracker || []).includes(x.entity_id))}<p class="dim small">Handy (Companion-App oder Router) – mehrere möglich; eins „zu Hause“ reicht.</p></div>
        </div>
      </details>`;
    box.innerHTML = `<div class="hz-ed">
      <b>🏠 Räume</b>
      ${d.raeume_eigen.length ? d.raeume_eigen.map(raum).join("") : `<p class="dim small">Noch keine eigenen Räume – gerade werden die Bereiche aus Home Assistant angezeigt. Übernimm sie einmal und pflege ab dann alles hier.</p>`}
      <div class="knoepfe"><button class="ghost" data-k="ed-raum-neu">＋ Raum</button><button class="ghost" data-k="ed-raum-import">⤓ Räume aus Home Assistant übernehmen</button></div>
      <b>👥 Personen</b>
      ${d.personen_eigen.length ? d.personen_eigen.map(person).join("") : `<p class="dim small">Noch keine eigenen Personen – gerade werden die Personen aus Home Assistant genutzt.</p>`}
      <div class="knoepfe"><button class="ghost" data-k="ed-pers-neu">＋ Person</button><button class="ghost" data-k="ed-pers-import">⤓ Personen aus Home Assistant übernehmen</button></div>
      <div class="ed-actions static"><button class="primary" data-k="ed-speichern">Räume & Personen speichern</button><button class="ghost" data-k="ed-verwerfen">Verwerfen</button><span class="ed-msg" data-k="ed-msg">${this._hzDraftGeaendert ? "Nicht gespeicherte Änderungen" : ""}</span></div>
    </div>`;
  };

  /** Eingaben aus dem Editor in den Entwurf übernehmen. */
  P._hzEdLesen = function () {
    const box = this.$("hz-editor");
    const d = this._hzEntwurf();
    box.querySelectorAll("[data-edr]").forEach((el) => {
      const r = d.raeume_eigen[Number(el.dataset.edr)];
      if (!r) return;
      r.bewegung = r.bewegung || {};
      const f = el.dataset.f;
      const v = el.type === "checkbox" ? el.checked : el.type === "number" ? Number(el.value) : el.value;
      if (f.startsWith("b_")) r.bewegung[f.slice(2)] = v;
      else r[f] = v;
    });
    d.raeume_eigen.forEach((r, i) => {
      if (box.querySelector(`[data-pick="r${i}_geraete"]`)) r.geraete = pickWert(box, `r${i}_geraete`);
      if (box.querySelector(`[data-pick="r${i}_bsens"]`)) r.bewegung.sensoren = pickWert(box, `r${i}_bsens`);
      if (box.querySelector(`[data-pick="r${i}_blicht"]`)) r.bewegung.lichter = pickWert(box, `r${i}_blicht`);
      if (box.querySelector(`[data-pick="r${i}_blux"]`)) r.bewegung.lux = pickWert(box, `r${i}_blux`).slice(-1);
    });
    d.personen_eigen.forEach((p, i) => {
      const tage = [];
      box.querySelectorAll(`[data-edp="${i}"]`).forEach((el) => {
        const f = el.dataset.f;
        if (f.startsWith("tag")) {
          if (el.checked) tage.push(Number(f.slice(3)));
        } else p[f] = el.type === "checkbox" ? el.checked : el.value;
      });
      p.sperr_tage = tage;
      if (box.querySelector(`[data-pick="p${i}_tracker"]`)) p.tracker = pickWert(box, `p${i}_tracker`);
    });
  };

  P._hzEdKlick = async function (t) {
    const d = this._hzEntwurf();
    const neuZeichnen = () => {
      this._hzDraftGeaendert = true;
      if (this.shadowRoot.activeElement) this.shadowRoot.activeElement.blur();
      this._hzEditor();
    };
    const k = t.closest("[data-k]") && t.closest("[data-k]").dataset.k;
    const ru = t.closest("[data-edrauf]"), rw = t.closest("[data-edrweg]"), pw = t.closest("[data-edpweg]");
    if (ru || rw || pw || k && k.startsWith("ed-")) this._hzEdLesen();
    if (ru) {
      const i = Number(ru.dataset.edrauf);
      if (i > 0) [d.raeume_eigen[i - 1], d.raeume_eigen[i]] = [d.raeume_eigen[i], d.raeume_eigen[i - 1]];
      return neuZeichnen();
    }
    if (rw) {
      if (!confirm("Raum löschen? (Die Geräte selbst bleiben unberührt.)")) return;
      d.raeume_eigen.splice(Number(rw.dataset.edrweg), 1);
      return neuZeichnen();
    }
    if (pw) {
      if (!confirm("Person löschen?")) return;
      d.personen_eigen.splice(Number(pw.dataset.edpweg), 1);
      return neuZeichnen();
    }
    if (k === "ed-raum-neu") {
      const name = prompt("Name des Raums:");
      if (!name) return;
      d.raeume_eigen.push({ name, icon: "", geraete: [], bewegung: { aktiv: false, sensoren: [], lichter: [], aus_min: 3, tag_hell: 100, nacht_hell: 20, nur_dunkel: true, lux: [], lux_max: 30 } });
      return neuZeichnen();
    }
    if (k === "ed-raum-import") {
      const r = await this._hass.callWS({ type: "s21_heizung/haus", aktion: "import_ha" });
      const vorh = new Set(d.raeume_eigen.map((x) => x.name.toLowerCase()));
      const neu = (r.vorschlag || []).filter((x) => !vorh.has(x.name.toLowerCase()));
      if (!neu.length) return alert("Keine neuen Räume in Home Assistant gefunden.");
      if (!confirm(`${neu.length} Räume mit zusammen ${neu.reduce((a, x) => a + x.geraete.length, 0)} Geräten übernehmen? Danach pflegst du sie hier – Änderungen in Home Assistant wirken nicht mehr.`)) return;
      neu.forEach((x) => d.raeume_eigen.push({ ...x, bewegung: { aktiv: false, sensoren: x.geraete.filter((g) => g.startsWith("binary_sensor.") && /motion|bewegung|presence|occupancy/.test(g)), lichter: x.geraete.filter((g) => g.startsWith("light.")), aus_min: 3, tag_hell: 100, nacht_hell: 20, nur_dunkel: true, lux: [], lux_max: 30 } }));
      return neuZeichnen();
    }
    if (k === "ed-pers-neu") {
      const name = prompt("Name der Person:");
      if (!name) return;
      d.personen_eigen.push({ name, typ: "erwachsen", tracker: [], heim_push: false, weg_push: false, sperr: "", sperr_tage: [0, 1, 2, 3, 4, 5, 6] });
      return neuZeichnen();
    }
    if (k === "ed-pers-import") {
      const vorh = new Set(d.personen_eigen.map((x) => x.name.toLowerCase()));
      const neu = Object.keys(this._hass.states).filter((id) => id.startsWith("person.")).map((id) => {
        const st0 = this._hass.states[id];
        const tr = [].concat(st0.attributes.device_trackers || []);
        return { name: st0.attributes.friendly_name || id.slice(7), typ: "erwachsen", tracker: tr.length ? tr : [id], heim_push: false, weg_push: false, sperr: "", sperr_tage: [0, 1, 2, 3, 4, 5, 6] };
      }).filter((p) => !vorh.has(p.name.toLowerCase()));
      if (!neu.length) return alert("Keine neuen Personen in Home Assistant gefunden.");
      d.personen_eigen.push(...neu);
      return neuZeichnen();
    }
    if (k === "ed-verwerfen") {
      this._hzDraft = null;
      this._hzDraftGeaendert = false;
      return this._hzEditor();
    }
    if (k === "ed-speichern") {
      const alt = (this._hz && this._hz.cfg) || {};
      if (await this._putSettings({ haus: { ...alt, raeume_eigen: d.raeume_eigen, personen_eigen: d.personen_eigen } })) {
        this._hzDraft = null;
        this._hzDraftGeaendert = false;
        this.$("ed-msg").textContent = "✓ gespeichert";
        await this._hzLaden();
      }
    }
  };

  /* ---- Notfall & Melder ---- */
  P._nfRender = function () {
    const n = this._nf;
    const box = this.$("nf-body");
    if (!n || !box || box.contains(this.shadowRoot.activeElement)) return;
    const c = n.cfg || {};
    const chk = (k, v, t) => `<label class="zeile"><span>${t}</span><input type="checkbox" data-nfc="${k}" ${v ? "checked" : ""}></label>`;
    const offen = new Set([...box.querySelectorAll("details[open]")].map((x) => x.dataset.d));
    const aktiv = Object.values(n.aktiv || {});
    const kl = { smoke: "🔥 Rauch", gas: "⚠️ Gas", carbon_monoxide: "☠️ CO", moisture: "💦 Wasser", door: "🚪 Tür", window: "🪟 Fenster", garage_door: "🚗 Tor", motion: "🏃 Bewegung", occupancy: "🧍 Person", presence: "🧍 Präsenz", temperature: "🌡️ Temperatur" };
    const melder = n.melder || [];
    const prob = melder.filter((m) => m.probleme.length);
    box.innerHTML = `${aktiv.map((a) => `<div class="nf-aktiv">${esc(a.text)} · seit ${uhr(a.t)}</div>`).join("")}
      <div class="hz-zwei">
        <div>
          <p>${melder.length} Melder · ${prob.length ? `<b class="nf-tab"><span class="prob">${prob.length} mit Problemen</span></b>` : "✓ alle erreichbar, Batterien in Ordnung"}</p>
          <table class="nf-tab"><tr><th>Melder</th><th>Art</th><th>Batterie</th><th>Zustand</th></tr>
          ${melder.map((m) => `<tr><td>${esc(m.name)}</td><td>${kl[m.klasse] || esc(m.klasse || "")}</td><td>${m.batterie != null ? fmt(m.batterie, 0) + " %" : "–"}</td><td class="${m.probleme.length ? "prob" : ""}">${m.probleme.length ? esc(m.probleme.join(", ")) : m.zustand === "on" ? "ausgelöst/offen" : "ok"}</td></tr>`).join("")}</table>
        </div>
        <div class="hz-form">
          ${chk("aktiv", c.aktiv, "Notfall-Abläufe aktiv")}
          <b>💦 Wasser</b>
          ${chk("wasser_miner_aus", c.wasser_miner_aus, "Miner und Pumpen aus (z. B. bei Hydro-Miner im Keller)")}
          <details data-d="ventil" ${offen.has("ventil") ? "open" : ""}><summary>🚰 Hauptventil (${(c.ventil || []).length})</summary>${pick(this, "nf_ventil", ["valve", "switch", "lock"], c.ventil)}</details>
          <details data-d="wasser" ${offen.has("wasser") ? "open" : ""}><summary>Wasser-Melder (${(c.wasser || []).length || "automatisch: " + (n.wasser || []).length})</summary>${pick(this, "nf_wasser", ["binary_sensor"], c.wasser, (x) => x.attributes.device_class === "moisture" || (c.wasser || []).includes(x.entity_id))}</details>
          <b>🔥 Rauch / Gas / CO</b>
          ${chk("rauch_licht", c.rauch_licht, "Alle Lichter an")}
          ${chk("rauch_rollaeden", c.rauch_rollaeden, "Alle Rollläden hoch (Fluchtweg)")}
          ${chk("rauch_miner_aus", c.rauch_miner_aus, "Miner aus")}
          ${chk("rauch_geraete_aus", c.rauch_geraete_aus ?? true, "Wärmepumpe, Wallbox und Auto-Laden sperren, bis der Melder wieder frei ist")}
          <details data-d="rauch" ${offen.has("rauch") ? "open" : ""}><summary>Rauch-/Gasmelder (${(c.rauch || []).length || "automatisch: " + (n.rauch || []).length})</summary>${pick(this, "nf_rauch", ["binary_sensor"], c.rauch, (x) => ["smoke", "gas", "carbon_monoxide"].includes(x.attributes.device_class) || (c.rauch || []).includes(x.entity_id))}</details>
          <b>❄️ Frost</b>
          <div class="zeile"><span>Warnung unter</span><span><input type="number" step="0.5" data-nfn="frost_grad" value="${c.frost_grad}"> °C</span></div>
          <details data-d="frost" ${offen.has("frost") ? "open" : ""}><summary>Fühler (Keller, Garage …) (${(c.frost || []).length})</summary>${pick(this, "nf_frost", ["sensor"], c.frost, (x) => x.attributes.device_class === "temperature")}</details>
          <b>🔋 Melder</b>
          <div class="zeile"><span>Batterie-Hinweis unter</span><span><input type="number" min="5" max="60" data-nfn="batterie_min" value="${c.batterie_min}"> %</span></div>
          ${chk("alle_handys", c.alle_handys ?? true, "Bei Wasser/Rauch zusätzlich an alle Handys mit der Home-Assistant-App")}
          ${chk("melder_push", c.melder_push, "Einmal am Tag (ab 18 Uhr) Push, wenn ein Melder Probleme hat")}
          <div class="ed-actions static"><button class="primary" data-k="nf-speichern">Speichern</button><span class="ed-msg" data-k="nf-msg"></span></div>
          <p class="dim small">Wasser und Rauch kommen als kritische Mitteilung (wenn oben eingeschaltet). Die Abläufe laufen immer – auch wenn die Überwachung aus ist.</p>
        </div>
      </div>`;
  };

  P._nfSpeichern = async function () {
    const box = this.$("nf-body");
    const alt = (this._nf && this._nf.cfg) || {};
    const ch = (k) => !!(box.querySelector(`[data-nfc="${k}"]`) || {}).checked;
    const neu = {
      ...alt, aktiv: ch("aktiv"), wasser_miner_aus: ch("wasser_miner_aus"), rauch_licht: ch("rauch_licht"), rauch_rollaeden: ch("rauch_rollaeden"), rauch_miner_aus: ch("rauch_miner_aus"), rauch_geraete_aus: ch("rauch_geraete_aus"), alle_handys: ch("alle_handys"), melder_push: ch("melder_push"),
      frost_grad: Number(box.querySelector('[data-nfn="frost_grad"]').value), batterie_min: Number(box.querySelector('[data-nfn="batterie_min"]').value) || 20,
      ventil: pickWert(box, "nf_ventil"), wasser: pickWert(box, "nf_wasser"), rauch: pickWert(box, "nf_rauch"), frost: pickWert(box, "nf_frost"),
    };
    if (await this._putSettings({ notfall: neu })) {
      this.$("nf-msg").textContent = "✓ gespeichert";
      this._uwLaden();
    }
  };

  /* ---- Klingel-Fenster (überall im Panel) ---- */
  P._klingelPruefen = function () {
    const k = (((this.st && this.st("status")) || {}).attributes || {}).klingel;
    if (!k || !k.t) return;
    if (this._klingelGesehen === undefined) {
      this._klingelGesehen = k.t; // beim Öffnen des Panels nicht nachträglich aufpoppen
      return;
    }
    if (k.t <= this._klingelGesehen || Date.now() / 1000 - k.t > 120) return;
    this._klingelGesehen = k.t;
    const m = this.$("kl-modal");
    if (!m) return;
    this._zentraleInit();
    this._klingelKam = k.kamera;
    m.hidden = false;
    this.$("kl-zeit").textContent = `${uhr(k.t)} Uhr`;
    const bild = () => {
      const s0 = k.kamera && st(this, k.kamera);
      if (s0 && s0.attributes.access_token) this.$("kl-bild").src = `/api/camera_proxy/${k.kamera}?token=${s0.attributes.access_token}&t=${Date.now()}`;
    };
    bild();
    clearInterval(this._klTimer);
    this._klTimer = setInterval(() => (m.hidden ? clearInterval(this._klTimer) : bild()), 1500);
  };

  /* ================= ÜBERWACHUNG ================= */
  P._uwLaden = async function (aktion, extra = {}) {
    try {
      const r = await this._hass.callWS({ type: "s21_heizung/wache", aktion: aktion || "daten", ...extra });
      this._uw = r.wache;
      this._nf = r.notfall;
      if (r.info) this._uwInfo = r.info;
    } catch (e) {
      if (aktion && aktion !== "daten") alert(e.message || String(e));
      return;
    }
    this._nfRender();
    await this._uwSignieren();
    this._uwRender(true);
  };

  P._uwSignieren = async function () {
    this._uwSig = this._uwSig || {};
    const namen = [...new Set([...(this._uw.ereignisse || []).slice(0, 40), ...(this._uw.alarm ? [this._uw.alarm] : [])].map((e) => e.bild).filter(Boolean))].filter((n) => !this._uwSig[n]);
    await Promise.all(namen.map(async (n) => {
      try {
        const r = await this._hass.callWS({ type: "auth/sign_path", path: `/api/s21_heizung/wache/${n}`, expires: 3600 });
        this._uwSig[n] = r.path;
      } catch (e) {
        this._uwSig[n] = "";
      }
    }));
  };

  P._uwRender = function (frisch = false) {
    const w = this._uw;
    if (!w || !this.$("uw-kopf")) return;
    const wirk = UW[w.wirksam] || UW.aus;
    const al = w.alarm;
    this.$("uw-alarm").innerHTML = al ? `<div class="uw-alarm">${al.bild && this._uwSig[al.bild] ? `<img src="${this._uwSig[al.bild]}" data-uwgross="${this._uwSig[al.bild]}">` : ""}<div style="flex:1"><b>🚨 ${esc(al.text)}</b><div>${tagUhr(al.t)} · ${al.aussen ? "außen" : "im Haus"}</div></div><button class="primary" data-k="uw-quitt">Quittieren</button><button class="ghost" data-uwmodus="aus" style="color:#fff">Unscharf</button></div>` : "";
    if (frisch || this._uwKopfSig !== w.modus + w.wirksam) {
      this._uwKopfSig = w.modus + w.wirksam;
      this.$("uw-kopf").innerHTML = `
        <div class="uw-schild"><span class="ic">${wirk[0]}</span><div><b>${wirk[1]}</b><span class="dim small">${w.modus === "auto" ? "Automatisch – " : ""}${wirk[2]}</span></div></div>
        <div class="uw-modi">${Object.entries(UW).map(([m, x]) => `<button class="ghost ${w.modus === m ? "sel" : ""}" data-uwmodus="${m}"><span>${x[0]}</span>${x[1]}</button>`).join("")}</div>`;
    }
    const kamSig = (w.kameras || []).map((k) => k.id).join();
    if (frisch || this._uwKamSig !== kamSig) {
      this._uwKamSig = kamSig;
      this.$("uw-kams").innerHTML = (w.kameras || []).length ? w.kameras.map((k) => `<div class="uw-kam" data-uwlive="${esc(k.id)}"><img data-uwkam="${esc(k.id)}" alt=""><span class="live" data-uwbew="${esc(k.id)}">● LIVE</span><div class="nm"><span>${esc(k.name)}</span><span>${k.zustand === "unavailable" ? "offline" : ""}</span></div></div>`).join("")
        : `<section class="card"><p>Keine Kameras gefunden. Die Überwachung nimmt alle <code>camera.*</code>-Entitäten aus Home Assistant (z. B. Reolink, Hikvision, Tapo, Frigate, ONVIF).</p></section>`;
    }
    // Bewegung an den Kamerakacheln markieren
    (w.ausloeser || []).forEach((a) => {
      const s = st(this, a.id);
      const b = a.kamera && this.shadowRoot.querySelector(`[data-uwbew="${a.kamera}"]`);
      if (b) {
        const bew = s && s.state === "on";
        b.classList.toggle("bew", bew);
        b.textContent = bew ? "● BEWEGUNG" : "● LIVE";
      }
    });
    this._hzKamBilder();
    const filt = this._uwFilter || "alle";
    const evs = (w.ereignisse || []).filter((e) => filt === "alle" || e.art === filt || (filt === "alarm" && e.art === "notfall"));
    const evIcon = { alarm: "🚨", bewegung: "🏃", modus: "🛡️", test: "📸", info: "ℹ️", klingel: "", notfall: "" };
    this.$("uw-ereignisse").innerHTML = evs.length ? `<div class="uw-ev">${evs.slice(0, 80).map((e) => {
      const src = e.bild && this._uwSig[e.bild];
      return `<div class="ev-${e.art}">${src ? `<img src="${src}" data-uwgross="${src}" loading="lazy">` : `<span class="ohne"></span>`}<span><b>${evIcon[e.art] || "•"} ${esc(e.text)}</b><br><span class="dim small">${tagUhr(e.t)}${e.kamera ? " · " + esc(nameVon(this, e.kamera)) : ""}${e.art === "bewegung" ? " · unscharf" : ""}</span></span></div>`;
    }).join("")}</div>` : `<p class="dim">Noch keine Ereignisse.</p>`;
    this.$("uw-ausloeser").innerHTML = (w.ausloeser || []).length ? `<div class="uw-ausl">${w.ausloeser.map((a) => {
      const s = st(this, a.id);
      const an = s && s.state === "on";
      return `<div><span>${an ? "🔴" : "⚪"} ${esc(a.name)} <span class="dim small">${esc(a.klasse || "")}</span></span><span class="hz-chip ${a.aussen ? "blau" : ""}">${a.aussen ? "außen" : "innen"}</span></div>`;
    }).join("")}</div><p class="dim small">Außen lösen auch nachts („Nur außen“) aus, innen nur bei „Voll scharf“. Zuordnung und Auswahl unten in den Einstellungen.</p>${this._uwInfo ? `<p class="dim small">${esc(this._uwInfo)}</p>` : ""}` : `<p class="dim">Keine Melder gefunden.</p>`;
    if (frisch || !this._uwEinstGezeigt) this._uwEinst();
  };

  P._uwEinst = function () {
    const w = this._uw;
    const box = this.$("uw-einst");
    if (!w || !box || box.contains(this.shadowRoot.activeElement)) return;
    this._uwEinstGezeigt = true;
    const c = w.cfg || {};
    const chk = (k, v, t) => `<label class="zeile"><span>${t}</span><input type="checkbox" data-uwc="${k}" ${v ? "checked" : ""}></label>`;
    const offen = [...box.querySelectorAll("details[open]")].map((d) => d.dataset.d);
    const s = this._settings || {};
    box.innerHTML = `<div class="hz-form hz-zwei">
      <div class="hz-form">
        ${chk("aktiv", c.aktiv, "Überwachung aktiv")}
        ${chk("push", c.push, "🔔 Push mit Kamerabild bei Alarm")}
        ${chk("kritisch", Number(s.wache_kritisch), "‼️ Als kritische Mitteilung (iPhone: auch bei „Nicht stören“)")}
        ${chk("licht_an", c.licht_an, "💡 Bei Alarm im Dunkeln alle Lichter an")}
        ${chk("protokoll_unscharf", c.protokoll_unscharf, "📜 Bewegungen auch unscharf aufschreiben")}
        ${chk("bilder_unscharf", c.bilder_unscharf, "📸 … dann auch mit Bild (braucht Platz)")}
        <div class="zeile"><span>Gleicher Melder frühestens wieder nach</span><span><input type="number" min="15" max="1800" data-uwn="sperre_s" value="${c.sperre_s}"> s</span></div>
        <div class="zeile"><span>Vor dem Alarm warten (Bewohner kommt heim)</span><span><input type="number" min="0" max="120" data-uwn="verzoegerung_s" value="${c.verzoegerung_s}"> s</span></div>
        <div class="zeile"><span>Bilder aufheben</span><span><input type="number" min="1" max="90" data-uwn="tage" value="${c.tage}"> Tage</span></div>
        <div class="zeile"><span>Sirene einschalten für</span><span><input type="number" min="10" max="600" data-uwn="sirene_s" value="${c.sirene_s}"> s</span></div>
      </div>
      <div class="hz-form">
        <details data-d="kams"><summary>📹 Kameras (${(c.kameras || []).length || "alle"})</summary>${pick(this, "kameras", ["camera"], c.kameras)}</details>
        <b>📹 Melder je Kamera</b>
        <p class="dim small">Wähle für jede Kamera selbst, welche Melder zu ihr gehören (z. B. „Person erkannt“ der Kamera). Löst einer aus, kommt das Bild genau dieser Kamera.</p>
        ${(w.kameras || []).map((k) => {
          const zu = Object.entries(c.zuordnung || {}).filter(([, kam]) => kam === k.id).map(([s]) => s);
          const geraet = new Set(k.melder_geraet || []);
          return `<details data-d="km-${esc(k.id)}"><summary>${esc(k.name)} (${zu.length || "automatisch"})</summary>${pick(this, "kam:" + k.id, ["binary_sensor", "event"], zu, (x) => geraet.has(x.entity_id) || ["motion", "occupancy", "presence"].includes(x.attributes.device_class) || /person|vehicle|motion|bewegung|animal|pet|visitor|face/.test(x.entity_id))}</details>`;
        }).join("") || `<p class="dim small">Keine Kameras.</p>`}
        <details data-d="ausl"><summary>🎯 Weitere Auslöser ohne Kamera (${Math.max(0, (c.ausloeser || []).filter((a) => !(c.zuordnung || {})[a]).length) || ((c.ausloeser || []).length ? 0 : "automatisch")})</summary><p class="dim small">Türen, Fenster, Bewegungsmelder im Haus … Sobald du hier oder bei einer Kamera etwas wählst, gilt nur noch deine Auswahl. Alles leer = automatisch.</p>${pick(this, "ausloeser", ["binary_sensor", "event"], (c.ausloeser || []).filter((a) => !(c.zuordnung || {})[a]), (x) => ["motion", "occupancy", "presence", "door", "window", "garage_door", "opening", "vibration"].includes(x.attributes.device_class) || /person|vehicle|motion|bewegung/.test(x.entity_id))}</details>
        <details data-d="aussen"><summary>🌳 Außen-Melder (${(c.aussen || []).length || "automatisch"})</summary><p class="dim small">Leer = Melder an Kameras und mit „Garten“, „Hof“, „Einfahrt“, „Außen“ … im Namen.</p>${pick(this, "aussen", ["binary_sensor"], c.aussen, (x) => (w.ausloeser || []).some((a) => a.id === x.entity_id) || (c.aussen || []).includes(x.entity_id))}</details>
        <details data-d="ign"><summary>🙈 Ignorieren (${(c.ignorieren || []).length})</summary>${pick(this, "ignorieren", ["binary_sensor"], c.ignorieren, (x) => (w.ausloeser || []).some((a) => a.id === x.entity_id) || (c.ignorieren || []).includes(x.entity_id))}</details>
        <details data-d="sir"><summary>🚨 Sirene (${(c.sirene || []).length})</summary>${pick(this, "sirene", ["siren", "switch", "light"], c.sirene)}</details>
        <b>🔔 Türklingel</b>
        <details data-d="kl"><summary>Klingel-Taster (${(c.klingel || []).length})</summary><p class="dim small">Klingel-Melder, Taster oder Ereignis der Türklingel (z. B. Reolink/Ring/Shelly).</p>${pick(this, "klingel", ["binary_sensor", "event", "sensor", "input_boolean", "input_button", "button", "switch"], c.klingel, (x) => /klingel|doorbell|ding|ring|button|visitor/.test(x.entity_id) || x.entity_id.startsWith("event.") || (c.klingel || []).includes(x.entity_id))}</details>
        <div class="zeile"><span>Kamera an der Tür</span><select data-uws="klingel_kamera"><option value="">automatisch</option>${(w.kameras || []).map((k) => `<option value="${esc(k.id)}" ${c.klingel_kamera === k.id ? "selected" : ""}>${esc(k.name)}</option>`).join("")}</select></div>
        ${chk("klingel_push", c.klingel_push, "🔔 Push mit Bild, wenn es klingelt")}
        <div class="zeile"><span>Ruhezeit (Push leise)</span><span><input type="time" data-uwt="ruhe_von" value="${esc(c.ruhe_von || "")}"> – <input type="time" data-uwt="ruhe_bis" value="${esc(c.ruhe_bis || "")}"></span></div>
        <details data-d="kll"><summary>💡 Licht an, wenn es im Dunkeln klingelt (${(c.klingel_licht || []).length})</summary>${pick(this, "klingel_licht", ["light", "switch"], c.klingel_licht)}</details>
        <button class="ghost" data-k="kl-test">🔔 Klingel testen</button>
        <div class="ed-actions static"><button class="primary" data-k="uw-speichern">Speichern</button><span class="ed-msg" data-k="uw-msg"></span></div>
      </div>
    </div>`;
    offen.forEach((d) => {
      const x = box.querySelector(`details[data-d="${d}"]`);
      if (x) x.open = true;
    });
  };

  P._uwSpeichern = async function () {
    const box = this.$("uw-einst");
    const alt = (this._uw && this._uw.cfg) || {};
    const ch = (k) => !!(box.querySelector(`[data-uwc="${k}"]`) || {}).checked;
    const n = (k, d) => Number((box.querySelector(`[data-uwn="${k}"]`) || {}).value) || d;
    const neu = {
      ...alt, aktiv: ch("aktiv"), push: ch("push"), licht_an: ch("licht_an"), protokoll_unscharf: ch("protokoll_unscharf"), bilder_unscharf: ch("bilder_unscharf"),
      sperre_s: n("sperre_s", 120), verzoegerung_s: Number((box.querySelector('[data-uwn="verzoegerung_s"]') || {}).value) || 0, tage: n("tage", 14), sirene_s: n("sirene_s", 60),
      ...(() => {
        const zuordnung = {};
        box.querySelectorAll('[data-pick^="kam:"]').forEach((p) => {
          const kam = p.dataset.pick.slice(4);
          p.querySelectorAll("input[type=checkbox][value]:checked").forEach((i) => (zuordnung[i.value] = kam));
        });
        const ausloeser = [...new Set([...pickWert(box, "ausloeser"), ...Object.keys(zuordnung)])];
        return { zuordnung, ausloeser };
      })(),
      kameras: pickWert(box, "kameras"), aussen: pickWert(box, "aussen"), ignorieren: pickWert(box, "ignorieren"), sirene: pickWert(box, "sirene"),
      klingel: pickWert(box, "klingel"), klingel_licht: pickWert(box, "klingel_licht"), klingel_push: ch("klingel_push"),
      klingel_kamera: (box.querySelector('[data-uws="klingel_kamera"]') || {}).value || "",
      ruhe_von: (box.querySelector('[data-uwt="ruhe_von"]') || {}).value || "", ruhe_bis: (box.querySelector('[data-uwt="ruhe_bis"]') || {}).value || "",
    };
    if (await this._putSettings({ wache: neu, wache_kritisch: ch("kritisch") ? 1 : 0 })) {
      this.$("uw-msg").textContent = "✓ gespeichert";
      this._uwLaden();
    }
  };

  /* ================= Ereignisse ================= */
  P._zentraleInit = function () {
    const root = this.shadowRoot;
    const haus = root.querySelector('.view[data-view="haus"]');
    const sich = root.querySelector('.view[data-view="sicherheit"]');
    if (!haus || haus._init) return;
    haus._init = true;
    const filterInput = (ev) => {
      const f = ev.target.closest("[data-pickfilter]") || ev.target.closest("[data-pickalle]");
      if (!f) return;
      const box = f.closest(".hz-pick");
      const q = (box.querySelector("[data-pickfilter]") || {}).value?.toLowerCase() || "";
      const alleZeigen = !!(box.querySelector("[data-pickalle]") || {}).checked;
      box.querySelectorAll("label[data-name]").forEach((l) => {
        const cb = l.querySelector("input");
        const sichtbar = q ? l.dataset.name.includes(q) : !l.hasAttribute("data-neben") || alleZeigen || (cb && cb.checked);
        l.hidden = !sichtbar;
      });
    };
    haus.addEventListener("input", (ev) => {
      filterInput(ev);
      const r = ev.target.closest("[data-hzhell]");
      if (r) this._hzZiehen = true;
    });
    haus.addEventListener("change", async (ev) => {
      const r = ev.target.closest("[data-hzhell]");
      if (!r) return;
      this._hzZiehen = false;
      await this._hass.callService("light", "turn_on", { entity_id: r.dataset.hzhell, brightness_pct: Number(r.value) });
    });
    haus.addEventListener("click", async (ev) => {
      if (ev.target.closest("[data-hzhell]")) return ev.stopPropagation();
      const t = ev.target;
      const weg = t.closest("[data-hzszweg]");
      if (weg) {
        ev.stopPropagation();
        if (confirm("Szene löschen?")) this._hzLaden("szene_loeschen", { ziel: weg.dataset.hzszweg });
        return;
      }
      const m = t.closest("[data-hzmodus]");
      if (m) {
        let stunden;
        if (m.dataset.hzmodus === "urlaub") {
          const tage = prompt("Urlaub für wie viele Tage? (leer = bis du wieder „Automatisch“ wählst)", "7");
          if (tage === null) return;
          stunden = Number(tage) > 0 ? Number(tage) * 24 : undefined;
        } else if (m.dataset.hzmodus !== "auto") stunden = 12;
        return this._hzLaden("modus", { modus: m.dataset.hzmodus, ...(stunden ? { stunden } : {}) });
      }
      const s = t.closest("[data-hzszene]");
      if (s) return this._hzLaden("szene", { ziel: s.dataset.hzszene });
      if (t.closest('[data-k="hz-szneu"]')) {
        const raeume = (this._hz.raeume || []).map((r, i) => `${i + 1} = ${r.name}`).join(", ");
        const name = prompt("Name der Szene (z. B. „Fernsehabend“):");
        if (!name) return;
        const nr = prompt(`Nur ein Raum? Nummer eingeben, leer = ganzes Haus.\n${raeume}`, "");
        const r = nr ? (this._hz.raeume || [])[Number(nr) - 1] : null;
        return this._hzLaden("szene_speichern", { name, ...(r ? { raum: r.id } : {}) });
      }
      const cov = t.closest("[data-hzcov]");
      if (cov) {
        ev.stopPropagation();
        return this._hass.callService("cover", cov.dataset.hzcov, { entity_id: cov.dataset.e });
      }
      const kam = t.closest("[data-hzkam]");
      if (kam) return this._hzMehrInfo(kam.dataset.hzkam);
      const g = t.closest("[data-hzg]");
      if (g) {
        if (ev.detail > 1) return;
        return this._hzToggle(g.dataset.hzg);
      }
      if (t.closest('[data-k="hz-speichern"]')) return this._hzSpeichern();
      if (t.closest('[data-k="hz-editor"]') && t.closest("button")) return this._hzEdKlick(t);
      const gehe = t.closest("[data-hzgehe]");
      if (gehe) return this._setView(gehe.dataset.hzgehe);
    });
    haus.addEventListener("change", (ev) => {
      if (ev.target.closest('[data-k="hz-editor"]')) {
        this._hzEdLesen();
        this._hzDraftGeaendert = true;
        const msg = this.$("ed-msg");
        if (msg) msg.textContent = "Nicht gespeicherte Änderungen";
      }
    });
    haus.addEventListener("keydown", (ev) => {
      const g = ev.target.closest("[data-hzg]");
      if (g && (ev.key === "Enter" || ev.key === " ")) {
        ev.preventDefault();
        this._hzToggle(g.dataset.hzg);
      }
    });
    // langes Drücken / Rechtsklick → Detail-Dialog von HA
    haus.addEventListener("contextmenu", (ev) => {
      const g = ev.target.closest("[data-hzg]");
      if (!g) return;
      ev.preventDefault();
      this._hzMehrInfo(g.dataset.hzg);
    });
    sich.addEventListener("input", filterInput);
    this.$("kl-zu").addEventListener("click", () => (this.$("kl-modal").hidden = true));
    this.$("kl-live").addEventListener("click", () => {
      this.$("kl-modal").hidden = true;
      if (this._klingelKam) this._hzMehrInfo(this._klingelKam);
    });
    sich.addEventListener("click", async (ev) => {
      const t = ev.target;
      const gross = t.closest("[data-uwgross]");
      if (gross) {
        const d = document.createElement("div");
        d.className = "uw-gross";
        d.innerHTML = `<img src="${gross.dataset.uwgross}">`;
        d.addEventListener("click", () => d.remove());
        this.shadowRoot.appendChild(d);
        return;
      }
      const m = t.closest("[data-uwmodus]");
      if (m) {
        if (m.dataset.uwmodus === "voll" && this._hz && this._hz.zustand === "zuhause" && !confirm("Voll scharf, obwohl jemand zu Hause ist? Dann löst auch Bewegung im Haus Alarm aus.")) return;
        return this._uwLaden("modus", { modus: m.dataset.uwmodus });
      }
      const live = t.closest("[data-uwlive]");
      if (live) return this._hzMehrInfo(live.dataset.uwlive);
      const f = t.closest("[data-uwf]");
      if (f) {
        this._uwFilter = f.dataset.uwf;
        sich.querySelectorAll("[data-uwf]").forEach((x) => x.classList.toggle("sel", x === f));
        return this._uwRender(true);
      }
      if (t.closest('[data-k="uw-quitt"]')) return this._uwLaden("quittieren");
      if (t.closest('[data-k="uw-test"]')) return this._uwLaden("test");
      if (t.closest('[data-k="uw-loeschen"]')) {
        if (confirm("Alle Ereignisse und gespeicherten Bilder löschen?")) this._uwLaden("loeschen");
        return;
      }
      if (t.closest('[data-k="uw-speichern"]')) return this._uwSpeichern();
      if (t.closest('[data-k="nf-speichern"]')) return this._nfSpeichern();
      if (t.closest('[data-k="nf-test"]')) return this._uwLaden("notfall_test");
      if (t.closest('[data-k="kl-test"]')) return this._uwLaden("klingel_test");
    });
  };

  /** Aus dem normalen Update (hass ändert sich) – live halten, ohne zu flackern. */
  P._zentraleUpdate = function () {
    if (this._view === "haus") {
      this._hzRender(false);
      if (!this._hzAt || Date.now() - this._hzAt > 30000) {
        this._hzAt = Date.now();
        this._hzLaden();
        this._uwLadenLeise();
      }
    } else if (this._view === "sicherheit") {
      this._uwRender(false);
      if (!this._uwAt || Date.now() - this._uwAt > 15000) {
        this._uwAt = Date.now();
        this._uwLaden();
      }
    }
    this._klingelPruefen();
    // Alarm überall sichtbar
    const al = this._uw && this._uw.alarm;
    const bar = this.$("uw-globalalarm");
    if (bar) {
      bar.hidden = !al;
      if (al) bar.querySelector("span").textContent = `${al.text} · ${tagUhr(al.t)}`;
    }
  };

  P._uwLadenLeise = async function () {
    try {
      const r = await this._hass.callWS({ type: "s21_heizung/wache" });
      this._uw = r.wache;
    } catch (e) {
      /* Überwachung aus */
    }
  };

  P._zentraleZeigen = function (v) {
    this._zentraleInit();
    if (v === "haus") {
      this._hzAt = Date.now();
      this._hzLaden();
      this._uwLadenLeise();
    }
    if (v === "sicherheit") {
      this._uwAt = Date.now();
      this._uwLaden();
    }
    clearInterval(this._kamTimer);
    if (v === "haus" || v === "sicherheit") this._kamTimer = setInterval(() => this._hzKamBilder(), 5000);
  };
}
