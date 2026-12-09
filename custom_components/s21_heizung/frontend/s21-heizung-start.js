/* Einrichtungs-Assistent ab 6.0: Energie zuerst (PV, Speicher, Tarif, Wärmepumpe, E-Auto) – der Miner ist ein Bonus.
   Nutzt die Schritte des bisherigen Assistenten für Miner, Puffer und Pumpen weiter. */

import { bidiRegister } from "./s21-heizung-direkt.js?v=7.0.6";

export const START_CSS = `
.wz-hat { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 10px; margin: 8px 0 12px; }
.wz-hat button { text-align: left; border: 2px solid var(--divider-color, rgba(127,127,127,.3)); background: transparent; color: var(--primary-text-color); border-radius: 14px; padding: 12px 14px; cursor: pointer; font: inherit; display: flex; gap: 10px; align-items: flex-start; }
.wz-hat button span { font-size: 22px; line-height: 1; }
.wz-hat button small { display: block; color: var(--secondary-text-color); font-size: 12px; margin-top: 2px; }
.wz-hat button.sel { border-color: var(--s21-orange, #f08a24); background: rgba(240,138,36,.08); }
.wz-hat button.bonus { border-style: dashed; }
.wz-kat select, .wz-kat input { font: inherit; padding: 9px 10px; border-radius: 10px; border: 1px solid var(--divider-color, rgba(127,127,127,.35)); background: var(--secondary-background-color, transparent); color: var(--primary-text-color); }
.wz-anl { margin-top: 8px; }
.wz-anl ol { margin: 6px 0 0 18px; padding: 0; display: grid; gap: 4px; }
.wz-hinweis { background: rgba(61,123,224,.09); border-radius: 12px; padding: 10px 12px; font-size: 13.5px; margin: 10px 0; }
.wz-werte { font-size: 13.5px; margin: 8px 0; }
.wz-werte b { font-size: 15px; }
`;

const HAT = [
  ["pv", "☀️", "PV-Anlage", "auch Balkonkraftwerk"],
  ["speicher", "🔋", "Hausspeicher", "Batterie im Haus oder am Balkon"],
  ["wp", "♨️", "Wärmepumpe", "heizt oder macht Warmwasser"],
  ["auto", "🚗", "E-Auto", "Wallbox oder Steckdose"],
  ["heizung", "🔥", "Andere Heizung", "Öl, Gas, Pellets, Holz, Puffer"],
  ["miner", "⛏️", "Bitcoin-Miner", "Bonus: heizt und verdient"],
];

export function installStart(cls, h) {
  const { escapeHtml } = h;
  const esc = escapeHtml;
  const P = cls.prototype;
  const altSteps = P._wzSteps;
  const altRender = P._wzRender;
  const altOpen = P._wzOpen;

  P._wzOpen = function () {
    altOpen.call(this);
    const s = this._settings || {};
    const w = this._wz;
    const lasten = s.ep_lasten || [];
    w.hat = {
      pv: !!Number(s.solar_seite ?? 1),
      speicher: !!Number(s.hat_speicher),
      wp: s.kessel === "wp" || !!Number(s.wp_puffer) || !!Number(s.wp_sg_aktiv),
      auto: lasten.some((l) => l.art === "auto"),
      heizung: ["oel", "gas", "pellets", "fernwaerme"].includes(s.kessel) || !!Number(s.kamin_aktiv),
      miner: !!Number(s.hat_miner ?? 1) && (!!(this._cfg || {}).miner_switch || !!Object.keys(this._direkt || {}).length),
    };
    if (!w.hat.miner && Number(s.hat_miner ?? 1) && !(this._cfg || {}).puffer_oben) w.hat.miner = false;
    w.geraete = JSON.parse(JSON.stringify(s.geraete || []));
    w.lasten = JSON.parse(JSON.stringify(lasten));
    w.set.tarif_art = s.tarif_art || "fest";
    w.set.tarif_quelle = s.tarif_quelle && s.tarif_quelle !== "sensor" ? s.tarif_quelle : "boerse";
    w.set.ep_aktiv = s.ep_aktiv === undefined ? 1 : s.ep_aktiv;
    if (!w.set.ep_aktiv) w.set.ep_aktiv = 1;
    this._wzKatalog();
    this._wzRender();
  };

  P._wzKatalog = async function () {
    if (this._wzKat || !this._hass || this._demo) return;
    try {
      this._wzKat = await this._hass.callWS({ type: "s21_heizung/geraete", aktion: "katalog" });
      if (this._wz && !this.$("wz-modal").hidden) this._wzRender();
    } catch (e) {
      this._wzKat = { speicher: [], waermepumpen: [], tarife: [], zonen: [] };
    }
  };

  P._wzSteps = function () {
    const w = this._wz || {};
    const hat = w.hat || {};
    const steps = [{ id: "start6", t: "Willkommen" }, { id: "strom6", t: "Strom" }, { id: "tarif6", t: "Tarif" }];
    if (hat.speicher) steps.push({ id: "speicher6", t: "Speicher" });
    if (hat.wp) steps.push({ id: "wp6", t: "Wärmepumpe" });
    if (hat.auto) steps.push({ id: "auto6", t: "E-Auto" });
    if (hat.miner) {
      altSteps.call(this).filter((s) => !["start", "fertig", "strom", ...(hat.wp ? ["wp"] : [])].includes(s.id)).forEach((s) => steps.push(s));
    } else if (hat.heizung || hat.wp) {
      steps.push({ id: "heizung6", t: "Heizung" });
    }
    steps.push({ id: "plan6", t: "Energieplan" }, { id: "fertig6", t: "Fertig" });
    return steps;
  };

  const feld = (k, l, wert, typ = "number", extra = "") => `<label class="wz-f"><span>${l}</span><span class="u"><input type="${typ}" data-wzs="${k}" ${typ === "text" ? 'data-sel="1"' : ""} value="${esc(String(wert ?? ""))}" ${extra}></span></label>`;
  const haken = (k, l, an) => `<label class="chk"><input type="checkbox" data-wzs="${k}" ${an ? "checked" : ""}> ${l}</label>`;

  P._wzRender = function () {
    const w = this._wz;
    if (!w || !w.hat) return; // _wzOpen setzt erst noch die Ausstattung
    const steps = this._wzSteps();
    if (w.i >= steps.length) w.i = steps.length - 1;
    const st = steps[w.i];
    if (!["start6", "strom6", "tarif6", "speicher6", "wp6", "auto6", "heizung6", "plan6", "fertig6"].includes(st.id)) return altRender.call(this);
    this.$("wz-steps").innerHTML = steps.map((s, i) => `<span class="${i === w.i ? "cur" : i < w.i ? "done" : ""}">${i + 1}. ${s.t}</span>`).join("");
    const kat = this._wzKat || { speicher: [], waermepumpen: [], tarife: [], zonen: [] };
    const s = w.set;
    let html = "";
    if (st.id === "start6") {
      html = `<h2>Hauszentrale einrichten</h2>
        <p>Die Hauszentrale ist dein Energiemanager: Sonne, Speicher, Strompreis, Wärmepumpe, E-Auto und Räume – alles vorausschauend und mit Begründung. Wähle, was du hast – der Assistent fragt dann nur danach.</p>
        <div class="wz-hat">${HAT.map(([k, i, n, t]) => `<button class="${w.hat[k] ? "sel" : ""} ${k === "miner" ? "bonus" : ""}" data-wzhat="${k}"><span>${i}</span><div><b>${n}</b><small>${t}</small></div></button>`).join("")}</div>
        ${w.hat.miner ? `<h3 class="wz-q">Wofür nutzt du deine Miner?</h3><div class="wz-pick">
          <button class="${w.anw === "heizung" ? "sel" : ""}" data-wzan="heizung"><span>🔥</span><b>Heizung</b><small>Der Miner heizt einen Pufferspeicher.</small></button>
          <button class="${w.anw === "ueberschuss" ? "sel" : ""}" data-wzan="ueberschuss"><span>☀️</span><b>Überschuss-Mining</b><small>Nur mit Strom, der sonst eingespeist würde.</small></button></div>
          ${w.anw === "ueberschuss" ? `<div class="wz-pick small"><button class="${w.kue !== "luft" ? "sel" : ""}" data-wzkue="hydro"><span>💧</span><b>Hydro</b><small>Wasserkreis mit Pumpe</small></button><button class="${w.kue === "luft" ? "sel" : ""}" data-wzkue="luft"><span>🌀</span><b>Luftgekühlt</b><small>keine Pumpen</small></button></div>` : ""}` : ""}
        <div class="wz-lang"><span>Sprache / Language:</span>${[["de", "🇩🇪 Deutsch"], ["en", "🇬🇧 English"], ["fr", "🇫🇷 Français"], ["nl", "🇳🇱 Nederlands"], ["es", "🇪🇸 Español"]].map(([l, t]) => `<button class="${this._lang === l ? "sel" : ""}" data-lang="${l}">${t}</button>`).join("")}</div>
        <div class="wz-big"><button class="primary" data-wzgo="1">Los geht's →</button><button class="ghost" data-wzdemo>🎬 Erst die Demo ansehen</button></div>
        <p class="dim small">Nichts wird geschaltet, bevor du am Ende auf „Speichern“ drückst – und auch dann erst einmal nur beobachtet, wenn du möchtest.</p>`;
    } else if (st.id === "strom6") {
      html = `<h2>Strom & Zähler</h2><p class="dim">Der Netz-Zähler ist das Wichtigste: Er zeigt, ob gerade Strom bezogen oder eingespeist wird (z. B. Shelly Pro 3EM, Lesekopf am Zähler, Wechselrichter-Zähler).</p>
        <div class="wz-fields">${this._wzRole("netz", 1)}${w.hat.pv ? this._wzRole("pv_erzeugung", 0) : ""}${this._wzRole("haus_verbrauch", 0)}</div>
        <div class="wz-fields">${haken("netz_negativ", "Mein Zähler meldet Einspeisung negativ (Bezug positiv)", Number(s.netz_negativ ?? 1))}${w.hat.pv ? haken("solar_seite", "Solar-Seite mit PV-Prognose anzeigen", Number(s.solar_seite ?? 1)) : ""}</div>
        <div class="wz-hinweis">Kein Zähler in Home Assistant? Ein Shelly oder Tasmota-Lesekopf lässt sich auch direkt einbinden: 🧩 Geräte › „Direkt verbunden“.</div>
        ${w.hat.pv ? `<p class="dim small">Die PV-Prognose rechnet die Hauszentrale selbst – Dachflächen trägst du später unter ⚙ Einstellungen › Solar & Prognose ein.</p>` : ""}`;
    } else if (st.id === "tarif6") {
      const dyn = s.tarif_art === "dynamisch";
      const anb = (kat.tarife || []).find((a) => a.id === s.tarif_anbieter);
      html = `<h2>Stromtarif</h2>
        <div class="wz-pick"><button class="${!dyn ? "sel" : ""}" data-wztarif="fest"><span>📄</span><b>Fester Preis</b><small>Gleicher Preis zu jeder Stunde</small></button>
        <button class="${dyn ? "sel" : ""}" data-wztarif="dynamisch"><span>📈</span><b>Dynamisch</b><small>Preis je Stunde nach der Strombörse</small></button></div>
        ${!dyn
          ? `<div class="wz-fields">${feld("strompreis", "Strompreis (brutto)", s.strompreis ?? 0.3, "number", 'step="0.01" min="0"')}${feld("einspeiseverguetung", "Einspeisevergütung", s.einspeiseverguetung ?? 0.08, "number", 'step="0.001" min="0"')}</div><p class="dim small">in €/kWh, z. B. 0,30 und 0,08</p>`
          : `<div class="wz-fields wz-kat">
              <label class="wz-f"><span>Anbieter</span><select data-wzanb>${['<option value="">– bitte wählen –</option>', ...(kat.tarife || []).map((a) => `<option value="${esc(a.id)}" ${s.tarif_anbieter === a.id ? "selected" : ""}>${esc(a.land)} · ${esc(a.name)}</option>`)].join("")}</select></label>
              <label class="wz-f"><span>Gebotszone</span><select data-wzs="tarif_zone" data-sel="1">${(kat.zonen || [["DE-LU", "Deutschland"]]).map(([z, n]) => `<option value="${z}" ${(s.tarif_zone || "DE-LU") === z ? "selected" : ""}>${esc(n)}</option>`).join("")}</select></label>
              ${s.tarif_quelle === "sensor" ? "" : feld("tarif_aufschlag_ct", "Aufschlag je kWh (brutto, laut Vertrag: Netzentgelt, Abgaben, Marge)", s.tarif_aufschlag_ct ?? 19, "number", 'step="0.1" min="0"')}
              ${s.tarif_quelle === "sensor" ? "" : feld("tarif_mwst_pct", "Mehrwertsteuer auf den Börsenpreis", s.tarif_mwst_pct ?? 19, "number", 'step="1" min="0"')}
              ${s.tarif_quelle === "tibber" ? feld("tibber_token", "Tibber-Zugangsschlüssel (developer.tibber.com, optional)", s.tibber_token || "", "text") : ""}
              ${feld("einspeiseverguetung", "Einspeisevergütung (€/kWh)", s.einspeiseverguetung ?? 0.08, "number", 'step="0.001" min="0"')}
              ${s.tarif_quelle === "sensor" ? this._wzRole("strompreis_dyn", 1) : ""}
            </div>
            ${anb && anb.hinweis ? `<div class="wz-hinweis">${esc(anb.hinweis)}</div>` : ""}
            <p class="dim small">Die Börsenpreise holt die Hauszentrale selbst (energy-charts.info bzw. aWATTar) – keine weitere Integration nötig. Endpreis = Börsenpreis × MwSt + Aufschlag. Netzentgelt nach Uhrzeit (§ 14a Modul 3) stellst du später im Fahrplan ein.</p>`}`;
    } else if (st.id === "speicher6") {
      html = this._wzSpeicherHtml(kat);
    } else if (st.id === "wp6") {
      const wp = (kat.waermepumpen || []).find((x) => x.id === w.wpHersteller);
      html = `<h2>Wärmepumpe</h2>
        <div class="wz-fields wz-kat"><label class="wz-f"><span>Hersteller</span><select data-wzwp>${['<option value="">– bitte wählen –</option>', ...(kat.waermepumpen || []).map((x) => `<option value="${esc(x.id)}" ${w.wpHersteller === x.id ? "selected" : ""}>${esc(x.hersteller)}</option>`)].join("")}</select></label></div>
        ${(() => {
          const mbId = { lambda: "lambda", idm: "idm", stiebel_eltron: "stiebel_sg", nibe: "nibe_sg" }[w.wpHersteller];
          const mk = mbId && (kat.wp_modbus || []).find((x) => x.id === mbId);
          if (!mk) return "";
          const da = (w.geraete || []).find((g) => g.art === "wp");
          if (da) return `<ul class="wz-ok"><li>✓ ${esc(da.name)} – direkt über Modbus verbunden</li></ul>`;
          w.dev = w.dev || {};
          w.dev.wp = { ...(w.dev.wp || {}), katalog: mk.id };
          return `<div class="wz-hinweis"><b>Direkt anbindbar:</b> ${esc(mk.name)} – ohne Relais, über das Netzwerk.</div>${this._wzDevForm("wp", mk, w.dev.wp)}`;
        })()}
        ${wp ? `<div class="wz-hinweis"><b>Werte:</b> ${esc(wp.werte)}<br><b>Steuerung:</b> SG-Ready – zwei potentialfreie Kontakte (z. B. ein Shelly Plus 2PM). ${esc(wp.hinweis || "")}</div>` : `<div class="wz-hinweis">Gesteuert wird über <b>SG-Ready</b> – das haben fast alle Wärmepumpen. Dazu zwei Relais (z. B. Shelly Plus 2PM) an die SG-Ready-Klemmen. Wer keine Kontakte hat: Die Räume können dem Plan folgen (Thermostate etwas wärmer bei günstigem Strom).</div>`}
        <div class="wz-fields">${this._wzRole("wp_leistung", 0)}${this._wzRole("aussentemp", 0)}${this._wzRole("wp_sg1", 0)}${this._wzRole("wp_sg2", 0)}</div>
        <div class="wz-fields">${haken("wp_ist_heizung", "Die Wärmepumpe ist meine Hauptheizung", s.kessel === "wp" || s.wp_ist_heizung)}${haken("ep_wp", "Nach Strompreis und Sonne laufen lassen", Number(s.ep_wp ?? 1))}${haken("ep_wp_sperren", "In teuren Stunden sperren (SG-Ready)", Number(s.ep_wp_sperren))}</div>`;
    } else if (st.id === "auto6") {
      const a = (w.lasten || []).find((l) => l.art === "auto") || { art: "auto", name: "E-Auto", akku_kwh: 60, ziel_soc: 80, bis: "07:00", ab: "17:00", kw: 11, schalter: "", soc_entitaet: "", tage: [0, 1, 2, 3, 4, 5, 6], aus_hausakku: false };
      w.auto = a;
      const opts = (doms) => Object.keys(this._hass.states).filter((id) => doms.includes(id.split(".")[0])).sort().map((id) => `<option value="${id}">${esc(this._hass.states[id].attributes.friendly_name || "")}</option>`).join("");
      w.dev = w.dev || {};
      const wbE = (w.dev.wb = w.dev.wb || { katalog: "" });
      const wbK = (kat.wallboxen || []).find((x) => x.id === wbE.katalog);
      const wbDa = (w.geraete || []).find((g) => g.art === "wallbox");
      const biE = (w.dev.bi = w.dev.bi || { katalog: "" });
      const biK = (kat.bidi || []).find((x) => x.id === biE.katalog);
      const biDa = (w.geraete || []).find((g) => g.art === "bidi");
      html = `<h2>E-Auto</h2><p class="dim">Die Hauszentrale lädt das Auto mit Sonnenstrom (Strom folgt dem Überschuss, 1/3 Phasen automatisch) oder bis zur Abfahrt in den günstigsten Stunden – und der Hausspeicher wird dabei nicht ins Auto entleert.</p>
        <h3>Wallbox</h3>
        ${wbDa ? `<ul class="wz-ok"><li>✓ ${esc(wbDa.name)} – direkt verbunden (Lademodus „PV“ – änderbar unter 🧩 Geräte)</li></ul>` : `<div class="wz-fields wz-kat"><label class="wz-f" style="grid-column:1/-1"><span>Wallbox direkt anbinden (optional)</span><select data-wzwbkat><option value="">– keine / über Home Assistant –</option>${(kat.wallboxen || []).map((x) => `<option value="${esc(x.id)}" ${wbE.katalog === x.id ? "selected" : ""}>${esc(x.hersteller)} · ${esc(x.name)}</option>`).join("")}</select></label></div>${wbK ? this._wzDevForm("wb", wbK, wbE) : ""}`}
        <h3>🔁 Bidirektional laden (optional)</h3>
        <p class="dim small">Kann dein Auto Strom zurückgeben (V2H)? Dann wird es zum zweiten Hausspeicher: abends und nachts deckt es das Haus, bleibt aber immer über der Fahrreserve und ist zur Abfahrt wieder voll. Einspeisen ins Netz (V2G) bleibt aus, bis du es unter 🧩 Geräte einschaltest.</p>
        ${biDa ? `<ul class="wz-ok"><li>✓ ${esc(biDa.name)} – Auto als Hausspeicher (Reserve ${biDa.min_soc ?? 40} %, Abfahrt ${esc(biDa.abfahrt || "–")}). Register/Themen und V2G unter 🧩 Geräte › ✏️.</li></ul>` : `<div class="wz-fields wz-kat"><label class="wz-f" style="grid-column:1/-1"><span>Bidirektionale Wallbox</span><select data-wzbikat><option value="">– keine –</option>${(kat.bidi || []).map((x) => `<option value="${esc(x.id)}" ${biE.katalog === x.id ? "selected" : ""}>${esc(x.hersteller)} · ${esc(x.name)}${x.treiber ? "" : " (nur Hinweis)"}</option>`).join("")}</select></label></div>${biK ? this._wzDevForm("bi", biK, biE) : ""}`}
        <h3>Abfahrt & Ziel</h3>
        <div class="wz-fields">
          <label class="wz-f"><span>Akku des Autos</span><span class="u"><input type="number" data-wza="akku_kwh" value="${a.akku_kwh}" min="5" step="1"> kWh</span></label>
          <label class="wz-f"><span>Laden bis</span><span class="u"><input type="number" data-wza="ziel_soc" value="${a.ziel_soc}" min="10" max="100" step="5"> %</span></label>
          <label class="wz-f"><span>Abfahrt (spätestens fertig)</span><span class="u"><input type="time" data-wza="bis" value="${esc(a.bis)}"></span></label>
          <label class="wz-f"><span>Ankunft (frühestens laden ab)</span><span class="u"><input type="time" data-wza="ab" value="${esc(a.ab || "")}"></span></label>
          <label class="wz-f"><span>Ladeleistung</span><span class="u"><input type="number" data-wza="kw" value="${a.kw}" min="1" max="22" step="0.1"> kW</span></label>
          <label class="wz-f"><span>Ladung an/aus (Schalter der Wallbox)</span><input type="text" list="wz-dl-ladesw" data-wza="schalter" value="${esc(a.schalter)}" placeholder="switch.… / script.…"><datalist id="wz-dl-ladesw">${opts(["switch", "input_boolean", "script", "button"])}</datalist></label>
          <label class="wz-f"><span>Ladestand des Autos (optional)</span><input type="text" list="wz-dl-autosoc" data-wza="soc_entitaet" value="${esc(a.soc_entitaet)}" placeholder="sensor.…"><datalist id="wz-dl-autosoc">${opts(["sensor"])}</datalist><small>ohne: es wird jedes Mal bis zum Ziel gerechnet</small></label>
        </div>
        <p class="dim small">Weitere Verbraucher mit Frist (Warmwasser, Heizstab, Waschmaschine …) und mehrere Autos stellst du im 📅 Fahrplan ein.</p>`;
    } else if (st.id === "heizung6") {
      html = `<h2>Heizung & Wetter</h2>
        <div class="wz-fields wz-kat"><label class="wz-f"><span>Heizung</span><select data-wzs="kessel" data-sel="1">${[["keiner", "keine / nur Wärmepumpe"], ["wp", "♨️ Wärmepumpe"], ["oel", "🛢️ Öl"], ["gas", "🔥 Gas"], ["pellets", "🪵 Pellets"], ["fernwaerme", "🏭 Fernwärme"]].map(([v, t]) => `<option value="${v}" ${(s.kessel || (w.hat.wp ? "wp" : "keiner")) === v ? "selected" : ""}>${t}</option>`).join("")}</select></label></div>
        <div class="wz-fields">${haken("kamin_aktiv", "Kamin / Holzofen", Number(s.kamin_aktiv))}${haken("raeume_aktiv", "Räume mit Thermostaten steuern", Number(s.raeume_aktiv))}</div>
        <div class="wz-fields">${this._wzRole("aussentemp", 0)}${this._wzRole("wetter", 0)}</div>`;
    } else if (st.id === "plan6") {
      html = `<h2>Energieplan</h2><p>Der Energieplan rechnet bis zu 48 Stunden voraus und entscheidet Stunde für Stunde – mit Begründung auf der Seite 📅 Fahrplan.</p>
        <div class="wz-fields">${haken("ep_aktiv", "⚡ Energieplan einschalten", Number(s.ep_aktiv ?? 1))}${w.hat.wp || s.raeume_aktiv ? haken("ep_raeume", "Räume folgen dem Plan (günstig/Sonne etwas wärmer)", Number(s.ep_raeume)) : ""}${w.hat.speicher ? haken("notstrom_aktiv", "⛈️ Bei Unwetterwarnung Notstrom-Reserve im Speicher halten", Number(s.notstrom_aktiv)) : ""}</div>
        ${w.hat.speicher ? `<div class="wz-fields">${feld("notstrom_soc", "Notstrom-Reserve (%)", s.notstrom_soc ?? 50, "number", 'min="10" max="100" step="5"')}</div><p class="dim small">Nur sinnvoll, wenn dein Speicher Notstrom/Ersatzstrom kann. Quelle: amtliche Warnungen des Deutschen Wetterdienstes für deinen Standort.</p>` : ""}
        <label class="chk"><input type="checkbox" data-wzs="beobachten" ${Number(s.beobachten ?? 1) ? "checked" : ""}> 👁️ <b>Erst nur beobachten</b> (empfohlen) – die ersten Tage rechnet alles, aber nichts wird geschaltet.</label>`;
    } else if (st.id === "fertig6") {
      const rows = [["Netz-Zähler", !!(w.map.netz && this._hass.states[w.map.netz])]];
      if (w.hat.speicher) rows.push(["Hausspeicher", !!(w.geraete.some((g) => g.art === "speicher") || (w.map.speicher_soc && this._hass.states[w.map.speicher_soc]))]);
      if (s.tarif_art === "dynamisch") rows.push(["Dynamischer Tarif", !!(s.tarif_quelle !== "sensor" ? s.tarif_anbieter || s.tarif_zone : w.map.strompreis_dyn)]);
      if (w.hat.wp) rows.push(["Wärmepumpe steuerbar (SG-Ready oder Räume)", !!(w.map.wp_sg1 || w.map.wp_sg2 || Number(s.ep_raeume))]);
      if (w.hat.auto) rows.push(["E-Auto: Ladeschalter", !!(w.auto && w.auto.schalter)]);
      if (w.hat.miner) rows.push(["Miner", !!(Object.keys(this._direkt || {}).length || w.map.miner_switch)]);
      const ok = rows[0][1];
      html = `<h2>${rows.every((r) => r[1]) ? "Alles bereit 🎉" : "Fast fertig"}</h2>
        <ul class="wz-check">${rows.map(([l, v]) => `<li class="${v ? "ok" : "bad"}">${v ? "✓" : "✗"} ${esc(l)}</li>`).join("")}</ul>
        ${ok ? `<p>Speichern übernimmt alles. Fehlendes kannst du jederzeit nachtragen.</p>` : `<p class="bad-line">Ohne Netz-Zähler kann der Energieplan nicht sinnvoll rechnen.</p>`}
        <label class="chk"><input type="checkbox" data-wzs="beobachten" ${Number(s.beobachten ?? 1) ? "checked" : ""}> 👁️ <b>Erst nur beobachten</b></label>
        <div class="wz-big"><button class="primary" data-wzsave="auto">Speichern &amp; starten</button><button class="ghost" data-wzsave="hand">Speichern (Miner im Handbetrieb)</button></div>
        <p class="ed-msg" data-k="wz-msg"></p>`;
    }
    this.$("wz-body").innerHTML = html;
    this.$("wz-back").hidden = w.i === 0;
    this.$("wz-next").hidden = st.id === "start6" || st.id === "fertig6";
    if (!this._wzEv) this._wzEvents();
  };

  /* ---------- Einrichtungs-Anleitung je Gerät ---------- */
  P._wzAnl = function (k) {
    if (!k) return "";
    const st = k.anleitung || [];
    return `<div class="wz-hinweis">${esc(k.hinweis || "")}${st.length ? `<div class="wz-anl"><b>📋 So richtest du es ein:</b><ol>${st.map((x) => `<li>${esc(x)}</li>`).join("")}</ol></div>` : ""}${k.nur_info ? `<div class="dim small">${esc(k.nur_info)}</div>` : ""}</div>`;
  };

  /* ---------- Wallbox / Wärmepumpe direkt (gleiches Muster wie der Speicher) ---------- */
  P._wzDevForm = function (key, k, e) {
    if (!k || !k.treiber) return this._wzAnl(k);
    const f = k.felder || ["host", "port", "unit"];
    const inp = (feld, label, typ = "text", def = "") => `<label class="wz-f"><span>${label}</span><input ${typ === "number" ? 'type="number"' : typ === "password" ? 'type="password" autocomplete="new-password"' : ""} data-wzdev="${key}:${feld}" value="${esc(String(e[feld] ?? def))}"></label>`;
    return `${this._wzAnl(k)}<div class="wz-fields wz-kat">
      ${f.includes("host") || !k.felder ? inp("host", "IP-Adresse") : ""}
      ${(!k.felder || f.includes("port")) && k.port ? inp("port", "Port", "number", k.port) : ""}
      ${(!k.felder || f.includes("unit")) && k.unit ? inp("unit", "Modbus-ID", "number", k.unit) : ""}
      ${f.includes("ladepunkt") ? inp("ladepunkt", "Ladepunkt", "number", 1) : ""}
      ${f.includes("benutzer") ? inp("benutzer", "Zugang (E-Mail / Telefon)") + inp("passwort", "Passwort", "password") : ""}
      ${f.includes("sn") ? inp("sn", "Seriennummer") : ""}
      ${key === "wb" ? inp("max_a", "Höchststrom (A)", "number", 16) : ""}
      ${key === "bi" ? inp("min_soc", "Fahrreserve – nie unter (%)", "number", 40) + inp("max_entlade_w", "Max. Entladen (W)", "number", 7000) + `<label class="wz-f"><span>Wo lädst du meistens?</span><select data-wzdev="bi:extern_laden"><option value="">zu Hause</option><option value="1" ${e.extern_laden ? "selected" : ""}>auswärts / auf Arbeit (kostenlos)</option></select></label>` + inp("haus_laden_w", "Hausspeicher aus dem Auto füllen mit (W, 0 = nein)", "number", 0) : ""}
    </div><div class="wz-big"><button class="ghost" data-wzdevtest="${key}">🔌 Verbindung testen</button><button class="primary" data-wzdevadd="${key}">Übernehmen</button></div><div class="wz-werte" data-wzdevmsg="${key}"></div>`;
  };

  P._wzDevCfg = function (key) {
    const w = this._wz;
    const e = (w.dev = w.dev || {})[key] || {};
    this.$("wz-body").querySelectorAll(`[data-wzdev^="${key}:"]`).forEach((i) => (e[i.dataset.wzdev.split(":")[1]] = i.type === "number" ? Number(i.value) : i.value.trim()));
    w.dev[key] = e;
    const kat = this._wzKat || {};
    const k = (key === "wb" ? kat.wallboxen : key === "bi" ? kat.bidi : kat.wp_modbus || []).find((x) => x.id === e.katalog) || {};
    const name = key === "bi" ? `Auto ${k.hersteller === "Eigene Register" ? "(Modbus)" : k.hersteller || ""}`.trim() : `${k.hersteller || ""} ${k.name || ""}`.split(/[/–(]/)[0].trim().slice(0, 40);
    const basis = { art: key === "wb" ? "wallbox" : key === "bi" ? "bidi" : "wp", treiber: k.treiber, katalog: k.id, name, host: e.host || "", port: e.port || k.port || 502, unit: e.unit || k.unit || 1, sn: e.sn || "", benutzer: e.benutzer || "", passwort: e.passwort || "", steuern: true };
    if (key === "wb") Object.assign(basis, { ladepunkt: e.ladepunkt || 1, max_a: e.max_a || 16, min_a: 6, phasen_max: 3, wb_modus: "pv", vorrang_ab_soc: 101 });
    if (key === "bi") {
      const a = w.auto || {};
      const kw = Number(a.kw) || 7;
      Object.assign(basis, { bidi_modus: "v2h", kap_kwh: Number(a.akku_kwh) || 60, ziel_soc: Number(a.ziel_soc) || 80, abfahrt: a.bis || "", abfahrt_tage: "12345",
        max_lade_w: Math.round(kw * 1000), max_entlade_w: Number(e.max_entlade_w) || Math.round(kw * 1000), min_soc: Number(e.min_soc) || 40, min_lade_w: 1400, min_entlade_w: 300,
        haus_vorrang: true, v2g: false, register: bidiRegister(k.treiber, null), steuern: false,
        extern_laden: !!e.extern_laden, haus_laden: Number(e.haus_laden_w) > 0, haus_laden_w: Number(e.haus_laden_w) || 3500, haus_laden_bis: 95 });
    }
    return basis;
  };

  /* ---------- Speicher-Schritt ---------- */
  P._wzSpeicherHtml = function (kat) {
    const w = this._wz;
    const e = (w.sp = w.sp || { katalog: "", host: "", port: "", unit: "", sn: "", kap_kwh: Number((this._settings || {}).speicher_kwh) || 10, max_lade_w: 2500, max_entlade_w: 2500 });
    const k = (kat.speicher || []).find((x) => x.id === e.katalog);
    const direkt = (kat.speicher || []).filter((x) => x.treiber);
    const ha = (kat.speicher || []).filter((x) => !x.treiber);
    const vorhanden = (w.geraete || []).filter((g) => g.art === "speicher");
    let form = "";
    if (k && k.treiber) {
      const felder = k.felder || ["host", "port", "unit"];
      form = `${this._wzAnl(k)}<div class="wz-fields wz-kat">
        ${felder.includes("benutzer") ? `<label class="wz-f"><span>S-Miles-Zugang (E-Mail)</span><input data-wzsp="benutzer" value="${esc(e.benutzer || "")}" autocomplete="username"></label><label class="wz-f"><span>Passwort</span><input type="password" data-wzsp="passwort" value="${esc(e.passwort || "")}" autocomplete="new-password"></label>` : ""}
        ${felder.includes("host") ? `<label class="wz-f"><span>IP-Adresse</span><input data-wzsp="host" value="${esc(e.host)}" placeholder="192.168.1.…"></label>` : ""}
        ${felder.includes("port") ? `<label class="wz-f"><span>Port</span><input type="number" data-wzsp="port" value="${esc(String(e.port || k.port || 502))}"></label>` : ""}
        ${felder.includes("unit") ? `<label class="wz-f"><span>Modbus-ID (Unit)</span><input type="number" data-wzsp="unit" value="${esc(String(e.unit || k.unit || 1))}"></label>` : ""}
        ${felder.includes("sn") ? `<label class="wz-f"><span>${k.treiber === "hoymiles_msa2" ? "Geräte-ID (MSA-…)" : k.treiber === "hoymiles_cloud" ? "Anlagen-Nr. (leer = automatisch)" : "Seriennummer"}</span><input data-wzsp="sn" value="${esc(e.sn || "")}"></label>` : ""}
        <label class="wz-f"><span>Kapazität</span><span class="u"><input type="number" data-wzsp="kap_kwh" value="${esc(String(e.kap_kwh))}" step="0.1"> kWh</span></label>
        <label class="wz-f"><span>Höchste Lade-/Entladeleistung</span><span class="u"><input type="number" data-wzsp="max_lade_w" value="${esc(String(e.max_lade_w))}" step="100"> / <input type="number" data-wzsp="max_entlade_w" value="${esc(String(e.max_entlade_w))}" step="100"> W</span></label>
        ${k.treiber === "eigen" ? `<p class="dim small" style="grid-column:1/-1">Register trägst du nach dem Speichern unter 🧩 Geräte › Direkt verbunden ein.</p>` : ""}
      </div>
      <div class="wz-big"><button class="ghost" data-wzsptest>🔌 Verbindung testen</button><button class="primary" data-wzspadd>Übernehmen</button></div><div class="wz-werte" data-k="wz-spmsg"></div>`;
    } else if (k) {
      form = `${this._wzAnl(k)}<div class="wz-fields">${this._wzRole("speicher_soc", 1)}${this._wzRole("speicher_leistung", 1)}</div>
        <div class="wz-fields wz-kat"><label class="wz-f"><span>So wird der Speicher gesteuert</span><select data-wzs="ep_akku_art" data-sel="1">${[["keine", "gar nicht – nur planen"], ["select", "Betriebsart-Auswahl"], ["reserve", "Reserve / Mindest-Ladestand"], ["schalter", "Schalter Netzladen / Entladesperre"], ["skripte", "eigene Skripte"]].map(([v, t]) => `<option value="${v}" ${(w.set.ep_akku_art || "keine") === v ? "selected" : ""}>${t}</option>`).join("")}</select></label>
        ${feld("speicher_kwh", "Kapazität (kWh)", w.set.speicher_kwh ?? 10, "number", 'step="0.1"')}</div>
        <p class="dim small">Die passenden Entitäten ordnest du danach unter ⚙ Sensoren zu.</p>`;
    }
    return `<h2>Hausspeicher</h2>
      ${vorhanden.length ? `<ul class="wz-ok">${vorhanden.map((g) => `<li>✓ ${esc(g.name)} – direkt verbunden</li>`).join("")}</ul><p class="dim small">Noch einen Speicher? Einfach unten wählen und übernehmen – mehrere Speicher teilt die Hauszentrale klug auf.</p>` : ""}
      <div class="wz-fields wz-kat"><label class="wz-f" style="grid-column:1/-1"><span>Hersteller und Modell</span><select data-wzspkat>
        <option value="">– bitte wählen –</option>
        <optgroup label="Direkt verbunden (ohne weitere Integration)">${direkt.map((x) => `<option value="${esc(x.id)}" ${e.katalog === x.id ? "selected" : ""}>${esc(x.hersteller)} · ${esc(x.name)}</option>`).join("")}</optgroup>
        <optgroup label="Über Home Assistant">${ha.map((x) => `<option value="${esc(x.id)}" ${e.katalog === x.id ? "selected" : ""}>${esc(x.hersteller)} · ${esc(x.name)}</option>`).join("")}</optgroup>
      </select></label></div>${form}`;
  };

  P._wzSpLesen = function () {
    const e = this._wz.sp;
    this.$("wz-body").querySelectorAll("[data-wzsp]").forEach((i) => (e[i.dataset.wzsp] = i.type === "number" ? Number(i.value) : i.value.trim()));
    return e;
  };

  P._wzSpCfg = function () {
    const e = this._wzSpLesen();
    const k = ((this._wzKat || {}).speicher || []).find((x) => x.id === e.katalog) || {};
    return { art: "speicher", treiber: k.treiber, katalog: k.id, name: `${k.hersteller} ${k.name}`.split("/")[0].trim().slice(0, 40), host: e.host, port: e.port || k.port || 502, unit: e.unit || k.unit || 1, sn: e.sn || "", benutzer: e.benutzer || "", passwort: e.passwort || "", modell_variante: k.variante || "", kap_kwh: e.kap_kwh, max_lade_w: e.max_lade_w, max_entlade_w: e.max_entlade_w, steuern: true };
  };

  P._wzEvents = function () {
    this._wzEv = true;
    const body = this.$("wz-body");
    body.addEventListener("click", async (ev) => {
      const t = ev.target.closest("button");
      if (!t) return;
      const w = this._wz;
      if (t.dataset.wzhat) {
        w.hat[t.dataset.wzhat] = !w.hat[t.dataset.wzhat];
        if (t.dataset.wzhat === "wp" && w.hat.wp) w.set.ep_wp = 1;
        return this._wzRender();
      }
      if (t.dataset.wztarif) {
        this._wzCollect();
        w.set.tarif_art = t.dataset.wztarif;
        return this._wzRender();
      }
      if (t.dataset.wzdevtest || t.dataset.wzdevadd) {
        const key = t.dataset.wzdevtest || t.dataset.wzdevadd;
        const cfg = this._wzDevCfg(key);
        const box = this.$("wz-body").querySelector(`[data-wzdevmsg="${key}"]`);
        if (!cfg.treiber) return;
        if (t.dataset.wzdevtest) {
          t.disabled = true;
          box.textContent = "Verbinde …";
          try {
            const r = await this._hass.callWS({ type: "s21_heizung/geraete", aktion: "testen", geraet: cfg });
            const v = r.werte || {};
            box.innerHTML = r.ok ? `✓ Verbunden${v.w != null ? ` · Leistung <b>${Math.round(v.w)} W</b>` : ""}${key === "wb" || key === "bi" ? ` · Auto ${v.auto ? "steckt" : "nicht verbunden"}` : ""}${key === "bi" && v.soc != null ? ` · Ladestand <b>${Math.round(v.soc)} %</b>` : ""}${v.sg != null ? ` · SG-Stufe ${v.sg}` : ""}` : `<span class="bad-line">✗ ${esc(r.fehler)}</span>`;
          } catch (e) {
            box.innerHTML = `<span class="bad-line">✗ ${esc(e.message || String(e))}</span>`;
          }
          t.disabled = false;
          return;
        }
        cfg.id = (cfg.name || cfg.treiber).toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^a-z0-9]+/g, "_").replace(/^_|_$/g, "").slice(0, 30) || key;
        w.geraete = [...(w.geraete || []).filter((g) => g.id !== cfg.id), cfg];
        w.dev[key] = null;
        return this._wzRender();
      }
      if (t.hasAttribute("data-wzsptest") || t.hasAttribute("data-wzspadd")) {
        const cfg = this._wzSpCfg();
        const box = this.$("wz-spmsg");
        if (t.hasAttribute("data-wzsptest")) {
          t.disabled = true;
          box.textContent = "Verbinde …";
          try {
            const r = await this._hass.callWS({ type: "s21_heizung/geraete", aktion: "testen", geraet: cfg });
            if (!r.ok) box.innerHTML = `<span class="bad-line">✗ ${esc(r.fehler)}</span>`;
            else {
              if (r.werte.sn && !w.sp.sn) {
                w.sp.sn = r.werte.sn;
                const f = this.$("wz-body").querySelector('[data-wzsp="sn"]');
                if (f && !f.value) f.value = r.werte.sn;
              }
              box.innerHTML = `✓ Verbunden: Ladestand <b>${r.werte.soc != null ? Math.round(r.werte.soc) + " %" : "–"}</b> · Leistung <b>${r.werte.akku_w != null ? Math.round(r.werte.akku_w) + " W" : "–"}</b> (+ = lädt)${r.kann_laden === false ? " · Laden aus dem Netz geht bei diesem Gerät nicht" : ""}${r.werte.schreibrecht === true ? " · Betriebsart änderbar ✓" : ""}${r.werte.hinweis ? `<br><span class="bad-line">${esc(r.werte.hinweis)}</span>` : ""}`;
            }
          } catch (e) {
            box.innerHTML = `<span class="bad-line">✗ ${esc(e.message || String(e))}</span>`;
          }
          t.disabled = false;
          return;
        }
        if (!cfg.treiber) return;
        const id = (cfg.name || cfg.treiber).toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^a-z0-9]+/g, "_").replace(/^_|_$/g, "").slice(0, 30) || "speicher";
        cfg.id = id;
        w.geraete = [...(w.geraete || []).filter((g) => g.id !== id), cfg];
        const slot = ["speicher", "speicher2", "speicher3"].find((p) => !w.map[`${p}_soc`] || w.map[`${p}_soc`] === `sensor.hauszentrale_${id}_soc`) || "speicher";
        const nr = slot === "speicher" ? "" : slot.slice(-1);
        w.map[`${slot}_soc`] = `sensor.hauszentrale_${id}_soc`;
        w.map[`${slot}_leistung`] = `sensor.hauszentrale_${id}_leistung`;
        w.set[nr ? `speicher${nr}_kwh` : "speicher_kwh"] = cfg.kap_kwh;
        w.set[nr ? `speicher${nr}_vorzeichen` : "speicher_vorzeichen"] = 0;
        w.set.hat_speicher = 1;
        w.set.ep_akku_art = "direkt";
        w.sp = null;
        return this._wzRender();
      }
    });
    body.addEventListener("change", (ev) => {
      const t = ev.target;
      const w = this._wz;
      if (t.matches("[data-wzspkat]")) {
        this._wzCollect();
        w.sp = { ...(w.sp || {}), katalog: t.value, port: "", unit: "" };
        return this._wzRender();
      }
      if (t.matches("[data-wzanb]")) {
        this._wzCollect();
        const a = ((this._wzKat || {}).tarife || []).find((x) => x.id === t.value);
        w.set.tarif_anbieter = t.value;
        if (a) {
          w.set.tarif_quelle = a.quelle;
          if (a.zone) w.set.tarif_zone = a.zone;
          if (a.mwst) w.set.tarif_mwst_pct = a.mwst;
        }
        return this._wzRender();
      }
      if (t.matches("[data-wzbikat]")) {
        this._wzCollect();
        w.dev = w.dev || {};
        w.dev.bi = { katalog: t.value };
        return this._wzRender();
      }
      if (t.matches("[data-wzwbkat]")) {
        this._wzCollect();
        w.dev = w.dev || {};
        w.dev.wb = { katalog: t.value };
        return this._wzRender();
      }
      if (t.matches("[data-wzwp]")) {
        this._wzCollect();
        w.wpHersteller = t.value;
        return this._wzRender();
      }
      if (t.dataset.wza && w.auto) {
        w.auto[t.dataset.wza] = t.type === "number" ? Number(t.value) : t.value.trim();
        w.lasten = [...(w.lasten || []).filter((l) => l.art !== "auto"), w.auto];
      }
    });
  };

  /* zusätzliche Einstellungen beim Speichern */
  P._wzExtra = function () {
    const w = this._wz || {};
    if (!w.hat) return {};
    const s = w.set;
    const out = {
      hat_miner: w.hat.miner ? 1 : 0,
      hat_speicher: w.hat.speicher ? 1 : Number(s.hat_speicher || 0),
      solar_seite: w.hat.pv ? Number(s.solar_seite ?? 1) : 0,
      tarif_art: s.tarif_art || "fest",
      ep_aktiv: Number(s.ep_aktiv ?? 1),
      geraete: w.geraete || [],
    };
    ["tarif_quelle", "tarif_anbieter", "tarif_zone", "tibber_token"].forEach((k) => s[k] !== undefined && (out[k] = String(s[k])));
    ["tarif_aufschlag_ct", "tarif_mwst_pct", "einspeiseverguetung", "strompreis", "speicher_kwh", "speicher_vorzeichen", "ep_wp", "ep_wp_sperren", "ep_raeume", "raeume_aktiv", "kamin_aktiv", "netz_negativ", "speicher2_kwh", "speicher3_kwh", "speicher2_vorzeichen", "speicher3_vorzeichen", "notstrom_aktiv", "notstrom_soc"].forEach((k) => s[k] !== undefined && s[k] !== "" && (out[k] = Number(s[k])));
    if (s.ep_akku_art) out.ep_akku_art = s.ep_akku_art;
    if (w.hat.wp && (s.wp_ist_heizung || (!w.hat.heizung && !w.hat.miner))) out.kessel = "wp";
    else if (s.kessel) out.kessel = s.kessel;
    if (w.hat.wp) out.wp_sg_aktiv = 0;
    if (w.hat.auto && w.auto) out.ep_lasten = [...(w.lasten || []).filter((l) => l.art !== "auto"), w.auto];
    if (s.tarif_art === "dynamisch" && s.tarif_quelle === "sensor") out.tarif_quelle = "sensor";
    return out;
  };
}
