/* Seite „📋 Logbuch“: Testprotokoll, Ereignis-Zeitleiste, Lern-Bericht und Fehlerbericht. Präfix lb-. */

export const LOGBUCH_NAV = `<button data-view="logbuch">📋 Logbuch</button>`;

export const LOGBUCH_HTML = `
  <div class="view" data-view="logbuch">
    <section class="card"><div class="card-head"><h3>🧪 Testprotokoll</h3><span class="badge" data-k="lb-test-badge">–</span></div>
      <p class="dim small">Funktionen, die an echter Technik noch bestätigt werden sollten. „Zuletzt ausgelöst“ trägt die Hauszentrale selbst ein – du hakst ab, ob es wirklich geklappt hat.</p>
      <div data-k="lb-test"></div></section>
    <section class="card"><div class="card-head"><h3>🕒 Was hat die Hauszentrale gemacht?</h3>
      <span class="g"><select data-k="lb-zeit"><option value="6">6 h</option><option value="24" selected>24 h</option><option value="72">3 Tage</option><option value="168">7 Tage</option></select>
      <select data-k="lb-art"><option value="">alles</option><option value="schalten">geschaltet</option><option value="energie">Speicher &amp; Energie</option><option value="heizung">Heizung &amp; Räume</option><option value="haushalt">Haushaltsgeräte</option><option value="push">Push-Nachrichten</option><option value="sicherheit">Sicherheit</option><option value="wetter">Wetter</option><option value="system">System</option></select></span></div>
      <div data-k="lb-zl"></div></section>
    <section class="card"><div class="card-head"><h3>🧠 Was die Hauszentrale gelernt hat</h3></div><div data-k="lb-lern"></div></section>
    <section class="card"><div class="card-head"><h3>🐞 Fehlerbericht</h3></div>
      <p class="dim">Packt Version, Einstellungen, Sensor-Zuordnung, Selbsttest, Fehlerprotokoll, Zeitleiste der letzten 48 h und das Testprotokoll in eine Datei – <b>ohne</b> Passwörter, Tokens, Seriennummern und Adressen. Die Datei kannst du zur Fehlersuche weitergeben.</p>
      <div class="ed-actions static"><button class="primary small" data-k="lb-fb">⬇ Fehlerbericht herunterladen</button><span class="dim small" data-k="lb-fb-info"></span></div></section>
  </div>`;

export const LOGBUCH_CSS = `
.lb-tab { width: 100%; border-collapse: collapse; font-size: 13.5px; }
.lb-tab td, .lb-tab th { padding: 6px; border-bottom: 1px solid rgba(127,127,127,.15); text-align: left; vertical-align: top; }
.lb-tab .lb-st button { padding: 3px 8px; margin-right: 3px; }
.lb-tab .lb-st button.an-ok { background: rgba(46,157,87,.2); border-color: #2e9d57; }
.lb-tab .lb-st button.an-fehler { background: rgba(208,69,60,.18); border-color: #d0453c; }
.lb-tab input { width: 100%; box-sizing: border-box; }
.lb-zl { list-style: none; margin: 0; padding: 0; }
.lb-zl li { display: grid; grid-template-columns: 58px 26px 1fr; gap: 6px; padding: 6px 0; border-bottom: 1px solid rgba(127,127,127,.12); font-size: 13.5px; }
.lb-zl .z { color: var(--secondary-text-color); font-variant-numeric: tabular-nums; }
.lb-zl small { display: block; color: var(--secondary-text-color); }
.lb-tag { margin: 10px 0 2px; font-weight: 700; font-size: 13px; color: var(--secondary-text-color); }
.lb-lern { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 10px; }
.lb-lern div.k { border-radius: 14px; padding: 10px 12px; background: var(--hz-flaeche, rgba(127,127,127,.06)); }
.lb-lern .w { font-size: 20px; font-weight: 800; margin: 2px 0 4px; }
.lb-lern .tipp { margin-top: 6px; font-size: 13px; background: rgba(240,160,32,.12); border-radius: 8px; padding: 5px 8px; }
.lb-sicher { height: 4px; border-radius: 2px; background: rgba(127,127,127,.18); margin-top: 6px; overflow: hidden; }
.lb-sicher i { display: block; height: 100%; background: #14b8a6; }
`;

const ICON = { schalten: "🔘", energie: "🔋", heizung: "🌡️", haushalt: "🧺", push: "📲", sicherheit: "🛡️", wetter: "🌦️", system: "⚙️" };

export function installLogbuch(cls, h) {
  const { fmt, escapeHtml } = h;
  const esc = escapeHtml;
  const P = cls.prototype;
  const zeit = (t) => new Date(t * 1000).toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" });
  const tagTxt = (t) => {
    const d = new Date(t * 1000), heute = new Date();
    const gestern = new Date(Date.now() - 864e5);
    if (d.toDateString() === heute.toDateString()) return "Heute";
    if (d.toDateString() === gestern.toDateString()) return "Gestern";
    return d.toLocaleDateString("de-DE", { weekday: "long", day: "2-digit", month: "2-digit" });
  };
  const vor = (t) => {
    if (!t) return "noch nie";
    const s = Date.now() / 1000 - t;
    if (s < 3600) return `vor ${Math.max(1, Math.round(s / 60))} min`;
    if (s < 86400) return `vor ${Math.round(s / 3600)} h`;
    return `vor ${Math.round(s / 86400)} Tagen`;
  };

  P._lbZeigen = async function () {
    if (!this._lbVerdrahtet) {
      this._lbVerdrahtet = true;
      ["lb-zeit", "lb-art"].forEach((k) => this.$(k) && this.$(k).addEventListener("change", () => this._lbZeitleiste()));
      this.$("lb-fb") && this.$("lb-fb").addEventListener("click", () => this._lbFehlerbericht());
    }
    this._lbTest();
    this._lbZeitleiste();
    this._lbLern();
  };

  P._lbTest = async function (r) {
    const box = this.$("lb-test");
    if (!box) return;
    if (!r) {
      try { r = await this._hass.callWS({ type: "s21_heizung/ereignisse", aktion: "test" }); } catch (e) { box.innerHTML = `<p class="bad-line">${esc(e.message || e)}</p>`; return; }
    }
    this.$("lb-test-badge").textContent = `${r.ok} ✓ · ${r.fehler} ✗ · ${r.gesamt - r.ok - r.fehler} offen`;
    this.$("lb-test-badge").className = `badge ${r.fehler ? "warn" : r.ok === r.gesamt ? "ok" : ""}`;
    const admin = !this._hass.user || this._hass.user.is_admin;
    box.innerHTML = `<table class="lb-tab"><tr><th>Funktion</th><th>zuletzt ausgelöst</th><th>klappt?</th><th>Notiz</th></tr>
      ${r.zeilen.map((z) => `<tr data-lbk="${esc(z.key)}"><td><b>${esc(z.name)}</b><br><span class="dim small">${esc(z.wie)}</span></td>
        <td>${z.zuletzt ? `<span title="${esc(new Date(z.zuletzt * 1000).toLocaleString("de-DE"))}">${vor(z.zuletzt)}</span>` : `<span class="dim">noch nie</span>`}</td>
        <td class="lb-st">${admin ? `<button class="ghost small ${z.status === "ok" ? "an-ok" : ""}" data-lbs="ok" title="klappt">✓</button><button class="ghost small ${z.status === "fehler" ? "an-fehler" : ""}" data-lbs="fehler" title="klappt nicht">✗</button>` : z.status === "ok" ? "✓" : z.status === "fehler" ? "✗" : "–"}</td>
        <td>${admin ? `<input data-lbn value="${esc(z.notiz || "")}" placeholder="z. B. was nicht ging">` : esc(z.notiz || "")}</td></tr>`).join("")}</table>`;
    const senden = async (key, daten) => {
      try {
        const neu = await this._hass.callWS({ type: "s21_heizung/ereignisse", aktion: "test_setzen", schluessel: key, ...daten });
        this._lbTest(neu);
      } catch (e) { alert(e.message || e); }
    };
    box.querySelectorAll("[data-lbs]").forEach((b) => b.addEventListener("click", () => {
      const tr = b.closest("tr");
      const aktiv = b.classList.contains("an-ok") || b.classList.contains("an-fehler");
      senden(tr.dataset.lbk, { status: aktiv ? "" : b.dataset.lbs });
    }));
    box.querySelectorAll("[data-lbn]").forEach((i) => i.addEventListener("change", () => senden(i.closest("tr").dataset.lbk, { notiz: i.value })));
  };

  P._lbZeitleiste = async function () {
    const box = this.$("lb-zl");
    if (!box) return;
    let r;
    try {
      r = await this._hass.callWS({ type: "s21_heizung/ereignisse", aktion: "liste", stunden: Number(this.$("lb-zeit").value), ...(this.$("lb-art").value ? { art: this.$("lb-art").value } : {}) });
    } catch (e) { box.innerHTML = `<p class="bad-line">${esc(e.message || e)}</p>`; return; }
    const e = r.eintraege || [];
    if (!e.length) { box.innerHTML = `<p class="dim">In diesem Zeitraum hat die Hauszentrale nichts geschaltet oder gemeldet.</p>`; return; }
    let tag = "";
    box.innerHTML = `<ul class="lb-zl">${e.slice(0, 400).map((x) => {
      const t = tagTxt(x.t2);
      const kopf = t !== tag ? `</ul><div class="lb-tag">${esc(t)}</div><ul class="lb-zl">` : "";
      tag = t;
      return `${kopf}<li><span class="z">${zeit(x.t2)}</span><span>${ICON[x.art] || "•"}</span><div>${esc(x.text)}${x.n > 1 ? ` <span class="dim small">(${x.n}×, seit ${zeit(x.t)})</span>` : ""}${x.grund ? `<small>${esc(x.grund)}</small>` : ""}</div></li>`;
    }).join("")}</ul>${e.length > 400 ? `<p class="dim small">… und ${e.length - 400} ältere</p>` : ""}`;
  };

  P._lbLern = async function () {
    const box = this.$("lb-lern");
    if (!box) return;
    let r;
    try { r = await this._hass.callWS({ type: "s21_heizung/ereignisse", aktion: "lernbericht" }); } catch (e) { box.innerHTML = `<p class="bad-line">${esc(e.message || e)}</p>`; return; }
    const p = r.punkte || [];
    if (!p.length) { box.innerHTML = `<p class="dim">Noch zu wenig gelernt – nach ein paar Tagen steht hier, was die Hauszentrale über dein Haus weiß.</p>`; return; }
    box.innerHTML = `<div class="lb-lern">${p.map((x) => `<div class="k"><span class="dim small">${esc(x.bereich)} · ${esc(x.titel)}</span><div class="w">${esc(x.wert)}</div><div class="small">${esc(x.text)}</div>${x.tipp ? `<div class="tipp">💡 ${esc(x.tipp)}</div>` : ""}<div class="lb-sicher" title="wie belastbar: ${Math.round(x.sicher * 100)} %"><i style="width:${Math.round(x.sicher * 100)}%"></i></div></div>`).join("")}</div>
      <p class="dim small">Der Balken unter jedem Wert zeigt, wie belastbar er schon ist (wie viele Tage/Messungen).</p>`;
  };

  P._lbFehlerbericht = async function () {
    const info = this.$("lb-fb-info");
    info.textContent = "wird erstellt …";
    try {
      const r = await this._hass.callWS({ type: "s21_heizung/ereignisse", aktion: "fehlerbericht" });
      const blob = new Blob([JSON.stringify(r, null, 2)], { type: "application/json" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `hauszentrale_fehlerbericht_${r.version}_${new Date().toISOString().slice(0, 16).replace(/[:T]/g, "-")}.json`;
      this.shadowRoot.appendChild(a);
      a.click();
      a.remove();
      info.textContent = `✓ heruntergeladen (${fmt(blob.size / 1024, 0)} kB)`;
    } catch (e) {
      info.textContent = "✗ " + (e.message || e);
    }
  };
}
