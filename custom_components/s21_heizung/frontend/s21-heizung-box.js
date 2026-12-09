/* Hauszentrale als eigenständige Box: Home Assistant läuft unsichtbar im Hintergrund.
   - Box-Modus: Seitenleiste von Home Assistant aus, Hauszentrale ist die Startseite
   - Geräte & System: Integrationen hinzufügen/entfernen (über die Einrichtungs-Assistenten von Home Assistant),
     gefundene Geräte, Zigbee anlernen, Geräte & Räume, Updates, Neustart, Datensicherung */

import { DX_HTML } from "./s21-heizung-direkt.js?v=7.0.6";

export const BOX_NAV = `<button data-view="geraete">🧩 Geräte</button>`;

export const BOX_HTML = `
  <!-- ===================== GERÄTE & SYSTEM ===================== -->
  <div class="view" data-view="geraete">
    <div class="box-grid">
      ${DX_HTML}
      <section class="card" style="grid-column:1/-1"><div class="card-head"><h3>🔎 Gefunden im Netz</h3><button class="ghost small" data-bxneu>↻</button></div><div data-k="bx-funde"><p class="dim small">lädt …</p></div></section>
      <section class="card"><div class="card-head"><h3>➕ Gerät / Dienst hinzufügen</h3></div><div data-k="bx-add"></div></section>
      <section class="card"><div class="card-head"><h3>📡 Zigbee & Funk</h3></div><div data-k="bx-funk"></div></section>
      <section class="card" style="grid-column:1/-1"><div class="card-head"><h3>🔌 Eingebundene Dienste</h3><span class="badge" data-k="bx-n">–</span></div><div data-k="bx-dienste"></div></section>
      <section class="card" style="grid-column:1/-1"><div class="card-head"><h3>📦 Geräte & Räume</h3></div><div data-k="bx-geraete"></div></section>
      <section class="card"><div class="card-head"><h3>⚙️ System</h3></div><div data-k="bx-system"></div></section>
      <section class="card"><div class="card-head"><h3>🖥️ Box-Modus</h3></div><div data-k="bx-modus"></div></section>
    </div>
    <div class="bx-dlg" data-k="bx-dlg" hidden><div class="bx-dlg-in" data-k="bx-dlg-in"></div></div>
  </div>`;

export const BOX_CSS = `
.box-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(440px, 1fr)); gap: 16px; align-items: start; }
.bx-z { display: flex; align-items: center; gap: 10px; padding: 7px 0; border-bottom: 1px solid rgba(127,127,127,.12); font-size: 14px; }
.bx-z > span:first-of-type { flex: 1; min-width: 0; } .bx-z small { display: block; color: var(--secondary-text-color); font-size: 12px; }
.view[data-view="geraete"] .bx-z b, .view[data-view="geraete"] .bx-z small, .view[data-view="geraete"] .bx-dlg-in b, .view[data-view="geraete"] label.chk b { font-size: 14.5px; text-transform: none; letter-spacing: normal; font-weight: 600; color: inherit; display: inline; }
.view[data-view="geraete"] .bx-z small { display: block; font-weight: 400; font-size: 12px; color: var(--secondary-text-color); }
.view[data-view="geraete"] .bx-dlg-in h3 { text-transform: none; letter-spacing: normal; font-size: 17px; color: var(--primary-text-color); }
.bx-z img { width: 28px; height: 28px; object-fit: contain; flex: none; }
.bx-such { width: 100%; box-sizing: border-box; padding: 8px 10px; border-radius: 10px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: var(--primary-text-color); font: inherit; margin-bottom: 6px; }
.bx-liste { max-height: 340px; overflow: auto; }
.bx-st { font-size: 11.5px; padding: 1px 8px; border-radius: 999px; background: rgba(46,157,87,.14); color: #2e9d57; white-space: nowrap; }
.bx-st.bad { background: rgba(229,83,75,.14); color: #c2554d; }
.bx-dlg { position: fixed; inset: 0; background: rgba(0,0,0,.45); z-index: 50; display: flex; align-items: center; justify-content: center; padding: 16px; }
.bx-dlg-in { background: var(--card-background-color, #fff); color: var(--primary-text-color); border-radius: 16px; padding: 18px 20px; width: min(560px, 100%); max-height: 88vh; overflow: auto; box-shadow: 0 10px 40px rgba(0,0,0,.35); }
.bx-dlg-in h3 { margin: 0 0 6px; }
.bx-form { display: flex; flex-direction: column; gap: 10px; margin: 12px 0; }
.bx-form label { display: flex; flex-direction: column; gap: 4px; font-size: 13px; color: var(--secondary-text-color); }
.bx-form label.ck { flex-direction: row; align-items: center; gap: 8px; color: var(--primary-text-color); }
.bx-form input, .bx-form select { padding: 8px 10px; border-radius: 10px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: var(--primary-text-color); font: inherit; font-size: 14px; }
.bx-fehler { color: #c2554d; font-size: 13px; }
.bx-menu { display: flex; flex-direction: column; gap: 6px; margin: 10px 0; }
.bx-menu button { text-align: left; padding: 10px 12px; border-radius: 10px; border: 1px solid var(--divider-color, #ccc); background: transparent; color: var(--primary-text-color); font: inherit; cursor: pointer; }
.bx-log { font-family: ui-monospace, monospace; font-size: 12px; background: rgba(127,127,127,.08); border-radius: 8px; padding: 6px 8px; max-height: 160px; overflow: auto; white-space: pre-wrap; }
`;

export function installBox(cls, h) {
  const { escapeHtml } = h;
  const esc = escapeHtml;
  const P = cls.prototype;
  const icon = (dom) => `https://brands.home-assistant.io/_/${encodeURIComponent(dom)}/icon.png`;

  /* ================= Box-Modus ================= */
  P._boxAnwenden = function () {
    if (!this._settings) return;
    const an = Number(this._settings.box_modus || 0) === 1;
    if (this._boxZustand === undefined && !an) {
      this._boxZustand = false; // nie an gewesen: Seitenleiste so lassen, wie der Nutzer sie hat
      return;
    }
    if (this._boxZustand === an && !this._boxZwang) return;
    this._boxZustand = an;
    this._boxZwang = false;
    if (an && this._boxHAzeigen) return; // gerade bewusst eingeblendet
    this.dispatchEvent(new CustomEvent("hass-dock-sidebar", { detail: { dock: an ? "always_hidden" : "docked" }, bubbles: true, composed: true }));
    try {
      if (an) localStorage.setItem("defaultPanel", JSON.stringify("s21-heizung"));
    } catch (e) {
      /* privat */
    }
  };

  /* ================= Daten ================= */
  P._bxLaden = async function () {
    const hs = this._hass;
    const [eintraege, funde, beschr, handler] = await Promise.all([
      hs.callWS({ type: "config_entries/get" }).catch(() => []),
      hs.callWS({ type: "config_entries/flow/progress" }).catch(() => []),
      this._bxBeschr ? Promise.resolve(this._bxBeschr) : hs.callWS({ type: "integration/descriptions" }).catch(() => null),
      this._bxHandler ? Promise.resolve(this._bxHandler) : hs.callApi("GET", "config/config_entries/flow_handlers").catch(() => []),
    ]);
    this._bxBeschr = beschr;
    this._bxHandler = handler;
    this._bxEintraege = eintraege || [];
    this._bxFunde = (funde || []).filter((f) => !["user", "reauth", "reconfigure"].includes((f.context || {}).source));
  };
  P._bxName = function (dom) {
    const b = this._bxBeschr || {};
    const x = ((b.core || {}).integration || {})[dom] || ((b.custom || {}).integration || {})[dom];
    return (x && x.name) || dom;
  };
  P._bxTr = async function (dom) {
    this._bxTrCache = this._bxTrCache || {};
    if (this._bxTrCache[dom]) return this._bxTrCache[dom];
    try {
      const lang = (this._hass.locale && this._hass.locale.language) || this._hass.language || "de";
      const r = await this._hass.callWS({ type: "frontend/get_translations", language: lang, category: "config", integration: [dom] });
      this._bxTrCache[dom] = r.resources || {};
    } catch (e) {
      this._bxTrCache[dom] = {};
    }
    return this._bxTrCache[dom];
  };

  P._bxZeigen = async function () {
    this._bxEvents();
    try {
      await this._bxLaden();
    } catch (e) {
      this.$("bx-funde").innerHTML = `<p class="bx-fehler">${esc(e.message || String(e))}</p>`;
      return;
    }
    this._bxRender();
  };

  P._bxRender = function () {
    const hs = this._hass;
    const user = hs.user || {};
    if (!user.is_admin) {
      this.$("bx-funde").innerHTML = `<p>Geräte hinzufügen und System-Einstellungen gehen nur mit einem Administrator-Konto.</p>`;
      return;
    }
    // Gefunden
    const f = this._bxFunde || [];
    this.$("bx-funde").innerHTML = f.length
      ? f.map((x) => `<div class="bx-z"><img src="${icon(x.handler)}" alt="" onerror="this.style.visibility='hidden'"><span><b>${esc(this._bxName(x.handler))}</b><small>${esc(Object.values((x.context || {}).title_placeholders || {}).join(" · ") || "neu im Netz gefunden")}</small></span><button class="primary small" data-bxweiter="${esc(x.flow_id)}" data-dom="${esc(x.handler)}">Hinzufügen</button><button class="ghost small" data-bxignor="${esc(x.flow_id)}" title="Nicht mehr anzeigen">Ignorieren</button></div>`).join("")
      : `<p class="dim small">Gerade nichts Neues. Neue Geräte im Netz (z. B. Shelly, ESPHome, Drucker, Fernseher, Wechselrichter) tauchen hier von selbst auf.</p>`;
    // Hinzufügen
    if (!this.$("bx-add").querySelector(".bx-such")) {
      this.$("bx-add").innerHTML = `<input class="bx-such" data-bxsuche placeholder="Hersteller oder Gerät suchen … (z. B. Shelly, Fritz, Tibber, Zigbee)"><div class="bx-liste" data-k="bx-treffer"></div>
        <p class="dim small">Hier stehen alle Dienste, die Home Assistant kennt. Die Einrichtung läuft Schritt für Schritt über deren eigenen Assistenten – angezeigt hier in der Hauszentrale.</p>`;
    }
    this._bxSuche();
    // Funk
    const doms = new Set((this._bxEintraege || []).map((e) => e.domain));
    const z2m = doms.has("mqtt");
    this.$("bx-funk").innerHTML = `
      ${doms.has("zha") ? `<div class="bx-z"><img src="${icon("zha")}" alt="" onerror="this.style.visibility='hidden'"><span><b>Zigbee (ZHA)</b><small>Gerät in den Anlern-Modus bringen (meist Knopf lange drücken), dann starten.</small></span><button class="primary small" data-bxzha>Anlernen 4 min</button></div>` : ""}
      ${z2m ? `<div class="bx-z"><img src="${icon("mqtt")}" alt="" onerror="this.style.visibility='hidden'"><span><b>Zigbee2MQTT</b><small>Öffnet das Anlernen über MQTT.</small></span><button class="primary small" data-bxz2m>Anlernen 4 min</button></div>` : ""}
      ${doms.has("zwave_js") ? `<div class="bx-z"><img src="${icon("zwave_js")}" alt="" onerror="this.style.visibility='hidden'"><span><b>Z-Wave</b><small>Inklusion bitte über „Gerät hinzufügen › Z-Wave“ starten.</small></span></div>` : ""}
      ${!doms.has("zha") && !z2m ? `<p class="dim small">Für Zigbee einen USB-Stick (z. B. SONOFF ZBDongle, SkyConnect) einstecken – er wird oben unter „Gefunden“ angezeigt – oder unter „Hinzufügen“ „Zigbee Home Automation“ wählen.</p>` : ""}
      <div class="bx-log" data-k="bx-log" hidden></div>`;
    // Dienste
    const e = (this._bxEintraege || []).filter((x) => !["s21_heizung", "backup", "hassio", "go2rtc", "sun", "radio_browser", "shopping_list", "google_translate", "met"].includes(x.domain) || x.state !== "loaded");
    this.$("bx-n").textContent = String(e.length);
    this.$("bx-dienste").innerHTML = `<input class="bx-such" data-bxdsuche placeholder="Filtern …"><div class="bx-liste">${e
      .sort((a, b) => this._bxName(a.domain).localeCompare(this._bxName(b.domain)))
      .map((x) => `<div class="bx-z" data-name="${esc((this._bxName(x.domain) + " " + x.title).toLowerCase())}"><img src="${icon(x.domain)}" alt="" onerror="this.style.visibility='hidden'"><span><b>${esc(x.title)}</b><small>${esc(this._bxName(x.domain))}</small></span>
        <span class="bx-st ${x.state === "loaded" ? "" : "bad"}">${x.state === "loaded" ? "läuft" : x.state === "setup_retry" ? "versucht erneut" : x.state === "not_loaded" ? "aus" : "Fehler"}</span>
        ${x.supports_options ? `<button class="ghost small" data-bxopt="${esc(x.entry_id)}" data-dom="${esc(x.domain)}" title="Optionen">⚙</button>` : ""}
        <button class="ghost small" data-bxreload="${esc(x.entry_id)}" title="Neu laden">↻</button><button class="ghost small" data-bxdel="${esc(x.entry_id)}" data-titel="${esc(x.title)}" title="Entfernen">🗑</button></div>`)
      .join("")}</div>`;
    // Geräte & Räume
    const devs = Object.values(hs.devices || {}).filter((d) => !d.entry_type && d.name);
    const areas = Object.values(hs.areas || {});
    const nEnt = {};
    Object.values(hs.entities || {}).forEach((en) => {
      if (en.device_id) nEnt[en.device_id] = (nEnt[en.device_id] || 0) + 1;
    });
    this.$("bx-geraete").innerHTML = `<input class="bx-such" data-bxgsuche placeholder="Gerät suchen …"><div class="bx-liste">${devs
      .sort((a, b) => (a.name_by_user || a.name).localeCompare(b.name_by_user || b.name))
      .map((d) => `<div class="bx-z" data-name="${esc(((d.name_by_user || d.name) + " " + (d.manufacturer || "") + " " + (d.model || "")).toLowerCase())}"><span><b>${esc(d.name_by_user || d.name)}</b><small>${esc([d.manufacturer, d.model].filter(Boolean).join(" · "))} · ${nEnt[d.id] || 0} Werte</small></span>
        <select data-bxarea="${esc(d.id)}"><option value="">– kein Raum –</option>${areas.map((a) => `<option value="${esc(a.area_id)}" ${d.area_id === a.area_id ? "selected" : ""}>${esc(a.name)}</option>`).join("")}<option value="__neu">＋ neuer Raum …</option></select>
        <button class="ghost small" data-bxren="${esc(d.id)}" data-name="${esc(d.name_by_user || d.name)}" title="Umbenennen">✏️</button></div>`)
      .join("") || `<p class="dim small">Noch keine Geräte.</p>`}</div>
      <p class="dim small">Neue Werte danach in der Hauszentrale zuordnen: Einstellungen › Sensoren › „🔎 Automatisch suchen“, Räume unter „🛋️ Zuhause“ übernehmen.</p>`;
    this._bxSystem();
    this._bxModusRender();
  };

  P._bxSuche = function () {
    const box = this.$("bx-treffer");
    if (!box) return;
    const q = ((this.$("bx-add").querySelector("[data-bxsuche]") || {}).value || "").toLowerCase().trim();
    const b = this._bxBeschr || {};
    const alle = { ...((b.core || {}).integration || {}), ...((b.custom || {}).integration || {}) };
    const handler = new Set(this._bxHandler || []);
    let liste = Object.entries(alle)
      .filter(([dom, x]) => (x.config_flow || handler.has(dom)) && x.integration_type !== "virtual" && x.integration_type !== "entity" && x.integration_type !== "system")
      .map(([dom, x]) => ({ dom, name: x.name || dom }));
    // virtuelle Marken (z. B. „IKEA“ → „Zigbee“) mitnehmen
    Object.entries(alle).forEach(([dom, x]) => {
      if (x.integration_type === "virtual" && x.supported_by) liste.push({ dom: x.supported_by, name: `${x.name || dom} → ${(alle[x.supported_by] || {}).name || x.supported_by}` });
    });
    if (q) liste = liste.filter((x) => (x.name + " " + x.dom).toLowerCase().includes(q));
    else {
      const top = ["shelly", "esphome", "zha", "mqtt", "fritz", "fritzbox", "tibber", "tasmota", "hue", "tuya", "sonos", "homematicip_cloud", "modbus", "sma", "fronius", "solaredge", "huawei_solar", "mobile_app", "local_calendar", "caldav", "google", "onvif", "reolink", "unifiprotect", "forecast_solar", "openweathermap", "nina", "dwd_weather_warnings"];
      liste = top.map((d) => liste.find((x) => x.dom === d)).filter(Boolean);
    }
    box.innerHTML = liste.slice(0, 60).map((x) => `<div class="bx-z"><img src="${icon(x.dom)}" alt="" onerror="this.style.visibility='hidden'"><span><b>${esc(x.name)}</b><small>${esc(x.dom)}</small></span><button class="ghost small" data-bxstart="${esc(x.dom)}">Einrichten</button></div>`).join("") || `<p class="dim small">Nichts gefunden.</p>`;
  };

  /* ================= Einrichtungs-Assistent (Config Flow) ================= */
  P._bxDlg = function (html) {
    const d = this.$("bx-dlg");
    if (html == null) {
      d.hidden = true;
      this._bxFlow = null;
      return;
    }
    this.$("bx-dlg-in").innerHTML = html;
    d.hidden = false;
  };

  P._bxFlowStart = async function (art, dom, id) {
    this._bxDlg(`<p>Starte …</p>`);
    try {
      let r;
      if (art === "neu") r = await this._hass.callApi("POST", "config/config_entries/flow", { handler: dom, show_advanced_options: false });
      else if (art === "weiter") r = await this._hass.callApi("GET", `config/config_entries/flow/${id}`);
      else r = await this._hass.callApi("POST", "config/config_entries/options/flow", { handler: id });
      this._bxFlow = { art: art === "opt" ? "opt" : "cfg", gefunden: art === "weiter", dom, r };
      await this._bxSchritt(r);
    } catch (e) {
      this._bxDlg(`<h3>${esc(this._bxName(dom))}</h3><p class="bx-fehler">${esc(e.body && e.body.message ? e.body.message : e.message || String(e))}</p><div class="ed-actions static"><button class="ghost" data-bxzu>Schließen</button></div>`);
    }
  };

  P._bxSchritt = async function (r) {
    const dom = r.handler || this._bxFlow.dom;
    const tr = await this._bxTr(dom.split(".")[0]);
    const pre = this._bxFlow.art === "opt" ? `component.${dom}.options` : `component.${dom}.config`;
    const T = (k, d = "") => tr[`${pre}.${k}`] || d;
    const ph = (s) => String(s || "").replace(/\{(\w+)\}/g, (_, k) => ((r.description_placeholders || {})[k] ?? `{${k}}`));
    const md = (s) => esc(ph(s)).replace(/\*\*(.+?)\*\*/g, "<b>$1</b>").replace(/\[([^\]]+)\]\((https?:[^)]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>').replace(/\n/g, "<br>");
    const titel = esc(this._bxName(dom));
    if (r.type === "create_entry") {
      this._bxDlg(`<h3>✅ ${titel} eingerichtet</h3><p>${esc(r.title || "")}</p><p class="dim small">Die neuen Werte stehen gleich in Home Assistant bereit. In der Hauszentrale unter Einstellungen › Sensoren mit „🔎 Automatisch suchen“ zuordnen.</p><div class="ed-actions static"><button class="primary" data-bxzu>Fertig</button></div>`);
      this._bxFlow = null;
      setTimeout(() => this._bxZeigen(), 1500);
      return;
    }
    if (r.type === "abort") {
      const grund = T(`abort.${r.reason}`, tr[`component.${dom}.config.abort.${r.reason}`] || r.reason);
      this._bxDlg(`<h3>${titel}</h3><p>${md(grund)}</p><div class="ed-actions static"><button class="primary" data-bxzu>Schließen</button></div>`);
      this._bxFlow = null;
      setTimeout(() => this._bxZeigen(), 800);
      return;
    }
    if (r.type === "external") {
      this._bxDlg(`<h3>${titel}</h3><p>Die Anmeldung läuft auf der Seite des Anbieters.</p><div class="ed-actions static"><a class="primary" href="${esc(r.url)}" target="_blank" rel="noopener" style="padding:8px 14px;border-radius:10px;text-decoration:none;color:#fff;background:var(--primary-color,#f08a24)">Anmelden öffnen</a><button class="ghost" data-bxpruef>Ich bin fertig</button><button class="ghost" data-bxabbr>Abbrechen</button></div>`);
      return;
    }
    if (r.type === "progress" || r.type === "show_progress") {
      this._bxDlg(`<h3>${titel}</h3><p>⏳ ${md(T(`progress.${r.progress_action}`, "Einen Moment …"))}</p><div class="ed-actions static"><button class="ghost" data-bxabbr>Abbrechen</button></div>`);
      setTimeout(() => this._bxFlow && this._bxSenden({}, true), 3000);
      return;
    }
    if (r.type === "menu") {
      const opts = Array.isArray(r.menu_options) ? r.menu_options.map((o) => [o, T(`step.${r.step_id}.menu_options.${o}`, o)]) : Object.entries(r.menu_options || {});
      this._bxDlg(`<h3>${esc(T(`step.${r.step_id}.title`, titel))}</h3><p class="small">${md(T(`step.${r.step_id}.description`, ""))}</p><div class="bx-menu">${opts.map(([k, t]) => `<button data-bxmenu="${esc(k)}">${esc(t)}</button>`).join("")}</div><div class="ed-actions static"><button class="ghost" data-bxabbr>Abbrechen</button></div>`);
      return;
    }
    // Formular
    const felder = (r.data_schema || []).map((f) => {
      const lab = esc(T(`step.${r.step_id}.data.${f.name}`, f.name)) + (f.required ? "" : ` <span class="dim">(optional)</span>`);
      const hilfe = T(`step.${r.step_id}.data_description.${f.name}`, "");
      const def = f.default ?? (f.description && f.description.suggested_value) ?? "";
      const sel = f.selector || {};
      const fehl = r.errors && r.errors[f.name] ? `<span class="bx-fehler">${esc(T(`error.${r.errors[f.name]}`, r.errors[f.name]))}</span>` : "";
      let inp;
      if (f.type === "boolean" || sel.boolean) inp = `<label class="ck"><input type="checkbox" data-bxf="${esc(f.name)}" data-art="bool" ${def ? "checked" : ""}> ${lab}</label>`;
      else if (f.type === "select" || sel.select) {
        const op = (sel.select ? sel.select.options : f.options) || [];
        const liste = Array.isArray(op) ? op.map((o) => (Array.isArray(o) ? o : typeof o === "object" ? [o.value, o.label] : [o, o])) : Object.entries(op);
        const tk = sel.select && sel.select.translation_key;
        inp = `<label>${lab}<select data-bxf="${esc(f.name)}">${liste.map(([v, t]) => `<option value="${esc(v)}" ${String(def) === String(v) ? "selected" : ""}>${esc(tk ? tr[`component.${dom}.selector.${tk}.options.${v}`] || t : t)}</option>`).join("")}</select></label>`;
      } else if (f.type === "integer" || f.type === "float" || sel.number) inp = `<label>${lab}<input type="number" data-bxf="${esc(f.name)}" data-art="zahl" value="${esc(def)}" step="${f.type === "integer" ? 1 : "any"}"></label>`;
      else if (f.type === "constant") inp = `<p class="small">${lab}: <b>${esc(f.value ?? def)}</b></p>`;
      else {
        const pw = /pass|token|key|secret|pin/i.test(f.name) || (sel.text && sel.text.type === "password");
        inp = `<label>${lab}<input ${pw ? 'type="password" autocomplete="new-password"' : ""} data-bxf="${esc(f.name)}" value="${esc(typeof def === "object" ? "" : def)}"></label>`;
      }
      return inp + (hilfe ? `<span class="dim small">${md(hilfe)}</span>` : "") + fehl;
    });
    const fehlerBase = r.errors && r.errors.base ? `<p class="bx-fehler">${esc(T(`error.${r.errors.base}`, r.errors.base))}</p>` : "";
    this._bxDlg(`<h3>${esc(T(`step.${r.step_id}.title`, titel))}</h3><p class="small">${md(T(`step.${r.step_id}.description`, ""))}</p>${fehlerBase}
      <div class="bx-form">${felder.join("") || `<p class="dim small">Keine Eingaben nötig.</p>`}</div>
      <div class="ed-actions static"><button class="primary" data-bxsend>${r.last_step === false ? "Weiter" : "Absenden"}</button><button class="ghost" data-bxabbr>Abbrechen</button></div>`);
  };

  P._bxSenden = async function (daten, still) {
    const fl = this._bxFlow;
    if (!fl) return;
    const base = fl.art === "opt" ? "config/config_entries/options/flow" : "config/config_entries/flow";
    try {
      if (!still) this.$("bx-dlg-in").querySelectorAll("button").forEach((b) => (b.disabled = true));
      const r = await this._hass.callApi("POST", `${base}/${fl.r.flow_id}`, daten);
      fl.r = r;
      await this._bxSchritt(r);
    } catch (e) {
      this._bxDlg(`<h3>${esc(this._bxName(fl.dom))}</h3><p class="bx-fehler">${esc(e.body && e.body.message ? e.body.message : e.message || String(e))}</p><div class="ed-actions static"><button class="ghost" data-bxzu>Schließen</button></div>`);
    }
  };

  P._bxAbbrechen = async function () {
    const fl = this._bxFlow;
    this._bxDlg(null);
    // Gefundene Geräte bleiben in der Liste – nur selbst gestartete Assistenten verwerfen
    if (fl && fl.r && fl.r.flow_id && !fl.gefunden) {
      const base = fl.art === "opt" ? "config/config_entries/options/flow" : "config/config_entries/flow";
      this._hass.callApi("DELETE", `${base}/${fl.r.flow_id}`).catch(() => {});
    }
  };

  /* ================= System ================= */
  P._bxSystem = function () {
    const hs = this._hass;
    const upd = Object.entries(hs.states)
      .filter(([id, s]) => id.startsWith("update.") && s && s.state === "on")
      .map(([id, s]) => ({ ...s, entity_id: id }));
    const hassio = !!(hs.services.hassio && hs.services.hassio.backup_full);
    const backup = !!(hs.services.backup && (hs.services.backup.create_automatic || hs.services.backup.create));
    this.$("bx-system").innerHTML = `
      <div class="bx-z"><span><b>Home Assistant ${esc((hs.config || {}).version || "")}</b><small>${esc((hs.config || {}).location_name || "")}</small></span></div>
      <h4 style="margin:10px 0 4px">Updates ${upd.length ? `(${upd.length})` : ""}</h4>
      ${upd.length ? upd.map((u) => { const a = u.attributes || {}; return `<div class="bx-z"><span><b>${esc(a.title || a.friendly_name || u.entity_id)}</b><small>${esc(a.installed_version || "")} → ${esc(a.latest_version || "")}${a.in_progress ? " · läuft …" : ""}</small></span>${a.release_url ? `<a class="ghost small" href="${esc(a.release_url)}" target="_blank" rel="noopener">Was ist neu</a>` : ""}<button class="primary small" data-bxupd="${esc(u.entity_id)}" ${a.in_progress ? "disabled" : ""}>Installieren</button></div>`; }).join("") : `<p class="dim small">✓ Alles aktuell.</p>`}
      <h4 style="margin:12px 0 4px">Wartung</h4>
      <div class="ed-actions static">
        ${hassio || backup ? `<button class="ghost" data-bxbackup="${hassio ? "hassio" : "backup"}">💾 Datensicherung jetzt</button>` : ""}
        <button class="ghost" data-bxrestart>↻ Home Assistant neu starten</button>
      </div>
      <p class="dim small">Vor großen Updates macht Home Assistant auf Wunsch selbst eine Sicherung. Sicherungen am besten zusätzlich auf einen USB-Stick oder ins Netz (Einstellungen von Home Assistant › System › Sicherungen).</p>`;
  };

  P._bxModusRender = function () {
    const an = Number((this._settings || {}).box_modus || 0) === 1;
    this.$("bx-modus").innerHTML = `
      <p class="small">Im Box-Modus ist die Hauszentrale die einzige Oberfläche: Die Seitenleiste von Home Assistant verschwindet und die Hauszentrale öffnet sich als Startseite. Home Assistant läuft unsichtbar im Hintergrund und kümmert sich um die Geräte.</p>
      <label class="chk"><input type="checkbox" data-bxmodus ${an ? "checked" : ""}> <b>Box-Modus an</b></label>
      <div class="ed-actions static"><button class="ghost small" data-bxha>${this._boxHAzeigen ? "Home Assistant wieder ausblenden" : "Home Assistant kurz einblenden"}</button></div>
      <p class="dim small">Gilt für jedes Gerät, auf dem die Hauszentrale geöffnet wird (Tablet, Handy, PC). Zurück jederzeit hier auf dieser Seite.</p>`;
  };

  /* ================= Ereignisse ================= */
  P._bxEvents = function () {
    const root = this.shadowRoot.querySelector('.view[data-view="geraete"]');
    if (!root || root._ok) return;
    root._ok = true;
    const hs = () => this._hass;
    root.addEventListener("input", (ev) => {
      const t = ev.target;
      if (t.matches("[data-bxsuche]")) {
        clearTimeout(this._bxSucheT);
        this._bxSucheT = setTimeout(() => this._bxSuche(), 200);
      }
      if (t.matches("[data-bxdsuche],[data-bxgsuche]")) {
        const q = t.value.toLowerCase();
        t.parentElement.querySelectorAll(".bx-z[data-name]").forEach((z) => (z.hidden = q && !z.dataset.name.includes(q)));
      }
    });
    root.addEventListener("change", async (ev) => {
      const t = ev.target;
      if (t.matches("[data-bxmodus]")) {
        this._boxHAzeigen = false;
        this._boxZwang = true;
        await this._putSettings({ box_modus: t.checked ? 1 : 0 });
        this._boxAnwenden();
        return this._bxModusRender();
      }
      if (t.dataset.bxarea != null) {
        let area = t.value;
        if (area === "__neu") {
          const n = prompt("Name des neuen Raums:");
          if (!n) return this._bxRender();
          try {
            const a = await hs().callWS({ type: "config/area_registry/create", name: n });
            area = a.area_id;
          } catch (e) {
            alert(e.message || String(e));
            return;
          }
        }
        try {
          await hs().callWS({ type: "config/device_registry/update", device_id: t.dataset.bxarea, area_id: area || null });
        } catch (e) {
          alert(e.message || String(e));
        }
      }
    });
    root.addEventListener("click", async (ev) => {
      const t = ev.target;
      const c = (s) => t.closest(s);
      if (c("[data-bxneu]")) return this._bxZeigen();
      const st = c("[data-bxstart]");
      if (st) return this._bxFlowStart("neu", st.dataset.bxstart);
      const we = c("[data-bxweiter]");
      if (we) return this._bxFlowStart("weiter", we.dataset.dom, we.dataset.bxweiter);
      const op = c("[data-bxopt]");
      if (op) return this._bxFlowStart("opt", op.dataset.dom, op.dataset.bxopt);
      const ig = c("[data-bxignor]");
      if (ig) {
        await hs().callWS({ type: "config_entries/ignore_flow", flow_id: ig.dataset.bxignor, title: "ignoriert" }).catch((e) => alert(e.message));
        return this._bxZeigen();
      }
      if (c("[data-bxzu]")) return this._bxDlg(null);
      if (c("[data-bxabbr]")) return this._bxAbbrechen();
      if (c("[data-bxpruef]")) return this._bxSenden({});
      const mn = c("[data-bxmenu]");
      if (mn) return this._bxSenden({ next_step_id: mn.dataset.bxmenu });
      if (c("[data-bxsend]")) {
        const d = {};
        this.$("bx-dlg-in").querySelectorAll("[data-bxf]").forEach((i) => {
          const k = i.dataset.bxf;
          if (i.dataset.art === "bool") d[k] = i.checked;
          else if (i.dataset.art === "zahl") {
            if (i.value !== "") d[k] = Number(i.value);
          } else if (i.value !== "") d[k] = i.value;
        });
        return this._bxSenden(d);
      }
      const rl = c("[data-bxreload]");
      if (rl) {
        await hs().callApi("POST", `config/config_entries/entry/${rl.dataset.bxreload}/reload`).catch((e) => alert(e.message));
        return this._bxZeigen();
      }
      const dl = c("[data-bxdel]");
      if (dl) {
        if (!confirm(`„${dl.dataset.titel}“ wirklich entfernen? Die Geräte und Werte dieses Dienstes verschwinden aus Home Assistant.`)) return;
        await hs().callApi("DELETE", `config/config_entries/entry/${dl.dataset.bxdel}`).catch((e) => alert(e.message));
        return this._bxZeigen();
      }
      const rn = c("[data-bxren]");
      if (rn) {
        const n = prompt("Neuer Name:", rn.dataset.name);
        if (!n) return;
        await hs().callWS({ type: "config/device_registry/update", device_id: rn.dataset.bxren, name_by_user: n }).catch((e) => alert(e.message));
        return setTimeout(() => this._bxRender(), 500);
      }
      const up = c("[data-bxupd]");
      if (up) {
        if (!confirm("Update jetzt installieren?")) return;
        up.disabled = true;
        await hs().callService("update", "install", { entity_id: up.dataset.bxupd }).catch((e) => alert(e.message));
        return;
      }
      if (c("[data-bxrestart]")) {
        if (!confirm("Home Assistant jetzt neu starten? Die Hauszentrale ist dann etwa eine Minute nicht erreichbar.")) return;
        return hs().callService("homeassistant", "restart").catch(() => {});
      }
      const bk = c("[data-bxbackup]");
      if (bk) {
        const name = `Hauszentrale ${new Date().toLocaleDateString("de-DE")}`;
        bk.disabled = true;
        bk.textContent = "💾 Sicherung läuft …";
        try {
          if (bk.dataset.bxbackup === "hassio") await hs().callService("hassio", "backup_full", { name });
          else if (hs().services.backup.create_automatic) await hs().callService("backup", "create_automatic", {});
          else await hs().callService("backup", "create", {});
          bk.textContent = "✓ Sicherung erstellt";
        } catch (e) {
          bk.textContent = "Sicherung fehlgeschlagen";
          alert(e.message || String(e));
        }
        return;
      }
      if (c("[data-bxha]")) {
        this._boxHAzeigen = !this._boxHAzeigen;
        this.dispatchEvent(new CustomEvent("hass-dock-sidebar", { detail: { dock: this._boxHAzeigen ? "docked" : "always_hidden" }, bubbles: true, composed: true }));
        return this._bxModusRender();
      }
      if (c("[data-bxzha]")) {
        const log = this.$("bx-log");
        log.hidden = false;
        log.textContent = "Anlernen läuft (4 min) – jetzt das Gerät in den Anlern-Modus bringen …\n";
        try {
          if (this._bxZhaAb) this._bxZhaAb();
          this._bxZhaAb = await hs().connection.subscribeMessage((m) => {
            const txt = typeof m === "string" ? m : m.msg || m.message || JSON.stringify(m);
            if (/joined|interview|device|Gerät|initialized/i.test(txt)) log.textContent += txt.slice(0, 200) + "\n";
            log.scrollTop = log.scrollHeight;
          }, { type: "zha/devices/permit", duration: 240 });
          setTimeout(() => {
            if (this._bxZhaAb) this._bxZhaAb();
            this._bxZhaAb = null;
            log.textContent += "Anlernen beendet.\n";
          }, 242000);
        } catch (e) {
          log.textContent += "Fehler: " + (e.message || String(e));
        }
        return;
      }
      if (c("[data-bxz2m]")) {
        const log = this.$("bx-log");
        log.hidden = false;
        try {
          await hs().callService("mqtt", "publish", { topic: "zigbee2mqtt/bridge/request/permit_join", payload: JSON.stringify({ value: true, time: 240 }) });
          log.textContent = "Zigbee2MQTT: Anlernen für 4 min geöffnet – jetzt das Gerät in den Anlern-Modus bringen. Neue Geräte erscheinen danach unter „Geräte & Räume“.\n";
        } catch (e) {
          log.textContent = "Fehler: " + (e.message || String(e));
        }
      }
    });
  };
}
