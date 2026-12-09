/* Direkt verbundene Geräte (Speicher, Shelly, Tasmota, ESPHome) und Box-Check – auf der Seite „Geräte & System“. */

export const DX_HTML = `
  <section class="card" style="grid-column:1/-1"><div class="card-head"><h3>⚡ Direkt verbunden</h3><span class="badge" data-k="dx-n">–</span><button class="ghost small" data-dxneu>＋ Gerät</button></div>
    <p class="dim small">Speicher, Wallboxen (auch bidirektional), Wärmepumpen, Shelly, Tasmota und ESPHome spricht die Hauszentrale hier selbst an – ohne weitere Integration. Ihre Werte erscheinen als <code>sensor.hauszentrale_…</code> und lassen sich überall zuordnen.</p>
    <div data-k="dx-liste"></div><div data-k="dx-form"></div>
  </section>
  <section class="card" style="grid-column:1/-1"><div class="card-head"><h3>🩺 Box-Check</h3><button class="ghost small" data-dxcheck>↻</button></div><div data-k="dx-check"><p class="dim small">lädt …</p></div></section>`;

export const DX_CSS = `
.dx-g { border: 1px solid rgba(127,127,127,.18); border-radius: 12px; padding: 10px 12px; margin: 8px 0; }
.dx-g-kopf { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }
.dx-g-kopf b { flex: 1; min-width: 160px; }
.dx-werte { display: flex; flex-wrap: wrap; gap: 6px 14px; font-size: 13px; margin-top: 6px; color: var(--secondary-text-color); }
.dx-werte span b { color: var(--primary-text-color); }
.dx-form { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 10px; margin: 10px 0; }
.dx-form label { display: flex; flex-direction: column; gap: 4px; font-size: 13px; color: var(--secondary-text-color); }
.dx-form label.ck { flex-direction: row; align-items: center; color: var(--primary-text-color); }
.dx-form input, .dx-form select, .dx-form textarea { padding: 8px 10px; border-radius: 10px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: var(--primary-text-color); font: inherit; font-size: 14px; }
.dx-reg { grid-column: 1/-1; font-family: ui-monospace, monospace; font-size: 12.5px; min-height: 140px; }
.dx-anl { margin: 8px 0; font-size: 13.5px; }
.dx-anl summary { cursor: pointer; font-weight: 600; }
.dx-anl ol { margin: 6px 0 0 18px; padding: 0; display: grid; gap: 4px; }
.dx-wbm { display: inline-flex; gap: 4px; }
.dx-wbm button.an { background: var(--primary-color, #e8822a); color: var(--text-primary-color, #fff); }
.dx-tage { display: flex; gap: 4px; flex-wrap: wrap; }
.dx-tage label { flex-direction: row !important; align-items: center; gap: 3px !important; }
.dx-v2g { grid-column: 1/-1; font-size: 13px; padding: 8px 10px; border-radius: 10px; background: rgba(127,127,127,.08); }
.dx-ck { display: flex; gap: 10px; padding: 6px 0; border-bottom: 1px solid rgba(127,127,127,.12); font-size: 14px; }
.dx-ck span:first-child { width: 22px; }
.dx-ck small { display: block; color: var(--secondary-text-color); }
`;

const BIDI_MODI = [["v2h", "🔁 Auto als Hausspeicher (V2H)"], ["pv", "☀️ nur PV-Laden"], ["schnell", "⚡ Schnell laden"], ["aus", "⏸ aus"]];
const TAGE = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"];
const BIDI_REG = {
  bidi_register: { leistung: { adr: "", typ: "i32", art: "holding", skal: 1, laden_positiv: true }, soc: { adr: "", typ: "u16", art: "holding", skal: 1 }, steckt: { adr: "", typ: "u16", art: "holding", werte: "1" }, soll: { adr: "", typ: "i32", skal: 1, laden_positiv: true }, start: [], stopp: [] },
  bidi_mqtt: { t_leistung: "", t_soc: "", t_steckt: "", t_soll: "", laden_positiv: true, json_feld: "" },
  bidi_http: { url_lesen: "http://…/status", p_leistung: "", p_soc: "", p_steckt: "", url_soll: "http://…/set?w={w}", methode: "GET", laden_positiv: true },
};
const BIDI_KEY = { bidi_register: "soll", bidi_mqtt: "t_soll", bidi_http: "url_soll" };
export function bidiRegister(treiber, reg) {
  const k = BIDI_KEY[treiber];
  return reg && k && Object.prototype.hasOwnProperty.call(reg, k) ? reg : JSON.parse(JSON.stringify(BIDI_REG[treiber] || {}));
}

const KLEIN = [["shelly", "Shelly (Gen 1–4, Plus, Pro, 3EM)"], ["tasmota", "Tasmota (Steckdose, Lesekopf …)"], ["esphome", "ESPHome mit web_server"]];

export function installDirekt(cls, h) {
  const { fmt, escapeHtml } = h;
  const esc = escapeHtml;
  const P = cls.prototype;
  const alt = P._bxZeigen;

  P._bxZeigen = async function () {
    await alt.call(this);
    this._dxEvents();
    this._dxLaden();
    this._dxCheck();
  };

  P._dxLaden = async function () {
    try {
      const [d, k] = await Promise.all([
        this._hass.callWS({ type: "s21_heizung/geraete", aktion: "daten" }),
        this._dxKat ? Promise.resolve(this._dxKat) : this._hass.callWS({ type: "s21_heizung/geraete", aktion: "katalog" }),
      ]);
      this._dxDaten = d;
      this._dxKat = k;
    } catch (e) {
      this.$("dx-liste").innerHTML = `<p class="bad-line">${esc(e.message || String(e))}</p>`;
      return;
    }
    this._dxRender();
  };

  P._dxRender = function () {
    const liste = (this._settings || {}).geraete || [];
    const live = Object.fromEntries(((this._dxDaten || {}).geraete || []).map((g) => [g.id, g]));
    this.$("dx-n").textContent = String(liste.length);
    this.$("dx-liste").innerHTML = liste.length
      ? liste.map((g) => {
          const l = live[g.id] || {};
          const w = l.werte || {};
          let werte = "";
          if (g.art === "wallbox") werte = `<span>Leistung <b>${w.w != null ? fmt(w.w) + " W" : "–"}</b></span><span>Auto <b>${w.auto ? "steckt" : "–"}</b></span><span>Strom <b>${w.a != null ? fmt(w.a) + " A" : "–"}</b></span>${l.aktion ? `<span>Betrieb <b>${esc(l.aktion)}</b></span>` : ""}`;
          else if (g.art === "bidi") {
            const plan = l.bidi_plan || [];
            werte = `<span>Leistung <b>${w.w != null ? (w.w < 0 ? "→ Haus " + fmt(-w.w) : fmt(w.w)) + " W" : "–"}</b></span><span>Auto <b>${w.auto ? "steckt" : "–"}</b></span><span>Ladestand <b>${w.soc != null ? fmt(w.soc) + " %" : "–"}</b></span><span>Reserve <b>${fmt(g.min_soc ?? 40)} %</b></span>${g.abfahrt ? `<span>Abfahrt <b>${esc(g.abfahrt)} → ${fmt(g.ziel_soc ?? 80)} %</b></span>` : ""}${plan[0] && plan[0] !== "normal" ? `<span>Plan <b>${esc(plan[1] || plan[0])}</b></span>` : ""}${l.aktion ? `<span>Betrieb <b>${esc(l.aktion)}</b></span>` : ""}`;
          } else if (g.art === "wp") werte = `${w.w != null ? `<span>Leistung <b>${fmt(w.w)} W</b></span>` : ""}${l.aktion ? `<span>Betrieb <b>${esc(l.aktion)}</b></span>` : ""}`;
          else if (g.art === "speicher") werte = `<span>Ladestand <b>${w.soc != null ? fmt(w.soc) + " %" : "–"}</b></span><span>Leistung <b>${w.akku_w != null ? fmt(w.akku_w) + " W" : "–"}</b></span>${l.aktion ? `<span>Betrieb <b>${esc(l.aktion)}${l.sollwert != null ? ` (${fmt(-l.sollwert)} W)` : ""}</b></span>` : ""}`;
          else werte = Object.entries(w).slice(0, 8).map(([k, v]) => `<span>${esc(k)} <b>${fmt(v[0], 1)} ${esc(v[1])}</b></span>`).join("") + Object.entries(l.schalter || {}).map(([n, an]) => `<span>Schalter ${esc(n)} <b>${an ? "an" : "aus"}</b></span>`).join("");
          const icon = { speicher: "🔋", wallbox: "🚗", wp: "♨️", bidi: "🔁" }[g.art] || "🔌";
          const wbModi = g.art === "wallbox" ? `<span class="dx-wbm">${[["pv", "☀️ PV"], ["minpv", "🔋 Min+PV"], ["schnell", "⚡ Schnell"], ["aus", "⏸"]].map(([v, t]) => `<button class="ghost small ${(g.wb_modus || "pv") === v ? "an" : ""}" data-dxwb="${esc(g.id)}" data-m="${v}">${t}</button>`).join("")}</span>` : "";
          const biModi = g.art === "bidi" ? `<span class="dx-wbm">${[["v2h", "🔁 V2H"], ["pv", "☀️ PV"], ["schnell", "⚡"], ["aus", "⏸"]].map(([v, t]) => `<button class="ghost small ${(g.bidi_modus || "v2h") === v ? "an" : ""}" data-dxbi="${esc(g.id)}" data-m="${v}">${t}</button>`).join("")}</span>` : "";
          return `<div class="dx-g"><div class="dx-g-kopf"><b>${icon} ${esc(g.name)}</b>
            <span class="bx-st ${l.fehler ? "bad" : ""}">${l.fehler ? "Fehler" : l.ok_vor_s != null ? "verbunden" : "…"}</span>
            ${g.art !== "klein" ? `<label class="chk"><input type="checkbox" data-dxsteuern="${esc(g.id)}" ${g.steuern ? "checked" : ""}> steuern</label>` : ""}
            ${g.art === "speicher" ? `<button class="ghost small" data-dxprobe="${esc(g.id)}" title="Speicher kurz laden/entladen und Vorzeichen prüfen">Probelauf</button>` : ""}${wbModi}${biModi}
            <button class="ghost small" data-dxuebern="${esc(g.id)}" title="Werte den Rollen zuordnen">Zuordnen</button>
            <button class="ghost small" data-dxedit="${esc(g.id)}">✏️</button><button class="ghost small" data-dxdel="${esc(g.id)}">🗑</button></div>
            <div class="dx-werte">${werte}</div>${w.hinweis ? `<p class="dim small">⚠️ ${esc(w.hinweis)}</p>` : ""}${l.fehler ? `<p class="bad-line small">${esc(l.fehler)}</p>` : ""}<div data-dxmsg="${esc(g.id)}" class="small"></div></div>`;
        }).join("")
      : `<p class="dim small">Noch nichts direkt verbunden. Speicher wählst du am einfachsten im 🧭 Einrichtungs-Assistenten; hier geht es auch.</p>`;
    const prot = (this._dxDaten || {}).protokoll || [];
    if (prot.length) this.$("dx-liste").innerHTML += `<details><summary class="dim small">Steuer-Protokoll</summary><div class="bx-log">${esc(prot.join("\n"))}</div></details>`;
  };

  P._dxKatEintrag = function (e) {
    const kat = this._dxKat || {};
    const liste = e.art === "wallbox" ? kat.wallboxen || [] : e.art === "bidi" ? kat.bidi || [] : e.art === "wp" ? kat.wp_modbus || [] : e.art === "speicher" ? kat.speicher || [] : [];
    return liste.find((x) => x.id === e.katalog) || null;
  };

  P._dxAnleitung = function (k) {
    if (!k) return "";
    const schritte = k.anleitung || [];
    return `${k.hinweis ? `<div class="wz-hinweis">${esc(k.hinweis)}</div>` : ""}${schritte.length ? `<details class="dx-anl" open><summary>📋 So richtest du es ein</summary><ol>${schritte.map((x) => `<li>${esc(x)}</li>`).join("")}</ol></details>` : ""}${k.nur_info ? `<p class="dim small">${esc(k.nur_info)}</p>` : ""}`;
  };

  P._dxFormular = function (g) {
    const kat = this._dxKat || {};
    const sp = (kat.speicher || []).filter((x) => x.treiber);
    const wb = (kat.wallboxen || []).filter((x) => x.treiber);
    const wpm = kat.wp_modbus || [];
    const bi = kat.bidi || [];
    const e = (this._dxEntwurf = g ? JSON.parse(JSON.stringify(g)) : { art: "speicher", katalog: "", treiber: "", name: "", host: "", port: 502, unit: 1, max_lade_w: 2500, max_entlade_w: 2500, kap_kwh: 10, steuern: false, normal_selbst: true, register: {}, prio: 1 });
    const k = this._dxKatEintrag(e);
    const felder = (k && k.felder) || [];
    const n = (key, label, def, step = "1") => `<label>${label}<input type="number" step="${step}" data-dxf="${key}" value="${esc(String(e[key] ?? def))}"></label>`;
    const sel = (v, a, t) => `<option value="${v}" ${a ? "selected" : ""}>${t}</option>`;
    const reg = JSON.stringify(e.register && Object.keys(e.register).length ? e.register : { soc: { adr: 0, typ: "u16", art: "holding", skal: 1 }, leistung: { adr: 0, typ: "i16", art: "holding", skal: 1, laden_positiv: true }, normal: [], halten: [], laden: [] }, null, 1);
    const cloud = k && k.verbindung === "cloud";
    const mb = (e.art === "speicher" && (!k || k.verbindung === "modbus")) || (e.art === "wallbox" && ["alfen", "openwb2"].includes(e.treiber)) || e.art === "wp" || e.treiber === "bidi_register";
    const hostNoetig = !(cloud || ["easee", "hoymiles_msa2", "bidi_mqtt", "bidi_http"].includes(e.treiber) || (e.art === "bidi" && !e.treiber));
    if (e.art === "bidi" && e.treiber) e.register = bidiRegister(e.treiber, e.register);
    this.$("dx-form").innerHTML = `<div class="dx-g"><div class="dx-form">
      <label>Gerät<select data-dxf="typ">${['<option value="">– wählen –</option>',
        '<optgroup label="🔋 Speicher / Wechselrichter">', ...sp.map((x) => sel(`sp:${esc(x.id)}`, e.art === "speicher" && e.katalog === x.id, `${esc(x.hersteller)} · ${esc(x.name)}`)), "</optgroup>",
        '<optgroup label="🚗 Wallbox">', ...wb.map((x) => sel(`wb:${esc(x.id)}`, e.art === "wallbox" && e.katalog === x.id, `${esc(x.hersteller)} · ${esc(x.name)}`)), "</optgroup>",
        '<optgroup label="🔁 Bidirektionale Wallbox (Auto als Speicher)">', ...bi.map((x) => sel(`bi:${esc(x.id)}`, e.art === "bidi" && e.katalog === x.id, `${esc(x.hersteller)} · ${esc(x.name)}${x.treiber ? "" : " – nur Hinweis"}`)), "</optgroup>",
        '<optgroup label="♨️ Wärmepumpe direkt (Modbus)">', ...wpm.map((x) => sel(`wp:${esc(x.id)}`, e.art === "wp" && e.katalog === x.id, `${esc(x.hersteller)} · ${esc(x.name)}`)), "</optgroup>",
        '<optgroup label="🔌 Schalter & Zähler">', ...KLEIN.map(([v, t]) => sel(`kl:${v}`, e.art === "klein" && e.treiber === v, t)), "</optgroup>"].join("")}</select></label>
      <label>Name<input data-dxf="name" value="${esc(e.name || "")}" placeholder="z. B. Speicher Keller"></label>
      ${hostNoetig ? `<label>IP-Adresse<input data-dxf="host" value="${esc(e.host || "")}"></label>` : ""}
      ${mb ? `${n("port", "Port", e.port || 502)}${n("unit", "Modbus-ID", e.unit || 1)}${e.art === "speicher" ? `<label class="ck"><input type="checkbox" data-dxf="rtu" ${e.rtu ? "checked" : ""}> RS485-Wandler im Modus „RTU über TCP“</label>` : ""}` : ""}
      ${felder.includes("benutzer") ? `<label>${e.treiber === "easee" ? "Easee-Zugang (Telefon/E-Mail)" : "S-Miles-Zugang (E-Mail)"}<input data-dxf="benutzer" value="${esc(e.benutzer || "")}" autocomplete="username"></label><label>Passwort<input type="password" data-dxf="passwort" value="${esc(e.passwort || "")}" autocomplete="new-password"></label>` : ""}
      ${felder.includes("sn") ? `<label>${e.treiber === "hoymiles_msa2" ? "Geräte-ID (MSA-…)" : e.treiber === "hoymiles_cloud" ? "Anlagen-Nr. (leer = automatisch)" : e.treiber === "easee" ? "Seriennummer (EH……)" : "Seriennummer"}<input data-dxf="sn" value="${esc(e.sn || "")}"></label>` : ""}
      ${felder.includes("ladepunkt") ? n("ladepunkt", "Ladepunkt", e.ladepunkt || 1) : ""}
      ${e.art === "speicher" ? `${n("kap_kwh", "Kapazität (kWh)", 0, "0.1")}${n("max_lade_w", "Max. Laden (W)", 2500, "100")}${n("max_entlade_w", "Max. Entladen (W)", 2500, "100")}${n("min_soc", "Nie unter (%)", 10)}
        ${n("prio", "Rangfolge (1 = zuerst)", 1)}
        <label class="ck"><input type="checkbox" data-dxf="vorzeichen_umkehren" ${e.vorzeichen_umkehren ? "checked" : ""}> Vorzeichen umkehren</label>
        ${e.treiber === "hoymiles_cloud" ? n("lade_prozent", "Zwangsladen mit (% der Leistung)", 100) : ""}
        ${k && ["zendure", "marstek", "hoymiles_msa2", "sma_storage"].includes(k.treiber) ? `<label class="ck"><input type="checkbox" data-dxf="normal_selbst" ${e.normal_selbst !== false ? "checked" : ""}> „Normal“ = eigene Automatik des Speichers</label>${n("ziel_netz_w", "Restbezug bei Nulleinspeisung (W)", 20)}` : ""}` : ""}
      ${e.art === "wallbox" ? `<label>Lademodus<select data-dxf="wb_modus">${[["pv", "☀️ nur PV-Überschuss"], ["minpv", "🔋 Mindeststrom + PV"], ["schnell", "⚡ Schnell (voll)"], ["aus", "⏸ aus"]].map(([v, t]) => sel(v, (e.wb_modus || "pv") === v, t)).join("")}</select></label>
        ${n("min_a", "Mindeststrom (A)", 6)}${n("max_a", "Höchststrom (A)", 16)}
        <label>Phasen<select data-dxf="phasen_max">${sel(3, Number(e.phasen_max || 3) === 3, k && k.phasen ? "3 (automatisch 1 ↔ 3 umschalten)" : "3")}${sel(1, Number(e.phasen_max) === 1, "nur 1")}</select></label>
        ${n("vorrang_ab_soc", "Vorrang vor dem Hausspeicher ab Ladestand (%, 101 = nie)", 101)}${n("reserve_w", "Überschuss-Reserve (W)", 0, "50")}` : ""}
      ${e.art === "bidi" && e.treiber ? `<label>Betrieb<select data-dxf="bidi_modus">${BIDI_MODI.map(([v, t]) => sel(v, (e.bidi_modus || "v2h") === v, t)).join("")}</select></label>
        ${n("kap_kwh", "Akku des Autos (kWh)", 60, "1")}${n("max_lade_w", "Max. Laden (W)", 7000, "100")}${n("max_entlade_w", "Max. Entladen (W)", 7000, "100")}
        ${n("min_lade_w", "Kleinste Ladeleistung (W)", 1400, "100")}${n("min_entlade_w", "Kleinste Entladeleistung (W)", 300, "50")}
        ${n("min_soc", "Fahrreserve – nie unter (%)", 40)}${n("ziel_soc", "Ziel zur Abfahrt (%)", 80)}
        <label class="ck" style="grid-column:1/-1"><input type="checkbox" data-dxwpan ${e.wochenplan && Object.keys(e.wochenplan).length ? "checked" : ""}> Wochenplan: jeder Tag eigene Abfahrt und eigenes Ziel</label>
        ${e.wochenplan && Object.keys(e.wochenplan).length ? `<div class="dx-wplan" style="grid-column:1/-1;display:grid;grid-template-columns:repeat(7,minmax(90px,1fr));gap:6px">${TAGE.map((t, i) => {
          const d = e.wochenplan[String(i + 1)] || {};
          return `<div style="display:flex;flex-direction:column;gap:3px"><b class="small">${t}</b><input type="time" data-dxwp="${i + 1}:ab" value="${esc(d.ab || "")}" title="leer = keine Abfahrt"><label class="small">Ziel %<input type="number" min="10" max="100" data-dxwp="${i + 1}:ziel" value="${esc(String(d.ziel ?? e.ziel_soc ?? 80))}"></label></div>`;
        }).join("")}<p class="dim small" style="grid-column:1/-1">Uhrzeit leer = an dem Tag keine Abfahrt (z. B. Wochenende).</p></div>`
        : `<label>Abfahrt (leer = keine)<input type="time" data-dxf="abfahrt" value="${esc(e.abfahrt || "")}"></label>
        <label>An diesen Tagen<span class="dx-tage">${TAGE.map((t, i) => `<label><input type="checkbox" data-dxtag="${i + 1}" ${String(e.abfahrt_tage ?? "1234567").includes(String(i + 1)) ? "checked" : ""}>${t}</label>`).join("")}</span></label>`}
        <label class="ck"><input type="checkbox" data-dxf="haus_vorrang" ${e.haus_vorrang !== false ? "checked" : ""}> Hausspeicher zuerst (Auto springt erst ein, wenn er nicht reicht)</label>
        <label class="ck"><input type="checkbox" data-dxf="extern_laden" ${e.extern_laden ? "checked" : ""}> Ich lade unterwegs / auf Arbeit (kostenlos) – zu Hause nie aus dem Netz laden, Autostrom immer zuerst nutzen</label>
        <label class="ck"><input type="checkbox" data-dxf="haus_laden" ${e.haus_laden ? "checked" : ""}> Hausspeicher aus dem Auto füllen</label>
        ${e.haus_laden ? `${n("haus_laden_w", "Leistung Auto → Hausspeicher (W)", 3500, "100")}${n("haus_laden_bis", "Hausspeicher füllen bis (%)", 95)}` : ""}
        <label class="ck"><input type="checkbox" data-dxf="v2g" ${e.v2g ? "checked" : ""}> V2G: in teuren Stunden ins Netz einspeisen</label>
        ${e.v2g ? `${n("v2g_ab_ct", "Einspeisen ab Preis (ct/kWh)", 35)}${n("v2g_min_soc", "Einspeisen nur über (%)", 60)}` : ""}
        <div class="dx-v2g">ℹ️ ${esc(kat.v2g_hinweis || "")}</div>
        <label style="grid-column:1/-1">${e.treiber === "bidi_mqtt" ? "MQTT-Themen" : e.treiber === "bidi_http" ? "Adressen und JSON-Pfade" : "Register"} (Vorgabe: + laden / − entladen)<textarea class="dx-reg" data-dxf="register">${esc(JSON.stringify(e.register, null, 1))}</textarea></label>` : ""}
      ${e.art === "wp" ? `${e.treiber === "lambda" ? `<label class="ck"><input type="checkbox" data-dxf="ueberschuss_negativ" ${e.ueberschuss_negativ ? "checked" : ""}> Lambda erwartet Überschuss negativ („Neg. E-Überschuss“)</label>` : ""}
        ${["stiebel_sg", "nibe_sg"].includes(e.treiber) ? n("sg_ab_w", "Ohne Energieplan: Anheben ab Überschuss (W)", 1500, "100") : ""}
        ${n("vorrang_ab_soc", "Vorrang vor dem Hausspeicher ab Ladestand (%, 101 = nie)", 101)}${n("reserve_w", "Überschuss-Reserve (W)", 0, "50")}` : ""}
      ${e.art === "klein" ? `<label>Benutzer<input data-dxf="benutzer" value="${esc(e.benutzer || "")}" placeholder="admin"></label><label>Passwort<input type="password" data-dxf="passwort" value="${esc(e.passwort || "")}" autocomplete="new-password"></label>` : ""}
      ${e.art === "klein" && e.treiber === "esphome" ? `<label>Sensor-IDs (Komma)<input data-dxf="sensoren" value="${esc(e.sensoren || "")}" placeholder="leistung,temperatur"></label><label>Schalter-IDs (Komma)<input data-dxf="schalter" value="${esc(e.schalter || "")}" placeholder="relais_1"></label>` : ""}
      ${e.art === "speicher" && e.treiber === "eigen" ? `<label style="grid-column:1/-1">Register (Ladestand, Leistung, Schreibfolgen je Betriebsart – Werte dürfen {max_lade}, {max_entlade}, {ziel} enthalten)<textarea class="dx-reg" data-dxf="register">${esc(reg)}</textarea></label>` : ""}
    </div>${this._dxAnleitung(k)}
    <div class="ed-actions static"><button class="ghost" data-dxtest>🔌 Testen</button><button class="primary" data-dxsave>Speichern</button><button class="ghost" data-dxabbr>Abbrechen</button><span class="small" data-k="dx-fmsg"></span></div></div>`;
  };

  P._dxLesen = function () {
    const e = this._dxEntwurf;
    this.$("dx-form").querySelectorAll("[data-dxf]").forEach((i) => {
      const k = i.dataset.dxf;
      if (k === "typ") return;
      if (i.type === "checkbox") e[k] = i.checked;
      else if (i.type === "number") e[k] = Number(i.value);
      else if (k === "register") {
        try {
          e.register = JSON.parse(i.value || "{}");
        } catch (x) {
          throw new Error("Register: kein gültiges JSON");
        }
      } else e[k] = i.value.trim();
    });
    const wp = [...this.$("dx-form").querySelectorAll("[data-dxwp]")];
    const wpan = this.$("dx-form").querySelector("[data-dxwpan]");
    if (wpan && !wpan.checked) e.wochenplan = {};
    else if (wp.length) {
      e.wochenplan = {};
      wp.forEach((i) => {
        const [tag, k] = i.dataset.dxwp.split(":");
        e.wochenplan[tag] = e.wochenplan[tag] || {};
        e.wochenplan[tag][k] = k === "ziel" ? Number(i.value) || 80 : i.value.trim();
      });
    }
    const tage = [...this.$("dx-form").querySelectorAll("[data-dxtag]")];
    if (tage.length) e.abfahrt_tage = tage.filter((i) => i.checked).map((i) => i.dataset.dxtag).join("") || "1234567";
    return e;
  };

  P._dxCheck = async function () {
    const box = this.$("dx-check");
    const hs = this._hass;
    const p = [];
    const add = (ok, t, s = "") => p.push(`<div class="dx-ck"><span>${ok === true ? "✅" : ok === false ? "⚠️" : "ℹ️"}</span><span>${esc(t)}${s ? `<small>${esc(s)}</small>` : ""}</span></div>`);
    // Sicherung
    const bk = Object.entries(hs.states).find(([id]) => /^sensor\.backup_last_successful/.test(id));
    if (bk) {
      const t = new Date(bk[1].state);
      const tage = (Date.now() - t.getTime()) / 864e5;
      add(Number.isFinite(tage) && tage < 8, Number.isFinite(tage) ? `Letzte Sicherung vor ${fmt(tage, 0)} Tagen` : "Noch keine Sicherung", tage >= 8 || !Number.isFinite(tage) ? "Automatische Sicherungen einschalten (Home Assistant › System › Sicherungen) und eine Kopie außer Haus ablegen." : "");
    } else add(null, "Sicherungsstand nicht lesbar", "Unter Home Assistant › System › Sicherungen automatische Sicherungen einrichten.");
    // Updates
    const upd = Object.entries(hs.states).filter(([id, s]) => id.startsWith("update.") && s.state === "on");
    add(!upd.length, upd.length ? `${upd.length} Update(s) offen` : "Alles aktuell", upd.length ? upd.map(([, s]) => s.attributes.title || s.attributes.friendly_name).slice(0, 4).join(", ") : "");
    // Zeitzone & Ort
    const tz = (hs.config || {}).time_zone;
    add(!!tz && tz !== "UTC", `Zeitzone: ${tz || "–"}`, tz === "UTC" ? "Zeitzone in Home Assistant › System › Allgemein einstellen – sonst stimmen Preise und Pläne nicht." : "");
    const ort = (hs.config || {}).latitude;
    add(!!ort, ort ? "Standort eingetragen" : "Kein Standort", ort ? "" : "Für PV-Prognose und Sonnenzeiten nötig.");
    // Speichermedium (nur Home Assistant OS)
    try {
      const os = await hs.callWS({ type: "supervisor/api", endpoint: "/os/info", method: "get" });
      const disk = String(os.data_disk || "");
      const sd = /mmcblk/.test(disk);
      add(!sd, `Datenträger: ${disk || "–"}`, sd ? "Läuft von der SD-Karte – für Dauerbetrieb besser eine SSD (Home Assistant › System › Speicher › Datenträger wechseln)." : "");
      const host = await hs.callWS({ type: "supervisor/api", endpoint: "/host/info", method: "get" });
      if (host.disk_total) {
        const frei = host.disk_free;
        add(frei > 5, `Speicherplatz: ${fmt(frei, 1)} GB frei von ${fmt(host.disk_total, 0)} GB`, frei <= 5 ? "Fast voll – alte Sicherungen löschen oder Aufbewahrung kürzen." : "");
      }
    } catch (e) {
      add(null, "Kein Home Assistant OS – Datenträger nicht prüfbar");
    }
    // Hauszentrale selbst
    const s = this._settings || {};
    add(!!(this._cfg || {}).netz, (this._cfg || {}).netz ? "Netz-Zähler zugeordnet" : "Kein Netz-Zähler", (this._cfg || {}).netz ? "" : "Ohne Netz-Zähler kann der Energieplan nicht regeln.");
    add(!!Number(s.ep_aktiv), Number(s.ep_aktiv) ? "Energieplan läuft" : "Energieplan ist aus", Number(s.ep_aktiv) ? "" : "Fahrplan › Energieplan einschalten.");
    add(!Number(s.beobachten), Number(s.beobachten) ? "„Nur beobachten“ ist an" : "Hauszentrale schaltet", Number(s.beobachten) ? "Wenn alles passt: ⚙ Einstellungen › „Nur beobachten“ aus." : "");
    box.innerHTML = p.join("");
  };

  P._dxEvents = function () {
    const root = this.shadowRoot.querySelector('.view[data-view="geraete"]');
    if (!root || root._dxOk) return;
    root._dxOk = true;
    const speichern = async (liste) => {
      if (await this._putSettings({ geraete: liste })) {
        setTimeout(() => this._dxLaden(), 2500);
        return true;
      }
      return false;
    };
    root.addEventListener("change", async (ev) => {
      const t = ev.target;
      if (t.dataset.dxf === "typ") {
        const [a, v] = t.value.split(":");
        const K = this._dxKat || {};
        const kat = (a === "wb" ? K.wallboxen : a === "bi" ? K.bidi : a === "wp" ? K.wp_modbus : K.speicher || []).find((x) => x.id === v);
        const nm = kat ? `${kat.hersteller} ${kat.name}`.split(/[/–(]/)[0].trim().slice(0, 40) : v;
        if (a === "sp") Object.assign(this._dxEntwurf, { art: "speicher", katalog: v, treiber: kat.treiber, port: kat.port || 502, unit: kat.unit || 1, modell_variante: kat.variante || "", name: this._dxEntwurf.name || nm });
        else if (a === "wb") Object.assign(this._dxEntwurf, { art: "wallbox", katalog: v, treiber: kat.treiber, port: kat.port || 502, unit: kat.unit || 1, name: this._dxEntwurf.name || nm, wb_modus: this._dxEntwurf.wb_modus || "pv", min_a: 6, max_a: 16, phasen_max: 3, vorrang_ab_soc: 101 });
        else if (a === "bi") Object.assign(this._dxEntwurf, { art: "bidi", katalog: v, treiber: kat.treiber || "", port: kat.port || 502, unit: kat.unit || 1, name: this._dxEntwurf.name || nm, register: kat.treiber ? bidiRegister(kat.treiber, null) : {}, bidi_modus: "v2h", kap_kwh: 60, max_lade_w: 7000, max_entlade_w: 7000, min_lade_w: 1400, min_entlade_w: 300, min_soc: 40, ziel_soc: 80, abfahrt: "07:00", abfahrt_tage: "12345", haus_vorrang: true, v2g: false });
        else if (a === "wp") Object.assign(this._dxEntwurf, { art: "wp", katalog: v, treiber: kat.treiber, port: kat.port || 502, unit: kat.unit || 1, name: this._dxEntwurf.name || nm, vorrang_ab_soc: 101 });
        else Object.assign(this._dxEntwurf, { art: "klein", katalog: "", treiber: v, port: 80, name: this._dxEntwurf.name || v });
        if (a !== "bi") this._dxLesen();
        return this._dxFormular(this._dxEntwurf);
      }
      if (t.dataset.dxwpan !== undefined) {
        this._dxLesen();
        const ent = this._dxEntwurf;
        if (t.checked) {
          const tage = String(ent.abfahrt_tage ?? "12345");
          ent.wochenplan = Object.fromEntries([1, 2, 3, 4, 5, 6, 7].map((n) => [String(n), { ab: tage.includes(String(n)) ? ent.abfahrt || "07:00" : "", ziel: ent.ziel_soc ?? 80 }]));
        } else ent.wochenplan = {};
        return this._dxFormular(ent);
      }
      if (["v2g", "haus_laden", "extern_laden"].includes(t.dataset.dxf)) {
        this._dxLesen();
        return this._dxFormular(this._dxEntwurf);
      }
      if (t.dataset.dxsteuern) {
        const liste = JSON.parse(JSON.stringify((this._settings || {}).geraete || []));
        const g = liste.find((x) => x.id === t.dataset.dxsteuern);
        if (g) {
          g.steuern = t.checked;
          await speichern(liste);
        }
      }
    });
    root.addEventListener("click", async (ev) => {
      const t = ev.target;
      const c = (s) => t.closest(s);
      if (c("[data-dxcheck]")) return this._dxCheck();
      const wbm = c("[data-dxwb]");
      if (wbm) {
        const liste = JSON.parse(JSON.stringify((this._settings || {}).geraete || []));
        const g = liste.find((x) => x.id === wbm.dataset.dxwb);
        if (g) {
          g.wb_modus = wbm.dataset.m;
          if (!g.steuern && wbm.dataset.m !== "aus") g.steuern = true;
          await speichern(liste);
          this._dxRender();
        }
        return;
      }
      const bim = c("[data-dxbi]");
      if (bim) {
        const liste = JSON.parse(JSON.stringify((this._settings || {}).geraete || []));
        const g = liste.find((x) => x.id === bim.dataset.dxbi);
        if (g) {
          g.bidi_modus = bim.dataset.m;
          await speichern(liste);
          this._dxRender();
        }
        return;
      }
      if (c("[data-dxneu]")) return this._dxFormular(null);
      if (c("[data-dxabbr]")) return (this.$("dx-form").innerHTML = "");
      const ed = c("[data-dxedit]");
      if (ed) return this._dxFormular(((this._settings || {}).geraete || []).find((g) => g.id === ed.dataset.dxedit));
      const del = c("[data-dxdel]");
      if (del) {
        if (!confirm("Gerät entfernen?")) return;
        return speichern(((this._settings || {}).geraete || []).filter((g) => g.id !== del.dataset.dxdel)).then(() => this._dxRender());
      }
      if (c("[data-dxtest]") || c("[data-dxsave]")) {
        const msg = this.$("dx-fmsg");
        let e;
        try {
          e = this._dxLesen();
        } catch (x) {
          msg.textContent = x.message;
          return;
        }
        if (!e.treiber) return (msg.textContent = e.art === "bidi" ? "Für diese Box gibt es (noch) keine offene Schnittstelle – siehe Hinweis oben. Mit offenen Registern, MQTT oder HTTP die passende Variante wählen." : "Bitte ein Gerät wählen.");
        if (c("[data-dxtest]")) {
          msg.textContent = "Verbinde …";
          try {
            const r = await this._hass.callWS({ type: "s21_heizung/geraete", aktion: "testen", geraet: e });
            const w = r.werte || {};
            const txt = e.art === "speicher" ? `Ladestand ${w.soc != null ? fmt(w.soc) + " %" : "–"}, Leistung ${w.akku_w != null ? fmt(w.akku_w) + " W" : "–"}${w.schreibrecht === true ? " · Betriebsart änderbar: ja" : w.schreibrecht === false ? " · Betriebsart änderbar: <b>nein</b>" : ""}`
              : e.art === "wallbox" ? `Leistung ${fmt(w.w || 0)} W, Auto ${w.auto ? "steckt" : "nicht verbunden"}, Strom ${w.a != null ? fmt(w.a) + " A" : "–"}`
              : e.art === "bidi" ? `Leistung ${w.w != null ? fmt(w.w) + " W" : "–"}, Auto ${w.auto ? "steckt" : "nicht verbunden"}, Ladestand ${w.soc != null ? fmt(w.soc) + " %" : "– (ohne Ladestand entlädt die Hauszentrale nicht)"}`
              : e.art === "wp" ? `verbunden${w.w != null ? `, Leistung ${fmt(w.w)} W` : ""}${w.sg != null ? `, SG-Stufe ${w.sg}` : ""}`
              : `${Object.keys(w).length} Werte, ${Object.keys(r.schalter || {}).length} Schalter`;
            msg.innerHTML = r.ok ? `✓ ${txt}${w.hinweis ? `<br><span class="bad-line">${esc(w.hinweis)}</span>` : ""}` : `<span class="bad-line">✗ ${esc(r.fehler)}</span>`;
            if (w.sn && !e.sn) {
              e.sn = String(w.sn);
              const f = this.$("dx-form").querySelector('[data-dxf="sn"]');
              if (f) f.value = e.sn;
            }
          } catch (x) {
            msg.innerHTML = `<span class="bad-line">✗ ${esc(x.message || String(x))}</span>`;
          }
          return;
        }
        const liste = JSON.parse(JSON.stringify((this._settings || {}).geraete || []));
        const i = liste.findIndex((g) => g.id && g.id === e.id);
        if (i >= 0) liste[i] = e;
        else liste.push(e);
        if (await speichern(liste)) {
          this.$("dx-form").innerHTML = "";
          this._dxRender();
        }
        return;
      }
      const pr = c("[data-dxprobe]");
      if (pr) {
        const box = root.querySelector(`[data-dxmsg="${pr.dataset.dxprobe}"]`);
        if (!confirm("Probelauf: Der Speicher wird ca. 20 Sekunden mit bis zu 300 W entladen (oder geladen) und dann zurückgestellt. Starten?")) return;
        pr.disabled = true;
        box.textContent = "Probelauf läuft (ca. 25 s) …";
        try {
          const r = await this._hass.callWS({ type: "s21_heizung/geraete", aktion: "probelauf", ziel: pr.dataset.dxprobe });
          box.innerHTML = `${r.urteil === "ok" ? "✅" : r.urteil === "umgekehrt" ? "⚠️" : "ℹ️"} ${esc(r.text)}`;
          if (r.urteil === "umgekehrt" && confirm("Vorzeichen jetzt umkehren?")) {
            const liste = JSON.parse(JSON.stringify((this._settings || {}).geraete || []));
            const g = liste.find((x) => x.id === pr.dataset.dxprobe);
            g.vorzeichen_umkehren = !g.vorzeichen_umkehren;
            await speichern(liste);
          }
        } catch (x) {
          box.innerHTML = `<span class="bad-line">✗ ${esc(x.message || String(x))}</span>`;
        }
        pr.disabled = false;
        return;
      }
      const ue = c("[data-dxuebern]");
      if (ue) {
        const g = ((this._settings || {}).geraete || []).find((x) => x.id === ue.dataset.dxuebern);
        const live = (((this._dxDaten || {}).geraete || []).find((x) => x.id === g.id) || {});
        if (g.art === "speicher") {
          const belegt = ["speicher", "speicher2", "speicher3"].find((p) => !(this._cfg || {})[`${p}_soc`] || (this._cfg || {})[`${p}_soc`] === `sensor.hauszentrale_${g.id}_soc`) || "speicher";
          const ent = { [`${belegt}_soc`]: `sensor.hauszentrale_${g.id}_soc`, [`${belegt}_leistung`]: `sensor.hauszentrale_${g.id}_leistung` };
          await this._hass.callWS({ type: "s21_heizung/set_entities", entities: ent });
          const nr = belegt === "speicher" ? "" : belegt.slice(-1);
          await this._putSettings({ hat_speicher: 1, [nr ? `speicher${nr}_vorzeichen` : "speicher_vorzeichen"]: 0, ...(g.kap_kwh ? { [nr ? `speicher${nr}_kwh` : "speicher_kwh"]: g.kap_kwh } : {}), ep_akku_art: "direkt" });
          alert(`Zugeordnet: ${belegt === "speicher" ? "Speicher 1" : "Speicher " + nr} (Ladestand und Leistung). Der Energieplan steuert ihn jetzt direkt.`);
        } else {
          const netz = (live.entitaeten || []).find((x) => x.endsWith("_netz"));
          if (netz && confirm(`${netz} als Netz-Zähler verwenden?`)) {
            await this._hass.callWS({ type: "s21_heizung/set_entities", entities: { netz } });
            alert("Netz-Zähler zugeordnet. Bezug ist positiv – bei Bedarf „Einspeisung negativ“ in den Einstellungen anpassen.");
          } else alert(`Verfügbar:\n${(live.entitaeten || []).join("\n") || "noch keine Werte – kurz warten"}\n\nDiese Entitäten kannst du überall zuordnen (z. B. Heizstab-Schalter, SG-Ready-Kontakte).`);
        }
        this._loadConfig && this._loadConfig();
      }
    });
  };
}
