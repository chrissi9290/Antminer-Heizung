/* Seite „🔋 Speicher“: Wechselrichter und Batterien als Bild, Steuerung, Plan der nächsten Stunden und Einrichtung
   (Hersteller wählen, Verbindung testen, Probelauf). */

export const SP_NAV = `<button data-view="speicher">🔋 Speicher</button>`;

export const SP_HTML = `
  <div class="view" data-view="speicher">
    <section class="card spk-bild">
      <div class="card-head"><h3>🔋 Wechselrichter & Speicher</h3><span class="badge" data-k="spk-badge">–</span></div>
      <div data-k="spk-svg"></div>
      <div class="spk-status" data-k="spk-status"></div>
    </section>
    <div class="grid two">
      <section class="card"><div class="card-head"><h3>🎛️ Steuerung</h3><span class="badge" data-k="spk-sbadge">–</span></div><div data-k="spk-steuer"></div></section>
      <section class="card"><div class="card-head"><h3>📅 Die nächsten 24 Stunden</h3></div><div data-k="spk-plan"><p class="dim small">lädt …</p></div></section>
    </div>
    <div class="grid two">
      <section class="card"><div class="card-head"><h3>⛈️ Notstrom-Reserve</h3><span class="badge" data-k="spk-nbadge">–</span></div><div data-k="spk-not"></div></section>
      <section class="card"><div class="card-head"><h3>💡 Lohnt sich ein größerer Speicher?</h3></div><div data-k="spk-rech"></div></section>
    </div>
    <section class="card"><div class="card-head"><h3>⚡ Wenn der Strom ausfällt</h3><span class="badge" data-k="spk-fbadge">–</span></div><div data-k="spk-ausfall"></div></section>
    <section class="card" data-k="spk-autobox" hidden><div class="card-head"><h3>🔁 Auto als Speicher</h3><span class="badge" data-k="spk-abadge">–</span></div><div data-k="spk-auto"></div></section>
    <section class="card"><div class="card-head"><h3>⚙️ Einrichtung: welcher Wechselrichter, welcher Speicher?</h3><button class="ghost small" data-spneu>＋ hinzufügen</button></div>
      <div data-k="spk-liste"></div><div data-k="spk-form"></div>
    </section>
  </div>`;

export const SP_CSS = `
.spk-bild svg { width: 100%; height: auto; display: block; max-height: 440px; }
.spk-bild text { font-family: inherit; }
.spk-ln { fill: none; stroke: rgba(127,127,127,.35); stroke-width: 7; stroke-linecap: round; }
.spk-fl { fill: none; stroke-width: 3.5; stroke-linecap: round; stroke-dasharray: 3 15; opacity: 0; }
.spk-fl.an { opacity: 1; animation: spfl .9s linear infinite; }
.spk-fl.an.zur { animation-direction: reverse; }
@keyframes spfl { to { stroke-dashoffset: -18; } }
.spk-wr { fill: var(--card-background-color, #fff); stroke: rgba(127,127,127,.45); stroke-width: 2; }
.spk-disp { fill: #101418; }
.spk-t { fill: var(--primary-text-color); font-size: 15px; font-weight: 600; }
.spk-s { fill: var(--secondary-text-color); font-size: 12.5px; }
.spk-b { font-size: 26px; font-weight: 700; fill: var(--primary-text-color); }
.spk-status { display: flex; flex-wrap: wrap; gap: 8px 18px; font-size: 13.5px; margin-top: 6px; }
.spk-status b { font-size: 15px; }
.spk-btns { display: flex; flex-wrap: wrap; gap: 6px; margin: 6px 0; }
.spk-btns button { padding: 9px 13px; border-radius: 12px; border: 1px solid var(--divider-color, #ccc); background: transparent; color: var(--primary-text-color); font: inherit; font-size: 14px; cursor: pointer; }
.spk-btns button.sel { background: var(--primary-color, #f08a24); border-color: var(--primary-color, #f08a24); color: #fff; }
.spk-opts { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; font-size: 13.5px; color: var(--secondary-text-color); margin: 8px 0; }
.spk-opts input, .spk-opts select { width: 74px; padding: 6px 8px; border-radius: 8px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: var(--primary-text-color); font: inherit; }
.spk-warum { border-radius: 12px; padding: 10px 12px; background: rgba(127,127,127,.08); font-size: 13.5px; margin: 8px 0; }
.spk-g { border: 1px solid rgba(127,127,127,.18); border-radius: 12px; padding: 10px 12px; margin: 8px 0; display: flex; flex-wrap: wrap; gap: 8px 12px; align-items: center; }
.spk-g b { flex: 1; min-width: 180px; font-size: 15px; }
.spk-g small { display: block; color: var(--secondary-text-color); font-weight: 400; font-size: 12.5px; }
.spk-g .msg { flex-basis: 100%; font-size: 13px; }
.spk-form { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 10px; margin: 10px 0; }
.spk-form label { display: flex; flex-direction: column; gap: 4px; font-size: 13px; color: var(--secondary-text-color); }
.spk-form label.ck { flex-direction: row; align-items: center; color: var(--primary-text-color); }
.spk-form input, .spk-form select { padding: 8px 10px; border-radius: 10px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: var(--primary-text-color); font: inherit; font-size: 14px; }
.spk-form .voll { grid-column: 1/-1; }
.spk-tab { width: 100%; border-collapse: collapse; font-size: 13.5px; margin: 6px 0; }
.spk-tab th { text-align: left; font-weight: 600; color: var(--secondary-text-color); font-size: 12px; }
.spk-tab td, .spk-tab th { padding: 5px 6px; border-bottom: 1px solid rgba(127,127,127,.15); }
.spk-anl { margin-top: 8px; }
.spk-anl summary { cursor: pointer; font-weight: 600; }
.spk-anl ol { margin: 6px 0 0 18px; padding: 0; display: grid; gap: 4px; }
.spk-hin { background: rgba(61,123,224,.09); border-radius: 12px; padding: 10px 12px; font-size: 13.5px; margin: 8px 0; }
`;

const NAME = { normal: "Normal", halten: "Halten", laden: "Laden", auto: "Automatik", beobachten: "nur beobachten" };
const ICON = { normal: "▶️", halten: "⏸️", laden: "🔌", auto: "🤖" };
const SPEICHER = [["speicher_soc", "speicher_leistung", "speicher_vorzeichen", "speicher_kwh"], ["speicher2_soc", "speicher2_leistung", "speicher2_vorzeichen", "speicher2_kwh"], ["speicher3_soc", "speicher3_leistung", "speicher3_vorzeichen", "speicher3_kwh"], ["speicher4_soc", "speicher4_leistung", "speicher4_vorzeichen", "speicher4_kwh"], ["speicher5_soc", "speicher5_leistung", "speicher5_vorzeichen", "speicher5_kwh"]];
/* gleiches Gerät (Treiber + Adresse/Seriennummer/Zugang) = kein zweiter Speicher */
export function geraetSchluessel(g) {
  const ident = [g.host, g.sn, g.benutzer].map((x) => String(x || "").trim().toLowerCase());
  return ident.some(Boolean) ? [g.art || "speicher", g.treiber, ...ident, g.port || "", g.unit || "", g.modell_variante || ""].join("|") : null;
}

export function installSpeicher(cls, h) {
  const { fmt, escapeHtml } = h;
  const esc = escapeHtml;
  const P = cls.prototype;
  const W = (w) => (w == null || !Number.isFinite(w) ? "–" : Math.abs(w) >= 1000 ? `${fmt(w / 1000, 2)} kW` : `${fmt(w)} W`);

  /* ---------- Daten ---------- */
  P._spAkkus = function () {
    const hs = this._hass;
    const cfg = this._cfg || {};
    const s = this._settings || {};
    const geraete = s.geraete || [];
    const out = [];
    const gesehen = new Set();
    const anzahl = Number(s.speicher_anzahl) || 0;
    SPEICHER.forEach(([socR, wR, vzK, kwhK], i) => {
      const eSoc = cfg[socR];
      const eW = cfg[wR];
      if (!eSoc && !eW) return;
      if (anzahl && i >= anzahl) return;
      const mm = String(eSoc || eW || "").match(/^sensor\.hauszentrale_(.+)_(soc|leistung)$/);
      if (mm) {
        if (!geraete.some((x) => x.id === mm[1]) || gesehen.has(mm[1])) return; // gelöschtes oder doppelt zugeordnetes Gerät
        gesehen.add(mm[1]);
      }
      const stS = eSoc && hs.states[eSoc];
      const stW = eW && hs.states[eW];
      let w = stW ? Number(stW.state) : NaN;
      if (stW && String(stW.attributes.unit_of_measurement || "").toLowerCase() === "kw") w *= 1000;
      if (Number(s[vzK])) w = -w;
      const m = String(eSoc || eW || "").match(/^sensor\.hauszentrale_(.+)_(soc|leistung)$/);
      const g = m ? geraete.find((x) => x.id === m[1]) : null;
      out.push({
        i, soc: stS ? Number(stS.state) : NaN, w, kwh: (g && Number(g.kap_kwh)) || Number(s[kwhK]) || null,
        name: g ? g.name : (stS && stS.attributes.friendly_name ? String(stS.attributes.friendly_name).replace(/\s*(Ladestand|State of charge|SOC|Batterie)\s*/gi, " ").trim() : `Speicher ${i + 1}`) || `Speicher ${i + 1}`,
        direkt: !!g, gid: g ? g.id : null, fehlt: !stS || stS.state === "unavailable",
      });
    });
    return out;
  };

  P._spLaden = async function () {
    const hs = this._hass;
    try {
      const [ep, gd] = await Promise.all([
        hs.callWS({ type: "s21_heizung/eplan", aktion: "daten" }).catch(() => null),
        hs.callWS({ type: "s21_heizung/geraete", aktion: "daten" }).catch(() => null),
      ]);
      if (ep) this._ep = ep;
      if (gd) this._spGd = gd;
      if (!this._spKat) this._spKat = await hs.callWS({ type: "s21_heizung/geraete", aktion: "katalog" }).catch(() => null);
    } catch (e) {
      /* weiter mit dem, was da ist */
    }
    this._spSteuer();
    this._spPlan();
    this._spAuto();
    this._spListe();
    this._spNot();
    this._spAusfall();
    this._spRech();
  };

  /* ---------- Stromausfall ---------- */
  P._spAusfall = function () {
    const box = this.$("spk-ausfall");
    if (!box || box.contains(this.shadowRoot.activeElement)) return;
    const s = this._settings || {};
    const a = (this._ep || {}).ausfall || {};
    const r = a.reicht || {};
    const cfg = this._cfg || {};
    const erkannt = !!(cfg.netz_ausfall || cfg.netz_spannung);
    this.$("spk-fbadge").textContent = a.aktiv ? "⚡ Ausfall!" : a.eingerichtet ? "wacht" : "aus";
    const h = r.h != null ? (r.h >= 48 ? `${fmt(r.h / 24, 1)} Tage` : `${fmt(r.h, 1)} h`) : "–";
    box.innerHTML = `
      ${a.aktiv ? `<div class="spk-warum" style="border-color:#c0392b">⚡ <b>Stromausfall seit ${esc(new Date(a.seit * 1000).toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" }))} Uhr</b> – Miner, Wallbox${Number(s.ausfall_wp_sperren ?? 1) ? ", Wärmepumpe" : ""} und ${(a.abgeschaltet || []).length} Verbraucher aus.</div>` : ""}
      <div class="spk-big" style="display:flex;gap:18px;flex-wrap:wrap;align-items:baseline;margin:6px 0">
        <div><div class="dim small">Reicht bei Ausfall etwa</div><div style="font-size:28px;font-weight:700">${h}</div></div>
        <div class="small">nutzbar <b>${fmt(r.kwh ?? 0, 1)} kWh</b>${r.kwh_auto ? ` (davon Auto ${fmt(r.kwh_auto, 1)} kWh)` : ""}<br>bei jetzt <b>${r.last_w != null ? fmt(r.last_w) + " W" : "–"}</b> Verbrauch ohne Miner</div>
      </div>
      <p class="dim small">Nur wenn dein Speicher Ersatzstrom/Notstrom kann. Bei Ausfall schaltet die Hauszentrale ab, was die Reserve leer zieht, und danach alles wieder ein.</p>
      ${!erkannt ? `<p class="bad-line small">Zum Erkennen unter ⚙ eine Rolle zuordnen: „Netz ausgefallen / Inselbetrieb“ (Meldung des Wechselrichters) oder „Netzspannung“.</p>` : ""}
      <div class="spk-opts"><label style="display:inline-flex;align-items:center;gap:6px;width:auto"><input type="checkbox" data-spa="ausfall_aktiv" style="width:auto" ${Number(s.ausfall_aktiv) ? "checked" : ""}> einschalten</label>
        <label style="display:inline-flex;align-items:center;gap:6px;width:auto"><input type="checkbox" data-spa="ausfall_wp_sperren" style="width:auto" ${Number(s.ausfall_wp_sperren ?? 1) ? "checked" : ""}> Wärmepumpe sperren</label></div>
      <div class="spk-opts">Außerdem ausschalten: <input type="text" data-spa="ausfall_abwerfen" placeholder="switch.trockner, switch.sauna" style="min-width:240px" value="${esc(s.ausfall_abwerfen || "")}">
        <button class="ghost small" data-spasave>Speichern</button></div>`;
  };

  /* ---------- Notstrom-Reserve ---------- */
  P._spNot = function () {
    const box = this.$("spk-not");
    if (!box || box.contains(this.shadowRoot.activeElement)) return;
    const s = this._settings || {};
    const n = (this._ep || {}).notstrom || {};
    const an = Number(s.notstrom_aktiv);
    this.$("spk-nbadge").textContent = n.aktiv ? "aktiv" : an ? "wacht" : "aus";
    const stufen = [["moderate", "ab markanter Warnung"], ["severe", "ab Unwetterwarnung"], ["extreme", "nur extremes Unwetter"]];
    box.innerHTML = `<p class="dim small">Bei einer amtlichen Wetterwarnung (Deutscher Wetterdienst) für deinen Standort hält die Hauszentrale den Speicher mindestens auf der Reserve – und lädt ihn bei Bedarf vorher auf. Nur sinnvoll, wenn dein Speicher Notstrom/Ersatzstrom kann.</p>
      ${n.aktiv ? `<div class="spk-warum">⛈️ <b>${esc(n.grund || "aktiv")}</b>${(n.warnungen || []).map((w) => `<br><span class="small">${esc(w.titel)} · bis ${esc(new Date(w.bis).toLocaleString("de-DE", { weekday: "short", hour: "2-digit", minute: "2-digit" }))}</span>`).join("")}</div>` : an ? `<div class="spk-warum">✅ Keine passende Warnung${n.ort ? ` für ${esc(n.ort)}` : ""}.</div>` : ""}
      ${n.fehler ? `<p class="bad-line small">${esc(n.fehler)}</p>` : ""}
      <div class="spk-opts"><label style="display:inline-flex;align-items:center;gap:6px;width:auto"><input type="checkbox" data-spn="notstrom_aktiv" style="width:auto" ${an ? "checked" : ""}> einschalten</label>
        Reserve <input type="number" min="10" max="100" step="5" data-spn="notstrom_soc" value="${esc(String(s.notstrom_soc ?? 50))}"> %
        <select data-spn="notstrom_stufe" style="width:auto;min-width:190px">${stufen.map(([v, t]) => `<option value="${v}" ${(s.notstrom_stufe || "severe") === v ? "selected" : ""}>${t}</option>`).join("")}</select>
        <button class="ghost small" data-spnsave>Speichern</button></div>
      <div class="spk-opts">${n.hand_bis ? `✋ von Hand bis ${esc(new Date(n.hand_bis * 1000).toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" }))} Uhr <button class="ghost small" data-spnhand="0">beenden</button>` : `Gewitter im Anmarsch? <button class="ghost small" data-spnhand="12">Reserve jetzt 12 h halten</button>`}</div>`;
  };

  /* ---------- Speicher-Rechner ---------- */
  P._spRech = function (r) {
    const box = this.$("spk-rech");
    if (!box || box.contains(this.shadowRoot.activeElement)) return;
    if (r) this._spRechErg = r;
    r = this._spRechErg;
    const tage = (this._ep || {}).verlauf_tage || 0;
    const preis = this._spRechPreis || 450;
    let erg = "";
    if (r && !r.ok) erg = `<p class="dim small">${esc(r.grund)}</p>`;
    else if (r) {
      erg = `<p class="small">Gerechnet aus <b>${fmt(r.tage, 0)} Tagen</b> deiner echten Werte. Heute: Stromkosten ca. <b>${fmt(r.jetzt.kosten_jahr, 0)} €/Jahr</b>, Autarkie <b>${fmt(r.jetzt.autarkie, 0)} %</b>${r.kap_jetzt ? ` (Speicher ${fmt(r.kap_jetzt, 1)} kWh spart ca. ${fmt(r.jetzt.ersparnis_ggu_ohne, 0)} €/Jahr)` : ""}.</p>
        <table class="spk-tab"><tr><th>mehr Speicher</th><th>spart/Jahr</th><th>Autarkie</th><th>kostet</th><th>rechnet sich nach</th></tr>
        ${r.zeilen.map((z) => `<tr><td>+${fmt(z.plus_kwh, 0)} kWh</td><td><b>${fmt(z.ersparnis_jahr, 0)} €</b></td><td>${fmt(z.autarkie, 0)} %</td><td>${fmt(z.invest, 0)} €</td><td>${z.amortisation_j != null ? `${z.lohnt ? "✅" : "⚠️"} ${fmt(z.amortisation_j, 1)} Jahren` : "❌ gar nicht"}</td></tr>`).join("")}</table>
        <p class="dim small">${esc(r.hinweis || "")} Annahme: Speicher hält ca. ${fmt(r.lebensdauer_j, 0)} Jahre. ✅ = rechnet sich deutlich vorher.${r.dynamisch ? " Mit dynamischem Tarif ist günstiges Nachladen aus dem Netz eingerechnet (vorsichtig)." : ""}</p>`;
    }
    box.innerHTML = `<p class="dim small">Aus den stündlich gemessenen Werten (PV, Hausverbrauch, Strompreis) wird nachgerechnet, was 5, 10 oder 15 kWh mehr Speicher gespart hätten. ${tage < 7 ? `Bisher ${fmt(tage, 1)} Tage gemessen – ab 7 Tagen geht's.` : ""}</p>
      <div class="spk-opts">Preis je kWh Speicher <input type="number" min="50" max="3000" step="10" data-sprpreis value="${preis}"> € <button class="ghost small" data-sprech>Rechnen</button></div>${erg}`;
  };

  P._spZeigen = function () {
    this._spEvents();
    this._spBild();
    this._spLaden();
    clearInterval(this._spT);
    let n = 0;
    this._spT = setInterval(() => {
      if (this._view !== "speicher" || !this.isConnected) {
        clearInterval(this._spT);
        return;
      }
      this._spBild();
      if (++n % 6 === 0) this._spLaden();
    }, 2500);
  };

  /* ---------- Bild ---------- */
  P._spBild = function () {
    const box = this.$("spk-svg");
    if (!box) return;
    const sa = ((this.st("status") || {}).attributes) || {};
    const f = sa.fluss || {};
    const ak = this._spAkkus();
    const ep = sa.eplan || {};
    const pv = Number(f.pv);
    const netz = Number(f.netz);
    const haus = Number.isFinite(Number(f.haus)) ? Number(f.haus) + (Number(f.wp) || 0) + (Number(f.auto) || 0) + (Number(f.miner) || 0) + (Number(f.km) || 0) : NaN;
    const akkuSum = ak.reduce((a, x) => a + (Number.isFinite(x.w) ? x.w : 0), 0);
    const modus = ep.akku || (this._ep && this._ep.jetzt && this._ep.jetzt.akku) || "";
    const n = Math.max(1, ak.length);
    const Wd = 900, Hd = 400;
    const wr = { x: 330, y: 120, w: 170, h: 170 };
    const cx = wr.x + wr.w / 2, cy = wr.y + wr.h / 2;
    const fl = (id, d, w, schwelle = 15, farbe = "#f0b429") => {
      const an = Number.isFinite(w) && Math.abs(w) > schwelle;
      return `<path class="spk-ln" d="${d}"/><path class="spk-fl ${an ? "an" : ""} ${an && w < 0 ? "zur" : ""}" d="${d}" stroke="${farbe}" style="animation-duration:${an ? Math.max(0.35, 1.6 - Math.min(1.2, Math.abs(w) / 4000)) : 1}s"/>`;
    };
    let svg = `<svg viewBox="0 0 ${Wd} ${Hd}" role="img" aria-label="Wechselrichter und Speicher"><defs>
      <linearGradient id="spGr" x1="0" x2="0" y1="1" y2="0"><stop offset="0" stop-color="#1f9d55"/><stop offset="1" stop-color="#5fd38d"/></linearGradient>
      <linearGradient id="spOr" x1="0" x2="0" y1="1" y2="0"><stop offset="0" stop-color="#c77a12"/><stop offset="1" stop-color="#f3b54a"/></linearGradient>
      <linearGradient id="spRt" x1="0" x2="0" y1="1" y2="0"><stop offset="0" stop-color="#b23b33"/><stop offset="1" stop-color="#ef6a5f"/></linearGradient>
      <linearGradient id="spPv" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="#2b4c7e"/><stop offset="1" stop-color="#16294a"/></linearGradient></defs>`;
    // Leitungen
    svg += fl("pv", `M150,95 C240,95 260,${cy - 40} ${wr.x},${cy - 40}`, pv, 15, "#f0b429");
    svg += fl("haus", `M${wr.x},${cy + 40} C260,${cy + 40} 240,320 150,320`, haus, 15, "#9aa4b2");
    svg += fl("netz", `M${cx},${wr.y + wr.h} L${cx},355`, -netz, 15, netz > 0 ? "#e5534b" : "#2e9d57");
    // Batterien rechts
    const bw = 92, bh = 200, gap = 26;
    const bx0 = 600 + (3 - n) * (bw + gap) / 2 - (n > 2 ? 40 : 0);
    ak.forEach((a, i) => {
      const bx = bx0 + i * (bw + gap);
      const by = 95;
      const d = `M${wr.x + wr.w},${cy} C${wr.x + wr.w + 50},${cy} ${bx - 30},${by + bh / 2} ${bx},${by + bh / 2}`;
      svg += fl("b" + i, d, a.w, 15, "#3d7be0");
      const soc = Number.isFinite(a.soc) ? Math.max(0, Math.min(100, a.soc)) : 0;
      const grad = soc < 20 ? "spRt" : soc < 50 ? "spOr" : "spGr";
      const fh = (bh - 12) * soc / 100;
      svg += `<rect x="${bx + bw / 2 - 16}" y="${by - 10}" width="32" height="12" rx="3" fill="rgba(127,127,127,.55)"/>
        <rect x="${bx}" y="${by}" width="${bw}" height="${bh}" rx="14" fill="rgba(127,127,127,.12)" stroke="rgba(127,127,127,.55)" stroke-width="2"/>
        <clipPath id="spC${i}"><rect x="${bx + 6}" y="${by + 6}" width="${bw - 12}" height="${bh - 12}" rx="9"/></clipPath>
        <rect clip-path="url(#spC${i})" x="${bx + 6}" y="${by + 6 + (bh - 12 - fh)}" width="${bw - 12}" height="${fh}" fill="url(#${grad})"/>
        ${[25, 50, 75].map((p) => `<line x1="${bx + 8}" x2="${bx + 18}" y1="${by + 6 + (bh - 12) * (1 - p / 100)}" y2="${by + 6 + (bh - 12) * (1 - p / 100)}" stroke="rgba(255,255,255,.5)" stroke-width="1.5"/>`).join("")}
        <text class="spk-b" x="${bx + bw / 2}" y="${by + bh / 2 + 9}" text-anchor="middle" style="paint-order:stroke;stroke:rgba(0,0,0,.35);stroke-width:3px;fill:#fff">${Number.isFinite(a.soc) ? Math.round(a.soc) + "%" : "–"}</text>
        <text class="spk-t" x="${bx + bw / 2}" y="${by + bh + 24}" text-anchor="middle">${esc(String(a.name).slice(0, 16))}</text>
        <text class="spk-s" x="${bx + bw / 2}" y="${by + bh + 42}" text-anchor="middle">${a.fehlt ? "⚠ keine Werte" : Number.isFinite(a.w) ? (a.w > 15 ? "lädt " : a.w < -15 ? "gibt ab " : "ruht ") + W(Math.abs(a.w)) : "–"}</text>
        ${a.kwh && Number.isFinite(a.soc) ? `<text class="spk-s" x="${bx + bw / 2}" y="${by + bh + 58}" text-anchor="middle">${fmt((a.kwh * a.soc) / 100, 1)} von ${fmt(a.kwh, 1)} kWh</text>` : ""}`;
    });
    if (!ak.length) svg += `<text class="spk-s" x="690" y="200" text-anchor="middle">Noch kein Speicher eingerichtet –</text><text class="spk-s" x="690" y="220" text-anchor="middle">unten „＋ hinzufügen“</text>`;
    // PV
    svg += `<g transform="translate(40,45)"><rect width="110" height="70" rx="6" fill="url(#spPv)" stroke="rgba(127,127,127,.6)"/>${[1, 2, 3].map((k) => `<line x1="${k * 27.5}" x2="${k * 27.5}" y1="0" y2="70" stroke="rgba(255,255,255,.25)"/>`).join("")}<line x1="0" x2="110" y1="35" y2="35" stroke="rgba(255,255,255,.25)"/>
      <circle cx="118" cy="-8" r="13" fill="#f0b429" opacity="${pv > 30 ? 1 : 0.25}"/></g>
      <text class="spk-t" x="95" y="140" text-anchor="middle">☀️ ${W(pv)}</text>`;
    // Haus
    svg += `<g transform="translate(60,285)"><path d="M0,35 L45,0 L90,35 L90,85 L0,85 Z" fill="rgba(127,127,127,.15)" stroke="rgba(127,127,127,.6)" stroke-width="2"/><rect x="35" y="52" width="20" height="33" fill="rgba(127,127,127,.4)"/></g>
      <text class="spk-t" x="105" y="392" text-anchor="middle">🏠 ${W(haus)}</text>`;
    // Netz
    svg += `<g transform="translate(${cx - 22},355)"><path d="M22,0 L4,40 M22,0 L40,40 M8,14 L36,14 M2,26 L42,26" stroke="rgba(127,127,127,.8)" stroke-width="3" fill="none"/></g>
      <text class="spk-t" x="${cx + 34}" y="390">${Number.isFinite(netz) ? (netz > 15 ? "⬇ Bezug " : netz < -15 ? "⬆ Einspeisung " : "Netz ") + W(Math.abs(netz)) : "Netz –"}</text>`;
    // Wechselrichter
    const led = modus === "laden" ? "#2e9d57" : modus === "halten" ? "#3d7be0" : "#f0b429";
    svg += `<rect class="spk-wr" x="${wr.x}" y="${wr.y}" width="${wr.w}" height="${wr.h}" rx="16"/>
      <rect class="spk-disp" x="${wr.x + 18}" y="${wr.y + 20}" width="${wr.w - 36}" height="62" rx="6"/>
      <text x="${cx}" y="${wr.y + 46}" text-anchor="middle" style="fill:#7ee2a8;font-size:15px;font-family:ui-monospace,monospace">${esc(W(pv))}</text>
      <text x="${cx}" y="${wr.y + 68}" text-anchor="middle" style="fill:#9fb7ff;font-size:13px;font-family:ui-monospace,monospace">🔋 ${akkuSum > 15 ? "+" : ""}${esc(W(akkuSum))}</text>
      <circle cx="${wr.x + 26}" cy="${wr.y + wr.h - 26}" r="6" fill="${led}"/>
      <text class="spk-s" x="${wr.x + 40}" y="${wr.y + wr.h - 22}">${esc(NAME[modus] || "Wechselrichter")}</text>
      ${[0, 1, 2, 3, 4].map((k) => `<line x1="${wr.x + 30 + k * 26}" x2="${wr.x + 30 + k * 26}" y1="${wr.y + 100}" y2="${wr.y + 122}" stroke="rgba(127,127,127,.35)" stroke-width="3" stroke-linecap="round"/>`).join("")}`;
    svg += `</svg>`;
    box.innerHTML = svg;
    // Zeile darunter
    const socs = ak.filter((a) => Number.isFinite(a.soc));
    const kap = ak.reduce((x, a) => x + (a.kwh || 0), 0);
    const soc = socs.length ? (kap ? socs.reduce((x, a) => x + a.soc * (a.kwh || 0), 0) / Math.max(0.1, socs.reduce((x, a) => x + (a.kwh || 0), 0)) : socs.reduce((x, a) => x + a.soc, 0) / socs.length) : NaN;
    const rest = Number.isFinite(soc) && kap ? (kap * soc) / 100 : NaN;
    const reicht = Number.isFinite(rest) && akkuSum < -50 ? rest / (-akkuSum / 1000) : NaN;
    this.$("spk-badge").textContent = Number.isFinite(soc) ? `${Math.round(soc)} %` : "–";
    this.$("spk-status").innerHTML = `
      <span>Ladestand <b>${Number.isFinite(soc) ? fmt(soc) + " %" : "–"}</b>${Number.isFinite(rest) ? ` · ${fmt(rest, 1)} kWh` : ""}</span>
      <span>Speicher <b>${akkuSum > 15 ? "lädt " + W(akkuSum) : akkuSum < -15 ? "gibt ab " + W(-akkuSum) : "ruht"}</b></span>
      ${Number.isFinite(reicht) ? `<span>reicht noch ca. <b>${reicht >= 1 ? fmt(reicht, 1) + " h" : fmt(reicht * 60) + " min"}</b></span>` : ""}
      ${modus ? `<span>Betriebsart <b>${ICON[modus] || ""} ${esc(NAME[modus] || modus)}</b></span>` : ""}
      ${(() => {
        const k = (this._spGd || {}).konflikt;
        if (!k) return "";
        return `<div class="spk-warum" style="border-color:#c0392b;flex-basis:100%">🔁 <b>Speicher laden sich gegenseitig</b> (seit ${fmt(Math.round(k.seit_s / 60))} min): ${esc(k.text)}${k.loesung && k.loesung.steuern ? `<br><button class="primary small" data-spkonfl="${esc(k.loesung.steuern)}">${esc(k.loesung.name)} von der Hauszentrale regeln lassen</button>` : ""}</div>`;
      })()}
      ${(this._spGd || {}).spitze_grenze != null ? `<span class="small">🌞 <b>Mittagsspitze:</b> Prognose reicht für einen vollen Speicher – er lädt bis ${fmt(Number((this._settings || {}).pv_spitze_bis ?? 13))} Uhr nur mit dem Teil über ${W((this._spGd || {}).spitze_grenze)} Einspeisung, damit mittags Platz bleibt.</span>` : ""}
      ${f.pv_negativ ? `<span class="bad-line small">☀️ Der PV-Sensor (${esc(String(f.pv_negativ[2] || f.pv_negativ[0]))}) meldet ${W(f.pv_negativ[1])} – PV kann nicht negativ sein. Das ist vermutlich die Wechselrichter-Leistung (beim Laden aus dem Netz negativ). Wird als 0 gerechnet; unter ⚙ besser den reinen PV-Sensor zuordnen.</span>` : ""}
      ${(() => {
        const st = (((this._spGd || {}).geraete) || []).map((g) => (g.werte || {}).stand).filter(Boolean);
        if (!st.length) return "";
        const t = new Date(String(st[0]).replace(" ", "T"));
        const min = Number.isFinite(t.getTime()) ? Math.round((Date.now() - t.getTime()) / 60000) : null;
        return `<span class="dim small">☁️ Cloud-Werte von ${esc(String(st[0]).slice(11, 16))} Uhr${min != null && min >= 2 ? ` (vor ${min} min)` : ""} – die Hoymiles-Cloud erneuert sie nur etwa alle 5 Minuten. Nach dem Umschalten dauert es so lange, bis „lädt“ angezeigt wird.</span>`;
      })()}`;
  };

  /* ---------- Steuerung ---------- */
  P._spSteuer = function () {
    const box = this.$("spk-steuer");
    if (!box || box.contains(this.shadowRoot.activeElement)) return;
    const d = this._ep || {};
    const s = this._settings || {};
    const m = (d.manuell || {}).akku;
    const j = d.jetzt || {};
    const st = ((d.plan || {}).steuerung) || {};
    const cur = m ? m.modus : "auto";
    const art = s.ep_akku_art || "keine";
    this.$("spk-sbadge").textContent = !Number(s.ep_aktiv) ? "Energieplan aus" : st.akku ? (Number(s.beobachten) ? "beobachtet" : "steuert") : "nur Empfehlung";
    box.innerHTML = `
      <div class="spk-btns">${["auto", "laden", "halten", "normal"].map((a) => `<button data-spm="${a}" class="${cur === a ? "sel" : ""}">${ICON[a]} ${NAME[a]}</button>`).join("")}</div>
      <div class="spk-opts">für <select data-spdauer>${[1, 2, 3, 4, 6, 8, 12, 24].map((x) => `<option value="${x}" ${x === (this._spDauer || 2) ? "selected" : ""}>${x} h</option>`).join("")}</select>
        laden bis <input type="number" min="10" max="100" step="5" data-spziel value="${esc(String((m && m.soc) || s.ep_ziel_soc || 90))}"> %</div>
      <div class="spk-warum">${m ? `✋ <b>Von Hand: ${esc(NAME[m.modus])}</b> bis ${esc(new Date(m.bis).toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" }))} Uhr – danach wieder Automatik.` : `🤖 <b>Automatik: ${esc(NAME[j.akku] || "Normal")}</b><br>${esc(j.akku_grund || "Der Energieplan entscheidet nach Strompreis und Sonne.")}`}</div>
      ${!Number(s.ep_aktiv) ? `<p class="small">Der Energieplan ist aus – Automatik heißt dann: der Speicher macht, was er selbst will. <button class="ghost small" data-spepan>Energieplan einschalten</button></p>` : ""}
      ${art === "keine" || !st.akku ? (() => {
        const sp = ((this._settings || {}).geraete || []).filter((g) => (g.art || "speicher") === "speicher");
        return `<p class="bad-line small">${sp.length && !sp.some((g) => g.steuern) ? "Die Speicher sind verbunden, werden aber nur gelesen – die Knöpfe wirken, sobald unten bei einem Speicher „steuern“ angehakt ist." : "Der Speicher wird noch nicht angesprochen – die Knöpfe wirken erst, wenn unten ein Wechselrichter/Speicher eingerichtet ist."}</p>`;
      })() : ""}
      ${Number(s.beobachten) ? `<p class="dim small">👁️ „Nur beobachten“ ist an: Es wird angezeigt, aber nichts geschaltet.</p>` : ""}
      <div class="spk-opts">nie unter <input type="number" min="0" max="90" step="5" data-spmin value="${esc(String(s.ep_min_soc ?? 10))}"> % · aus dem Netz höchstens bis <input type="number" min="10" max="100" step="5" data-spmax value="${esc(String(s.ep_ziel_soc ?? 90))}"> % <button class="ghost small" data-spgrenz>Speichern</button></div>`;
  };

  /* ---------- Plan ---------- */
  P._spPlan = function () {
    const box = this.$("spk-plan");
    if (!box) return;
    const st = (((this._ep || {}).plan || {}).stunden || []).slice(0, 24);
    if (!st.length || st[0].soc == null) {
      box.innerHTML = `<p class="dim small">${(this._settings || {}).ep_aktiv ? "Noch kein Plan – erst einen Speicher einrichten." : "Den Energieplan einschalten, dann steht hier, was der Speicher die nächsten Stunden tut."}</p>`;
      return;
    }
    const Wd = 560, Hd = 170, X0 = 28, X1 = 540, top = 10, mid = 120;
    const dx = (X1 - X0) / st.length;
    const pmax = Math.max(1, ...st.map((x) => x.preis));
    let svg = `<svg viewBox="0 0 ${Wd} ${Hd}" style="width:100%;height:auto">`;
    st.forEach((x, i) => {
      const xx = X0 + i * dx;
      const ph = ((mid - top) * Math.max(0, x.preis)) / pmax;
      svg += `<rect x="${xx + dx * 0.2}" y="${mid - ph}" width="${dx * 0.6}" height="${ph}" fill="rgba(127,127,127,.22)" rx="2"><title>${fmt(x.preis, 1)} ct</title></rect>`;
      const c = x.akku === "laden" ? "#2e9d57" : x.akku === "halten" ? "#3d7be0" : "rgba(127,127,127,.18)";
      svg += `<rect x="${xx + 0.5}" y="${mid + 8}" width="${dx - 1}" height="12" rx="2" fill="${c}"><title>${esc(x.akku_grund || "")}</title></rect>`;
      const t = new Date(x.t);
      if (t.getHours() % 3 === 0) svg += `<text x="${xx}" y="${Hd - 12}" style="font-size:11px;fill:var(--secondary-text-color)">${String(t.getHours()).padStart(2, "0")}</text>`;
    });
    svg += `<polyline fill="none" stroke="#3d7be0" stroke-width="2.8" stroke-linejoin="round" points="${st.map((x, i) => `${X0 + dx * (i + 1)},${mid - ((mid - top) * x.soc) / 100}`).join(" ")}"/>`;
    svg += `<text x="0" y="${top + 8}" style="font-size:10px;fill:var(--secondary-text-color)">100%</text><text x="0" y="${mid}" style="font-size:10px;fill:var(--secondary-text-color)">0%</text></svg>`;
    const bl = (((this._ep || {}).plan || {}).akku_bloecke || []).filter((b) => b.aktion !== "normal").slice(0, 4);
    box.innerHTML = svg + `<div class="dim small">🟩 laden · 🟦 halten · grau: Strompreis · blaue Linie: Ladestand</div>` +
      (bl.length ? bl.map((b) => `<div class="small" style="margin-top:6px">${ICON[b.aktion]} <b>${esc(new Date(b.von).toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" }))}–${esc(new Date(b.bis).toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" }))} ${esc(NAME[b.aktion])}</b> – ${esc(b.grund || "")}</div>`).join("") : `<p class="dim small">Heute nichts Besonderes: Eigenverbrauch.</p>`) +
      `<p class="dim small">Mehr im 📅 Fahrplan.</p>`;
  };

  /* ---------- Bidirektionales Laden ---------- */
  P._spAuto = function () {
    const box = this.$("spk-auto");
    const karte = this.$("spk-autobox");
    if (!box || !karte) return;
    const ger = (((this._ep || {}).geraete || {}).geraete || []).filter((g) => g.art === "bidi");
    const cfgs = ((this._settings || {}).geraete || []).filter((g) => g.art === "bidi");
    karte.hidden = !cfgs.length;
    if (!cfgs.length) return;
    const plaene = ((this._ep || {}).plan || {}).autos || {};
    const FARBE = { laden: "#2e9d57", halten: "#3d7be0", einspeisen: "#c0392b", normal: "rgba(127,127,127,.18)" };
    this.$("spk-abadge").textContent = ger.some((g) => (g.werte || {}).w < -50) ? "versorgt das Haus" : ger.some((g) => (g.werte || {}).w > 50) ? "lädt" : ger.some((g) => (g.werte || {}).auto) ? "steckt" : "unterwegs";
    box.innerHTML = cfgs.map((c) => {
      const l = ger.find((g) => g.id === c.id) || {};
      const w = l.werte || {};
      const soc = w.soc;
      const res = Number(c.min_soc ?? 40), ziel = Number(c.ziel_soc ?? 80);
      const balken = `<div style="position:relative;height:16px;border-radius:8px;background:rgba(127,127,127,.15);margin:6px 0 2px;overflow:hidden">
        <div style="position:absolute;top:0;bottom:0;left:0;width:${Math.max(0, Math.min(100, soc ?? 0))}%;background:${soc != null && soc <= res ? "#e0a03d" : "#2e9d57"}"></div>
        <div title="Fahrreserve" style="position:absolute;top:0;bottom:0;left:${res}%;width:2px;background:#c0392b"></div>
        <div title="Ziel zur Abfahrt" style="position:absolute;top:0;bottom:0;left:${ziel}%;width:2px;background:#3d7be0"></div></div>
        <div class="dim small">🟥 Fahrreserve ${fmt(res)} % · 🟦 Ziel ${fmt(ziel)} %${c.abfahrt ? ` zur Abfahrt ${esc(c.abfahrt)}` : ""}${c.v2g ? " · V2G erlaubt" : ""}${c.haus_laden ? ` · füllt den Hausspeicher bis ${fmt(c.haus_laden_bis ?? 95)} % (${fmt(c.haus_laden_w ?? 3500)} W)` : ""}${c.extern_laden ? " · lädt auswärts" : ""}</div>`;
      const st = ((plaene[c.id] || {}).stunden || []).slice(0, 24);
      const dx = 100 / Math.max(1, st.length);
      const leiste = st.length
        ? `<svg viewBox="0 0 100 9" preserveAspectRatio="none" style="width:100%;height:18px;margin-top:8px">${st.map((x, i) => `<rect x="${i * dx + 0.1}" y="0" width="${dx - 0.2}" height="9" fill="${FARBE[x.aktion] || FARBE.normal}"><title>${esc(new Date(x.t).toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" }))} ${esc(x.grund || "Haus decken, wenn nötig")}</title></rect>`).join("")}</svg>
        <div class="dim small">nächste 24 h: 🟩 laden · 🟦 aufheben · ${c.v2g ? "🟥 einspeisen · " : ""}grau: ans Haus abgeben, wenn nötig</div>`
        : `<p class="dim small">Mit eingeschaltetem Energieplan steht hier, wann das Auto lädt und wann es das Haus versorgt.</p>`;
      const z = (l.bidi || {}).zaehler;
      let stat = "";
      if (z) {
        const tage = Object.entries(z.tage || {}).sort();
        const heute = (z.tage || {})[new Date().toISOString().slice(0, 10)] || [0, 0];
        const t30 = tage.slice(-30).reduce((a, [, v]) => a + (v[0] || 0), 0);
        const preis = Number((this._settings || {}).strompreis) || 0.3;
        stat = `<div class="small" style="margin-top:6px">🔁 Auto → Haus: heute <b>${fmt(heute[0], 1)} kWh</b> · 30 Tage <b>${fmt(t30, 0)} kWh</b> (≈ ${fmt(t30 * preis, 0)} € Netzstrom gespart) · gesamt ${fmt(z.haus_kwh || 0, 0)} kWh${z.geladen_kwh ? ` · zu Hause geladen ${fmt(z.geladen_kwh, 0)} kWh` : ""}</div>`;
      }
      const wplan = c.wochenplan && Object.keys(c.wochenplan).length ? `<div class="dim small">📅 ${["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"].map((t, i) => {
        const d = c.wochenplan[String(i + 1)] || {};
        return `${t} ${d.ab ? `${esc(d.ab)}→${fmt(d.ziel ?? 80)} %` : "–"}`;
      }).join(" · ")}</div>` : "";
      const jetzt = w.w == null ? "–" : w.w < -50 ? `gibt <b>${fmt(-w.w)} W</b> ans Haus` : w.w > 50 ? `lädt <b>${fmt(w.w)} W</b>` : w.auto ? "steckt, ruht" : "nicht angesteckt";
      return `<div style="margin-bottom:12px"><b>${esc(c.name)}</b> · ${soc != null ? `<b>${fmt(soc)} %</b>` : "Ladestand –"} · ${jetzt}${l.aktion ? `<div class="small">${esc(l.aktion)}</div>` : ""}${l.fehler ? `<p class="bad-line small">${esc(l.fehler)}</p>` : ""}${!c.steuern ? `<p class="dim small">Nur lesen – „steuern“ unter 🧩 Geräte einschalten.</p>` : ""}${balken}${wplan}${stat}${leiste}</div>`;
    }).join("");
  };

  /* ---------- Einrichtung ---------- */
  P._spListe = function () {
    const box = this.$("spk-liste");
    if (!box) return;
    const ak = this._spAkkus();
    const live = Object.fromEntries((((this._spGd || {}).geraete) || []).map((g) => [g.id, g]));
    const s = this._settings || {};
    const art = s.ep_akku_art || "keine";
    const artText = { keine: "wird nicht gesteuert (nur Plan)", direkt: "direkt verbunden", schalter: "über Schalter in Home Assistant", select: "über die Betriebsart in Home Assistant", reserve: "über Reserve / Mindest-Ladestand", skripte: "über eigene Skripte" }[art] || art;
    box.innerHTML = (ak.length
      ? ak.map((a) => {
          const l = a.gid ? live[a.gid] || {} : {};
          const g = a.gid ? (s.geraete || []).find((x) => x.id === a.gid) : null;
          const ok = a.direkt ? !l.fehler && l.ok_vor_s != null : !a.fehlt;
          return `<div class="spk-g"><b>🔋 ${esc(a.name)}<small>${a.direkt ? `direkt · ${esc(g ? g.host || g.sn || "" : "")}` : "über Home Assistant"} · Steuerung: ${esc(a.direkt ? (g && g.steuern ? "direkt verbunden" : "nur lesen") : artText)}</small></b>
            <span class="bx-st ${ok ? "" : "bad"}">${ok ? "✓ verbunden" : "⚠ keine Verbindung"}</span>
            ${a.direkt ? `<label class="chk"><input type="checkbox" data-spsteuern="${esc(a.gid)}" ${g && g.steuern ? "checked" : ""}> steuern</label><button class="ghost small" data-sptest="${esc(a.gid)}">Testen</button><button class="ghost small" data-spprobe="${esc(a.gid)}">Probelauf</button><button class="ghost small" data-spedit="${esc(a.gid)}">✏️</button><button class="ghost small" data-spdel="${esc(a.gid)}">🗑</button>` : `<button class="ghost small" data-spha="${a.i}">Ändern</button>`}
            ${l.fehler ? `<div class="msg bad-line">${esc(l.fehler)}</div>` : ""}<div class="msg" data-spmsg="${esc(a.gid || "ha" + a.i)}"></div></div>`;
        }).join("")
      : `<div class="spk-hin">Noch kein Speicher eingerichtet. Mit „＋ hinzufügen“ wählst du Hersteller und Modell – viele Speicher verbindet die Hauszentrale direkt, ohne weitere Integration.</div>`);
  };

  P._spFormular = function (g, kat_id) {
    const kat = (this._spKat || {}).speicher || [];
    const e = (this._spE = g ? JSON.parse(JSON.stringify(g)) : { art: "speicher", katalog: kat_id || "", host: "", port: "", unit: "", sn: "", kap_kwh: 10, max_lade_w: 2500, max_entlade_w: 2500, min_soc: 10, steuern: true });
    const k = kat.find((x) => x.id === e.katalog);
    const direkt = kat.filter((x) => x.treiber);
    const ha = kat.filter((x) => !x.treiber);
    let felder = "";
    if (k && k.treiber) {
      const f = k.felder || ["host", "port", "unit"];
      const anl = (k.anleitung || []).length ? `<details class="spk-anl" open><summary>📋 So richtest du es ein</summary><ol>${k.anleitung.map((x) => `<li>${esc(x)}</li>`).join("")}</ol></details>` : "";
      felder = `<div class="spk-hin">${esc(k.hinweis || "")}${anl}${k.nur_info ? `<div class="dim small">${esc(k.nur_info)}</div>` : ""}</div><div class="spk-form">
        ${f.includes("benutzer") ? `<label>S-Miles-Zugang (E-Mail)<input data-spf="benutzer" value="${esc(e.benutzer || "")}" autocomplete="username"></label><label>Passwort<input type="password" data-spf="passwort" value="${esc(e.passwort || "")}" autocomplete="new-password"></label>` : ""}
        ${f.includes("host") ? `<label>IP-Adresse<input data-spf="host" value="${esc(e.host || "")}" placeholder="192.168.…"></label>` : ""}
        ${f.includes("port") ? `<label>Port<input type="number" data-spf="port" value="${esc(String(e.port || k.port || 502))}"></label>` : ""}
        ${f.includes("unit") ? `<label>Modbus-ID<input type="number" data-spf="unit" value="${esc(String(e.unit || k.unit || 1))}"></label>` : ""}
        ${f.includes("lokal_host") ? `<label>DTU-Stick lokal – IP (optional, Werte alle 35 s statt 5 min)<input data-spf="lokal_host" placeholder="z. B. 192.168.1.80" value="${esc(e.lokal_host || "")}"></label>
          <label>Lokal abfragen alle (s, mind. 35)<input type="number" min="35" max="600" data-spf="lokal_intervall" value="${esc(String(e.lokal_intervall || 35))}"></label>
          ${e.lokal_host ? `<label class="ck" style="grid-column:1/-1"><input type="checkbox" data-spf="lokal_steuern" ${e.lokal_steuern ? "checked" : ""}> Betriebsart auch lokal umschalten (ohne Cloud; klappt es nicht, schaltet die Cloud)</label>` : ""}
          ${e.lokal_host ? `<label style="grid-column:1/-1">Felder lokal (nur falls „Testen“ falsche Werte zeigt – leer = automatisch)<textarea data-spfjson="lokal_felder" rows="3" placeholder='{"soc": "…", "akku": "…", "akku_faktor": 0.1, "akku_laden_negativ": true, "netz": "…", "pv": "…"}'>${esc(e.lokal_felder && Object.keys(e.lokal_felder).length ? JSON.stringify(e.lokal_felder) : "")}</textarea></label>` : ""}` : ""}
        ${f.includes("sn") ? `<label>${k.treiber === "hoymiles_msa2" ? "Geräte-ID (MSA-…)" : k.treiber === "hoymiles_cloud" ? "Anlagen-Nr. (leer = automatisch)" : "Seriennummer"}<input data-spf="sn" value="${esc(e.sn || "")}"></label>` : ""}
        ${k.verbindung === "modbus" ? `<label class="ck"><input type="checkbox" data-spf="rtu" ${e.rtu ? "checked" : ""}> RS485-Wandler („RTU über TCP“)</label>` : ""}
        <label>Kapazität (kWh)<input type="number" step="0.1" data-spf="kap_kwh" value="${esc(String(e.kap_kwh || ""))}"></label>
        <label>Max. Laden (W)<input type="number" step="100" data-spf="max_lade_w" value="${esc(String(e.max_lade_w))}"></label>
        <label>Max. Entladen (W)<input type="number" step="100" data-spf="max_entlade_w" value="${esc(String(e.max_entlade_w))}"></label>
        <label>Nie unter (%)<input type="number" data-spf="min_soc" value="${esc(String(e.min_soc ?? 10))}"></label>
        <label class="ck"><input type="checkbox" data-spf="vorzeichen_umkehren" ${e.vorzeichen_umkehren ? "checked" : ""}> Vorzeichen umkehren</label>
        <label>Rangfolge bei mehreren Speichern<input type="number" min="1" max="9" data-spf="prio" value="${esc(String(e.prio ?? 1))}"></label>
        <label class="ck"><input type="checkbox" data-spf="steuern" ${e.steuern !== false ? "checked" : ""}> von der Hauszentrale steuern lassen</label>
      </div>
      <div class="ed-actions static"><button class="ghost" data-spftest>🔌 Verbindung testen</button><button class="primary" data-spfsave>Speichern & zuordnen</button><button class="ghost" data-spfabbr>Abbrechen</button></div><div class="small" data-k="spk-fmsg"></div>`;
    } else if (k) {
      felder = `<div class="spk-hin">${esc(k.hinweis || "")}<br>Dann hier die Werte und die Steuerungsart wählen:</div>${this._spHaForm(0)}`;
    }
    this.$("spk-form").innerHTML = `<div class="spk-form"><label class="voll">Hersteller und Modell<select data-spkat>
        <option value="">– bitte wählen –</option>
        <optgroup label="Direkt verbunden (ohne weitere Integration)">${direkt.map((x) => `<option value="${esc(x.id)}" ${e.katalog === x.id ? "selected" : ""}>${esc(x.hersteller)} · ${esc(x.name)}</option>`).join("")}</optgroup>
        <optgroup label="Über Home Assistant">${ha.map((x) => `<option value="${esc(x.id)}" ${e.katalog === x.id ? "selected" : ""}>${esc(x.hersteller)} · ${esc(x.name)}</option>`).join("")}</optgroup>
      </select></label></div>${felder}`;
  };

  P._spHaForm = function (i) {
    const [socR, wR, vzK, kwhK] = SPEICHER[i];
    const s = this._settings || {};
    const cfg = this._cfg || {};
    const opts = (doms) => Object.keys(this._hass.states).filter((id) => doms.includes(id.split(".")[0])).sort().map((id) => `<option value="${id}">${esc(this._hass.states[id].attributes.friendly_name || "")}</option>`).join("");
    if (!this._spDl) {
      this._spDl = true;
      this.$("spk-form").insertAdjacentHTML("afterend", `<datalist id="sp-dl-sen">${opts(["sensor"])}</datalist><datalist id="sp-dl-ctl">${opts(["switch", "input_boolean", "select", "input_select", "number", "input_number", "script"])}</datalist>`);
    }
    const art = s.ep_akku_art && s.ep_akku_art !== "direkt" ? s.ep_akku_art : "keine";
    const rolle = (r, l, dl = "sp-dl-ctl") => `<label>${l}<input list="${dl}" data-sphr="${r}" value="${esc(cfg[r] || "")}" placeholder="Entität"></label>`;
    return `<div class="spk-form">
      ${rolle(socR, "Ladestand (%)", "sp-dl-sen")}${rolle(wR, "Leistung (W)", "sp-dl-sen")}
      <label class="ck"><input type="checkbox" data-sphs="${vzK}" ${Number(s[vzK]) ? "checked" : ""}> Sensor zeigt Laden negativ</label>
      <label>Kapazität (kWh)<input type="number" step="0.1" data-sphs="${kwhK}" value="${esc(String(s[kwhK] ?? 10))}"></label>
      ${i === 0 ? `<label class="voll">So wird er gesteuert<select data-sphs="ep_akku_art">${[["keine", "gar nicht – nur planen"], ["select", "Betriebsart-Auswahl des Wechselrichters"], ["reserve", "Reserve / Mindest-Ladestand"], ["schalter", "Schalter „aus dem Netz laden“ / „Entladen sperren“"], ["skripte", "eigene Skripte je Betriebsart"]].map(([v, t]) => `<option value="${v}" ${art === v ? "selected" : ""}>${t}</option>`).join("")}</select></label>
      ${art === "select" ? `${rolle("akku_modus", "Betriebsart-Auswahl")}<label>Betriebsart „Normal“<input data-sphs="ep_sel_normal" value="${esc(s.ep_sel_normal || "")}"></label><label>Betriebsart „Halten“<input data-sphs="ep_sel_halten" value="${esc(s.ep_sel_halten || "")}"></label><label>Betriebsart „Laden“<input data-sphs="ep_sel_laden" value="${esc(s.ep_sel_laden || "")}"></label>` : ""}
      ${art === "reserve" ? `${rolle("akku_reserve", "Reserve (%)")}<label>Reserve normal (%)<input type="number" data-sphs="ep_reserve_normal" value="${esc(String(s.ep_reserve_normal ?? 10))}"></label>${rolle("netzladen_schalter", "Netzladen-Schalter (optional)")}` : ""}
      ${art === "schalter" ? `${rolle("netzladen_schalter", "Schalter „aus dem Netz laden“")}${rolle("akku_entladesperre", "Schalter „Entladen sperren“")}` : ""}
      ${art === "skripte" ? `${rolle("akku_skript_normal", "Skript Normal")}${rolle("akku_skript_halten", "Skript Halten")}${rolle("akku_skript_laden", "Skript Laden")}` : ""}` : ""}
    </div><div class="ed-actions static"><button class="primary" data-sphsave="${i}">Speichern</button><button class="ghost" data-spfabbr>Abbrechen</button></div><div class="small" data-k="spk-fmsg"></div>`;
  };

  P._spLesen = function () {
    const e = this._spE;
    this.$("spk-form").querySelectorAll("[data-spf]").forEach((i) => (e[i.dataset.spf] = i.type === "checkbox" ? i.checked : i.type === "number" ? Number(i.value) : i.value.trim()));
    this.$("spk-form").querySelectorAll("[data-spfjson]").forEach((i) => {
      try {
        e[i.dataset.spfjson] = i.value.trim() ? JSON.parse(i.value) : {};
      } catch (x) {
        e[i.dataset.spfjson] = {};
      }
    });
    const k = (((this._spKat || {}).speicher) || []).find((x) => x.id === e.katalog) || {};
    Object.assign(e, { art: "speicher", treiber: k.treiber, katalog: k.id, modell_variante: k.variante || e.modell_variante || "", name: e.name || `${k.hersteller} ${k.name}`.split("/")[0].trim().slice(0, 40) });
    if (!e.port) e.port = k.port || 502;
    if (!e.unit) e.unit = k.unit || 1;
    return e;
  };

  P._spEvents = function () {
    const root = this.shadowRoot.querySelector('.view[data-view="speicher"]');
    if (!root || root._spOk) return;
    root._spOk = true;
    const msg = (id, html) => {
      const el = root.querySelector(`[data-spmsg="${id}"]`) || this.$("spk-fmsg");
      if (el) el.innerHTML = html;
    };
    const geraeteSpeichern = async (liste, extra = {}) => {
      const ok = await this._putSettings({ geraete: liste, ...extra });
      if (ok) setTimeout(() => this._spLaden(), 3000);
      return ok;
    };
    root.addEventListener("change", async (ev) => {
      const t = ev.target;
      if (t.matches("[data-spkat]")) return this._spFormular(null, t.value);
      if (t.matches("[data-spdauer]")) this._spDauer = Number(t.value);
      if (t.dataset.sphs === "ep_akku_art") {
        await this._putSettings({ ep_akku_art: t.value });
        return this._spFormular(this._spE, this._spE && this._spE.katalog);
      }
      if (t.dataset.spsteuern) {
        const liste = JSON.parse(JSON.stringify((this._settings || {}).geraete || []));
        const g = liste.find((x) => x.id === t.dataset.spsteuern);
        if (g) {
          g.steuern = t.checked;
          await geraeteSpeichern(liste, t.checked ? { ep_akku_art: "direkt" } : {});
          this._spListe();
        }
      }
    });
    root.addEventListener("click", async (ev) => {
      const t = ev.target;
      const c = (s) => t.closest(s);
      const mb = c("[data-spm]");
      if (mb) {
        const ziel = Number((root.querySelector("[data-spziel]") || {}).value || 90);
        mb.disabled = true;
        try {
          this._ep = await this._hass.callWS({ type: "s21_heizung/eplan", aktion: "manuell", geraet: "akku", modus: mb.dataset.spm, stunden: this._spDauer || 2, soc: ziel });
        } catch (e) {
          alert(e.message || String(e));
        }
        this._spSteuer();
        this._spPlan();
        return;
      }
      const spaCk = c('input[type="checkbox"][data-spa]');
      if (c("[data-spasave]") || spaCk) {
        const v = {};
        root.querySelectorAll("[data-spa]").forEach((i) => (v[i.dataset.spa] = i.type === "checkbox" ? (i.checked ? 1 : 0) : i.value.trim()));
        if (await this._putSettings(v)) setTimeout(() => this._spLaden(), 1500);
        return;
      }
      if (c("[data-spnsave]")) {
        const v = {};
        root.querySelectorAll("[data-spn]").forEach((i) => (v[i.dataset.spn] = i.type === "checkbox" ? (i.checked ? 1 : 0) : i.tagName === "SELECT" ? i.value : Number(i.value)));
        if (await this._putSettings(v)) setTimeout(() => this._spLaden(), 1500);
        return;
      }
      const nh = c("[data-spnhand]");
      if (nh) {
        try {
          this._ep = await this._hass.callWS({ type: "s21_heizung/eplan", aktion: "notstrom", stunden: Number(nh.dataset.spnhand) });
        } catch (e) {
          alert(e.message || String(e));
        }
        this._spNot();
        this._spSteuer();
        return;
      }
      if (c("[data-sprech]")) {
        this._spRechPreis = Number(root.querySelector("[data-sprpreis]").value) || 450;
        const b = c("[data-sprech]");
        b.disabled = true;
        try {
          const r = await this._hass.callWS({ type: "s21_heizung/eplan", aktion: "rechner", preis: this._spRechPreis });
          this._spRech(r);
        } catch (e) {
          alert(e.message || String(e));
        }
        b.disabled = false;
        return;
      }
      if (c("[data-spepan]")) {
        if (await this._putSettings({ ep_aktiv: 1 })) this._spLaden();
        return;
      }
      if (c("[data-spgrenz]")) {
        await this._putSettings({ ep_min_soc: Number(root.querySelector("[data-spmin]").value), ep_ziel_soc: Number(root.querySelector("[data-spmax]").value) });
        return this._spLaden();
      }
      if (c("[data-spneu]")) return this._spFormular(null);
      if (c("[data-spfabbr]")) return (this.$("spk-form").innerHTML = "");
      const ed = c("[data-spedit]");
      if (ed) return this._spFormular(((this._settings || {}).geraete || []).find((g) => g.id === ed.dataset.spedit));
      const ha = c("[data-spha]");
      if (ha) {
        this._spE = null;
        this.$("spk-form").innerHTML = this._spHaForm(Number(ha.dataset.spha));
        return;
      }
      const del = c("[data-spdel]");
      if (del) {
        if (!confirm("Diesen Speicher entfernen?")) return;
        return geraeteSpeichern(((this._settings || {}).geraete || []).filter((g) => g.id !== del.dataset.spdel)).then(() => this._spListe());
      }
      if (c("[data-spftest]")) {
        const e = this._spLesen();
        const m = this.$("spk-fmsg");
        m.textContent = "Verbinde …";
        try {
          const r = await this._hass.callWS({ type: "s21_heizung/geraete", aktion: "testen", geraet: e });
          const w = r.werte || {};
          if (w.sn && !e.sn) {
            e.sn = w.sn;
            const f = this.$("spk-form").querySelector('[data-spf="sn"]');
            if (f) f.value = w.sn;
          }
          m.innerHTML = r.ok ? `✅ Verbunden – Ladestand <b>${w.soc != null ? fmt(w.soc) + " %" : "–"}</b>, Leistung <b>${w.akku_w != null ? W(w.akku_w) : "–"}</b> (+ = lädt)${r.kann_laden === false ? " · Laden aus dem Netz geht bei diesem Gerät nicht" : ""}${w.schreibrecht === true ? " · Betriebsart änderbar ✓" : ""}${w.hinweis ? `<br><span class="bad-line">⚠️ ${esc(w.hinweis)}</span>` : ""}` : `<span class="bad-line">✗ ${esc(r.fehler)}</span>`;
        } catch (x) {
          m.innerHTML = `<span class="bad-line">✗ ${esc(x.message || String(x))}</span>`;
        }
        return;
      }
      if (c("[data-spfsave]")) {
        const e = this._spLesen();
        if (!e.treiber) return;
        if (!e.id) e.id = (e.name || e.treiber).toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^a-z0-9]+/g, "_").replace(/^_|_$/g, "").slice(0, 30) || "speicher";
        const liste = JSON.parse(JSON.stringify((this._settings || {}).geraete || []));
        const key = geraetSchluessel(e);
        const gleich = key ? liste.find((g) => g.id !== e.id && geraetSchluessel(g) === key) : null;
        if (gleich) e.id = gleich.id; // dasselbe Gerät schon da → ersetzen statt doppelt anlegen
        const i = liste.findIndex((g) => g.id === e.id);
        if (i >= 0) liste[i] = e;
        else liste.push(e);
        // freien Speicher-Platz suchen und zuordnen
        const cfg = this._cfg || {};
        const eigen = SPEICHER.findIndex(([socR]) => cfg[socR] === `sensor.hauszentrale_${e.id}_soc`);
        const frei = SPEICHER.findIndex(([socR]) => {
          const m = String(cfg[socR] || "").match(/^sensor\.hauszentrale_(.+)_soc$/);
          return !cfg[socR] || (m && !liste.some((g) => g.id === m[1]));
        });
        const p = eigen >= 0 ? eigen : frei >= 0 ? frei : 0;
        const [socR, wR, vzK, kwhK] = SPEICHER[p];
        await this._hass.callWS({ type: "s21_heizung/set_entities", entities: { [socR]: `sensor.hauszentrale_${e.id}_soc`, [wR]: `sensor.hauszentrale_${e.id}_leistung` } });
        const anz = Number((this._settings || {}).speicher_anzahl) || 0;
        if (await geraeteSpeichern(liste, { hat_speicher: 1, [vzK]: 0, ...(anz && p + 1 > anz ? { speicher_anzahl: p + 1 } : {}), ...(e.kap_kwh ? { [kwhK]: e.kap_kwh } : {}), ...(e.steuern ? { ep_akku_art: "direkt" } : {}) })) {
          this.$("spk-form").innerHTML = "";
          if (this._loadConfig) await this._loadConfig();
          this._spListe();
        }
        return;
      }
      const hs = c("[data-sphsave]");
      if (hs) {
        const ent = {};
        this.$("spk-form").querySelectorAll("[data-sphr]").forEach((i) => (ent[i.dataset.sphr] = i.value.trim()));
        const set = { hat_speicher: 1 };
        this.$("spk-form").querySelectorAll("[data-sphs]").forEach((i) => (set[i.dataset.sphs] = i.type === "checkbox" ? (i.checked ? 1 : 0) : i.type === "number" ? Number(i.value) : i.value));
        try {
          await this._hass.callWS({ type: "s21_heizung/set_entities", entities: ent });
          if (await this._putSettings(set)) {
            this.$("spk-form").innerHTML = "";
            if (this._loadConfig) await this._loadConfig();
            this._spLaden();
          }
        } catch (x) {
          this.$("spk-fmsg").textContent = x.message || String(x);
        }
        return;
      }
      const kf = c("[data-spkonfl]");
      if (kf) {
        const liste = JSON.parse(JSON.stringify((this._settings || {}).geraete || []));
        const g = liste.find((x) => x.id === kf.dataset.spkonfl);
        if (g) {
          g.steuern = true;
          await geraeteSpeichern(liste, { ep_akku_art: "direkt" });
          kf.textContent = "✓ wird jetzt geregelt";
          kf.disabled = true;
          setTimeout(() => this._spLaden(), 1500);
        }
        return;
      }
      const te = c("[data-sptest]");
      if (te) {
        const g = ((this._settings || {}).geraete || []).find((x) => x.id === te.dataset.sptest);
        msg(te.dataset.sptest, "Verbinde …");
        try {
          const r = await this._hass.callWS({ type: "s21_heizung/geraete", aktion: "testen", geraet: g });
          const w = r.werte || {};
          msg(te.dataset.sptest, r.ok ? `✅ Ladestand ${w.soc != null ? fmt(w.soc) + " %" : "–"}, ${w.akku_w > 15 ? "lädt" : w.akku_w < -15 ? "gibt ab" : "ruht"} ${w.akku_w != null ? W(Math.abs(w.akku_w)) : "–"}${w.pv_w != null ? `, PV ${W(w.pv_w)}` : ""}${w.netz_w != null ? `, Netz ${W(w.netz_w)}` : ""}${w.stand ? ` · Stand ${esc(String(w.stand).slice(11, 16))}` : ""}${w.quelle ? ` · Quelle <b>${w.quelle === "lokal" ? "DTU-Stick lokal ⚡" : "Cloud"}</b>` : ""}${w.hinweis ? `<br><span class="bad-line small">${esc(w.hinweis)}</span>` : ""}${w.steuer_weg ? `<br><span class="small">Umschalten: <b>${w.steuer_weg === "lokal" ? "lokal am Stick ⚡" : "Cloud"}</b></span>` : ""}${w.steuer_hinweis ? `<br><span class="bad-line small">${esc(w.steuer_hinweis)}</span>` : ""}${w.lokal_roh ? `<details class="small"><summary>Lokale Rohdaten (erkannt: ${esc(Object.entries(w.lokal_felder || {}).map(([a, b]) => a + " = " + b).join(", ") || "nichts")})</summary><pre style="white-space:pre-wrap;font-size:11px">${esc(Object.entries(w.lokal_roh).map(([a, b]) => a + ": " + b).join("\n"))}</pre></details>` : ""}${w.roh ? `<details class="small"><summary>Rohdaten der Cloud</summary><pre style="white-space:pre-wrap;font-size:11px">${esc(JSON.stringify(w.roh, null, 1))}</pre></details>` : ""}` : `<span class="bad-line">✗ ${esc(r.fehler)}</span>`);
        } catch (x) {
          msg(te.dataset.sptest, `<span class="bad-line">✗ ${esc(x.message || String(x))}</span>`);
        }
        return;
      }
      const pr = c("[data-spprobe]");
      if (pr) {
        if (!confirm("Probelauf: Der Speicher wird ca. 20 Sekunden mit bis zu 300 W entladen (oder geladen) und danach zurückgestellt. Starten?")) return;
        pr.disabled = true;
        msg(pr.dataset.spprobe, "Probelauf läuft (ca. 25 s) …");
        try {
          const r = await this._hass.callWS({ type: "s21_heizung/geraete", aktion: "probelauf", ziel: pr.dataset.spprobe });
          msg(pr.dataset.spprobe, `${r.urteil === "ok" ? "✅" : r.urteil === "umgekehrt" ? "⚠️" : "ℹ️"} ${esc(r.text)}`);
          if (r.urteil === "umgekehrt" && confirm("Vorzeichen jetzt umkehren?")) {
            const liste = JSON.parse(JSON.stringify((this._settings || {}).geraete || []));
            const g = liste.find((x) => x.id === pr.dataset.spprobe);
            g.vorzeichen_umkehren = !g.vorzeichen_umkehren;
            await geraeteSpeichern(liste);
          }
        } catch (x) {
          msg(pr.dataset.spprobe, `<span class="bad-line">✗ ${esc(x.message || String(x))}</span>`);
        }
        pr.disabled = false;
      }
    });
  };
}
