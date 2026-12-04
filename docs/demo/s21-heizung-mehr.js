/* Hauszentrale – Akku-Gesundheit, Kalender und eigenes Datenarchiv */

export const AKKU_HTML = `
      <section class="card">
        <div class="card-head"><h3>🔋 Akku-Gesundheit</h3><span class="badge" data-k="ak-badge">–</span></div>
        <div data-k="ak-body"><p class="dim small">lädt …</p></div>
      </section>`;

export const KAL_HTML = `
    <section class="card">
      <div class="card-head"><h3>📅 Kalender</h3><button class="ghost small" data-kalneu>↻ Jetzt lesen</button></div>
      <div data-k="kal-body"><p class="dim small">lädt …</p></div>
    </section>`;

export const ARCHIV_HTML = `
    <section class="card">
      <div class="card-head"><h3>🗄️ Eigenes Datenarchiv</h3><span class="badge" data-k="ar-badge">–</span></div>
      <div data-k="ar-body"><p class="dim small">lädt …</p></div>
    </section>`;

export const MEHR_CSS = `
.ak-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 12px; }
.ak-sp { border: 1px solid rgba(127,127,127,.2); border-radius: 12px; padding: 10px 12px; display: flex; flex-direction: column; gap: 6px; }
.ak-sp .gross { font-size: 30px; font-weight: 800; line-height: 1; }
.ak-ring { height: 8px; border-radius: 4px; background: rgba(127,127,127,.15); overflow: hidden; }
.ak-ring i { display: block; height: 100%; border-radius: 4px; }
.ak-kv { display: grid; grid-template-columns: 1fr auto; gap: 2px 10px; font-size: 13px; }
.ak-kv span:nth-child(odd) { color: var(--secondary-text-color); }
.kal-regel { display: grid; grid-template-columns: minmax(140px, 1.3fr) minmax(170px, 1.4fr) 90px auto; gap: 6px; align-items: start; border-bottom: 1px solid rgba(127,127,127,.12); padding: 6px 0; }
.kal-regel input, .kal-regel select, .ar-f input, .ar-f select, .ar-f textarea { padding: 5px 8px; border-radius: 8px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: var(--primary-text-color); font: inherit; font-size: 13px; min-width: 0; }
.kal-regel details { grid-column: 1 / -1; font-size: 12.5px; }
.kal-raeume { display: flex; flex-wrap: wrap; gap: 4px 12px; margin-top: 4px; }
.kal-t { display: flex; gap: 8px; align-items: center; padding: 5px 0; border-bottom: 1px solid rgba(127,127,127,.1); font-size: 13.5px; }
.kal-t b { flex: 1; }
.kal-t.aktiv { font-weight: 600; }
.ar-f { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 8px 12px; font-size: 13px; }
.ar-f label { display: flex; flex-direction: column; gap: 3px; }
.ar-f label.ck { flex-direction: row; align-items: center; gap: 6px; }
.ar-dat { display: flex; flex-direction: column; gap: 2px; max-height: 240px; overflow: auto; font-size: 13px; }
.ar-dat div { display: flex; gap: 10px; align-items: center; }
.ar-dat div span { flex: 1; }
@media (max-width: 700px) { .kal-regel { grid-template-columns: 1fr 1fr; } }
`;

export function installMehr(cls, h) {
  const { fmt, escapeHtml } = h;
  const esc = escapeHtml;
  const P = cls.prototype;
  const kb = (n) => (n > 1048576 ? `${fmt(n / 1048576, 1)} MB` : `${fmt(n / 1024, 0)} kB`);

  P._mehrHolen = async function (teil, aktion) {
    return this._hass.callWS({ type: "s21_heizung/mehr", teil, aktion: aktion || "daten" });
  };

  P._mehrEvents = function () {
    if (this._mehrOk) return;
    this._mehrOk = true;
    const root = this.shadowRoot;
    root.addEventListener("click", async (ev) => {
      const t = ev.target;
      if (t.closest("[data-kalneu]")) return this._kalZeigen("abrufen");
      if (t.closest("[data-kalplus]")) {
        this._kalEntwurf().regeln.push({ worte: "", aktion: "komfort", raeume: [], vorlauf_min: 60 });
        return this._kalRender(true);
      }
      const weg = t.closest("[data-kalweg]");
      if (weg) {
        this._kalEntwurf().regeln.splice(Number(weg.dataset.kalweg), 1);
        return this._kalRender(true);
      }
      if (t.closest("[data-kalsave]")) return this._kalSpeichern();
      if (t.closest("[data-arsave]")) return this._arSpeichern();
      const dl = t.closest("[data-ardl]");
      if (dl) {
        try {
          const r = await this._hass.callWS({ type: "auth/sign_path", path: `/api/s21_heizung/archiv/${dl.dataset.ardl}`, expires: 300 });
          const a = document.createElement("a");
          a.href = r.path;
          a.download = dl.dataset.ardl;
          a.click();
        } catch (e) {
          alert(e.message || String(e));
        }
      }
    });
    root.addEventListener("change", (ev) => {
      const t = ev.target;
      const box = t.closest("[data-kalregel]");
      if (box) {
        const r = this._kalEntwurf().regeln[Number(box.dataset.kalregel)];
        if (t.dataset.kf === "raum") r.raeume = [...box.querySelectorAll('[data-kf="raum"]:checked')].map((x) => x.value);
        else if (t.dataset.kf) r[t.dataset.kf] = t.dataset.kf === "vorlauf_min" ? Number(t.value) : t.value;
        if (t.dataset.kf === "aktion") this._kalRender();
      }
      if (t.dataset.kalc) {
        const e = this._kalEntwurf();
        if (t.dataset.kalc === "kal") e.kalender = [...this.shadowRoot.querySelectorAll('[data-kalc="kal"]:checked')].map((x) => x.value);
        else e[t.dataset.kalc] = t.checked;
      }
    });
  };

  /* ================= Akku-Gesundheit ================= */
  P._akkuZeigen = async function () {
    const box = this.$("ak-body");
    if (!box) return;
    if (this._akkuT && Date.now() - this._akkuT < 60000) return;
    this._akkuT = Date.now();
    let r;
    try {
      r = await this._mehrHolen("akku");
    } catch (e) {
      box.innerHTML = `<p class="dim">${esc(e.code === "not_ready" ? "Die Hauszentrale startet noch …" : e.message || String(e))}</p>`;
      this._akkuT = 0;
      return;
    }
    const l = r.akku || [];
    const badge = this.$("ak-badge");
    if (!l.length) {
      badge.textContent = "–";
      box.innerHTML = `<p class="dim">Kein Hausspeicher zugeordnet (Sensoren › Speicher Ladestand und Leistung).</p>`;
      return;
    }
    const schlecht = l.some((a) => a.status === "warn");
    badge.textContent = schlecht ? "⚠ prüfen" : l.every((a) => a.status === "lernt" || a.status === "fehlt") ? "lernt" : "✓";
    badge.className = `badge ${schlecht ? "warn" : l.some((a) => a.soh) ? "ok" : ""}`;
    box.innerHTML = `<div class="ak-grid">${l.map((a) => {
      if (a.status === "fehlt") return `<div class="ak-sp"><b>Speicher ${a.nr}</b><p class="dim small">${esc(a.text)}</p></div>`;
      const farbe = !a.soh ? "#8c8c8c" : a.soh >= 90 ? "#2e9d57" : a.soh >= 80 ? "#e0a100" : "#c2554d";
      return `<div class="ak-sp"><div style="display:flex;justify-content:space-between;align-items:baseline"><b>Speicher ${a.nr}</b><span class="gross" style="color:${farbe}">${a.soh ? a.soh + " %" : "…"}</span></div>
        <div class="ak-ring"><i style="width:${Math.min(100, a.soh || 0)}%;background:${farbe}"></i></div>
        <div class="small">${esc(a.text)}</div>
        <div class="ak-kv">
          <span>Gemessene Kapazität</span><b>${a.kap_kwh ? fmt(a.kap_kwh, 1) + " kWh" : "–"}</b>
          <span>Angegeben</span><span>${fmt(a.nenn_kwh, 1)} kWh</span>
          ${a.kap_vorjahr ? `<span>Vor einem Jahr</span><span>${fmt(a.kap_vorjahr, 1)} kWh</span>` : ""}
          <span>Vollzyklen</span><span>${fmt(a.zyklen, 0)}</span>
          <span>Wirkungsgrad (raus ÷ rein)</span><span>${a.wirkungsgrad ? a.wirkungsgrad + " %" : "–"}</span>
          <span>Geladen / entladen</span><span>${fmt(a.e_lade, 0)} / ${fmt(a.e_entlade, 0)} kWh</span>
        </div>
        ${(a.letzte || []).length ? `<details><summary class="dim small">Letzte Messungen (${a.proben})</summary><div class="ak-kv small">${a.letzte.map((p) => `<span>${new Date(p.t * 1000).toLocaleDateString("de-DE", { day: "2-digit", month: "2-digit" })} ${p.r > 0 ? "Laden" : "Entladen"} ${fmt(p.dsoc, 0)} %</span><span>${fmt(p.kap, 1)} kWh</span>`).join("")}</div></details>` : ""}
      </div>`;
    }).join("")}</div>
    <p class="dim small">Gelernt aus Ladestand und Leistung: Wird der Speicher am Stück um mindestens 20 % geladen oder entladen, ergibt die Energie geteilt durch die Ladestand-Änderung die tatsächliche Kapazität (Mittel aus Laden und Entladen, weil auf der Wechselstromseite gemessen wird). Die angegebene Kapazität stellst du unter Einstellungen › Hausspeicher ein.</p>`;
  };

  /* ================= Kalender ================= */
  P._kalEntwurf = function () {
    if (!this._kalE) this._kalE = JSON.parse(JSON.stringify((this._kal && this._kal.cfg) || { aktiv: false, kalender: [], regeln: [], push: true }));
    return this._kalE;
  };

  P._kalZeigen = async function (aktion) {
    this._mehrEvents();
    const box = this.$("kal-body");
    if (!box) return;
    try {
      const r = await this._mehrHolen("kalender", aktion);
      this._kal = r.kalender;
    } catch (e) {
      box.innerHTML = `<p class="dim">${esc(e.code === "not_ready" ? "Die Hauszentrale startet noch …" : e.message || String(e))}</p>`;
      return;
    }
    this._kalE = null;
    this._kalRender();
  };

  P._kalRender = function () {
    const box = this.$("kal-body");
    const k = this._kal;
    if (!box || !k) return;
    const e = this._kalEntwurf();
    const raeume = (((this._settings || {}).raeume || {}).liste || []);
    const akt = Object.entries(k.aktionen || {});
    const zeit = (ts) => new Date(ts * 1000).toLocaleString("de-DE", { weekday: "short", day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" });
    box.innerHTML = `
      <p class="dim small">Steht im Kalender z. B. „Urlaub“, „Gäste“ oder „Homeoffice“, richten sich Heizung, Anwesenheit und Warmwasser danach. Gelesen werden alle Kalender aus Home Assistant (Google, CalDAV, Outlook, lokal …), alle 15 Minuten.</p>
      ${k.fehler ? `<div class="ho-hinw" style="background:rgba(229,83,75,.12)">⚠️ ${esc(k.fehler)}</div>` : ""}
      <label class="zeile"><span>Kalender nutzen</span><input type="checkbox" data-kalc="aktiv" ${e.aktiv ? "checked" : ""}></label>
      <div class="kal-raeume">${(k.kalender || []).map((c) => `<label><input type="checkbox" data-kalc="kal" value="${esc(c)}" ${e.kalender.includes(c) ? "checked" : ""}> ${esc(((this._hass.states[c] || {}).attributes || {}).friendly_name || c)}</label>`).join("") || `<span class="dim small">Kein Kalender in Home Assistant gefunden (z. B. „Lokaler Kalender“ oder Google Kalender hinzufügen).</span>`}</div>
      <h4 style="margin:12px 0 4px">Regeln</h4>
      <div class="dim small kal-regel" style="border:0;padding:0"><span>Stichworte (mit Komma)</span><span>Was passiert</span><span>Vorlauf min</span><span></span></div>
      ${e.regeln.map((r, i) => `<div class="kal-regel" data-kalregel="${i}">
          <input data-kf="worte" value="${esc(r.worte)}" placeholder="z. B. Gäste, Besuch">
          <select data-kf="aktion">${akt.map(([a, t]) => `<option value="${a}" ${r.aktion === a ? "selected" : ""}>${esc(t)}</option>`).join("")}</select>
          <input type="number" min="0" max="720" step="15" data-kf="vorlauf_min" value="${r.vorlauf_min}" title="So lange vorher (Komfort, Warmwasser)">
          <button class="ghost small" data-kalweg="${i}" title="Regel entfernen">✕</button>
          ${["komfort", "abwesend", "urlaub"].includes(r.aktion) ? `<details><summary class="dim">Räume: ${r.raeume.length ? esc(r.raeume.map((id) => (raeume.find((x) => x.id === id) || {}).name || id).join(", ")) : "alle"}</summary><div class="kal-raeume">${raeume.map((x) => `<label><input type="checkbox" data-kf="raum" value="${esc(x.id)}" ${r.raeume.includes(x.id) ? "checked" : ""}> ${esc(x.name)}</label>`).join("") || `<span class="dim">Noch keine Räume unter „🌡️ Räume“.</span>`}</div></details>` : ""}
        </div>`).join("")}
      <div class="ed-actions static"><button class="ghost small" data-kalplus>＋ Regel</button></div>
      <label class="zeile"><span>Push, wenn der Kalender Urlaub oder Anwesenheit umstellt</span><input type="checkbox" data-kalc="push" ${e.push ? "checked" : ""}></label>
      <div class="ed-actions static"><button class="primary small" data-kalsave>Speichern</button><span class="ed-msg" data-k="kal-msg"></span></div>
      <h4 style="margin:14px 0 4px">Gefundene Termine (nächste 14 Tage)</h4>
      ${(k.termine || []).length ? k.termine.map((t) => `<div class="kal-t ${t.aktiv ? "aktiv" : ""}"><span>${t.aktiv ? "▶" : "·"}</span><b>${esc(t.titel)}</b><span class="dim small">${zeit(t.start)} – ${zeit(t.ende)}</span><span class="hz-chip ${t.aktiv ? "blau" : ""}">${esc(((k.aktionen || {})[t.aktion] || t.aktion).split(" – ")[0])}</span></div>`).join("") : `<p class="dim small">${e.aktiv && e.kalender.length ? "Keine passenden Termine." : "Erst Kalender wählen und speichern."}</p>`}
      <p class="dim small">Komfort gilt nur für Räume im Modus „Zeitplan“; Boost, Fenster offen und „Abwesend“ von Hand haben Vorrang. Im Urlaub wird kein Warmwasser vorgeladen.</p>`;
  };

  P._kalSpeichern = async function () {
    const e = this._kalEntwurf();
    e.regeln = e.regeln.filter((r) => String(r.worte || "").trim());
    if (await this._putSettings({ kalender: e })) {
      const m = this.$("kal-msg");
      if (m) m.textContent = "✓ gespeichert";
      setTimeout(() => this._kalZeigen("abrufen"), 400);
    }
  };

  /* ================= Datenarchiv ================= */
  P._arZeigen = async function () {
    this._mehrEvents();
    const box = this.$("ar-body");
    if (!box) return;
    let r;
    try {
      r = await this._mehrHolen("archiv");
    } catch (e) {
      box.innerHTML = `<p class="dim">${esc(e.code === "not_ready" ? "Die Hauszentrale startet noch …" : e.message || String(e))}</p>`;
      return;
    }
    const a = r.archiv;
    this._ar = a;
    const c = a.cfg;
    const badge = this.$("ar-badge");
    badge.textContent = c.aktiv ? `${a.dateien.length} Dateien · ${kb(a.groesse)}` : "aus";
    box.innerHTML = `
      <p class="dim small">Die Hauszentrale schreibt ihre wichtigsten Werte selbst mit – unabhängig von der Statistik von Home Assistant. Je Monat eine CSV-Datei (Semikolon, Dezimalkomma), die direkt in Excel oder LibreOffice aufgeht. Ordner: <code>${esc(a.ordner)}</code>.</p>
      ${a.fehler ? `<div class="ho-hinw" style="background:rgba(229,83,75,.12)">⚠️ ${esc(a.fehler)}</div>` : ""}
      <div class="ar-f">
        <label class="ck"><input type="checkbox" data-arf="aktiv" ${c.aktiv ? "checked" : ""}> Archiv schreiben</label>
        <label>Mittelwert alle<select data-arf="intervall_min">${[5, 10, 15, 30, 60].map((n) => `<option value="${n}" ${c.intervall_min === n ? "selected" : ""}>${n} min</option>`).join("")}</select></label>
        <label>Aufheben<select data-arf="jahre">${[1, 2, 3, 5, 10, 20].map((n) => `<option value="${n}" ${c.jahre === n ? "selected" : ""}>${n} ${n === 1 ? "Jahr" : "Jahre"}</option>`).join("")}</select></label>
        <label class="ck"><input type="checkbox" data-arf="rollen" ${c.rollen ? "checked" : ""}> alle zugeordneten Sensoren</label>
        <label class="ck"><input type="checkbox" data-arf="raeume" ${c.raeume ? "checked" : ""}> Raumtemperaturen</label>
        <label style="grid-column:1/-1">Weitere Entitäten (eine je Zeile)<textarea data-arf="extra" rows="3" placeholder="sensor.gaszaehler&#10;sensor.wasserzaehler">${esc((c.extra || []).join("\n"))}</textarea></label>
      </div>
      <div class="ed-actions static"><button class="primary small" data-arsave>Speichern</button><span class="ed-msg" data-k="ar-msg"></span></div>
      <p class="small">Zurzeit <b>${a.anzahl}</b> Werte je Zeile${a.letzte ? ` · zuletzt geschrieben ${esc(a.letzte)}` : ""}.</p>
      <details><summary class="dim small">Welche Werte?</summary><p class="dim small">${a.reihen.map((x) => esc(x)).join(", ") || "–"}</p></details>
      <h4 style="margin:12px 0 4px">Dateien</h4>
      ${a.dateien.length ? `<div class="ar-dat">${a.dateien.map((d) => `<div><span>📄 ${esc(d.name)}</span><span class="dim small">${kb(d.groesse)}</span><button class="ghost small" data-ardl="${esc(d.name)}">⬇</button></div>`).join("")}</div>
        <div class="ed-actions static"><button class="ghost small" data-ardl="archiv.zip">⬇ Alles als ZIP</button></div>` : `<p class="dim small">Noch keine Datei – die erste Zeile kommt nach ${c.intervall_min} Minuten.</p>`}`;
  };

  P._arSpeichern = async function () {
    const box = this.$("ar-body");
    const g = (k) => box.querySelector(`[data-arf="${k}"]`);
    const neu = {
      aktiv: g("aktiv").checked, rollen: g("rollen").checked, raeume: g("raeume").checked,
      intervall_min: Number(g("intervall_min").value), jahre: Number(g("jahre").value),
      extra: g("extra").value.split(/[\s,;]+/).map((x) => x.trim().toLowerCase()).filter(Boolean),
    };
    if (await this._putSettings({ archiv: neu })) {
      this.$("ar-msg").textContent = "✓ gespeichert";
      setTimeout(() => this._arZeigen(), 300);
    }
  };
}
