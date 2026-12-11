/* Hauszentrale – Strategie: Miner oder Wärmepumpe? Plan für heute, morgen, übermorgen */
import { wmo } from "./s21-heizung-haus.js?v=8.0.0";

export const STRAT_NAV = `<button data-view="strategie">🧭 Strategie</button>`;

export const STRAT_HTML = `
  <!-- ===================== STRATEGIE ===================== -->
  <div class="view" data-view="strategie">
    <div class="card-head page-head">
      <h2>Strategie: Miner oder Wärmepumpe?</h2>
      <div class="r-kopf"><span class="badge" data-k="sg-steuert">–</span><button class="ghost" data-k="sg-neu">↻ Neu rechnen</button></div>
    </div>
    <div data-k="sg-saison"></div>
    <section class="card sg-live" data-k="sg-live"></section>
    <div class="sg-tage" data-k="sg-tage"></div>
    <section class="card">
      <div class="card-head"><h3>🗓️ 48-Stunden-Plan für alles</h3><span class="dim small">Akku, E-Auto, Wärmepumpe, Miner und Puffer – Stunde für Stunde</span></div>
      <div data-k="sg-p48"></div>
    </section>
    <div class="sg-extras" data-k="sg-extras"></div>
    <div class="grid two">
      <section class="card">
        <div class="card-head"><h3>🎚️ Ab welcher PV-Prognose der Miner?</h3></div>
        <div data-k="sg-schwelle"></div>
      </section>
      <section class="card">
        <div class="card-head"><h3>💶 Was kostet eine kWh Wärme?</h3></div>
        <div data-k="sg-preise"></div>
      </section>
    </div>
    <div class="grid two">
      <section class="card">
        <div class="card-head"><h3>📈 COP der Wärmepumpe</h3><button class="ghost small" data-k="sg-cop-reset">Gelerntes löschen</button></div>
        <div data-k="sg-cop"></div>
      </section>
      <section class="card">
        <div class="card-head"><h3>🧾 Angaben zur Wärmepumpe</h3><button class="ghost small" data-k="sg-einst">⚙ bearbeiten</button></div>
        <div data-k="sg-angaben"></div>
      </section>
    </div>
    <section class="card">
      <div class="card-head"><h3>🌡️ Heizkurven-Berater</h3><button class="ghost small" data-k="sg-hkb-reset">Daten löschen</button></div>
      <div data-k="sg-hkb"></div>
    </section>
    <section class="card">
      <div class="card-head"><h3>📊 Rückblick: Was hat die Strategie gebracht?</h3></div>
      <div data-k="sg-rueck"></div>
    </section>
    <div class="grid two">
      <section class="card">
        <div class="card-head"><h3>📄 Monats- und Jahresbericht</h3></div>
        <div data-k="sg-bericht"></div>
      </section>
      <section class="card">
        <div class="card-head"><h3>🔮 Was wäre, wenn …</h3></div>
        <div data-k="sg-sim"></div>
      </section>
    </div>
    <div class="ki-grid">
      <section class="card">
        <div class="card-head"><h3>🧠 Lernt mit</h3><div class="r-kopf"><button class="ghost small sg-schalt" data-k="ki-an">–</button><button class="ghost small" data-k="ki-reset">Gelerntes löschen</button></div></div>
        <div data-k="sg-ki"></div>
      </section>
      <section class="card">
        <div class="card-head"><h3>💱 Hashrate verkaufen statt minen?</h3><div class="r-kopf"><button class="ghost small sg-schalt" data-k="hm-an">–</button><button class="ghost small" data-k="hm-neu">↻</button></div></div>
        <div data-k="sg-hm"></div>
      </section>
    </div>
    <p class="dim small">So wird gerechnet: Die Wärmepumpe macht aus 1 kWh Strom so viel Wärme wie ihr COP (meist 3–5), der Miner nur rund 0,9 kWh – dafür bringt er Mining-Ertrag. Für jeden Tag wird der PV-Überschuss so verteilt, dass möglichst viel Wärme aus der Sonne kommt, nichts unnötig eingespeist wird und unterm Strich das meiste Geld bleibt. Die Wärme, die dann noch fehlt, liefert die günstigste andere Quelle.</p>
  </div>`;

export const WARUM_HTML = `
<div class="modal" data-k="warum-modal" hidden>
  <div class="modal-box warum-box">
    <div class="card-head"><h3>❓ Warum läuft was?</h3><div class="r-kopf"><button class="ghost small" data-k="warum-neu">↻</button><button class="ghost small" data-k="warum-close">✕</button></div></div>
    <div data-k="warum-body"><p class="dim">Lädt …</p></div>
    <p class="dim small">Die Gründe kommen direkt aus den Werten, mit denen die Hauszentrale gerade entscheidet – kein Raten, keine Cloud.</p>
  </div>
</div>`;

export const STRAT_CSS = `
.warum-box { max-width: 640px; }
.warum-liste { display: flex; flex-direction: column; gap: 10px; }
.warum-p { border-radius: 12px; padding: 10px 12px; background: rgba(127,127,127,.08); border-left: 4px solid #9aa0a6; }
.warum-p.an { border-left-color: #2e9d57; } .warum-p.warn { border-left-color: #c2554d; background: rgba(194,85,77,.08); } .warum-p.info { border-left-color: #1f88e5; }
.warum-p .wk { display: flex; justify-content: space-between; gap: 8px; font-weight: 700; }
.warum-p .wk span { font-weight: 600; color: var(--secondary-text-color); font-size: 13px; }
.warum-p ul { margin: 6px 0 0; padding-left: 18px; font-size: 13px; }
.warum-p li { margin: 2px 0; }
.ki-grid { display: grid; grid-template-columns: minmax(0, 3fr) minmax(0, 2fr); gap: 16px; margin-bottom: 16px; }
@media (max-width: 1000px) { .ki-grid { grid-template-columns: 1fr; } }
.ki-grid .card { margin: 0; display: flex; flex-direction: column; gap: 10px; }
.ki-hm { display: grid; grid-template-columns: 26px repeat(24, minmax(0, 1fr)); gap: 2px; font-size: 10px; }
.ki-hm div { height: 16px; border-radius: 3px; }
.ki-hm .l { color: var(--secondary-text-color); height: auto; line-height: 16px; }
.ki-hm .h { color: var(--secondary-text-color); height: auto; text-align: center; }
.ki-fort { height: 6px; border-radius: 3px; background: rgba(127,127,127,.18); overflow: hidden; }
.ki-fort i { display: block; height: 100%; background: #1f88e5; }
.ki-zeile { display: grid; grid-template-columns: 1fr auto; gap: 2px 10px; font-size: 13px; align-items: center; }
.ki-zeile b { text-align: right; }
.ki-sub { font-weight: 700; font-size: 13px; margin-top: 4px; }
.ki-warn { background: rgba(194,85,77,.1); border-radius: 10px; padding: 8px 12px; font-size: 13px; }
.sz-card { border-left: 4px solid #f08a24; display: flex; flex-direction: column; gap: 8px; }
.sz-v { display: flex; align-items: center; justify-content: space-between; gap: 10px; padding: 6px 0; border-bottom: 1px solid rgba(127,127,127,.15); font-size: 14px; }
.sz-v:last-child { border-bottom: none; }
.sz-v .knoepfe { display: flex; gap: 6px; flex-shrink: 0; }
.hm-vgl { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.hm-vgl > div { background: rgba(127,127,127,.08); border-radius: 10px; padding: 8px 10px; display: flex; flex-direction: column; }
.hm-vgl > div.besser { background: rgba(46,157,87,.12); }
.hm-vgl small { color: var(--secondary-text-color); font-size: 12px; } .hm-vgl b { font-size: 18px; } .hm-vgl small b { font-size: 12px; color: var(--primary-text-color); }
.hm-fehlt { margin: 4px 0 6px; padding-left: 18px; }
.hm-form summary { cursor: pointer; font-weight: 600; font-size: 13px; margin: 4px 0; }
.hm-form .sg-form input { width: 120px; }
.sg-tage { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; margin: 16px 0; }
@media (max-width: 1000px) { .sg-tage { grid-template-columns: 1fr; } }
.sg-tag { display: flex; flex-direction: column; gap: 10px; }
.sg-tag .sg-kopf { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
.sg-tag .sg-kopf h3 { margin: 0; }
.sg-tag .sg-wetter { font-size: 13px; color: var(--secondary-text-color); }
.sg-empf { border-radius: 12px; padding: 10px 12px; font-weight: 700; font-size: 17px; display: flex; gap: 8px; align-items: center; }
.sg-empf.wp { background: rgba(31,136,229,.13); color: #1f88e5; }
.sg-empf.miner { background: rgba(245,130,32,.14); color: #e8751a; }
.sg-empf.beide { background: linear-gradient(90deg, rgba(245,130,32,.14), rgba(31,136,229,.13)); }
.sg-empf.aus { background: rgba(127,127,127,.12); color: var(--secondary-text-color); }
.sg-empf small { font-weight: 400; font-size: 12px; display: block; opacity: .85; }
.sg-kv { display: grid; grid-template-columns: 1fr auto; gap: 3px 10px; font-size: 13px; }
.sg-kv b { text-align: right; font-variant-numeric: tabular-nums; }
.sg-bar { display: flex; height: 22px; border-radius: 8px; overflow: hidden; background: rgba(127,127,127,.15); font-size: 11px; font-weight: 600; color: #fff; }
.sg-bar > div { display: flex; align-items: center; justify-content: center; white-space: nowrap; overflow: hidden; min-width: 0; }
.sg-bar .m { background: #f08a24; } .sg-bar .w { background: #1f88e5; } .sg-bar .e { background: #9aa0a6; } .sg-bar .r { background: #c2554d; }
.sg-legende { display: flex; flex-wrap: wrap; gap: 4px 12px; font-size: 12px; color: var(--secondary-text-color); }
.sg-legende i { display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: 4px; vertical-align: -1px; }
.sg-geld { border-top: 1px solid var(--divider-color, rgba(127,127,127,.2)); padding-top: 8px; }
.sg-geld .plus { color: #2e9d57; } .sg-geld .minus { color: #c2554d; }
.sg-vgl { font-size: 12px; color: var(--secondary-text-color); }
.sg-vgl b.gut { color: #2e9d57; }
.sg-live { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 12px; }
.sg-live > div { display: flex; flex-direction: column; gap: 2px; }
.sg-live small { color: var(--secondary-text-color); font-size: 12px; }
.sg-live b { font-size: 18px; }
.sg-modus { display: flex; flex-wrap: wrap; gap: 6px; margin: 8px 0; }
.sg-modus button.on { background: var(--primary-color, #f08a24); color: #fff; border-color: transparent; }
.sg-schw-row { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; margin: 6px 0 10px; }
.sg-schw-row input { width: 90px; }
.sg-svg { width: 100%; height: auto; }
.sg-svg .ax { stroke: rgba(127,127,127,.35); stroke-width: 1; }
.sg-svg text { font-size: 11px; fill: var(--secondary-text-color); }
.sg-svg .l-opt { stroke: #2e9d57; stroke-width: 3; fill: none; }
.sg-svg .l-wp { stroke: #1f88e5; stroke-width: 2; fill: none; stroke-dasharray: 5 4; }
.sg-svg .l-mi { stroke: #f08a24; stroke-width: 2; fill: none; stroke-dasharray: 5 4; }
.sg-svg .mark { stroke: #2e9d57; stroke-width: 1.5; stroke-dasharray: 3 3; }
.sg-svg .mark2 { stroke: #c2554d; stroke-width: 1.5; stroke-dasharray: 3 3; }
.sg-svg .d-blatt { stroke: #1f88e5; stroke-width: 2; fill: none; }
.sg-svg .d-mess { fill: #2e9d57; }
table.sg-pt td.best { font-weight: 700; color: #2e9d57; }
.sg-check { display: grid; grid-template-columns: 1fr auto; gap: 4px 10px; font-size: 13px; }
.sg-extras { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 16px; margin-bottom: 16px; }
.sg-extras .card { margin: 0; display: flex; flex-direction: column; gap: 8px; }
.sg-extras h3 { margin: 0; font-size: 15px; }
.sg-x-kopf { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
.sg-schalt { padding: 3px 10px; font-size: 12px; border-radius: 999px; }
.sg-schalt.on { background: #2e9d57; color: #fff; border-color: transparent; }
.sg-x-big { font-size: 20px; font-weight: 700; }
.sg-x-ok { color: #2e9d57; } .sg-x-warn { color: #c2554d; }
.sg-chips { display: flex; flex-wrap: wrap; gap: 4px; }
.sg-chips span { background: rgba(31,136,229,.13); color: #1f88e5; border-radius: 6px; padding: 1px 7px; font-size: 12px; font-weight: 600; }
.sg-kette { display: flex; flex-wrap: wrap; align-items: center; gap: 4px; font-size: 14px; }
.sg-kette span.p { background: rgba(127,127,127,.13); border-radius: 8px; padding: 2px 8px; }
.sg-kette span.p.wp { background: rgba(31,136,229,.15); } .sg-kette span.p.mi { background: rgba(240,138,36,.15); }
.sg-tab { width: 100%; border-collapse: collapse; font-size: 13px; }
.sg-tab th, .sg-tab td { padding: 4px 6px; text-align: right; border-bottom: 1px solid rgba(127,127,127,.15); white-space: nowrap; }
.sg-tab th:first-child, .sg-tab td:first-child { text-align: left; }
.sg-tab .gut { color: #2e9d57; font-weight: 700; } .sg-tab .schlecht { color: #c2554d; }
.sg-sum { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 10px; margin-bottom: 10px; }
.sg-sum > div { background: rgba(127,127,127,.08); border-radius: 10px; padding: 8px 10px; display: flex; flex-direction: column; }
.sg-sum small { color: var(--secondary-text-color); font-size: 12px; } .sg-sum b { font-size: 18px; }
.sg-form { display: grid; grid-template-columns: 1fr auto; gap: 6px 10px; align-items: center; font-size: 13px; margin-bottom: 10px; }
.sg-form input { width: 110px; } .sg-form select { min-width: 160px; }
.sg-warn { color: #c2554d; }
.sg-hinweis { background: rgba(240,138,36,.1); border-radius: 10px; padding: 8px 12px; font-size: 13px; margin-bottom: 10px; }
`;

export function installStrategie(cls, h) {
  const { fmt, escapeHtml } = h;
  const P = cls.prototype;
  const ART = {
    wp: ["♨️", "Wärmepumpe zuerst", "Sie macht aus wenig Sonne die meiste Wärme."],
    miner: ["⛏️", "Miner zuerst", "Genug Sonne: Wärme reicht, dazu Mining-Ertrag."],
    beide: ["⛏️♨️", "Wärmepumpe + Miner", "Wärmepumpe für den Grundbedarf, der Miner nimmt den Rest."],
    aus: ["☁️", "Kein Überschuss", "Die Sonne reicht nicht für eine Wärmequelle."],
  };
  const eur = (v) => (v == null ? "–" : `${v >= 0 ? "+" : "−"}${fmt(Math.abs(v), 2)} €`);
  const tagName = (iso, i) => {
    if (i === 0) return "Heute";
    if (i === 1) return "Morgen";
    return new Date(iso + "T12:00").toLocaleDateString(h.locale(), { weekday: "long" });
  };

  P._sgLaden = async function (aktion = "daten") {
    if (!this._hass) return;
    try {
      const r = await this._hass.callWS({ type: "s21_heizung/strategie", aktion });
      this._sg = r.strategie;
      this._sgAt = Date.now();
    } catch (e) {
      this._sg = { fehler: e.message || String(e) };
    }
    this._renderStrategie(true);
  };

  P._renderStrategie = function (frisch = false) {
    if (!this.$ || !this.$("sg-tage")) return;
    if (!frisch && (!this._sg || Date.now() - (this._sgAt || 0) > 60000)) {
      if (!this._sgLadeLaeuft) {
        this._sgLadeLaeuft = true;
        this._sgLaden().finally(() => (this._sgLadeLaeuft = false));
      }
      if (!this._sg) return;
    }
    const A = this._sg || {};
    const s = this._settings || {};
    if (A.fehler) {
      this.$("sg-tage").innerHTML = `<section class="card"><p>${escapeHtml(A.fehler)}</p></section>`;
      return;
    }
    this.$("sg-saison").innerHTML = this._sgSaison(A.saison || {});
    this.$("sg-ki").innerHTML = this._sgKi(A.ki || {});
    {
      const hmBox = this.$("sg-hm");
      if (!hmBox.contains(this.shadowRoot.activeElement)) {
        const offen = !!hmBox.querySelector("details.hm-form[open]");
        const html = this._sgHashmarkt(A.hashmarkt || {});
        if (html !== this._hmHtml) {
          this._hmHtml = html;
          hmBox.innerHTML = html;
          const d = hmBox.querySelector("details.hm-form");
          if (d && offen) d.open = true;
        }
      }
    }
    const schalt = (k, an) => {
      const b = this.$(k);
      if (b) {
        b.textContent = an ? "An" : "Aus";
        b.classList.toggle("on", !!an);
      }
    };
    schalt("ki-an", (A.ki && A.ki.sl && A.ki.sl.an) ?? Number(s.ki_lernen ?? 1));
    schalt("hm-an", (A.hashmarkt && A.hashmarkt.an) ?? Number(s.hashmarkt ?? 1));
    if (!A.aktiv) {
      this.$("sg-live").innerHTML = `<div><b>Wärmepumpe nicht eingerichtet</b><small>Unter ⚙ Einstellungen › Anlage & Regelung „Wärmepumpe lädt den Puffer“ auf Ja stellen.</small></div>`;
      this.$("sg-tage").innerHTML = "";
      return;
    }
    // Kopf
    const st = this.$("sg-steuert");
    st.textContent = A.steuert ? "🟢 Steuert Miner & Wärmepumpe" : "⚪ Nur Empfehlung";
    st.title = A.steuert ? "Die Strategie gibt der Wärmepumpe bzw. dem Miner den Überschuss." : "Einschalten unter ⚙ Einstellungen › Wärmepumpe – Daten & Strategie";

    // Live – aus dem Status (aktuell) oder der letzten Abfrage
    const sa = ((this.st && this.st("status") && this.st("status").attributes) || {}).strategie || A.live || {};
    const v = ART[sa.vorrang] || ["–", A.steuert ? "–" : "Steuerung aus", ""];
    this.$("sg-live").innerHTML = [
      `<div><small>Jetzt</small><b>${v[0]} ${escapeHtml(v[1])}</b><small>${escapeHtml(sa.grund || "")}</small></div>`,
      `<div><small>Wärmepumpe</small><b>${sa.laeuft === true ? "läuft" : sa.laeuft === false ? "aus" : "–"}${sa.soll ? " · soll laufen" : ""}</b><small>${sa.th_w != null ? `${fmt(sa.th_w / 1000, 1)} kW Wärme` : ""}</small></div>`,
      `<div><small>COP jetzt</small><b>${sa.cop != null ? fmt(sa.cop, 2) : "–"}</b><small>Modell bei ${A.aussen != null ? fmt(A.aussen, 1) + " °C" : "–"}: ${A.cop_modell_jetzt != null ? fmt(A.cop_modell_jetzt, 2) : "–"}</small></div>`,
      `<div><small>Für die Wärmepumpe freigehalten</small><b>${sa.reserve_w ? fmt(sa.reserve_w) + " W" : "–"}</b><small>so viel Überschuss bekommt der Miner nicht</small></div>`,
      `<div><small>Gemessene JAZ</small><b>${A.jaz && A.jaz["30"] ? fmt(A.jaz["30"].cop, 2) : "–"}</b><small>${A.jaz && A.jaz["30"] ? `30 Tage: ${fmt(A.jaz["30"].th)} kWh Wärme aus ${fmt(A.jaz["30"].el)} kWh Strom` : "noch keine Messung"}</small></div>`,
    ].join("");

    // Tage
    const pl = A.plan || [];
    this.$("sg-tage").innerHTML = pl
      .map((t, i) => {
        const w = t.code != null ? wmo(t.code, 1) : null;
        const kopf = `<div class="sg-kopf"><h3>${escapeHtml(tagName(t.datum, i))}</h3><span class="sg-wetter">${w ? w.icon + " " : ""}${t.tmin != null ? `${fmt(t.tmin)}…${fmt(t.tmax)} °C` : t.aussen != null ? `Ø ${fmt(t.aussen, 1)} °C` : ""}</span></div>`;
        const o = t.opt;
        if (!o) return `<section class="card sg-tag">${kopf}<p class="dim">${escapeHtml(t.fehlt || "Keine Daten")}</p></section>`;
        const art = t.modus_art || o.art;
        const a = ART[art] || ART.aus;
        const abw = art !== o.art ? `<small>Rechnung empfiehlt: ${escapeHtml((ART[o.art] || ART.aus)[1])}</small>` : `<small>${escapeHtml(a[2])}</small>`;
        const sumS = Math.max(0.01, o.x + o.y + o.e);
        const bar = (cls, val, txt) => (val > 0.05 ? `<div class="${cls}" style="flex:${val}" title="${txt}">${val / sumS > 0.14 ? txt : ""}</div>` : "");
        const sumQ = Math.max(0.01, o.q);
        const heatBar = (cls, val, txt) => (val > 0.05 ? `<div class="${cls}" style="flex:${val}" title="${txt}">${val / sumQ > 0.14 ? txt : ""}</div>` : "");
        const vgl = [t.nur_wp && ["nur Wärmepumpe", t.nur_wp.netto_eur], t.nur_miner && ["nur Miner", t.nur_miner.netto_eur]].filter(Boolean);
        return `<section class="card sg-tag">
          ${kopf}
          <div class="sg-empf ${art}"><span>${a[0]}</span><div>${escapeHtml(a[1])}${abw}</div></div>
          <div class="sg-kv">
            <span>☀️ PV-Prognose ${i === 0 ? "(Rest heute)" : ""}</span><b>${fmt(i === 0 ? t.pv_rest ?? t.pv : t.pv, 1)} kWh</b>
            <span>Überschuss (ohne Hausverbrauch)</span><b>${fmt(o.s + (t.auto_kwh || 0), 1)} kWh</b>
            ${t.auto_kwh ? `<span>🚗 davon zuerst ans E-Auto</span><b>${fmt(t.auto_kwh, 1)} kWh</b>` : ""}
            <span>🔥 Wärmebedarf ${i === 0 ? "(Rest heute)" : ""}</span><b>${fmt(o.q, 1)} kWh</b>
            <span>♨️ COP tagsüber / nachts</span><b>${fmt(o.cop, 1)} / ${fmt(o.cop_nacht, 1)}${o.cop_q === "gemessen" ? " ✓" : ""}</b>
          </div>
          <div><div class="sg-legende" style="margin-bottom:4px">Überschuss geht an</div>
            <div class="sg-bar">${bar("m", o.x, `⛏️ ${fmt(o.x, 1)}`)}${bar("w", o.y, `♨️ ${fmt(o.y, 1)}`)}${bar("e", o.e, `↗ ${fmt(o.e, 1)}`)}</div>
            <div class="sg-legende"><span><i style="background:#f08a24"></i>Miner ${fmt(o.x, 1)} kWh</span><span><i style="background:#1f88e5"></i>Wärmepumpe ${fmt(o.y, 1)} kWh</span>${o.e > 0.05 ? `<span><i style="background:#9aa0a6"></i>Einspeisung ${fmt(o.e, 1)} kWh</span>` : ""}</div></div>
          <div><div class="sg-legende" style="margin-bottom:4px">Wärme kommt von</div>
            <div class="sg-bar">${heatBar("m", o.waerme_miner, `⛏️ ${fmt(o.waerme_miner, 1)}`)}${heatBar("w", o.waerme_wp, `♨️ ${fmt(o.waerme_wp, 1)}`)}${heatBar("r", o.rest, `${fmt(o.rest, 1)}`)}</div>
            <div class="sg-legende"><span><i style="background:#f08a24"></i>Miner ${fmt(o.waerme_miner, 1)} kWh</span><span><i style="background:#1f88e5"></i>WP (Sonne) ${fmt(o.waerme_wp, 1)} kWh</span>${o.rest > 0.05 ? `<span><i style="background:#c2554d"></i>Rest: ${escapeHtml(o.rest_quelle)} ${fmt(o.rest, 1)} kWh</span>` : ""}</div></div>
          <div class="sg-kv sg-geld">
            ${o.x > 0.05 ? `<span>⛏️ Mining-Ertrag</span><b class="plus">${eur(o.mining_eur)}</b>` : ""}
            ${o.e > 0.05 ? `<span>↗ Einspeisung</span><b class="plus">${eur(o.einsp_eur)}</b>` : ""}
            ${o.rest > 0.05 ? `<span>🔥 Restwärme (${escapeHtml(o.rest_quelle)}, ${fmt(o.rest_ct, 1)} ct/kWh)</span><b class="minus">${eur(-o.rest_eur)}</b>` : ""}
            <span><b>Unterm Strich</b></span><b>${eur(o.netto_eur)}</b>
          </div>
          <div class="sg-vgl">Zum Vergleich: ${vgl.map(([n, x]) => `${n} <b class="${x < o.netto_eur - 0.05 ? "" : "gut"}">${eur(x)}</b>`).join(" · ")}${vgl.length && Math.max(...vgl.map((x) => x[1])) < o.netto_eur - 0.05 ? ` – die Mischung bringt <b class="gut">${fmt(o.netto_eur - Math.max(...vgl.map((x) => x[1])), 2)} €</b> mehr` : ""}</div>
        </section>`;
      })
      .join("");

    this.$("sg-extras").innerHTML = this._sgExtras(A, sa);
    this.$("sg-p48").innerHTML = this._sgP48(A.p48 || {});

    this.$("sg-hkb").innerHTML = this._sgHkb(A.berater || {});
    this.$("sg-rueck").innerHTML = this._sgRueck(A.rueckblick || {});
    if (!this._sgBerichtInit) {
      this._sgBerichtInit = true;
      this.$("sg-bericht").innerHTML = this._sgBerichtForm(A.monate || []);
      this.$("sg-sim").innerHTML = this._sgSimForm();
    }

    // Schwelle
    const modus = s.strat_modus || "auto";
    const empf = A.empf_kwh;
    const MB = [["auto", "🧮 Automatisch (empfohlen)"], ["schwelle", "🎚️ Eigene Schwelle"], ["wp", "♨️ Immer Wärmepumpe zuerst"], ["miner", "⛏️ Immer Miner zuerst"]];
    let schw = `<div class="sg-modus">${MB.map(([k, n]) => `<button class="ghost ${modus === k ? "on" : ""}" data-sg-modus="${k}">${n}</button>`).join("")}</div>`;
    schw += empf != null
      ? `<div class="sg-hinweis">💡 <b>Empfehlung:</b> Unter <b>${fmt(empf, 1)} kWh</b> PV-Prognose am Tag die <b>Wärmepumpe</b>, darüber zusätzlich den <b>Miner</b>. Gerechnet mit dem Wetter von ${pl[1] && pl[1].opt ? "morgen" : "heute"} – im Winter (mehr Wärmebedarf) liegt die Grenze höher, im Frühjahr niedriger.</div>`
      : `<div class="sg-hinweis">Für eine Empfehlung fehlen noch Wärmebedarf oder Außentemperatur.</div>`;
    if (modus === "schwelle")
      schw += `<div class="sg-schw-row"><span>Miner ab PV-Prognose</span><input type="number" min="0" step="1" data-k="sg-schw" value="${fmt(Number(s.strat_schwelle_kwh) || 12, 0)}"> kWh/Tag <button class="ghost" data-k="sg-schw-ok">Speichern</button>${empf != null ? `<button class="ghost" data-k="sg-schw-empf">Empfehlung übernehmen (${fmt(empf, 0)} kWh)</button>` : ""}</div>`;
    schw += this._sgKurve(A.kurve || [], empf, modus === "schwelle" ? Number(s.strat_schwelle_kwh) : null);
    schw += `<p class="dim small">Die Linien zeigen, was ein Tag mit dem Wetter von morgen unterm Strich bringt (Mining + Einspeisung − Kosten für die Restwärme) – je nach PV-Prognose. <span style="color:#2e9d57">Grün</span>: beste Aufteilung, <span style="color:#1f88e5">blau</span>: nur Wärmepumpe, <span style="color:#f08a24">orange</span>: nur Miner.</p>`;
    this.$("sg-schwelle").innerHTML = schw;

    // Preise
    const zeilen = [
      ["♨️ Wärmepumpe mit Sonnenstrom", "wp_pv", "entgangene Einspeisung ÷ COP"],
      ["⛏️ Miner mit Sonnenstrom", "miner_pv", "Einspeisung − Mining, ÷ 0,9"],
      ["♨️ Wärmepumpe mit Netzstrom", "wp_netz", "WP-Tarif ÷ COP nachts"],
      ["⛏️ Miner mit Netzstrom", "miner_netz", "Strompreis − Mining, ÷ 0,9"],
      ["🔥 Zusatzheizung", "kessel", ""],
    ];
    const tg = pl.filter((t) => t.opt);
    this.$("sg-preise").innerHTML = tg.length
      ? `<div class="table-wrap"><table class="sg-pt"><thead><tr><th>ct je kWh Wärme</th>${tg.map((t) => `<th>${escapeHtml(tagName(t.datum, t.i))}</th>`).join("")}</tr></thead><tbody>${zeilen
          .map(([n, k, erk]) => `<tr><td>${n === "🔥 Zusatzheizung" ? `🔥 ${escapeHtml(tg[0].opt.preise.kessel_name)}` : n}${erk ? `<div class="dim small">${erk}</div>` : ""}</td>${tg
            .map((t) => {
              const p = t.opt.preise;
              const best = Math.min(...["wp_pv", "miner_pv"].map((x) => p[x]));
              const bestN = Math.min(...["wp_netz", "miner_netz", "kessel"].map((x) => p[x]));
              const isBest = (k.endsWith("_pv") && p[k] === best) || (!k.endsWith("_pv") && p[k] === bestN);
              return `<td class="${isBest ? "best" : ""}">${fmt(p[k], 1)}</td>`;
            })
            .join("")}</tr>`)
          .join("")}</tbody></table></div><p class="dim small">Grün = am günstigsten (Sonnenstrom und Netz getrennt). Ein negativer Wert beim Miner heißt: Mining bringt mehr als die Einspeisung – die Wärme ist dann besser als geschenkt.</p>`
      : `<p class="dim">Noch keine Daten.</p>`;

    // COP
    const jz = A.jaz || {};
    const jzt = (k, n) => (jz[k] ? `<span>${n}</span><b>${fmt(jz[k].cop, 2)}</b>` : `<span>${n}</span><b>–</b>`);
    this.$("sg-cop").innerHTML = `${this._sgCopKurve(A.cop_kurve || [], A.aussen)}<div class="sg-kv">${jzt("7", "Gemessen 7 Tage")}${jzt("30", "Gemessen 30 Tage")}${jzt("365", "Gemessen 1 Jahr (JAZ)")}</div>
      <p class="dim small">Linie = Datenblatt bei ${fmt(Number(s.wp_vl_puffer) || 45)} °C Vorlauf, Punkte = selbst gemessen (aus Wärme ÷ Strom, nur im ruhigen Betrieb ab 10 min nach dem Start). Sobald genug gemessen ist, rechnet die Strategie mit den eigenen Werten.</p>`;

    // Angaben
    const sen = A.sensoren || {};
    const SN = [
      ["wp_leistung", "Stromaufnahme (W)", true],
      ["wp_vorlauf", "Vorlauf in den Puffer", false],
      ["wp_ruecklauf", "Rücklauf aus dem Puffer", false],
      ["wp_waerme", "Wärmeleistung (W) – oder Durchfluss", false],
      ["wp_durchfluss", "Durchfluss (l/min)", false],
      ["wp_strom_kwh", "Stromzähler (kWh)", false],
      ["wp_waerme_kwh", "Wärmemengenzähler (kWh)", false],
      ["wp_betrieb", "Betriebsmeldung", false],
      ["aussentemp", "Außentemperatur", true],
    ];
    const cop_ok = sen.wp_waerme || (sen.wp_durchfluss && sen.wp_vorlauf && sen.wp_ruecklauf) || sen.wp_waerme_kwh;
    const steu = s.wp_steuerung || "sg";
    const steuOk = steu === "keine" || (steu === "sg" ? sen.wp_sg1 : sen.wp_freigabe);
    this.$("sg-angaben").innerHTML = `${!cop_ok ? `<div class="sg-hinweis">Für den <b>gemessenen COP</b> fehlt die Wärme: entweder ein Sensor „Wärmeleistung“, ein Wärmemengenzähler oder Durchfluss + Vor- und Rücklauf. Bis dahin wird mit dem Datenblatt gerechnet.</div>` : ""}
      ${!steuOk ? `<div class="sg-hinweis">Zum Steuern fehlt ${steu === "sg" ? "der SG-Ready-Kontakt" : "der Freigabe-Schalter"} unter ⚙ Sensoren › Wärmequellen.</div>` : ""}
      <div class="sg-check">${SN.map(([k, n, pf]) => `<span>${sen[k] ? "✅" : pf ? "⚠️" : "➖"} ${n}</span><b>${sen[k] ? "zugeordnet" : pf ? "fehlt" : "optional"}</b>`).join("")}</div>
      <div class="sg-kv" style="margin-top:10px">
        <span>Heizleistung (A2/W35)</span><b>${fmt(Number(s.wp_nenn_kw) || 8, 1)} kW</b>
        <span>COP Datenblatt A2 / A7 (W35)</span><b>${fmt(Number(s.wp_cop_a2) || 3.8, 1)} / ${fmt(Number(s.wp_cop_a7) || 4.6, 1)}</b>
        <span>Vorlauf in den Puffer</span><b>${fmt(Number(s.wp_vl_puffer) || 45)} °C</b>
        <span>Stromaufnahme min / max</span><b>${fmt(Number(s.wp_el_min_kw) || 0.6, 1)} / ${fmt(Number(s.wp_el_max_kw) || 2.5, 1)} kW</b>
        <span>Einsatzgrenze</span><b>${fmt(Number(s.wp_grenze_aussen ?? -20))} °C</b>
        <span>Gesteuert über</span><b>${{ sg: "SG-Ready", schalter: "Freigabe-Schalter", keine: "nur Empfehlung" }[steu]}</b>
        <span>Miner-Leistung gesamt</span><b>${fmt(A.miner_kw, 1)} kW</b>
      </div>`;
  };

  P._sgExtras = function (A, sa) {
    const s = this._settings || {};
    const schalt = (k, an) => `<button class="ghost sg-schalt ${an ? "on" : ""}" data-sg-set="${k}" data-sg-val="${an ? 0 : 1}">${an ? "an" : "aus"}</button>`;
    const karte = (titel, k, an, body) => `<section class="card"><div class="sg-x-kopf"><h3>${titel}</h3>${k ? schalt(k, an) : ""}</div>${body}</section>`;
    const out = [];
    // 1 Günstige Stunden
    const n = A.netz || {};
    let b1;
    if (!n.dyn) b1 = `<p class="dim small">Braucht einen dynamischen Stromtarif (Tibber, aWATTar, EPEX …) unter ⚙ Strompreis.</p>`;
    else if (!n.an) b1 = `<p class="dim small">Die Wärme, die nicht aus der Sonne kommt, lädt die Wärmepumpe in den billigsten Stunden in den Puffer vor.</p>`;
    else if (!(n.stunden || []).length) b1 = `<div class="sg-x-big sg-x-ok">nicht nötig</div><p class="dim small">Die nächsten 24 h deckt die Sonne bzw. der Puffer.</p>`;
    else b1 = `<div class="sg-x-big">${n.stunden.length} Std. · Ø ${fmt(n.ct, 1)} ct</div><div class="sg-chips">${n.stunden.map((h) => `<span>${h} Uhr</span>`).join("")}</div><p class="dim small">${sa.netz ? "▶ lädt gerade." : "In diesen Stunden lädt die Wärmepumpe den Puffer mit Netzstrom vor."}</p>`;
    out.push(karte("💶 Günstige Stunden", n.dyn ? "strat_netz_billig" : null, n.an, b1));
    // 2 Überladen
    const u = A.ueber || {};
    const b2 = u.an
      ? `<div class="sg-x-big ${u.aktiv ? "sg-x-ok" : ""}">${u.aktiv ? "lädt über" : "bereit"}</div><p class="dim small">Ist der Puffer bei ${fmt(Number(s.wp_puffer_max) || 55)} °C „voll“ und scheint die Sonne noch, lädt die Wärmepumpe bis ${fmt(u.max)} °C weiter – Wärme für den Abend statt Einspeisung. Nur wenn der COP dabei noch ≥ 2 ist und es sich gegenüber dem Miner lohnt. ${s.wp_steuerung === "sg" || !s.wp_steuerung ? "Über SG-Ready Stufe 4" : ""}${u.soll ? " + Solltemperatur" : ""}.</p>`
      : `<p class="dim small">Bei Sonne den Puffer höher laden als normal (Wärmespeicher), damit die Wärmepumpe abends weniger läuft.</p>`;
    out.push(karte("🔋 Puffer überladen", "wp_ueberladen", u.an, b2));
    // 3 Warmwasser
    const w = A.ww || {};
    const TAG = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"];
    let b3 = `<div class="sg-x-big">${fmt(w.stunde)} Uhr</div><p class="dim small">beste Zeit heute (meiste Sonne, am wärmsten)</p>`;
    if (w.an && !w.rolle) b3 += `<div class="sg-hinweis">Dafür unter ⚙ Sensoren „Wärmepumpe Warmwasser einmal laden“ zuordnen.</div>`;
    if (w.an && w.rolle) b3 += `<p class="small">🚿 ${w.ww ? (w.ww === "nicht nötig" ? "Warmwasser warm genug – heute nicht nötig" : `heute um ${w.ww} geladen`) : "noch nicht geladen"}</p>`;
    if (w.legio_tag < 7) b3 += `<p class="small">🦠 Legionellen: ${TAG[w.legio_tag]}${w.legio ? ` – heute um ${w.legio} gestartet` : ""}${!w.legio_rolle ? " (Schalter fehlt)" : ""}</p>`;
    out.push(karte("🚿 Warmwasser zur besten Zeit", "wp_ww_beste", !!Number(s.wp_ww_beste), b3));
    // 4 Takt
    const t = A.takt || {};
    const viel = t.stunde > (t.max || 3);
    const b4 = `<div class="sg-x-big ${viel ? "sg-x-warn" : "sg-x-ok"}">${fmt(t.heute || 0)} Starts heute</div>
      <div class="sg-kv"><span>letzte Stunde</span><b class="${viel ? "sg-x-warn" : ""}">${fmt(t.stunde || 0)}</b><span>Ø Laufzeit</span><b>${t.lauf_min != null ? fmt(t.lauf_min) + " min" : "–"}</b><span>Kurzläufe (unter ${fmt(Number(s.wp_takt_kurz_min) || 10)} min)</span><b class="${t.kurz > 3 ? "sg-x-warn" : ""}">${fmt(t.kurz || 0)}</b></div>
      <p class="dim small">${Number(s.wp_takt_max) > 0 ? `Push ab ${fmt(Number(s.wp_takt_max))} Starts je Stunde.` : "Push ist aus."} Gut sind lange Läufe und wenige Starts.</p>`;
    out.push(karte("🔁 Takt-Wächter", null, false, b4));
    // 6/7 Reihenfolge + E-Auto
    const em = A.em || {};
    const NAME = { speicher: "🔋 Akku", miner: "⛏️ Miner", waermepumpe: "♨️ Wärmepumpe", kleinminer: "🎰 kleine Miner" };
    const autos = A.autos || [];
    const anz = (id) => NAME[id] || (autos.find((x) => x.id === id) ? `🚗 ${escapeHtml(autos.find((x) => x.id === id).name)}` : null);
    const rang = (em.rang || []).map(anz).filter(Boolean);
    let b6 = em.aktiv
      ? `<div class="sg-kette">${rang.map((r) => `<span class="p ${r.includes("Wärmepumpe") ? "wp" : r.includes("Miner") && !r.includes("kleine") ? "mi" : ""}">${r}</span>`).join("→")}</div><p class="dim small">${Number(s.strat_aktiv) && ["auto", "schwelle"].includes(s.strat_modus || "auto") ? "♨️ und ⛏️ tauscht die Strategie je Tag selbst. " : ""}Ändern unter ☀️ Solar › Energiemanager.</p>`
      : `<p class="dim small">Mit dem Energiemanager (☀️ Solar) legst du fest, wer den Überschuss zuerst bekommt: Akku, E-Auto, Wärmepumpe, Miner … – die Strategie hält sich daran.</p>`;
    autos.forEach((a) => {
      const MOD = { aus: "aus", sonne: "nur Sonne", sonne_min: "Sonne + Minimum", sofort: "sofort", ziel: "Ziel" };
      b6 += `<div class="sg-kv" style="margin-top:6px"><span><b>🚗 ${escapeHtml(a.name)}</b></span><b>${MOD[a.modus] || a.modus}</b>
        <span>Auto</span><b>${a.verbunden === false ? "nicht verbunden" : Number.isFinite(a.auto_soc) ? fmt(a.auto_soc) + " %" : a.verbunden ? "verbunden" : "–"}</b>
        ${a.fehlt_kwh ? `<span>fehlt bis zum Ziel</span><b>${fmt(a.fehlt_kwh, 1)} kWh</b>` : ""}
        <span>lädt</span><b>${a.an ? fmt(a.ist_w / 1000, 1) + " kW" + (a.amp ? ` (${fmt(a.amp)} A)` : "") : "nein"}</b></div>
        ${(a.netz_stunden || []).length ? `<div class="sg-chips" style="margin-top:4px">💶 ${a.netz_stunden.map((h) => `<span>${h} Uhr</span>`).join("")}</div>` : ""}`;
    });
    if (autos.some((a) => a.modus === "ziel")) b6 += `<p class="dim small">Ziel-Laden ${Number(s.em_ziel_billig ?? 1) ? "nutzt die günstigsten Stunden vor der Abfahrt" : "lädt zum spätestmöglichen Zeitpunkt"} – ${schalt("em_ziel_billig", !!Number(s.em_ziel_billig ?? 1))}</p>`;
    out.push(karte("🚗 Reihenfolge & E-Auto", null, false, b6));
    const v = A.vorsorge || {};
    const b7 = v.aktiv
      ? `<div class="sg-x-big sg-x-warn">aktiv</div><p class="small">${escapeHtml(v.aktiv.grund)} – Puffer wird vorher bis ${fmt(v.aktiv.ziel)} °C geladen.</p>`
      : `<div class="sg-x-big ${v.an ? "sg-x-ok" : ""}">${v.an ? "kein Kälteeinbruch" : "aus"}</div><p class="dim small">Kommt Frost unter ${fmt(v.grenze ?? -5)} °C, ein Temperatursturz oder ein Unwetter, wird der Puffer vorher mit Sonne oder günstigem Strom geladen – solange der COP noch gut ist.</p>`;
    out.push(karte("❄️ Kälte-Vorsorge", "kv_aktiv", !!v.an, b7));
    const g = A.gesundheit || {};
    let b8 = `<div class="sg-x-big ${(g.probleme || []).length ? "sg-x-warn" : "sg-x-ok"}">${(g.probleme || []).length ? "⚠️ Auffällig" : "✓ Unauffällig"}</div>`;
    b8 += `<div class="sg-kv"><span>Abtauungen heute</span><b class="${g.abtau_stunde > 3 ? "sg-x-warn" : ""}">${g.kann && g.kann.abtau ? `${fmt(g.abtau_heute || 0)}${g.abtau_kwh ? ` · ${fmt(g.abtau_kwh, 1)} kWh` : ""}${g.abtau_jetzt ? " · taut gerade ab" : ""}` : "– (Vor-/Rücklauf fehlt)"}</b>
      <span>Spreizung jetzt</span><b>${g.spreizung != null ? fmt(g.spreizung, 1) + " K" : "–"}</b></div>`;
    (g.probleme || []).forEach((x) => (b8 += `<p class="small sg-warn">⚠️ ${escapeHtml(x)}</p>`));
    if ((g.meldungen || []).length) b8 += `<details><summary class="small">Letzte Meldungen (${g.meldungen.length})</summary>${g.meldungen.map((m) => `<p class="dim small">${new Date(m.zeit * 1000).toLocaleString(h.locale(), { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" })} – ${escapeHtml(m.text)}</p>`).join("")}</details>`;
    b8 += `<p class="dim small">Prüft Abtauen, Spreizung, Vorlauf und COP gegenüber den gelernten Werten – Push, bevor etwas kaputt geht.</p>`;
    out.push(karte("🩺 Gesundheit", null, false, b8));
    return out.join("");
  };

  P._sgP48 = function (p) {
    const r = p.stunden || [];
    if (!r.length) return `<p class="dim">${escapeHtml(p.fehlt || "Noch keine Daten.")}</p>`;
    const W = 960, H = 250, L = 38, R = 38, T = 12, B = 46;
    const bw = (W - L - R) / r.length;
    const teile = [["miner", "#f08a24", "⛏️ Miner"], ["wp", "#1f88e5", "♨️ WP (Sonne)"], ["wp_netz", "#0b4f8a", "♨️ WP (Netz)"], ["akku", "#2e9d57", "🔋 Akku laden"], ["auto", "#9b59b6", "🚗 E-Auto"], ["einsp", "#b8bcc3", "↗ Einspeisung"]];
    const ymax = Math.max(1, ...r.map((x) => Math.max(x.pv, teile.reduce((a, [k]) => a + Math.max(0, x[k]), 0))));
    const Y = (v) => T + (1 - v / ymax) * (H - T - B);
    const preise = r.map((x) => x.preis);
    const pmin = Math.min(...preise), pmax = Math.max(...preise);
    let g = "";
    for (let i = 0; i <= 4; i++) {
      const v = (ymax * i) / 4;
      g += `<line class="ax" x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" style="opacity:.35"/><text x="${L - 4}" y="${Y(v) + 4}" text-anchor="end">${fmt(v, 1)}</text>`;
    }
    r.forEach((x, i) => {
      const x0 = L + i * bw;
      let y = Y(0);
      teile.forEach(([k, farbe, n]) => {
        const v = Math.max(0, x[k]);
        if (v < 0.01) return;
        const hgt = Y(0) - Y(v);
        y -= hgt;
        g += `<rect x="${x0 + 1}" y="${y}" width="${Math.max(1, bw - 2)}" height="${hgt}" fill="${farbe}"><title>${x.t.slice(11, 16)} – ${n}: ${fmt(v, 2)} kWh</title></rect>`;
      });
      // Preisstreifen
      const f = pmax > pmin ? (x.preis - pmin) / (pmax - pmin) : 0.5;
      g += `<rect x="${x0 + 1}" y="${H - B + 22}" width="${Math.max(1, bw - 2)}" height="8" rx="2" fill="hsl(${120 - 120 * f},60%,50%)"${x.geschaetzt ? ' fill-opacity=".4" stroke="#888" stroke-dasharray="2 2" stroke-width=".8"' : ""}><title>${x.t.slice(11, 16)} · ${fmt(x.preis, 1)} ct/kWh${x.geschaetzt ? " (geschätzt aus gelerntem Muster)" : ""} · Haus ${fmt(x.haus, 2)} kW</title></rect>`;
      if (x.h % 6 === 0) g += `<text x="${x0 + bw / 2}" y="${H - B + 14}" text-anchor="middle">${String(x.h).padStart(2, "0")}</text>`;
      if (x.h === 0 && i > 0) g += `<line class="ax" x1="${x0}" x2="${x0}" y1="${T}" y2="${H - B + 30}" style="opacity:.8"/>`;
    });
    // PV-Linie + Puffer (rechte Achse %)
    g += `<path d="${r.map((x, i) => `${i ? "L" : "M"}${(L + i * bw + bw / 2).toFixed(1)},${Y(x.pv).toFixed(1)}`).join("")}" fill="none" stroke="#f5b400" stroke-width="2.5"/>`;
    const YP = (v) => T + (1 - v / 100) * (H - T - B);
    g += `<path d="${r.map((x, i) => `${i ? "L" : "M"}${(L + i * bw + bw / 2).toFixed(1)},${YP(x.puffer).toFixed(1)}`).join("")}" fill="none" stroke="#d0453c" stroke-width="2" stroke-dasharray="5 4"/>`;
    [0, 50, 100].forEach((v) => (g += `<text x="${W - R + 4}" y="${YP(v) + 4}" fill="#d0453c">${v}%</text>`));
    g += `<text x="${L}" y="${H - 2}">Preis</text><text x="${L - 4}" y="${T - 2}" text-anchor="end">kWh</text>`;
    const z = p.summe24 || {};
    const leg = [...teile.map(([, f, n]) => `<span><i style="background:${f}"></i>${n}</span>`), `<span><i style="background:#f5b400"></i>PV-Prognose</span>`, `<span><i style="background:#d0453c"></i>Puffer %</span>`].join("");
    return `<div class="sg-sum">
        <div><small>Nächste 24 h: PV</small><b>${fmt(z.pv, 1)} kWh</b></div>
        <div><small>⛏️ Miner / ♨️ WP (Sonne)</small><b>${fmt(z.miner, 1)} / ${fmt(z.wp, 1)} kWh</b></div>
        <div><small>♨️ WP mit Netzstrom</small><b>${fmt(z.wp_netz, 1)} kWh</b></div>
        <div><small>🔋 Akku / 🚗 Auto</small><b>${fmt(z.akku, 1)} / ${fmt(z.auto, 1)} kWh</b></div>
        <div><small>Einspeisung / Bezug</small><b>${fmt(z.einsp, 1)} / ${fmt(z.bezug, 1)} kWh</b><small>${fmt(z.einsp_eur, 2)} € / ${fmt(z.bezug_eur, 2)} €</small></div>
        ${z.fehlt_th > 0.5 ? `<div><small>Wärme fehlt (Zusatzheizung)</small><b class="sg-x-warn">${fmt(z.fehlt_th, 1)} kWh</b></div>` : ""}
      </div>
      <svg viewBox="0 0 ${W} ${H}" class="sg-svg">${g}</svg>
      <div class="sg-legende">${leg}</div>
      <p class="dim small">Je Stunde wird der erwartete Überschuss in der Reihenfolge des Energiemanagers verteilt; Wärmepumpe und Miner wie die Tages-Strategie. Der Puffer (${fmt(p.kap_kwh, 0)} kWh nutzbar) wird mitgerechnet – fehlt Wärme, lädt die Wärmepumpe in den günstigsten Stunden davor mit Netzstrom vor${p.dyn ? "" : " (ohne dynamischen Tarif: zu jeder Stunde gleich teuer)"}. Wird alle 15 min neu gerechnet.${p.geschaetzt ? " Blasse Preisfelder: noch kein Börsenpreis – geschätzt aus dem gelernten Wochenmuster." : ""}${p.haus_gelernt > 0.5 ? " Hausverbrauch je Stunde: gelernt." : ""}</p>`;
  };

  P._sgHkb = function (b) {
    const s = this._settings || {};
    if (!b.kurve) return `<p class="dim">${escapeHtml(b.hinweis || "Noch keine Daten.")}</p><p class="dim small">Gesammelt: ${fmt(b.n || 0)} Werte${b.n_raum ? `, davon ${fmt(b.n_raum)} mit Raumtemperaturen` : ""}. Braucht den Heizkreis-Vorlauf und am besten die Räume (Seite „Räume“).</p>`;
    let o = "";
    if (b.kurve_neu) {
      const d = b.bins.filter((x) => x.vl_neu != null);
      const senk = d.length ? d.reduce((a, x) => a + (x.vl - x.vl_neu), 0) / d.length : 0;
      o += `<div class="sg-sum">
        <div><small>Vorlauf ${senk >= 0 ? "senkbar um" : "zu niedrig um"}</small><b class="${senk >= 0 ? "sg-x-ok" : "sg-x-warn"}">${fmt(Math.abs(senk), 1)} K</b></div>
        <div><small>COP besser um</small><b>${b.cop_plus_pct != null ? (b.cop_plus_pct >= 0 ? "+" : "") + fmt(b.cop_plus_pct, 1) + " %" : "–"}</b></div>
        <div><small>Ersparnis</small><b>${b.eur_jahr != null ? "≈ " + fmt(b.eur_jahr) + " €/Jahr" : "–"}</b></div>
        <div><small>Steigung jetzt → neu</small><b>${b.steigung ? `${fmt(-b.steigung[0], 2)} → ${fmt(-b.steigung[1], 2)}` : "–"}</b></div></div>`;
      o += senk >= 0.5
        ? `<div class="sg-hinweis">💡 Die Räume sind meist wärmer als gewünscht. Heizkurve der Heizung um etwa <b>${fmt(senk, 0)} K</b> absenken (Niveau/Parallelverschiebung)${Math.abs(b.steigung[0] - b.steigung[1]) >= 0.05 ? ` und die Steigung auf <b>${fmt(-b.steigung[1], 2)}</b>` : ""}. Danach ein paar Tage beobachten. Thermostatventile dabei möglichst weit offen lassen.</div>`
        : senk <= -0.5
          ? `<div class="sg-hinweis">⚠️ Der kälteste Raum erreicht sein Soll oft nicht – Heizkurve etwas anheben oder Heizkörper/Ventil in diesem Raum prüfen.</div>`
          : `<div class="sg-hinweis">✓ Die Heizkurve passt – der Vorlauf ist so niedrig wie möglich.</div>`;
    }
    o += `<div class="table-wrap"><table class="sg-tab"><thead><tr><th>Außen</th><th>Vorlauf jetzt</th><th>empfohlen</th><th>kältester Raum</th><th>Werte</th></tr></thead><tbody>${b.bins
      .map((x) => `<tr><td>${fmt(x.aussen)} °C</td><td>${fmt(x.vl, 1)} °C</td><td class="${x.vl_neu != null && x.vl_neu < x.vl - 0.5 ? "gut" : x.vl_neu != null && x.vl_neu > x.vl + 0.5 ? "schlecht" : ""}">${x.vl_neu != null ? fmt(x.vl_neu, 1) + " °C" : "–"}</td><td>${x.kalt != null ? `${escapeHtml(x.raum || "")} ${x.kalt >= 0 ? "+" : ""}${fmt(x.kalt, 1)} K` : "–"}</td><td>${fmt(x.n)}</td></tr>`)
      .join("")}</tbody></table></div>`;
    if (b.puffer) {
      const pf = b.puffer;
      const mehr = pf.noetig > pf.eingestellt + 0.5;
      o += `<div class="sg-hinweis" style="margin-top:10px">♨️ <b>Puffer nur so warm wie nötig:</b> ${mehr ? `Heute braucht die Heizung <b>${fmt(pf.noetig)} °C</b> im Puffer – mehr als die eingestellten ${fmt(pf.eingestellt)} °C (kältester Wert der nächsten 24 h). Ohne Anpassung muss der Miner oder die Zusatzheizung nachhelfen.` : `Heute reichen <b>${fmt(pf.noetig)} °C</b> (Heizkurve beim kältesten Wert der nächsten 24 h + 3 K), eingestellt sind ${fmt(pf.eingestellt)} °C${pf.cop_plus_pct > 0.5 ? ` – das wären <b>+${fmt(pf.cop_plus_pct, 1)} % COP</b>` : ""}.`}
        <div style="margin-top:6px">Automatisch anpassen ${`<button class="ghost sg-schalt ${pf.auto ? "on" : ""}" data-sg-set="wp_vl_auto" data-sg-val="${pf.auto ? 0 : 1}">${pf.auto ? "an" : "aus"}</button>`} <span class="dim small">(braucht „Wärmepumpe Solltemperatur“ unter ⚙ Sensoren${s.wp_soll ? "" : ""})</span></div></div>`;
    }
    o += `<p class="dim small">Alle 30 min bei laufender Heizung: Außentemperatur, Heizkreis-Vorlauf und wie weit der kälteste Raum über/unter seinem Soll liegt (${fmt(b.n || 0)} Werte). Je K Raumtemperatur ≈ ${fmt(b.k, 1)} K Vorlauf (${b.k < 2 ? "Fußbodenheizung" : "Heizkörper"}). Jedes Grad weniger Vorlauf ≈ 2 % besserer COP.</p>`;
    return o;
  };

  P._sgRueck = function (r) {
    const t = r.tage || [];
    if (!t.length) return `<p class="dim">Ab morgen: Jeden Tag wird verglichen, was geplant war und was tatsächlich passiert ist – und was „nur Wärmepumpe“ oder „nur Miner“ gebracht hätten.</p>`;
    const ART = { wp: "♨️", miner: "⛏️", beide: "⛏️♨️", aus: "☁️" };
    let o = `<div class="sg-sum">${["7", "30"]
      .filter((k) => r.summe && r.summe[k] && (k === "7" || !r.summe["7"] || r.summe[k].tage > r.summe["7"].tage))
      .map((k) => {
        const z = r.summe[k];
        const vs = Math.max(z.nur_wp, z.nur_miner);
        const d = z.ist - vs;
        return `<div><small>Letzte ${fmt(z.tage)} Tage</small><b class="${d >= 0 ? "sg-x-ok" : "sg-x-warn"}">${d >= 0 ? "+" : "−"}${fmt(Math.abs(d), 2)} €</b><small>gegenüber der besseren festen Regel (nur WP ${fmt(z.nur_wp, 2)} € · nur Miner ${fmt(z.nur_miner, 2)} €)</small></div>`;
      })
      .join("")}</div>`;
    o += `<div class="table-wrap"><table class="sg-tab"><thead><tr><th>Tag</th><th>Plan</th><th>Außen</th><th>PV Plan/Ist</th><th>Überschuss</th><th>⛏️ / ♨️ kWh</th><th>Einsp.</th><th>Wärme Sonne</th><th>COP</th><th>Ergebnis</th><th>nur ♨️</th><th>nur ⛏️</th></tr></thead><tbody>${t
      .map((x) => {
        const best = Math.max(x.nur_wp, x.nur_miner);
        return `<tr><td>${x.heute ? "heute" : new Date(x.datum + "T12:00").toLocaleDateString(h.locale(), { weekday: "short", day: "2-digit", month: "2-digit" })}</td><td>${ART[x.art] || "–"}</td><td>${x.aussen != null ? fmt(x.aussen, 1) + "°" : "–"}</td><td>${x.plan_pv != null ? fmt(x.plan_pv, 0) : "–"} / ${x.pv != null ? fmt(x.pv, 0) : "–"}</td><td>${fmt(x.s, 1)}</td><td>${fmt(x.mi_pv, 1)} / ${fmt(x.wp_pv, 1)}</td><td>${fmt(x.einsp, 1)}</td><td>${fmt(x.waerme_pv, 1)}</td><td>${fmt(x.cop, 1)}</td><td class="${x.ist >= best - 0.01 ? "gut" : "schlecht"}">${eur(x.ist)}</td><td>${eur(x.nur_wp)}</td><td>${eur(x.nur_miner)}</td></tr>`;
      })
      .join("")}</tbody></table></div>
      <p class="dim small">Ergebnis = Mining-Ertrag + Einspeisung − Kosten der Wärme, die nicht aus der Sonne kam. „nur ♨️/⛏️“ rechnet denselben Tag mit derselben Sonne, nur mit fester Regel. Grün = die Strategie war mindestens so gut.</p>`;
    return o;
  };

  P._sgBerichtForm = function (monate) {
    const namen = (m) => new Date(m + "-15T12:00").toLocaleDateString(h.locale(), { month: "long", year: "numeric" });
    const jahre = [...new Set(monate.map((m) => m.slice(0, 4)))];
    const opts = [...monate.map((m) => `<option value="${m}">${namen(m)}</option>`), ...jahre.map((j) => `<option value="${j}">Jahr ${j}</option>`)].join("");
    return monate.length
      ? `<div class="sg-form"><span>Zeitraum</span><select data-k="sg-ber-z">${opts}</select></div>
        <div class="ed-actions static"><button class="primary" data-k="sg-ber-go">📄 Bericht öffnen / als PDF</button></div>
        <p class="dim small">Öffnet den Bericht in einem neuen Fenster – dort „Drucken“ und „Als PDF speichern“ wählen. Am Monatsende kommt eine Push-Nachricht mit der Zusammenfassung.</p>`
      : `<p class="dim">Noch keine Daten – ab heute wird jeder Tag gezählt.</p>`;
  };

  P._sgSimForm = function () {
    const s = this._settings || {};
    const f = (k, label, wert, step, einheit = "") => `<span>${label}</span><span><input type="number" step="${step}" data-sim="${k}" value="${wert}"> ${einheit}</span>`;
    return `<p class="dim small">Rechnet mit deinen echten Tagen (Außentemperatur und PV-Erzeugung aus der Home-Assistant-Statistik, bis 1 Jahr zurück) nach, was eine Änderung gebracht hätte.</p>
      <div class="sg-form">
        ${f("pv_prozent", "PV-Anlage größer/kleiner", 0, 10, "%")}
        ${f("miner_anzahl", "Anzahl große Miner", this._minerN ? this._minerN() : 1, 1)}
        ${f("puffer_liter", "Puffer (Liter)", Number(s.puffer_liter) || 1000, 100, "l")}
        ${f("wp_cop_a2", "Andere Wärmepumpe: COP A2/W35", Number(s.wp_cop_a2) || 3.8, 0.1)}
        ${f("wp_cop_a7", "… COP A7/W35", Number(s.wp_cop_a7) || 4.6, 0.1)}
        ${f("einsp_ct", "Einspeisevergütung", fmt((Number(s.einspeiseverguetung) || 0.08) * 100, 1).replace(",", "."), 0.1, "ct")}
        ${f("invest", "Kosten der Änderung (optional)", "", 100, "€")}
        <span>Ohne Wärmepumpe rechnen</span><span><input type="checkbox" data-sim="ohne_wp"></span>
      </div>
      <div class="ed-actions static"><button class="primary" data-k="sg-sim-go">Durchrechnen</button><span class="ed-msg" data-k="sg-sim-msg"></span></div>
      <div data-k="sg-sim-erg"></div>`;
  };

  P._sgSimLaufen = async function () {
    const s = this._settings || {};
    const v = {};
    const n = (k) => {
      const e = this.shadowRoot.querySelector(`[data-sim="${k}"]`);
      return e && e.value !== "" ? Number(e.value) : null;
    };
    if (n("pv_prozent")) v.pv_faktor = 1 + n("pv_prozent") / 100;
    if (n("miner_anzahl") != null && n("miner_anzahl") !== (this._minerN ? this._minerN() : 1)) v.miner_anzahl = n("miner_anzahl");
    if (n("puffer_liter") != null && n("puffer_liter") !== (Number(s.puffer_liter) || 1000)) v.puffer_liter = n("puffer_liter");
    if (n("wp_cop_a2") != null && Math.abs(n("wp_cop_a2") - (Number(s.wp_cop_a2) || 3.8)) > 0.01) v.wp_cop_a2 = n("wp_cop_a2");
    if (n("wp_cop_a7") != null && Math.abs(n("wp_cop_a7") - (Number(s.wp_cop_a7) || 4.6)) > 0.01) v.wp_cop_a7 = n("wp_cop_a7");
    if (n("einsp_ct") != null && Math.abs(n("einsp_ct") - (Number(s.einspeiseverguetung) || 0.08) * 100) > 0.01) v.einsp_ct = n("einsp_ct");
    if (n("invest")) v.invest = n("invest");
    if (this.shadowRoot.querySelector('[data-sim="ohne_wp"]').checked) v.ohne_wp = true;
    this.$("sg-sim-msg").textContent = "Rechnet …";
    try {
      const r = (await this._hass.callWS({ type: "s21_heizung/strategie", aktion: "sim", variante: v })).sim;
      this.$("sg-sim-msg").textContent = "";
      if (r.fehler) return (this.$("sg-sim-erg").innerHTML = `<p class="dim">${escapeHtml(r.fehler)}</p>`);
      const z = (k, n, e, d = 0) => `<tr><td>${n}</td><td>${fmt(r.basis[k], d)} ${e}</td><td>${fmt(r.variante[k], d)} ${e}</td><td class="${(r.variante[k] - r.basis[k]) * (k === "rest" || k === "rest_eur" ? -1 : 1) > 0 ? "gut" : ""}">${r.variante[k] - r.basis[k] >= 0 ? "+" : "−"}${fmt(Math.abs(r.variante[k] - r.basis[k]), d)} ${e}</td></tr>`;
      const fmtD = (d) => new Date(d + "T12:00").toLocaleDateString(h.locale());
      this.$("sg-sim-erg").innerHTML = `<div class="sg-sum"><div><small>${r.diff_jahr != null ? "Pro Jahr" : `${fmt(r.tage)} Tage`}</small><b class="${r.diff >= 0 ? "sg-x-ok" : "sg-x-warn"}">${(r.diff_jahr ?? r.diff) >= 0 ? "+" : "−"}${fmt(Math.abs(r.diff_jahr ?? r.diff), r.diff_jahr != null ? 0 : 2)} €</b></div>${r.amortisation ? `<div><small>Hat sich bezahlt gemacht nach</small><b>${fmt(r.amortisation, 1)} Jahren</b></div>` : ""}</div>
        <div class="table-wrap"><table class="sg-tab"><thead><tr><th></th><th>wie jetzt</th><th>geändert</th><th>Unterschied</th></tr></thead><tbody>
        ${z("netto", "Unterm Strich", "€", 2)}${z("mining", "Mining-Ertrag", "€", 2)}${z("waerme_pv", "Wärme aus Sonne", "kWh")}${z("rest", "Rest-Wärme (zukaufen)", "kWh")}${z("rest_eur", "… kostet", "€", 2)}${z("einsp", "Einspeisung", "kWh")}
        </tbody></table></div>
        <p class="dim small">${fmt(r.tage)} Tage (${fmtD(r.von)} – ${fmtD(r.bis)}, ${escapeHtml(r.quelle)}).${r.diff_jahr == null ? " Hochrechnung aufs Jahr erst mit einem ganzen Jahr Daten – Winter und Sommer unterscheiden sich zu stark." : ""}</p>`;
    } catch (e) {
      this.$("sg-sim-msg").textContent = e.message || String(e);
    }
  };

  P._sgBerichtOeffnen = async function () {
    const z = this.$("sg-ber-z").value;
    const w = window.open("", "_blank");
    if (!w) return alert("Bitte Pop-ups für Home Assistant erlauben.");
    w.document.write("<p style='font-family:sans-serif'>Bericht wird erstellt …</p>");
    try {
      const r = await this._hass.callWS({ type: "s21_heizung/strategie", aktion: "bericht", zeitraum: z });
      w.document.open();
      w.document.write(this._sgBerichtHtml(r.bericht, z));
      w.document.close();
      setTimeout(() => w.print(), 600);
    } catch (e) {
      w.document.body.innerHTML = `<p>${escapeHtml(e.message || String(e))}</p>`;
    }
  };

  P._sgBerichtHtml = function (b, z) {
    const titel = z.length === 4 ? `Jahr ${z}` : new Date(z + "-15T12:00").toLocaleDateString(h.locale(), { month: "long", year: "numeric" });
    const kv = (n, v) => `<tr><td>${n}</td><td>${v}</td></tr>`;
    const max = Math.max(1, ...b.tage_liste.map((t) => t.th + t.mi * 0.9));
    const balken = b.tage_liste
      .map((t) => `<div class="bar" title="${t.datum}"><div class="wp" style="height:${(t.th / max) * 100}%"></div><div class="mi" style="height:${((t.mi * 0.9) / max) * 100}%"></div><span>${t.datum.slice(8, 10)}</span></div>`)
      .join("");
    return `<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>Hauszentrale – Bericht ${titel}</title><style>
      body{font-family:-apple-system,Segoe UI,Roboto,sans-serif;color:#222;margin:32px;max-width:900px}
      h1{margin:0 0 4px;font-size:26px} .sub{color:#666;margin-bottom:22px}
      .k{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:14px 0 22px}
      .k div{border:1px solid #ddd;border-radius:10px;padding:10px} .k small{color:#666;display:block;font-size:12px} .k b{font-size:20px}
      h2{font-size:16px;border-bottom:2px solid #f08a24;padding-bottom:4px;margin-top:26px}
      table{border-collapse:collapse;width:100%;font-size:13px} td{padding:5px 6px;border-bottom:1px solid #eee} td:last-child{text-align:right;font-weight:600}
      .chart{display:flex;align-items:flex-end;gap:2px;height:160px;border-bottom:1px solid #ccc;margin-top:10px}
      .bar{flex:1;display:flex;flex-direction:column-reverse;height:100%;position:relative} .bar span{position:absolute;bottom:-16px;font-size:9px;color:#888;width:100%;text-align:center}
      .wp{background:#1f88e5} .mi{background:#f08a24} .leg{font-size:12px;color:#666;margin-top:22px} .leg i{display:inline-block;width:10px;height:10px;margin:0 4px 0 12px;vertical-align:-1px}
      .fuss{margin-top:30px;font-size:11px;color:#888}
      @media print{body{margin:12mm} .k div{break-inside:avoid}}
    </style></head><body>
      <h1>⚡ Hauszentrale – ${escapeHtml(titel)}</h1><div class="sub">${fmt(b.tage)} Tage${b.aussen != null ? ` · Ø Außentemperatur ${fmt(b.aussen, 1)} °C` : ""} · erstellt am ${new Date().toLocaleDateString(h.locale())}</div>
      <div class="k">
        <div><small>Wärme gesamt</small><b>${fmt(b.waerme)} kWh</b></div>
        <div><small>davon aus Sonne</small><b>${fmt(b.waerme_pv)} kWh</b></div>
        <div><small>Ersparnis ggü. ${escapeHtml(b.kessel)}</small><b>≈ ${fmt(b.ersparnis_eur)} €</b></div>
        <div><small>CO₂ vermieden</small><b>≈ ${fmt(b.co2_kg)} kg</b></div>
      </div>
      <h2>Wärme je Tag</h2><div class="chart">${balken}</div>
      <div class="leg"><i style="background:#1f88e5"></i>Wärmepumpe <i style="background:#f08a24"></i>Miner</div>
      <h2>Wärmepumpe</h2><table>
        ${kv("Wärme erzeugt", fmt(b.th) + " kWh")}${kv("Strom verbraucht", fmt(b.el) + " kWh")}${kv(z.length === 4 ? "Jahresarbeitszahl (gemessen)" : "Arbeitszahl (gemessen)", b.jaz != null ? fmt(b.jaz, 2) : "–")}
        ${kv("davon mit Sonnenstrom", fmt(b.wp_pv_el, 1) + " kWh Strom → " + fmt(b.wp_pv_th) + " kWh Wärme")}${kv("Starts / Ø Laufzeit", fmt(b.starts) + (b.starts ? ` / ${fmt(b.lauf_min / b.starts)} min` : ""))}${kv("Abtauungen", fmt(b.abtau_n) + (b.abtau_kwh ? ` (${fmt(b.abtau_kwh, 1)} kWh)` : ""))}
      </table>
      <h2>Miner</h2><table>
        ${kv("Strom", fmt(b.mi_kwh) + " kWh")}${kv("davon aus Sonne", fmt(b.mi_pv) + " kWh")}${kv("Wärme", fmt(b.miner_waerme) + " kWh")}${kv("Mining-Ertrag", fmt(b.mining_eur, 2) + " €")}
      </table>
      <h2>Strom & Geld</h2><table>
        ${b.pv_kwh ? kv("PV-Erzeugung", fmt(b.pv_kwh) + " kWh") : ""}${kv("Einspeisung", `${fmt(b.einsp)} kWh (${fmt(b.einsp_eur, 2)} €)`)}${kv("Netzbezug für Wärme", fmt(b.netz_eur, 2) + " €")}
        ${kv(`Die Wärme hätte mit ${escapeHtml(b.kessel)} gekostet`, fmt(b.kessel_eur, 2) + " €")}${kv("Ersparnis (inkl. Mining, abzüglich Netzstrom und entgangener Einspeisung)", "≈ " + fmt(b.ersparnis_eur, 2) + " €")}
      </table>
      <div class="fuss">Werte gemessen von der Hauszentrale (Home Assistant). CO₂: ${escapeHtml(b.kessel)} ≈ 0,31 kg/kWh Wärme, Netzstrom ≈ 0,38 kg/kWh. Mining-Ertrag aus dem jeweiligen Ertrag je kWh.</div>
    </body></html>`;
  };

  P._sgKurve = function (k, empf, eigen) {
    if (!k.length) return "";
    const W = 560, H = 200, L = 46, R = 10, T = 10, B = 28;
    const xs = k.map((p) => p.pv);
    const ys = k.flatMap((p) => [p.opt, p.wp, p.miner].filter((v) => v != null));
    const x0 = Math.min(...xs), x1 = Math.max(...xs);
    let y0 = Math.min(...ys), y1 = Math.max(...ys);
    if (y1 - y0 < 1) y1 = y0 + 1;
    const X = (v) => L + ((v - x0) / Math.max(1e-6, x1 - x0)) * (W - L - R);
    const Y = (v) => T + (1 - (v - y0) / (y1 - y0)) * (H - T - B);
    const line = (key, cls) => `<path class="${cls}" d="${k.filter((p) => p[key] != null).map((p, i) => `${i ? "L" : "M"}${X(p.pv).toFixed(1)},${Y(p[key]).toFixed(1)}`).join("")}"/>`;
    let g = `<line class="ax" x1="${L}" x2="${W - R}" y1="${Y(0)}" y2="${Y(0)}"/>`;
    for (let i = 0; i <= 4; i++) {
      const v = y0 + ((y1 - y0) * i) / 4;
      g += `<line class="ax" x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" style="opacity:.4"/><text x="${L - 6}" y="${Y(v) + 4}" text-anchor="end">${fmt(v, y1 - y0 < 8 ? 1 : 0)} €</text>`;
    }
    for (let i = 0; i <= 5; i++) {
      const v = x0 + ((x1 - x0) * i) / 5;
      g += `<text x="${X(v)}" y="${H - 8}" text-anchor="middle">${fmt(v, 0)} kWh</text>`;
    }
    if (empf != null) g += `<line class="mark" x1="${X(empf)}" x2="${X(empf)}" y1="${T}" y2="${H - B}"/><text x="${X(empf) + 4}" y="${T + 10}" fill="#2e9d57">Empfehlung ${fmt(empf, 0)} kWh</text>`;
    if (eigen != null && eigen >= x0 && eigen <= x1) g += `<line class="mark2" x1="${X(eigen)}" x2="${X(eigen)}" y1="${T}" y2="${H - B}"/><text x="${X(eigen) + 4}" y="${T + 24}" fill="#c2554d">deine ${fmt(eigen, 0)} kWh</text>`;
    return `<svg viewBox="0 0 ${W} ${H}" class="sg-svg">${g}${line("wp", "l-wp")}${line("miner", "l-mi")}${line("opt", "l-opt")}</svg>`;
  };

  /* ---------- Saison-Assistent ---------- */
  P._sgSaison = function (z) {
    const offen = (z.offen || []);
    if (!z.an || !offen.length) return "";
    const titel = z.richtung === "winter" ? "🍂 Die Heizsaison beginnt" : "🌱 Die Heizsaison endet";
    return `<section class="card sz-card">
      <div class="card-head"><h3>${titel}</h3><span class="dim small">${escapeHtml(z.grund || "")}</span></div>
      ${offen.map((v) => `<div class="sz-v"><span>${escapeHtml(v.text)}</span><span class="knoepfe">${v.nur_hinweis ? `<button class="ghost small" data-sz-key="${escapeHtml(v.key)}" data-sz-ok="0">✓ Erledigt</button>` : `<button class="primary small" data-sz-key="${escapeHtml(v.key)}" data-sz-ok="1">Übernehmen</button><button class="ghost small" data-sz-key="${escapeHtml(v.key)}" data-sz-ok="0">Nein danke</button>`}</span></div>`).join("")}
    </section>`;
  };

  /* ---------- Lernen: Hausverbrauch, Strompreis, Normalzustand, Strategie ---------- */
  P._sgKi = function (k) {
    if (!k.haus) return `<p class="dim">Noch keine Daten.</p>`;
    const fort = (v) => `<div class="ki-fort"><i style="width:${Math.round(Math.min(1, v || 0) * 100)}%"></i></div>`;
    const prof = k.haus.profil || [];
    const werte = prof.flat().filter((v) => v != null);
    const vmax = Math.max(0.3, ...werte);
    const tage = k.haus.tage || ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"];
    let hm = `<div class="l"></div>` + Array.from({ length: 24 }, (_, h) => `<div class="h">${h % 3 === 0 ? h : ""}</div>`).join("");
    prof.forEach((zeile, wd) => {
      hm += `<div class="l">${escapeHtml(tage[wd] || "")}</div>` + zeile.map((v, h) => (v == null ? `<div style="background:rgba(127,127,127,.1)" title="${tage[wd]} ${h} Uhr: noch nicht gelernt"></div>` : `<div style="background:rgba(240,138,36,${(0.12 + 0.88 * v / vmax).toFixed(2)})" title="${tage[wd]} ${h} Uhr: ${fmt(v, 2)} kW"></div>`)).join("");
    });
    const sl = k.sl || {};
    const nm = k.normal || {};
    const auff = nm.auffaellig || [];
    const nGel = Object.values(nm.gelernt || {}).reduce((a, l) => a + l.length, 0);
    const biasTxt = (b) => (b > 0 ? "Wärmepumpe etwas bevorzugen" : b < 0 ? "Miner etwas bevorzugen" : "neutral");
    const arme = (sl.arme || []).map((a) => `<span>${escapeHtml(biasTxt(a.bias))}</span><b>${a.n ? `${a.n} Tage · Ø ${a.mittel >= 0 ? "+" : "−"}${fmt(Math.abs(a.mittel), 2)} €` : "noch nicht probiert"}${a.bias === sl.bias ? " ◀ heute" : ""}</b>`).join("");
    return `
      ${auff.length ? `<div class="ki-warn">📉 <b>Ungewöhnlich:</b> ${auff.map((a) => `${escapeHtml(a.text)} ${a.pct > 0 ? "+" : "−"}${fmt(Math.abs(a.pct), 1)} % gegenüber normal (seit ${a.seit_min} min)`).join(" · ")}</div>` : ""}
      <div class="ki-sub">🏠 Hausverbrauch je Wochentag und Stunde</div>
      <div class="ki-hm">${hm}</div>
      <div class="ki-zeile"><span>Gelernt</span><b>${fmt((k.haus.bereit || 0) * 100)} %</b></div>${fort(k.haus.bereit)}
      <p class="dim small">Wird für die Überschuss-Planung genutzt, sobald eine Stunde 3 Messungen hat – statt einer festen Grundlast.</p>
      <div class="ki-sub">💶 Strompreis-Muster (für Stunden ohne Börsenpreis)</div>
      <div class="ki-zeile"><span>Gelernt</span><b>${fmt((k.preis && k.preis.bereit || 0) * 100)} %</b></div>${fort(k.preis && k.preis.bereit)}
      <div class="ki-sub">🧭 Strategie lernt aus jedem Tag</div>
      <div class="ki-zeile">
        <span>Überschuss-Korrektur</span><b>× ${fmt(sl.s_faktor ?? 1, 2)} <span class="dim small">(${sl.s_n || 0} Tage)</span></b>
        <span>Heute probiert</span><b>${escapeHtml(biasTxt(sl.bias || 0))}</b>
        ${arme}
      </div>
      <p class="dim small">Jeden Morgen wird der gestrige Tag ausgewertet: Wie viel Überschuss gab es wirklich gegenüber der Planung, und hat die gewählte Vorliebe mehr gebracht als die bessere feste Regel? Erst wird jede Variante ein paar Tage probiert, danach meist die beste genommen.</p>
      <div class="ki-sub">📈 Normalzustand</div>
      <div class="ki-zeile"><span>Gelernte Lagen</span><b>${nGel}</b><span>Auffällig gerade</span><b>${auff.length || "nichts"}</b></div>
      <p class="dim small">Hashrate je kW, Wasser-Spreizung je kW, COP der Wärmepumpe und die kleinen Miner – jeweils je Leistungsstufe bzw. Außentemperatur. Bleibt ein Wert 2 Stunden deutlich schlechter als sonst, kommt eine Nachricht.</p>`;
  };

  /* ---------- Hashmarkt (NiceHash) ---------- */
  P._sgHashmarkt = function (m) {
    if (!m.an) return `<p class="dim">Aus. Vergleicht stündlich, was NiceHash für deine Hashrate zahlen würde, mit dem eigenen Mining. Oben rechts einschalten.</p>`;
    const e = m.einst || {};
    const val = (k, d = "") => (e[k] == null || Number(e[k]) === 0 ? d : e[k]);
    const form = `<details class="hm-form"${m.fehlt && m.fehlt.length ? " open" : ""}><summary>✎ Werte anpassen</summary>
      <div class="sg-form">
        <span>Deine Hashrate <span class="dim small">(leer = gemessen: ${m.th ? fmt(m.th, 0) + " TH/s" : "–"})</span></span><span><input type="number" min="0" step="1" data-hm="hashmarkt_th" value="${val("hashmarkt_th")}" placeholder="${m.th ? fmt(m.th, 0) : "z. B. 200"}"> TH/s</span>
        <span>Effizienz <span class="dim small">(leer = gemessen: ${fmt(m.jth, 1)} J/TH)</span></span><span><input type="number" min="0" step="0.1" data-hm="hashmarkt_jth" value="${val("hashmarkt_jth")}" placeholder="${fmt(m.jth, 1)}"> J/TH</span>
        <span>NiceHash-Gebühr</span><span><input type="number" min="0" step="0.1" data-hm="hashmarkt_gebuehr" value="${e.hashmarkt_gebuehr ?? 2}"> %</span>
        <span>Eigener Verkaufspreis <span class="dim small">(leer = Marktpreis)</span></span><span><input type="number" min="0" step="0.00001" data-hm="hashmarkt_btc_ph" value="${val("hashmarkt_btc_ph")}" placeholder="${m.verkauf_btc_ph ? m.verkauf_btc_ph : "0.00045"}"> BTC/PH/Tag</span>
        <span>Nachricht ab</span><span><input type="number" min="0" step="1" data-hm="hashmarkt_push_pct" value="${e.hashmarkt_push_pct ?? 15}"> % mehr</span>
      </div>
      <div class="ed-actions static"><button class="primary small" data-k="hm-save">Speichern</button><span class="ed-msg" data-k="hm-msg"></span></div>
    </details>`;
    if (m.fehlt && m.fehlt.length) {
      return `<div class="sg-hinweis"><b>Für den Vergleich fehlt noch:</b><ul class="hm-fehlt">${m.fehlt.map((f) => `<li>${escapeHtml(f)}</li>`).join("")}</ul>${m.fehlt.some((f) => f.startsWith("NiceHash")) ? "Tipp: ↻ drücken, um es sofort neu zu versuchen – oder unten einen eigenen Preis eintragen (z. B. aus einem NiceHash-Angebot)." : ""}</div>${form}`;
    }
    if (m.unplausibel) return `<p class="dim">Die Werte passen gerade nicht zusammen (NiceHash ${fmt(m.verkauf_eur, 3)} € gegen eigenes Mining ${fmt(m.eigen_eur, 3)} € je TH/s und Tag) – wird nicht bewertet. Bitte Werte prüfen.</p>${form}`;
    const besser = m.pct > 0;
    const zeit = m.zeit ? new Date(m.zeit * 1000).toLocaleTimeString(h.locale(), { hour: "2-digit", minute: "2-digit" }) : "";
    return `<div class="hm-vgl">
        <div class="${besser ? "" : "besser"}"><small>⛏️ Selbst minen</small><b>${fmt(m.eigen_ct_kwh, 1)} ct/kWh</b><small>${fmt(m.eigen_eur, 3)} € je TH/s und Tag</small>${m.eigen_tag != null ? `<small>bei ${fmt(m.th, 0)} TH/s: <b>${fmt(m.eigen_tag, 2)} € am Tag</b></small>` : ""}</div>
        <div class="${besser ? "besser" : ""}"><small>💱 Bei NiceHash verkaufen</small><b>${fmt(m.verkauf_ct_kwh, 1)} ct/kWh</b><small>${fmt(m.verkauf_eur, 3)} € je TH/s und Tag, nach ${fmt(m.gebuehr_pct, 1)} % Gebühr</small>${m.verkauf_tag != null ? `<small>bei ${fmt(m.th, 0)} TH/s: <b>${fmt(m.verkauf_tag, 2)} € am Tag</b></small>` : ""}</div>
      </div>
      <p><b class="${besser ? "sg-x-ok" : ""}">${besser ? `Verkaufen bringt gerade ${fmt(m.pct, 0)} % mehr.` : `Selbst minen ist gerade ${fmt(-m.pct, 0)} % besser.`}</b></p>
      <div class="sg-kv"><span>Marktpreis${m.quelle === "manuell" ? " (eigene Eingabe)" : " NiceHash"}</span><b>${m.verkauf_btc_ph != null ? m.verkauf_btc_ph.toFixed(6).replace(".", ",") : "–"} BTC/PH/Tag</b><span>Bitcoin-Kurs</span><b>${m.kurs ? fmt(m.kurs, 0) + " €" : "–"}</b><span>Effizienz gerechnet</span><b>${fmt(m.jth, 1)} J/TH</b><span>Stand</span><b>${zeit}</b></div>
      ${form}
      <p class="dim small">Nur ein Vergleich – umgestellt wird nichts. Liegt NiceHash 6 Stunden lang mindestens ${fmt(Number(e.hashmarkt_push_pct ?? 15), 0)} % vorn, kommt eine Nachricht mit der Pool-Adresse (<code>${escapeHtml(m.stratum || "")}</code>, Benutzer = BTC-Adresse). Beim Verkaufen gibt es keine Lotto-Chance auf einen eigenen Block, und die Auszahlung schwankt mit dem Markt.</p>`;
  };

  /* ---------- „Warum?“ ---------- */
  P._warumOeffnen = async function () {
    const m = this.$("warum-modal");
    if (!m) return;
    m.hidden = false;
    const body = this.$("warum-body");
    body.innerHTML = `<p class="dim">Lädt …</p>`;
    try {
      const r = await this._hass.callWS({ type: "s21_heizung/warum" });
      const pk = r.punkte || [];
      body.innerHTML = pk.length
        ? `<div class="warum-liste">${pk.map((p) => `<div class="warum-p ${escapeHtml(p.art || "")}"><div class="wk">${escapeHtml(p.geraet)}<span>${escapeHtml(p.zustand || "")}</span></div><ul>${(p.gruende || []).map((g) => `<li>${escapeHtml(g)}</li>`).join("")}</ul>${p.wo && p.wo.view ? `<button class="ghost small" data-warum-wo="${escapeHtml(p.wo.view)}">Ändern: ${escapeHtml(p.wo.text || "")} ›</button>` : ""}</div>`).join("")}</div>`
        : `<p class="dim">Gerade gibt es nichts zu erklären.</p>`;
      body.querySelectorAll("[data-warum-wo]").forEach((b) => b.addEventListener("click", () => {
        m.hidden = true;
        this._setView(b.dataset.warumWo);
      }));
    } catch (e) {
      body.innerHTML = `<p>${escapeHtml(e.message || String(e))}</p>`;
    }
  };

  P._sgCopKurve = function (k, aussen) {
    if (!k.length) return "";
    const W = 520, H = 180, L = 34, R = 10, T = 10, B = 26;
    const ys = k.flatMap((p) => [p.datenblatt, p.gemessen].filter((v) => v != null));
    const y0 = Math.max(0, Math.floor(Math.min(...ys) - 0.5)), y1 = Math.ceil(Math.max(...ys) + 0.5);
    const X = (v) => L + ((v + 20) / 45) * (W - L - R);
    const Y = (v) => T + (1 - (v - y0) / Math.max(1, y1 - y0)) * (H - T - B);
    let g = "";
    for (let v = y0; v <= y1; v++) g += `<line class="ax" x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}"/><text x="${L - 6}" y="${Y(v) + 4}" text-anchor="end">${v}</text>`;
    k.forEach((p) => (g += `<text x="${X(p.aussen)}" y="${H - 8}" text-anchor="middle">${p.aussen} °C</text>`));
    g += `<path class="d-blatt" d="${k.map((p, i) => `${i ? "L" : "M"}${X(p.aussen).toFixed(1)},${Y(p.datenblatt).toFixed(1)}`).join("")}"/>`;
    k.filter((p) => p.gemessen != null).forEach((p) => (g += `<circle class="d-mess" cx="${X(p.aussen)}" cy="${Y(p.gemessen)}" r="5"><title>${fmt(p.gemessen, 2)} gemessen (${fmt(p.n_h, 1)} h)</title></circle>`));
    if (aussen != null && aussen >= -20 && aussen <= 25) g += `<line class="mark" x1="${X(aussen)}" x2="${X(aussen)}" y1="${T}" y2="${H - B}"/><text x="${X(aussen) + 4}" y="${T + 10}" fill="#2e9d57">jetzt</text>`;
    return `<svg viewBox="0 0 ${W} ${H}" class="sg-svg">${g}</svg>`;
  };

  P._sgInit = function () {
    const root = this.shadowRoot;
    const view = root.querySelector('.view[data-view="strategie"]');
    if (!view || view._sgInit) return;
    view._sgInit = true;
    view.addEventListener("click", async (ev) => {
      const b = ev.target.closest("button");
      if (!b) return;
      if (b.dataset.k === "sg-neu") return this._sgLaden("neu");
      if (b.dataset.szKey) {
        try {
          const r = await this._hass.callWS({ type: "s21_heizung/strategie", aktion: b.dataset.szOk === "1" ? "saison_uebernehmen" : "saison_ignorieren", key: b.dataset.szKey });
          this._sg = r.strategie;
          if (b.dataset.szOk === "1") this._loadConfig();
        } catch (e) {
          alert(e.message || String(e));
        }
        return this._renderStrategie(true);
      }
      if (b.dataset.k === "ki-an") return this._putSettings({ ki_lernen: (this._sg && this._sg.ki && this._sg.ki.sl && this._sg.ki.sl.an) ? 0 : 1 }).then(() => this._sgLaden("neu"));
      if (b.dataset.k === "hm-an") return this._putSettings({ hashmarkt: (this._sg && this._sg.hashmarkt && this._sg.hashmarkt.an) ? 0 : 1 }).then(() => this._sgLaden("hashmarkt_neu"));
      if (b.dataset.k === "hm-neu") return this._sgLaden("hashmarkt_neu");
      if (b.dataset.k === "hm-save") {
        const w = {};
        view.querySelectorAll("[data-hm]").forEach((inp) => (w[inp.dataset.hm] = Number(inp.value) || 0));
        if (!w.hashmarkt_gebuehr && w.hashmarkt_gebuehr !== 0) w.hashmarkt_gebuehr = 2;
        if (await this._putSettings(w)) this._sgLaden("hashmarkt_neu");
        return;
      }
      if (b.dataset.k === "ki-reset") {
        if (confirm("Alles Gelernte löschen (Hausverbrauch, Preis-Muster, Normalzustand, Strategie-Erfahrung)?")) this._sgLaden("ki_reset");
        return;
      }
      if (b.dataset.k === "sg-sim-go") return this._sgSimLaufen();
      if (b.dataset.k === "sg-ber-go") return this._sgBerichtOeffnen();
      if (b.dataset.k === "sg-hkb-reset") {
        if (confirm("Gesammelte Heizkurven-Werte löschen?")) this._sgLaden("hkb_reset");
        return;
      }
      if (b.dataset.k === "sg-cop-reset") {
        if (confirm("Gelernte COP-Werte löschen? Danach wird wieder mit dem Datenblatt gerechnet.")) this._sgLaden("cop_reset");
        return;
      }
      if (b.dataset.k === "sg-einst") {
        this._setView("settings");
        return;
      }
      const speichern = async (obj) => {
        if (await this._putSettings(obj)) this._sgLaden("neu");
      };
      if (b.dataset.sgModus) return speichern({ strat_modus: b.dataset.sgModus });
      if (b.dataset.sgSet) return speichern({ [b.dataset.sgSet]: Number(b.dataset.sgVal) });
      if (b.dataset.k === "sg-schw-ok") return speichern({ strat_schwelle_kwh: Number(this.$("sg-schw").value) || 0 });
      if (b.dataset.k === "sg-schw-empf" && this._sg && this._sg.empf_kwh != null) return speichern({ strat_schwelle_kwh: Math.round(this._sg.empf_kwh) });
    });
  };
}
