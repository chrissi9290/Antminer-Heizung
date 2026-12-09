import { MONTEUR_HTML } from "./s21-heizung-berichte.js?v=7.2.0";
/* Heizungs-Optimierer – auch ohne Miner: Vorlauf, Abgleich, Takt & JAZ, Wärmespeicher, Anwesenheit, Fenster, Experiment, Steckbrief, Raumbericht */

export const HO_NAV = `<button data-view="heizopt">🔧 Heizung optimieren</button>`;

export const HO_HTML = `
  <!-- ===================== HEIZUNG OPTIMIEREN ===================== -->
  <div class="view" data-view="heizopt">
    <div data-k="ho-hinweise"></div>
    <div class="ho-grid">
      <section class="card"><div class="card-head"><h3>📉 Vorlauf so niedrig wie möglich</h3></div><div data-k="ho-vorlauf"><p class="dim small">lädt …</p></div></section>
      <section class="card"><div class="card-head"><h3>⚖️ Hydraulischer Abgleich</h3></div><div data-k="ho-abgleich"><p class="dim small">lädt …</p></div></section>
      <section class="card" data-k="ho-wp-card"><div class="card-head"><h3>♨️ Wärmepumpe: Takten & Effizienz</h3></div><div data-k="ho-wp"><p class="dim small">lädt …</p></div></section>
      <section class="card"><div class="card-head"><h3>🏠 Haus als Wärmespeicher</h3></div><div data-k="ho-speicher"><p class="dim small">lädt …</p></div></section>
      <section class="card"><div class="card-head"><h3>👥 Heizen nach Anwesenheit</h3></div><div data-k="ho-praesenz"><p class="dim small">lädt …</p></div></section>
      <section class="card"><div class="card-head"><h3>🪟 Fenster offen – ohne Kontakt</h3></div><div data-k="ho-fenster"><p class="dim small">lädt …</p></div></section>
      <section class="card"><div class="card-head"><h3>🌙 Lohnt die Nachtabsenkung?</h3></div><div data-k="ho-exp"><p class="dim small">lädt …</p></div></section>
      <section class="card"><div class="card-head"><h3>📊 Komfort & Kosten je Raum</h3><div class="r-kopf" data-k="ho-monate"></div></div><div data-k="ho-bericht"><p class="dim small">lädt …</p></div></section>
    </div>
    <section class="card"><div class="card-head"><h3>🧾 Gebäude-Steckbrief</h3></div><div data-k="ho-steckbrief"><p class="dim small">lädt …</p></div></section>
${MONTEUR_HTML}
    <h2 class="ho-h2">🧠 Lernt mit & spart</h2>
    <div class="ho-grid">
      <section class="card"><div class="card-head"><h3>🌡️ Raum-Wärmemodell & Sonne</h3></div><div data-k="sp-modell"><p class="dim small">lädt …</p></div></section>
      <section class="card"><div class="card-head"><h3>🌦️ Wetter-Vorsteuerung</h3></div><div data-k="sp-vs"><p class="dim small">lädt …</p></div></section>
      <section class="card"><div class="card-head"><h3>🔁 Zeitpläne aus der Nutzung</h3></div><div data-k="sp-plan"><p class="dim small">lädt …</p></div></section>
      <section class="card"><div class="card-head"><h3>🚿 Warmwasser nach Gewohnheit</h3></div><div data-k="sp-ww"><p class="dim small">lädt …</p></div></section>
      <section class="card"><div class="card-head"><h3>🧺 Geräte zur besten Zeit</h3></div><div data-k="sp-geraete"><p class="dim small">lädt …</p></div></section>
      <section class="card"><div class="card-head"><h3>📅 Energiekosten-Prognose</h3></div><div data-k="sp-kosten"><p class="dim small">lädt …</p></div></section>
    </div>
  </div>
`;

export const HO_CSS = `
.ho-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(420px, 1fr)); gap: 16px; margin-bottom: 16px; }
@media (max-width: 520px) { .ho-grid { grid-template-columns: 1fr; } }
.ho-grid .card { margin: 0; display: flex; flex-direction: column; gap: 8px; }
.ho-emp { border-radius: 12px; padding: 10px 12px; font-size: 14px; background: rgba(127,127,127,.08); }
.ho-emp.runter { background: rgba(46,157,87,.12); } .ho-emp.hoch { background: rgba(224,161,0,.14); }
.ho-emp b { font-size: 16px; display: block; margin-bottom: 2px; }
.ho-tab { width: 100%; border-collapse: collapse; font-size: 13px; }
.ho-tab th, .ho-tab td { padding: 4px 6px; border-bottom: 1px solid rgba(127,127,127,.12); text-align: left; }
.ho-tab td.z { text-align: right; font-variant-numeric: tabular-nums; }
.ho-bar { display: inline-block; height: 8px; border-radius: 4px; background: #1f88e5; vertical-align: middle; margin-right: 6px; }
.ho-u-wenig { color: #c2554d; font-weight: 600; } .ho-u-viel { color: #b37f00; font-weight: 600; }
.ho-f { display: flex; flex-direction: column; gap: 6px; font-size: 14px; }
.ho-f .zeile { display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; }
.ho-f input[type=number] { width: 80px; }
.ho-f select { max-width: 240px; }
.ho-li { display: flex; flex-direction: column; gap: 6px; }
.ho-li > div { border-left: 4px solid #9aa0a6; padding: 4px 10px; font-size: 13px; }
.ho-li > div.warn { border-color: #c2554d; } .ho-li > div.ursache { border-color: #e0a100; } .ho-li > div.ok { border-color: #2e9d57; }
.ho-li b { display: block; }
.ho-kv { display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 8px; }
.ho-kv > div { background: rgba(127,127,127,.08); border-radius: 10px; padding: 6px 10px; display: flex; flex-direction: column; }
.ho-kv small { color: var(--secondary-text-color); font-size: 11.5px; } .ho-kv b { font-size: 17px; }
.ho-sb { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 16px; }
@media (max-width: 900px) { .ho-sb { grid-template-columns: 1fr; } }
.ho-sb svg { width: 100%; height: auto; }
.ho-sb svg text { font-size: 10px; fill: var(--secondary-text-color, #777); }
.ho-pers { display: flex; flex-wrap: wrap; gap: 4px 10px; font-size: 12.5px; }
.ho-hinw { background: rgba(31,136,229,.08); border-radius: 12px; padding: 8px 12px; font-size: 13px; margin-bottom: 12px; }
.ho-h2 { font-size: 15px; margin: 22px 0 10px; color: var(--secondary-text-color); text-transform: uppercase; letter-spacing: .04em; }
.sp-g { border: 1px solid rgba(127,127,127,.2); border-radius: 12px; padding: 8px 12px; display: flex; flex-direction: column; gap: 4px; }
.sp-g .kopf { display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap; }
.sp-g .gross { font-size: 18px; font-weight: 700; }
.sp-g .spart { color: #2e9d57; font-weight: 600; }
.sp-ed { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 6px 10px; font-size: 13px; }
.sp-ed label { display: flex; flex-direction: column; gap: 2px; }
.sp-ed input[type=number] { width: 90px; }
.sp-fl { display: flex; flex-direction: column; gap: 6px; margin: 8px 0; }
.sp-fz { display: grid; grid-template-columns: 110px minmax(160px, 1fr) auto; gap: 4px 10px; align-items: center; border-bottom: 1px solid rgba(127,127,127,.12); padding-bottom: 6px; }
.sp-fz select { min-width: 0; max-width: 100%; }
.sp-fz > span, .sp-fz > label { grid-column: 2 / 4; }
.sp-fz > button { grid-column: 3; grid-row: 1; }
.sp-fz .rot, .rot { color: #c2554d; }
.ohne-miner-karte { display: none; }
:host(.ohne-miner) .nur-miner { display: none !important; }
:host(.ohne-miner) .ohne-miner-karte { display: block; }
`;

export function installHeizopt(cls, h) {
  const { fmt, escapeHtml } = h;
  const esc = escapeHtml;
  const P = cls.prototype;
  const de1 = (v, n = 1) => (v == null ? "–" : fmt(v, n));

  P._hoLaden = async function (aktion, extra = {}) {
    try {
      const r = await this._hass.callWS({ type: "s21_heizung/heizopt", aktion: aktion || "daten", ...extra });
      if (r.bericht && !r.cfg) {
        this._hoBericht = r.bericht;
      } else {
        this._ho = r;
        this._hoBericht = null;
      }
      this._hoFehler = "";
    } catch (e) {
      this._hoFehler = (e && (e.code === "not_ready" ? "not_ready" : e.message)) || String(e);
      const box = this.$("ho-hinweise");
      if (box)
        box.innerHTML = this._hoFehler === "not_ready"
          ? `<div class="ho-hinw">⏳ Die Hauszentrale startet noch – die Seite lädt in ein paar Sekunden von selbst.</div>`
          : `<div class="ho-hinw" style="background:rgba(229,83,75,.12)">⚠️ Konnte nicht geladen werden: ${esc(this._hoFehler)} – neuer Versuch in 10 s. <button class="ghost small" data-honeu>Jetzt neu laden</button></div>`;
      clearTimeout(this._hoRetry);
      this._hoRetry = setTimeout(() => {
        if (this._view === "heizopt") this._hoLaden(aktion, extra);
      }, this._hoFehler === "not_ready" ? 4000 : 10000);
    }
    try {
      const r2 = await this._hass.callWS({ type: "s21_heizung/heizopt", aktion: "sparen" });
      this._sp = r2.sparen;
      if (r2.info) this._spInfo = r2.info;
    } catch (e) {
      /* älteres Backend */
    }
    if (!this._hoPersonen) {
      try {
        const r = await this._hass.callWS({ type: "s21_heizung/haus" });
        this._hoPersonen = (r.haus && r.haus.personen) || [];
      } catch (e) {
        this._hoPersonen = [];
      }
    }
    this._hoRender();
    this._spRender();
  };

  const speichern = async (self, teil) => {
    const alt = (self._ho && self._ho.cfg) || {};
    if (await self._putSettings({ heizopt: { ...alt, ...teil } })) {
      self._hoLaden();
      return true;
    }
    return false;
  };

  P._hoRender = function () {
    const o = this._ho;
    if (!o || !this.$("ho-vorlauf")) return;
    const box = this.shadowRoot.querySelector('.view[data-view="heizopt"]');
    if (box && box.contains(this.shadowRoot.activeElement) && this.shadowRoot.activeElement.tagName !== "BUTTON") return;
    const c = o.cfg || {};
    const chk = (k, v, t) => `<label class="zeile"><span>${t}</span><input type="checkbox" data-ho="${k}" ${v ? "checked" : ""}></label>`;
    const num = (k, v, t, e, st = 0.5, min = "", max = "") => `<div class="zeile"><span>${t}</span><span><input type="number" step="${st}" min="${min}" max="${max}" data-ho="${k}" value="${v ?? ""}"> ${e}</span></div>`;
    const knopf = (k, t = "Speichern") => `<div class="ed-actions static"><button class="primary small" data-hospeichern="${k}">${t}</button><span class="ed-msg" data-homsg="${k}"></span></div>`;

    // Hinweise
    this.$("ho-hinweise").innerHTML = (o.hinweise || []).slice(0, 3).map((x) => `<div class="ho-hinw">${new Date(x.t * 1000).toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" })} · ${esc(x.text)}</div>`).join("");

    // 2 Vorlauf
    const v = o.vorlauf || {};
    const ents = Object.keys(this._hass.states).filter((id) => /^(number|input_number|climate|water_heater)\./.test(id)).sort();
    this.$("ho-vorlauf").innerHTML = (v.ok ? `<div class="ho-emp ${v.empfehlung < 0 ? "runter" : v.empfehlung > 0 ? "hoch" : ""}"><b>${v.empfehlung < 0 ? "⬇ Vorlauf 1 K runter" : v.empfehlung > 0 ? "⬆ Vorlauf 1 K hoch" : "✓ Vorlauf passt"}</b>${esc(v.text)}</div>
        <table class="ho-tab"><tr><th>Raum</th><th>Ventil offen (Ø)</th><th>Komfort erreicht</th></tr>${(v.raeume || []).map((r) => `<tr><td>${esc(r.name)}</td><td>${r.ventil != null ? `<span class="ho-bar" style="width:${Math.max(2, r.ventil * 0.8)}px"></span>${r.ventil} %` : "–"}</td><td class="z">${r.erreicht} %</td></tr>`).join("")}</table>`
      : `<p class="dim">${esc(v.grund || "Braucht Räume mit Thermostaten (Seite „Räume“).")}</p>`) + `
      <details ${c.vl_auto ? "open" : ""}><summary>🤖 Automatisch anpassen</summary><div class="ho-f">
        ${chk("vl_auto", c.vl_auto, "Heizkurve selbst nachführen (höchstens alle 2 Tage, um 14 Uhr)")}
        <div class="zeile"><span>Einstellwert der Heizkurve</span><select data-ho="vl_entity"><option value="">– wählen –</option>${ents.map((e) => `<option value="${esc(e)}" ${c.vl_entity === e ? "selected" : ""}>${esc((this._hass.states[e].attributes || {}).friendly_name || e)}</option>`).join("")}</select></div>
        ${num("vl_schritt", c.vl_schritt, "Schritt", "", 0.5, 0.5, 3)}
        ${num("vl_min", c.vl_min, "Nie tiefer als", "")}${num("vl_max", c.vl_max, "Nie höher als", "")}
        <p class="dim small">Z. B. Parallelverschiebung/Niveau, Fußpunkt oder Vorlauf-Soll deiner Heizung als Zahl-Entität. Ohne Eintrag gibt es nur die Empfehlung.</p>
        ${(v.verlauf || []).length ? `<div class="dim small">Zuletzt: ${(v.verlauf || []).slice(-3).map((x) => `${new Date(x.t * 1000).toLocaleDateString("de-DE")} ${x.alt} → ${x.neu}`).join(" · ")}</div>` : ""}
        ${knopf("vl")}</div></details>`;

    // 6 Abgleich
    const a = o.abgleich || {};
    this.$("ho-abgleich").innerHTML = (a.raeume || []).length ? `<p>${esc(a.text || "")}</p><table class="ho-tab"><tr><th>Raum</th><th>Aufheizen</th><th>Ventil</th><th>Komfort</th><th></th></tr>
      ${a.raeume.map((r) => `<tr><td>${esc(r.name)}</td><td class="z">${r.rate ? fmt(r.rate, 1) + " K/h" : "–"}</td><td class="z">${r.ventil != null ? r.ventil + " %" : "–"}</td><td class="z">${r.erreicht != null ? r.erreicht + " %" : "–"}</td><td class="${r.urteil === "zu wenig" ? "ho-u-wenig" : r.urteil === "zu viel" ? "ho-u-viel" : ""}">${r.urteil === "ok" ? "✓" : esc(r.urteil)}</td></tr>${r.rat ? `<tr><td colspan="5" class="dim small">→ ${esc(r.rat)}</td></tr>` : ""}`).join("")}</table>
      <p class="dim small">Aus den gelernten Aufheizraten (letzte Tage) und wie weit die Ventile offen sind. Nach dem Abgleich kann die Heizkurve meist runter.</p>` : `<p class="dim">Braucht Räume mit Thermostaten und ein paar Heiztage.</p>`;

    // 3+4 Wärmepumpe
    const wpCard = this.$("ho-wp-card");
    wpCard.hidden = !o.hat_wp;
    if (o.hat_wp) {
      const j = o.jaz || {};
      this.$("ho-wp").innerHTML = `<div class="ho-kv">
          <div><small>JAZ 30 Tage</small><b>${de1(j.jaz_30, 2)}</b></div>
          <div><small>JAZ 12 Monate</small><b>${de1(j.jaz_365, 2)}</b></div>
          <div><small>gegen Datenblatt</small><b>${j.abweichung_pct != null ? (j.abweichung_pct > 0 ? "+" : "") + j.abweichung_pct + " %" : "–"}</b></div>
          <div><small>Abtau-Anteil</small><b>${j.abtau_pct != null ? fmt(j.abtau_pct, 1) + " %" : "–"}</b></div>
          <div><small>Trend 14 Tage</small><b>${j.trend_pct != null ? (j.trend_pct > 0 ? "+" : "") + j.trend_pct + " %" : "–"}</b></div>
        </div>
        <div class="ho-li">${(j.bewertung || []).map((t) => `<div class="${t.startsWith("Effizienz unauff") ? "ok" : "ursache"}">${esc(t)}</div>`).join("")}</div>
        ${(j.punkte || []).length ? `<table class="ho-tab"><tr><th>Außen</th><th>COP gemessen</th><th>erwartet</th><th></th></tr>${j.punkte.map((p) => `<tr><td>${p.aussen} °C</td><td class="z">${fmt(p.gemessen, 2)}</td><td class="z">${fmt(p.erwartet, 2)}</td><td class="z">${p.pct > 0 ? "+" : ""}${p.pct} %</td></tr>`).join("")}</table>` : ""}
        <b>🔁 Takten</b>
        <div class="ho-li">${(o.takt || []).length ? o.takt.map((t) => `<div class="${t.art}"><b>${esc(t.titel)}</b>${esc(t.text)}</div>`).join("") : `<div>Noch keine Laufzeiten erfasst.</div>`}</div>`;
    }

    // 5 Speicher
    this.$("ho-speicher").innerHTML = `<div class="ho-f">
      <p class="dim small">Auch ohne Puffer: Die Räume werden tagsüber etwas wärmer geheizt, wenn Wärme gerade günstig ist – bei PV-Überschuss, sehr billigem Strom oder zur wärmsten Stunde (bester COP). Abends und nachts muss die Heizung dann weniger. Besonders gut mit Fußbodenheizung.</p>
      ${chk("speicher", c.speicher, "Wärme im Haus speichern")}
      ${num("speicher_plus", c.speicher_plus, "Um so viel wärmer", "K", 0.1, 0.2, 2)}
      ${num("speicher_pv_w", c.speicher_pv_w, "Ab PV-Überschuss", "W", 100, 0)}
      <div class="dim small">Gerade: ${o.speicher_jetzt ? "✅ speichern (" + esc(o.speicher_jetzt) + ")" : "kein günstiger Moment"}</div>
      ${knopf("speicher")}</div>`;

    // 7 Anwesenheit
    const pers = this._hoPersonen || [];
    const pr = c.praesenz || {};
    this.$("ho-praesenz").innerHTML = (o.raeume || []).length ? `<div class="ho-f"><p class="dim small">Wähle je Raum, wer ihn nutzt. Ist keiner davon zu Hause, bleibt der Raum auf der Spartemperatur – z. B. Kinderzimmer erst warm, wenn das Kind heimkommt.</p>
      ${pers.length ? `<table class="ho-tab"><tr><th>Raum</th><th>Nur heizen, wenn da ist …</th></tr>${o.raeume.map((r) => `<tr><td>${esc(r.name)}</td><td><div class="ho-pers">${pers.map((p) => `<label><input type="checkbox" data-hopr="${esc(r.id)}" value="${esc(p.id)}" ${(pr[r.id] || []).includes(p.id) ? "checked" : ""}> ${esc(p.name)}</label>`).join("")}</div></td></tr>`).join("")}</table>${knopf("praesenz")}`
        : `<p class="dim">Noch keine Personen – unter „🛋️ Zuhause“ › Räume & Personen anlegen.</p>`}</div>` : `<p class="dim">Braucht Räume mit Thermostaten (Seite „Räume“).</p>`;

    // 8 Fenster
    const ohneK = (o.raeume || []).filter((r) => !r.fenster_kontakt);
    const aktiv = Object.keys(o.fenster || {});
    this.$("ho-fenster").innerHTML = `<div class="ho-f">
      <p class="dim small">Fällt die Raumtemperatur plötzlich, ist meist ein Fenster offen. Dann spart der Raum für ein paar Minuten – auch ohne Fensterkontakt. Räume mit Kontakt nutzen weiter den Kontakt.</p>
      ${chk("fenster_auto", c.fenster_auto, "Fenster-offen-Erkennung über die Temperatur")}
      ${num("fenster_abfall", c.fenster_abfall, "Temperatursturz ab", "K in 5 min", 0.1, 0.3, 3)}
      ${num("fenster_min", c.fenster_min, "Dann sparen für", "min", 1, 5, 60)}
      <div class="dim small">Überwacht: ${ohneK.length ? ohneK.map((r) => esc(r.name)).join(", ") : "– (alle Räume haben Kontakte)"}${aktiv.length ? ` · <b>gerade offen erkannt: ${aktiv.map((id) => esc((o.raeume.find((r) => r.id === id) || {}).name || id)).join(", ")}</b>` : ""}</div>
      ${knopf("fenster")}</div>`;

    // 9 Experiment
    const e = o.exp || {};
    const erg = e.ergebnis || e.ergebnis_live;
    this.$("ho-exp").innerHTML = `<div class="ho-f">
      <p class="dim small">Bei Wärmepumpen spart Absenken oft nichts. Der Test wechselt 4 Wochen lang wöchentlich: eine Woche mit, eine ohne Absenkung. Verglichen wird die Wärme je Gradtag – also unabhängig vom Wetter. Braucht Wärmepumpen-Daten oder einen Wärme-/Gaszähler (unten im Steckbrief).</p>
      ${e.aktiv ? `<div class="ho-emp"><b>Läuft: Woche ${e.woche} von 4 – ${e.phase === "ohne" ? "ohne Nachtabsenkung" : "mit Nachtabsenkung"}</b>Gestartet am ${new Date(e.start + "T12:00").toLocaleDateString("de-DE")}. ${Object.keys(e.tage || {}).length} Tage ausgewertet.</div><button class="ghost" data-hoexp="exp_stop">Test abbrechen</button>`
        : `<button class="primary" data-hoexp="exp_start">▶ Test starten (4 Wochen)</button>`}
      ${erg && erg.text ? `<div class="ho-emp ${erg.ok && erg.pct > 2 ? "runter" : erg.ok ? "hoch" : ""}"><b>${e.aktiv ? "Zwischenstand" : "Ergebnis"}</b>${esc(erg.text)}</div>` : ""}
    </div>`;

    // 12 Bericht
    const b = this._hoBericht || o.bericht || {};
    const jetzt = new Date();
    const mon = [0, 1, 2].map((i) => {
      const d = new Date(jetzt.getFullYear(), jetzt.getMonth() - i, 1);
      return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}`;
    });
    this.$("ho-monate").innerHTML = mon.map((m) => `<button class="ghost small ${b.monat === m ? "sel" : ""}" data-homonat="${m}">${new Date(m + "-15").toLocaleDateString("de-DE", { month: "short" })}</button>`).join("");
    this.$("ho-bericht").innerHTML = (b.raeume || []).length ? `<table class="ho-tab"><tr><th>Raum</th><th>Ø ist / soll</th><th>zu kalt</th><th>zu warm</th><th>Anteil</th><th>+1 K kostet</th></tr>
      ${b.raeume.map((r) => `<tr><td>${esc(r.name)}</td><td class="z">${fmt(r.ist, 1)} / ${r.soll != null ? fmt(r.soll, 1) : "–"} °C</td><td class="z ${r.kalt_h >= 10 ? "ho-u-wenig" : ""}">${fmt(r.kalt_h, 0)} h</td><td class="z ${r.warm_h >= 20 ? "ho-u-viel" : ""}">${fmt(r.warm_h, 0)} h</td><td class="z">${r.anteil_pct} %</td><td class="z">${r.eur_grad_jahr != null ? r.eur_grad_jahr + " €/Jahr" : "–"}</td></tr>`).join("")}</table>
      <p class="dim small">${esc(b.hinweis || "")} Am 1. des Monats kommt der Bericht als Push.</p>` : `<p class="dim">Für diesen Monat noch keine Raumdaten.</p>`;
    if (!this.$("ho-bericht").querySelector("[data-ho=bericht]")) this.$("ho-bericht").insertAdjacentHTML("beforeend", `<div class="ho-f">${chk("bericht", c.bericht, "Monatsbericht als Push")}${knopf("bericht")}</div>`);

    // 11 Steckbrief
    const s = o.steckbrief || {};
    const zaehlerOpt = Object.keys(this._hass.states).filter((id) => id.startsWith("sensor.") && /energy|gas|volume|heat|waerme|wärme/i.test(((this._hass.states[id].attributes || {}).device_class || "") + id)).sort();
    const formZ = `<details ${s.ok ? "" : "open"}><summary>⚙️ Messung & Annahmen</summary><div class="ho-f">
      <div class="zeile"><span>Wärme- oder Gaszähler (optional)</span><select data-ho="zaehler"><option value="">– keiner –</option>${zaehlerOpt.map((e) => `<option value="${esc(e)}" ${c.zaehler === e ? "selected" : ""}>${esc((this._hass.states[e].attributes || {}).friendly_name || e)} (${esc((this._hass.states[e].attributes || {}).unit_of_measurement || "")})</option>`).join("")}</select></div>
      ${num("zaehler_faktor", c.zaehler_faktor, "kWh je Zähler-Einheit", "(Gas m³ ≈ 10,5 · kWh = 1)", 0.01, 0.001, 100)}
      ${num("normtemp", c.normtemp, "Norm-Außentemperatur", "°C", 1, -25, 0)}
      ${num("innen", c.innen, "Raumtemperatur", "°C", 0.5, 15, 24)}
      ${knopf("steckbrief")}</div></details>`;
    if (!s.ok) {
      this.$("ho-steckbrief").innerHTML = `<p class="dim">${esc(s.grund || "Noch keine Daten.")}</p>${formZ}`;
    } else {
      const pts = s.punkte || [];
      const W = 360, H = 200, x0 = 30, y0 = 180;
      const tmin = Math.min(-15, ...pts.map((p) => p[0])), tmax = Math.max(15, ...pts.map((p) => p[0]));
      const kmax = Math.max(10, ...pts.map((p) => p[1])) * 1.1;
      const X = (t) => x0 + ((t - tmin) / (tmax - tmin)) * (W - x0 - 10), Y = (k) => y0 - (k / kmax) * (y0 - 10);
      const g = s.gerade;
      const svg = `<svg viewBox="0 0 ${W} ${H}"><line x1="${x0}" y1="${y0}" x2="${W - 10}" y2="${y0}" stroke="#999" stroke-width=".6"/><line x1="${x0}" y1="10" x2="${x0}" y2="${y0}" stroke="#999" stroke-width=".6"/>
        ${pts.map((p) => `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="2.4" fill="#f08a24" fill-opacity=".7"/>`).join("")}
        <line x1="${X(tmin)}" y1="${Y(Math.max(0, g.a + g.b * tmin))}" x2="${X(Math.min(tmax, s.heizgrenze))}" y2="${Y(Math.max(0, g.a + g.b * Math.min(tmax, s.heizgrenze)))}" stroke="#1f88e5" stroke-width="2"/>
        ${[-10, 0, 10].filter((t) => t >= tmin && t <= tmax).map((t) => `<text x="${X(t)}" y="${y0 + 13}" text-anchor="middle">${t} °C</text>`).join("")}
        <text x="${x0 - 4}" y="16" text-anchor="end">${Math.round(kmax)}</text><text x="${x0 + 4}" y="20">kWh/Tag</text></svg>`;
      this.$("ho-steckbrief").innerHTML = `<div class="ho-sb"><div>
          <div class="ho-kv">
            <div><small>Wärmeverlust</small><b>${s.h_wk} W/K</b><small>je Grad Unterschied</small></div>
            <div><small>Heizlast bei ${fmt(s.normtemp, 0)} °C</small><b>${fmt(s.heizlast_kw, 1)} kW</b></div>
            <div><small>Heizgrenze</small><b>${fmt(s.heizgrenze, 1)} °C</b></div>
            <div><small>Wärme im Jahr</small><b>${Number(s.jahr_kwh).toLocaleString("de-DE")} kWh</b>${s.kwh_m2 ? `<small>${s.kwh_m2} kWh/m²</small>` : ""}</div>
          </div>
          ${s.dimension ? `<div class="ho-emp ${s.dimension.text === "passt" ? "runter" : "hoch"}"><b>Wärmepumpe ${fmt(s.dimension.wp_kw, 1)} kW: ${esc(s.dimension.text)}</b>${s.dimension.verhaeltnis ? `${fmt(s.dimension.verhaeltnis * 100, 0)} % der Heizlast.` : ""}</div>` : ""}
          ${svg}<p class="dim small">${s.n} Tage aus: ${esc(s.quelle)} · typisches Jahr (DWD-Klimamittel)</p>
        </div><div>
          <b>Was kostet 1 kWh Wärme?</b>
          <table class="ho-tab"><tr><th>Heizung</th><th>ct/kWh</th><th>im Jahr</th></tr>${s.preise.map((p) => `<tr><td>${esc(p.art)} ${p.hinweis ? `<span class="dim small">${esc(p.hinweis)}</span>` : ""}</td><td class="z">${fmt(p.ct, 1)}</td><td class="z">${Number(p.eur_jahr).toLocaleString("de-DE")} €</td></tr>`).join("")}</table>
          <b>Was bringt Sanieren? (typische Werte)</b>
          <table class="ho-tab"><tr><th>Maßnahme</th><th>Wärme</th><th>spart / Jahr</th></tr>${s.sanierung.map((x) => `<tr><td>${esc(x.was)}</td><td class="z">−${x.pct} %</td><td class="z">${Number(x.eur).toLocaleString("de-DE")} €</td></tr>`).join("")}</table>
          <p class="dim small">Mit deinem Wärmepreis (${esc(s.eigen.name)}, ${fmt(s.eigen.ct, 1)} ct/kWh) ≈ ${Number(s.eigen.eur_jahr).toLocaleString("de-DE")} € Heizkosten im Jahr. Sanierungs-Anteile sind Richtwerte, kein Energieberater-Ersatz.</p>
        </div></div>${formZ}`;
    }
  };


  /* ================= Lernen & Sparen ================= */
  const spSpeichern = async (self, teil) => {
    const alt = (self._sp && self._sp.cfg) || {};
    if (await self._putSettings({ sparen: { ...alt, ...teil } })) {
      self._hoLaden();
      return true;
    }
    return false;
  };
  const optEnt = (self, re, sel) => Object.keys(self._hass.states).filter((id) => re.test(id)).sort().map((e) => `<option value="${esc(e)}" ${sel === e ? "selected" : ""}>${esc((self._hass.states[e].attributes || {}).friendly_name || e)}</option>`).join("");

  P._spRender = function () {
    const sp = this._sp;
    if (!sp || !this.$("sp-modell")) return;
    const c = sp.cfg || {};
    const chk = (k, v, t) => `<label class="zeile"><span>${t}</span><input type="checkbox" data-sp="${k}" ${v ? "checked" : ""}></label>`;
    const num = (k, v, t, e, st = 0.5, min = "", max = "") => `<div class="zeile"><span>${t}</span><span><input type="number" step="${st}" min="${min}" max="${max}" data-sp="${k}" value="${v ?? ""}"> ${e}</span></div>`;
    const knopf = (k) => `<div class="ed-actions static"><button class="primary small" data-spspeichern="${k}">Speichern</button><span class="ed-msg" data-spmsg="${k}"></span></div>`;

    // 1+2 Modell
    const r = sp.raeume || [];
    const tOpt = (sel) => {
      const ids = Object.keys(this._hass.states).filter((e) => /^(sensor|input_number|number)\./.test(e) && (/°C|°F/.test(String((this._hass.states[e].attributes || {}).unit_of_measurement || "")) || (this._hass.states[e].attributes || {}).device_class === "temperature")).sort();
      if (sel && !ids.includes(sel)) ids.unshift(sel);
      return ids.map((e) => `<option value="${esc(e)}" ${sel === e ? "selected" : ""}>${esc(((this._hass.states[e] || {}).attributes || {}).friendly_name || e)}</option>`).join("");
    };
    this.$("sp-modell").innerHTML = `<p class="dim small">Je Raum lernt die Hauszentrale, wie schnell er auskühlt (Zeitkonstante), wie stark die Heizung wärmt und wie viel die Sonne bringt. Damit startet das Vorheizen mit Wetterprognose auf die Minute, und Sonnenräume heizen vormittags weniger, wenn Sonne kommt.</p>
      ${r.length ? `<table class="ho-tab"><tr><th>Raum</th><th>gelernt</th><th>kühlt aus (τ)</th><th>Heizen</th><th>Sonne</th></tr>${r.map((x) => `<tr><td>${esc(x.name)}</td><td class="z">${x.bereit ? "✓" : `${Math.round(Math.min(100, x.n / 2))} %`}</td><td class="z">${x.tau_h ? fmt(x.tau_h, 0) + " h" : "–"}</td><td class="z">${x.heiz_kh != null ? fmt(x.heiz_kh, 1) + " K/h" : "–"}</td><td class="z">${x.sonne_kh != null ? (x.sonne_kh >= 0.3 ? "☀️ " : "") + fmt(x.sonne_kh, 1) + " K/h" : "–"}</td></tr>${x.absenk_hinweis ? `<tr><td colspan="5" class="dim small">🌙 ${esc(x.absenk_hinweis)} (eingestellt: ${fmt(x.eco, 1)} °C)</td></tr>` : ""}`).join("")}</table>` : `<p class="dim">Braucht Räume mit Thermostaten.</p>`}
      ${r.length ? `<details data-spfl ${this._spFlOffen ? "open" : ""}><summary><b>📍 Raumfühler fürs Lernen</b> <span class="dim small">– eigener Fühler je Raum, auf Wunsch ohne Einfluss auf die Thermostate</span></summary>
        <div class="sp-fl">${r.map((x) => `<div class="sp-fz" data-spfz="${esc(x.id)}"><b>${esc(x.name)}</b>
          <select data-spfs><option value="">– Thermostat-Fühler verwenden –</option>${tOpt(x.fuehler)}</select>
          <label class="dim small"><input type="checkbox" data-spfn ${x.fuehler && x.nachfuehren ? "checked" : ""}> Thermostate danach nachführen</label>
          <span class="small ${x.quelle === "fuehler_fehlt" ? "rot" : "dim"}">${x.quelle === "fuehler" ? `🌡️ ${fmt(x.temp, 1)} °C vom Raumfühler` : x.quelle === "fuehler_fehlt" ? "⚠️ Fühler liefert gerade nichts – Lernen pausiert" : x.quelle === "thermostat" ? `${fmt(x.temp, 1)} °C vom Thermostat` : "kein Messwert"}</span>
          <button class="ghost small" data-spfsave="${esc(x.id)}">Speichern</button></div>`).join("")}</div>
        <p class="dim small">Ist ein Raumfühler eingetragen, lernt die Hauszentrale <b>nur</b> mit diesem Fühler (fällt er aus, wird nicht mit Thermostat-Werten weitergelernt). Ohne Haken bleiben die Thermostate unberührt – sie regeln weiter nach ihrem eigenen Fühler. Räume ganz ohne Thermostat legst du unter „🌡️ Räume“ an.</p></details>` : ""}
      <div class="ho-f">${chk("modell", c.modell, "Vorheizen mit dem gelernten Modell")}${chk("sonne", c.sonne, "Sonnenräume vormittags weniger heizen, wenn Sonne kommt")}${num("sonne_minus", c.sonne_minus, "dann um", "K weniger", 0.1, 0.2, 2)}${knopf("modell")}</div>
      <p class="dim small">„Sonne“ = Erwärmung bei 600 W/m² Einstrahlung. Ein Modell ist nach rund 200 Messungen (≈ 17 h Heizbetrieb) bereit.</p>`;

    // 3 Vorsteuerung
    const vs = sp.vorsteuerung || {};
    const hatVl = !!((this._ho && this._ho.cfg) || {}).vl_entity;
    this.$("sp-vs").innerHTML = `<div class="ho-f"><p class="dim small">Das Haus ist träge: Was jetzt geheizt wird, wirkt in ein paar Stunden. Darum folgt die Heizkurve der Wetterprognose – kommt eine Warmfront, wird früher zurückgefahren, kommt Frost, rechtzeitig mehr.</p>
      ${hatVl ? "" : `<div class="ho-emp hoch"><b>Erst den Heizkurven-Wert wählen</b>oben bei „Vorlauf so niedrig wie möglich“ › Automatisch anpassen.</div>`}
      ${chk("vs_aktiv", c.vs_aktiv, "Wetter-Vorsteuerung")}
      ${num("vs_faktor", c.vs_faktor, "Je 1 K wärmere Prognose", "Heizkurve runter", 0.05, 0.05, 2)}
      ${num("vs_max", c.vs_max, "Höchstens ±", "", 0.5, 0.5, 5)}
      ${num("vs_stunden", c.vs_stunden, "Vorausschau (0 = aus dem Raummodell)", "h", 1, 0, 24)}
      <div class="ho-emp ${vs.offset < 0 ? "runter" : vs.offset > 0 ? "hoch" : ""}"><b>Gerade: ${vs.offset > 0 ? "+" : ""}${fmt(vs.offset || 0, 1)}</b>${esc(vs.text || "–")}${vs.stunden ? ` · Vorausschau ${fmt(vs.stunden, 0)} h` : ""}</div>
      ${knopf("vs")}</div>`;

    // 4 Zeitpläne
    this.$("sp-plan").innerHTML = r.length ? `<p class="dim small">Aus den Bewegungsmeldern lernt die Hauszentrale, wann ein Raum wirklich genutzt wird, und schlägt passende Komfortzeiten vor (30 min Vorlauf). Nach 14 Tagen gibt es den ersten Vorschlag.</p>` + r.map((x) => {
      const v = x.vorschlag || {};
      const sens = (x.sensoren || []).map((e) => esc(((this._hass.states[e] || {}).attributes || {}).friendly_name || e)).join(", ");
      return `<div class="sp-g"><div class="kopf"><b>${esc(x.name)}</b><span class="dim small">${sens ? "Melder: " + sens : "kein Bewegungsmelder zugeordnet"}</span></div>
        ${v.ok ? `<div>${v.text.map((t) => esc(t)).join("<br>")}</div><div class="dim small">Komfort ${v.alt_h} h → ${v.neu_h} h je Woche${v.eur_jahr ? ` · spart ≈ <span class="spart">${v.eur_jahr} €/Jahr</span>` : ""}</div><div><button class="primary small" data-spplan="${esc(x.id)}">Übernehmen</button></div>`
          : `<div class="dim small">${sens ? `lernt … ${fmt(v.tage || 0, 0)} von 14 Tagen` : "Melder unten zuordnen oder in „🛋️ Zuhause“ einen Raum mit gleichem Namen und Bewegungsmelder anlegen."}</div>`}
        <details><summary class="dim small">Melder wählen</summary><div class="hz-pick">${Object.keys(this._hass.states).filter((e) => e.startsWith("binary_sensor.") && /motion|occupancy|presence/.test(((this._hass.states[e].attributes || {}).device_class || "") + e)).sort().map((e) => `<label><input type="checkbox" data-spnutz="${esc(x.id)}" value="${esc(e)}" ${((c.nutzung || {})[x.id] || []).includes(e) ? "checked" : ""}> ${esc(((this._hass.states[e].attributes || {}).friendly_name) || e)}</label>`).join("")}</div>${knopf("nutzung")}</details></div>`;
    }).join("") : `<p class="dim">Braucht Räume mit Thermostaten.</p>`;

    // 5 Warmwasser
    const ww = sp.ww || {};
    const prof = ww.profil || [];
    const mx = Math.max(0.5, ...prof.flat());
    const T = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"];
    let hm = `<div class="l"></div>` + Array.from({ length: 24 }, (_, h) => `<div class="h">${h % 3 === 0 ? h : ""}</div>`).join("");
    prof.forEach((z, wd) => (hm += `<div class="l">${T[wd]}</div>` + z.map((v, h) => `<div style="background:rgba(31,136,229,${(0.08 + 0.92 * v / mx).toFixed(2)})" title="${T[wd]} ${h} Uhr"></div>`).join("")));
    this.$("sp-ww").innerHTML = !ww.hat_fuehler ? `<p class="dim">Braucht einen Warmwasser-Temperaturfühler (Sensoren › Warmwasser Temperatur).</p>` : `
      <p class="dim small">Zapfungen werden am Temperaturabfall erkannt. ${ww.n} erkannt${ww.heute && ww.heute.length ? ` · heute typisch: ${ww.heute.join(", ")} Uhr` : ""}.</p>
      <div class="ki-hm">${hm}</div>
      <div class="ho-f">${chk("ww_lernen", c.ww_lernen, "Zapfzeiten lernen")}
        ${chk("ww_laden_auto", c.ww_laden_auto, ww.kann_laden ? "Warmwasser kurz vor den Zapfzeiten laden (Wärmepumpe)" : "Warmwasser vorher laden – braucht „Wärmepumpe Warmwasser einmal laden“")}
        ${num("ww_min", c.ww_min, "… wenn kälter als", "°C", 1, 35, 65)}${num("ww_vorlauf_min", c.ww_vorlauf_min, "… so lange vorher", "min", 5, 15, 180)}
        <div class="zeile"><span>Zirkulationspumpe (Warmwasser)</span><select data-sp="ww_zirk"><option value="">– keine –</option>${optEnt(this, /^(switch|input_boolean)\./, c.ww_zirk)}</select></div>
        ${chk("ww_zirk_auto", c.ww_zirk_auto, "Zirkulation nur zu den gelernten Zapfzeiten (±15 min)")}
        ${knopf("ww")}</div>
      <p class="dim small">Die Zirkulation rund um die Uhr kostet oft 10–20 % der Warmwasser-Energie. Erst nach 20 erkannten Zapfungen wird geschaltet.</p>`;

    // 8 Geräte
    const ge = sp.geraete || [];
    this.$("sp-geraete").innerHTML = `<p class="dim small">Die Hauszentrale rechnet mit PV-Prognose, gelerntem Hausverbrauch und Strompreis aus, wann ein Gerät am günstigsten läuft. Mit Steckdose auch automatisch: „Bereit“ tippen → Steckdose aus → Gerät auf Start stellen → zur besten Zeit kommt der Strom. (Nur für Geräte, die nach Stromausfall selbst weiterlaufen.) Mit Steckdose <b>und</b> Leistungsmessung geht es noch einfacher: „Start abfangen“ an – Gerät ganz normal starten, die Hauszentrale merkt es, schaltet die Steckdose ab und zur besten Zeit wieder ein. „Fertig“ kommt als Push, sobald das Gerät 10 min ruht – auch ohne Planung.</p>
      ${this._spInfo ? `<div class="ho-hinw">${esc(this._spInfo)}</div>` : ""}
      ${ge.map((g, i) => {
        const b = g.beste || {};
        const j = g.job;
        return `<div class="sp-g"><div class="kopf"><b>${esc(g.icon)} ${esc(g.name)}</b>${j ? `<span class="hz-chip blau">${j.status === "wartet" ? "wartet bis " + new Date(j.start).toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" }) : "läuft"}</span>` : ""}</div>
          <div><span class="gross">${esc(b.start_txt || "–")}</span> starten · fertig ${esc(b.fertig || "–")} ${b.spart >= 0.01 ? `· <span class="spart">spart ${fmt(b.spart, 2)} €</span>` : "· jetzt ist schon günstig"} ${b.warum ? `<span class="dim small">(${esc(b.warum)})</span>` : ""}</div>
          <div class="ed-actions static">${j ? `<button class="ghost small" data-spabbr="${esc(g.id)}">Abbrechen</button>` : `<button class="primary small" data-spbereit="${esc(g.id)}">${g.auto && g.steckdose ? "Bereit – günstig starten" : "Erinnern"}</button>`}<button class="ghost small" data-spgweg="${i}">✕</button></div>
          <details><summary class="dim small">Einstellungen</summary><div class="sp-ed" data-spg="${i}">
            <label>Name<input type="text" data-f="name" value="${esc(g.name)}"></label><label>Symbol<input type="text" data-f="icon" value="${esc(g.icon)}" style="width:50px"></label>
            <label>Steckdose<select data-f="steckdose"><option value="">– keine –</option>${optEnt(this, /^switch\./, g.steckdose)}</select></label>
            <label>Leistung (für „fertig“)<select data-f="leistung"><option value="">– keine –</option>${optEnt(this, /^sensor\./, g.leistung)}</select></label>
            <label>kWh je Lauf<input type="number" step="0.1" data-f="kwh" value="${g.kwh}"></label><label>Dauer h<input type="number" step="0.25" data-f="dauer_h" value="${g.dauer_h}"></label>
            <label>fertig spätestens<input type="time" data-f="bis" value="${esc(g.bis)}"></label><label>Strom automatisch freigeben<input type="checkbox" data-f="auto" ${g.auto ? "checked" : ""}></label>
            <label>Start abfangen (Gerät einschalten → wartet auf Sonne)<input type="checkbox" data-f="abfangen" ${g.abfangen ? "checked" : ""}></label>
            <label>„Fertig“ melden<input type="checkbox" data-f="fertig_push" ${g.fertig_push !== false ? "checked" : ""}></label>
            <label>läuft ab<input type="number" step="1" data-f="an_w" value="${g.an_w ?? 20}" style="width:70px"> W</label>
          </div>${knopf("geraete")}</details></div>`;
      }).join("")}
      <div class="ed-actions static"><button class="ghost" data-spgneu>＋ Gerät</button>${sp.ersparnis_geraete ? `<span class="dim small">bisher gespart: ${fmt(sp.ersparnis_geraete, 2)} €</span>` : ""}</div>`;

    // 12 Kosten
    const k = sp.kosten || {};
    const m = k.monat || {};
    const eur = (v) => (v == null ? "–" : Number(v).toLocaleString("de-DE", { maximumFractionDigits: 0 }) + " €");
    const mn = (s0) => new Date(s0 + "-15").toLocaleDateString("de-DE", { month: "short", year: "2-digit" });
    this.$("sp-kosten").innerHTML = `<div class="ho-kv">
        <div><small>Strom ${mn(m.monat || "")}</small><b>${eur(m.strom_eur)}</b><small>${m.strom_kwh ?? "–"} kWh · ${m.gemessen_pct ?? 0} % gemessen</small></div>
        <div><small>Heizung ${mn(m.monat || "")}</small><b>${k.wp && !c.wp_eigener_zaehler ? "im Strom" : eur(m.heiz_eur)}</b><small>${m.heiz_kwh ?? "–"} kWh Wärme</small></div>
        <div><small>Abrechnungsjahr</small><b>${eur((k.summe_strom || 0) + (k.summe_heiz || 0))}</b><small>${k.jahr_von ? mn(k.jahr_von) + " – " + mn(k.jahr_bis) : ""}</small></div>
        ${k.differenz != null ? `<div><small>gegen Abschläge (${eur(k.abschlag_jahr)})</small><b style="color:${k.differenz < 0 ? "#c2554d" : "#2e9d57"}">${k.differenz < 0 ? "−" + eur(-k.differenz) + " Nachzahlung" : "+" + eur(k.differenz) + " Guthaben"}</b></div>` : ""}
      </div>
      ${k.vorjahr ? `<p class="dim small">Vorjahr gleicher Monat: ${k.vorjahr.strom_kwh} kWh Strom, ${k.vorjahr.heiz_kwh_bereinigt} kWh Wärme (auf dieses Wetter umgerechnet).</p>` : ""}
      ${(k.jahr || []).length ? `<table class="ho-tab"><tr><th>Monat</th><th>Strom</th><th>Heizung</th><th></th></tr>${k.jahr.map((x) => `<tr><td>${mn(x.monat)}</td><td class="z">${eur(x.strom_eur)}</td><td class="z">${k.wp && !c.wp_eigener_zaehler ? "im Strom" : eur(x.heiz_eur)}</td><td class="dim small">${x.gemessen_pct ? x.gemessen_pct + " % gemessen" : "geschätzt"}</td></tr>`).join("")}</table>` : ""}
      <details><summary>⚙️ Abschläge & Grundpreise</summary><div class="ho-f">
        ${num("abschlag_strom", c.abschlag_strom, "Abschlag Strom", "€/Monat", 1, 0)}${num("abschlag_heiz", c.abschlag_heiz, "Abschlag Heizung (Gas/WP-Tarif)", "€/Monat", 1, 0)}
        ${num("grund_strom", c.grund_strom, "Grundpreis Strom", "€/Monat", 0.5, 0)}${num("grund_heiz", c.grund_heiz, "Grundpreis Heizung", "€/Monat", 0.5, 0)}
        ${num("abrechnung_monat", c.abrechnung_monat, "Abrechnungsjahr beginnt im Monat", "", 1, 1, 12)}
        ${chk("wp_eigener_zaehler", c.wp_eigener_zaehler, "Wärmepumpe hat eigenen Zähler/Tarif")}${chk("kosten_push", c.kosten_push, "Push am 2. des Monats, wenn eine Nachzahlung droht")}
        ${knopf("kosten")}</div></details>
      <p class="dim small">Strom aus dem Energiefluss-Rückblick (Netzbezug), Wärme aus Zähler/Wärmepumpe bzw. Gebäude-Steckbrief; Rest des Jahres mit typischem Wetter hochgerechnet.</p>`;
  };

  P._hoInit = function () {
    const view = this.shadowRoot.querySelector('.view[data-view="heizopt"]');
    if (!view || view._init) return;
    view._init = true;
    view.addEventListener("click", async (ev) => {
      const t = ev.target;
      const sp = t.closest("[data-hospeichern]");
      if (sp) {
        const k = sp.dataset.hospeichern;
        const card = sp.closest(".card");
        const w = {};
        card.querySelectorAll("[data-ho]").forEach((el) => {
          const key = el.dataset.ho;
          if (el.type === "checkbox") w[key] = el.checked;
          else if (el.type === "number") w[key] = el.value === "" ? null : Number(el.value);
          else w[key] = el.value;
        });
        if (k === "praesenz") {
          const pr = {};
          card.querySelectorAll("[data-hopr]:checked").forEach((el) => (pr[el.dataset.hopr] = [...(pr[el.dataset.hopr] || []), el.value]));
          w.praesenz = pr;
        }
        const msg = card.querySelector(`[data-homsg="${k}"]`);
        if (await speichern(this, w) && msg) msg.textContent = "✓ gespeichert";
        return;
      }
      const flS = t.closest("[data-spfl] > summary");
      if (flS) this._spFlOffen = !flS.parentElement.open;
      if (t.closest("[data-honeu]")) return this._hoLaden();
      const fz = t.closest("[data-spfsave]");
      if (fz) {
        const box = fz.closest("[data-spfz]");
        const sensor = box.querySelector("[data-spfs]").value;
        try {
          const r = await this._hass.callWS({ type: "s21_heizung/heizopt", aktion: "raum_fuehler", ziel: fz.dataset.spfsave, sensor, nachfuehren: !!sensor && box.querySelector("[data-spfn]").checked });
          this._sp = r.sparen;
          this._spInfo = "";
          fz.textContent = "✓";
          setTimeout(() => this._spRender(), 900);
        } catch (e) {
          alert(e.message || String(e));
        }
        return;
      }
      const sps = t.closest("[data-spspeichern]");
      if (sps) {
        const k = sps.dataset.spspeichern;
        const card = sps.closest(".card");
        const w = {};
        card.querySelectorAll("[data-sp]").forEach((el) => {
          w[el.dataset.sp] = el.type === "checkbox" ? el.checked : el.type === "number" ? (el.value === "" ? 0 : Number(el.value)) : el.value;
        });
        if (k === "nutzung") {
          const nz = { ...((this._sp && this._sp.cfg && this._sp.cfg.nutzung) || {}) };
          const rid = (card.querySelector("[data-spnutz]") && null) || sps.closest(".sp-g").querySelector("[data-spnutz]").dataset.spnutz;
          nz[rid] = [...sps.closest(".sp-g").querySelectorAll("[data-spnutz]:checked")].map((x) => x.value);
          w.nutzung = nz;
        }
        if (k === "geraete") {
          const liste = JSON.parse(JSON.stringify((this._sp && this._sp.cfg && this._sp.cfg.geraete) || []));
          card.querySelectorAll("[data-spg]").forEach((box) => {
            const g = liste[Number(box.dataset.spg)];
            box.querySelectorAll("[data-f]").forEach((el) => (g[el.dataset.f] = el.type === "checkbox" ? el.checked : el.type === "number" ? Number(el.value) : el.value));
          });
          w.geraete = liste;
        }
        const msg = card.querySelector(`[data-spmsg="${k}"]`);
        if ((await spSpeichern(this, w)) && msg) msg.textContent = "✓ gespeichert";
        return;
      }
      if (t.closest("[data-spgneu]")) {
        const name = prompt("Welches Gerät? (z. B. Waschmaschine)");
        if (!name) return;
        const liste = [...((this._sp && this._sp.cfg && this._sp.cfg.geraete) || []), { name, icon: /spül/i.test(name) ? "🍽️" : /trock/i.test(name) ? "🌀" : "🧺", kwh: /trock/i.test(name) ? 2.5 : 1.0, dauer_h: 2, bis: "18:00", auto: false }];
        return spSpeichern(this, { geraete: liste });
      }
      const gw = t.closest("[data-spgweg]");
      if (gw) {
        if (!confirm("Gerät entfernen?")) return;
        const liste = [...((this._sp && this._sp.cfg && this._sp.cfg.geraete) || [])];
        liste.splice(Number(gw.dataset.spgweg), 1);
        return spSpeichern(this, { geraete: liste });
      }
      const be = t.closest("[data-spbereit]"), ab = t.closest("[data-spabbr]"), pl = t.closest("[data-spplan]");
      if (be || ab || pl) {
        if (pl && !confirm("Vorgeschlagenen Zeitplan für diesen Raum übernehmen? Der bisherige Plan wird ersetzt.")) return;
        try {
          const r = await this._hass.callWS({ type: "s21_heizung/heizopt", aktion: be ? "geraet_bereit" : ab ? "geraet_abbrechen" : "plan_uebernehmen", ziel: (be || ab || pl).dataset[be ? "spbereit" : ab ? "spabbr" : "spplan"] });
          this._sp = r.sparen;
          this._spInfo = r.info || "";
        } catch (e) {
          alert(e.message || String(e));
        }
        return this._spRender();
      }
      const ex = t.closest("[data-hoexp]");
      if (ex) {
        if (ex.dataset.hoexp === "exp_start" && !confirm("Test starten? In den Wochen 2 und 4 wird nachts nicht abgesenkt.")) return;
        return this._hoLaden(ex.dataset.hoexp);
      }
      const m = t.closest("[data-homonat]");
      if (m) return this._hoLaden("bericht", { monat: m.dataset.homonat });
    });
  };

  P._hoZeigen = function () {
    if (this._mbEvents) this._mbEvents();
    this._hoInit();
    this._hoLaden();
  };
}
