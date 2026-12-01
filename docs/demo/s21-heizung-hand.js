/* Antminer Heizung – Handbetrieb-Seite (Pumpen, Ventile, Miner von Hand) und kleine Miner (Lotto/Solo) */

export const HAND_NAV = `<button data-view="hand">🖐️ Handbetrieb</button>`;

/* Geräte auf dem Schema: Rolle, Name, Art, Position des Symbols, Lage des Bedienfelds (dx, dy) */
const GERAETE = [
  { rolle: "kuehlpumpe", name: "Kühlerpumpe Miner", icon: "🔄", art: "pumpe", x: 260, y: 320, px: 200, py: 236 },
  { rolle: "pumpe2", name: "Pumpe Wärmetauscher → Puffer", icon: "🔄", art: "pumpe", x: 470, y: 320, px: 410, py: 236, teil: "puf" },
  { rolle: "pumpe_kuehler", name: "Notkühler-Pumpe", icon: "❄️", art: "pumpe", x: 120, y: 200, px: 142, py: 160 },
  { rolle: "kamin_pumpe", name: "Kamin-Pumpe", icon: "🔥", art: "pumpe", x: 500, y: 70, px: 418, py: 140, teil: "hz kam" },
  { rolle: "ww_ventil", name: "Warmwasser laden", icon: "🚿", art: "pumpe", x: 300, y: 510, px: 318, py: 468, teil: "hz h-ww" },
  { rolle: "ventil", name: "Dreiwegeventil", icon: "🔀", art: "ventil", x: 870, y: 260, px: 826, py: 284, teil: "hz" },
  { rolle: "zirkpumpe", name: "Heizkreispumpe", icon: "🔄", art: "pumpe", x: 930, y: 260, px: 884, py: 172, teil: "hz" },
];

const pumpe = (g) =>
  `<g class="h-dev ${g.art}" data-hdev="${g.rolle}" transform="translate(${g.x},${g.y})">${
    g.art === "ventil"
      ? `<circle r="20" class="h-ring"/><path d="M-14,-10 L0,0 L-14,10Z M14,-10 L0,0 L14,10Z M-10,-14 L0,0 L10,-14Z" class="valve"/><circle r="4" class="valve-c"/>`
      : `<circle r="20" class="h-ring"/><circle r="14" class="pump-body"/><g class="impeller"><path d="M0,-9 L2.5,0 L0,9 L-2.5,0Z M-9,0 L0,2.5 L9,0 L0,-2.5Z"/></g>`
  }</g><foreignObject class="h-fo" data-hfo="${g.rolle}" x="${g.px}" y="${g.py}" width="124" height="70"><div xmlns="http://www.w3.org/1999/xhtml" class="hc" data-hc="${g.rolle}"></div></foreignObject>`;

export const HAND_HTML = `
  <div class="view" data-view="hand">
    <div class="card-head page-head">
      <h3>Handbetrieb</h3>
      <button class="ghost small" data-k="h-alle-auto">↺ Alles zurück auf Automatik</button>
    </div>
    <p class="dim small" data-k="h-info">Jedes Gerät hat <b>Auto</b> (die Regelung schaltet) oder <b>Hand</b> (nur du schaltest). Die Sicherheit bleibt immer aktiv: Beim Notaus gehen die Pumpen auch im Handbetrieb an und der Miner aus.</p>
    <div class="h-banner" data-k="h-banner" hidden></div>
    <section class="card schema-card h-card">
      <svg class="schema hand-svg" data-k="h-svg" viewBox="0 0 1100 640" preserveAspectRatio="xMidYMid meet">
        <defs>
          <linearGradient id="hp1g" x1="0" y1="0" x2="0" y2="1"><stop id="hp1t" offset="0%" stop-color="#888"/><stop id="hp1b" offset="100%" stop-color="#888"/></linearGradient>
          <linearGradient id="hp2g" x1="0" y1="0" x2="0" y2="1"><stop id="hp2t" offset="0%" stop-color="#888"/><stop id="hp2b" offset="100%" stop-color="#888"/></linearGradient>
        </defs>
        <g class="h-pipes">
          <path d="M210,320 H330" class="hpipe" data-hp="m-hot"/><path d="M330,440 H210" class="hpipe" data-hp="m-cold"/>
          <path d="M120,280 V120" class="hpipe h-nk" data-hp="nk"/>
          <path d="M390,320 H560 M560,440 H390" class="hpipe puf" data-hp="wt"/>
          <path d="M440,70 H560 M560,115 H440" class="hpipe hz kam" data-hp="kamin"/>
          <path d="M300,320 V580 H450" class="hpipe hz h-ww" data-hp="ww"/>
          <path d="M670,90 H710 M670,490 H710" class="hpipe thin puf hz"/>
          <path d="M820,260 H856 M884,260 H916" class="hpipe hz" data-hp="hk-vl"/>
          <path d="M944,260 H1020 V330" class="hpipe hz" data-hp="hk-vl2"/>
          <path d="M1020,560 V610 H765 V540" class="hpipe hz" data-hp="hk-rl"/>
          <path d="M870,120 V246" class="hpipe hz h-kessel" data-hp="kessel"/>
        </g>
        <g class="h-nk"><rect x="30" y="30" width="180" height="90" rx="16" class="box"/><text x="48" y="62" class="lbl">❄️ Notkühler</text><text x="48" y="96" class="lbl dim" data-k="h-nk-st"></text></g>
        <g class="h-miner"><rect x="30" y="280" width="180" height="230" rx="18" class="box"/>
          <text x="46" y="308" class="lbl">⛏️ Miner</text>
          <text x="46" y="346" class="lbl-big" data-k="h-m-w">–</text>
          <text x="46" y="370" class="lbl dim" data-k="h-m-st"></text>
          <foreignObject class="h-fo" x="38" y="380" width="164" height="124"><div xmlns="http://www.w3.org/1999/xhtml" class="hc hc-miner" data-k="h-m-ctl"></div></foreignObject>
        </g>
        <g class="puf"><rect x="330" y="290" width="60" height="170" rx="12" class="box"/><text x="360" y="382" text-anchor="middle" class="lbl small dim">WT</text></g>
        <g class="hz kam"><rect x="300" y="25" width="140" height="110" rx="16" class="box"/><text x="316" y="55" class="lbl">🔥 Kamin</text><text x="316" y="95" class="lbl-big" data-k="h-k-t">–</text></g>
        <g class="puf hz">
          <rect x="560" y="40" width="110" height="500" rx="26" fill="url(#hp2g)" class="tank"/>
          <rect x="710" y="40" width="110" height="500" rx="26" fill="url(#hp1g)" class="tank" data-k="h-p1"/>
          <text x="615" y="30" text-anchor="middle" class="lbl small dim">Puffer 2</text>
          <text x="765" y="30" text-anchor="middle" class="lbl small dim">Puffer 1</text>
          <text x="615" y="74" text-anchor="middle" class="lbl on-tank" data-k="h-p2o">–</text>
          <text x="615" y="525" text-anchor="middle" class="lbl on-tank" data-k="h-p2u">–</text>
          <text x="765" y="74" text-anchor="middle" class="lbl on-tank" data-k="h-p1o"></text>
          <text x="765" y="525" text-anchor="middle" class="lbl on-tank" data-k="h-p1u"></text>
        </g>
        <g class="hz h-ww"><rect x="450" y="545" width="70" height="80" rx="14" class="tank" fill="#e8823a"/><text x="485" y="538" text-anchor="middle" class="lbl small dim">🚿 WW</text><text x="485" y="592" text-anchor="middle" class="lbl small on-tank" data-k="h-ww-t">–</text></g>
        <g class="hz h-kessel"><rect x="850" y="25" width="200" height="95" rx="16" class="box"/><text x="866" y="56" class="lbl" data-k="h-kessel-lbl">🛢️ Kessel</text><text x="866" y="92" class="lbl dim" data-k="h-kessel-st"></text></g>
        <g class="hz"><rect x="980" y="330" width="80" height="230" rx="14" class="box"/>
          ${Array.from({ length: 5 }, (_, i) => `<rect x="${991 + i * 13}" y="348" width="7" height="194" rx="3" class="rib"/>`).join("")}
          <text x="1020" y="632" text-anchor="middle" class="lbl small dim">Heizkörper</text></g>
        ${GERAETE.map((g) => `<g class="h-g ${g.teil || ""}" data-hg="${g.rolle}">${pumpe(g)}</g>`).join("")}
      </svg>
    </section>
    <section class="card">
      <h3>Alle Geräte</h3>
      <div class="h-list" data-k="h-list"></div>
      <p class="dim small" data-k="h-zurueck"></p>
    </section>
  </div>`;

export const KM_HTML = `
    <section class="card" data-k="km-card">
      <div class="card-head"><h3>🎰 Kleine Miner (Lotto / Solo)</h3>
        <div class="chips km-alle"><span class="dim small">Alle:</span><button data-km-alle="sonne">☀️ Sonne</button><button data-km-alle="immer">🔁 Immer</button><button data-km-alle="aus">⏹ Aus</button><button class="ghost" data-k="km-edit">✎ Bearbeiten</button></div>
      </div>
      <div class="km-kopf" data-k="km-kopf"></div>
      <div class="km-grid" data-k="km-grid"></div>
    </section>
    <div class="modal" data-k="km-modal" hidden>
      <div class="modal-box km-box">
        <div class="card-head"><h3>Kleine Miner bearbeiten</h3><button class="ghost small" data-k="km-m-close">✕</button></div>
        <p class="dim small">Bis zu 30 Stück. <b>Schalter</b> (z. B. Steckdose) zum Ein- und Ausschalten – ohne Schalter wird nur angezeigt. <b>IP-Adresse</b> für Bitaxe, NerdQAxe & Co. (AxeOS): Leistung, Hashrate, Temperatur und beste Difficulty kommen dann direkt vom Miner. Ohne IP zählt die Nennleistung bzw. ein Leistungssensor.</p>
        <div class="table-wrap"><table class="km-tab"><thead><tr><th>Name</th><th>Schalter</th><th>IP-Adresse (AxeOS)</th><th>Leistungssensor</th><th>Watt</th><th>GH/s</th><th></th></tr></thead><tbody data-k="km-rows"></tbody></table></div>
        <datalist id="km-dl-sw"></datalist><datalist id="km-dl-w"></datalist>
        <div class="ed-actions static"><button class="ghost" data-k="km-add">＋ Miner hinzufügen</button><button class="primary" data-k="km-save">Speichern</button><button class="ghost" data-k="km-cancel">Abbrechen</button><span class="ed-msg" data-k="km-msg"></span></div>
        <p class="dim small">Watt = Nennleistung am Stecker (für die Verteilung des Überschusses). GH/s nur nötig, wenn der Miner keine IP-Abfrage hat (z. B. NerdMiner ≈ 0,00005 GH/s … Bitaxe Gamma ≈ 1200 GH/s).</p>
      </div>
    </div>`;

export const HAND_CSS = `
.h-banner { margin: 0 0 12px; padding: 10px 14px; border-radius: 12px; background: rgba(247,147,26,.14); border: 1px solid var(--s21-orange, #f7931a); font-size: 14px; }
.hand-svg .h-ring { fill: none; stroke: transparent; stroke-width: 3; }
.hand-svg .h-dev.ist-hand .h-ring { stroke: var(--s21-orange, #f7931a); stroke-dasharray: 5 4; }
.hand-svg .h-dev.an .pump-body { stroke: #3fb950; stroke-width: 3; }
.hand-svg .h-dev.an .impeller { animation: s21spin 1.2s linear infinite; transform-origin: 0 0; }
.hand-svg .h-dev.weg .valve { fill: #3fb950; }
.hand-svg .h-dev.fehlt { opacity: .25; }
.hand-svg .hpipe { fill: none; stroke: #9aa0a6; stroke-width: 9; stroke-linejoin: round; opacity: .55; }
.hand-svg .hpipe.thin { stroke-width: 5; }
.hand-svg .hpipe.an { stroke: var(--s21-orange, #f7931a); opacity: 1; }
@media (max-width: 760px) { .hand-svg .h-fo { display: none; } }
.hand-svg.ueb .hz, .hand-svg.ueb .puf, .hand-svg.ohne-kamin .kam, .hand-svg.ohne-ww .h-ww, .hand-svg.ohne-kessel .h-kessel, .hand-svg.ohne-nk .h-nk { display: none; }
.hand-svg.luft .h-g, .hand-svg.luft .h-pipes, .hand-svg.luft .puf, .hand-svg.luft .h-nk { display: none; }
@keyframes s21spin { to { transform: rotate(360deg); } }
.hc { font: 11px/1.2 var(--paper-font-body1_-_font-family, Roboto, sans-serif); display: flex; flex-direction: column; gap: 3px; background: var(--card-background-color, #fff); border: 1px solid var(--divider-color, #ddd); border-radius: 10px; padding: 4px; box-shadow: 0 1px 4px rgba(0,0,0,.12); color: var(--primary-text-color); }
.hc.leer { display: none; }
.hc .r { display: flex; gap: 3px; }
.hand-svg .hc button, .hc button { flex: 1 1 0; min-width: 0; min-height: 0; height: 22px; margin: 0; padding: 0 2px; line-height: 20px; border-radius: 7px; border: 1px solid var(--divider-color, #ccc); background: transparent; color: inherit; font: inherit; font-weight: 600; cursor: pointer; box-shadow: none; }
.hc button.on { background: var(--s21-orange, #f7931a); border-color: var(--s21-orange, #f7931a); color: #fff; }
.hc button.ein.on { background: #2da44e; border-color: #2da44e; }
.hc button.aus.on { background: #6e7781; border-color: #6e7781; }
.hc button:disabled { opacity: .45; cursor: default; }
.hc button.on:disabled { opacity: .7; }
.hc .st { text-align: center; font-size: 10px; color: var(--secondary-text-color); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.hc-miner { background: transparent; border: 0; box-shadow: none; padding: 0; font-size: 12px; }
.hc-miner input { height: 24px; width: 100%; box-sizing: border-box; padding: 3px 6px; border-radius: 7px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: inherit; font: inherit; }
.h-list { display: grid; gap: 6px; }
.h-row { display: grid; grid-template-columns: 28px 1fr auto auto; gap: 10px; align-items: center; padding: 8px 10px; border-radius: 12px; background: var(--secondary-background-color, rgba(127,127,127,.08)); }
.h-row.ist-hand { outline: 2px solid var(--s21-orange, #f7931a); }
.h-row .ico { font-size: 20px; text-align: center; }
.h-row small { display: block; color: var(--secondary-text-color); }
.h-row .seg2 { display: flex; gap: 4px; }
.h-row .seg2 button { min-height: 0; height: 32px; min-width: 64px; margin: 0; box-shadow: none; padding: 0 12px; border-radius: 999px; border: 1px solid var(--divider-color, #ccc); background: transparent; color: var(--primary-text-color); font: inherit; font-size: 13px; cursor: pointer; }
.h-row .seg2 button.on { background: var(--s21-orange, #f7931a); border-color: var(--s21-orange, #f7931a); color: #fff; font-weight: 600; }
.h-row .seg2 button.ein.on { background: #2da44e; border-color: #2da44e; }
.h-row .seg2 button.aus.on { background: #6e7781; border-color: #6e7781; }
.h-row .seg2 button:disabled { opacity: .45; cursor: default; }
.h-row .seg2 button.on:disabled { opacity: .7; }
@media (max-width: 640px) { .h-row { grid-template-columns: 28px 1fr; } .h-row .seg2 { grid-column: 2; } }
.km-alle { display: flex; flex-wrap: wrap; gap: 5px; align-items: center; }
.km-alle button, .km-modi button { padding: 5px 11px; border-radius: 999px; border: 1px solid var(--divider-color, #ccc); background: transparent; color: var(--primary-text-color); font: inherit; font-size: 12.5px; cursor: pointer; }
.km-kopf { display: flex; flex-wrap: wrap; gap: 6px 18px; margin: 6px 0 10px; font-size: 13.5px; color: var(--secondary-text-color); }
.km-kopf b { color: var(--primary-text-color); }
.km-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 8px; }
.km-t { padding: 10px 12px; border-radius: 14px; background: var(--secondary-background-color, rgba(127,127,127,.08)); display: grid; gap: 4px; font-size: 13px; }
.km-t.laeuft { box-shadow: inset 3px 0 0 #2da44e; }
.km-t.heiss { box-shadow: inset 3px 0 0 #e5534b; }
.km-t .n { display: flex; justify-content: space-between; gap: 6px; font-weight: 600; }
.km-t .n small { font-weight: 400; color: var(--secondary-text-color); }
.km-t .w { display: flex; gap: 10px; flex-wrap: wrap; }
.km-t .g { color: var(--secondary-text-color); font-size: 12px; min-height: 15px; }
.km-modi { display: flex; gap: 4px; flex-wrap: wrap; }
.km-modi button { padding: 3px 8px; font-size: 12px; }
.km-modi button.on { background: var(--s21-orange, #f7931a); border-color: var(--s21-orange, #f7931a); color: #fff; font-weight: 600; }
.km-box { max-width: 1050px; width: calc(100vw - 32px); }
.km-tab { width: 100%; border-collapse: collapse; font-size: 13px; }
.km-tab th { text-align: left; font-weight: 600; padding: 4px; color: var(--secondary-text-color); }
.km-tab td { padding: 3px 4px; }
.km-tab input { width: 100%; box-sizing: border-box; padding: 5px 7px; border-radius: 8px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: var(--primary-text-color); font: inherit; }
.km-tab td.num { width: 76px; }
.km-tab td.num:nth-child(6) { width: 104px; }
.km-tab td.del { width: 32px; }
.km-tab td.del button { border: 0; background: transparent; cursor: pointer; font-size: 15px; }
`;

const HAND_ROLLEN_STOPP_WARN = "Achtung: Läuft der Miner, schaltet die Sicherheit bei ausgeschalteter Kühlerpumpe sofort ab (Notaus).";

export function installHand(cls, h) {
  const { fmt, escapeHtml } = h;
  const P = cls.prototype;
  const attrs = (self) => ((self.st("status") || {}).attributes || {});
  const kw = (w) => (!Number.isFinite(w) ? "–" : Math.abs(w) >= 1000 ? `${fmt(w / 1000, 2)} kW` : `${fmt(w)} W`);
  const diffTxt = (d) => {
    if (!Number.isFinite(d) || d <= 0) return "–";
    const u = [["E", 1e18], ["P", 1e15], ["T", 1e12], ["G", 1e9], ["M", 1e6], ["k", 1e3]].find(([, f]) => d >= f);
    return u ? `${fmt(d / u[1], d / u[1] < 10 ? 2 : 1)} ${u[0]}` : fmt(d);
  };
  const ghTxt = (gh) => (!Number.isFinite(gh) ? "–" : gh >= 1000 ? `${fmt(gh / 1000, 2)} TH/s` : gh >= 1 ? `${fmt(gh, gh < 10 ? 1 : 0)} GH/s` : `${fmt(gh * 1000, 1)} MH/s`);

  P._handWs = async function (rolle, aktion) {
    try {
      await this._hass.callWS({ type: "s21_heizung/hand", rolle, aktion });
    } catch (e) {
      alert(e.message || String(e));
    }
  };

  P._handZustand = function (g) {
    const s = this.st(g.rolle);
    if (!this.id(g.rolle)) return { da: false };
    if (!s || s.state === "unavailable" || s.state === "unknown") return { da: true, offline: true };
    const dom = this.id(g.rolle).split(".")[0];
    const schaltbar = ["switch", "input_boolean", "light", "fan", "cover"].includes(dom);
    if (g.art === "ventil") {
      const drin = this._pufferImSystem();
      return { da: true, schaltbar, weg: drin === true ? "puffer" : drin === false ? "kessel" : null, txt: drin === true ? "→ Puffer" : drin === false ? "→ Kessel" : s.state };
    }
    const v = parseFloat(s.state);
    const an = Number.isFinite(v) ? v > 0 : ["on", "open", "heat"].includes(s.state);
    return { da: true, schaltbar, an, txt: Number.isFinite(v) ? `${fmt(v)} ${(s.attributes || {}).unit_of_measurement || ""}`.trim() : an ? "an" : "aus" };
  };

  P._handCtl = function (g, z, hand, gross = false) {
    const dis = !hand || !z.schaltbar ? "disabled" : "";
    const modus = `<button data-hr="${g.rolle}" data-ha="auto" class="${hand ? "" : "on"}">Auto</button><button data-hr="${g.rolle}" data-ha="hand" class="${hand ? "on" : ""}" ${z.schaltbar ? "" : "disabled"}>Hand</button>`;
    const akt =
      g.art === "ventil"
        ? `<button data-hr="${g.rolle}" data-ha="puffer" class="ein ${z.weg === "puffer" ? "on" : ""}" ${dis}>Puffer</button><button data-hr="${g.rolle}" data-ha="kessel" class="aus ${z.weg === "kessel" ? "on" : ""}" ${dis}>Kessel</button>`
        : `<button data-hr="${g.rolle}" data-ha="an" class="ein ${z.an ? "on" : ""}" ${dis}>Ein</button><button data-hr="${g.rolle}" data-ha="aus" class="aus ${z.an === false ? "on" : ""}" ${dis}>Aus</button>`;
    if (gross) return `<div class="seg2">${modus}</div><div class="seg2">${akt}</div>`;
    return `<div class="r">${modus}</div><div class="r">${akt}</div>`;
  };

  P._handSetup = function () {
    const v = this.shadowRoot.querySelector('.view[data-view="hand"]');
    if (!v || v._ok) return;
    v._ok = true;
    v.addEventListener("click", async (ev) => {
      const b = ev.target.closest("button");
      if (!b || b.disabled) return;
      if (b.dataset.hr) {
        const rolle = b.dataset.hr;
        const a = b.dataset.ha;
        if (a === "aus" && rolle === this._mainPump() && !confirm(`Kühlerpumpe von Hand ausschalten?\n${HAND_ROLLEN_STOPP_WARN}`)) return;
        await this._handWs(rolle, a);
        return;
      }
      if (b.dataset.hm) {
        const id = this.id("steuerung");
        if (b.dataset.hm === "Automatik" || b.dataset.hm === "Hand") {
          if (!id) return alert("Hand/Automatik ist nicht zugeordnet.");
          this.call("select", "select_option", { entity_id: id, option: b.dataset.hm });
        } else if (b.dataset.hm === "start") {
          try {
            await this._hass.callService("s21_heizung", "start", {});
          } catch (e) {
            alert(`Start abgelehnt: ${e.message || e}`);
          }
        } else if (b.dataset.hm === "stop") {
          if (confirm("Miner stoppen? Die Pumpen laufen danach noch nach.")) this._hass.callService("s21_heizung", "stop", {});
        }
      }
    });
    v.addEventListener("change", (ev) => {
      const inp = ev.target.closest("input[data-hw]");
      if (!inp) return;
      const id = this.id("hand_watt");
      const w = Number(inp.value);
      if (id && Number.isFinite(w)) this.call("number", "set_value", { entity_id: id, value: w });
    });
    this.$("h-alle-auto").addEventListener("click", async () => {
      if (!confirm("Alle Pumpen und Ventile zurück auf Automatik stellen?")) return;
      await this._handWs("", "alle_auto");
    });
  };

  P._renderHand = function () {
    this._handSetup();
    const root = this.shadowRoot;
    const svg = this.$("h-svg");
    if (!svg) return;
    const s = this._settings || {};
    const A = attrs(this);
    const hand = A.hand || {};
    const ueb = this._ueb();
    svg.classList.toggle("ueb", ueb);
    svg.classList.toggle("luft", this._luft());
    svg.classList.toggle("ohne-kamin", !s.kamin_aktiv && !this.id("kamin_pumpe"));
    svg.classList.toggle("ohne-ww", !this.id("ww_ventil") && !this.id("ww_temp"));
    svg.classList.toggle("ohne-kessel", !s.oel_aktiv);
    svg.classList.toggle("ohne-nk", !this.id("pumpe_kuehler"));

    // Puffer & Temperaturen
    const tc = h.tempColor;
    const p2o = this.num("puffer_oben");
    const p2u = this.num("puffer_unten");
    const p1o = this.num("puffer1_oben");
    const p1u = this.num("puffer1_unten");
    const hasP1 = Number.isFinite(p1o) || Number.isFinite(p1u);
    root.querySelector("#hp2t").setAttribute("stop-color", tc(p2o));
    root.querySelector("#hp2b").setAttribute("stop-color", tc(p2u));
    root.querySelector("#hp1t").setAttribute("stop-color", tc(hasP1 ? p1o : p2o));
    root.querySelector("#hp1b").setAttribute("stop-color", tc(hasP1 ? p1u : p2u));
    this._set("h-p2o", Number.isFinite(p2o) ? `${fmt(p2o, 1)} °C` : "–");
    this._set("h-p2u", Number.isFinite(p2u) ? `${fmt(p2u, 1)} °C` : "–");
    this._set("h-p1o", hasP1 && Number.isFinite(p1o) ? `${fmt(p1o, 1)} °C` : "");
    this._set("h-p1u", hasP1 && Number.isFinite(p1u) ? `${fmt(p1u, 1)} °C` : "");
    const kT = Number.isFinite(this.num("kamin_temp")) ? this.num("kamin_temp") : this.num("kamin_heiss");
    this._set("h-k-t", Number.isFinite(kT) ? `${fmt(kT)} °C` : "–");
    this._set("h-ww-t", Number.isFinite(this.num("ww_temp")) ? `${fmt(this.num("ww_temp"))} °C` : "–");
    const k = this._k ? this._k() : { icon: "🛢️", kessel: "Kessel" };
    this._set("h-kessel-lbl", `${k.icon} ${k.art === "oel" ? "Öl" : k.kessel}`);
    const br = s.oel_aktiv && this._oelAn ? this._oelAn() : null;
    this._set("h-kessel-st", br === true ? "Brenner an" : br === false ? "Brenner aus" : "");

    // Miner
    const leistung = this.num("leistung");
    const minerOn = this.on("miner_switch") || leistung > 200;
    const modus = (this.st("steuerung") || {}).state || "–";
    const mHand = modus === "Hand";
    this._set("h-m-w", minerOn ? `${fmt(leistung)} W` : "aus");
    this._set("h-m-st", A.notaus ? `NOTAUS – ${A.notaus}` : A.phase === "vorlauf" ? "Pumpen-Vorlauf …" : A.phase === "nachlauf" ? "Nachlauf …" : mHand ? "Handbetrieb" : "Automatik");
    const hw = this.num("hand_watt");
    const mCtl = `<div class="r"><button data-hm="Automatik" class="${mHand ? "" : "on"}">Auto</button><button data-hm="Hand" class="${mHand ? "on" : ""}">Hand</button></div>
      <div class="r"><button data-hm="start" class="ein ${minerOn ? "on" : ""}" ${mHand ? "" : "disabled"}>Start</button><button data-hm="stop" class="aus ${minerOn ? "" : "on"}" ${mHand ? "" : "disabled"}>Stopp</button></div>
      <div class="r"><input type="number" min="500" step="100" data-hw="1" value="${Number.isFinite(hw) ? hw : ""}" ${mHand ? "" : "disabled"} title="Leistung im Handbetrieb (W)"></div>`;
    const mEl = this.$("h-m-ctl");
    const aktivEl = this.shadowRoot.activeElement;
    if (mEl.dataset.sig !== mCtl && !(aktivEl && mEl.contains(aktivEl))) {
      mEl.dataset.sig = mCtl;
      mEl.innerHTML = mCtl;
    }

    // Geräte
    const rows = [];
    const namen = [];
    for (const g of GERAETE) {
      const z = this._handZustand(g);
      const isHand = !!hand[g.rolle];
      const dev = root.querySelector(`[data-hdev="${g.rolle}"]`);
      const grp = root.querySelector(`[data-hg="${g.rolle}"]`);
      grp.style.display = z.da ? "" : "none";
      if (!z.da) continue;
      dev.classList.toggle("an", !!z.an);
      dev.classList.toggle("weg", g.art === "ventil" && z.weg === "puffer");
      dev.classList.toggle("ist-hand", isHand);
      dev.classList.toggle("fehlt", !!z.offline);
      const html = z.offline ? `<div class="st">offline</div>` : `${this._handCtl(g, z, isHand)}<div class="st">${escapeHtml(z.txt || "")}${z.schaltbar ? "" : " · nur Messwert"}</div>`;
      const el = root.querySelector(`[data-hc="${g.rolle}"]`);
      if (el.innerHTML !== html) el.innerHTML = html;
      if (isHand) namen.push(g.name);
      const zw = hand[g.rolle] && hand[g.rolle].zwang ? " · von der Sicherheit umgeschaltet" : "";
      rows.push(`<div class="h-row ${isHand ? "ist-hand" : ""}"><div class="ico">${g.icon}</div><div><b>${escapeHtml(g.name)}</b><small>${z.offline ? "offline" : escapeHtml(z.txt || "")}${isHand ? ` · Hand seit ${new Date(hand[g.rolle].seit * 1000).toLocaleTimeString(h.locale(), { hour: "2-digit", minute: "2-digit" })}` : " · Automatik"}${zw}${z.schaltbar === false ? " · nur Messwert, nicht schaltbar" : ""}</small></div>${z.offline ? "" : this._handCtl(g, z, isHand, true)}</div>`);
    }
    // Pumpen/Leitungen einfärben
    const an = (r) => this._onOff(r) === true;
    const pipe = (k, on) => {
      const p = root.querySelector(`[data-hp="${k}"]`);
      if (p) p.classList.toggle("an", !!on);
    };
    pipe("m-hot", minerOn && (an("kuehlpumpe") || an("pumpe_kuehler")));
    pipe("m-cold", minerOn && (an("kuehlpumpe") || an("pumpe_kuehler")));
    pipe("nk", an("pumpe_kuehler"));
    pipe("wt", an("pumpe2"));
    pipe("kamin", an("kamin_pumpe"));
    pipe("ww", an("ww_ventil"));
    ["hk-vl", "hk-vl2", "hk-rl"].forEach((k2) => pipe(k2, an("zirkpumpe")));
    pipe("kessel", an("zirkpumpe") && this._pufferImSystem() === false);
    this._set("h-nk-st", this.id("pumpe_kuehler") ? (an("pumpe_kuehler") ? "Pumpe an" : "Pumpe aus") : "");

    const minerRow = `<div class="h-row ${mHand ? "ist-hand" : ""}"><div class="ico">⛏️</div><div><b>Miner</b><small>${minerOn ? `${fmt(leistung)} W` : "aus"} · ${mHand ? "Handbetrieb – Start, Stopp und Leistung von dir" : "Automatik – die Regelung startet und stoppt"}</small></div><div class="seg2"><button data-hm="Automatik" class="${mHand ? "" : "on"}">Auto</button><button data-hm="Hand" class="${mHand ? "on" : ""}">Hand</button></div><div class="seg2"><button data-hm="start" class="ein ${minerOn ? "on" : ""}" ${mHand ? "" : "disabled"}>Start</button><button data-hm="stop" class="aus ${minerOn ? "" : "on"}" ${mHand ? "" : "disabled"}>Stopp</button></div></div>`;
    const km = A.kleinminer || {};
    const kmRow = km.anzahl ? `<div class="h-row"><div class="ico">🎰</div><div><b>Kleine Miner</b><small>${fmt(km.laufen || 0)} von ${fmt(km.anzahl)} laufen · Modus je Miner unter ⛏️ Mining</small></div></div>` : "";
    const listHtml = minerRow + rows.join("") + kmRow;
    const list = this.$("h-list");
    const fokus = this.shadowRoot.activeElement;
    if (list.innerHTML !== listHtml && !(fokus && list.contains(fokus) && fokus.tagName === "INPUT")) list.innerHTML = listHtml;

    const ban = this.$("h-banner");
    const n = Object.keys(hand).length;
    ban.hidden = !n && !mHand;
    const bt = [n ? `🖐️ <b>${n} ${n === 1 ? "Gerät" : "Geräte"} im Handbetrieb:</b> ${escapeHtml(namen.join(", "))} – die Regelung schaltet ${n === 1 ? "es" : "sie"} nicht.` : "", mHand ? "⛏️ <b>Miner im Handbetrieb</b> – startet und stoppt nur auf Knopfdruck." : ""].filter(Boolean).join("<br>");
    if (ban.innerHTML !== bt) ban.innerHTML = bt;
    const zh = Number(s.hand_zurueck_h) || 0;
    this._set("h-zurueck", zh > 0 ? `Handbetrieb endet automatisch nach ${fmt(zh)} h (⚙ Einstellungen › Heizung › Handbetrieb).` : "Handbetrieb bleibt, bis du ihn zurückstellst. Unter ⚙ Einstellungen › Heizung › Handbetrieb kannst du eine automatische Rückkehr einstellen.");
  };

  /* ===================== Kleine Miner ===================== */
  P._kmWs = async function (data) {
    try {
      const r = await this._hass.callWS({ type: "s21_heizung/kleinminer", ...data });
      if (r && r.settings) this._settings = { ...this._settings, ...r.settings };
      this._kmSig = null;
      this._renderKm();
      return r;
    } catch (e) {
      alert(e.message || String(e));
      return null;
    }
  };

  P._kmSetup = function () {
    const card = this.$("km-card");
    if (!card || card._ok) return;
    card._ok = true;
    card.addEventListener("click", async (ev) => {
      const b = ev.target.closest("button");
      if (!b) return;
      if (b.dataset.kmAlle) return this._kmWs({ aktion: "alle", modus: b.dataset.kmAlle });
      if (b.dataset.kmModus) return this._kmWs({ aktion: "modus", id: b.closest("[data-kmid]").dataset.kmid, modus: b.dataset.kmModus });
      if (b.dataset.kmNeu) {
        if (confirm("Diesen Miner neu starten?")) this._kmWs({ aktion: "neustart", id: b.closest("[data-kmid]").dataset.kmid });
        return;
      }
      if (b.dataset.k === "km-edit" || b.dataset.kmLeer) this._kmEdit();
    });
    ["km-m-close", "km-cancel"].forEach((k) => this.$(k).addEventListener("click", () => (this.$("km-modal").hidden = true)));
    this.$("km-add").addEventListener("click", () => {
      const rows = this.$("km-rows");
      if (rows.children.length >= 30) return (this.$("km-msg").textContent = "Höchstens 30 kleine Miner.");
      rows.insertAdjacentHTML("beforeend", this._kmZeile({ name: `Miner ${rows.children.length + 1}`, watt: 20, modus: "sonne" }));
    });
    this.$("km-rows").addEventListener("click", (ev) => {
      const b = ev.target.closest("button[data-km-del]");
      if (b) b.closest("tr").remove();
    });
    this.$("km-save").addEventListener("click", async () => {
      const liste = [...this.$("km-rows").querySelectorAll("tr")].map((tr) => {
        const g = (k) => (tr.querySelector(`[data-f="${k}"]`) || {}).value || "";
        return { id: tr.dataset.id || "", modus: tr.dataset.modus || "sonne", name: g("name").trim(), schalter: g("schalter").trim(), ip: g("ip").trim(), leistung: g("leistung").trim(), watt: Number(g("watt")) || 20, hash_gh: Number(String(g("hash_gh")).replace(",", ".")) || 0 };
      });
      this.$("km-msg").textContent = "Speichert …";
      const r = await this._kmWs({ aktion: "liste", liste });
      if (r) {
        this.$("km-msg").textContent = "";
        this.$("km-modal").hidden = true;
      } else this.$("km-msg").textContent = "Nicht gespeichert.";
    });
  };

  P._kmZeile = function (m) {
    const v = (x) => escapeHtml(String(x ?? ""));
    return `<tr data-id="${v(m.id)}" data-modus="${v(m.modus)}"><td><input data-f="name" value="${v(m.name)}" maxlength="40"></td><td><input data-f="schalter" list="km-dl-sw" value="${v(m.schalter)}" placeholder="switch.steckdose_…"></td><td><input data-f="ip" value="${v(m.ip)}" placeholder="192.168.1.50"></td><td><input data-f="leistung" list="km-dl-w" value="${v(m.leistung)}" placeholder="optional"></td><td class="num"><input data-f="watt" type="number" min="1" step="1" value="${v(m.watt)}"></td><td class="num"><input data-f="hash_gh" type="number" min="0" step="any" value="${m.hash_gh ? v(m.hash_gh) : ""}" placeholder="–"></td><td class="del"><button data-km-del="1" title="entfernen">🗑</button></td></tr>`;
  };

  P._kmEdit = function () {
    const liste = (((this._settings || {}).km || {}).liste || []);
    const st = this._hass.states;
    const ids = Object.keys(st);
    this.shadowRoot.querySelector("#km-dl-sw").innerHTML = ids.filter((e) => /^(switch|input_boolean|light)\./.test(e)).sort().map((e) => `<option value="${e}">${escapeHtml((st[e].attributes || {}).friendly_name || "")}</option>`).join("");
    this.shadowRoot.querySelector("#km-dl-w").innerHTML = ids.filter((e) => e.startsWith("sensor.") && /^k?W$/i.test(String((st[e].attributes || {}).unit_of_measurement || ""))).sort().map((e) => `<option value="${e}">${escapeHtml((st[e].attributes || {}).friendly_name || "")}</option>`).join("");
    this.$("km-rows").innerHTML = (liste.length ? liste : [{ name: "Bitaxe 1", watt: 20, modus: "sonne" }]).map((m) => this._kmZeile(m)).join("");
    this.$("km-msg").textContent = "";
    this.$("km-modal").hidden = false;
  };

  P._renderKm = function () {
    this._kmSetup();
    const card = this.$("km-card");
    if (!card) return;
    const A = attrs(this).kleinminer || {};
    const cfg = ((this._settings || {}).km || {}).liste || [];
    const sig = JSON.stringify([A, cfg.length]);
    if (sig === this._kmSig) return;
    this._kmSig = sig;
    if (!cfg.length) {
      this.$("km-kopf").innerHTML = `<span>Bitaxe, NerdQAxe, NerdMiner & Co. – bis zu 30 Stück, automatisch im PV-Überschuss oder rund um die Uhr.</span>`;
      this.$("km-grid").innerHTML = `<button class="primary" data-km-leer="1">＋ Kleine Miner hinzufügen</button>`;
      card.querySelector(".km-alle").style.visibility = "hidden";
      return;
    }
    card.querySelector(".km-alle").style.visibility = "";
    const teile = [
      `<span><b>${fmt(A.laufen || 0)}</b> von ${fmt(A.anzahl || cfg.length)} laufen</span>`,
      `<span><b>${kw(A.w)}</b></span>`,
      `<span><b>${ghTxt(A.gh)}</b></span>`,
      Number.isFinite(A.budget) ? `<span>Überschuss für Sonne-Miner <b>${kw(A.budget)}</b>${A.quelle ? ` (${escapeHtml(A.quelle)})` : ""}</span>` : A.quelle ? `<span>${escapeHtml(A.quelle)}</span>` : "",
      A.chance_tag ? `<span>Block-Chance heute <b>1 : ${fmt(Math.round(1 / A.chance_tag))}</b> · ≈ 1 Block in ${A.jahre >= 1000 ? fmt(Math.round(A.jahre)) : fmt(A.jahre, A.jahre < 10 ? 1 : 0)} Jahren</span>` : "",
      A.best ? `<span>Beste Difficulty <b>${diffTxt(A.best)}</b>${A.difficulty ? ` (Netz ${diffTxt(A.difficulty)})` : ""}</span>` : "",
    ];
    this.$("km-kopf").innerHTML = teile.filter(Boolean).join("");
    const live = Object.fromEntries((A.liste || []).map((x) => [x.id, x]));
    const MOD = [["sonne", "☀️ Sonne"], ["immer", "🔁 Immer"], ["aus", "⏹ Aus"], ["frei", "👁 Frei"]];
    this.$("km-grid").innerHTML = cfg
      .map((m) => {
        const l = live[m.id] || {};
        const heiss = /heiß/.test(l.grund || "");
        const werte = [
          l.laeuft ? `⚡ ${kw(l.w)}` : "aus",
          l.gh ? `⛏ ${ghTxt(l.gh)}` : "",
          Number.isFinite(l.temp) && l.temp ? `🌡 ${fmt(l.temp)} °C` : "",
          l.best ? `🏆 ${diffTxt(l.best)}` : "",
        ].filter(Boolean);
        const info = l.api && l.api_ok === false && l.laeuft ? `API: ${l.fehler || "nicht erreichbar"}` : l.grund || "";
        return `<div class="km-t ${l.laeuft ? "laeuft" : ""} ${heiss ? "heiss" : ""}" data-kmid="${escapeHtml(m.id)}">
          <div class="n"><span>${escapeHtml(m.name)}</span><small>${escapeHtml(l.modell || "")}</small></div>
          <div class="w">${werte.map((x) => `<span>${x}</span>`).join("")}</div>
          <div class="g">${escapeHtml(info)}</div>
          <div class="km-modi">${m.schalter ? MOD.map(([k, t]) => `<button data-km-modus="${k}" class="${m.modus === k ? "on" : ""}" title="${k === "frei" ? "nicht steuern, nur anzeigen" : ""}">${t}</button>`).join("") : `<span class="dim small">nur Anzeige – kein Schalter</span>`}${m.ip ? `<button data-km-neu="1" title="neu starten">↻</button>` : ""}</div>
        </div>`;
      })
      .join("");
  };
}
