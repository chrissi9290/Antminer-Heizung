/* Seite „🧠 Hausverstand“ (Version 8): gemeinsamer 48-h-Plan, Spielwiese, Richtwerte, Fehlerdiagnose, Rezepte. Präfix hv-. */

export const HAUSVERSTAND_NAV = `<button data-view="hausverstand">🧠 Hausverstand</button>`;

export const HAUSVERSTAND_HTML = `
  <div class="view" data-view="hausverstand">
    <section class="card"><div class="card-head"><h3>🧠 Hausverstand – ein Plan für alles</h3><span class="badge" data-k="hv-badge">–</span></div>
      <p class="dim small">Speicher, Miner, Wärmepumpe und Puffer werden zusammen für die nächsten 48 Stunden geplant – mit dem Ziel <b>geringste Kosten</b>, ohne dass es im Haus kälter wird. Zum Vergleich rechnet er im selben Modell, was die bisherige Regelung und „nichts tun“ kosten würden.</p>
      <div class="hv-kacheln" data-k="hv-kacheln"></div>
      <div data-k="hv-saetze"></div>
      <div data-k="hv-chart"></div>
      <div class="ed-actions static"><button class="primary small" data-k="hv-schalter">…</button><button class="ghost small" data-k="hv-neu">↻ Neu rechnen</button><span class="dim small" data-k="hv-info"></span></div></section>
    <section class="card"><div class="card-head"><h3>🎛️ Spielwiese – was wäre, wenn …?</h3></div>
      <p class="dim small">Ändere dein Haus im Rechner und sieh sofort, was es kosten oder sparen würde. Nichts davon wird geschaltet.</p>
      <div class="hv-form" data-k="hv-sw-form"></div>
      <div class="ed-actions static"><select data-k="hv-sw-quelle"><option value="prognose">nächste 48 h (Prognose)</option><option value="verlauf">aufgezeichnete Tage</option></select>
        <select data-k="hv-sw-tage"><option value="7">7 Tage</option><option value="14" selected>14 Tage</option><option value="30">30 Tage</option><option value="90">90 Tage</option></select>
        <button class="primary small" data-k="hv-sw-los">▶ Durchrechnen</button><button class="ghost small" data-k="hv-sw-reset">zurücksetzen</button></div>
      <div data-k="hv-sw-erg"></div></section>
    <section class="card"><div class="card-head"><h3>📏 Wie steht mein Haus da?</h3></div>
      <p class="dim small">Deine Werte neben typischen Werten für Einfamilienhäuser in Deutschland – eingebaut, es werden keine Daten verschickt.</p>
      <div data-k="hv-rw"></div></section>
    <section class="card"><div class="card-head"><h3>🩺 Fehlerdiagnose</h3></div>
      <p class="dim small">Die Hauszentrale vergleicht jeden Tag mit dem, was sie über dein Haus gelernt hat, und meldet sich, wenn etwas aus dem Rahmen fällt. Mit „Passt so“ lernt sie, dass das bei dir normal ist, und wird bei dieser Prüfung etwas unempfindlicher.</p>
      <div data-k="hv-diag"></div></section>
    <section class="card"><div class="card-head"><h3>📜 Rezepte – Einstellungen als Vorlage</h3></div>
      <p class="dim small">Ein Rezept enthält nur Regel-Einstellungen – keine Passwörter, Adressen, Sensoren, Preise oder Anlagendaten. Vor dem Übernehmen siehst du jede Änderung und kannst einzelne abwählen; der alte Stand wird als Rezept zum Zurückholen angeboten.</p>
      <div data-k="hv-rz-liste"></div>
      <div class="hv-rz-eigen">
        <input data-k="hv-rz-name" placeholder="Name, z. B. „Winter mit Kamin“"><input data-k="hv-rz-text" placeholder="kurze Beschreibung (optional)">
        <button class="ghost small" data-k="hv-rz-export">⬇ Meine Einstellungen als Rezept</button>
        <label class="ghost small hv-datei">📂 Rezept öffnen<input type="file" accept=".json,application/json" data-k="hv-rz-datei" hidden></label>
      </div>
      <div data-k="hv-rz-vorschau"></div></section>
  </div>`;

export const HAUSVERSTAND_CSS = `
.hv-kacheln { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 10px; margin: 10px 0; }
.hv-kacheln .k { border-radius: 14px; padding: 10px 12px; background: var(--hz-flaeche, rgba(127,127,127,.06)); }
.hv-kacheln .k.hv-best { outline: 2px solid #14b8a6; }
.hv-kacheln .w { font-size: 22px; font-weight: 800; }
.hv-saetze { margin: 4px 0 8px; padding-left: 18px; }
.hv-saetze li { margin: 2px 0; }
.hv-chart { overflow-x: auto; }
.hv-chart svg { width: 100%; min-width: 640px; height: auto; display: block; }
.hv-leg { display: flex; flex-wrap: wrap; gap: 12px; font-size: 12px; color: var(--secondary-text-color); margin-top: 4px; }
.hv-leg i { display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 4px; vertical-align: -1px; }
.hv-form { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 8px 14px; margin: 8px 0; }
.hv-form label { display: flex; flex-direction: column; font-size: 13px; gap: 3px; }
.hv-form input { box-sizing: border-box; width: 100%; }
.hv-form .ist { font-size: 11.5px; color: var(--secondary-text-color); }
.hv-vgl { width: 100%; border-collapse: collapse; font-size: 13.5px; margin-top: 8px; }
.hv-vgl td, .hv-vgl th { padding: 5px 6px; border-bottom: 1px solid rgba(127,127,127,.15); text-align: right; }
.hv-vgl td:first-child, .hv-vgl th:first-child { text-align: left; }
.hv-gross { font-size: 20px; font-weight: 800; margin: 8px 0 2px; }
.hv-rw { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 10px; }
.hv-rw .k { border-radius: 14px; padding: 10px 12px; background: var(--hz-flaeche, rgba(127,127,127,.06)); border-left: 5px solid #9ca3af; }
.hv-rw .k.gut { border-left-color: #2e9d57; } .hv-rw .k.mittel { border-left-color: #f0a020; } .hv-rw .k.schlecht { border-left-color: #d0453c; }
.hv-rw .w { font-size: 20px; font-weight: 800; margin: 2px 0; }
.hv-rw .tipp { margin-top: 6px; font-size: 13px; background: rgba(240,160,32,.12); border-radius: 8px; padding: 5px 8px; }
.hv-fund { border-radius: 12px; padding: 10px 12px; margin: 8px 0; background: rgba(240,160,32,.12); }
.hv-fund.warnung { background: rgba(208,69,60,.12); }
.hv-rz { display: flex; gap: 10px; align-items: center; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid rgba(127,127,127,.15); }
.hv-rz-eigen { display: flex; flex-wrap: wrap; gap: 8px; margin: 12px 0 6px; align-items: center; }
.hv-rz-eigen input { flex: 1 1 180px; }
.hv-datei { cursor: pointer; border: 1px solid rgba(127,127,127,.35); border-radius: 8px; padding: 4px 10px; }
.hv-aend { width: 100%; border-collapse: collapse; font-size: 13.5px; margin: 6px 0; }
.hv-aend td { padding: 4px 6px; border-bottom: 1px solid rgba(127,127,127,.15); }
`;

const SPIEL = [
  ["speicher_kwh", "Hausspeicher", "kWh", 0.5],
  ["miner_kw", "Miner (Volllast zusammen)", "kW", 0.1],
  ["wp_kw", "Wärmepumpe (elektrisch)", "kW", 0.1],
  ["puffer_liter", "Puffer", "Liter", 50],
  ["puffer_max_t", "Puffer bis höchstens", "°C", 1],
  ["pv_faktor", "PV-Anlage (1 = wie jetzt, 1,5 = 50 % größer)", "×", 0.1],
  ["oel_kwh", "Wärme aus Öl/Kamin kostet", "ct/kWh", 0.5],
  ["preis_fest", "Fester Strompreis statt Börse (leer = wie jetzt)", "ct/kWh", 0.5],
];

export function installHausverstand(cls, h) {
  const { fmt, escapeHtml } = h;
  const esc = escapeHtml;
  const P = cls.prototype;
  const eur = (v) => (v == null ? "–" : `${fmt(v, 2)} €`);
  const ws = (self, d) => self._hass.callWS({ type: "s21_heizung/hausverstand", ...d });
  const fehler = (box, e) => { if (box) box.innerHTML = `<p class="bad-line">${esc(e.message || e)}</p>`; };
  const herunterladen = (self, obj, name) => {
    const blob = new Blob([JSON.stringify(obj, null, 2)], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = name;
    self.shadowRoot.appendChild(a);
    a.click();
    a.remove();
  };

  P._hvZeigen = async function () {
    if (!this._hvVerdrahtet) {
      this._hvVerdrahtet = true;
      this.$("hv-neu").addEventListener("click", () => this._hvPlan("rechnen"));
      this.$("hv-schalter").addEventListener("click", () => this._hvSchalten());
      this.$("hv-sw-los").addEventListener("click", () => this._hvSpiel());
      this.$("hv-sw-reset").addEventListener("click", () => this._hvSpielForm(true));
      this.$("hv-rz-export").addEventListener("click", () => this._hvRezeptExport());
      this.$("hv-rz-datei").addEventListener("change", (e) => this._hvRezeptDatei(e.target.files && e.target.files[0]));
    }
    await this._hvPlan("plan");
    this._hvSpielForm(false);
    this._hvRichtwerte();
    this._hvDiagnose();
    this._hvRezepte();
  };

  // ------------------------------------------------------------ 56 · Plan
  P._hvPlan = async function (aktion, extra) {
    const info = this.$("hv-info");
    if (info) info.textContent = aktion === "rechnen" ? "rechnet …" : "";
    let r;
    try { r = await ws(this, { aktion, ...(extra || {}) }); } catch (e) { fehler(this.$("hv-kacheln"), e); return; }
    this._hvDaten = r;
    if (info) info.textContent = r.zeit ? `gerechnet ${new Date(r.zeit * 1000).toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" })}` : "";
    const admin = !this._hass.user || this._hass.user.is_admin;
    const sch = this.$("hv-schalter");
    sch.textContent = r.steuert ? "⏸ Nur noch vergleichen" : "▶ Hausverstand steuern lassen";
    sch.className = r.steuert ? "ghost small" : "primary small";
    sch.disabled = !admin || !r.aktiv;
    const badge = this.$("hv-badge");
    badge.textContent = !r.aktiv ? "aus" : r.steuert ? "steuert" : "vergleicht";
    badge.className = `badge ${r.steuert ? "ok" : ""}`;
    const box = this.$("hv-kacheln");
    if (!r.aktiv) { box.innerHTML = `<p class="dim">Der Hausverstand ist in den Einstellungen ausgeschaltet (⚙ › Strom & Speicher › Hausverstand).</p>`; this.$("hv-chart").innerHTML = ""; this.$("hv-saetze").innerHTML = ""; return; }
    if (!r.plan || !r.plan.length) { box.innerHTML = `<p class="dim">Noch kein Plan – es fehlen Preise oder Prognose. Er wird alle 15 Minuten neu gerechnet.</p>`; return; }
    const v = r.vergleich || {};
    const k = v.kosten || {}, hh = v.heute || {}, oel = v.oel_kwh || {}, netz = v.netz_kwh || {};
    const best = Math.min(k.hausverstand, k.bisher, k.nichts);
    const kachel = (key, titel, sub) => `<div class="k ${k[key] === best ? "hv-best" : ""}"><span class="dim small">${titel}</span><div class="w">${eur(k[key])}</div>
      <div class="small">heute ${eur(hh[key])} · Netz ${fmt(netz[key], 1)} kWh${oel[key] > 0.5 ? ` · Öl/Kamin ${fmt(oel[key], 0)} kWh` : ""}</div><div class="dim small">${sub}</div></div>`;
    box.innerHTML = kachel("hausverstand", "🧠 Hausverstand (48 h)", "gemeinsamer Plan")
      + kachel("bisher", "⚙️ bisherige Regelung", "Energieplan + Fahrplan je für sich")
      + kachel("nichts", "💤 nichts tun", "Speicher nur Eigenverbrauch, Miner aus")
      + `<div class="k"><span class="dim small">Vorteil gegenüber bisher</span><div class="w" style="color:${v.vorteil_eur > 0.05 ? "#2e9d57" : "inherit"}">${v.vorteil_eur > 0 ? "+" : ""}${eur(v.vorteil_eur)}</div><div class="dim small">${v.vorteil_eur > 0.05 ? `grob hochgerechnet ≈ ${fmt(v.vorteil_eur / 2 * 365, 0)} € im Jahr` : "die bisherige Regelung liegt gleichauf"}</div></div>`;
    const s = r.saetze || [];
    this.$("hv-saetze").innerHTML = s.length ? `<ul class="hv-saetze">${s.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>` : "";
    this.$("hv-chart").innerHTML = this._hvChart(r);
  };

  P._hvChart = function (r) {
    const st = r.plan;
    const W = 960, H = 230, L = 34, R = 34, T = 10, B = 58;
    const n = st.length, bw = (W - L - R) / n;
    const pmax = Math.max(0.05, ...st.map((x) => x.preis));
    const tmin = Math.min(...st.map((x) => x.puffer_t)), tmax = Math.max(tmin + 5, ...st.map((x) => x.puffer_t));
    const ph = H - T - B;
    const farbe = { laden: "#3b82f6", halten: "#a855f7", normal: "#9ca3af" };
    let out = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Plan der nächsten 48 Stunden">`;
    st.forEach((x, i) => {
      const hgt = (x.preis / pmax) * ph;
      out += `<rect x="${L + i * bw + 1}" y="${T + ph - hgt}" width="${bw - 2}" height="${hgt}" fill="${farbe[x.akku] || "#9ca3af"}" opacity=".55"><title>${x.t.slice(11, 16)} · ${fmt(x.preis * 100, 1)} ct · Speicher ${x.akku}${x.soc_pct != null ? ` → ${x.soc_pct} %` : ""} · Miner ${fmt(x.miner_kw, 1)} kW${x.wp ? " · WP an" : ""} · Puffer ${fmt(x.puffer_t, 0)} °C</title></rect>`;
      if (x.miner_anteil > 0) out += `<rect x="${L + i * bw + 1}" y="${H - B + 6}" width="${bw - 2}" height="${8 * x.miner_anteil + 2}" fill="#f0a020" />`;
      if (x.wp) out += `<rect x="${L + i * bw + 1}" y="${H - B + 20}" width="${bw - 2}" height="8" fill="#14b8a6" />`;
      if (x.oel > 0.05) out += `<rect x="${L + i * bw + 1}" y="${H - B + 32}" width="${bw - 2}" height="8" fill="#d0453c" />`;
      const t = new Date(x.t);
      if (t.getHours() % 6 === 0) out += `<text x="${L + i * bw}" y="${H - 6}" font-size="11" fill="currentColor" opacity=".7">${t.getHours() === 0 ? t.toLocaleDateString("de-DE", { weekday: "short" }) : t.getHours() + " h"}</text>`;
    });
    const linie = (f, c) => `<polyline fill="none" stroke="${c}" stroke-width="2" points="${st.map((x, i) => `${L + i * bw + bw / 2},${f(x)}`).join(" ")}"/>`;
    if (st[0].soc_pct != null) out += linie((x) => T + ph - (x.soc_pct / 100) * ph, "#2563eb");
    out += linie((x) => T + ph - ((x.puffer_t - tmin) / (tmax - tmin)) * ph, "#e11d48");
    out += `<text x="2" y="${T + 10}" font-size="11" fill="currentColor" opacity=".7">${fmt(pmax * 100, 0)} ct</text>`;
    out += `<text x="${W - R + 2}" y="${T + 10}" font-size="11" fill="#e11d48">${fmt(tmax, 0)}°</text><text x="${W - R + 2}" y="${T + ph}" font-size="11" fill="#e11d48">${fmt(tmin, 0)}°</text>`;
    out += `<text x="2" y="${H - B + 14}" font-size="10" fill="currentColor" opacity=".7">Miner</text><text x="2" y="${H - B + 28}" font-size="10" fill="currentColor" opacity=".7">WP</text><text x="2" y="${H - B + 40}" font-size="10" fill="currentColor" opacity=".7">Öl</text>`;
    out += `</svg><div class="hv-leg"><span><i style="background:#9ca3af"></i>Strompreis · Speicher normal</span><span><i style="background:#3b82f6"></i>laden</span><span><i style="background:#a855f7"></i>halten</span><span><i style="background:#2563eb"></i>Speicher %</span><span><i style="background:#e11d48"></i>Puffer °C</span><span><i style="background:#f0a020"></i>Miner</span><span><i style="background:#14b8a6"></i>Wärmepumpe</span><span><i style="background:#d0453c"></i>Öl/Kamin nötig</span></div>`;
    return `<div class="hv-chart">${out}</div>`;
  };

  P._hvSchalten = async function () {
    const an = !(this._hvDaten && this._hvDaten.steuert);
    if (an && !confirm("Der Hausverstand übernimmt dann Speicher (laden/halten/normal) und die Miner-Leistung. Handbetrieb, Notaus und alle Sicherheitsgrenzen bleiben vorrangig. Einschalten?")) return;
    await this._hvPlan("steuern", { an });
  };

  // ------------------------------------------------------------ 57 · Spielwiese
  P._hvSpielForm = function (reset) {
    const box = this.$("hv-sw-form");
    if (!box) return;
    if (box.dataset.fertig && !reset) return;
    box.dataset.fertig = "1";
    const haus = (this._hvDaten && this._hvDaten.haus) || {};
    const ist = { speicher_kwh: haus.speicher_kwh, miner_kw: haus.miner_kw, wp_kw: haus.wp_kw, oel_kwh: haus.oel_ct, pv_faktor: 1 };
    box.innerHTML = SPIEL.map(([k, l, e, st]) => `<label>${esc(l)}<input type="number" step="${st}" data-hvs="${k}" placeholder="${ist[k] != null ? fmt(ist[k], st < 1 ? 1 : 0) : "wie jetzt"}"><span class="ist">${e}${ist[k] != null ? ` · jetzt ${fmt(ist[k], st < 1 ? 1 : 0)}` : ""}</span></label>`).join("");
    if (reset) this.$("hv-sw-erg").innerHTML = "";
  };

  P._hvSpiel = async function () {
    const aend = {};
    this.$("hv-sw-form").querySelectorAll("[data-hvs]").forEach((i) => {
      if (i.value === "") return;
      let v = Number(String(i.value).replace(",", "."));
      if (!isFinite(v)) return;
      if (i.dataset.hvs === "oel_kwh" || i.dataset.hvs === "preis_fest") v /= 100;
      aend[i.dataset.hvs] = v;
    });
    const box = this.$("hv-sw-erg");
    if (!Object.keys(aend).length) { box.innerHTML = `<p class="dim">Trag oben mindestens einen Wert ein, den du ausprobieren willst.</p>`; return; }
    const lang = this.$("hv-sw-quelle").value === "verlauf" && Number(this.$("hv-sw-tage").value) > 14;
    box.innerHTML = `<p class="dim">rechnet …${lang ? " (lange Zeiträume können auf kleiner Hardware eine Minute dauern)" : ""}</p>`;
    let r;
    try { r = await ws(this, { aktion: "spielwiese", aenderung: aend, quelle: this.$("hv-sw-quelle").value, tage: Number(this.$("hv-sw-tage").value) }); } catch (e) { fehler(box, e); return; }
    if (!r.ok) { box.innerHTML = `<p class="dim">${esc(r.grund)}</p>`; return; }
    const z = (k, d = 1, e = "kWh") => `<tr><td>${{ netz_kwh: "Strom aus dem Netz", einsp_kwh: "eingespeist", oel_kwh: "Wärme aus Öl/Kamin", miner_kwh: "Strom in den Minern" }[k]}</td><td>${fmt(r.jetzt[k], d)} ${e}</td><td>${fmt(r.neu[k], d)} ${e}</td></tr>`;
    const gut = r.diff_eur > 0;
    box.innerHTML = `<div class="hv-gross" style="color:${gut ? "#2e9d57" : r.diff_eur < 0 ? "#d0453c" : "inherit"}">${gut ? "spart" : r.diff_eur < 0 ? "kostet mehr:" : "kein Unterschied"} ${r.diff_eur ? eur(Math.abs(r.diff_eur)) : ""}</div>
      <div class="dim">in ${r.quelle === "verlauf" ? `${fmt(r.tage, 0)} aufgezeichneten Tagen` : "den nächsten 48 Stunden"}${r.diff_eur ? ` · hochgerechnet ≈ ${fmt(Math.abs(r.jahr_eur), 0)} € im Jahr` : ""}</div>
      <table class="hv-vgl"><tr><th></th><th>wie jetzt</th><th>mit Änderung</th></tr><tr><td>Kosten</td><td>${eur(r.jetzt.eur)}</td><td>${eur(r.neu.eur)}</td></tr>${z("netz_kwh")}${z("einsp_kwh")}${z("oel_kwh")}${z("miner_kwh")}</table>
      <p class="dim small">Beide Varianten sind mit dem Hausverstand optimal gefahren. ${r.quelle === "verlauf" ? "Wärmebedarf aus dem gelernten Hausmodell, Strom/PV/Preise wie aufgezeichnet." : "Hochrechnung aufs Jahr aus 2 Tagen ist grob – für Kaufentscheidungen lieber „aufgezeichnete Tage“ nehmen."} Anschaffungskosten sind nicht eingerechnet.</p>`;
  };

  // ------------------------------------------------------------ 60 · Richtwerte
  P._hvRichtwerte = async function () {
    const box = this.$("hv-rw");
    let r;
    try { r = await ws(this, { aktion: "richtwerte" }); } catch (e) { fehler(box, e); return; }
    const w = r.werte || [];
    if (!w.length) { box.innerHTML = `<p class="dim">Noch zu wenig aufgezeichnet – nach ein bis zwei Wochen stehen hier deine Werte.</p>`; return; }
    const ampel = { gut: "🟢", mittel: "🟡", schlecht: "🔴", info: "ℹ️" };
    box.innerHTML = `<div class="hv-rw">${w.map((x) => `<div class="k ${x.stufe}"><span class="dim small">${ampel[x.stufe] || ""} ${esc(x.name)}</span><div class="w">${fmt(x.wert, x.wert < 30 && x.wert % 1 ? 1 : 0)} <span class="small">${esc(x.einheit)}</span></div><div class="dim small">${esc(x.richtwert)}</div>${x.tipp ? `<div class="tipp">💡 ${esc(x.tipp)}</div>` : ""}</div>`).join("")}</div>
      <p class="dim small">Grundlage: ${r.tage} aufgezeichnete Tage. Werte schwanken mit Jahreszeit und Wetter.</p>`;
  };

  // ------------------------------------------------------------ 62 · Diagnose
  P._hvDiagnose = async function (r) {
    const box = this.$("hv-diag");
    if (!r) {
      try { r = await ws(this, { aktion: "diagnose" }); } catch (e) { fehler(box, e); return; }
    }
    const ids = new Set();
    const alle = [...(r.funde || []), ...(r.jetzt || [])].filter((f) => !ids.has(f.id) && ids.add(f.id));
    const admin = !this._hass.user || this._hass.user.is_admin;
    box.innerHTML = alle.length
      ? alle.map((f) => `<div class="hv-fund ${f.stufe}"><b>${esc(f.titel)}</b><div class="small">${esc(f.text)}</div><div class="small"><b>Prüfen:</b> ${esc(f.pruefen)}</div>${admin ? `<div class="ed-actions static"><button class="ghost small" data-hvd="${esc(f.id)}">👍 Passt so – ist bei mir normal</button></div>` : ""}</div>`).join("")
      : `<p>✅ Nichts Auffälliges – dein Haus verhält sich so, wie es gelernt wurde.</p>`;
    box.querySelectorAll("[data-hvd]").forEach((b) => b.addEventListener("click", async () => {
      try { this._hvDiagnose({ ...(await ws(this, { aktion: "diag_passt", ziel: b.dataset.hvd })), jetzt: [] }); } catch (e) { alert(e.message || e); }
    }));
  };

  // ------------------------------------------------------------ 61 · Rezepte
  P._hvRezepte = async function () {
    const box = this.$("hv-rz-liste");
    let r;
    try { r = await ws(this, { aktion: "rezepte" }); } catch (e) { fehler(box, e); return; }
    this._hvEingebaut = r.eingebaut || [];
    box.innerHTML = this._hvEingebaut.map((x, i) => `<div class="hv-rz"><div><b>${esc(x.name)}</b><div class="dim small">${esc(x.beschreibung)}</div></div><button class="ghost small" data-hvr="${i}">ansehen</button></div>`).join("");
    box.querySelectorAll("[data-hvr]").forEach((b) => b.addEventListener("click", () => this._hvRezeptPruefen(this._hvEingebaut[Number(b.dataset.hvr)])));
  };

  P._hvRezeptExport = async function () {
    try {
      const r = await ws(this, { aktion: "rezept_export", name: this.$("hv-rz-name").value, beschreibung: this.$("hv-rz-text").value });
      herunterladen(this, r, `rezept_${(r.name || "hauszentrale").replace(/[^\wäöüÄÖÜß-]+/g, "_").toLowerCase()}.json`);
    } catch (e) { alert(e.message || e); }
  };

  P._hvRezeptDatei = function (datei) {
    if (!datei) return;
    const leser = new FileReader();
    leser.onload = () => this._hvRezeptPruefen(String(leser.result || ""));
    leser.readAsText(datei);
    this.$("hv-rz-datei").value = "";
  };

  P._hvRezeptPruefen = async function (rezept) {
    const box = this.$("hv-rz-vorschau");
    let r;
    try { r = await ws(this, { aktion: "rezept_pruefen", rezept }); } catch (e) { fehler(box, e); return; }
    if (!r.ok) { box.innerHTML = `<p class="bad-line">${esc(r.grund)}</p>`; return; }
    const lab = (k) => (this._hvLabel ? this._hvLabel(k) : k);
    const wert = (v, k) => (this._hvIstBool && this._hvIstBool(k) ? (Number(v) ? "an" : "aus") : typeof v === "number" ? fmt(v, v % 1 ? 2 : 0) : esc(String(v)));
    const admin = !this._hass.user || this._hass.user.is_admin;
    if (!r.aenderungen.length) { box.innerHTML = `<p>„${esc(r.name)}“: deine Einstellungen entsprechen schon diesem Rezept.</p>`; return; }
    box.innerHTML = `<h4>„${esc(r.name)}“ würde ${r.aenderungen.length} Einstellung${r.aenderungen.length === 1 ? "" : "en"} ändern</h4>${r.beschreibung ? `<p class="dim small">${esc(r.beschreibung)}</p>` : ""}
      <table class="hv-aend">${r.aenderungen.map((a) => `<tr><td><input type="checkbox" checked data-hvk="${esc(a.key)}"></td><td>${esc(lab(a.key))}</td><td class="dim">${wert(a.alt, a.key)}</td><td>→ <b>${wert(a.neu, a.key)}</b></td></tr>`).join("")}</table>
      ${r.ignoriert.length ? `<p class="dim small">Übersprungen (nicht erlaubt oder unbekannt): ${r.ignoriert.map(esc).join(", ")}</p>` : ""}
      ${admin ? `<div class="ed-actions static"><button class="primary small" data-k="hv-rz-ok">✓ Ausgewählte übernehmen</button><button class="ghost small" data-k="hv-rz-ab">abbrechen</button></div>` : `<p class="dim small">Nur Admins können Rezepte übernehmen.</p>`}`;
    const ab = this.$("hv-rz-ab");
    if (ab) ab.addEventListener("click", () => { box.innerHTML = ""; });
    const ok = this.$("hv-rz-ok");
    if (ok) ok.addEventListener("click", async () => {
      const keys = [...box.querySelectorAll("[data-hvk]")].filter((c) => c.checked).map((c) => c.dataset.hvk);
      if (!keys.length) return;
      try {
        const e = await ws(this, { aktion: "rezept_anwenden", rezept, keys });
        box.innerHTML = `<p>✓ ${e.uebernommen} Einstellung${e.uebernommen === 1 ? "" : "en"} übernommen.</p><div class="ed-actions static"><button class="ghost small" data-k="hv-rz-zurueck">⬇ Vorherigen Stand als Rezept sichern</button></div>`;
        this._hvRueck = e.rueckgaengig;
        this.$("hv-rz-zurueck").addEventListener("click", () => herunterladen(this, this._hvRueck, "rezept_vorher.json"));
        if (this._loadConfig) this._loadConfig();
        this._hvPlan("plan");
      } catch (e) { alert(e.message || e); }
    });
  };
}
