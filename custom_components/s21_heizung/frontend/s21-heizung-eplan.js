/* Energieplan („eigene KI“): Hausspeicher, Wärmepumpe und Räume nach Preis und Sonne – mit Begründung,
   Handbetrieb und festen Zeitfenstern. Sitzt oben auf der Seite „Fahrplan“. */

const A_NAME = { normal: "Normal", halten: "Halten", laden: "Laden", anheben: "Anheben", sperren: "Sperren", auto: "Automatik" };
const A_ICON = { normal: "▶️", halten: "⏸️", laden: "🔌", anheben: "⬆️", sperren: "⛔", auto: "🤖" };
const TAGE = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"];

export const EP_HTML = `
  <section class="card ep-card">
    <div class="card-head"><h3>⚡ Energieplan</h3><span class="badge" data-k="ep-badge">–</span><button class="ghost small" data-epneu title="Neu rechnen">↻</button></div>
    <div class="ep-aus" data-k="ep-aus" hidden></div>
    <div class="ep-jetzt" data-k="ep-jetzt"></div>
    <div class="gw-stats" data-k="ep-sum"></div>
    <div class="ep-chart" data-k="ep-chart"><p class="dim">Wird gerechnet …</p></div>
    <div class="ep-detail" data-k="ep-detail"><span class="dim small">Auf eine Stunde tippen, um die Begründung zu sehen.</span></div>
    <div class="gw-legend ep-legend"><span><i style="background:#2e9d57"></i>günstig</span><span><i style="background:#e0a030"></i>mittel</span><span><i style="background:#e5534b"></i>teuer</span><span><i style="background:rgba(240,190,40,.55)"></i>Sonne</span><span><i style="background:#3d7be0;height:3px"></i>Speicher %</span><span><i style="background:#888;height:2px"></i>Verbrauch</span></div>
    <h4 class="ep-h">Was geplant ist</h4>
    <div data-k="ep-liste"></div>
    <p class="dim small" data-k="ep-hinweis"></p>
  </section>
  <div class="grid two">
    <section class="card">
      <div class="card-head"><h3>✋ Von Hand</h3></div>
      <div data-k="ep-hand"></div>
    </section>
    <section class="card">
      <div class="card-head"><h3>📅 Feste Zeiten</h3><button class="ghost small" data-epfadd>+ Zeitfenster</button></div>
      <div data-k="ep-fenster"></div>
      <div class="ed-actions static"><button class="primary small" data-epfsave>Speichern</button><span class="ed-msg" data-k="ep-fmsg"></span></div>
      <p class="dim small">Feste Zeiten gehen immer vor – z. B. „Speicher jeden Tag 02–05 Uhr auf 80 % laden“ oder „Wärmepumpe werktags 17–20 Uhr sperren“. Die restlichen Stunden plant die Hauszentrale um diese herum.</p>
    </section>
  </div>
  <section class="card">
    <div class="card-head"><h3>🚗 Verbraucher mit Frist</h3><button class="ghost small" data-eplneu>+ Verbraucher</button></div>
    <p class="dim small">E-Auto bis zur Abfahrt, Warmwasser bis zum Abend, Heizstab, Waschmaschine … – die Hauszentrale legt sie in die günstigsten bzw. sonnigsten Stunden davor und schaltet sie.</p>
    <div data-k="ep-lasten"></div>
    <div class="ed-actions static"><button class="primary small" data-eplsave>Speichern</button><span class="ed-msg" data-k="ep-lmsg"></span></div>
  </section>
  <div class="grid two">
    <section class="card">
      <div class="card-head"><h3>💶 Stromtarif & Netzentgelt</h3><span class="badge" data-k="ep-tbadge">–</span></div>
      <div data-k="ep-tarif"></div>
    </section>
    <section class="card">
      <div class="card-head"><h3>🎯 Plan gegen Wirklichkeit</h3></div>
      <div data-k="ep-kontrolle"></div>
    </section>
  </div>`;

export const EP_CSS = `
.ep-card .card-head { gap: 8px; }
.ep-aus { background: rgba(61,123,224,.10); border-radius: 12px; padding: 10px 14px; margin-bottom: 12px; font-size: 14px; display: flex; gap: 12px; align-items: center; flex-wrap: wrap; }
.ep-aus span { flex: 1; min-width: 220px; }
.ep-jetzt { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 10px; margin-bottom: 14px; }
.ep-pill { border-radius: 12px; padding: 10px 12px; background: rgba(127,127,127,.08); font-size: 13.5px; line-height: 1.4; }
.ep-pill b { font-size: 15px; display: block; }
.ep-pill.laden { background: rgba(46,157,87,.13); } .ep-pill.halten { background: rgba(61,123,224,.13); }
.ep-pill.anheben { background: rgba(240,138,36,.14); } .ep-pill.sperren { background: rgba(229,83,75,.13); }
.ep-chart svg { width: 100%; height: auto; display: block; }
.ep-chart .col { cursor: pointer; } .ep-chart .col:hover rect.hov { fill: rgba(127,127,127,.10); }
.ep-chart text { font-size: 11px; fill: var(--secondary-text-color); }
.ep-detail { min-height: 40px; font-size: 13.5px; margin: 6px 0 4px; padding: 8px 10px; border-radius: 10px; background: rgba(127,127,127,.06); }
.ep-legend i { display: inline-block; width: 14px; height: 10px; border-radius: 3px; margin-right: 5px; vertical-align: middle; }
.ep-h { margin: 14px 0 6px; font-size: 14px; }
.ep-z { display: grid; grid-template-columns: 112px 26px 1fr; gap: 8px; padding: 6px 0; border-bottom: 1px solid rgba(127,127,127,.12); font-size: 13.5px; align-items: baseline; }
.ep-z .zt { font-variant-numeric: tabular-nums; color: var(--secondary-text-color); }
.ep-z small { display: block; color: var(--secondary-text-color); }
.ep-hand-g { margin-bottom: 14px; }
.ep-hand-g h4 { margin: 0 0 6px; font-size: 14px; }
.ep-btns { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 6px; }
.ep-btns button { padding: 7px 12px; border-radius: 10px; border: 1px solid var(--divider-color, #ccc); background: transparent; color: var(--primary-text-color); font: inherit; font-size: 13.5px; cursor: pointer; }
.ep-btns button.sel { background: var(--primary-color, #f08a24); border-color: var(--primary-color, #f08a24); color: #fff; }
.ep-opts { display: flex; gap: 10px; flex-wrap: wrap; align-items: center; font-size: 13px; color: var(--secondary-text-color); }
.ep-opts select, .ep-opts input, .ep-f select, .ep-f input { padding: 5px 8px; border-radius: 8px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: var(--primary-text-color); font: inherit; font-size: 13px; }
.ep-opts input { width: 64px; }
.ep-f { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; padding: 8px 0; border-bottom: 1px solid rgba(127,127,127,.12); }
.ep-f .tg { display: flex; gap: 2px; }
.ep-f .tg button { padding: 3px 6px; border-radius: 6px; border: 1px solid var(--divider-color, #ccc); background: transparent; color: var(--secondary-text-color); font-size: 12px; cursor: pointer; }
.ep-f .tg button.sel { background: var(--primary-color, #f08a24); color: #fff; border-color: transparent; }
.ep-f input[type=time] { width: 92px; } .ep-f input.soc { width: 56px; }
.ep-l { border: 1px solid rgba(127,127,127,.16); border-radius: 12px; padding: 8px 10px; margin: 8px 0; display: flex; flex-wrap: wrap; gap: 8px; align-items: center; font-size: 13px; }
.ep-l input, .ep-l select { padding: 5px 8px; border-radius: 8px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: var(--primary-text-color); font: inherit; font-size: 13px; }
.ep-l input.n { width: 64px; } .ep-l input.e { width: 220px; } .ep-l input[type=time] { width: 92px; }
.ep-l .tg { display: flex; gap: 2px; } .ep-l .tg button { padding: 3px 6px; border-radius: 6px; border: 1px solid var(--divider-color, #ccc); background: transparent; color: var(--secondary-text-color); font-size: 12px; cursor: pointer; }
.ep-l .tg button.sel { background: var(--primary-color, #f08a24); color: #fff; border-color: transparent; }
.ep-kt { width: 100%; border-collapse: collapse; font-size: 13px; font-variant-numeric: tabular-nums; }
.ep-kt th, .ep-kt td { padding: 4px 6px; text-align: right; border-bottom: 1px solid rgba(127,127,127,.12); }
.ep-kt th:first-child, .ep-kt td:first-child { text-align: left; }
.ep-tf { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 8px; margin: 8px 0; }
.ep-tf label { display: flex; flex-direction: column; gap: 3px; font-size: 12.5px; color: var(--secondary-text-color); }
.ep-tf input, .ep-tf select { padding: 6px 8px; border-radius: 8px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: var(--primary-text-color); font: inherit; font-size: 13.5px; }
`;

export function installEplan(cls, h) {
  const { fmt, escapeHtml } = h;
  const esc = escapeHtml;
  const P = cls.prototype;
  const uhr = (iso) => (iso ? new Date(iso).toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" }) : "");
  const tagUhr = (iso) => {
    if (!iso) return "";
    const d = new Date(iso);
    const heute = new Date();
    const morgen = new Date(Date.now() + 864e5);
    const tag = d.toDateString() === heute.toDateString() ? "" : d.toDateString() === morgen.toDateString() ? "morgen " : d.toLocaleDateString("de-DE", { weekday: "short" }) + " ";
    return tag + d.toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" });
  };

  P._epZeigen = async function (neu = false) {
    this._epEvents();
    try {
      this._ep = await this._hass.callWS({ type: "s21_heizung/eplan", aktion: neu ? "neu" : "daten" });
    } catch (e) {
      this.$("ep-chart").innerHTML = `<p class="bad-line">Energieplan nicht verfügbar: ${esc(e.message || String(e))}</p>`;
      return;
    }
    if (!this._epFensterEntwurf) this._epFensterEntwurf = JSON.parse(JSON.stringify(this._ep.fenster || []));
    this._epRender();
  };

  P._epRender = function () {
    const d = this._ep || {};
    const p = d.plan || {};
    const s = this._settings || {};
    const st = p.steuerung || {};
    this.$("ep-badge").textContent = d.aktiv ? (st.akku || st.wp ? "steuert" : "nur Plan") : "Vorschau";
    // Hinweis, wenn aus oder ohne Steuerung
    const aus = this.$("ep-aus");
    let ausTxt = "";
    if (!d.aktiv) ausTxt = `<span><b>Vorschau:</b> So würde die Hauszentrale Speicher${d.hat_wp ? ", Wärmepumpe und Räume" : ""} steuern. Noch wird nichts geschaltet.</span><button class="primary small" data-epan>Energieplan einschalten</button>`;
    else if (!st.akku && p.kap > 0) ausTxt = `<span>Der Speicher wird noch nicht gesteuert – der Plan ist nur eine Empfehlung. Wie dein Wechselrichter angesprochen wird, stellst du auf der Seite <b>🔋 Speicher</b> ein: Hersteller wählen, Verbindung testen.</span><button class="ghost small" data-epset>🔋 Speicher einrichten</button>`;
    aus.innerHTML = ausTxt;
    aus.hidden = !ausTxt;
    if (!p.ok) {
      this.$("ep-chart").innerHTML = `<p class="dim">${esc(p.grund || d.fehler || "Noch kein Plan.")}</p>`;
      this.$("ep-sum").innerHTML = "";
      this.$("ep-liste").innerHTML = "";
      this.$("ep-jetzt").innerHTML = "";
      this._epHand();
      this._epFenster();
      this._epLasten();
      this._epTarif();
      this._epKontrolle();
      return;
    }
    // Jetzt
    const j = d.jetzt || {};
    const h0 = (p.stunden || [])[0] || {};
    const akkuJ = d.aktiv || d.manuell.akku ? j.akku || h0.akku : h0.akku;
    const akkuG = d.aktiv || d.manuell.akku ? j.akku_grund || h0.akku_grund : h0.akku_grund;
    const wpJ = d.aktiv || d.manuell.wp ? j.wp || h0.wp_aktion : h0.wp_aktion;
    const wpG = d.aktiv || d.manuell.wp ? j.wp_grund || h0.wp_grund : h0.wp_grund;
    this.$("ep-jetzt").innerHTML =
      (p.kap > 0 ? `<div class="ep-pill ${esc(akkuJ)}"><b>🔋 Speicher jetzt: ${esc(A_NAME[akkuJ] || akkuJ)}${p.soc_jetzt != null ? ` · ${fmt(p.soc_jetzt)} %` : ""}</b>${esc(akkuG || "")}</div>` : `<div class="ep-pill"><b>🔋 Kein Hausspeicher</b>Geplant wird die Wärmepumpe – und was Strom wann kostet.</div>`) +
      (d.hat_wp ? `<div class="ep-pill ${esc(wpJ)}"><b>♨️ Wärmepumpe jetzt: ${esc(A_NAME[wpJ] || wpJ)}</b>${esc(wpG || (st.wp ? "läuft wie gewohnt" : "Wärmepumpe nach Plan ist aus (Einstellungen › Energieplan)"))}</div>` : "");
    // Zahlen
    const eur = (x) => `${x >= 0 ? "" : "−"}${fmt(Math.abs(x), 2)} €`;
    const ende = (p.stunden || []).slice(-1)[0];
    this.$("ep-sum").innerHTML = `
      <div class="gw-stat"><span>Ersparnis durch den Plan</span><b class="${p.ersparnis >= 0 ? "pos" : "neg"}">${eur(p.ersparnis || 0)}</b><small>bis ${esc(tagUhr(ende && new Date(new Date(ende.t).getTime() + 36e5).toISOString()))} · ${eur(p.kosten || 0)} statt ${eur(p.kosten_ohne || 0)}</small></div>
      <div class="gw-stat"><span>Aus dem Netz laden</span><b>${p.netzladen_kwh ? fmt(p.netzladen_kwh, 1) + " kWh" : "–"}</b><small>${p.netzladen_ct != null ? `zu Ø ${fmt(p.netzladen_ct, 1)} ct` : st.netzladen ? "lohnt gerade nicht" : "nicht eingerichtet"}</small></div>
      <div class="gw-stat"><span>Sonne erwartet</span><b>${fmt(p.pv_kwh || 0, 1)} kWh</b><small>${fmt(p.einsp_kwh || 0, 1)} kWh gehen ins Netz</small></div>
      <div class="gw-stat"><span>${d.hat_wp ? "Wärmepumpe verschoben" : "Netzbezug"}</span><b>${d.hat_wp ? fmt(p.wp_verschoben_kwh || 0, 1) : fmt(p.bezug_kwh || 0, 1)} kWh</b><small>${d.hat_wp ? (p.wp_gelernt ? `Verbrauch gelernt (${p.wp_gelernt} Tage)` : "Verbrauch geschätzt – lernt mit") : "im Planzeitraum"}</small></div>`;
    this._epChart(p);
    // Liste
    const zeilen = [];
    (p.akku_bloecke || []).forEach((b) => {
      if (b.aktion === "normal") return;
      zeilen.push({ von: b.von, bis: b.bis, icon: A_ICON[b.aktion], txt: `Speicher ${A_NAME[b.aktion].toLowerCase()}${b.aktion === "laden" && b.soc_ende != null ? ` bis ${fmt(b.soc_ende)} %` : ""}${b.aktion === "laden" && b.kwh ? ` · ${fmt(b.kwh, 1)} kWh` : ""}`, grund: b.grund });
    });
    (p.wp_bloecke || []).forEach((b) => zeilen.push({ von: b.von, bis: b.bis, icon: A_ICON[b.aktion], txt: `Wärmepumpe ${A_NAME[b.aktion].toLowerCase()}${st.raeume ? (b.aktion === "anheben" ? " · Räume etwas wärmer" : " · Räume etwas kühler") : ""}`, grund: b.grund }));
    (p.lasten || []).forEach((l) => {
      if (!l.stunden || !l.stunden.length) return;
      const ende = new Date(new Date(l.stunden[l.stunden.length - 1]).getTime() + 36e5).toISOString();
      zeilen.push({ von: l.stunden[0], bis: ende, icon: "🚗", txt: `${l.name}: ${fmt(l.kwh, 1)} kWh`, grund: l.grund });
    });
    zeilen.sort((a, b) => a.von.localeCompare(b.von));
    this.$("ep-liste").innerHTML = zeilen.length
      ? zeilen.map((z) => `<div class="ep-z"><span class="zt">${esc(tagUhr(z.von))}–${esc(uhr(z.bis))}</span><span>${z.icon}</span><span><b>${esc(z.txt)}</b><small>${esc(z.grund || "")}</small></span></div>`).join("")
      : `<p class="dim small">Nichts Besonderes: Der Speicher arbeitet normal (Sonne laden, Haus versorgen)${d.hat_wp ? ", die Wärmepumpe läuft wie gewohnt" : ""}. Es gibt keine Stunden, in denen Laden oder Aufheben genug spart.</p>`;
    this.$("ep-hinweis").textContent = [p.hinweis, p.berechnet ? `Gerechnet ${uhr(p.berechnet)} Uhr, rechnet alle 15 Minuten mit dem echten Ladestand neu.` : ""].filter(Boolean).join(" ");
    this._epHand();
    this._epFenster();
    this._epLasten();
    this._epTarif();
    this._epKontrolle();
  };

  P._epChart = function (p) {
    const st = p.stunden || [];
    if (!st.length) return;
    const n = st.length;
    const W = 960, X0 = 34, X1 = 926, H = 250;
    const top = 8, mid = 150, aRow = 178, wRow = 200, lab = 232;
    const dx = (X1 - X0) / n;
    const preise = st.map((x) => x.preis);
    const pmax = Math.max(1, ...preise), pmin = Math.min(0, ...preise);
    const srt = [...preise].sort((a, b) => a - b);
    const q1 = srt[Math.floor(n * 0.3)], q3 = srt[Math.floor(n * 0.7)];
    const yP = (v) => mid - ((v - pmin) / (pmax - pmin || 1)) * (mid - top - 6);
    const eMax = Math.max(0.5, ...st.map((x) => Math.max(x.pv, x.haus + x.wp + x.miner + (x.lasten || 0))));
    const yE = (v) => mid - (v / eMax) * (mid - top - 6);
    const yS = (v) => mid - (v / 100) * (mid - top - 6);
    const hatWp = !!(this._ep || {}).hat_wp;
    let svg = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Energieplan">`;
    // Sonne als Fläche
    let pv = `M${X0},${mid}`;
    st.forEach((x, i) => (pv += ` L${X0 + dx * (i + 0.5)},${yE(x.pv)}`));
    pv += ` L${X1},${mid} Z`;
    svg += `<path d="${pv}" fill="rgba(240,190,40,.35)"/>`;
    st.forEach((x, i) => {
      const xx = X0 + dx * i;
      const farbe = x.preis <= q1 ? "#2e9d57" : x.preis >= q3 ? "#e5534b" : "#e0a030";
      const y = yP(Math.max(x.preis, pmin));
      const y0 = yP(Math.max(0, pmin));
      svg += `<g class="col" data-epi="${i}"><rect class="hov" x="${xx}" y="${top}" width="${dx}" height="${wRow + 16 - top}" fill="transparent"/>`;
      svg += `<rect x="${xx + dx * 0.18}" y="${Math.min(y, y0)}" width="${dx * 0.64}" height="${Math.max(1, Math.abs(y0 - y))}" rx="2" fill="${farbe}" opacity="${x.geschaetzt ? 0.35 : 0.8}"/>`;
      const ac = x.akku === "laden" ? "#2e9d57" : x.akku === "halten" ? "#3d7be0" : "rgba(127,127,127,.18)";
      svg += `<rect x="${xx + 0.5}" y="${aRow}" width="${dx - 1}" height="14" rx="2" fill="${ac}"/>`;
      if (hatWp) {
        const wc = x.wp_aktion === "anheben" ? "#f08a24" : x.wp_aktion === "sperren" ? "#e5534b" : "rgba(127,127,127,.18)";
        svg += `<rect x="${xx + 0.5}" y="${wRow}" width="${dx - 1}" height="14" rx="2" fill="${wc}"/>`;
      }
      if (x.fest) svg += `<circle cx="${xx + dx / 2}" cy="${aRow - 5}" r="2.2" fill="var(--primary-text-color)"/>`;
      svg += `</g>`;
      const t = new Date(x.t);
      if (t.getHours() % 3 === 0 || i === 0) svg += `<text x="${xx + 1}" y="${lab}">${t.getHours() === 0 ? t.toLocaleDateString("de-DE", { weekday: "short" }) : String(t.getHours()).padStart(2, "0")}</text>`;
      if (t.getHours() === 0 && i > 0) svg += `<line x1="${xx}" x2="${xx}" y1="${top}" y2="${wRow + 14}" stroke="rgba(127,127,127,.4)" stroke-dasharray="3 3"/>`;
    });
    // Verbrauch
    svg += `<polyline fill="none" stroke="#888" stroke-width="1.6" points="${st.map((x, i) => `${X0 + dx * (i + 0.5)},${yE(x.haus + x.wp + x.miner + (x.lasten || 0))}`).join(" ")}"/>`;
    // Ladestand
    if (st[0].soc != null) svg += `<polyline fill="none" stroke="#3d7be0" stroke-width="2.6" stroke-linejoin="round" points="${st.map((x, i) => `${X0 + dx * (i + 1)},${yS(x.soc)}`).join(" ")}"/>`;
    // Achsen
    svg += `<text x="2" y="${top + 10}">${fmt(pmax, 0)} ct</text><text x="2" y="${mid}">${fmt(pmin, 0)}</text>`;
    if (st[0].soc != null) svg += `<text x="${X1 + 4}" y="${top + 10}">100%</text><text x="${X1 + 4}" y="${mid}">0%</text>`;
    svg += `<text x="2" y="${aRow + 11}">🔋</text>${hatWp ? `<text x="2" y="${wRow + 11}">♨️</text>` : ""}`;
    svg += `</svg>`;
    this.$("ep-chart").innerHTML = svg;
  };

  P._epDetail = function (i) {
    const x = ((this._ep || {}).plan || {}).stunden[i];
    if (!x) return;
    const ende = new Date(new Date(x.t).getTime() + 36e5).toISOString();
    this.$("ep-detail").innerHTML = `<b>${esc(tagUhr(x.t))}–${esc(uhr(ende))}</b> · Strom ${fmt(x.preis, 1)} ct${x.geschaetzt ? " (geschätzt)" : ""} · Sonne ${fmt(x.pv, 1)} kWh · Verbrauch ${fmt(x.haus + x.wp + x.miner + (x.lasten || 0), 1)} kWh${x.lasten ? ` (davon ${fmt(x.lasten, 1)} kWh ${esc((x.lasten_ids || []).join(", "))})` : ""}${x.soc != null ? ` · Speicher danach ${fmt(x.soc)} %` : ""}<br>
      🔋 <b>${esc(A_NAME[x.akku] || x.akku)}</b> – ${esc(x.akku_grund || "")}${(this._ep || {}).hat_wp ? `<br>♨️ <b>${esc(A_NAME[x.wp_aktion] || x.wp_aktion)}</b>${x.wp_grund ? " – " + esc(x.wp_grund) : ""} (${fmt(x.wp, 1)} kWh${Math.abs(x.wp - x.wp0) > 0.05 ? `, sonst ${fmt(x.wp0, 1)}` : ""})` : ""}`;
  };

  /* ---------- Verbraucher mit Frist ---------- */
  const L_ART = { auto: "🚗 E-Auto", ww: "🚿 Warmwasser", heizstab: "🔥 Heizstab", geraet: "🔌 Sonstiges (Pool, Klimagerät …)" };
  P._epLasten = function () {
    const box = this.$("ep-lasten");
    if (!box || box.contains(this.shadowRoot.activeElement)) return;
    if (!this._epLEntwurf) this._epLEntwurf = JSON.parse(JSON.stringify((this._settings || {}).ep_lasten || []));
    const plan = ((this._ep || {}).plan || {}).lasten || [];
    const lauf = (this._ep || {}).lasten_lauf || {};
    const opts = (doms) => Object.keys(this._hass.states).filter((id) => doms.includes(id.split(".")[0])).sort().map((id) => `<option value="${id}">${esc(this._hass.states[id].attributes.friendly_name || "")}</option>`).join("");
    if (!this._epDl) {
      this._epDl = true;
      box.insertAdjacentHTML("afterend", `<datalist id="ep-dl-sw">${opts(["switch", "input_boolean", "script", "button", "light"])}</datalist><datalist id="ep-dl-sen">${opts(["sensor"])}</datalist>`);
    }
    box.innerHTML = this._epLEntwurf.length
      ? this._epLEntwurf.map((l, i) => {
          const info = plan.find((x) => x.id === l.id);
          const auto = l.art === "auto";
          return `<div class="ep-l" data-epl="${i}">
            <select data-lf="art">${Object.entries(L_ART).map(([k, t]) => `<option value="${k}" ${l.art === k ? "selected" : ""}>${t}</option>`).join("")}</select>
            <input data-lf="name" value="${esc(l.name || "")}" placeholder="Name" style="width:130px">
            ${auto ? `Akku <input class="n" type="number" data-lf="akku_kwh" value="${esc(String(l.akku_kwh ?? 60))}"> kWh · bis <input class="n" type="number" data-lf="ziel_soc" value="${esc(String(l.ziel_soc ?? 80))}"> %` : `<input class="n" type="number" step="0.5" data-lf="kwh" value="${esc(String(l.kwh ?? 4))}"> kWh`}
            mit <input class="n" type="number" step="0.1" data-lf="kw" value="${esc(String(l.kw ?? (auto ? 11 : 2)))}"> kW ·
            ab <input type="time" data-lf="ab" value="${esc(l.ab || "")}"> fertig bis <input type="time" data-lf="bis" value="${esc(l.bis || "07:00")}">
            <span class="tg">${TAGE.map((t, k) => `<button data-lftag="${k}" class="${(l.tage || [0, 1, 2, 3, 4, 5, 6]).includes(k) ? "sel" : ""}">${t}</button>`).join("")}</span>
            <input class="e" list="ep-dl-sw" data-lf="schalter" value="${esc(l.schalter || "")}" placeholder="Schalter (switch./script.…)">
            ${auto ? `<input class="e" list="ep-dl-sen" data-lf="soc_entitaet" value="${esc(l.soc_entitaet || "")}" placeholder="Ladestand des Autos (optional)">` : ""}
            ${l.art === "ww" ? `Legionellen <select data-lf="legio_tag"><option value="-1">nie</option>${TAGE.map((t, k) => `<option value="${k}" ${Number(l.legio_tag) === k ? "selected" : ""}>${t}</option>`).join("")}</select> +<input class="n" type="number" step="0.5" data-lf="legio_kwh" value="${esc(String(l.legio_kwh ?? 2))}"> kWh` : ""}
            <label class="chk"><input type="checkbox" data-lf="aus_hausakku" ${l.aus_hausakku ?? !auto ? "checked" : ""}> darf aus dem Hausspeicher</label>
            <label class="chk"><input type="checkbox" data-lf="an" ${l.an !== false ? "checked" : ""}> an</label>
            <button class="ghost small" data-lfdel>🗑</button>
            ${info ? `<div style="flex-basis:100%" class="dim small">📅 ${esc(info.grund || "")}${lauf[l.id] && lauf[l.id].kwh ? ` · schon ${fmt(lauf[l.id].kwh, 1)} kWh` : ""}</div>` : ""}
          </div>`;
        }).join("")
      : `<p class="dim small">Noch keine Verbraucher eingetragen.</p>`;
  };
  P._epLLesen = function () {
    this.$("ep-lasten").querySelectorAll("[data-epl]").forEach((z) => {
      const l = this._epLEntwurf[Number(z.dataset.epl)];
      z.querySelectorAll("[data-lf]").forEach((el) => {
        const k = el.dataset.lf;
        l[k] = el.type === "checkbox" ? el.checked : el.type === "number" || k === "legio_tag" ? Number(el.value) : el.value.trim();
      });
    });
  };

  /* ---------- Tarif & Netzentgelt (§ 14a Modul 3) ---------- */
  P._epTarif = function () {
    const box = this.$("ep-tarif");
    if (!box || box.contains(this.shadowRoot.activeElement)) return;
    const s = this._settings || {};
    const kat = this._epKat || {};
    if (!this._epKat && !this._epKatLaedt) {
      this._epKatLaedt = true;
      this._hass.callWS({ type: "s21_heizung/geraete", aktion: "katalog" }).then((k) => {
        this._epKat = k;
        this._epTarif();
      }).catch(() => {});
    }
    const m3 = (this._epM3 = this._epM3 || JSON.parse(JSON.stringify(s.netz_m3 && s.netz_m3.fenster ? s.netz_m3 : { aktiv: false, standard_ct: 10, hoch_ct: 15, niedrig_ct: 3, fenster: [{ stufe: "hoch", von: "17:00", bis: "21:00", quartale: [1, 2, 3, 4] }, { stufe: "niedrig", von: "00:00", bis: "06:00", quartale: [1, 2, 3, 4] }] })));
    const dyn = s.tarif_art === "dynamisch";
    this.$("ep-tbadge").textContent = dyn ? "dynamisch" : "fest";
    const q = s.tarif_quelle || "sensor";
    box.innerHTML = `
      ${dyn ? `<p class="small">${kat.preise_quelle ? `Preise: <b>${esc(kat.preise_quelle)}</b> · ${kat.preise_n || 0} Stunden` : "Preise werden geladen …"}${kat.preise_fehler ? `<br><span class="bad-line">${esc(kat.preise_fehler)}</span>` : ""}</p>
      <div class="ep-tf">
        <label>Preisquelle<select data-tf="tarif_quelle">${[["boerse", "Börse (energy-charts.info)"], ["awattar", "aWATTar"], ["tibber", "Tibber"], ["sensor", "Preis-Sensor aus Home Assistant"]].map(([v, t]) => `<option value="${v}" ${q === v ? "selected" : ""}>${t}</option>`).join("")}</select></label>
        <label>Anbieter<select data-tf="tarif_anbieter"><option value="">–</option>${(kat.tarife || []).map((a) => `<option value="${esc(a.id)}" ${s.tarif_anbieter === a.id ? "selected" : ""}>${esc(a.land)} · ${esc(a.name)}</option>`).join("")}</select></label>
        ${q !== "sensor" ? `<label>Gebotszone<select data-tf="tarif_zone">${(kat.zonen || [["DE-LU", "Deutschland"]]).map(([z, n]) => `<option value="${z}" ${(s.tarif_zone || "DE-LU") === z ? "selected" : ""}>${esc(n)}</option>`).join("")}</select></label>
        <label>Aufschlag brutto (ct/kWh)<input type="number" step="0.1" data-tf="tarif_aufschlag_ct" value="${esc(String(s.tarif_aufschlag_ct ?? 19))}"></label>
        <label>MwSt auf Börsenpreis (%)<input type="number" step="1" data-tf="tarif_mwst_pct" value="${esc(String(s.tarif_mwst_pct ?? 19))}"></label>` : ""}
        ${q === "tibber" ? `<label>Tibber-Zugangsschlüssel<input type="password" autocomplete="new-password" data-tf="tibber_token" value="${esc(s.tibber_token || "")}"></label>` : ""}
      </div>` : `<p class="dim small">Fester Strompreis (${fmt((Number(s.strompreis) || 0) * 100, 1)} ct/kWh). Für einen dynamischen Tarif: ⚙ Einstellungen › Strom & Speicher › Stromtarif auf „Dynamisch“ – oder im Einrichtungs-Assistenten.</p>`}
      <h4 class="ep-h">Netzentgelt nach Uhrzeit (§ 14a Modul 3)</h4>
      <label class="chk"><input type="checkbox" data-m3="aktiv" ${m3.aktiv ? "checked" : ""}> Mein Netzbetreiber hat zeitvariable Netzentgelte (steuerbare Verbrauchseinrichtung)</label>
      ${m3.aktiv ? `<div class="ep-tf">
        <label>Standard (ct/kWh brutto)<input type="number" step="0.01" data-m3="standard_ct" value="${esc(String(m3.standard_ct))}"></label>
        <label>Hochtarif<input type="number" step="0.01" data-m3="hoch_ct" value="${esc(String(m3.hoch_ct))}"></label>
        <label>Niedertarif<input type="number" step="0.01" data-m3="niedrig_ct" value="${esc(String(m3.niedrig_ct))}"></label></div>
        ${m3.fenster.map((f, i) => `<div class="ep-f" data-m3f="${i}"><select data-m3ff="stufe"><option value="hoch" ${f.stufe === "hoch" ? "selected" : ""}>Hochtarif</option><option value="niedrig" ${f.stufe === "niedrig" ? "selected" : ""}>Niedertarif</option></select>
          <input type="time" data-m3ff="von" value="${esc(f.von)}">–<input type="time" data-m3ff="bis" value="${esc(f.bis)}">
          <span class="tg">${[1, 2, 3, 4].map((qq) => `<button data-m3q="${qq}" class="${f.quartale.includes(qq) ? "sel" : ""}">Q${qq}</button>`).join("")}</span><button class="ghost small" data-m3del>🗑</button></div>`).join("")}
        <button class="ghost small" data-m3add>+ Zeitfenster</button>
        <p class="dim small">Die Zeiten und Preise stehen im Preisblatt deines Netzbetreibers (je Quartal). Sie fließen in jeden Stundenpreis ein.</p>` : ""}
      <div class="ed-actions static"><button class="primary small" data-tfsave>Speichern</button><span class="ed-msg" data-k="ep-tfmsg"></span></div>`;
  };
  P._epM3Lesen = function () {
    const m3 = this._epM3;
    const box = this.$("ep-tarif");
    box.querySelectorAll("[data-m3]").forEach((el) => (m3[el.dataset.m3] = el.type === "checkbox" ? el.checked : Number(el.value)));
    box.querySelectorAll("[data-m3f]").forEach((z) => {
      const f = m3.fenster[Number(z.dataset.m3f)];
      z.querySelectorAll("[data-m3ff]").forEach((el) => (f[el.dataset.m3ff] = el.value));
    });
  };

  /* ---------- Plan gegen Wirklichkeit ---------- */
  P._epKontrolle = function () {
    const box = this.$("ep-kontrolle");
    if (!box) return;
    const k = (this._ep || {}).kontrolle || {};
    const tage = k.tage || [];
    const eur = (x) => `${fmt(x, 2)} €`;
    box.innerHTML = `
      <div class="gw-stats" style="grid-template-columns:repeat(3,minmax(0,1fr))">
        <div class="gw-stat"><span>Sonne getroffen</span><b>${k.pv_treffer != null ? fmt(k.pv_treffer) + " %" : "–"}</b><small>Prognose gegen echte Erzeugung</small></div>
        <div class="gw-stat"><span>Verbrauch getroffen</span><b>${k.haus_treffer != null ? fmt(k.haus_treffer) + " %" : "–"}</b><small>Korrektur ×${fmt(k.haus_faktor || 1, 2)}</small></div>
        <div class="gw-stat"><span>Speicher-Wirkungsgrad</span><b>${k.wirkungsgrad ? fmt(k.wirkungsgrad) + " %" : "–"}</b><small>${k.wirkungsgrad ? "gemessen – wird im Plan verwendet" : "wird gemessen"}</small></div>
      </div>
      ${tage.length ? `<table class="ep-kt"><tr><th>Tag</th><th>Kosten Plan</th><th>Kosten echt</th><th>Sonne Plan / echt</th><th>Verbrauch Plan / echt</th></tr>${tage.slice().reverse().map((d) => `<tr><td>${esc(new Date(d.tag).toLocaleDateString("de-DE", { weekday: "short", day: "2-digit", month: "2-digit" }))}</td><td>${eur(d.kosten_plan)}</td><td>${eur(d.kosten_ist)}</td><td>${fmt(d.pv_plan, 1)} / ${fmt(d.pv_ist, 1)} kWh</td><td>${fmt(d.haus_plan, 1)} / ${fmt(d.haus_ist, 1)} kWh</td></tr>`).join("")}</table>`
        : `<p class="dim small">Jeden Tag rechnet die Hauszentrale nach, was der Plan erwartet hat und was wirklich war – und korrigiert sich damit selbst (Verbrauch, Speicher-Wirkungsgrad). Die erste Zeile erscheint nach einem vollen Tag mit eingeschaltetem Energieplan.</p>`}`;
  };

  /* ---------- Handbetrieb ---------- */
  P._epHand = function () {
    const d = this._ep || {};
    const p = d.plan || {};
    const m = d.manuell || {};
    const s = this._settings || {};
    const box = this.$("ep-hand");
    if (box.contains(this.shadowRoot.activeElement)) return;
    const reihe = (geraet, aktionen) => {
      const cur = (m[geraet] || {}).modus || "auto";
      return `<div class="ep-btns">${["auto", ...aktionen].map((a) => `<button data-ephand="${geraet}:${a}" class="${cur === a ? "sel" : ""}">${A_ICON[a]} ${A_NAME[a]}</button>`).join("")}</div>`;
    };
    const dauer = (g) => `<label>für <select data-epdauer="${g}">${[1, 2, 3, 4, 6, 8, 12, 24].map((x) => `<option value="${x}" ${x === (this._epDauer || {})[g] || (x === 2 && !(this._epDauer || {})[g]) ? "selected" : ""}>${x} h</option>`).join("")}</select></label>`;
    const status = (g) => (m[g] ? `<span>✋ ${esc(A_NAME[m[g].modus])} bis ${esc(uhr(m[g].bis))} Uhr${m[g].modus === "laden" && m[g].soc ? ` · bis ${fmt(m[g].soc)} %` : ""}</span>` : `<span>🤖 Automatik${d.aktiv ? "" : " (Energieplan aus – es wird nichts geschaltet)"}</span>`);
    let optHinweis = "";
    const modusEid = (this._cfg || {}).akku_modus;
    if (s.ep_akku_art === "select" && modusEid && this._hass.states[modusEid]) {
      const o = this._hass.states[modusEid].attributes.options || [];
      if (o.length) optHinweis = `<p class="dim small">Betriebsarten deines Wechselrichters: ${o.map((x) => `„${esc(x)}“`).join(", ")} – in den Einstellungen „Normal“, „Halten“ und „Laden“ zuordnen.</p>`;
    }
    const akkuOk = p.kap > 0 || (s.ep_akku_art && s.ep_akku_art !== "keine");
    box.innerHTML = `
      ${akkuOk ? `<div class="ep-hand-g"><h4>🔋 Hausspeicher</h4>${reihe("akku", ["laden", "halten", "normal"])}
        <div class="ep-opts">${dauer("akku")}<label>laden bis <input type="number" min="10" max="100" step="5" data-epsoc value="${esc(String((m.akku || {}).soc || s.ep_ziel_soc || 90))}"> %</label>${status("akku")}</div>
        ${(p.steuerung || {}).akku ? "" : `<p class="dim small">Noch keine Speicher-Steuerung eingerichtet – Einstellungen › Strom & Speicher › Energieplan.</p>`}${optHinweis}</div>` : ""}
      ${d.hat_wp ? `<div class="ep-hand-g"><h4>♨️ Wärmepumpe</h4>${reihe("wp", ["anheben", "sperren", "normal"])}
        <div class="ep-opts">${dauer("wp")}${status("wp")}</div>
        <p class="dim small">${(p.steuerung || {}).wp_sg ? "Über SG-Ready: Anheben = Einschaltempfehlung, Sperren = Sperre (höchstens 2 h am Stück empfohlen)." : Number(s.ep_raeume) ? "Ohne SG-Ready: Die Räume werden etwas wärmer bzw. kühler gestellt." : "Für die Steuerung SG-Ready-Kontakte zuordnen oder „Räume folgen dem Plan“ einschalten."}</p></div>` : ""}
      ${!akkuOk && !d.hat_wp ? `<p class="dim">Weder Speicher noch Wärmepumpe eingerichtet.</p>` : ""}`;
  };

  /* ---------- Feste Zeitfenster ---------- */
  P._epFenster = function () {
    const box = this.$("ep-fenster");
    if (box.contains(this.shadowRoot.activeElement)) return;
    const d = this._ep || {};
    const liste = this._epFensterEntwurf || [];
    const akt = (g) => (g === "akku" ? ["laden", "halten", "normal"] : ["anheben", "sperren", "normal"]);
    box.innerHTML = liste.length
      ? liste.map((f, i) => `<div class="ep-f" data-epf="${i}">
          <select data-ff="geraet"><option value="akku" ${f.geraet === "akku" ? "selected" : ""}>🔋 Speicher</option>${d.hat_wp || f.geraet === "wp" ? `<option value="wp" ${f.geraet === "wp" ? "selected" : ""}>♨️ Wärmepumpe</option>` : ""}</select>
          <select data-ff="aktion">${akt(f.geraet).map((a) => `<option value="${a}" ${f.aktion === a ? "selected" : ""}>${A_NAME[a]}</option>`).join("")}</select>
          ${f.geraet === "akku" && f.aktion === "laden" ? `<span>bis <input class="soc" type="number" min="10" max="100" step="5" data-ff="soc" value="${esc(String(f.soc || 90))}"> %</span>` : ""}
          <input type="time" data-ff="von" value="${esc(f.von || "02:00")}">–<input type="time" data-ff="bis" value="${esc(f.bis || "05:00")}">
          <span class="tg">${TAGE.map((t, k) => `<button data-fftag="${k}" class="${(f.tage || []).includes(k) ? "sel" : ""}">${t}</button>`).join("")}</span>
          <label class="chk"><input type="checkbox" data-ff="an" ${f.an !== false ? "checked" : ""}> an</label>
          <button class="ghost small" data-ffdel title="Löschen">🗑</button></div>`).join("")
      : `<p class="dim small">Keine festen Zeiten – die Hauszentrale plant alles selbst.</p>`;
  };

  P._epFensterLesen = function () {
    this.$("ep-fenster").querySelectorAll("[data-epf]").forEach((z) => {
      const f = this._epFensterEntwurf[Number(z.dataset.epf)];
      z.querySelectorAll("[data-ff]").forEach((el) => {
        const k = el.dataset.ff;
        f[k] = k === "an" ? el.checked : k === "soc" ? Number(el.value) : el.value;
      });
    });
  };

  P._epEvents = function () {
    const root = this.shadowRoot.querySelector('.view[data-view="fahrplan"]');
    if (!root || root._epOk) return;
    root._epOk = true;
    root.addEventListener("click", async (ev) => {
      const t = ev.target;
      const c = (s) => t.closest(s);
      if (c("[data-epneu]")) return this._epZeigen(true);
      const col = c(".ep-chart .col");
      if (col) return this._epDetail(Number(col.dataset.epi));
      if (c("[data-epan]")) {
        if (await this._putSettings({ ep_aktiv: 1 })) return this._epZeigen(true);
        return;
      }
      if (c("[data-epset]")) {
        if (this._settings && (Number(this._settings.hat_speicher) || (this._cfg || {}).speicher_soc)) return this._setView("speicher");
        this._bzKat = "strom";
        try {
          localStorage.setItem("s21_bzkat", "strom");
        } catch (e) {}
        this._setView("settings");
        this._buildSettingsForm();
        return;
      }
      const hb = c("[data-ephand]");
      if (hb) {
        const [geraet, modus] = hb.dataset.ephand.split(":");
        const dauerEl = this.$("ep-hand").querySelector(`[data-epdauer="${geraet}"]`);
        const socEl = this.$("ep-hand").querySelector("[data-epsoc]");
        hb.disabled = true;
        try {
          this._ep = await this._hass.callWS({ type: "s21_heizung/eplan", aktion: "manuell", geraet, modus, stunden: Number(dauerEl ? dauerEl.value : 2), ...(geraet === "akku" && socEl ? { soc: Number(socEl.value) } : {}) });
          this._epRender();
        } catch (e) {
          alert(e.message || String(e));
          hb.disabled = false;
        }
        return;
      }
      if (c("[data-epfadd]")) {
        this._epFensterLesen();
        this._epFensterEntwurf.push({ geraet: "akku", aktion: "laden", von: "02:00", bis: "05:00", tage: [0, 1, 2, 3, 4, 5, 6], soc: 80, an: true });
        return this._epFenster();
      }
      if (c("[data-ffdel]")) {
        this._epFensterLesen();
        this._epFensterEntwurf.splice(Number(c("[data-epf]").dataset.epf), 1);
        return this._epFenster();
      }
      const tg = c("[data-fftag]");
      if (tg) {
        this._epFensterLesen();
        const f = this._epFensterEntwurf[Number(c("[data-epf]").dataset.epf)];
        const k = Number(tg.dataset.fftag);
        f.tage = (f.tage || []).includes(k) ? f.tage.filter((x) => x !== k) : [...(f.tage || []), k].sort();
        return this._epFenster();
      }
      if (c("[data-eplneu]")) {
        this._epLLesen();
        this._epLEntwurf.push({ art: "ww", name: "Warmwasser", kwh: 4, kw: 2, bis: "18:00", ab: "", tage: [0, 1, 2, 3, 4, 5, 6], schalter: "", aus_hausakku: true, an: true });
        return this._epLasten();
      }
      if (c("[data-lfdel]")) {
        this._epLLesen();
        this._epLEntwurf.splice(Number(c("[data-epl]").dataset.epl), 1);
        return this._epLasten();
      }
      const ltg = c("[data-lftag]");
      if (ltg) {
        this._epLLesen();
        const l = this._epLEntwurf[Number(c("[data-epl]").dataset.epl)];
        const k = Number(ltg.dataset.lftag);
        const tage = l.tage || [0, 1, 2, 3, 4, 5, 6];
        l.tage = tage.includes(k) ? tage.filter((x) => x !== k) : [...tage, k].sort();
        return this._epLasten();
      }
      if (c("[data-eplsave]")) {
        this._epLLesen();
        const msg = this.$("ep-lmsg");
        if (await this._putSettings({ ep_lasten: this._epLEntwurf })) {
          this._epLEntwurf = JSON.parse(JSON.stringify(this._settings.ep_lasten || []));
          msg.textContent = "✓ Gespeichert";
          return this._epZeigen(true);
        }
        return;
      }
      if (c("[data-m3add]")) {
        this._epM3Lesen();
        this._epM3.fenster.push({ stufe: "hoch", von: "17:00", bis: "20:00", quartale: [1, 2, 3, 4] });
        return this._epTarif();
      }
      if (c("[data-m3del]")) {
        this._epM3Lesen();
        this._epM3.fenster.splice(Number(c("[data-m3f]").dataset.m3f), 1);
        return this._epTarif();
      }
      const m3q = c("[data-m3q]");
      if (m3q) {
        this._epM3Lesen();
        const f = this._epM3.fenster[Number(c("[data-m3f]").dataset.m3f)];
        const qq = Number(m3q.dataset.m3q);
        f.quartale = f.quartale.includes(qq) ? f.quartale.filter((x) => x !== qq) : [...f.quartale, qq].sort();
        return this._epTarif();
      }
      if (c("[data-tfsave]")) {
        this._epM3Lesen();
        const neu = { netz_m3: this._epM3 };
        this.$("ep-tarif").querySelectorAll("[data-tf]").forEach((el) => (neu[el.dataset.tf] = el.type === "number" ? Number(el.value) : el.value));
        const msg = this.$("ep-tfmsg");
        if (await this._putSettings(neu)) {
          msg.textContent = "✓ Gespeichert – Preise werden neu geladen";
          this._epKat = null;
          this._epKatLaedt = false;
          setTimeout(() => this._epZeigen(true), 3000);
        }
        return;
      }
      if (c("[data-epfsave]")) {
        this._epFensterLesen();
        const msg = this.$("ep-fmsg");
        if (await this._putSettings({ ep_fenster: this._epFensterEntwurf })) {
          this._epFensterEntwurf = JSON.parse(JSON.stringify(this._settings.ep_fenster || []));
          msg.textContent = "✓ Gespeichert";
          return this._epZeigen(true);
        }
        msg.textContent = "";
      }
    });
    root.addEventListener("change", (ev) => {
      const t = ev.target;
      if (t.dataset.epdauer) {
        this._epDauer = { ...(this._epDauer || {}), [t.dataset.epdauer]: Number(t.value) };
        return;
      }
      if (t.dataset.lf === "art") {
        this._epLLesen();
        return this._epLasten();
      }
      if (t.dataset.m3 === "aktiv") {
        this._epM3Lesen();
        return this._epTarif();
      }
      if (t.dataset.tf === "tarif_quelle" || t.dataset.tf === "tarif_anbieter") {
        const a = ((this._epKat || {}).tarife || []).find((x) => x.id === t.value);
        if (t.dataset.tf === "tarif_anbieter" && a) {
          const sel = this.$("ep-tarif").querySelector('[data-tf="tarif_quelle"]');
          if (sel) sel.value = a.quelle;
        }
        return;
      }
      if (t.dataset.ff === "geraet" || t.dataset.ff === "aktion") {
        this._epFensterLesen();
        const f = this._epFensterEntwurf[Number(t.closest("[data-epf]").dataset.epf)];
        if (t.dataset.ff === "geraet") f.aktion = f.geraet === "akku" ? "laden" : "sperren";
        this._epFenster();
      }
    });
  };
}
