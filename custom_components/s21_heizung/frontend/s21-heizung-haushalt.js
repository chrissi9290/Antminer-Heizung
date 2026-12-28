import { NOTFALL_HTML } from "./s21-heizung-berichte.js?v=8.1.1";
/* Hauszentrale – Haushalt: Geräte-Planer, Zähler & Abschlag, Öl & Holz, Warmwasser-Hygiene, Wartung,
   dazu Wochenprognose Solar & Wärme und Heizkreis für die Übersicht */
import { wmo } from "./s21-heizung-haus.js?v=8.1.1";

export const HH_NAV = `<button data-view="haushalt">🏡 Haushalt</button>`;

export const WOCHE_HTML = `
  <section class="card hh-woche" data-k="hh-woche-card" hidden>
    <div class="card-head"><h3 data-k="hh-woche-titel">Prognose für 7 Tage</h3>
      <div class="tabs" data-k="hh-woche-art"><button data-woche="solar">☀️ Solar</button><button data-woche="beides">☀️ + 🔥 Wärme</button><button data-woche="aus" title="Ausblenden">✕</button></div></div>
    <div data-k="hh-woche"></div>
  </section>
  <section class="card hh-hk" data-k="hh-hk-card" hidden>
    <div class="card-head"><h3>Heizkreis</h3><span class="badge" data-k="hh-hk-badge">–</span></div>
    <div class="gw-stats" data-k="hh-hk"></div>
  </section>`;

export const HH_HTML = `
  <!-- ===================== HAUSHALT ===================== -->
  <div class="view" data-view="haushalt">
    <div class="card-head page-head">
      <h2>Haushalt</h2>
      <div class="r-kopf"><button class="primary" data-k="hh-edit">✎ Geräte, Zähler & Wartung bearbeiten</button></div>
    </div>
    <div class="grid two">
      <section class="card"><div class="card-head"><h3>🧺 Geräte-Planer</h3><span class="badge" data-k="hh-g-badge">–</span></div><div data-k="hh-geraete"></div></section>
      <section class="card"><div class="card-head"><h3>🔧 Wartungskalender</h3><span class="badge" data-k="hh-w-badge">–</span></div><div data-k="hh-wartung"></div></section>
    </div>
    <div class="grid two">
      <section class="card"><div class="card-head"><h3>🏝️ Urlaub</h3><span class="badge" data-k="hh-u-badge">–</span></div><div data-k="hh-urlaub"></div></section>
      <section class="card"><div class="card-head"><h3>🔌 Stromfresser</h3><span class="badge" data-k="hh-s-badge">–</span></div><div data-k="hh-strom"></div></section>
    </div>
    <section class="card"><div class="card-head"><h3>📟 Zählerstände & Abschlag</h3></div><div data-k="hh-zaehler"></div></section>
    <div class="grid two">
      <section class="card"><div class="card-head"><h3>🛢️ Öl & 🪵 Holz</h3></div><div data-k="hh-vorrat"></div></section>
${NOTFALL_HTML}
      <section class="card"><div class="card-head"><h3>🚿 Warmwasser-Hygiene</h3><span class="badge" data-k="hh-hy-badge">–</span></div><div data-k="hh-hyg"></div></section>
    </div>

    <div class="modal" data-k="hh-modal" hidden>
      <div class="modal-box wide">
        <h3>Haushalt bearbeiten</h3>
        <div class="tabs" data-k="hh-tabs"><button data-hh-tab="geraete" class="on">🧺 Geräte</button><button data-hh-tab="zaehler">📟 Zähler</button><button data-hh-tab="wartung">🔧 Wartung</button></div>
        <div data-hh-sec="geraete">
          <p class="dim small">Gerät eintragen, Leistung und Laufzeit angeben. Mit „Bereit – planen“ sucht die Hauszentrale den günstigsten Start bis zur Frist (Sonne, Strompreis). Mit Schalter + „automatisch starten“ schaltet sie selbst – sonst kommt ein Push „Jetzt starten“. „Bereit-Entität“: z. B. ein input_boolean oder Sensor „Programm gewählt“, der beim Einschalten die Planung auslöst.</p>
          <div data-k="hh-g-rows"></div><button class="ghost small" data-hh-add="geraete">＋ Gerät</button>
        </div>
        <div data-hh-sec="zaehler" hidden>
          <p class="dim small">Zähler mit Sensor werden täglich automatisch abgelesen; ohne Sensor trägst du die Stände selbst ein. Preis je Einheit, Grundgebühr und monatlicher Abschlag ergeben die Hochrechnung für das Abrechnungsjahr (ab „Abrechnung seit“).</p>
          <div data-k="hh-z-rows"></div><button class="ghost small" data-hh-add="zaehler">＋ Zähler</button>
        </div>
        <div data-hh-sec="wartung" hidden>
          <p class="dim small">Aufgabe, Intervall in Tagen und wann zuletzt erledigt. Erinnerung per Push 7 Tage vorher, am Tag und bei Überfälligkeit.</p>
          <div data-k="hh-w-rows"></div><button class="ghost small" data-hh-add="wartung">＋ Aufgabe</button>
          <div class="hh-vorschlag" data-k="hh-w-vorschlag"></div>
        </div>
        <datalist id="hh-dl-sw"></datalist><datalist id="hh-dl-z"></datalist><datalist id="hh-dl-b"></datalist>
        <p class="msg" data-k="hh-msg"></p>
        <div class="ed-actions static"><button class="primary" data-k="hh-save">Speichern</button><button class="ghost" data-k="hh-cancel">Abbrechen</button></div>
      </div>
    </div>
  </div>`;

export const UPDATE_HTML = `<div class="hh-update" data-k="hh-update" hidden></div>`;

export const CHECK_HTML = `
  <section data-stab="check" class="card">
    <div class="card-head"><h3>🐞 Fehlerbericht für Tester</h3></div>
    <p class="dim">Erzeugt einen Bericht mit Version, Einstellungen, Sensor-Zuordnung und aktuellen Warnungen. IP-Adressen, Bitcoin-Adressen, E-Mails, Passwörter, Standort und Pool-Daten werden unkenntlich gemacht – du kannst ihn bedenkenlos in die Tester-Gruppe schicken.</p>
    <textarea data-k="fb-notiz" rows="3" placeholder="Was ist passiert? Was hast du erwartet? (optional)"></textarea>
    <div class="ed-actions static"><button class="primary" data-k="fb-kopie">📋 Bericht kopieren</button><button class="ghost" data-k="fb-datei">⬇ Als Datei speichern</button><span class="ed-msg" data-k="fb-msg"></span></div>
  </section>
  <section data-stab="check" class="card">
    <div class="card-head"><h3>🌡️ Fühler-Check (läuft ständig)</h3><span class="badge" data-k="fc-badge">–</span></div>
    <div data-k="fc-body"></div>
  </section>
  <section data-stab="check" class="card">
    <div class="card-head"><h3>📋 Tagesbericht</h3><span class="badge" data-k="tb-badge">–</span></div>
    <p class="dim small">Jeden Abend ein Push mit Mining-Ertrag, PV-Prognose, Puffer, Wetter, Müll, Wartung und Warnungen. Ein- und ausschalten unter ⚙ Einstellungen › Push, Berichte & Oberfläche.</p>
    <pre class="tb-pre" data-k="tb-text"></pre>
    <div class="ed-actions static"><button class="ghost" data-k="tb-vorschau">👁 Vorschau</button><button class="ghost" data-k="tb-senden">📨 Jetzt senden</button><button class="ghost" data-k="up-pruefen">🔄 Nach Update suchen</button><span class="ed-msg" data-k="tb-msg"></span></div>
  </section>`;

export const ABZ_HTML = `
  <section class="card" data-k="abz-card">
    <div class="card-head"><h3>🏅 Abzeichen & Ziele</h3><span class="badge" data-k="abz-badge">–</span></div>
    <div data-k="abz-status"></div>
    <div data-k="abz-woche"></div>
    <div class="abz-grid" data-k="abz-grid"></div>
  </section>`;

export const HH_CSS = `
.abz-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(190px, 1fr)); gap: 10px; margin-top: 10px; }
.abz { border-radius: 14px; padding: 10px 12px; background: var(--secondary-background-color, rgba(127,127,127,.07)); border: 2px solid transparent; }
.abz.s1 { border-color: #b08d57; } .abz.s2 { border-color: #9aa4ae; } .abz.s3 { border-color: #e0b100; background: rgba(224,177,0,.08); }
.abz .k { display: flex; gap: 8px; align-items: center; } .abz .k span { font-size: 26px; } .abz .k b { font-size: 14px; } .abz .k small { display: block; font-size: 11.5px; color: var(--secondary-text-color); }
.abz .bar { height: 6px; border-radius: 3px; background: rgba(127,127,127,.18); overflow: hidden; margin-top: 8px; } .abz .bar i { display: block; height: 100%; background: linear-gradient(90deg, #f08a24, #f7c948); }
.abz .t { font-size: 11.5px; color: var(--secondary-text-color); margin-top: 4px; }
.abz-st { display: flex; flex-wrap: wrap; gap: 6px; } .abz-st span { font-size: 12.5px; padding: 3px 10px; border-radius: 999px; background: rgba(127,127,127,.12); }
.abz-st span.neg { background: rgba(67,160,71,.18); color: #2e7d32; font-weight: 600; } .abz-st span.warn { background: rgba(229,57,53,.15); color: #c62828; }
.abz-w { margin-top: 10px; } .abz-w .bar { height: 10px; border-radius: 5px; background: rgba(127,127,127,.18); overflow: hidden; } .abz-w .bar i { display: block; height: 100%; background: linear-gradient(90deg, #43a047, #9ccc65); }
.hh-update[hidden] { display: none; }
.hh-update { margin: 0 0 14px; padding: 12px 16px; border-radius: 14px; background: linear-gradient(90deg, rgba(240,138,36,.16), rgba(240,138,36,.06)); border: 1px solid rgba(240,138,36,.45); display: flex; gap: 12px; align-items: center; flex-wrap: wrap; }
.hh-update b { font-size: 15px; } .hh-update details { flex-basis: 100%; font-size: 13px; } .hh-update pre { white-space: pre-wrap; font: inherit; margin: 6px 0 0; max-height: 260px; overflow: auto; }
.hh-update a, .hh-update button { padding: 6px 14px; border-radius: 999px; background: #f08a24; color: #fff; text-decoration: none; font-weight: 600; border: 0; font: inherit; cursor: pointer; }
.hh-update button.x { background: transparent; color: var(--secondary-text-color); padding: 4px 8px; margin-left: auto; }
textarea[data-k="fb-notiz"] { width: 100%; box-sizing: border-box; border-radius: 10px; border: 1px solid var(--divider-color, #ccc); background: transparent; color: var(--primary-text-color); font: inherit; padding: 8px 10px; margin: 6px 0; }
.tb-pre { white-space: pre-wrap; font: inherit; font-size: 13.5px; background: var(--secondary-background-color, rgba(127,127,127,.08)); border-radius: 10px; padding: 10px 12px; margin: 8px 0; }
.tb-pre:empty { display: none; }
.fc-row { display: flex; gap: 10px; align-items: flex-start; padding: 8px 0; border-bottom: 1px solid var(--divider-color, rgba(127,127,127,.18)); } .fc-row:last-child { border-bottom: 0; }
.fc-row i { font-style: normal; font-size: 18px; } .fc-row small { display: block; color: var(--secondary-text-color); }
.hh-sv { display: flex; gap: 3px; align-items: flex-end; height: 50px; margin: 8px 0 2px; } .hh-sv i { flex: 1; background: #7e57c2; border-radius: 3px 3px 0 0; min-height: 2px; opacity: .8; }

.hh-row { display: grid; grid-template-columns: 1fr auto; gap: 6px 12px; align-items: center; padding: 10px 0; border-bottom: 1px solid var(--divider-color, rgba(127,127,127,.2)); }
.hh-row:last-child { border-bottom: 0; }
.hh-row b { font-size: 14.5px; } .hh-row small { display: block; color: var(--secondary-text-color); font-size: 12.5px; line-height: 1.4; }
.hh-row .hh-act { display: flex; gap: 6px; flex-wrap: wrap; justify-content: flex-end; }
.hh-row button, .hh-in button { padding: 6px 12px; border-radius: 999px; border: 1px solid var(--divider-color, #ccc); background: transparent; color: var(--primary-text-color); font: inherit; font-size: 13px; cursor: pointer; }
.hh-row button.primary, .hh-in button.primary { background: #f08a24; border-color: #f08a24; color: #fff; font-weight: 600; }
.hh-st { display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 12px; font-weight: 600; background: rgba(127,127,127,.12); }
.hh-st.ok { background: rgba(67,160,71,.15); color: #2e7d32; } .hh-st.warn { background: rgba(249,168,37,.18); color: #b26a00; } .hh-st.bad { background: rgba(229,57,53,.15); color: #c62828; } .hh-st.blau { background: rgba(30,136,229,.15); color: #1565c0; }
.hh-z { border: 1px solid var(--divider-color, rgba(127,127,127,.25)); border-radius: 12px; padding: 12px; margin-bottom: 10px; }
.hh-z-k { display: flex; justify-content: space-between; gap: 8px; flex-wrap: wrap; align-items: baseline; }
.hh-z-g { display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 8px; margin: 8px 0; }
.hh-z-g div span { display: block; font-size: 11px; color: var(--secondary-text-color); text-transform: uppercase; letter-spacing: .03em; } .hh-z-g div b { font-size: 17px; } .hh-z-g div small { display: block; font-size: 11.5px; }
.hh-z-g b.pos { color: #2e7d32; } .hh-z-g b.neg { color: #c62828; }
.hh-bars { display: flex; gap: 3px; align-items: flex-end; height: 54px; margin: 6px 0 2px; }
.hh-bars i { flex: 1; background: #f7931a; border-radius: 3px 3px 0 0; min-height: 2px; opacity: .85; }
.hh-bars-l { display: flex; gap: 3px; font-size: 10px; color: var(--secondary-text-color); } .hh-bars-l span { flex: 1; text-align: center; }
.hh-in { display: flex; gap: 6px; flex-wrap: wrap; align-items: center; margin-top: 6px; }
.hh-in input { padding: 5px 8px; border-radius: 8px; border: 1px solid var(--divider-color, #ccc); background: transparent; color: var(--primary-text-color); font: inherit; font-size: 13px; width: 120px; }
.hh-in input[type=date] { width: 140px; }
.hh-tank { display: flex; gap: 14px; align-items: center; margin-bottom: 8px; }
.hh-tank .t { width: 54px; height: 80px; border: 2px solid var(--secondary-text-color); border-radius: 8px 8px 6px 6px; position: relative; overflow: hidden; flex: none; }
.hh-tank .t i { position: absolute; left: 0; right: 0; bottom: 0; background: linear-gradient(0deg, #6d4c41, #a1887f); }
.hh-tank .t.oel i { background: linear-gradient(0deg, #c49000, #f2c94c); }
.hh-tank .t.low i { background: linear-gradient(0deg, #c62828, #ef5350); }
.hh-tanksvg { flex: none; color: var(--secondary-text-color); }
details.aw { margin-top: 10px; border-top: 1px solid rgba(127,127,127,.15); padding-top: 8px; }
details.aw > summary { cursor: pointer; }
.aw-kv { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 8px; margin: 8px 0; }
.aw-kv div { display: flex; flex-direction: column; background: rgba(127,127,127,.06); border-radius: 10px; padding: 6px 10px; }
.aw-kv span { font-size: 12px; color: var(--secondary-text-color); } .aw-kv b { font-size: 17px; }
.aw-bars { display: flex; align-items: flex-end; gap: 4px; height: 90px; margin-top: 6px; }
.aw-b { flex: 1; position: relative; height: 100%; display: flex; align-items: flex-end; justify-content: center; }
.aw-b i { position: relative; width: 70%; background: var(--primary-color, #f08a24); border-radius: 3px 3px 0 0; z-index: 1; }
.aw-b i.teil { opacity: .45; }
.aw-b u { position: absolute; bottom: 0; width: 90%; background: rgba(127,127,127,.25); border-radius: 3px 3px 0 0; }
.aw-b span { position: absolute; bottom: -16px; font-size: 10px; color: var(--secondary-text-color); }
.aw-bars + .dim { margin-top: 20px; }
.aw-tabs { display: flex; gap: 6px; margin: 12px 0 6px; flex-wrap: wrap; }
.aw-tabs button { padding: 4px 10px; border-radius: 999px; border: 1px solid var(--divider-color, #ccc); background: transparent; color: var(--primary-text-color); font: inherit; font-size: 12.5px; cursor: pointer; }
.aw-tabs button.on { background: var(--primary-color, #f08a24); color: #fff; border-color: transparent; }
.aw-t { width: 100%; border-collapse: collapse; font-size: 12.5px; }
.aw-t th, .aw-t td { padding: 4px 6px; border-bottom: 1px solid rgba(127,127,127,.15); text-align: right; white-space: nowrap; }
.aw-t th:first-child, .aw-t td:first-child { text-align: left; }
.aw-t tr.teil td { color: var(--secondary-text-color); }
.hh-tankf { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 8px 12px; margin-top: 8px; font-size: 13px; }
.hh-tankf label { display: flex; flex-direction: column; gap: 3px; color: var(--secondary-text-color); }
.hh-tankf input, .hh-tankf select, .hh-tankf textarea { padding: 6px 8px; border-radius: 8px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: var(--primary-text-color); font: inherit; font-size: 13px; min-width: 0; }
.hh-tankf input:not([type]) { width: 90px; }
.hh-mt button.mini { padding: 0 6px; border-radius: 6px; border: 1px solid var(--divider-color, #ccc); background: transparent; color: var(--primary-text-color); cursor: pointer; }
.hh-mt { width: 100%; border-collapse: collapse; font-size: 12.5px; margin-top: 4px; }
.hh-mt td, .hh-mt th { padding: 3px 6px; border-bottom: 1px solid rgba(127,127,127,.15); text-align: right; }
.hh-mt td:first-child, .hh-mt th:first-child { text-align: left; }
.hh-log { width: 100%; border-collapse: collapse; font-size: 12.5px; margin-top: 8px; } .hh-log td { padding: 3px 6px; border-bottom: 1px solid var(--divider-color, rgba(127,127,127,.15)); }
.hh-ed { border: 1px solid var(--divider-color, rgba(127,127,127,.25)); border-radius: 12px; padding: 10px; margin-bottom: 8px; display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 8px; align-items: end; }
.hh-ed label { font-size: 12px; color: var(--secondary-text-color); display: flex; flex-direction: column; gap: 3px; }
.hh-ed input, .hh-ed select { padding: 6px 8px; border-radius: 8px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: var(--primary-text-color); font: inherit; font-size: 13px; }
.hh-ed label.cb { flex-direction: row; align-items: center; gap: 6px; }
.hh-ed .del { justify-self: end; }
.hh-vorschlag { display: flex; gap: 6px; flex-wrap: wrap; margin-top: 8px; } .hh-vorschlag button { font-size: 12px; padding: 4px 10px; border-radius: 999px; border: 1px dashed var(--divider-color, #bbb); background: transparent; color: var(--primary-text-color); cursor: pointer; }
.hh-wk { display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 6px; }
.hh-wd { text-align: center; padding: 8px 4px; border-radius: 12px; background: var(--secondary-background-color, rgba(127,127,127,.07)); display: flex; flex-direction: column; gap: 3px; align-items: center; }
.hh-wd .n { font-weight: 700; font-size: 13px; } .hh-wd .i { font-size: 24px; line-height: 1.1; } .hh-wd .tt { font-size: 12px; color: var(--secondary-text-color); }
.hh-wd .bar { width: 70%; height: 64px; background: rgba(127,127,127,.12); border-radius: 6px; position: relative; overflow: hidden; }
.hh-wd .bar i { position: absolute; left: 0; right: 0; bottom: 0; border-radius: 6px 6px 0 0; }
.hh-wd .bar.pv i { background: linear-gradient(0deg, #f9a825, #ffd54f); } .hh-wd .bar.wa i { background: linear-gradient(0deg, #e64a19, #ff8a65); }
.hh-wd .bar.wa b { position: absolute; left: 0; right: 0; bottom: 0; background: linear-gradient(0deg, #f9a825, #ffd54f); opacity: .95; }
.hh-wd .v { font-size: 12.5px; font-weight: 700; } .hh-wd .v small { font-weight: 400; color: var(--secondary-text-color); }
.hh-wd .q { font-size: 10.5px; color: var(--secondary-text-color); }
.hh-wbars { display: flex; gap: 6px; justify-content: center; width: 100%; } .hh-wbars > div { display: flex; flex-direction: column; align-items: center; gap: 2px; flex: 1; } .hh-wbars .bar { width: 70%; }
.hh-wleg { display: flex; gap: 14px; flex-wrap: wrap; font-size: 12px; color: var(--secondary-text-color); margin-top: 8px; } .hh-wleg i { display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: 4px; vertical-align: -1px; }
@media (max-width: 760px) { .hh-wk { grid-template-columns: repeat(4, minmax(0, 1fr)); } }
`;

const TAGE_K = ["So", "Mo", "Di", "Mi", "Do", "Fr", "Sa"];

export function installHaushalt(cls, h) {
  const { fmt, escapeHtml } = h;
  const P = cls.prototype;
  const v = (x) => escapeHtml(String(x ?? ""));
  const eur = (ct) => `${fmt(ct / 100, 2)} €`;
  const dat = (d) => (d ? new Date(d + "T12:00").toLocaleDateString(h.locale(), { day: "2-digit", month: "2-digit", year: "numeric" }) : "–");
  const heute = () => new Date().toISOString().slice(0, 10);

  /* ---------------- Verbrauchs-Auswertung (Öl, Gas, Strom, Wärmepumpe, Wasser …) */
  const monatKurz = (m) => new Date(`${m}-15T12:00:00`).toLocaleDateString(h.locale(), { month: "short", year: "2-digit" });
  const auswertungHtml = (a, e, o = {}) => {
    if (!a) return o.leer ? `<p class="dim small">📊 ${o.leer}</p>` : "";
    const k = a.kennzahlen || {};
    const z = (x, n = 1) => (x == null ? "–" : fmt(x, n));
    const nk = (x) => (Math.abs(x) >= 100 ? 0 : Math.abs(x) >= 10 ? 1 : 2);
    const eur = (x) => (x == null ? "–" : `${fmt(x, x >= 100 ? 0 : 2)} €`);
    const offen = (o.offen || {})[o.id];
    const tab = (o.offen || {})[o.id + ":tab"] || "monate";
    const mon = a.monate || [];
    const mx = Math.max(1e-9, ...mon.map((m) => Math.max(m.je_tag, m.vorjahr != null ? m.vorjahr / m.tage : 0)));
    const balken = mon.length
      ? `<div class="aw-bars">${mon.slice(-13).map((m) => {
          const vj = m.vorjahr != null ? m.vorjahr / m.tage : null;
          return `<div class="aw-b" title="${monatKurz(m.monat)}: ${z(m.menge, nk(m.menge))} ${e} · Ø ${z(m.je_tag, nk(m.je_tag))} ${e}/Tag${vj != null ? ` · Vorjahr Ø ${z(vj, nk(vj))}` : ""}">${vj != null ? `<u style="height:${(vj / mx) * 100}%"></u>` : ""}<i class="${m.voll ? "" : "teil"}" style="height:${Math.max(2, (m.je_tag / mx) * 100)}%"></i><span>${monatKurz(m.monat).split(" ")[0]}</span></div>`;
        }).join("")}</div><div class="dim small">Ø je Tag und Monat${mon.some((m) => m.vorjahr != null) ? " · grau = Vorjahr" : ""} · heller Balken = Monat noch nicht ganz erfasst</div>`
      : "";
    const kv = [
      ["Ø je Tag zuletzt", `${z(k.je_tag_letzte, nk(k.je_tag_letzte))} ${e}`, k.kwh_tag != null && o.kwh ? `${z(k.kwh_tag, 0)} kWh · ${eur(k.kosten_tag)}` : k.kosten_tag != null ? eur(k.kosten_tag) : ""],
      ["Ø je Tag (30 Tage)", `${z(k.je_tag_30, nk(k.je_tag_30 || 0))} ${e}`, ""],
      ["Ø je Tag gesamt", `${z(k.je_tag_gesamt, nk(k.je_tag_gesamt))} ${e}`, `${fmt(k.erfasst_tage)} Tage erfasst`],
      ["Hochrechnung Jahr", `${z(k.jahr_hoch, 0)} ${e}`, `${k.kosten_jahr_hoch != null ? eur(k.kosten_jahr_hoch) + " · " : ""}${k.hoch_art === "gradtage" ? "nach Gradtagen" : k.hoch_art === "jahr" ? "letzte 12 Monate" : "Ø × 365"}`],
      ...(o.heiz && k.grundlast_tag != null ? [["Grundlast je Tag", `${z(k.grundlast_tag, nk(k.grundlast_tag || 1))} ${e}`, "ohne Heizen (Warmwasser, Verluste)"], ["Heizen je Gradtag", `${z(k.je_gradtag, 3)} ${e}`, "sinkt der Wert, heizt das Haus sparsamer"]] : []),
      ...(k.jaz != null ? [["Jahresarbeitszahl", z(k.jaz, 2), "Wärme ÷ Strom, 12 Monate"]] : []),
      ...(k.trend_pct != null ? [["Gegen Vorjahr", `${k.trend_pct > 0 ? "+" : ""}${k.trend_pct} %`, "letzte 12 Monate"]] : []),
    ];
    const kopf = `<div class="aw-kv">${kv.map(([t, w, u]) => `<div><span>${t}</span><b>${w}</b>${u ? `<small class="dim">${u}</small>` : ""}</div>`).join("")}</div>`;
    const tMon = `<div class="sl-tblw"><table class="aw-t"><tr><th>Monat</th><th>Verbrauch</th><th>Ø/Tag</th>${o.kwh ? "<th>kWh</th>" : ""}<th>Kosten</th>${o.heiz ? "<th>je Gradtag</th>" : ""}${mon.some((m) => m.jaz != null) ? "<th>JAZ</th>" : ""}<th>Vorjahr</th></tr>${mon.slice().reverse().map((m) => `<tr class="${m.voll ? "" : "teil"}"><td>${monatKurz(m.monat)}${m.voll ? "" : ` <small class="dim">(${m.tage} T)</small>`}</td><td>${z(m.menge, nk(m.menge))} ${e}</td><td>${z(m.je_tag, nk(m.je_tag))}</td>${o.kwh ? `<td>${z(m.kwh, 0)}</td>` : ""}<td>${eur(m.kosten)}</td>${o.heiz ? `<td>${z(m.je_gradtag, 2)}</td>` : ""}${mon.some((x) => x.jaz != null) ? `<td>${z(m.jaz, 2)}</td>` : ""}<td>${m.vorjahr != null ? `${z(m.vorjahr, nk(m.vorjahr))} ${e}` : "–"}</td></tr>`).join("")}</table></div>`;
    const tPer = `<div class="sl-tblw"><table class="aw-t"><tr><th>Zeitraum</th><th>Tage</th><th>Verbrauch</th><th>Ø/Tag</th><th>Kosten</th>${o.heiz ? "<th>Ø außen</th><th>je Gradtag</th>" : ""}</tr>${(a.perioden || []).map((p) => `<tr><td>${dat(p.von)} – ${dat(p.bis)}</td><td>${fmt(p.tage)}</td><td>${z(p.menge, nk(p.menge))} ${e}</td><td>${z(p.je_tag, nk(p.je_tag))}</td><td>${eur(p.kosten)}</td>${o.heiz ? `<td>${p.t_mittel != null ? z(p.t_mittel, 1) + " °C" : "–"}</td><td>${z(p.je_gradtag, 2)}</td>` : ""}</tr>`).join("")}</table></div>`;
    const tJahr = `<div class="sl-tblw"><table class="aw-t"><tr><th>Jahr</th><th>Tage erfasst</th><th>Verbrauch</th><th>Ø/Tag</th>${o.kwh ? "<th>kWh</th>" : ""}<th>Kosten</th></tr>${(a.jahre || []).slice().reverse().map((j) => `<tr><td>${j.jahr}</td><td>${fmt(j.tage)}</td><td>${z(j.menge, 0)} ${e}</td><td>${z(j.je_tag, nk(j.je_tag))}</td>${o.kwh ? `<td>${z(j.kwh, 0)}</td>` : ""}<td>${eur(j.kosten)}</td></tr>`).join("")}</table></div>`;
    return `<details class="aw" data-aw="${o.id}" ${offen === false ? "" : offen || o.id === "oel" ? "open" : ""}><summary><b>📊 Auswertung</b> <span class="dim small">Ø ${z(k.je_tag_letzte, nk(k.je_tag_letzte))} ${e} am Tag${k.kosten_tag != null ? ` · ${eur(k.kosten_tag)}` : ""}</span></summary>
      ${kopf}${balken}
      <div class="aw-tabs"><button data-aw-tab="monate" class="${tab === "monate" ? "on" : ""}">Monate</button><button data-aw-tab="perioden" class="${tab === "perioden" ? "on" : ""}">Zwischen den Eingaben</button><button data-aw-tab="jahre" class="${tab === "jahre" ? "on" : ""}">Jahre</button></div>
      <div data-aw-sec="monate" ${tab === "monate" ? "" : "hidden"}>${tMon}</div><div data-aw-sec="perioden" ${tab === "perioden" ? "" : "hidden"}>${tPer}</div><div data-aw-sec="jahre" ${tab === "jahre" ? "" : "hidden"}>${tJahr}</div>
      ${o.heiz ? `<p class="dim small">Je Gradtag = Verbrauch geteilt durch die Gradtage (je Tag unter 15 °C: 20 °C minus Außentemperatur). So sind kalte und milde Monate vergleichbar – sinkt der Wert, heizt das Haus sparsamer.</p>` : ""}
      <p class="dim small">Zwischen zwei Eingaben wird der Verbrauch gleichmäßig auf die Tage verteilt. Je öfter du einträgst, desto genauer werden die Monate.</p>
    </details>`;
  };

  /* ---------------- Öltank: Form, Maße, Füllhöhe → Liter (gleiche Rechnung wie oeltank.py) */
  const anteil = (t, h) => {
    const H = t.form === "tabelle" ? (t.tabelle[t.tabelle.length - 1] || [0])[0] : t.hoehe_cm;
    if (!(H > 0)) return 0;
    h = Math.max(0, Math.min(H, h));
    if (t.form === "zylinder_liegend") {
      const r = H / 2;
      const a = r * r * Math.acos((r - h) / r) - (r - h) * Math.sqrt(Math.max(0, 2 * r * h - h * h));
      return a / (Math.PI * r * r);
    }
    if (t.form === "tabelle") {
      const tb = t.tabelle;
      const voll = tb[tb.length - 1][1] || 1;
      if (h <= tb[0][0]) return (tb[0][1] / voll) * (tb[0][0] > 0 ? h / tb[0][0] : 1);
      for (let i = 1; i < tb.length; i++) if (h <= tb[i][0]) return (tb[i - 1][1] + (tb[i][1] - tb[i - 1][1]) * ((h - tb[i - 1][0]) / (tb[i][0] - tb[i - 1][0] || 1))) / voll;
      return 1;
    }
    return h / H;
  };
  const tankHoehe = (t, f) => {
    // Füllgrad → Höhe (0..1), für die Zeichnung
    let lo = 0;
    let hi = 1;
    const H = t.hmax || t.hoehe_cm || 1;
    for (let i = 0; i < 30; i++) {
      const m = (lo + hi) / 2;
      if (anteil(t, m * H) < f) lo = m;
      else hi = m;
    }
    return Math.max(0, Math.min(1, (lo + hi) / 2));
  };
  const vollJe = (t) => {
    if (t.form === "tabelle") return (t.tabelle[t.tabelle.length - 1] || [0, 0])[1];
    if (t.liter_je > 0) return t.liter_je;
    const L = t.laenge_cm;
    const B = t.breite_cm;
    const H = t.hoehe_cm;
    if (t.form === "quader") return (L * B * H) / 1000;
    if (t.form === "zylinder_liegend") return (Math.PI * (H / 2) ** 2 * L) / 1000;
    return (Math.PI * ((B || L) / 2) ** 2 * H) / 1000;
  };
  const tankSvg = (t, hr, knapp) => {
    const n = Math.min(4, t.anzahl || 1);
    const liegend = t.form === "zylinder_liegend";
    const w = liegend ? 96 : 46;
    const hh = liegend ? 56 : 80;
    const gap = 6;
    const W = n * w + (n - 1) * gap + (t.anzahl > 4 ? 26 : 0);
    const farbe = knapp ? "#e5534b" : "#e0b030";
    const fy = 2 + (hh - 4) * (1 - hr);
    const uid = Math.random().toString(36).slice(2, 7);
    let svg = `<svg class="hh-tanksvg" viewBox="0 0 ${W} ${hh + 4}" width="${W * 1.2}" height="${(hh + 4) * 1.2}" role="img" aria-label="Öltank ${Math.round(hr * 100)} % Füllhöhe"><defs><linearGradient id="og${uid}" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="${farbe}"/><stop offset="1" stop-color="${knapp ? "#b23b33" : "#a87800"}"/></linearGradient>`;
    const rx = liegend ? hh / 2 - 1 : t.form === "zylinder_stehend" ? 10 : 7;
    for (let i = 0; i < n; i++) svg += `<clipPath id="tc${uid}${i}"><rect x="${i * (w + gap) + 1}" y="2" width="${w - 2}" height="${hh - 2}" rx="${rx}"/></clipPath>`;
    svg += "</defs>";
    for (let i = 0; i < n; i++) {
      const x = i * (w + gap);
      svg += `<rect x="${x + 1}" y="2" width="${w - 2}" height="${hh - 2}" rx="${rx}" fill="rgba(127,127,127,.10)"/>`;
      svg += `<rect clip-path="url(#tc${uid}${i})" x="${x}" y="${fy}" width="${w}" height="${hh}" fill="url(#og${uid})"/>`;
      if (hr > 0.02 && hr < 0.98) svg += `<line clip-path="url(#tc${uid}${i})" x1="${x}" x2="${x + w}" y1="${fy}" y2="${fy}" stroke="rgba(255,255,255,.55)" stroke-width="1"/>`;
      svg += `<rect x="${x + 1}" y="2" width="${w - 2}" height="${hh - 2}" rx="${rx}" fill="none" stroke="currentColor" stroke-width="1.6"/>`;
      if (t.form === "zylinder_stehend") svg += `<ellipse cx="${x + w / 2}" cy="7" rx="${w / 2 - 3}" ry="4" fill="none" stroke="currentColor" stroke-width="1"/>`;
    }
    if (t.anzahl > 4) svg += `<text x="${W - 22}" y="${hh / 2 + 5}" font-size="12" fill="currentColor">+${t.anzahl - 4}</text>`;
    return svg + "</svg>";
  };
  const tankEditor = (T) => {
    const t = T || { form: "quader", anzahl: 1, laenge_cm: "", breite_cm: "", hoehe_cm: "", liter_je: "", messart: "hoehe", tabelle: [] };
    const f = (k, l, e = "cm") => `<label>${l}<span><input data-tank="${k}" inputmode="decimal" value="${t[k] || ""}"> ${e}</span></label>`;
    const formen = [["quader", "rechteckig (Kunststoff-Batterietank, Stahl-Kellertank)"], ["zylinder_liegend", "liegender Rundtank (Erdtank)"], ["zylinder_stehend", "stehender Rundtank"], ["tabelle", "Peiltabelle vom Hersteller"]];
    return `<details data-tank-ed ${T ? "" : "open"}><summary class="dim small">🛢️ Tank einrichten / ändern (Form, Maße, Anzahl Behälter)</summary>
      <div class="hh-tankf">
        <label>Form<select data-tank="form">${formen.map(([k, n]) => `<option value="${k}" ${t.form === k ? "selected" : ""}>${n}</option>`).join("")}</select></label>
        <label>Anzahl Behälter (verbunden)<span><input data-tank="anzahl" type="number" min="1" max="20" value="${t.anzahl || 1}"></span></label>
        ${t.form === "tabelle" ? "" : `${f("hoehe_cm", t.form === "zylinder_liegend" ? "Höhe = Durchmesser" : "Höhe (innen)")}${f("laenge_cm", t.form === "zylinder_stehend" ? "Durchmesser" : "Länge")}${t.form === "quader" ? f("breite_cm", "Breite") : ""}${f("liter_je", "Inhalt je Behälter laut Typenschild (genauer als Maße)", "l")}`}
        <label>Ich messe<select data-tank="messart"><option value="hoehe" ${t.messart !== "abstand" ? "selected" : ""}>Füllhöhe von unten (Peilstab)</option><option value="abstand" ${t.messart === "abstand" ? "selected" : ""}>Abstand von oben bis zum Öl</option></select></label>
        ${t.form === "tabelle" ? `<label style="grid-column:1/-1">Peiltabelle je Behälter – eine Zeile „cm = Liter“<textarea data-tank="tabelle" rows="5" placeholder="10 = 80&#10;50 = 540&#10;100 = 1150&#10;140 = 1500">${(t.tabelle || []).map((z) => `${z[0]} = ${z[1]}`).join("\n")}</textarea></label>` : ""}
      </div>
      <p class="small" data-tank-info></p>
      <div class="ed-actions static"><button class="primary small" data-tank-save>Tank speichern</button><span class="ed-msg" data-tank-msg></span></div>
      <p class="dim small">Bei Batterietanks, die unten verbunden sind, steht das Öl überall gleich hoch – einmal messen reicht. Liegende Rundtanks werden über die Kreisform gerechnet (halbe Höhe = halber Inhalt, ein Viertel der Höhe ≈ 20 %). Mit dem Inhalt vom Typenschild stimmt das Ergebnis am besten, weil Wände und Rundungen mitzählen.</p>
    </details>`;
  };
  const tankLesen = (box) => {
    const g = (k) => box.querySelector(`[data-tank="${k}"]`);
    const zahl = (k) => Number(String((g(k) || {}).value || "").replace(",", ".")) || 0;
    const tab = String((g("tabelle") || {}).value || "")
      .split(/\n/)
      .map((z) => z.split(/[=;:\t]/).map((x) => Number(x.trim().replace(",", "."))))
      .filter((z) => z.length === 2 && z.every(Number.isFinite))
      .sort((a, b) => a[0] - b[0]);
    return { form: g("form").value, anzahl: Math.max(1, Math.round(zahl("anzahl") || 1)), laenge_cm: zahl("laenge_cm"), breite_cm: zahl("breite_cm"), hoehe_cm: zahl("hoehe_cm"), liter_je: zahl("liter_je"), messart: g("messart").value, tabelle: tab };
  };

  P._tankVorschau = function () {
    const vb = this.$("hh-vorrat");
    if (!vb) return;
    const ed = vb.querySelector("details[data-tank-ed]");
    if (ed) {
      const t = tankLesen(ed);
      const je = vollJe(t);
      const info = ed.querySelector("[data-tank-info]");
      const H = t.form === "tabelle" ? (t.tabelle[t.tabelle.length - 1] || [0])[0] : t.hoehe_cm;
      info.textContent = je > 0 && H > 0 ? `Randvoll ${fmt(je * t.anzahl)} l${t.anzahl > 1 ? ` (${t.anzahl} × ${fmt(je)} l)` : ""} · bei halber Höhe ${fmt(anteil(t, H / 2) * je * t.anzahl)} l · bei ${fmt(H / 4)} cm ${fmt(anteil(t, H / 4) * je * t.anzahl)} l` : "Maße eintragen …";
    }
    const T = (((this._hh || {}).vorrat || {}).oel || {}).tank;
    const cm = vb.querySelector("[data-oel-cm]");
    const out = vb.querySelector("[data-oel-vorschau]");
    if (T && cm && out) {
      const x = Number(String(cm.value).replace(",", "."));
      if (!cm.value || !Number.isFinite(x)) out.textContent = "";
      else {
        const hmax = T.hmax || T.hoehe_cm;
        const h = T.messart === "abstand" ? hmax - x : x;
        out.textContent = `≈ ${fmt(anteil(T, h) * T.voll_je * T.anzahl)} l`;
      }
    }
  };

  P._hhWs = async function (data) {
    try {
      const r = await this._hass.callWS({ type: "s21_heizung/haushalt", ...data });
      if (r.settings) this._settings = r.settings;
      if (r.haushalt) {
        this._hh = r.haushalt;
        this._hhSig = "";
        this._renderHaushalt();
      }
      return r;
    } catch (e) {
      alert(e.message || String(e));
      return null;
    }
  };

  P._hhLaden = async function (zwingend) {
    if (!this._hass) return;
    if (!zwingend && this._hhZeit && Date.now() - this._hhZeit < 30000) return;
    this._hhZeit = Date.now();
    await this._hhWs({ aktion: "daten" });
  };

  /* ---------------- Seite */
  P._hhSetup = function () {
    const vw = this.shadowRoot.querySelector('.view[data-view="haushalt"]');
    if (!vw || vw._ok) return;
    vw._ok = true;
    vw.addEventListener("toggle", (ev) => {
      const d = ev.target.closest && ev.target.closest("details[data-aw]");
      if (!d) return;
      this._hhOffen = this._hhOffen || {};
      this._hhOffen[d.dataset.aw] = d.open;
    }, true);
    vw.addEventListener("click", (ev) => {
      const t = ev.target.closest("[data-aw-tab]");
      if (!t) return;
      const box = t.closest("details[data-aw]");
      box.querySelectorAll("[data-aw-tab]").forEach((x) => x.classList.toggle("on", x === t));
      box.querySelectorAll("[data-aw-sec]").forEach((x) => (x.hidden = x.dataset.awSec !== t.dataset.awTab));
      this._hhOffen = this._hhOffen || {};
      this._hhOffen[box.dataset.aw + ":tab"] = t.dataset.awTab;
    });
    vw.addEventListener("input", (ev) => {
      if (ev.target.closest("[data-tank-ed]") || ev.target.closest("[data-oel-cm]")) this._tankVorschau();
    });
    vw.addEventListener("change", (ev) => {
      const sel = ev.target.closest('[data-tank="form"]');
      if (!sel) return;
      // Form gewechselt: Felder neu aufbauen, Eingaben behalten
      const ed = sel.closest("details[data-tank-ed]");
      const tmp = document.createElement("div");
      tmp.innerHTML = tankEditor(tankLesen(ed));
      const neuEd = tmp.firstElementChild;
      ed.replaceWith(neuEd);
      neuEd.open = true;
      this._tankVorschau();
    });
    vw.addEventListener("click", async (ev) => {
      const b = ev.target.closest("button");
      if (!b) return;
      const d = b.dataset;
      if (d.k === "hh-edit") return this._hhEdit();
      if (d.k === "hh-cancel") return (this.$("hh-modal").hidden = true);
      if (d.k === "hh-save") return this._hhSpeichern();
      if (d.hhTab) {
        vw.querySelectorAll("[data-hh-tab]").forEach((x) => x.classList.toggle("on", x === b));
        vw.querySelectorAll("[data-hh-sec]").forEach((x) => (x.hidden = x.dataset.hhSec !== d.hhTab));
        return;
      }
      if (d.hhAdd) return this._hhZeileNeu(d.hhAdd, {});
      if (d.hhVor) return this._hhZeileNeu("wartung", { name: d.hhVor, tage: Number(d.tage) || 365 });
      if (d.hhDel) return b.closest(".hh-ed").remove();
      if (d.hhBereit) return this._hhWs({ aktion: "bereit", ziel: d.hhBereit });
      if (d.hhAbbr) return this._hhWs({ aktion: "abbrechen", ziel: d.hhAbbr });
      if (d.hhErl) return this._hhWs({ aktion: "erledigt", ziel: d.hhErl, datum: heute() });
      if (d.hhAbl) {
        const box = b.closest(".hh-in");
        const wert = Number(String(box.querySelector("[data-hh-wert]").value).replace(",", "."));
        if (!Number.isFinite(wert)) return;
        return this._hhWs({ aktion: "ablesung", ziel: d.hhAbl, datum: box.querySelector("[data-hh-datum]").value || heute(), wert });
      }
      if (d.hhAblDel) {
        if (!confirm("Diese Ablesung löschen?")) return;
        return this._hhWs({ aktion: "ablesung_loeschen", ziel: d.hhAblDel, datum: d.datum });
      }
      if (d.hhVorrat) {
        const box = b.closest(".hh-in");
        const x = Number(String(box.querySelector("input:not([type=date])").value).replace(",", "."));
        if (!Number.isFinite(x) || x < 0) return;
        const [art, wie] = d.hhVorrat.split(":");
        const datum = (box.querySelector("[data-hh-datum]") || {}).value || "";
        return this._hhWs(wie === "dazu" ? { aktion: art, dazu: x, datum } : { aktion: art, wert: x, datum });
      }
      if (d.oelDel) {
        if (!confirm(`${d.oelDel === "tankung" ? "Tankung" : "Eingabe"} vom ${dat(d.datum)} löschen?`)) return;
        return this._hhWs({ aktion: "oel_loeschen", ziel: d.oelDel, datum: d.datum });
      }
      if (d.oelMessen != null) {
        const box = b.closest(".hh-mess");
        const x = Number(String(box.querySelector("[data-oel-cm]").value).replace(",", "."));
        if (!Number.isFinite(x) || x < 0) return;
        return this._hhWs({ aktion: "oel_messen", wert: x, datum: box.querySelector("[data-oel-datum]").value || heute() });
      }
      if (d.tankSave != null) {
        const ed = b.closest("details[data-tank-ed]");
        const t = tankLesen(ed);
        const msg = ed.querySelector("[data-tank-msg]");
        const je = vollJe(t);
        if (!(je > 0)) {
          msg.textContent = "Bitte Maße oder Inhalt eintragen.";
          return;
        }
        if (await this._putSettings({ oeltank: t, oel_tank_l: Math.round(je * t.anzahl) })) {
          msg.textContent = "✓ gespeichert";
          this._hhLaden(true);
        }
        return;
      }
      if (d.k === "hh-hyg-jetzt") return this._hhWs({ aktion: "hygiene_jetzt" });
      if (d.k === "hh-urlaub-an") {
        const bis = this.$("hh-urlaub-bis").value;
        await this._hhWs({ aktion: "urlaub", an: true, datum: bis || "" });
        return this._hhLaden(true);
      }
      if (d.k === "hh-urlaub-aus") {
        await this._hhWs({ aktion: "urlaub", an: false });
        return this._hhLaden(true);
      }
    });
  };

  P._renderHaushalt = function () {
    this._hhSetup();
    if (this._nfZeigen && !this._nfEdit) this._nfZeigen();
    if (!this._hh) {
      this._hhLaden(true);
      return;
    }
    this._hhLaden(false);
    const H = this._hh;
    const s = this._settings || {};
    const sig = JSON.stringify([H, Math.floor(Date.now() / 60000)]);
    if (sig === this._hhSig) return;
    this._hhSig = sig;

    /* Geräte */
    const g = H.geraete || [];
    this._set("hh-g-badge", g.length ? `${fmt(g.length)} Geräte` : "keine");
    this.$("hh-geraete").innerHTML = g.length
      ? g.map((x) => {
          const p = x.plan;
          let st = `<span class="hh-st">bereit zum Planen</span>`;
          let akt = `<button class="primary" data-hh-bereit="${v(x.id)}">▶ Bereit – planen</button>`;
          if (p && p.status === "geplant") {
            const t = new Date(p.start * 1000);
            const inMin = Math.max(0, p.in_min);
            st = `<span class="hh-st blau">⏰ Start ${t.toLocaleTimeString(h.locale(), { hour: "2-digit", minute: "2-digit" })}${inMin > 0 ? ` (in ${inMin >= 60 ? `${Math.floor(inMin / 60)} h ${inMin % 60} min` : `${inMin} min`})` : ""}</span> <span class="hh-st ok">☀️ ${fmt(p.sonne * 100)} %</span>${p.ersparnis_ct > 0.5 ? ` <span class="hh-st ok">spart ${eur(p.ersparnis_ct)}</span>` : ""}`;
            akt = `<button data-hh-abbr="${v(x.id)}">Abbrechen</button>`;
          } else if (p && p.status === "laeuft") {
            st = `<span class="hh-st ok">▶ läuft</span>`;
            akt = `<button data-hh-abbr="${v(x.id)}">Fertig</button>`;
          } else if (p && p.status === "fertig") {
            st = `<span class="hh-st">✔ fertig</span>`;
          }
          return `<div class="hh-row"><div><b>${v(x.name)}</b><small>${fmt(x.leistung)} W · ${fmt(x.dauer, x.dauer % 1 ? 1 : 0)} h · fertig innerhalb ${fmt(x.frist)} h${x.schalter ? ` · ${x.auto ? "startet automatisch" : "Push zum Starten"}` : " · Push zum Starten"}${x.hinweis ? " · ☀️-Hinweis" : ""}</small><div style="margin-top:4px">${st}</div></div><div class="hh-act">${akt}</div></div>`;
        }).join("")
      : `<p class="dim">Noch keine Geräte. Über „Bearbeiten“ z. B. Waschmaschine (2.000 W, 2 h), Trockner oder Spülmaschine eintragen.</p>`;

    /* Wartung */
    const w = H.wartung || [];
    const fae = w.filter((x) => x.in_tagen != null && x.in_tagen <= 0).length;
    this._set("hh-w-badge", fae ? `${fae} fällig` : w.length ? "alles erledigt" : "–");
    this.$("hh-wartung").innerHTML = w.length
      ? w.map((x) => {
          const t = x.in_tagen;
          const cls = t == null ? "" : t < 0 ? "bad" : t <= 14 ? "warn" : "ok";
          const txt = t == null ? "noch nie erledigt" : t < 0 ? `seit ${-t} Tagen überfällig` : t === 0 ? "heute fällig" : `in ${t} Tagen`;
          return `<div class="hh-row"><div><b>${v(x.name)}</b><small>alle ${fmt(x.tage)} Tage · zuletzt ${dat(x.zuletzt)}${x.notiz ? ` · ${v(x.notiz)}` : ""}</small><div style="margin-top:4px"><span class="hh-st ${cls}">${txt}${x.faellig ? ` · ${dat(x.faellig)}` : ""}</span></div></div><div class="hh-act"><button data-hh-erl="${v(x.id)}">✔ erledigt</button></div></div>`;
        }).join("")
      : `<p class="dim">Noch keine Aufgaben. Unter „Bearbeiten“ › Wartung gibt es Vorschläge (Schornsteinfeger, Brenner, Entlüften …).</p>`;

    /* Zähler */
    const z = H.zaehler || [];
    const zbox = this.$("hh-zaehler");
    if (!zbox._fotoOk) {
      zbox._fotoOk = true;
      zbox.addEventListener("change", (ev) => {
        const inp = ev.target.closest && ev.target.closest("[data-hh-foto]");
        if (inp && inp.files && inp.files[0]) this._hhFoto(inp, inp.files[0]);
      });
    }
    this.$("hh-zaehler").innerHTML = z.length
      ? z.map((x) => {
          const hh = x.hoch;
          const last = (x.ablesungen || []).slice(-1)[0];
          const e = x.einheit || "";
          const diff = x.differenz;
          const mon = x.monate || [];
          const mx = Math.max(1e-9, ...mon.map((m) => m[1]));
          const bars = mon.length >= 2 ? `<div class="hh-bars">${mon.map((m) => `<i style="height:${Math.max(3, (m[1] / mx) * 100)}%" title="${m[0]}: ${fmt(m[1], 1)} ${e}"></i>`).join("")}</div><div class="hh-bars-l">${mon.map((m) => `<span>${m[0].slice(5)}</span>`).join("")}</div>` : "";
          return `<div class="hh-z">
            <div class="hh-z-k"><b>${v(x.name)}</b><span class="dim small">${x.sensor ? `📡 ${v(x.sensor)}` : "✍ manuell"} · ${fmt(x.anzahl)} Ablesungen${x.start ? ` · Abrechnung seit ${dat(x.start)}` : ""}</span></div>
            <div class="hh-z-g">
              <div><span>Zählerstand</span><b>${last ? `${fmt(last[1], last[1] % 1 ? 1 : 0)} ${e}` : "–"}</b><small class="dim">${last ? dat(last[0]) : ""}</small></div>
              <div><span>Verbrauch</span><b>${hh ? `${fmt(hh.verbrauch, 0)} ${e}` : "–"}</b><small class="dim">${hh ? `in ${fmt(hh.tage)} Tagen` : "mind. 2 Ablesungen, 7 Tage"}</small></div>
              <div><span>Hochrechnung Jahr</span><b>${hh ? `${fmt(hh.jahr, 0)} ${e}` : "–"}</b></div>
              ${x.kosten_jahr != null ? `<div><span>Kosten Jahr</span><b>${fmt(x.kosten_jahr, 0)} €</b></div>` : ""}
              ${diff != null ? `<div><span>${diff >= 0 ? "Guthaben ca." : "Nachzahlung ca."}</span><b class="${diff >= 0 ? "pos" : "neg"}">${fmt(Math.abs(diff), 0)} €</b><small class="dim">Abschlag ${fmt(x.abschlag, 0)} € · passend ${fmt(x.abschlag_passend, 0)} €</small></div>` : ""}
            </div>
            ${x.auswertung ? "" : bars}
            ${x.sensor ? "" : `<div class="hh-in"><input type="date" data-hh-datum value="${heute()}" max="${heute()}" title="auch ein vergangenes Datum – für vergessene Ablesungen"><input data-hh-wert inputmode="decimal" placeholder="Stand in ${v(e)}"><label class="ghost small hh-foto" title="Zähler fotografieren – die Ziffern werden erkannt und eingetragen (bitte prüfen)" style="cursor:pointer;padding:6px 10px;border-radius:10px;border:1px solid rgba(127,127,127,.35)">📷 Foto<input type="file" accept="image/*" capture="environment" data-hh-foto="${v(x.id)}" data-letzter="${last ? last[1] : ""}" hidden></label><button class="primary" data-hh-abl="${v(x.id)}">Ablesung speichern</button><div class="hh-foto-out" style="flex-basis:100%"></div>${last ? `<button data-hh-abl-del="${v(x.id)}" data-datum="${v(last[0])}" title="Letzte Ablesung löschen">↶ ${dat(last[0])} löschen</button>` : ""}</div>`}
            ${(x.unstimmig || []).length ? `<p class="bad-line">⚠️ Am ${x.unstimmig.map((d) => dat(d)).join(", ")} ist der Stand kleiner als davor – Tippfehler? (Bei einem neuen Zähler ist das richtig.)</p>` : ""}
            ${(x.ablesungen || []).length && !x.sensor ? `<details data-aw="abl-${v(x.id)}" ${(this._hhOffen || {})["abl-" + x.id] ? "open" : ""}><summary class="dim small">Alle Ablesungen (${x.anzahl}) – vergessene einfach mit Datum oben nachtragen</summary><table class="hh-mt"><tr><th>Datum</th><th>Stand</th><th>Verbrauch seit davor</th><th></th></tr>${x.ablesungen.slice().reverse().map((a, i, arr) => { const vor = arr[i + 1]; const d = vor ? a[1] - vor[1] : null; return `<tr><td>${dat(a[0])}</td><td>${fmt(a[1], a[1] % 1 ? 1 : 0)} ${v(e)}</td><td>${d == null ? "–" : `<span class="${d < 0 ? "neg" : ""}">${fmt(d, Math.abs(d) < 10 ? 2 : 0)} ${v(e)}</span>`}</td><td><button class="mini" data-hh-abl-del="${v(x.id)}" data-datum="${v(a[0])}" title="Ablesung löschen">✕</button></td></tr>`; }).join("")}</table></details>` : ""}
            ${auswertungHtml(x.auswertung, e, { id: "z-" + x.id, offen: this._hhOffen, kwh: x.kwh_je > 0 && e.toLowerCase() !== "kwh", heiz: ["gas", "oel", "wp", "waerme", "holz"].includes(x.art) })}
          </div>`;
        }).join("") + `<p class="dim small">Hochrechnung: mit einem ganzen Jahr der echte Verbrauch der letzten 12 Monate; bei Heizung vorher über Grundlast und Gradtage, sonst Ø je Tag × 365.</p>`
      : `<p class="dim">Noch keine Zähler. Über „Bearbeiten“ › Zähler z. B. Strom, Wasser oder Gas mit Preis und Abschlag eintragen.</p>`;

    /* Öl & Holz */
    const vo = H.vorrat || {};
    const o = vo.oel || {};
    const ho = vo.holz || {};
    let vor = "";
    const T = o.tank;
    if (o.aktiv) {
      const pct = Number(o.pct);
      const knapp = Number.isFinite(pct) && pct < (Number(s.oel_warn_pct) || 20);
      const hr = T && Number.isFinite(o.stand_l) ? tankHoehe(T, o.stand_l / Math.max(1, o.tank_l)) : Number.isFinite(pct) ? pct / 100 : 0;
      vor += `<div class="hh-tank">${T ? tankSvg(T, hr, knapp) : `<div class="t oel ${knapp ? "low" : ""}"><i style="height:${Number.isFinite(pct) ? pct : 0}%"></i></div>`}
        <div><b style="font-size:20px">${o.stand_l == null ? (T ? "Erste Messung eintragen" : "Stand eingeben") : `${fmt(o.stand_l)} l`}</b>${Number.isFinite(pct) ? ` <span class="dim">(${fmt(pct)} % von ${fmt(o.tank_l)} l)</span>` : ""}
        ${T && Number.isFinite(o.stand_l) ? `<small class="dim" style="display:block">≈ ${fmt(hr * T.hmax, 0)} cm Füllhöhe${T.anzahl > 1 ? ` · ${T.anzahl} Behälter à ${fmt(T.voll_je)} l` : ""}${o.datum ? ` · Stand vom ${dat(o.datum)}` : ""}</small>` : ""}
        <small class="dim" style="display:block">${o.je_monat != null ? `Verbrauch ca. ${fmt(o.je_monat)} l/Monat (${fmt(o.kosten_monat)} €) · reicht bis ca. ${o.reicht || "–"}` : `Verbrauch wird ${o.sensor ? "aus dem Füllstandsensor" : T ? "aus deinen Messungen" : "aus der Brennerlaufzeit × Düse"} gelernt (ab 14 Tagen).`}</small>
        ${o.je_tag_7 != null || o.je_tag_30 != null ? `<small style="display:block">Ø Verbrauch: <b>${o.je_tag_7 != null ? fmt(o.je_tag_7, 1) : "–"} l/Tag</b> (7 Tage) · <b>${o.je_tag_30 != null ? fmt(o.je_tag_30, 1) : "–"} l/Tag</b> (30 Tage)</small>` : ""}
        ${o.bestellen ? `<small style="display:block">${o.bestellen.in_tagen <= 0 ? "🛒 <b>Jetzt bestellen</b>" : `🛒 Bestellen bis ca. <b>${dat(o.bestellen.bestellen_am)}</b> (in ${fmt(o.bestellen.in_tagen)} Tagen)`} – Reserve ${fmt(o.bestellen.rest_l)} l, leer ca. ${dat(o.bestellen.leer_am)}, passen ca. ${fmt(Math.max(0, o.bestellen.menge_l))} l rein</small>` : ""}
        ${o.sensor ? `<small class="dim" style="display:block">📡 Sensor: jetzt ${o.sensor_l != null ? fmt(o.sensor_l) + " l" : "–"}${o.sensor_cm != null ? ` (${fmt(o.sensor_cm, 1)} cm Abstand)` : ""} · gerechnet wird mit einem ruhigen Wert pro Tag um ${fmt(Number(s.oel_mess_stunde ?? 4))} Uhr${o.sensor_tag ? ` (zuletzt ${dat(o.sensor_tag)})` : ""}; Tankungen erkennt die Hauszentrale selbst.</small>` : ""}</div></div>
        ${o.sensor ? "" : T ? `<div class="hh-in hh-mess"><input type="date" data-oel-datum value="${heute()}" max="${heute()}"><input data-oel-cm inputmode="decimal" placeholder="${T.messart === "abstand" ? "Abstand von oben" : "Füllhöhe"} in cm"><span class="dim small" data-oel-vorschau></span><button class="primary" data-oel-messen>Messung speichern</button></div>
            <div class="hh-in"><input type="date" data-hh-datum value="${heute()}" max="${heute()}"><input inputmode="decimal" placeholder="getankte Liter"><button data-hh-vorrat="oel:dazu">＋ getankt</button><span class="dim small">danach am besten gleich neu messen</span></div>`
          : `<div class="hh-in"><input type="date" data-hh-datum value="${heute()}" max="${heute()}"><input inputmode="decimal" placeholder="Liter"><button data-hh-vorrat="oel:stand">Stand setzen</button><button class="primary" data-hh-vorrat="oel:dazu">＋ getankt</button></div>`}
        ${auswertungHtml(o.auswertung, "l", { id: "oel", offen: this._hhOffen, kwh: true, heiz: true, leer: "Ab der zweiten Messung gibt es hier die Auswertung: Verbrauch je Zeitraum und Monat, Ø je Tag, Kosten und – sobald Außentemperaturen da sind – je Gradtag." })}
        ${(o.messungen || []).length || (o.tankungen || []).length ? (() => {
          const ein = [...(o.messungen || []).map((m) => ({ art: "messung", d: m[0], m })), ...(o.tankungen || []).map((t) => ({ art: "tankung", d: t[0], t }))].sort((a, b) => (a.d < b.d ? 1 : a.d > b.d ? -1 : a.art === "messung" ? -1 : 1));
          return `<details data-aw="oel-ein" ${(this._hhOffen || {})["oel-ein"] ? "open" : ""}><summary class="dim small">Alle Eingaben (${ein.length}) – nachträglich eintragen: einfach das Datum oben ändern</summary><table class="hh-mt"><tr><th>Datum</th><th>Eingabe</th><th>Liter</th><th>verbraucht seit davor</th><th></th></tr>${ein.map((x) => x.art === "messung"
            ? `<tr><td>${dat(x.d)}</td><td>${x.m[1] == null ? "Stand" : `gemessen ${fmt(x.m[1], 1)} cm`}</td><td>${fmt(x.m[2])} l</td><td>${x.m[3] == null ? "–" : fmt(x.m[3]) + " l"}</td><td><button class="mini" data-oel-del="messung" data-datum="${v(x.d)}" title="Eingabe löschen">✕</button></td></tr>`
            : `<tr><td>${dat(x.d)}</td><td>⛽ getankt</td><td>+${fmt(x.t[1])} l</td><td></td><td><button class="mini" data-oel-del="tankung" data-datum="${v(x.d)}" title="Eingabe löschen">✕</button></td></tr>`).join("")}</table><p class="dim small">Alles wird nach jeder Eingabe neu durchgerechnet – egal in welcher Reihenfolge. Eine Tankung am selben Tag wie eine Messung zählt vor der Messung.</p></details>`;
        })() : ""}
        ${o.faktor && Math.abs(o.faktor - 1) > 0.15 && Number(s.oel_aktiv) ? `<p class="dim small">ℹ️ Laut Messung verbraucht der Brenner ${o.faktor > 1 ? "mehr" : "weniger"} als geschätzt – die Düse liegt eher bei ${fmt((Number(s.oel_duese_lh) || 2) * o.faktor, 2)} l/h (Einstellungen › Kessel / Brenner).</p>` : ""}`;
    } else {
      vor += `<p class="dim small">🛢️ Öltank: unten die Form und Maße deines Tanks eintragen – oder unter ⚙ Einstellungen › Haushalt die Tankgröße. Dann rechnet die Hauszentrale Stand, Verbrauch und Reichweite.</p>`;
    }
    // Tankform auch mit Sensor änderbar – ein Abstands-Sensor braucht sie zum Umrechnen in Liter
    vor += tankEditor(T, s);
    if (ho.aktiv) {
      vor += `<div class="hh-tank" style="margin-top:14px"><div class="t"><i style="height:${Math.min(100, ((Number(ho.ster) || 0) / Math.max(1, Number(ho.ster) || 1, 10)) * 100)}%"></i></div>
        <div><b style="font-size:20px">${ho.ster == null ? "Vorrat eingeben" : `${fmt(ho.ster, 1)} Ster`}</b>
        <small class="dim" style="display:block">${ho.je_monat != null ? `Verbrauch ca. ${fmt(ho.je_monat, 2)} Ster/Monat · reicht bis ca. ${ho.reicht || "–"}` : ho.zaehler ? "Verbrauch wird aus der Kamin-Wärmemenge gelernt." : "Ohne Kamin-Wärmemengenzähler bitte den Vorrat ab und zu von Hand setzen."}</small></div></div>
        <div class="hh-in"><input inputmode="decimal" placeholder="Ster"><button data-hh-vorrat="holz:stand">Vorrat setzen</button><button class="primary" data-hh-vorrat="holz:dazu">＋ eingelagert</button></div>`;
    } else {
      vor += `<p class="dim small" style="margin-top:10px">🪵 Holzvorrat: unter ⚙ Einstellungen › Haushalt einschalten.</p>`;
    }
    const vb = this.$("hh-vorrat");
    if (!vb.contains(this.shadowRoot.activeElement)) {
      const offen = !!vb.querySelector("details[data-tank-ed][open]");
      vb.innerHTML = vor;
      if (offen) vb.querySelector("details[data-tank-ed]").open = true;
      this._tankVorschau();
    }

    /* Urlaub */
    const u = H.urlaub || {};
    this._set("hh-u-badge", u.aktiv ? "aktiv" : "aus");
    const ub = this.$("hh-urlaub");
    if (ub && !(ub.contains(this.shadowRoot.activeElement) && this.shadowRoot.activeElement.tagName === "INPUT")) {
      ub.innerHTML = u.aktiv
        ? `<div class="hh-row"><div><b>🏝️ Urlaubsmodus läuft</b><small>${u.bis ? `bis ${new Date(u.bis * 1000).toLocaleString(h.locale(), { weekday: "short", day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" })}` : "bis du ihn ausschaltest"} · Räume auf ${fmt(Number(s.r_abwesend_temp) || 16, 1)} °C · Warmwasser ${Number(s.urlaub_ww) ? `${fmt(Number(s.urlaub_ww))} °C` : "aus"}${(u.lichter || []).length ? ` · ${u.lichter.length} Lichter simulieren Anwesenheit${(u.an || []).length ? ` (gerade an: ${u.an.length})` : ""}` : ""}</small></div><div class="hh-act"><button class="primary" data-k="hh-urlaub-aus">Ich bin zurück</button></div></div>`
        : `<p class="dim small">Ein Schalter für alles: Räume auf Abwesenheits-Temperatur, Warmwasser aus, abends Lichter zufällig an und aus, jeden Abend ein Bericht aufs Handy. Endet automatisch am Rückreisetag – auch als <code>switch.energiezentrale_urlaub</code>.</p>
           <div class="hh-in"><span class="dim small">zurück am</span><input type="datetime-local" data-k="hh-urlaub-bis"><button class="primary" data-k="hh-urlaub-an">🏝️ Urlaub starten</button></div>
           ${(u.lichter || []).length ? "" : `<p class="dim small">Lichter für die Anwesenheits-Simulation unter ⚙ Einstellungen › Urlaub eintragen.</p>`}`;
    }

    /* Stromfresser */
    const sf = H.strom || {};
    this._set("hh-s-badge", !sf.aktiv ? "aus" : sf.grundlast != null ? `Grundlast ${fmt(sf.grundlast)} W` : "misst nachts");
    const sv = sf.verlauf || [];
    const smx = Math.max(1, ...sv.map((x) => x[1]));
    this.$("hh-strom").innerHTML = !sf.aktiv
      ? `<p class="dim">Aus. Unter ⚙ Einstellungen › Haushalt einschalten.</p>`
      : sf.grundlast == null
        ? `<p class="dim">Gemessen wird zwischen 1 und 5 Uhr nachts – morgen früh steht hier deine Grundlast und welche Geräte nachts Strom ziehen.${sf.speicher && !sf.haus_sensor ? " Mit Hausspeicher bitte unter Sensoren „Hausverbrauch gesamt“ zuordnen, sonst sieht der Netzbezug nachts zu klein aus." : ""}</p>`
        : `<div class="hh-z-g"><div><span>Grundlast nachts</span><b>${fmt(sf.grundlast)} W</b></div><div><span>Kosten im Jahr</span><b>${fmt(sf.kosten_jahr)} €</b></div></div>
           ${sv.length >= 2 ? `<div class="hh-sv">${sv.map((x) => `<i style="height:${(x[1] / smx) * 100}%" title="${dat(x[0])}: ${fmt(x[1])} W"></i>`).join("")}</div>` : ""}
           ${(sf.geraete || []).length ? `<table class="hh-log">${sf.geraete.map((g) => `<tr><td>${v(g.name)}</td><td style="text-align:right">${fmt(g.w, g.w < 10 ? 1 : 0)} W</td><td style="text-align:right">${fmt(g.kosten_jahr)} €/Jahr</td><td style="text-align:right">${g.plus != null && Math.abs(g.plus) >= 5 ? `<span class="hh-st ${g.plus > 0 ? "bad" : "ok"}">${g.plus > 0 ? "+" : ""}${fmt(g.plus)} W</span>` : ""}</td></tr>`).join("")}</table><p class="dim small">Geräte mit eigenem Leistungs-Sensor (z. B. Messsteckdosen), Durchschnitt zwischen 1 und 5 Uhr.</p>` : `<p class="dim small">Keine Messsteckdosen gefunden – mit Steckdosen, die Leistung messen, zeigt die Liste, wer nachts Strom zieht.</p>`}`;

    /* Hygiene */
    const hy = H.hygiene || {};
    this._set("hh-hy-badge", !hy.aktiv ? "aus" : hy.laeuft ? "heizt auf" : hy.letzte ? "ok" : "noch nie");
    this.$("hh-hyg").innerHTML = !hy.aktiv
      ? `<p class="dim">Aus. Unter ⚙ Einstellungen › Warmwasser einschalten: einmal pro Woche auf ${fmt(hy.ziel || 60)} °C – möglichst mit Sonnenstrom – als Schutz vor Legionellen, mit Nachweis.</p>`
      : `<div class="hh-row"><div><b>${hy.laeuft ? `🔥 Heizt auf ${fmt(hy.ziel)} °C …` : `Zuletzt ${dat(hy.letzte)}`}</b><small>Warmwasser jetzt ${Number.isFinite(hy.temp) ? `${fmt(hy.temp, 1)} °C` : "–"} · nächste ab ${dat(hy.naechste)}</small></div><div class="hh-act">${hy.laeuft ? "" : `<button data-k="hh-hyg-jetzt">Jetzt aufheizen</button>`}</div></div>
         ${(hy.log || []).length ? `<table class="hh-log">${hy.log.map((l) => `<tr><td>${dat(l.datum)}</td><td>${v(l.uhr)}</td><td>${fmt(l.temp, 1)} °C</td><td>${l.sonne ? "☀️ Sonne" : "🔌 Netz"}</td></tr>`).join("")}</table>` : ""}`;
  };

  /* ---------------- Editor */
  P._hhZeile = function (art, x) {
    if (art === "geraete")
      return `<div class="hh-ed" data-art="geraete" data-id="${v(x.id)}">
        <label>Name<input data-f="name" value="${v(x.name)}" placeholder="Waschmaschine"></label>
        <label>Leistung (W)<input data-f="leistung" type="number" min="10" step="10" value="${v(x.leistung ?? 2000)}"></label>
        <label>Laufzeit (h)<input data-f="dauer" type="number" min="0.25" step="0.25" value="${v(x.dauer ?? 2)}"></label>
        <label>Fertig innerhalb (h)<input data-f="frist" type="number" min="1" max="48" step="1" value="${v(x.frist ?? 12)}"></label>
        <label>Schalter / Steckdose (optional)<input data-f="schalter" list="hh-dl-sw" value="${v(x.schalter)}" placeholder="switch.waschmaschine"></label>
        <label>Bereit-Entität (optional)<input data-f="bereit" list="hh-dl-b" value="${v(x.bereit)}" placeholder="input_boolean.wm_bereit"></label>
        <label class="cb"><input type="checkbox" data-f="auto" ${x.auto ? "checked" : ""}> automatisch starten</label>
        <label class="cb"><input type="checkbox" data-f="hinweis" ${x.hinweis !== false ? "checked" : ""}> Push bei genug Sonne</label>
        <button class="del" data-hh-del="1">🗑</button></div>`;
    if (art === "zaehler")
      return `<div class="hh-ed" data-art="zaehler" data-id="${v(x.id)}">
        <label>Name<input data-f="name" value="${v(x.name)}" placeholder="Strom"></label>
        <label>Art<select data-f="art">${[["strom", "Strom"], ["wp", "Strom Wärmepumpe"], ["gas", "Gas"], ["waerme", "Wärme (Wärmemengenzähler)"], ["wasser", "Wasser"], ["oel", "Heizöl"], ["holz", "Holz"], ["sonstiges", "Sonstiges"]].map(([k, t]) => `<option value="${k}" ${x.art === k ? "selected" : ""}>${t}</option>`).join("")}</select></label>
        <label>Einheit<input data-f="einheit" value="${v(x.einheit)}" placeholder="kWh"></label>
        <label>Sensor (optional)<input data-f="sensor" list="hh-dl-z" value="${v(x.sensor)}" placeholder="sensor.stromzaehler_bezug"></label>
        <label>Preis (€)<input data-f="preis" type="number" min="0" step="0.0001" value="${v(x.preis ?? "")}"></label>
        <label>Preis gilt je<select data-f="preis_basis"><option value="einheit">Einheit (z. B. m³)</option><option value="kwh" ${x.preis_basis === "kwh" ? "selected" : ""}>kWh (wie auf der Gasrechnung)</option></select></label>
        <label>kWh je Einheit<input data-f="kwh_je" type="number" min="0" step="0.01" value="${v(x.kwh_je ?? "")}" placeholder="Gas ≈ 10,5 (Brennwert × Zustandszahl)"></label>
        <label>Wärmemengenzähler (für JAZ)<input data-f="waerme_zaehler" value="${v(x.waerme_zaehler || "")}" placeholder="Name/ID des Wärme-Zählers"></label>
        <label>Grundgebühr (€/Jahr)<input data-f="grund_jahr" type="number" min="0" step="1" value="${v(x.grund_jahr ?? "")}"></label>
        <label>Abschlag (€/Monat)<input data-f="abschlag" type="number" min="0" step="1" value="${v(x.abschlag ?? "")}"></label>
        <label>Abrechnung seit<input data-f="start" type="date" value="${v(x.start)}"></label>
        <button class="del" data-hh-del="1">🗑</button></div>`;
    return `<div class="hh-ed" data-art="wartung" data-id="${v(x.id)}">
        <label>Aufgabe<input data-f="name" value="${v(x.name)}" placeholder="Schornsteinfeger"></label>
        <label>alle … Tage<input data-f="tage" type="number" min="1" step="1" value="${v(x.tage ?? 365)}"></label>
        <label>zuletzt erledigt<input data-f="zuletzt" type="date" value="${v(x.zuletzt)}"></label>
        <label>Notiz<input data-f="notiz" value="${v(x.notiz)}"></label>
        <button class="del" data-hh-del="1">🗑</button></div>`;
  };

  P._hhZeileNeu = function (art, x) {
    const box = this.$(art === "geraete" ? "hh-g-rows" : art === "zaehler" ? "hh-z-rows" : "hh-w-rows");
    box.insertAdjacentHTML("beforeend", this._hhZeile(art, x));
  };

  P._hhEdit = function () {
    const st = this._hass.states;
    const ids = Object.keys(st).sort();
    const opt = (f) => ids.filter(f).map((e) => `<option value="${e}">${escapeHtml((st[e].attributes || {}).friendly_name || "")}</option>`).join("");
    this.shadowRoot.querySelector("#hh-dl-sw").innerHTML = opt((e) => /^(switch|input_boolean|button)\./.test(e));
    this.shadowRoot.querySelector("#hh-dl-b").innerHTML = opt((e) => /^(input_boolean|binary_sensor)\./.test(e));
    this.shadowRoot.querySelector("#hh-dl-z").innerHTML = opt((e) => e.startsWith("sensor.") && /total/.test(String((st[e].attributes || {}).state_class || "")));
    const c = (this._settings || {}).haushalt || {};
    this.$("hh-g-rows").innerHTML = (c.geraete || []).map((x) => this._hhZeile("geraete", x)).join("");
    this.$("hh-z-rows").innerHTML = (c.zaehler || []).map((x) => this._hhZeile("zaehler", x)).join("");
    this.$("hh-w-rows").innerHTML = (c.wartung || []).map((x) => this._hhZeile("wartung", x)).join("");
    const vorh = new Set((c.wartung || []).map((x) => x.name));
    this.$("hh-w-vorschlag").innerHTML = ((this._hh || {}).vorschlaege || []).filter((x) => !vorh.has(x.name)).map((x) => `<button data-hh-vor="${v(x.name)}" data-tage="${x.tage}">＋ ${v(x.name)}</button>`).join("");
    this.$("hh-msg").textContent = "";
    this.$("hh-modal").hidden = false;
  };

  P._hhSpeichern = async function () {
    const lesen = (art) =>
      [...this.shadowRoot.querySelectorAll(`.hh-ed[data-art="${art}"]`)].map((ed) => {
        const o = { id: ed.dataset.id || "" };
        ed.querySelectorAll("[data-f]").forEach((i) => {
          o[i.dataset.f] = i.type === "checkbox" ? i.checked : i.type === "number" ? (i.value === "" ? 0 : Number(i.value)) : i.value.trim();
        });
        return o;
      }).filter((o) => o.name);
    const r = await this._hhWs({ aktion: "speichern", haushalt: { geraete: lesen("geraete"), zaehler: lesen("zaehler"), wartung: lesen("wartung") } });
    if (r) this.$("hh-modal").hidden = true;
  };

  /* ---------------- Übersicht: Wochenprognose + Heizkreis */
  P._renderWoche = async function () {
    const s = this._settings || {};
    const art = s.woche_anzeige || "beides";
    const card = this.$("hh-woche-card");
    if (!card) return;
    if (!card._ok) {
      card._ok = true;
      card.addEventListener("click", async (ev) => {
        const b = ev.target.closest("[data-woche]");
        if (!b) return;
        const neu = b.dataset.woche;
        if (neu === "aus" && !confirm("Wochenprognose ausblenden? Wieder einschalten unter ⚙ Einstellungen › Haushalt.")) return;
        try {
          const r = await this._hass.callWS({ type: "s21_heizung/set_settings", settings: { woche_anzeige: neu } });
          if (r && r.settings) this._settings = { ...(this._settings || {}), ...r.settings };
        } catch (e) {
          this._settings = { ...(this._settings || {}), woche_anzeige: neu };
        }
        this._wocheZeit = 0;
        this._renderWoche();
      });
    }
    card.hidden = art === "aus";
    if (art === "aus") return;
    card.querySelectorAll("[data-woche]").forEach((b) => b.classList.toggle("on", b.dataset.woche === art));
    if (!this._woche || this._woche.art !== art || !this._wocheZeit || Date.now() - this._wocheZeit > 600000) {
      this._wocheZeit = Date.now();
      try {
        const r = await this._hass.callWS({ type: "s21_heizung/haushalt", aktion: "woche" });
        this._woche = r.woche;
      } catch (e) {
        return;
      }
    }
    const W = this._woche || {};
    const tage = W.tage || [];
    const mxPv = Math.max(1, ...tage.map((t) => Number(t.pv_kwh) || 0));
    const mxW = Math.max(1, ...tage.map((t) => Number(t.waerme_kwh) || 0));
    const beides = W.art === "beides";
    const html = `<div class="hh-wk">${tage.map((t, i) => {
      const d = new Date(t.datum + "T12:00");
      const w = t.code != null ? wmo(t.code, 1) : null;
      const pv = Number(t.pv_kwh);
      const pvBar = `<div><div class="bar pv" title="PV ${Number.isFinite(pv) ? fmt(pv, 1) : "–"} kWh"><i style="height:${Number.isFinite(pv) ? (pv / mxPv) * 100 : 0}%"></i></div><span class="v">${Number.isFinite(pv) ? fmt(pv, pv < 10 ? 1 : 0) : "–"}<small> kWh</small></span></div>`;
      const wa = Number(t.waerme_kwh);
      const waBar = beides ? `<div><div class="bar wa" title="Wärmebedarf ${Number.isFinite(wa) ? fmt(wa, 0) : "–"} kWh, davon ${fmt(t.sonne_waerme_kwh || 0, 1)} kWh mit Sonne"><i style="height:${Number.isFinite(wa) ? (wa / mxW) * 100 : 0}%"></i><b style="height:${Number.isFinite(wa) ? ((Number(t.sonne_waerme_kwh) || 0) / mxW) * 100 : 0}%"></b></div><span class="v">${Number.isFinite(wa) ? fmt(wa, 0) : "–"}<small> kWh</small></span></div>` : "";
      return `<div class="hh-wd"><span class="n">${i === 0 ? "Heute" : TAGE_K[d.getDay()]}</span><span class="i" title="${w ? escapeHtml(w.text) : ""}">${w ? w.icon : "·"}</span>
        <span class="tt">${t.tmax != null ? `${fmt(t.tmax)}° / ${fmt(t.tmin)}°` : "–"}</span>
        <div class="hh-wbars">${pvBar}${waBar}</div>
        ${beides && Number.isFinite(wa) ? `<span class="q">☀️ deckt ${fmt(t.deckung_pct)} %</span>` : `<span class="q">${t.sonne_h != null ? `${fmt(t.sonne_h, 1)} h Sonne` : ""}</span>`}
      </div>`;
    }).join("")}</div>
    <div class="hh-wleg"><span><i style="background:#f9a825"></i>PV-Ertrag${tage.some((t) => t.pv_quelle === "geschätzt") ? " (ab Tag 3 aus der Wettervorhersage geschätzt)" : ""}</span>${beides ? `<span><i style="background:#ff8a65"></i>Wärmebedarf des Hauses</span><span><i style="background:#ffd54f"></i>davon mit Sonnenstrom über den Miner</span>` : ""}</div>`;
    const box = this.$("hh-woche");
    if (box.innerHTML !== html) box.innerHTML = html;
    this._set("hh-woche-titel", beides ? "Prognose für 7 Tage – Solar & Wärme" : "Prognose für 7 Tage – Solar");
  };

  P._renderHeizkreis = function () {
    const a = ((this.st("status") || {}).attributes || {}).haushalt_kurz || {};
    const k = a.heizkreis || {};
    const card = this.$("hh-hk-card");
    if (!card) return;
    const hat = k.vorlauf != null || k.ruecklauf != null || k.puffer_vorlauf != null;
    card.hidden = !hat;
    if (!hat) return;
    const t = (x) => (Number.isFinite(Number(x)) && x != null ? `${fmt(Number(x), 1)} °C` : "–");
    this._set("hh-hk-badge", k.pumpe === false ? "Pumpe aus" : k.quelle === "puffer" ? "aus dem Puffer" : k.quelle === "kessel" ? "über den Kessel" : "läuft");
    const html = `
      <div class="gw-stat"><span>Vorlauf Heizung</span><b>${t(k.vorlauf)}</b></div>
      <div class="gw-stat"><span>Rücklauf Heizung</span><b>${t(k.ruecklauf)}</b></div>
      <div class="gw-stat"><span>Spreizung</span><b>${k.spreizung != null ? `${fmt(k.spreizung, 1)} K` : "–"}</b></div>
      ${k.puffer_vorlauf != null ? `<div class="gw-stat"><span>Puffer → Heizung</span><b>${t(k.puffer_vorlauf)}</b></div>` : ""}
      ${k.kw != null ? `<div class="gw-stat"><span>Wärme an die Heizkörper</span><b>${fmt(k.kw, 1)} kW</b><small>heute ${fmt(k.heute_kwh, 1)} kWh${k.gestern_kwh != null ? ` · gestern ${fmt(k.gestern_kwh, 1)} kWh` : ""}</small></div>` : `<div class="gw-stat"><span>Wärmeleistung</span><b>–</b><small>mit Durchfluss-Sensor oder Nenn-Durchfluss (⚙ Haushalt) wird die Wärme gemessen</small></div>`}`;
    const box = this.$("hh-hk");
    if (box.innerHTML !== html) box.innerHTML = html;
  };

  /* ---------------- Check-Tab: Fehlerbericht, Fühler-Check, Tagesbericht, Update */
  P._extrasSetup = function () {
    const root = this.shadowRoot;
    if (root._extrasOk) return;
    root._extrasOk = true;
    const msg = (k, t) => this._set(k, t);
    const bericht = async () => {
      const r = await this._hass.callWS({ type: "s21_heizung/haushalt", aktion: "fehlerbericht", notiz: (this.$("fb-notiz").value || "").trim() });
      const d = r.bericht || {};
      const kurz = [
        `Hauszentrale ${d.version} · Home Assistant ${d.home_assistant}`,
        d.beschreibung ? `Beschreibung: ${d.beschreibung}` : "",
        `Anwendung/Status: ${((d.regelung || {}).status) || "–"}`,
        (d.fuehler_check || []).length ? `Fühler-Check: ${d.fuehler_check.map((x) => `${x.name}: ${x.text}`).join(" | ")}` : "Fühler-Check: ok",
        (d.waechter || []).length ? `Wächter: ${d.waechter.map((x) => x.titel).join(" | ")}` : "",
      ].filter(Boolean).join("\n");
      return { kurz, json: JSON.stringify(d, null, 2) };
    };
    const kopie = this.$("fb-kopie");
    if (!kopie) return;
    kopie.addEventListener("click", async () => {
      try {
        const b = await bericht();
        const text = `${b.kurz}\n\n\`\`\`\n${b.json.slice(0, 60000)}\n\`\`\``;
        try {
          await navigator.clipboard.writeText(text);
          msg("fb-msg", "✓ In die Zwischenablage kopiert – einfach in die Gruppe einfügen.");
        } catch (e) {
          this._dl(`energiezentrale-fehlerbericht.txt`, text, "text/plain");
          msg("fb-msg", "Kopieren nicht erlaubt – als Datei gespeichert.");
        }
      } catch (e) {
        msg("fb-msg", `Fehler: ${e.message || e}`);
      }
    });
    this.$("fb-datei").addEventListener("click", async () => {
      try {
        const b = await bericht();
        this._dl(`energiezentrale-fehlerbericht-${new Date().toISOString().slice(0, 10)}.txt`, `${b.kurz}\n\n${b.json}`, "text/plain");
        msg("fb-msg", "✓ Gespeichert.");
      } catch (e) {
        msg("fb-msg", `Fehler: ${e.message || e}`);
      }
    });
    this.$("tb-vorschau").addEventListener("click", async () => {
      try {
        const r = await this._hass.callWS({ type: "s21_heizung/haushalt", aktion: "bericht_vorschau" });
        this.$("tb-text").textContent = `${r.titel}\n${r.text}`;
      } catch (e) {
        msg("tb-msg", `Fehler: ${e.message || e}`);
      }
    });
    this.$("tb-senden").addEventListener("click", async () => {
      try {
        const r = await this._hass.callWS({ type: "s21_heizung/haushalt", aktion: "bericht_senden" });
        this.$("tb-text").textContent = `${r.titel}\n${r.text}`;
        msg("tb-msg", r.ok ? "✓ Gesendet." : "Nicht gesendet – unter ⚙ Push-Nachrichten einen Dienst wählen.");
      } catch (e) {
        msg("tb-msg", `Fehler: ${e.message || e}`);
      }
    });
    this.$("up-pruefen").addEventListener("click", async () => {
      try {
        const r = await this._hass.callWS({ type: "s21_heizung/haushalt", aktion: "update_pruefen" });
        msg("tb-msg", r.update ? `Neue Version ${r.update.version} verfügbar.` : "Du hast die aktuelle Version.");
        this._upSig = "";
      } catch (e) {
        msg("tb-msg", `Fehler: ${e.message || e}`);
      }
    });
  };

  P._dl = function (name, text, typ) {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([text], { type: `${typ};charset=utf-8` }));
    a.download = name;
    document.body.appendChild(a);
    a.click();
    a.remove();
  };

  P._renderExtras = function () {
    this._extrasSetup();
    const A = (this.st("status") || {}).attributes || {};
    const s = this._settings || {};
    /* Fühler-Check */
    const fc = A.fuehler || [];
    const box = this.$("fc-body");
    if (box) {
      this._set("fc-badge", !Number(s.fuehler_check ?? 1) ? "aus" : fc.length ? `${fc.length} Hinweis${fc.length > 1 ? "e" : ""}` : "alles ok");
      const ic = { vertauscht: "🔀", eingefroren: "🧊", weg: "📵", einheit: "📏", bereich: "⚡" };
      const html = fc.length
        ? fc.map((x) => `<div class="fc-row"><i>${ic[x.art] || "⚠️"}</i><div><b>${v(x.name)}</b><small>${v(x.text)}</small></div></div>`).join("")
        : `<p class="dim">${Number(s.fuehler_check ?? 1) ? "Keine Auffälligkeiten. Geprüft wird jede Minute: nicht erreichbar, eingefroren, unplausible Werte, falsche Einheit und vertauschte Fühlerpaare (Puffer oben/unten, Miner-Zulauf/-Rücklauf, Kamin, Heizkreis)." : "Ausgeschaltet."}</p>`;
      if (box.innerHTML !== html) box.innerHTML = html;
    }
    /* Abzeichen, Status */
    const X = A.ex2 || {};
    const ac = this.$("abz-card");
    if (ac) {
      const az = X.abzeichen || [];
      const sig = JSON.stringify([az, X.woche, X.neg, X.raum, X.klappe, X.saison, X.saison_auto]);
      if (sig !== this._abzSig) {
        this._abzSig = sig;
        const n = az.filter((a) => a.stufe > 0).length;
        this._set("abz-badge", Number(s.abzeichen_aktiv ?? 1) ? `${n} von ${az.length}` : "aus");
        const st = [];
        if (X.neg) st.push(`<span class="neg">💸 Negativer Strompreis – alles läuft</span>`);
        if (X.raum && X.raum.temp != null) st.push(`<span class="${X.raum.status === "zu_heiss" || X.raum.status === "frost" ? "warn" : ""}">🌡️ Aufstellraum ${fmt(X.raum.temp, 1)} °C${X.raum.status === "drosselt" ? " – gedrosselt" : X.raum.status === "zu_heiss" ? " – zu heiß, aus" : X.raum.status === "frost" ? " – Frostgefahr" : ""}</span>`);
        if (X.klappe && X.klappe.grund) st.push(`<span>🌀 Abluft ${X.klappe.haus ? "ins Haus" : "nach draußen"} · ${v(X.klappe.grund)}</span>`);
        if (X.saison_auto && X.saison) st.push(`<span>${X.saison === "sommer" ? "☀️ Sommerbetrieb" : "❄️ Heizsaison"} (automatisch)</span>`);
        this.$("abz-status").innerHTML = st.length ? `<div class="abz-st">${st.join("")}</div>` : "";
        const w = X.woche || {};
        this.$("abz-woche").innerHTML = w.ziel ? `<div class="abz-w"><div class="hh-z-k"><b>Wochenziel</b><span class="dim small">${fmt(w.sats)} von ${fmt(w.ziel)} sats seit Montag</span></div><div class="bar"><i style="width:${w.pct || 0}%"></i></div></div>` : "";
        this.$("abz-grid").innerHTML = az.map((a) => `<div class="abz s${a.stufe}"><div class="k"><span style="${a.stufe ? "" : "filter:grayscale(1);opacity:.5"}">${a.symbol}</span><div><b>${v(a.name)}</b><small>${a.stufe ? `${a.stufe_name}` : "noch nicht erreicht"}</small></div></div>
          <div class="bar"><i style="width:${a.pct}%"></i></div><div class="t">${fmt(a.wert, a.wert < 100 ? 1 : 0)}${a.naechste ? ` / ${fmt(a.naechste)}` : ""} ${v(a.einheit)}</div></div>`).join("");
        ac.hidden = !Number(s.abzeichen_aktiv ?? 1) && !st.length;
      }
    }
    this._set("tb-badge", Number(s.bericht_aktiv) ? `täglich ${String(Number(s.bericht_uhr) || 20).padStart(2, "0")}:${String(Number(s.bericht_min) || 0).padStart(2, "0")}` : "aus");
    /* Update-Banner */
    const up = A.update;
    const ub = this.$("hh-update");
    if (ub) {
      const weg = up && localStorage.getItem("ez_update_weg") === up.version;
      const sig = JSON.stringify([up, weg]);
      if (sig !== this._upSig) {
        this._upSig = sig;
        ub.hidden = !up || weg;
        ub.innerHTML = up ? `<span>🚀</span><b>Neue Version ${v(up.version)} verfügbar</b><span class="dim small">${v(up.datum || "")}</span>${up.url ? `<a href="${v(up.url)}" target="_blank" rel="noopener">Ansehen</a>` : ""}<button class="x" data-upweg title="Für diese Version ausblenden">✕</button>${up.text ? `<details><summary>Was ist neu?</summary><pre>${v(up.text)}</pre></details>` : ""}` : "";
        const x = ub.querySelector("[data-upweg]");
        if (x) x.addEventListener("click", () => { try { localStorage.setItem("ez_update_weg", up.version); } catch (e) { /* egal */ } this._upSig = ""; this._renderExtras(); });
      }
    }
  };

  /* ---------------- Zählerstand per Foto: Texterkennung (Tesseract, läuft im Browser) – Ergebnis zum Prüfen eintragen */
  P._hhFoto = async function (inp, datei) {
    const box = inp.closest(".hh-in");
    const out = box.querySelector(".hh-foto-out");
    const feld = box.querySelector("[data-hh-wert]");
    const letzter = Number(inp.dataset.letzter);
    const url = URL.createObjectURL(datei);
    out.innerHTML = `<div style="display:flex;gap:10px;align-items:flex-start;flex-wrap:wrap;margin-top:6px"><img src="${url}" style="max-width:240px;max-height:180px;border-radius:10px;cursor:zoom-in" title="antippen zum Vergrößern"><div class="small" data-hh-ocr>🔎 Ziffern werden erkannt …</div></div>`;
    out.querySelector("img").addEventListener("click", (e) => { e.target.style.maxWidth = e.target.style.maxWidth === "100%" ? "240px" : "100%"; e.target.style.maxHeight = e.target.style.maxHeight === "none" ? "180px" : "none"; });
    const info = out.querySelector("[data-hh-ocr]");
    try {
      const zahlen = await hhZiffernLesen(datei);
      const kand = hhKandidaten(zahlen, Number.isFinite(letzter) && inp.dataset.letzter !== "" ? letzter : null);
      if (!kand.length) {
        info.innerHTML = `Keine Ziffern sicher erkannt – bitte vom Foto abtippen.`;
        return;
      }
      feld.value = String(kand[0]).replace(".", ",");
      feld.focus();
      info.innerHTML = `Erkannt: <b>${fmt(kand[0], kand[0] % 1 ? 1 : 0)}</b> – bitte mit dem Foto vergleichen und dann „Ablesung speichern“.${kand.length > 1 ? `<br>Andere Möglichkeiten: ${kand.slice(1, 5).map((k) => `<button class="mini" data-hh-kand="${k}">${fmt(k, k % 1 ? 1 : 0)}</button>`).join(" ")}` : ""}`;
      info.querySelectorAll("[data-hh-kand]").forEach((b) => b.addEventListener("click", (e) => { e.preventDefault(); feld.value = String(b.dataset.hhKand).replace(".", ","); }));
    } catch (e) {
      info.innerHTML = `Texterkennung nicht verfügbar (${escapeHtml(e.message || String(e))}) – bitte vom Foto abtippen. Sie braucht beim ersten Mal Internet.`;
    }
  };
}

/* Bild für die Erkennung vorbereiten: verkleinern, Graustufen, Kontrast strecken */
async function hhBildVorbereiten(datei) {
  const bmp = await createImageBitmap(datei);
  const f = Math.min(1, 1600 / Math.max(bmp.width, bmp.height));
  const c = document.createElement("canvas");
  c.width = Math.round(bmp.width * f);
  c.height = Math.round(bmp.height * f);
  const g = c.getContext("2d");
  g.drawImage(bmp, 0, 0, c.width, c.height);
  const d = g.getImageData(0, 0, c.width, c.height);
  let min = 255, max = 0;
  const grau = new Uint8ClampedArray(d.width * d.height);
  for (let i = 0; i < grau.length; i++) {
    const v = 0.299 * d.data[i * 4] + 0.587 * d.data[i * 4 + 1] + 0.114 * d.data[i * 4 + 2];
    grau[i] = v;
    if (v < min) min = v;
    if (v > max) max = v;
  }
  const spanne = Math.max(1, max - min);
  for (let i = 0; i < grau.length; i++) {
    const v = ((grau[i] - min) / spanne) * 255;
    d.data[i * 4] = d.data[i * 4 + 1] = d.data[i * 4 + 2] = v;
  }
  g.putImageData(d, 0, 0);
  return c;
}

let _hhTess = null;
function hhTesseractLaden() {
  if (window.Tesseract) return Promise.resolve(window.Tesseract);
  if (_hhTess) return _hhTess;
  _hhTess = new Promise((ok, nein) => {
    const sc = document.createElement("script");
    sc.src = "https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js";
    sc.onload = () => (window.Tesseract ? ok(window.Tesseract) : nein(new Error("Tesseract fehlt")));
    sc.onerror = () => { _hhTess = null; nein(new Error("Texterkennung konnte nicht geladen werden")); };
    document.head.appendChild(sc);
  });
  return _hhTess;
}

async function hhZiffernLesen(datei) {
  const T = await hhTesseractLaden();
  const bild = await hhBildVorbereiten(datei);
  const w = await T.createWorker("eng");
  try {
    await w.setParameters({ tessedit_char_whitelist: "0123456789,. " });
    const r = await w.recognize(bild);
    return String((r && r.data && r.data.text) || "");
  } finally {
    await w.terminate();
  }
}

/* Aus dem erkannten Text plausible Zählerstände: Ziffernfolgen (Leerzeichen zwischen Walzen zusammenziehen),
   bevorzugt ≥ letzter Stand und nicht absurd weit darüber. */
export function hhKandidaten(text, letzter) {
  const t = String(text || "");
  const lesen = (x) => [...x.matchAll(/\d+(?:[.,]\d{1,3})?/g)].map((m) => Number(m[0].replace(",", "."))).filter((x) => Number.isFinite(x) && x >= 10);
  // einmal wie erkannt, einmal mit zusammengezogenen Walzen-Ziffern („0 1 2 3 4“ → 1234)
  const zahlen = [...lesen(t), ...lesen(t.replace(/(\d)[ \t]+(?=\d)/g, "$1"))];
  const eindeutig = [...new Set(zahlen)];
  const bewertung = (x) => {
    if (letzter == null) return -String(Math.trunc(x)).length;
    if (x < letzter) return 1e9 + (letzter - x);
    return (x - letzter) / Math.max(1, letzter);
  };
  return eindeutig.filter((x) => letzter == null || x <= letzter * 3 + 1000).sort((a, b) => bewertung(a) - bewertung(b));
}
