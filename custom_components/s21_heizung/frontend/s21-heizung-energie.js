/* Hauszentrale – Energiemanager (Rangfolge, Wallbox), Netzladen, PV-Überwachung, Tarif-Rechner */
import { AKKU_HTML } from "./s21-heizung-mehr.js?v=7.0.6";

export const EM_HTML = `
    <section class="card" data-k="em-card">
      <div class="card-head"><h3>Energiemanager</h3><div class="chips em-an"><button data-em-an="1">An</button><button data-em-an="0">Aus</button></div></div>
      <p class="dim small">Wer bekommt den Sonnenstrom zuerst? Reihenfolge mit ▲▼ oder per Ziehen ändern. „Fest“ (Sofort, Sonne + Minimum, eilendes Ziel) nimmt auch Netzstrom, alles andere nur Überschuss.</p>
      <div class="em-kopf" data-k="em-kopf"></div>
      <div class="em-list" data-k="em-list"></div>
      <div class="ed-actions static"><button class="ghost" data-k="em-neu">＋ Verbraucher hinzufügen</button></div>
    </section>
    <div class="modal" data-k="em-modal" hidden>
      <div class="modal-box">
        <div class="card-head"><h3 data-k="em-m-titel">Verbraucher</h3><button class="ghost small" data-k="em-m-close">✕</button></div>
        <div class="em-form" data-k="em-form"></div>
        <div class="ed-actions static"><button class="primary" data-k="em-m-save">Speichern</button><button class="ghost" data-k="em-m-cancel">Abbrechen</button><span class="ed-msg" data-k="em-m-msg"></span></div>
      </div>
    </div>`;

export const EXTRA_HTML = `
    <div class="grid sl-grid">
      <section class="card">
        <div class="card-head"><h3>PV-Überwachung</h3><span class="badge" data-k="pc-badge">–</span></div>
        <div data-k="pc-body"></div>
      </section>
${AKKU_HTML}
      <section class="card">
        <h3>Lohnt ein dynamischer Stromtarif?</h3>
        <p class="dim small">Rechnet deinen echten Netzbezug der letzten 12 Monate Stunde für Stunde mit den Börsenpreisen nach – einmal wie er war und einmal, wenn der Miner seinen Netzstrom in die billigsten Stunden legt.</p>
        <div class="tr-form">
          <label>Festpreis heute<span><input type="number" step="0.1" data-trs="strompreis_ct"> ct/kWh</span></label>
          <label>Grundgebühr heute<span><input type="number" step="0.5" data-trs="tarif_grund_fest"> €/Monat</span></label>
          <label>Aufschlag dynamisch (brutto)<span><input type="number" step="0.1" data-trs="tarif_aufschlag_ct"> ct/kWh</span></label>
          <label>Grundgebühr dynamisch<span><input type="number" step="0.5" data-trs="tarif_grund_dyn"> €/Monat</span></label>
          <label>Wärmepumpen-Tarif (nur mit Wärmepumpe)<span><input type="number" step="0.1" data-trs="tarif_wp_ct"> ct/kWh</span></label>
          <label>… Grundpreis + Zähler<span><input type="number" step="0.5" data-trs="tarif_wp_grund"> €/Monat</span></label>
          <label>Preiszone<span><select data-trs="tarif_zone"><option value="DE-LU">Deutschland/Luxemburg</option><option value="AT">Österreich</option><option value="NL">Niederlande</option><option value="BE">Belgien</option><option value="FR">Frankreich</option><option value="CH">Schweiz</option></select></span></label>
        </div>
        <p class="dim small">Aufschlag = alles außer dem Börsenpreis: Netzentgelt, Steuern, Abgaben und Marge des Anbieters, inkl. MwSt. (in Deutschland meist 17–22 ct). Der Börsenpreis wird mit 19 % MwSt. hinzugerechnet.</p>
        <div class="ed-actions static"><button class="primary" data-k="tr-go">Jetzt berechnen</button><span class="ed-msg" data-k="tr-msg"></span></div>
        <div data-k="tr-body"></div>
      </section>
    </div>`;

export const ENERGIE_CSS = `
.em-an button, .em-modi button { padding: 5px 12px; border-radius: 999px; border: 1px solid var(--divider-color, #ccc); background: transparent; color: var(--primary-text-color); font: inherit; font-size: 12.5px; cursor: pointer; }
.em-an button.on, .em-modi button.on { background: var(--s21-orange, #f7931a); border-color: var(--s21-orange, #f7931a); color: #fff; font-weight: 600; }
.em-kopf { display: flex; flex-wrap: wrap; gap: 8px 18px; margin: 8px 0; font-size: 13.5px; color: var(--secondary-text-color); }
.em-kopf b { color: var(--primary-text-color); }
.em-list { display: grid; gap: 8px; }
.em-row { display: grid; grid-template-columns: 34px 40px 1fr auto; gap: 10px; align-items: center; padding: 10px 12px; border-radius: 14px; background: var(--secondary-background-color, rgba(127,127,127,.08)); }
.em-row.drag { opacity: .4; }
.em-row.over { outline: 2px dashed var(--s21-orange, #f7931a); }
.em-row .nr { font-weight: 700; font-size: 18px; text-align: center; color: var(--secondary-text-color); cursor: grab; }
.em-row .ico { font-size: 26px; text-align: center; }
.em-row .name b { display: block; }
.em-row .name small { display: block; color: var(--secondary-text-color); font-size: 12.5px; margin-top: 2px; }
.em-row .zu { text-align: right; font-size: 13px; white-space: nowrap; }
.em-row .zu b { display: block; font-size: 15px; }
.em-row .ctl { grid-column: 3 / -1; display: flex; flex-wrap: wrap; gap: 6px; align-items: center; justify-content: space-between; }
.em-modi { display: flex; flex-wrap: wrap; gap: 5px; }
.em-btns { display: flex; gap: 2px; }
.em-btns button { border: 0; background: transparent; cursor: pointer; font-size: 15px; padding: 4px 6px; color: var(--primary-text-color); border-radius: 8px; }
.em-btns button:hover { background: rgba(127,127,127,.15); }
.em-row.aus-em { opacity: .55; }
.em-form { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 10px 16px; max-height: 60vh; overflow: auto; padding: 2px; }
.em-form [hidden] { display: none !important; }
.em-btns { margin-left: auto; }
.em-form label { display: grid; gap: 4px; font-size: 13px; color: var(--secondary-text-color); }
.em-form input, .em-form select, .tr-form input, .tr-form select { font: inherit; font-size: 14px; padding: 7px 10px; border-radius: 10px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: var(--primary-text-color); min-width: 0; }
.em-form .voll { grid-column: 1 / -1; }
.em-form .hinweis { grid-column: 1 / -1; font-size: 12.5px; color: var(--secondary-text-color); margin: 0; }
.tr-form { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 8px 16px; margin: 8px 0; }
.tr-form label { display: flex; justify-content: space-between; align-items: center; gap: 8px; font-size: 13.5px; }
.tr-form label span { display: flex; align-items: center; gap: 6px; white-space: nowrap; }
.tr-form input { width: 90px; text-align: right; }
.pc-bars { display: flex; align-items: flex-end; gap: 4px; height: 110px; margin: 10px 0 4px; position: relative; }
.pc-bars .d { flex: 1; display: flex; flex-direction: column; justify-content: flex-end; align-items: center; height: 100%; font-size: 10px; color: var(--secondary-text-color); }
.pc-bars .d i { display: block; width: 100%; border-radius: 3px 3px 0 0; background: #3fb950; min-height: 1px; }
.pc-bars .d.schwach i { background: #e5534b; }
.pc-bars .linie { position: absolute; left: 0; right: 0; border-top: 2px dashed rgba(127,127,127,.6); }
.nl-box { margin-top: 12px; padding: 10px 12px; border-radius: 12px; background: rgba(74,144,226,.1); font-size: 13.5px; }
.nl-box b { display: block; margin-bottom: 2px; }
`;

const MODI_TXT = { aus: "Aus", sonne: "Nur Sonne", sonne_min: "Sonne + Minimum", sofort: "Sofort", ziel: "Ziel", an: "Immer an" };
const MODI_TYP = { wallbox: ["aus", "sonne", "sonne_min", "sofort", "ziel"], regelbar: ["aus", "sonne", "an"], schalter: ["aus", "sonne", "an"] };
const ICON = { wallbox: "🚗", regelbar: "♨️", schalter: "🔌", speicher: "🔋", miner: "⛏️", kleinminer: "🎰", waermepumpe: "♨️" };

export function installEnergie(cls, h) {
  const { fmt, escapeHtml } = h;
  const loc = () => h.locale();
  const kw = (w) => (!Number.isFinite(w) ? "–" : Math.abs(w) >= 1000 ? `${fmt(w / 1000, 2)} kW` : `${fmt(w)} W`);
  const P = cls.prototype;

  P._emCfg = function () {
    const em = (this._settings || {}).em;
    const c = em && typeof em === "object" ? em : {};
    const rang = Array.isArray(c.rang) ? [...c.rang] : ["speicher", "miner", "waermepumpe", "kleinminer"];
    if (!rang.includes("waermepumpe")) rang.splice(rang.includes("miner") ? rang.indexOf("miner") + 1 : rang.length, 0, "waermepumpe");
    return { liste: Array.isArray(c.liste) ? c.liste.map((x) => ({ ...x })) : [], rang };
  };

  P._emSave = async function (cfg) {
    const ok = await this._putSettings({ em: cfg });
    this._emSig = null;
    this._renderEm();
    return ok;
  };

  P._energieSetup = function () {
    const card = this.$("em-card");
    if (!card || card._ok) return;
    card._ok = true;
    card.querySelectorAll("[data-em-an]").forEach((b) =>
      b.addEventListener("click", async () => {
        await this._putSettings({ em_aktiv: Number(b.dataset.emAn) });
        this._emSig = null;
        this._renderEm();
      })
    );
    this.$("em-neu").addEventListener("click", () => this._emEdit(null));
    ["em-m-close", "em-m-cancel"].forEach((k) => this.$(k).addEventListener("click", () => (this.$("em-modal").hidden = true)));
    this.$("em-m-save").addEventListener("click", () => this._emEditSave());
    const list = this.$("em-list");
    list.addEventListener("click", (ev) => {
      const b = ev.target.closest("button");
      if (!b) return;
      const row = b.closest("[data-emid]");
      const id = row && row.dataset.emid;
      if (b.dataset.modus) return this._emModus(id, b.dataset.modus);
      if (b.dataset.act === "up" || b.dataset.act === "down") return this._emMove(id, b.dataset.act === "up" ? -1 : 1);
      if (b.dataset.act === "edit") return this._emEdit(id);
      if (b.dataset.act === "del") return this._emDel(id);
    });
    let dragId = null;
    list.addEventListener("dragstart", (ev) => {
      const row = ev.target.closest("[data-emid]");
      if (!row) return;
      dragId = row.dataset.emid;
      row.classList.add("drag");
      ev.dataTransfer.effectAllowed = "move";
      try {
        ev.dataTransfer.setData("text/plain", dragId);
      } catch (e) {}
    });
    list.addEventListener("dragend", () => list.querySelectorAll(".em-row").forEach((r) => r.classList.remove("drag", "over")));
    list.addEventListener("dragover", (ev) => {
      const row = ev.target.closest("[data-emid]");
      if (!row || !dragId) return;
      ev.preventDefault();
      list.querySelectorAll(".em-row").forEach((r) => r.classList.toggle("over", r === row));
    });
    list.addEventListener("drop", (ev) => {
      const row = ev.target.closest("[data-emid]");
      if (!row || !dragId || row.dataset.emid === dragId) return;
      ev.preventDefault();
      const cfg = this._emCfg();
      const rang = cfg.rang.filter((r) => r !== dragId);
      rang.splice(rang.indexOf(row.dataset.emid), 0, dragId);
      cfg.rang = rang;
      dragId = null;
      this._emSave(cfg);
    });
    const tr = this.$("tr-go");
    if (tr) tr.addEventListener("click", () => this._tarifRechnen());
  };

  P._emModus = function (id, modus) {
    const cfg = this._emCfg();
    const e = cfg.liste.find((x) => x.id === id);
    if (!e) return;
    e.modus = modus;
    this._emSave(cfg);
  };

  P._emMove = function (id, d) {
    const cfg = this._emCfg();
    const i = cfg.rang.indexOf(id);
    const j = i + d;
    if (i < 0 || j < 0 || j >= cfg.rang.length) return;
    [cfg.rang[i], cfg.rang[j]] = [cfg.rang[j], cfg.rang[i]];
    this._emSave(cfg);
  };

  P._emDel = function (id) {
    const cfg = this._emCfg();
    const e = cfg.liste.find((x) => x.id === id);
    if (!e || !confirm(`„${e.name}“ aus dem Energiemanager entfernen?`)) return;
    cfg.liste = cfg.liste.filter((x) => x.id !== id);
    cfg.rang = cfg.rang.filter((x) => x !== id);
    this._emSave(cfg);
  };

  /* ---------------------------------------------------------------- Liste */
  P._renderEm = function () {
    const box = this.$("em-list");
    if (!box) return;
    const s = this._settings || {};
    const aktiv = !!Number(s.em_aktiv);
    this.$("em-card").querySelectorAll("[data-em-an]").forEach((b) => b.classList.toggle("on", Number(b.dataset.emAn) === (aktiv ? 1 : 0)));
    const sa = ((this.st("status") || {}).attributes || {}).em || {};
    const live = Object.fromEntries((sa.liste || []).map((x) => [x.id, x]));
    const cfg = this._emCfg();
    const hatAkku = this._akkuList().length > 0;
    const j = this._solarJetzt();
    const zeilen = cfg.rang
      .filter((id) => (id !== "speicher" || hatAkku) && (id !== "waermepumpe" || (!!Number((this._settings || {}).wp_puffer) && (this._settings || {}).kessel !== "wp")) && (id !== "kleinminer" || ((((this.st("status") || {}).attributes || {}).kleinminer || {}).anzahl || 0) > 0))
      .map((id, idx, arr) => {
        let icon = ICON[id] || "🔌";
        let name = "";
        let info = "";
        let modi = "";
        let rechts = "";
        let aus = false;
        let btn = `<button data-act="up" title="nach oben" ${idx === 0 ? "disabled" : ""}>▲</button><button data-act="down" title="nach unten" ${idx === arr.length - 1 ? "disabled" : ""}>▼</button>`;
        if (id === "speicher") {
          name = this._akkuList().length > 1 ? `Hausspeicher (${this._akkuList().length})` : "Hausspeicher";
          info = `${Number.isFinite(j.soc) ? fmt(j.soc) + " %" : ""}${Number.isFinite(j.akku) ? ` · ${j.akku > 30 ? "lädt " + kw(j.akku) : j.akku < -30 ? "entlädt " + kw(-j.akku) : "Ruhe"}` : ""} · lädt selbst, wird nicht gesteuert`;
          rechts = aktiv && sa.speicher_w != null ? `<b>${kw(sa.speicher_w)}</b>reserviert` : "";
        } else if (id === "kleinminer") {
          const k = ((this.st("status") || {}).attributes || {}).kleinminer || {};
          name = `Kleine Miner (${fmt(k.anzahl || 0)})`;
          info = `${fmt(k.laufen || 0)} laufen · ${kw(k.w || 0)} · nur die im Modus „Sonne“`;
          rechts = aktiv && Number.isFinite(k.budget) ? `<b>${kw(k.budget)}</b>Zuteilung` : "";
        } else if (id === "waermepumpe") {
          const s2 = this._settings || {};
          const auto = Number(s2.strat_aktiv) && ["auto", "schwelle"].includes(s2.strat_modus || "auto");
          name = "Wärmepumpe";
          info = !Number(s2.strat_aktiv) ? "nur mit eingeschalteter Strategie (Seite „Strategie“)" : auto ? "🧭 Strategie entscheidet je Tag: vor oder nach dem Miner" : "Platz wie hier eingestellt";
          rechts = aktiv && sa.wp_w != null ? `<b>${kw(sa.wp_w)}</b>Zuteilung` : "";
        } else if (id === "miner") {
          name = this._minerN() > 1 ? `${this._minerN()} Miner` : "Miner";
          info = `${kw(j.miner)} · Regelung wie eingestellt (Heizung/Überschuss)`;
          rechts = aktiv && sa.miner_w != null ? `<b>${kw(sa.miner_w)}</b>Zuteilung` : "";
        } else {
          const e = cfg.liste.find((x) => x.id === id);
          if (!e) return "";
          const l = live[id] || {};
          icon = ICON[e.typ] || "🔌";
          name = e.name;
          aus = e.modus === "aus";
          const teile = [];
          if (e.typ === "wallbox") {
            teile.push(l.verbunden === false ? "kein Auto" : l.verbunden === true ? "Auto verbunden" : "");
            if (l.an && l.amp) teile.push(`${fmt(l.amp)} A × ${fmt(e.phasen || 3)}`);
            if (Number.isFinite(l.auto_soc)) teile.push(`Akku ${fmt(l.auto_soc)} %`);
            if (e.modus === "ziel") teile.push(`Ziel ${fmt(e.ziel_soc)} % bis ${fmt(e.ziel_uhr)} Uhr${l.fehlt_kwh ? ` (fehlen ${fmt(l.fehlt_kwh, 1)} kWh)` : ""}${l.eilt ? " – lädt voll" : ""}${(l.netz_stunden || []).length ? ` · 💶 günstig um ${l.netz_stunden.join(", ")} Uhr` : ""}`);
          } else if (e.typ === "regelbar") teile.push(`${kw(e.min_w)} – ${kw(e.max_w)}`);
          else teile.push(kw(e.watt));
          teile.push(l.an ? `an · ${kw(l.ist_w)}` : "aus");
          info = teile.filter(Boolean).join(" · ");
          modi = `<div class="em-modi">${(MODI_TYP[e.typ] || MODI_TYP.schalter).map((m) => `<button data-modus="${m}" class="${e.modus === m ? "on" : ""}">${MODI_TXT[m]}</button>`).join("")}</div>`;
          rechts = aktiv ? `<b>${kw(l.zuteilung_w)}</b>Zuteilung` : "";
          btn += `<button data-act="edit" title="bearbeiten">✎</button><button data-act="del" title="entfernen">🗑</button>`;
        }
        return `<div class="em-row ${aus ? "aus-em" : ""}" data-emid="${id}" draggable="true"><div class="nr" title="ziehen zum Verschieben">${idx + 1}</div><div class="ico">${icon}</div><div class="name"><b>${escapeHtml(name)}</b><small>${escapeHtml(info)}</small></div><div class="zu">${rechts}</div><div class="ctl">${modi}<div class="em-btns">${btn}</div></div></div>`;
      })
      .join("");
    const kopf = aktiv
      ? `<span>Verteilbar jetzt: <b>${kw(sa.verfuegbar_w)}</b></span><span>Einspeisung: <b>${kw(Math.max(0, -(j.netz || 0)))}</b></span>`
      : `<span>Aus – der Miner regelt wie bisher allein. Einschalten, damit die Reihenfolge gilt.</span>`;
    const sig = zeilen + kopf;
    if (sig === this._emSig) return;
    this._emSig = sig;
    box.innerHTML = zeilen || `<p class="dim">Noch keine Verbraucher – füge z. B. deine Wallbox oder einen Heizstab hinzu.</p>`;
    this.$("em-kopf").innerHTML = kopf;
  };

  /* ---------------------------------------------------------------- Bearbeiten */
  P._emEdit = function (id) {
    const cfg = this._emCfg();
    const e = cfg.liste.find((x) => x.id === id) || { id: "", name: "", typ: "wallbox", modus: "sonne", schalter: "", zahl: "", leistung: "", verbunden: "", auto_soc: "", watt: 2000, min_w: 500, max_w: 3000, prozent: 0, phasen: 3, min_a: 6, max_a: 16, auto_kwh: 60, ziel_soc: 80, ziel_uhr: 7, min_lauf_min: 10, start_s: 120, stopp_s: 300 };
    this._emEditId = id;
    const ids = Object.keys(this._hass.states).sort();
    const dl = (name, doms) => `<datalist id="emdl-${name}">${ids.filter((x) => doms.includes(x.split(".")[0])).map((x) => `<option value="${x}">${escapeHtml(this._hass.states[x].attributes.friendly_name || "")}</option>`).join("")}</datalist>`;
    const ent = (k, label, doms, typen, hint = "") => `<label class="emf" data-typen="${typen}">${label}<input data-emf="${k}" list="emdl-${k}" value="${escapeHtml(e[k] || "")}" placeholder="${doms.join(", ")}.…">${dl(k, doms)}${hint ? `<small>${hint}</small>` : ""}</label>`;
    const num = (k, label, typen, step = 1) => `<label class="emf" data-typen="${typen}">${label}<input type="number" step="${step}" data-emf="${k}" value="${e[k] ?? ""}"></label>`;
    this.$("em-form").innerHTML = `
      <label class="voll">Name<input data-emf="name" value="${escapeHtml(e.name || "")}" placeholder="z. B. Wallbox Garage, Heizstab Puffer"></label>
      <label>Art<select data-emf="typ"><option value="wallbox">🚗 Wallbox / E-Auto</option><option value="regelbar">♨️ Regelbar (Heizstab, Leistung in W oder %)</option><option value="schalter">🔌 Schalter (fester Verbrauch)</option></select></label>
      <label>Modus<select data-emf="modus">${Object.entries(MODI_TXT).map(([m, t]) => `<option value="${m}">${t}</option>`).join("")}</select></label>
      ${ent("schalter", "Schalter zum Ein/Aus (bei Wallbox: Laden erlauben)", ["switch", "input_boolean", "select", "button", "script", "climate", "water_heater"], "wallbox schalter regelbar")}
      ${ent("leistung", "Leistungs-Sensor (W, optional)", ["sensor"], "wallbox schalter regelbar", "Mit Sensor rechnet der Manager mit dem echten Verbrauch.")}
      ${ent("zahl", "Ladestrom (A)", ["number", "input_number"], "wallbox")}
      ${ent("zahl", "Leistung einstellen (W oder %)", ["number", "input_number"], "regelbar")}
      ${num("phasen", "Phasen (1 oder 3)", "wallbox")}
      ${num("min_a", "Mindeststrom (A)", "wallbox")}
      ${num("max_a", "Höchststrom (A)", "wallbox")}
      ${ent("verbunden", "Auto verbunden (optional)", ["binary_sensor", "sensor", "device_tracker", "input_boolean"], "wallbox")}
      ${ent("auto_soc", "Akkustand des Autos (% , optional – für „Ziel“)", ["sensor", "input_number"], "wallbox")}
      ${num("auto_kwh", "Akku des Autos (kWh)", "wallbox")}
      ${num("ziel_soc", "Ziel: Akkustand (%)", "wallbox")}
      ${num("ziel_uhr", "Ziel: bis Uhrzeit (Stunde)", "wallbox")}
      ${num("min_w", "Mindestleistung (W)", "regelbar", 50)}
      ${num("max_w", "Höchstleistung (W)", "regelbar", 50)}
      <label class="emf" data-typen="regelbar"><span><input type="checkbox" data-emf="prozent" ${Number(e.prozent) ? "checked" : ""}> Wert in % statt W</span></label>
      ${num("watt", "Verbrauch, wenn an (W)", "schalter", 50)}
      ${num("min_lauf_min", "Mindestlaufzeit (min)", "wallbox schalter regelbar")}
      ${num("start_s", "Einschalten nach … s genug Sonne", "wallbox schalter regelbar", 10)}
      ${num("stopp_s", "Ausschalten nach … s zu wenig", "wallbox schalter regelbar", 10)}
      <p class="hinweis">Wallbox: Die Integration stellt den Ladestrom stufenweise (230 V × A × Phasen). „Sonne + Minimum“ lädt immer mit dem Mindeststrom und nimmt Überschuss dazu. „Ziel“ lädt mit Sonne und schaltet auf volle Leistung, sobald es sonst bis zur Uhrzeit nicht mehr reicht.</p>`;
    const f = this.$("em-form");
    f.querySelector('[data-emf="typ"]').value = e.typ;
    f.querySelector('[data-emf="modus"]').value = e.modus;
    const sicht = () => {
      const typ = f.querySelector('[data-emf="typ"]').value;
      f.querySelectorAll(".emf").forEach((l) => {
        const an = l.dataset.typen.split(" ").includes(typ);
        l.hidden = !an;
        l.querySelectorAll("input,select").forEach((i) => (i.disabled = !an));
      });
      f.querySelectorAll('[data-emf="modus"] option').forEach((o) => (o.hidden = !(MODI_TYP[typ] || []).includes(o.value)));
    };
    f.querySelector('[data-emf="typ"]').addEventListener("change", sicht);
    sicht();
    this._set("em-m-titel", id ? "Verbraucher bearbeiten" : "Verbraucher hinzufügen");
    this._set("em-m-msg", "");
    this.$("em-modal").hidden = false;
  };

  P._emEditSave = async function () {
    const f = this.$("em-form");
    const e = {};
    f.querySelectorAll("[data-emf]").forEach((i) => {
      if (i.disabled) return;
      const k = i.dataset.emf;
      e[k] = i.type === "checkbox" ? (i.checked ? 1 : 0) : i.type === "number" ? parseFloat(String(i.value).replace(",", ".")) : String(i.value || "").trim();
    });
    if (!e.name) {
      this._set("em-m-msg", "Bitte einen Namen eingeben.");
      return;
    }
    if (e.typ === "wallbox" && !e.zahl && !e.schalter) {
      this._set("em-m-msg", "Für die Wallbox Ladestrom oder Schalter angeben.");
      return;
    }
    const cfg = this._emCfg();
    if (!(MODI_TYP[e.typ] || []).includes(e.modus)) e.modus = "sonne";
    if (this._emEditId) {
      const i = cfg.liste.findIndex((x) => x.id === this._emEditId);
      cfg.liste[i] = { ...cfg.liste[i], ...e, id: this._emEditId };
    } else {
      const basis = e.name.toLowerCase().normalize("NFD").replace(/[^a-z0-9]+/g, "_").replace(/^_|_$/g, "").slice(0, 16) || "v";
      let id = basis;
      let n = 2;
      while (cfg.liste.some((x) => x.id === id) || ["speicher", "miner", "kleinminer"].includes(id)) id = `${basis}_${n++}`;
      cfg.liste.push({ ...e, id });
      cfg.rang.push(id);
    }
    if (await this._emSave(cfg)) this.$("em-modal").hidden = true;
    else this._set("em-m-msg", "Speichern fehlgeschlagen.");
  };

  /* ---------------------------------------------------------------- Netzladen-Hinweis im Speicher-Kasten */
  P._renderNetzladen = function () {
    const box = this.$("sl-netzladen");
    if (!box) return;
    const s = this._settings || {};
    const nl = ((this.st("status") || {}).attributes || {}).netzladen || {};
    let html = "";
    const ep = ((this.st("status") || {}).attributes || {}).eplan || {};
    const N = { normal: "Normal", halten: "Halten (nicht entladen)", laden: "Laden aus dem Netz", anheben: "Anheben", sperren: "Sperren" };
    if (ep.akku) {
      html = `<div class="nl-box"><b>⚡ Energieplan: Speicher ${escapeHtml(N[ep.akku] || ep.akku)}</b>${escapeHtml(ep.akku_grund || "")}${ep.ersparnis != null ? `<br>Ersparnis laut Plan: ${fmt(ep.ersparnis, 2)} € · Details unter 📅 Fahrplan` : ""}</div>`;
    } else if (Number(s.netzladen_aktiv)) {
      const stunden = (nl.stunden || []).map((t) => new Date(t));
      const txt = stunden.length ? stunden.map((d) => `${d.getHours()}–${(d.getHours() + 1) % 24} Uhr`).join(", ") : "";
      html = `<div class="nl-box"><b>🔌 Aus dem Netz laden${nl.laedt ? " – lädt gerade" : ""}</b>${escapeHtml(nl.grund || "Noch nicht berechnet")}${txt ? `<br>Geplant: ${escapeHtml(txt)}` : ""}${!(this._cfg || {}).netzladen_schalter ? "<br>⚠ Kein Schalter „Speicher aus dem Netz laden“ zugeordnet." : ""}</div>`;
    } else if ((this._cfg || {}).strompreis_dyn) {
      html = `<p class="dim small">Tipp: Mit dynamischem Tarif kann der Speicher nachts günstig aus dem Netz laden, wenn morgen wenig Sonne kommt – einschalten unter ⚙ Einstellungen › Strom & Speicher › Energieplan (plant Speicher und Wärmepumpe nach Preis und Sonne).</p>`;
    }
    if (box.innerHTML !== html) box.innerHTML = html;
  };

  /* ---------------------------------------------------------------- PV-Überwachung */
  P._renderPvCheck = function () {
    const box = this.$("pc-body");
    if (!box) return;
    const s = this._settings || {};
    const pc = ((this.st("status") || {}).attributes || {}).pv_check || {};
    const badge = this.$("pc-badge");
    if (!(this._cfg || {}).pv_erzeugung) {
      badge.textContent = "–";
      box.innerHTML = `<p class="dim">Für die Überwachung „PV-Erzeugung“ unter Sensoren zuordnen.</p>`;
      return;
    }
    const letzte = pc.letzte || [];
    const ueblich = pc.ratio_ueblich;
    const grenze = Number(s.pv_check_grenze) || 65;
    badge.textContent = pc.status === "warn" ? "⚠ prüfen" : letzte.length >= 7 ? "✓ unauffällig" : "lernt";
    badge.className = `badge ${pc.status === "warn" ? "warn" : letzte.length >= 7 ? "ok" : ""}`;
    const max = Math.max(120, ...letzte.map((x) => x.pct));
    const bars = letzte.length
      ? `<div class="pc-bars">${ueblich ? `<div class="linie" style="bottom:${(ueblich / max) * 100}%" title="üblich ${ueblich} %"></div>` : ""}${letzte
          .map((x) => {
            const d = new Date(`${x.d}T12:00:00`);
            const schwach = ueblich && x.pct < (ueblich * grenze) / 100;
            return `<div class="d ${schwach ? "schwach" : ""}" title="${d.toLocaleDateString(loc(), { weekday: "short", day: "numeric", month: "numeric" })} · ${fmt(x.ist, 1)} von ${fmt(x.prog, 1)} kWh Prognose (${x.pct} %)"><i style="height:${(x.pct / max) * 100}%"></i>${d.getDate()}.</div>`;
          })
          .join("")}</div><div class="dim small">Balken = erzeugt im Verhältnis zur Tagesprognose · Linie = üblich${ueblich ? ` (${ueblich} %)` : ""}</div>`
      : "";
    const h0 = pc.heute || {};
    const heute = Number.isFinite(h0.ist) ? `<p>Heute bisher <b>${fmt(h0.ist, 1)} kWh</b>${h0.prog ? ` von ${fmt(h0.prog, 1)} kWh Prognose` : ""}${Number.isFinite(h0.ist2) ? ` · WR 1 ${fmt(h0.ist1, 1)} kWh, WR 2 ${fmt(h0.ist2, 1)} kWh` : ""}.</p>` : "";
    const zwei = pc.anteil2_ueblich != null ? `<p class="dim small">Wechselrichter 2 liefert üblicherweise ${pc.anteil2_ueblich} % der Gesamtleistung.</p>` : "";
    const text = pc.status === "warn" ? `<p class="bad-line">⚠ ${escapeHtml(pc.text)}. Möglich: Verschmutzung, Schnee, Verschattung, Defekt an Modul oder Wechselrichter.</p>` : letzte.length < 7 ? `<p class="dim">Lernt noch – nach 7 Tagen mit Prognose wird verglichen (bisher ${letzte.length}).</p>` : `<p>✓ Die Anlage liefert wie üblich.</p>`;
    const prof = pc.profil || [];
    const pmax = Math.max(110, ...prof.map((x) => x.pct));
    const schwachH = new Set(pc.profil_schwach || []);
    const profil = prof.length >= 5
      ? `<h4 style="margin:12px 0 2px">Tagesverlauf – Verschattung?</h4><div class="pc-bars">${prof.map((x) => `<div class="d ${schwachH.has(x.h) ? "schwach" : ""}" title="${x.h}–${x.h + 1} Uhr: ${x.pct} % der Prognose"><i style="height:${(x.pct / pmax) * 100}%"></i>${x.h}</div>`).join("")}</div>
        <div class="dim small">je Uhrzeit erzeugt im Verhältnis zur Prognose (letzte Wochen)</div>${pc.profil_text ? `<p class="bad-line">🌳 ${escapeHtml(pc.profil_text)}</p>` : `<p class="dim small">✓ Kein Zeitraum fällt deutlich ab.</p>`}`
      : "";
    const mon = pc.monate || [];
    const monate = mon.length
      ? `<h4 style="margin:12px 0 2px">Monate – Verschmutzung, Alterung?</h4><div class="sl-tblw"><table class="sl-tbl"><tr><th></th><th>erzeugt</th><th>Prognose</th><th>Verhältnis</th></tr>${mon.map((m) => `<tr><td>${new Date(`${m.monat}-15T12:00:00`).toLocaleDateString(loc(), { month: "short", year: "2-digit" })}</td><td>${fmt(m.ist, 0)} kWh</td><td>${fmt(m.prog, 0)} kWh</td><td>${m.pct} %</td></tr>`).join("")}</table></div>
        ${pc.trend_text ? `<p class="${(pc.trend_pct || 0) <= -8 ? "bad-line" : "dim small"}">${(pc.trend_pct || 0) <= -8 ? "🧽 " : ""}${escapeHtml(pc.trend_text)}</p>` : `<p class="dim small">Vergleich mit dem Vorjahr ab dem zweiten Jahr.</p>`}`
      : "";
    const html = `${text}${heute}${bars}${zwei}${profil}${monate}<p class="dim small">Geprüft wird: Tagesertrag gegen die Prognose (3 Tage am Stück unter ${grenze} % des Üblichen), Ausfall eines Wechselrichters am Tag (30 min nichts trotz Sonne), schwache Uhrzeiten (Verschattung), der Vergleich mit dem Vorjahr (Verschmutzung, Alterung)${(this._cfg || {}).pv2_erzeugung ? " und das Verhältnis der beiden Wechselrichter" : ""}. ${Number(s.pv_check ?? 1) ? "Meldung per Push." : "Push ist aus."}</p>`;
    if (box.innerHTML !== html) box.innerHTML = html;
  };

  /* ---------------------------------------------------------------- Tarif-Rechner */
  P._tarifFormFill = function () {
    const s = this._settings || {};
    const f = this.shadowRoot.querySelector(".tr-form");
    if (!f || f._filled) return;
    f._filled = true;
    f.querySelectorAll("[data-trs]").forEach((i) => {
      const k = i.dataset.trs;
      i.value = k === "strompreis_ct" ? fmt((Number(s.strompreis) || 0) * 100, 1).replace(",", ".") : s[k] ?? "";
    });
  };

  P._tarifRechnen = async function () {
    const msg = (t) => this._set("tr-msg", t);
    const f = this.shadowRoot.querySelector(".tr-form");
    const v = {};
    f.querySelectorAll("[data-trs]").forEach((i) => (v[i.dataset.trs] = i.tagName === "SELECT" ? i.value : parseFloat(String(i.value).replace(",", "."))));
    await this._putSettings({ strompreis: (v.strompreis_ct || 0) / 100, tarif_grund_fest: v.tarif_grund_fest || 0, tarif_aufschlag_ct: v.tarif_aufschlag_ct || 0, tarif_grund_dyn: v.tarif_grund_dyn || 0, tarif_zone: v.tarif_zone || "DE-LU", tarif_wp_ct: v.tarif_wp_ct || 0, tarif_wp_grund: v.tarif_wp_grund || 0 });
    const box = this.$("tr-body");
    msg("Lade Netzbezug …");
    const start = new Date();
    start.setMonth(start.getMonth() - 12, 1);
    start.setHours(0, 0, 0, 0);
    const ende = new Date();
    ende.setHours(0, 0, 0, 0);
    let e;
    try {
      e = await this._solarEnergie(start, "hour");
    } catch (err) {
      msg("Netzbezug nicht lesbar.");
      return;
    }
    msg("Lade Börsenpreise (beim ersten Mal bis zu 30 s) …");
    const iso = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
    let sp;
    try {
      sp = await this._hass.callWS({ type: "s21_heizung/spotpreise", start: iso(start), ende: iso(new Date(ende.getTime() - 864e5)) });
    } catch (err) {
      msg(`Börsenpreise nicht abrufbar: ${err.message || err}`);
      return;
    }
    const preise = sp.preise || {};
    const fest = (v.strompreis_ct || 0) / 100;
    const auf = (v.tarif_aufschlag_ct || 0) / 100;
    const brutto = (mwh) => (mwh * 1.19) / 1000 + auf;
    const tage = {};
    let kwh = 0;
    let kFest = 0;
    let kDyn = 0;
    let stunden = 0;
    let ohne = 0;
    const mon = {};
    Object.entries(e.daten).forEach(([t, x]) => {
      t = Number(t);
      if (t < start.getTime() || t >= ende.getTime()) return;
      const b = x.bezug || 0;
      const p = preise[String(Math.round(t / 1000))];
      if (p === undefined) {
        if (b > 0) ohne++;
        return;
      }
      stunden++;
      kwh += b;
      kFest += b * fest;
      kDyn += b * brutto(p);
      const d = new Date(t);
      const tk = iso(d);
      (tage[tk] = tage[tk] || []).push({ b, p });
      const mk = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}`;
      mon[mk] = mon[mk] || { kwh: 0, fest: 0, dyn: 0 };
      mon[mk].kwh += b;
      mon[mk].fest += b * fest;
      mon[mk].dyn += b * brutto(p);
    });
    if (stunden < 24 * 14) {
      msg("");
      box.innerHTML = `<p class="bad-line">Zu wenig Daten (${fmt(stunden / 24, 0)} Tage mit Netzbezug und Börsenpreis). ${sp.fehler ? escapeHtml(sp.fehler) : "Am besten den Netzbezug im Energie-Dashboard eintragen."}</p>`;
      return;
    }
    /* Miner verschiebt seinen Netzstrom in die billigsten Stunden des Tages */
    const lab = (((this.st("status") || {}).attributes || {}).labor || {}).monate || {};
    const minerKw = Math.max(0.5, (Number(this.num("max_watt")) || 3000) / 1000);
    let spar = 0;
    let minerKwh = 0;
    Object.entries(tage).forEach(([tk, arr]) => {
      const mk = tk.slice(0, 7);
      const tageImMonat = new Date(Number(mk.slice(0, 4)), Number(mk.slice(5)), 0).getDate();
      const em = Math.min((lab[mk] || {}).netz_kwh / tageImMonat || 0, arr.reduce((a, x) => a + x.b, 0));
      if (!(em > 0.05)) return;
      const tagB = arr.reduce((a, x) => a + x.b, 0);
      const istPreis = arr.reduce((a, x) => a + x.b * brutto(x.p), 0) / Math.max(0.01, tagB);
      const k = Math.min(arr.length, Math.ceil(em / minerKw));
      const billig = arr.map((x) => brutto(x.p)).sort((a, b) => a - b).slice(0, k);
      const billigPreis = billig.reduce((a, x) => a + x, 0) / billig.length;
      spar += em * Math.max(0, istPreis - billigPreis);
      minerKwh += em;
    });
    const monate = stunden / 730;
    const jahr = 8760 / stunden;
    const gFest = (v.tarif_grund_fest || 0) * monate;
    const gDyn = (v.tarif_grund_dyn || 0) * monate;
    const tFest = (kFest + gFest) * jahr;
    const tDyn = (kDyn + gDyn) * jahr;
    const tDynM = (kDyn + gDyn - spar) * jahr;
    const diff = tFest - tDynM;
    const avgBez = kwh > 0 ? ((kDyn - kwh * auf) / kwh) * 100 : NaN;
    const alle = Object.values(preise);
    const avgMarkt = alle.length ? (alle.reduce((a, x) => a + x, 0) / alle.length) * 0.119 : NaN;
    const rows = Object.keys(mon)
      .sort()
      .map((mk) => {
        const m = mon[mk];
        const d = m.fest - m.dyn;
        const name = new Date(`${mk}-01T12:00:00`).toLocaleDateString(loc(), { month: "short", year: "2-digit" });
        return `<tr><td>${name}</td><td>${fmt(m.kwh, 0)} kWh</td><td>${fmt(m.fest, 0)} €</td><td>${fmt(m.dyn, 0)} €</td><td class="${d >= 0 ? "pos" : "verlust"}">${d >= 0 ? "+" : ""}${fmt(d, 0)} €</td></tr>`;
      })
      .join("");
    msg("");
    box.innerHTML = `<div class="gw-stats">
        <div class="gw-stat"><span>Festpreis</span><b>${fmt(tFest, 0)} €</b><small>je Jahr · ${fmt(kwh * jahr, 0)} kWh Netzbezug</small></div>
        <div class="gw-stat"><span>Dynamisch</span><b>${fmt(tDyn, 0)} €</b><small>gleicher Verbrauch wie bisher</small></div>
        <div class="gw-stat"><span>Dynamisch + Miner nach Preis</span><b>${fmt(tDynM, 0)} €</b><small>${fmt(minerKwh * jahr, 0)} kWh Miner-Netzstrom verschoben</small></div>
        <div class="gw-stat"><span>${diff >= 0 ? "Dynamisch günstiger um" : "Festpreis günstiger um"}</span><b class="${diff >= 0 ? "pos" : "verlust"}">${fmt(Math.abs(diff), 0)} €</b><small>je Jahr, mit Miner nach Preis</small></div>
      </div>
      <p>${diff >= 50 ? `👍 <b>Ein dynamischer Tarif hätte sich gelohnt</b> – etwa ${fmt(diff, 0)} € im Jahr${tDyn > tFest ? ", aber nur, wenn der Miner seinen Netzstrom in die billigen Stunden legt" : ""}.` : diff > -20 ? `🤷 <b>Kaum Unterschied</b> – ein dynamischer Tarif lohnt sich bei deinem Verbrauch nur wenig.` : `👎 <b>Der Festpreis war günstiger</b> – um etwa ${fmt(-diff, 0)} € im Jahr.`}</p>
      <p class="dim small"><span>Bezahlter Börsenpreis im Schnitt ${fmt(avgBez, 1)} ct/kWh brutto (Markt: ${fmt(avgMarkt, 1)} ct).</span> ${stunden < 8000 ? `<span>Hochgerechnet aus ${fmt(stunden / 24, 0)} Tagen.</span> ` : ""}${ohne > 1 ? `<span>${fmt(ohne)} Stunden ohne Börsenpreis wurden ausgelassen.</span> ` : ""}<span>Der Miner-Anteil kommt aus dem Netzstrom des Miners je Monat.</span> <span>Netzladen des Speichers ist nicht eingerechnet.</span> <span>Börsenpreise:</span> <span data-notr>${escapeHtml(sp.quelle || "")}</span></p>
      <div class="sl-tblw"><table class="sl-tbl"><tr><th></th><th>Netzbezug</th><th>Festpreis</th><th>Dynamisch</th><th>Ersparnis</th></tr>${rows}</table></div>
      <div data-k="tr-wp"></div>`;
    this._tarifWp(e, start, ende, v, monate, jahr);
  };

  /* Wärmepumpen-Tarif: eigener Zähler – günstiger Preis, aber die Wärmepumpe kann keinen eigenen Sonnenstrom mehr nutzen */
  P._tarifWp = async function (e, start, ende, v, monate, jahr) {
    const box = this.$("tr-wp");
    const eid = (this._cfg || {}).wp_leistung;
    if (!box || !eid) return;
    const s = this._settings || {};
    const wpPreis = (v.tarif_wp_ct || 0) / 100;
    if (!(wpPreis > 0)) return;
    box.innerHTML = `<p class="dim small">Rechne Wärmepumpen-Tarif …</p>`;
    let st;
    try {
      st = await this._hass.callWS({ type: "recorder/statistics_during_period", start_time: start.toISOString(), end_time: ende.toISOString(), statistic_ids: [eid], period: "hour", types: ["mean"] });
    } catch (err) {
      box.innerHTML = `<p class="dim small">Wärmepumpen-Verlauf nicht lesbar: ${escapeHtml(err.message || String(err))}</p>`;
      return;
    }
    const kw = String((((this._hass.states[eid] || {}).attributes || {}).unit_of_measurement) || "").toLowerCase() === "kw";
    const fest = (v.strompreis_ct || 0) / 100;
    const verg = Number(s.einspeiseverguetung) || 0;
    let wp = 0;
    let wpNetz = 0;
    let wpPv = 0;
    let stunden = 0;
    (st[eid] || []).forEach((p) => {
      const t = typeof p.start === "number" ? p.start : Date.parse(p.start);
      const k = Number.isFinite(p.mean) ? Math.max(0, p.mean) / (kw ? 1 : 1000) : NaN;
      if (!Number.isFinite(k)) return;
      const b = ((e.daten || {})[t] || {}).bezug;
      const netz = Number.isFinite(b) ? Math.min(k, Math.max(0, b)) : k;
      wp += k;
      wpNetz += netz;
      wpPv += k - netz;
      stunden++;
    });
    if (stunden < 24 * 14 || wp < 50) {
      box.innerHTML = `<p class="dim small">Für den Wärmepumpen-Tarif zu wenig Verlauf der Wärmepumpen-Leistung (${fmt(stunden / 24, 0)} Tage).</p>`;
      return;
    }
    const f = 8760 / stunden;
    const heute = wpNetz * fest * f;
    const mitTarif = (wp * wpPreis - wpPv * verg) * f + (v.tarif_wp_grund || 0) * 12;
    const d = heute - mitTarif;
    box.innerHTML = `<h4 style="margin:14px 0 4px">Und ein eigener Wärmepumpen-Tarif?</h4>
      <div class="gw-stats">
        <div class="gw-stat"><span>Wärmepumpe heute</span><b>${fmt(heute, 0)} €</b><small>${fmt(wp * f, 0)} kWh, davon ${fmt((wpPv / wp) * 100, 0)} % aus eigener PV</small></div>
        <div class="gw-stat"><span>Mit WP-Tarif</span><b>${fmt(mitTarif, 0)} €</b><small>alles über den eigenen Zähler · PV-Anteil wird eingespeist</small></div>
        <div class="gw-stat"><span>${d >= 0 ? "WP-Tarif günstiger um" : "Ohne WP-Tarif günstiger um"}</span><b class="${d >= 0 ? "pos" : "verlust"}">${fmt(Math.abs(d), 0)} €</b><small>je Jahr</small></div>
      </div>
      <p class="dim small">Mit eigenem Zähler kann die Wärmepumpe keinen Sonnenstrom mehr nutzen – der wird dann für ${fmt(verg * 100, 1)} ct eingespeist. Netzbetreiber-Rabatte nach §14a (Modul 1/2) sind nicht eingerechnet.</p>`;
  };

  P._renderEnergie = function () {
    this._energieSetup();
    this._renderEm();
    this._renderNetzladen();
    this._renderPvCheck();
    this._tarifFormFill();
  };
}
