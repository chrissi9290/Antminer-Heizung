/* Modernes Design, Wärme-Schema mit allen Heizungen und Puffern, Übersicht anpassen. */

export const HZW_HTML = `
  <section class="card hzw-card" data-k="hzw-card" data-ub="waerme">
    <div class="card-head"><h3>🔥 Heizung live</h3><span class="badge" data-k="hzw-badge">–</span></div>
    <div class="hzw" data-k="hzw"></div>
  </section>`;

export const UB_HTML = `
  <div class="ub-leiste"><button class="ghost small" data-k="ub-btn">✏️ Übersicht anpassen</button></div>
  <div class="ub-panel card" data-k="ub-panel" hidden>
    <div class="card-head"><h3>Was soll die Übersicht zeigen?</h3><button class="ghost small" data-k="ub-zu">Fertig</button></div>
    <p class="dim small">Haken = sichtbar. Mit ▲ ▼ die Reihenfolge ändern. Karten, die zu deiner Anlage nicht passen, blendet die Hauszentrale ohnehin aus.</p>
    <div class="ub-liste" data-k="ub-liste"></div>
    <div class="ub-design"><b>Design</b>
      <div class="ub-chips" data-k="ub-design"></div>
      <div class="ub-chips" data-k="ub-akzent"></div>
    </div>
  </div>`;

const AKZENTE = {
  teal: ["#14b8a6", "#6366f1", "Türkis"],
  blau: ["#3b82f6", "#06b6d4", "Blau"],
  violett: ["#8b5cf6", "#ec4899", "Violett"],
  gruen: ["#22c55e", "#14b8a6", "Grün"],
  orange: ["#f97316", "#ef4444", "Orange"],
  rose: ["#f43f5e", "#a855f7", "Rosé"],
};

const NAMEN = {
  update: "Update-Hinweis", "ef-card": "⚡ Energiefluss", waerme: "🔥 Heizung live (alle Heizungen & Puffer)", "ohne-miner-karte": "🔥 Heizung & Haus (Kurzwahl)",
  "grid-top": "🔥 Heizung live, Miner & Steuerung", kpis: "📊 Kennzahlen", "heat-ueb": "☀️ Überschuss-Kennzahlen", "heat-puffer": "🛢️ Wärme im Puffer",
  gewinn: "💶 Ertrag & Gewinn", woche: "📆 Woche", "fahrplan-mini": "📅 Fahrplan (kurz)",
};

export const DESIGN_CSS = `
/* ---------- Modernes Design ---------- */
:host(.hz-modern) {
  --s21-orange: var(--hz-akzent);
  --s21-radius: 22px;
  --hz-flaeche: rgba(127,127,127,.06);
}
:host(.hz-modern) .topbar {
  background:
    radial-gradient(120% 140% at 0% 0%, color-mix(in srgb, var(--hz-akzent) 55%, transparent) 0%, transparent 55%),
    radial-gradient(120% 160% at 100% 0%, color-mix(in srgb, var(--hz-akzent2) 45%, transparent) 0%, transparent 60%),
    linear-gradient(135deg, #0b1220, #172033);
  box-shadow: 0 1px 0 rgba(255,255,255,.06), 0 10px 30px rgba(2,6,23,.35);
}
:host(.hz-modern) .h1 { font-weight: 800; letter-spacing: -.2px; }
:host(.hz-modern) .pill { background: rgba(255,255,255,.1); border: 1px solid rgba(255,255,255,.14); }
:host(.hz-modern) .nav { background: color-mix(in srgb, var(--primary-background-color) 82%, transparent); backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px); }
:host(.hz-modern) .nav button.sel { background: linear-gradient(135deg, var(--hz-akzent), var(--hz-akzent2)); color: #fff; box-shadow: 0 6px 18px color-mix(in srgb, var(--hz-akzent) 35%, transparent); }
:host(.hz-modern) .card {
  border-radius: var(--s21-radius);
  border: 1px solid color-mix(in srgb, var(--primary-text-color) 8%, transparent);
  background:
    linear-gradient(180deg, color-mix(in srgb, var(--primary-text-color) 2.5%, transparent), transparent 120px),
    var(--card-background-color, #fff);
  box-shadow: 0 1px 2px rgba(0,0,0,.05), 0 12px 32px rgba(2,6,23,.08);
  transition: transform .2s, box-shadow .2s;
}
:host(.hz-modern) h3 { text-transform: none; letter-spacing: 0; font-size: 16px; font-weight: 700; color: var(--primary-text-color); }
:host(.hz-modern) .primary { background: linear-gradient(135deg, var(--hz-akzent), var(--hz-akzent2)); box-shadow: 0 6px 16px color-mix(in srgb, var(--hz-akzent) 30%, transparent); }
:host(.hz-modern) .badge.ok { background: color-mix(in srgb, var(--hz-akzent) 16%, transparent); color: var(--hz-akzent); }
:host(.hz-modern) .kpi { border-radius: 18px; background: linear-gradient(160deg, color-mix(in srgb, var(--hz-akzent) 7%, var(--card-background-color, #fff)), var(--card-background-color, #fff)); }
:host(.hz-modern) .kpi b { font-size: 24px; letter-spacing: -.3px; }
:host(.hz-modern) .ring-fg { stroke: var(--hz-akzent); filter: drop-shadow(0 0 6px color-mix(in srgb, var(--hz-akzent) 50%, transparent)); }
:host(.hz-modern) .seg.sel { color: var(--hz-akzent); }
:host(.hz-modern) .schema-card.nur-heizung:not(.hzw-card) { display: none !important; }
:host(.hz-modern) .rt-zone.z1 { background: var(--hz-akzent) !important; }

/* ---------- Heizung live ---------- */
.hzw { display: grid; grid-template-columns: minmax(230px, 1.1fr) minmax(0, 1.5fr) minmax(170px, .9fr); gap: 14px; align-items: stretch; }
@media (max-width: 860px) { .hzw { grid-template-columns: 1fr; } }
.hzw-spalte { display: flex; flex-direction: column; gap: 10px; position: relative; }
.hzw-spalte > small { text-transform: uppercase; letter-spacing: .6px; font-size: 11px; color: var(--secondary-text-color); }
.hzw-q { display: grid; grid-template-columns: 42px 1fr auto; gap: 10px; align-items: center; padding: 10px 12px; border-radius: 16px; background: var(--hz-flaeche, rgba(127,127,127,.06)); border: 1px solid transparent; position: relative; overflow: hidden; }
.hzw-q .ic { width: 42px; height: 42px; border-radius: 13px; display: grid; place-items: center; font-size: 22px; background: rgba(127,127,127,.12); }
.hzw-q b { display: block; font-size: 14px; }
.hzw-q > div:nth-child(2) { min-width: 0; }
.hzw-q small { display: block; font-size: 12px; color: var(--secondary-text-color); line-height: 1.3; }
.hzw-q .w { font-size: 16px; font-weight: 800; font-variant-numeric: tabular-nums; text-align: right; white-space: nowrap; }
.hzw-q.an { border-color: color-mix(in srgb, var(--q, #f97316) 55%, transparent); background: color-mix(in srgb, var(--q, #f97316) 10%, transparent); }
.hzw-q.an .ic { background: var(--q, #f97316); box-shadow: 0 0 18px color-mix(in srgb, var(--q, #f97316) 60%, transparent); }
.hzw-q.an::after { content: ""; position: absolute; left: 0; right: 0; bottom: 0; height: 3px; background: linear-gradient(90deg, transparent, var(--q, #f97316), transparent); background-size: 200% 100%; animation: hzwlauf 1.6s linear infinite; }
@keyframes hzwlauf { from { background-position: 100% 0; } to { background-position: -100% 0; } }
.hzw-tanks { display: grid; grid-template-columns: repeat(auto-fit, minmax(96px, 1fr)); gap: 12px; align-items: start; }
.hzw-t { display: flex; flex-direction: column; align-items: center; gap: 6px; }
.hzw-t .glas { position: relative; width: 100%; max-width: 120px; height: 200px; border-radius: 26px; overflow: hidden; background: rgba(127,127,127,.12); border: 1px solid color-mix(in srgb, var(--primary-text-color) 12%, transparent); box-shadow: inset 0 0 0 4px color-mix(in srgb, var(--card-background-color, #fff) 70%, transparent); }
.hzw-t.ww .glas { height: 200px; }
.hzw-t .fuell { position: absolute; left: 0; right: 0; bottom: 0; transition: height 1s; }
.hzw-t .fuell::before { content: ""; position: absolute; left: -10%; right: -10%; top: -6px; height: 12px; border-radius: 50%; background: inherit; filter: brightness(1.15); animation: welle 3s ease-in-out infinite; }
@keyframes welle { 50% { transform: translateY(3px) scaleX(1.05); } }
.hzw-t .glanz { position: absolute; top: 10px; bottom: 10px; left: 12px; width: 10px; border-radius: 8px; background: linear-gradient(180deg, rgba(255,255,255,.45), rgba(255,255,255,0)); }
.hzw-t .wert { position: absolute; left: 8px; right: 8px; top: 50%; transform: translateY(-50%); display: flex; flex-direction: column; align-items: center; justify-content: center; color: #fff; background: rgba(15,23,42,.55); border-radius: 14px; padding: 6px 4px; backdrop-filter: blur(4px); }
.hzw-t .wert b { font-size: 26px; font-weight: 800; }
.hzw-t .wert span { font-size: 12px; opacity: .95; }
.hzw-t .ob, .hzw-t .un { position: absolute; left: 0; right: 0; text-align: center; font-size: 12px; font-weight: 700; }
.hzw-t .ob i, .hzw-t .un i { font-style: normal; color: #fff; background: rgba(15,23,42,.62); padding: 2px 8px; border-radius: 999px; }
.hzw-t .ob { top: 10px; } .hzw-t .un { bottom: 10px; }
.hzw-t > b { font-size: 13px; } .hzw-t > small { font-size: 11px; color: var(--secondary-text-color); margin-top: -4px; }
.hzw-v { padding: 10px 12px; border-radius: 16px; background: var(--hz-flaeche, rgba(127,127,127,.06)); display: flex; justify-content: space-between; align-items: center; gap: 8px; }
.hzw-v b { font-size: 17px; font-variant-numeric: tabular-nums; }
.hzw-v span { font-size: 13px; color: var(--secondary-text-color); }
.hzw-leer { color: var(--secondary-text-color); font-size: 13px; padding: 8px 2px; }
.hzw-pfeil { position: absolute; top: 50%; right: -14px; width: 14px; height: 2px; background: repeating-linear-gradient(90deg, var(--hz-akzent, #14b8a6) 0 4px, transparent 4px 8px); animation: hzwpf 1s linear infinite; }
@keyframes hzwpf { to { background-position: 8px 0; } }
@media (max-width: 860px) { .hzw-pfeil { display: none; } }

/* ---------- Übersicht anpassen ---------- */
.ub-leiste { display: flex; justify-content: flex-end; margin-bottom: -8px; }
.ub-aus { display: none !important; }
.ub-liste { display: grid; gap: 6px; margin: 8px 0 14px; }
.ub-z { display: flex; align-items: center; gap: 10px; padding: 8px 12px; border-radius: 12px; background: var(--hz-flaeche, rgba(127,127,127,.06)); }
.ub-z label { flex: 1; display: flex; gap: 10px; align-items: center; cursor: pointer; font-size: 14px; }
.ub-z button { border: none; background: transparent; color: var(--secondary-text-color); font-size: 14px; padding: 4px 8px; border-radius: 8px; }
.ub-z button:hover { background: rgba(127,127,127,.15); }
.ub-z.weg label { opacity: .55; }
.ub-design { display: grid; gap: 8px; font-size: 14px; }
.ub-chips { display: flex; flex-wrap: wrap; gap: 6px; }
.ub-chips button { border: 1px solid var(--divider-color, rgba(127,127,127,.3)); background: transparent; color: inherit; border-radius: 999px; padding: 6px 12px; font-size: 13px; display: inline-flex; gap: 6px; align-items: center; }
.ub-chips button.an { border-color: transparent; background: var(--hz-akzent, #14b8a6); color: #fff; }
.ub-chips i { width: 14px; height: 14px; border-radius: 50%; display: inline-block; }
`;

export function installDesign(cls, h) {
  const { fmt, escapeHtml } = h;
  const esc = escapeHtml;
  const P = cls.prototype;

  /* ---------- Design anwenden ---------- */
  P._designAnwenden = function () {
    const s = this._settings || {};
    const modern = (s.design || "modern") !== "klassisch";
    this.classList.toggle("hz-modern", modern);
    const a = AKZENTE[s.akzent] || AKZENTE.teal;
    this.style.setProperty("--hz-akzent", a[0]);
    this.style.setProperty("--hz-akzent2", a[1]);
  };

  /* ---------- Übersicht: Karten finden, ausblenden, ordnen ---------- */
  P._ubKarten = function () {
    const v = this.shadowRoot.querySelector('.view[data-view="overview"]');
    if (!v) return [];
    const out = [];
    [...v.children].forEach((el) => {
      if (el.matches(".ub-leiste, .ub-panel, style, script")) return;
      let id = el.dataset.ub;
      if (!id) {
        const c = el.classList;
        id = el.dataset.k || (c.contains("top") ? "grid-top" : c.contains("kpis") ? "kpis" : c.contains("heat") ? (c.contains("nur-ueb") ? "heat-ueb" : "heat-puffer") : c.contains("gewinn") ? "gewinn" : c.contains("fahrplan-mini") ? "fahrplan-mini" : c.contains("ohne-miner-karte") ? "ohne-miner-karte" : c.contains("update-card") ? "update" : "");
        if (!id) {
          const h3 = el.querySelector("h3");
          id = h3 ? "k_" + h3.textContent.trim().toLowerCase().replace(/[^a-z0-9äöü]+/g, "_").slice(0, 24) : "";
        }
        if (!id) return;
        el.dataset.ub = id;
      }
      const h3s = [...el.querySelectorAll("h3")].map((x) => x.textContent.trim()).filter(Boolean);
      const name = NAMEN[id] || h3s.slice(0, 2).join(" · ") || id;
      // Karten, die für diese Anlage ohnehin unsichtbar sind, nicht anbieten
      const st = getComputedStyle(el);
      const anlage = !(el.classList.contains("ub-aus")) && st.display === "none";
      out.push({ id, el, name, anlage });
    });
    return out;
  };

  P._ubAnwenden = function () {
    const s = this._settings || {};
    const aus = new Set(s.uebersicht_aus || []);
    const reihe = s.uebersicht_reihe || [];
    const karten = this._ubKarten();
    karten.forEach((k, i) => {
      k.el.classList.toggle("ub-aus", aus.has(k.id));
      const r = reihe.indexOf(k.id);
      k.el.style.order = r >= 0 ? String(r) : String(100 + i);
    });
    const leiste = this.shadowRoot.querySelector(".ub-leiste");
    const panel = this.$("ub-panel");
    if (leiste) leiste.style.order = "-2";
    if (panel) panel.style.order = "-1";
  };

  P._ubPanel = function () {
    const box = this.$("ub-liste");
    if (!box) return;
    const s = this._settings || {};
    const aus = new Set(s.uebersicht_aus || []);
    const karten = this._ubKarten().filter((k) => !k.anlage || aus.has(k.id)).sort((a, b) => Number(a.el.style.order) - Number(b.el.style.order));
    box.innerHTML = karten.map((k, i) => `<div class="ub-z ${aus.has(k.id) ? "weg" : ""}"><label><input type="checkbox" data-ubk="${esc(k.id)}" ${aus.has(k.id) ? "" : "checked"}> ${esc(k.name)}</label>
      <button data-ubhoch="${esc(k.id)}" ${i === 0 ? "disabled" : ""} title="nach oben">▲</button><button data-ubrunter="${esc(k.id)}" ${i === karten.length - 1 ? "disabled" : ""} title="nach unten">▼</button></div>`).join("");
    this._ubFolge = karten.map((k) => k.id);
    const d = s.design || "modern";
    this.$("ub-design").innerHTML = [["modern", "✨ Modern"], ["klassisch", "🟠 Klassisch"]].map(([v, t]) => `<button class="${d === v ? "an" : ""}" data-ubdesign="${v}">${t}</button>`).join("");
    this.$("ub-akzent").innerHTML = d === "klassisch" ? "" : Object.entries(AKZENTE).map(([k, [a, b, n]]) => `<button class="${(s.akzent || "teal") === k ? "an" : ""}" data-ubakzent="${k}"><i style="background:linear-gradient(135deg,${a},${b})"></i>${n}</button>`).join("");
  };

  P._ubEvents = function () {
    const btn = this.$("ub-btn");
    if (!btn || btn._ok) return;
    btn._ok = true;
    const panel = this.$("ub-panel");
    btn.addEventListener("click", () => {
      panel.hidden = !panel.hidden;
      if (!panel.hidden) this._ubPanel();
    });
    this.$("ub-zu").addEventListener("click", () => (panel.hidden = true));
    const speichern = async (neu) => {
      this._settings = { ...(this._settings || {}), ...neu };
      this._designAnwenden();
      this._ubAnwenden();
      this._ubPanel();
      await this._putSettings(neu);
    };
    panel.addEventListener("change", (ev) => {
      const t = ev.target;
      if (!t.dataset.ubk) return;
      const aus = new Set((this._settings || {}).uebersicht_aus || []);
      t.checked ? aus.delete(t.dataset.ubk) : aus.add(t.dataset.ubk);
      speichern({ uebersicht_aus: [...aus] });
    });
    panel.addEventListener("click", (ev) => {
      const t = ev.target.closest("button");
      if (!t) return;
      if (t.dataset.ubdesign) return speichern({ design: t.dataset.ubdesign });
      if (t.dataset.ubakzent) return speichern({ akzent: t.dataset.ubakzent });
      const id = t.dataset.ubhoch || t.dataset.ubrunter;
      if (!id) return;
      const f = [...(this._ubFolge || [])];
      const i = f.indexOf(id);
      const j = t.dataset.ubhoch ? i - 1 : i + 1;
      if (i < 0 || j < 0 || j >= f.length) return;
      [f[i], f[j]] = [f[j], f[i]];
      speichern({ uebersicht_reihe: f });
    });
  };

  /* ---------- Heizung live ---------- */
  P._hzwTxt = function (k) {
    const e = this.$(k);
    return e ? e.textContent.trim() : "";
  };

  P._hzwRender = function () {
    const box = this.$("hzw");
    if (!box) return;
    const s = this._settings || {};
    const cfg = this._cfg || {};
    const n = (r) => this.num(r);
    const da = (r) => !!cfg[r] && this.avail(r);
    const T = (v) => (Number.isFinite(v) ? `${fmt(v, 1)} °C` : "–");
    const W = (v) => (Number.isFinite(v) ? (Math.abs(v) >= 1000 ? `${fmt(v / 1000, 1)} kW` : `${fmt(v)} W`) : "–");
    const kessel = s.kessel || (Number(s.oel_aktiv) ? "oel" : "");
    const hatMiner = Number(s.hat_miner ?? 1) !== 0 && (!!cfg.miner_switch || Object.keys(this._direkt || {}).length > 0);
    // Puffer, die es gibt
    const tanks = [];
    const tank = (id, name, ob, un, ww) => {
      const o = n(ob), u = un ? n(un) : NaN;
      if (!Number.isFinite(o) && !Number.isFinite(u)) return;
      tanks.push({ id, name, o, u, ww });
    };
    tank("p1", "Puffer 1", "puffer1_oben", "puffer1_unten");
    tank("p2", cfg.puffer1_oben || cfg.puffer3_oben ? (hatMiner ? "Puffer 2 · Miner" : "Puffer 2") : "Puffer", "puffer_oben", "puffer_unten");
    tank("p3", "Puffer 3", "puffer3_oben", "puffer3_unten");
    tank("ww", "Warmwasser", "ww_temp", null, true);
    const wpNr = Number(s.wp_puffer_nr || 1);
    const zielTank = (nr) => (tanks.find((t) => t.id === `p${nr}`) || tanks.find((t) => !t.ww) || {}).name || "Heizkreis";
    // Wärmequellen
    const q = [];
    const wpDa = kessel === "wp" || Number(s.wp_puffer) || !!cfg.wp_leistung || !!cfg.wp_sg1 || (s.geraete || []).some((g) => g.art === "wp");
    if (wpDa) {
      const w = n("wp_leistung");
      const an = (da("wp_betrieb") && this.on("wp_betrieb")) || (Number.isFinite(w) && w > 80);
      const vl = n("wp_vorlauf");
      q.push({ ic: "♨️", farbe: "#06b6d4", name: "Wärmepumpe", an, wert: Number.isFinite(w) ? W(w) : an ? "läuft" : "aus", sub: [Number.isFinite(vl) ? `Vorlauf ${T(vl)}` : "", `→ ${Number(s.wp_puffer) ? zielTank(wpNr) : "Heizkreis"}`].filter(Boolean).join(" · ") });
    }
    if (hatMiner) {
      const lt = this._hzwTxt("s-leistung");
      const w = parseFloat(String(lt).replace(/\./g, "").replace(",", "."));
      const an = Number.isFinite(w) && w > 50;
      q.push({ ic: "⛏️", farbe: "#f59e0b", name: this._hzwTxt("s-mlbl") ? this._hzwTxt("s-mlbl").charAt(0) + this._hzwTxt("s-mlbl").slice(1).toLowerCase() : "Miner", an, wert: lt || "–", sub: [this._hzwTxt("s-hash"), `→ ${zielTank(2)}`].filter((x) => x && x !== "–").join(" · ") });
    }
    if (Number(s.kamin_aktiv)) {
      const t = n("kamin_temp");
      const an = (da("kamin_pumpe") && (this.on("kamin_pumpe") || n("kamin_pumpe") > 0)) || (Number.isFinite(t) && t >= 45);
      q.push({ ic: "🪵", farbe: "#ef4444", name: "Kamin", an, wert: Number.isFinite(t) ? T(t) : an ? "brennt" : "aus", sub: `→ ${zielTank(1)}` });
    }
    if (["oel", "gas", "pellets"].includes(kessel)) {
      const brenner = this._oelAn ? this._oelAn() : null;
      const drin = this._pufferImSystem ? this._pufferImSystem() : null; // false = Regulär: Kessel heizt das Haus, Puffer getrennt
      const hvl = n(cfg.heiz_vorlauf ? "heiz_vorlauf" : "hk_vorlauf");
      const vomPuffer = n("oel_vorlauf");
      const heizt = brenner === true || drin === false;
      const nm = { oel: "Ölkessel", gas: "Gaskessel", pellets: "Pelletkessel" }[kessel];
      const wert = brenner === true ? "Brenner an" : drin === false ? "heizt (Regulär)" : drin === true ? "Reserve" : "Bereitschaft";
      const sub = drin === false ? `Puffer getrennt${Number.isFinite(hvl) ? ` · Vorlauf ${T(hvl)}` : ""}` : Number.isFinite(vomPuffer) ? `vom Puffer ${T(vomPuffer)}` : "springt ein, wenn nötig";
      q.push({ ic: { oel: "🛢️", gas: "🔥", pellets: "🌾" }[kessel], farbe: "#a855f7", name: nm, an: heizt, wert, sub });
    }
    if (kessel === "fernwaerme") q.push({ ic: "🏭", farbe: "#64748b", name: "Fernwärme", an: false, wert: "bereit", sub: "" });
    const erz = n("pv_erzeugung");
    const ueb = n("pv");
    if (Number.isFinite(erz) || Number.isFinite(ueb)) {
      const ueW = Number.isFinite(ueb) ? ueb : NaN;
      const wert = Number.isFinite(erz) ? W(Math.max(0, erz)) : ueW > 0 ? W(ueW) : "–";
      const sub = Number.isFinite(ueW) ? (ueW > 0 ? `Überschuss ${W(ueW)}` : `kein Überschuss · Netzbezug ${W(-ueW)}`) : "Erzeugung";
      q.push({ ic: "☀️", farbe: "#facc15", name: "Sonne", an: (Number.isFinite(erz) ? erz : ueW) > 50, wert, sub });
    }
    // Verbraucher
    const v = [];
    const hk = (r, nm) => {
      const t = n(r);
      if (Number.isFinite(t)) v.push([nm, T(t)]);
    };
    hk(cfg.heiz_vorlauf ? "heiz_vorlauf" : "hk_vorlauf", s.hk1_name || "Heizkreis 1");
    hk("hk2_vorlauf", s.hk2_name || "Heizkreis 2");
    hk("hk3_vorlauf", s.hk3_name || "Heizkreis 3");
    let au = n("aussentemp");
    if (!Number.isFinite(au)) {
      const st = this.st("aussentemp");
      const sa = ((this.st("status") || {}).attributes) || {};
      au = st && st.attributes && Number.isFinite(Number(st.attributes.temperature)) ? Number(st.attributes.temperature) : Number.isFinite(Number(sa.aussen)) ? Number(sa.aussen) : NaN;
    }
    if (Number.isFinite(au)) v.push(["🌡️ Außen", T(au)]);
    const bed = this._hzwTxt("bedarf");
    // Puffer zeichnen
    const farbe = (t) => {
      if (!Number.isFinite(t)) return "#64748b";
      const x = Math.max(0, Math.min(1, (t - 20) / 50));
      const c1 = [59, 130, 246], c2 = [249, 115, 22], c3 = [239, 68, 68];
      const mix = (a, b, f) => a.map((z, i) => Math.round(z + (b[i] - z) * f));
      const c = x < 0.6 ? mix(c1, c2, x / 0.6) : mix(c2, c3, (x - 0.6) / 0.4);
      return `rgb(${c.join(",")})`;
    };
    // Füllung wie auf der Seite „Anlage“: nutzbare Wärme über den Mindesttemperaturen (Einstellungen › Puffer)
    const pm = this._pMin ? this._pMin() : { o: 35, u: 25 };
    const ausT = Number.isFinite(this.num("puffer_aus")) ? this.num("puffer_aus") : 58;
    const tankHtml = tanks.map((t) => {
      let f, sub;
      if (t.ww) {
        f = Math.max(0, Math.min(1, (t.o - 20) / 40));
        sub = T(t.o);
      } else {
        const pf = this._pFill ? this._pFill(t.o, Number.isFinite(t.u) ? t.u : t.o, ausT) : NaN;
        f = Number.isFinite(pf) ? pf / 100 : 0;
        sub = f <= 0.005 ? `kälter als ${fmt(pm.o)} °C` : "nutzbar";
      }
      const hoehe = Math.max(4, Math.round(f * 100));
      const bg = `linear-gradient(180deg, ${farbe(t.o)}, ${farbe(Number.isFinite(t.u) ? t.u : t.o)})`;
      return `<div class="hzw-t ${t.ww ? "ww" : ""}" title="${t.ww ? "" : `Füllung = nutzbare Wärme zwischen ${fmt(pm.o)} °C oben / ${fmt(pm.u)} °C unten und ${fmt(ausT)} °C (wie auf der Seite Anlage)`}"><div class="glas"><div class="fuell" style="height:${hoehe}%;background:${bg}"></div><div class="glanz"></div>
          <div class="wert"><b>${Math.round(f * 100)} %</b><span>${sub}</span></div>
          ${!t.ww ? `<div class="ob"><i>▲ ${T(t.o)}</i></div>${Number.isFinite(t.u) ? `<div class="un"><i>▼ ${T(t.u)}</i></div>` : ""}` : ""}</div>
        <b>${t.ww ? "🚿 " : ""}${esc(t.name)}</b>${!t.ww && s.puffer_liter && t.id === "p2" ? `<small>${fmt(Number(s.puffer_liter))} l</small>` : ""}</div>`;
    }).join("");
    const aktiv = q.filter((x) => x.an && x.name !== "Sonne");
    this.$("hzw-badge").textContent = aktiv.length ? `${aktiv.map((x) => x.ic).join(" ")} heizt` : "Ruhe";
    this.$("hzw-badge").className = `badge ${aktiv.length ? "ok" : ""}`;
    const html = `
      <div class="hzw-spalte"><small>Wärmequellen</small>${q.length ? q.map((x) => `<div class="hzw-q ${x.an ? "an" : ""}" style="--q:${x.farbe}"><div class="ic">${x.ic}</div><div><b>${esc(x.name)}</b><small>${esc(x.sub || "")}</small></div><div class="w">${esc(x.wert)}</div></div>`).join("") : `<div class="hzw-leer">Keine Heizung eingerichtet – im 🧭 Assistenten auswählen.</div>`}${aktiv.length ? `<div class="hzw-pfeil"></div>` : ""}</div>
      <div class="hzw-spalte"><small>Speicher</small>${tanks.length ? `<div class="hzw-tanks">${tankHtml}</div>` : `<div class="hzw-leer">Keine Puffer-Fühler zugeordnet – die Wärme geht direkt in den Heizkreis.</div>`}</div>
      <div class="hzw-spalte"><small>Haus</small>${v.map(([a, b]) => `<div class="hzw-v"><span>${esc(a)}</span><b>${esc(b)}</b></div>`).join("") || `<div class="hzw-leer">Heizkreis-Fühler zuordnen, dann steht hier der Vorlauf.</div>`}${bed && bed !== "–" ? `<div class="hzw-v"><span>Bedarf</span><b style="font-size:13px;text-align:right">${esc(bed)}</b></div>` : ""}</div>`;
    if (box._h !== html) {
      box.innerHTML = html;
      box._h = html;
    }
    // Ort: mit Miner im Kopfbereich neben der Steuerung, sonst als eigene Karte oben
    const card = this.$("hzw-card");
    const top = this.shadowRoot.querySelector('.view[data-view="overview"] .grid.top');
    const imTop = hatMiner && top && getComputedStyle(top).display !== "none";
    if (imTop && card.parentElement !== top) top.insertBefore(card, top.querySelector(".control"));
    else if (!imTop && card.parentElement === top) top.parentElement.insertBefore(card, top);
  };
}
