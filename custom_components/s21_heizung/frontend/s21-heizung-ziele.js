/* Hauszentrale – Ziele mit Autopilot, Energiefluss-Rückblick (Sankey), Einstellungs-Vorschau, Notbetrieb-Hinweis */

export const ZIEL_HTML = `
    <section class="card zl-card" data-k="zl-card">
      <div class="card-head"><h3>🎯 Ziele</h3><div class="r-kopf"><span class="dim small">Autopilot</span><button class="ghost small sg-schalt" data-k="zl-auto">–</button></div></div>
      <div data-k="zl-body"><p class="dim">Lädt …</p></div>
      <details class="zl-form" data-k="zl-details">
        <summary>✎ Ziele einstellen</summary>
        <div class="zl-grid">
          <label>Sats-Ziel<span><input type="number" min="0" step="1000" data-zl="ziel_sats" placeholder="z. B. 1000000"> Sats</span></label>
          <label>erreichen bis<span><input type="date" data-zl="ziel_sats_bis"></span></label>
          <label>Netzstrom für die Miner höchstens<span><input type="number" min="0" step="5" data-zl="ziel_netz_eur" placeholder="0 = kein Budget"> € / Monat</span></label>
          <label>Aufholen mit Netzstrom nur unter<span><input type="number" min="0" step="0.5" data-zl="ziel_max_ct"> ct/kWh</span></label>
        </div>
        <p class="dim small">0 bzw. leer = Ziel aus. Gezählt wird ab dem Tag, an dem du das Sats-Ziel festlegst.</p>
        <div class="ed-actions static"><button class="primary" data-k="zl-save">Speichern</button><button class="ghost" data-k="zl-weg">Ziele löschen</button><span class="ed-msg" data-k="zl-msg"></span></div>
      </details>
      <p class="dim small"><b>Autopilot:</b> Liegt das Sats-Ziel zurück, mint der Miner in günstigen Stunden (unter deiner ct-Grenze) auch mit Netzstrom. Ist das Netzstrom-Budget des Monats aufgebraucht, läuft er nur noch mit PV. Push bei 80 % und 100 % des Budgets und wenn das Ziel erreicht ist.</p>
    </section>`;

export const NB_HTML = `<div class="demo-bar nb-bar" data-k="nb-bar" hidden>🛟 <b>Notbetrieb</b> – <span data-k="nb-text"></span> <button class="ghost small" data-k="nb-warum">Warum?</button></div>`;

export const ZIEL_CSS = `
.zl-card { display: flex; flex-direction: column; gap: 10px; }
.zl-block { display: flex; flex-direction: column; gap: 6px; padding: 10px 12px; border-radius: 12px; background: rgba(127,127,127,.07); }
.zl-kopf { display: flex; justify-content: space-between; align-items: baseline; gap: 8px; flex-wrap: wrap; }
.zl-kopf b { font-size: 18px; }
.zl-bar { position: relative; height: 14px; border-radius: 7px; background: rgba(127,127,127,.18); overflow: visible; }
.zl-bar i { display: block; height: 100%; border-radius: 7px; background: #f08a24; }
.zl-bar i.netz { background: #2e9d57; } .zl-bar i.netz.knapp { background: #e0a100; } .zl-bar i.netz.aufgebraucht { background: #c2554d; }
.zl-bar .soll { position: absolute; top: -4px; bottom: -4px; width: 2px; background: var(--primary-text-color, #222); opacity: .55; }
.zl-kv { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 6px 14px; font-size: 13px; }
.zl-kv small { display: block; color: var(--secondary-text-color); font-size: 11.5px; }
.zl-kv b { font-size: 15px; }
.zl-badge { font-size: 12px; font-weight: 700; padding: 2px 9px; border-radius: 999px; }
.zl-badge.im_plan, .zl-badge.erreicht, .zl-badge.ok { background: rgba(46,157,87,.15); color: #2e9d57; }
.zl-badge.rueckstand, .zl-badge.knapp { background: rgba(224,161,0,.16); color: #b37f00; }
.zl-badge.verpasst, .zl-badge.aufgebraucht { background: rgba(194,85,77,.14); color: #c2554d; }
.zl-hinweis { font-size: 13px; background: rgba(31,136,229,.09); border-radius: 10px; padding: 7px 10px; }
.zl-form summary { cursor: pointer; font-weight: 600; }
.zl-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 10px 16px; margin: 10px 0 6px; }
.zl-grid label { display: flex; flex-direction: column; gap: 3px; font-size: 13px; }
.zl-grid label span { display: flex; align-items: center; gap: 6px; }
.zl-grid input { width: 150px; }
.ef-kopf-r { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.ef-tabs button { padding: 4px 10px; font-size: 13px; }
.sk { width: 100%; height: auto; display: block; }
.sk text { font-size: 12px; fill: var(--primary-text-color, #222); }
.sk text.v { font-weight: 700; }
.sk text.s { fill: var(--secondary-text-color, #777); font-size: 11px; }
.sk .lk { opacity: .38; } .sk .lk:hover { opacity: .65; }
.sk-sum { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 8px; margin-bottom: 8px; }
.sk-sum > div { background: rgba(127,127,127,.08); border-radius: 10px; padding: 6px 10px; display: flex; flex-direction: column; }
.sk-sum small { color: var(--secondary-text-color); font-size: 11.5px; } .sk-sum b { font-size: 17px; }
.sk-nav { display: flex; align-items: center; justify-content: center; gap: 10px; margin: 4px 0 8px; font-size: 13px; }
.sk-zwei { display: grid; grid-template-columns: minmax(0, 3fr) minmax(0, 2fr); gap: 16px; align-items: start; }
@media (max-width: 900px) { .sk-zwei { grid-template-columns: 1fr; } }
.sk-zwei h4 { margin: 0 0 4px; font-size: 13px; color: var(--secondary-text-color); font-weight: 600; }
.vs-zeile { font-size: 12px; margin-top: 4px; color: var(--secondary-text-color); min-height: 15px; }
.vs-zeile b.plus { color: #2e9d57; } .vs-zeile b.minus { color: #c2554d; }
.vs-box { border-radius: 12px; background: rgba(31,136,229,.08); padding: 10px 12px; font-size: 13px; display: flex; flex-direction: column; gap: 6px; margin: 8px 0; }
.vs-box .vs-kv { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 4px 12px; }
.vs-box b.plus { color: #2e9d57; } .vs-box b.minus { color: #c2554d; }
.nb-bar { background: rgba(194,85,77,.12) !important; }
`;

const FARBE = { pv: "#f5b400", netz: "#8a8f98", akku: "#2e9d57", haus: "#5b7cfa", miner: "#f08a24", wp: "#1f88e5", auto: "#9b59b6", v2h: "#9b59b6", km: "#e05fa0", akku_laden: "#2e9d57", einsp: "#b8bcc3", umwelt: "#4fb0a5", puffer: "#d0453c", verlust: "#b8bcc3" };
const NAME = { pv: "☀️ PV", netz: "🔌 Netz", akku: "🔋 Akku", haus: "🏠 Haus", miner: "⛏️ Miner", wp: "♨️ Wärmepumpe", auto: "🚗 E-Auto", v2h: "🚗 Auto → Haus", km: "🪙 Kleine Miner", akku_laden: "🔋 Akku laden", einsp: "↗ Einspeisung" };

const de = (v, n = 1) => (v == null || !Number.isFinite(Number(v)) ? "–" : Number(v).toLocaleString("de-DE", { minimumFractionDigits: n, maximumFractionDigits: n }));
const kwh = (v) => (Math.abs(v) >= 100 ? `${de(v, 0)} kWh` : `${de(v, 1)} kWh`);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

/** Einfaches Sankey: links Quellen, rechts Ziele, Bänder proportional. */
export function sankeySvg(links, opt = {}) {
  const L = {}, R = {};
  links.forEach((l) => {
    L[l.s] = (L[l.s] || 0) + l.v;
    R[l.t] = (R[l.t] || 0) + l.v;
  });
  const links2 = links.filter((l) => l.v > 0);
  const total = Math.max(1e-9, Object.values(L).reduce((a, b) => a + b, 0));
  const W = opt.w || 720, gap = 10, nodeW = 14, x0 = opt.lw || 150, x1 = W - (opt.rw || 170);
  const nL = Object.keys(L).length, nR = Object.keys(R).length;
  const MIN = 30; // Platz für zwei Zeilen Beschriftung
  const H0 = opt.h || Math.max(160, 40 * Math.max(nL, nR) + 40);
  const scale = (H0 - 20 - gap * (Math.max(nL, nR) - 1)) / total;
  const hoeheVon = (o) => Object.values(o).reduce((a, v) => a + Math.max(MIN, v * scale), 0) + gap * (Object.keys(o).length - 1);
  const H = Math.max(H0, hoeheVon(L) + 20, hoeheVon(R) + 20);
  const ord = opt.ord || [];
  const sortiert = (o) => Object.keys(o).sort((a, b) => (ord.indexOf(a) + 1 || 99) - (ord.indexOf(b) + 1 || 99));
  const pos = (o, x) => {
    const ks = sortiert(o);
    const hoehe = ks.reduce((a, k) => a + Math.max(MIN, o[k] * scale), 0) + gap * (ks.length - 1);
    let y = (H - hoehe) / 2;
    const p = {};
    ks.forEach((k) => {
      const h = Math.max(1.5, o[k] * scale);
      const slot = Math.max(MIN, h);
      p[k] = { x, y: y + (slot - h) / 2, h, off: 0 };
      y += slot + gap;
    });
    return p;
  };
  const pl = pos(L, x0 - nodeW), pr = pos(R, x1);
  const farbe = opt.farbe || FARBE, name = opt.name || NAME;
  let g = "";
  sortiert(L).forEach((s) => {
    links2.filter((l) => l.s === s).sort((a, b) => (ord.indexOf(a.t) + 1 || 99) - (ord.indexOf(b.t) + 1 || 99)).forEach((l) => {
      const h = Math.max(0.8, l.v * scale);
      const a = pl[s], b = pr[l.t];
      const ya = a.y + a.off, yb = b.y + b.off;
      a.off += h;
      b.off += h;
      const xm = (x0 + x1) / 2;
      g += `<path class="lk" fill="${farbe[s] || "#999"}" d="M${x0},${ya} C${xm},${ya} ${xm},${yb} ${x1},${yb} L${x1},${yb + h} C${xm},${yb + h} ${xm},${ya + h} ${x0},${ya + h} Z"><title>${esc(name[s] || s)} → ${esc(name[l.t] || l.t)}: ${kwh(l.v)}</title></path>`;
    });
  });
  const knoten = (p, o, links_) =>
    Object.entries(p)
      .map(([k, n]) => {
        const tx = links_ ? n.x - 8 : n.x + nodeW + 8;
        const anc = links_ ? "end" : "start";
        const pct = (o[k] / total) * 100;
        return `<rect x="${n.x}" y="${n.y}" width="${nodeW}" height="${n.h}" rx="3" fill="${farbe[k] || "#999"}"/>
          <text x="${tx}" y="${n.y + n.h / 2 - 2}" text-anchor="${anc}">${esc(name[k] || k)}</text>
          <text class="v" x="${tx}" y="${n.y + n.h / 2 + 13}" text-anchor="${anc}">${kwh(o[k])}<tspan class="s" dx="5">${de(pct, 0)} %</tspan></text>`;
      })
      .join("");
  return `<svg class="sk" viewBox="0 0 ${W} ${H}">${g}${knoten(pl, L, true)}${knoten(pr, R, false)}</svg>`;
}

export function installZiele(cls, h) {
  const { fmt, escapeHtml } = h;
  const P = cls.prototype;
  const sats = (v) => (v == null ? "–" : Math.round(v).toLocaleString("de-DE"));
  const datum = (iso) => (iso ? new Date(iso + "T12:00").toLocaleDateString("de-DE", { day: "2-digit", month: "2-digit", year: "numeric" }) : "–");
  const STATUS = { im_plan: "✓ im Plan", erreicht: "🎉 erreicht", rueckstand: "Rückstand", verpasst: "verpasst", ok: "✓ im Rahmen", knapp: "wird knapp", aufgebraucht: "aufgebraucht" };

  /* ---------------- Ziele ---------------- */
  P._zieleLaden = async function () {
    if (!this._hass || !this.$("zl-body")) return;
    try {
      this._zl = await this._hass.callWS({ type: "s21_heizung/ziele" });
    } catch (e) {
      this._zl = { fehler: e.message || String(e) };
    }
    this._zieleRender();
  };

  P._zieleRender = function () {
    const z = this._zl || {};
    const body = this.$("zl-body");
    if (!body) return;
    if (z.fehler) return (body.innerHTML = `<p class="dim">${escapeHtml(z.fehler)}</p>`);
    const b = this.$("zl-auto");
    b.textContent = z.autopilot ? "An" : "Aus";
    b.classList.toggle("on", !!z.autopilot);
    const s = z.sats, n = z.netz;
    let html = "";
    if (z.eingriff) html += `<div class="zl-hinweis">🤖 ${escapeHtml(z.eingriff)}</div>`;
    if (s) {
      html += `<div class="zl-block">
        <div class="zl-kopf"><span>⛏️ <b>${sats(s.ist)}</b> von ${sats(s.menge)} Sats</span><span class="zl-badge ${s.status}">${STATUS[s.status] || s.status}</span></div>
        <div class="zl-bar" title="Strich = wo du heute sein solltest (${fmt(s.soll_pct, 0)} %)"><i style="width:${Math.min(100, s.pct)}%"></i><span class="soll" style="left:${Math.min(100, s.soll_pct)}%"></span></div>
        <div class="zl-kv">
          <div><small>Fortschritt</small><b>${fmt(s.pct, 1)} %</b></div>
          <div><small>Tempo (letzte 14 Tage)</small><b>${s.tempo != null ? sats(s.tempo) + " /Tag" : "–"}</b></div>
          <div><small>Nötig ab heute</small><b>${sats(s.je_tag)} /Tag</b></div>
          <div><small>Ziel bis</small><b>${datum(s.bis)}</b><small>noch ${s.rest_tage} Tage</small></div>
          <div><small>Im jetzigen Tempo erreicht am</small><b>${s.status === "erreicht" ? "✓" : datum(s.erreicht_am)}</b></div>
        </div>
        ${s.fehlt_tag > 0 && s.status !== "erreicht" ? `<div class="zl-hinweis">Es fehlen rund <b>${sats(s.fehlt_tag)} Sats pro Tag</b>${s.fehlt_kwh_tag ? ` – das wären etwa <b>${fmt(s.fehlt_kwh_tag, 1)} kWh</b> zusätzlicher Strom am Tag, mit Netzstrom bis ${fmt(z.max_ct, 0)} ct also höchstens rund <b>${fmt(s.fehlt_eur_tag, 2)} €</b> am Tag` : ""}.${z.autopilot ? " Der Autopilot holt in günstigen Stunden auf." : " Mit Autopilot würde in günstigen Stunden aufgeholt."}</div>` : ""}
      </div>`;
    }
    if (n) {
      html += `<div class="zl-block">
        <div class="zl-kopf"><span>🔌 Netzstrom ${escapeHtml(n.monat)}: <b>${fmt(n.ist, 2)} €</b> von ${fmt(n.budget, 0)} €</span><span class="zl-badge ${n.status}">${STATUS[n.status] || n.status}</span></div>
        <div class="zl-bar"><i class="netz ${n.status}" style="width:${Math.min(100, n.pct)}%"></i></div>
        <div class="zl-kv">
          <div><small>Verbraucht</small><b>${fmt(n.pct, 0)} %</b><small>${fmt(n.kwh, 1)} kWh Netzstrom</small></div>
          <div><small>Hochgerechnet auf den Monat</small><b>${fmt(n.prognose, 2)} €</b></div>
          <div><small>Noch übrig</small><b>${fmt(n.rest, 2)} €</b></div>
        </div>
      </div>`;
    }
    if (!s && !n) html += `<p class="dim">Noch kein Ziel. Unter „✎ Ziele einstellen“ ein Sats-Ziel mit Datum oder ein Netzstrom-Budget für den Monat festlegen.</p>`;
    body.innerHTML = html;
    if (!this._zlFormAt || Date.now() - this._zlFormAt > 30000) {
      const e = z.einst || {};
      this.shadowRoot.querySelectorAll("[data-zl]").forEach((inp) => {
        if (inp === this.shadowRoot.activeElement) return;
        const v = e[inp.dataset.zl];
        inp.value = v == null || v === 0 || v === "" ? (inp.dataset.zl === "ziel_max_ct" ? "15" : "") : v;
      });
      this._zlFormAt = Date.now();
    }
  };

  P._zieleInit = function () {
    const card = this.$("zl-card");
    if (!card || card._init) return;
    card._init = true;
    this.$("zl-auto").addEventListener("click", async () => {
      await this._putSettings({ ziel_autopilot: this._zl && this._zl.autopilot ? 0 : 1 });
      this._zieleLaden();
    });
    this.$("zl-save").addEventListener("click", async () => {
      const w = {};
      this.shadowRoot.querySelectorAll("[data-zl]").forEach((inp) => {
        const k = inp.dataset.zl;
        w[k] = k === "ziel_sats_bis" ? inp.value || "" : Number(inp.value) || 0;
      });
      const alt = (this._zl && this._zl.einst) || {};
      if (w.ziel_sats > 0 && (Number(alt.ziel_sats) !== w.ziel_sats || !alt.ziel_sats_ab)) w.ziel_sats_ab = new Date().toISOString().slice(0, 10);
      if (w.ziel_sats > 0 && !w.ziel_sats_bis) return (this.$("zl-msg").textContent = "Bitte ein Datum für das Sats-Ziel angeben.");
      if (await this._putSettings(w)) {
        this.$("zl-msg").textContent = "✓ gespeichert";
        this._zlFormAt = 0;
        this._zieleLaden();
      }
    });
    this.$("zl-weg").addEventListener("click", async () => {
      if (!confirm("Beide Ziele löschen?")) return;
      if (await this._putSettings({ ziel_sats: 0, ziel_sats_bis: "", ziel_sats_ab: "", ziel_netz_eur: 0 })) {
        this._zlFormAt = 0;
        this._zieleLaden();
      }
    });
  };

  /* ---------------- Energiefluss-Rückblick ---------------- */
  P._efInit = function () {
    const tabs = this.$("ef-tabs");
    if (!tabs || tabs._init) return;
    tabs._init = true;
    this._efModus = "live";
    tabs.addEventListener("click", (ev) => {
      const b = ev.target.closest("[data-ef]");
      if (!b) return;
      this._efModus = b.dataset.ef;
      this._efBis = null;
      tabs.querySelectorAll("[data-ef]").forEach((x) => x.classList.toggle("sel", x === b));
      const live = this._efModus === "live";
      this.$("ef-svg").hidden = !live;
      this.$("ef-sankey").hidden = live;
      if (live) {
        this._efKey = null;
        this._renderFluss();
      } else this._efLaden();
    });
    this.$("ef-sankey").addEventListener("click", (ev) => {
      const b = ev.target.closest("[data-efnav]");
      if (!b || !this._ef) return;
      const r = Number(b.dataset.efnav);
      const bis = new Date((this._ef.bis || new Date().toISOString().slice(0, 10)) + "T12:00");
      const von = new Date((this._ef.von || this._ef.bis) + "T12:00");
      let d;
      if (this._efModus === "tag") d = new Date(bis.getFullYear(), bis.getMonth(), bis.getDate() + r, 12);
      else if (this._efModus === "woche") d = new Date(bis.getFullYear(), bis.getMonth(), bis.getDate() + 7 * r, 12);
      else if (this._efModus === "monat") d = new Date(von.getFullYear(), von.getMonth() + r + 1, 0, 12);
      else d = new Date(von.getFullYear() + r, 11, 31, 12);
      const heute = new Date();
      if (d > heute) d.setTime(heute.getTime());
      this._efBis = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
      this._efLaden();
    });
  };

  P._efLaden = async function () {
    const box = this.$("ef-sankey");
    if (!box || !this._hass) return;
    try {
      this._ef = await this._hass.callWS({ type: "s21_heizung/fluss_rueckblick", zeitraum: this._efModus, ...(this._efBis ? { bis: this._efBis } : {}) });
    } catch (e) {
      box.innerHTML = `<p class="dim">${escapeHtml(e.message || String(e))}</p>`;
      return;
    }
    box.innerHTML = this._efRender(this._ef);
  };

  P._efRender = function (r) {
    const titel = r.art === "tag" ? datum(r.von) : `${datum(r.von)} – ${datum(r.bis)}`;
    const heute = new Date().toISOString().slice(0, 10);
    const nav = `<div class="sk-nav"><button class="ghost small" data-efnav="-1" ${r.erster_tag && r.von <= r.erster_tag ? "disabled" : ""}>◀</button><b>${titel}</b><button class="ghost small" data-efnav="1" ${r.bis >= heute ? "disabled" : ""}>▶</button></div>`;
    const fl = r.fluesse || {};
    const links = Object.entries(fl).map(([k, v]) => {
      const [s, t] = k.split(">");
      return { s, t, v };
    });
    if (!links.length) return `${nav}<p class="dim">Für diesen Zeitraum gibt es noch keine Aufzeichnung. Der Rückblick sammelt ab Version 4.2 jede Minute.</p>`;
    const q = r.quellen || {}, z = r.senken || {};
    const sum = `<div class="sk-sum">
      <div><small>☀️ PV-Strom</small><b>${kwh(q.pv || 0)}</b>${r.pv_geschaetzt ? `<small>geschätzt (kein Erzeugungssensor)</small>` : ""}</div>
      <div><small>🔌 aus dem Netz</small><b>${kwh(q.netz || 0)}</b></div>
      <div><small>Eigenverbrauch</small><b>${r.eigenverbrauch_pct != null ? r.eigenverbrauch_pct + " %" : "–"}</b><small>vom PV-Strom selbst genutzt</small></div>
      <div><small>Autarkie</small><b>${r.autarkie_pct != null ? r.autarkie_pct + " %" : "–"}</b><small>vom Verbrauch ohne Netz</small></div>
      <div><small>⛏️ Miner</small><b>${kwh(z.miner || 0)}</b></div>
    </div>`;
    const ord = ["pv", "akku", "v2h", "netz", "haus", "wp", "auto", "akku_laden", "km", "miner", "einsp"];
    const strom = sankeySvg(links, { ord });
    const w = r.waerme || {};
    const wl = [];
    if (w.miner) wl.push({ s: "miner", t: "puffer", v: w.miner });
    if (w.miner_verlust) wl.push({ s: "miner", t: "verlust", v: w.miner_verlust });
    if (w.wp_strom) wl.push({ s: "wp", t: "puffer", v: w.wp_strom });
    if (w.wp_umwelt) wl.push({ s: "umwelt", t: "puffer", v: w.wp_umwelt });
    const waerme = wl.length
      ? sankeySvg(wl, { w: 440, lw: 120, rw: 150, ord: ["miner", "wp", "umwelt", "puffer", "verlust"], name: { miner: "⛏️ Miner", wp: "♨️ WP-Strom", umwelt: "🌍 Umweltwärme", puffer: "🔥 Wärme", verlust: "💨 Raumluft/Verlust" } })
      : `<p class="dim small">Keine Wärme erfasst (Kühlerbetrieb oder noch keine Daten).</p>`;
    return `${nav}${sum}<div class="sk-zwei"><div><h4>Strom: woher → wohin</h4>${strom}</div><div><h4>Wärme: woher</h4>${waerme}</div></div>
      <p class="dim small">Strom aus PV, Akku und Netz ist anteilig auf die Verbraucher verteilt (jeder bekommt denselben Sonnen-, Akku- und Netzanteil). Aufgezeichnet: ${fmt(r.stunden, 0)} Stunden an ${r.tage} Tag${r.tage === 1 ? "" : "en"}.</p>`;
  };

  /* ---------------- Einstellungs-Vorschau ---------------- */
  const VS_REGEL = ["puffer_aus", "puffer_ein", "vorrang_unter", "vorrang_watt", "min_watt", "max_watt", "prognose_schwelle", "wasser_max"];
  const VS_CFG = ["netz_max_w", "sweet_spot_w", "drossel_ab", "drossel_bis", "vorheiz_plus", "einspeiseverguetung", "kamin_stoppt_miner", "effizienz_aktiv"];
  const eurTxt = (v) => `<b class="${v >= 0.005 ? "plus" : v <= -0.005 ? "minus" : ""}">${v >= 0 ? "+" : "−"}${fmt(Math.abs(v), 2)} €</b>`;
  const kurz = (r) => {
    if (!r.ok) return `<span class="dim">${escapeHtml(r.grund || "")}</span>`;
    const d = r.diff;
    const h = d.h;
    const teile = [];
    teile.push(`Miner ${h >= 0 ? "+" : "−"}${fmt(Math.abs(h), 1)} h`);
    teile.push(`${d.kwh >= 0 ? "+" : "−"}${fmt(Math.abs(d.kwh), 1)} kWh`);
    if (Math.abs(d.netz) >= 0.05) teile.push(`Netz ${d.netz >= 0 ? "+" : "−"}${fmt(Math.abs(d.netz), 1)} kWh`);
    return `🧪 In den letzten ${fmt(r.tage, 1)} Tagen: ${teile.join(" · ")} · ${eurTxt(d.eur)}`;
  };

  P._vsRechnen = async function (aend) {
    try {
      return await this._hass.callWS({ type: "s21_heizung/vorschau", aenderung: aend });
    } catch (e) {
      return { ok: false, grund: e.message || String(e) };
    }
  };

  P._vsInit = function () {
    const regel = this.$("settings");
    if (regel && !regel._vs) {
      regel._vs = true;
      regel.addEventListener("input", (ev) => {
        const inp = ev.target.closest("input[type=range][data-r]");
        if (!inp || !VS_REGEL.includes(inp.dataset.r)) return;
        const box = inp.closest(".setting");
        let z = box.querySelector(".vs-zeile");
        if (!z) {
          z = document.createElement("div");
          z.className = "vs-zeile";
          box.appendChild(z);
        }
        clearTimeout(this._vsT1);
        this._vsT1 = setTimeout(async () => {
          z.innerHTML = `<span class="dim">🧪 rechne …</span>`;
          z.innerHTML = kurz(await this._vsRechnen({ [inp.dataset.r]: Number(inp.value) }));
        }, 450);
      });
    }
    const felder = this.$("bz-fields");
    if (felder && !felder._vs) {
      felder._vs = true;
      const pruefen = () => {
        clearTimeout(this._vsT2);
        this._vsT2 = setTimeout(async () => {
          const box = this.$("bz-vorschau");
          if (!box || !this._settingsEntwurf) return;
          const e = this._settingsEntwurf() || {};
          const s = this._settings || {};
          const aend = {};
          VS_CFG.forEach((k) => {
            if (k in e && Number(e[k]) !== Number(s[k])) aend[k] = Number(e[k]);
          });
          if (!Object.keys(aend).length) {
            box.hidden = true;
            return;
          }
          box.hidden = false;
          box.innerHTML = `<b>🧪 Was hätte die Änderung bewirkt?</b><span class="dim">rechne …</span>`;
          const r = await this._vsRechnen(aend);
          if (!r.ok) return (box.innerHTML = `<b>🧪 Vorschau</b><span class="dim">${escapeHtml(r.grund || "")}</span>`);
          const d = r.diff;
          box.innerHTML = `<b>🧪 Mit ${r.aenderungen.map((a) => `${escapeHtml(a.label)} ${a.einheit === "€/kWh" ? fmt(a.neu * 100, 1) + " ct" : fmt(a.neu, a.einheit ? 0 : 0) + (a.einheit ? " " + a.einheit : "")}`).join(", ")} in den letzten ${fmt(r.tage, 1)} Tagen:</b>
            <div class="vs-kv">
              <span>Miner-Laufzeit <b>${d.h >= 0 ? "+" : "−"}${fmt(Math.abs(d.h), 1)} h</b></span>
              <span>Strom <b>${d.kwh >= 0 ? "+" : "−"}${fmt(Math.abs(d.kwh), 1)} kWh</b></span>
              <span>davon Netz <b>${d.netz >= 0 ? "+" : "−"}${fmt(Math.abs(d.netz), 1)} kWh</b></span>
              <span>Wärme <b>${d.waerme >= 0 ? "+" : "−"}${fmt(Math.abs(d.waerme), 1)} kWh</b></span>
              <span>Unterm Strich ${eurTxt(d.eur)}</span>
            </div>
            <span class="dim small">${escapeHtml(r.hinweis)}</span>`;
        }, 600);
      };
      felder.addEventListener("input", pruefen);
      felder.addEventListener("change", pruefen);
    }
  };

  /* ---------------- Notbetrieb-Hinweis ---------------- */
  P._nbBanner = function () {
    const bar = this.$ && this.$("nb-bar");
    if (!bar) return;
    const a = (((this.st && this.st("status")) || {}).attributes || {}).notbetrieb || {};
    const t = Object.values(a);
    bar.hidden = !t.length;
    if (t.length) this.$("nb-text").textContent = t.join(" · ");
  };
}
