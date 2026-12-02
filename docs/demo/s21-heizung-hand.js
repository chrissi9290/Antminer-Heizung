/* Energiezentrale – Handbetrieb-Seite (Pumpen, Ventile, Miner von Hand) und kleine Miner (Lotto/Solo) */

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
  { rolle: "hk2_pumpe", name: "Heizkreis 2", icon: "🔄", art: "pumpe", x: 1120, y: 236, px: 1134, py: 196, teil: "hz hk2" },
  { rolle: "hk3_pumpe", name: "Heizkreis 3", icon: "🔄", art: "pumpe", x: 1250, y: 236, px: 1264, py: 196, teil: "hz hk3" },
];

const pumpe = (g) =>
  `<g class="h-dev ${g.art}" data-hdev="${g.rolle}" transform="translate(${g.x},${g.y})">${
    g.art === "ventil"
      ? `<circle r="20" class="h-ring"/><path d="M-16,-11 L0,0 L-16,11Z" class="vport" data-port="puffer"/><path d="M16,-11 L0,0 L16,11Z" class="vport auf" data-port="aus"/><path d="M-11,-16 L0,0 L11,-16Z" class="vport" data-port="kessel"/><circle r="4" class="valve-c"/>`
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
    <div class="h-warn" data-k="h-warn" hidden></div>
    <section class="card schema-card h-card">
      <svg class="schema hand-svg" data-k="h-svg" viewBox="0 0 1100 640" preserveAspectRatio="xMidYMid meet">
        <defs>
          <linearGradient id="hp1g" x1="0" y1="0" x2="0" y2="1"><stop id="hp1t" offset="0%" stop-color="#888"/><stop id="hp1b" offset="100%" stop-color="#888"/></linearGradient>
          <linearGradient id="hp2g" x1="0" y1="0" x2="0" y2="1"><stop id="hp2t" offset="0%" stop-color="#888"/><stop id="hp2b" offset="100%" stop-color="#888"/></linearGradient>
          <linearGradient id="hp3g" x1="0" y1="0" x2="0" y2="1"><stop id="hp3t" offset="0%" stop-color="#888"/><stop id="hp3b" offset="100%" stop-color="#888"/></linearGradient>
        </defs>
        <g class="h-pipes">
          <path d="M210,320 H330" class="hpipe" data-hp="m-hot"/><path d="M330,440 H210" class="hpipe" data-hp="m-cold"/>
          <path d="M120,280 V120" class="hpipe h-nk" data-hp="nk"/>
          <path d="M390,320 H560 M560,440 H390" class="hpipe puf" data-hp="wt"/>
          <path d="M440,70 H560 M560,115 H440" class="hpipe hz kam" data-hp="kamin"/>
          <path d="M300,320 V580 H450" class="hpipe hz h-ww" data-hp="ww"/>
          <path d="M670,90 H710 M670,490 H710" class="hpipe thin puf hz" data-k="h-pverb"/>
          <path d="M820,260 H854" class="hpipe hz" data-hp="v-puf"/>
          <path d="M886,260 H916" class="hpipe hz" data-hp="hk-vl"/>
          <path d="M944,260 H1020 V330" class="hpipe hz" data-hp="hk-vl2"/>
          <path d="M1020,560 V610 H765 V540" class="hpipe hz" data-hp="hk-rl"/>
          <path d="M870,120 V244" class="hpipe hz h-kessel" data-hp="kessel"/>
          <path d="M820,150 H1120 V330" class="hpipe hz hk2" data-hp="hk2-vl"/>
          <path d="M1120,560 V600 H1020" class="hpipe hz hk2" data-hp="hk2-rl"/>
          <path d="M820,135 H1250 V330" class="hpipe hz hk3" data-hp="hk3-vl"/>
          <path d="M1250,560 V600 H1120" class="hpipe hz hk3" data-hp="hk3-rl"/>
          <path d="M600,572 V540 M640,540 V572" class="hpipe hz h-st" data-hp="st"/>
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
          <rect x="652" y="40" width="76" height="500" rx="22" fill="url(#hp3g)" class="tank p3" data-k="h-p3"/>
          <text x="690" y="30" text-anchor="middle" class="lbl small dim p3" data-k="h-p3l">Puffer 3</text>
          <text x="690" y="74" text-anchor="middle" class="lbl small on-tank p3" data-k="h-p3o"></text>
          <text x="690" y="525" text-anchor="middle" class="lbl small on-tank p3" data-k="h-p3u"></text>
          <text x="615" y="30" text-anchor="middle" class="lbl small dim" data-k="h-p2l">Puffer 2</text>
          <text x="765" y="30" text-anchor="middle" class="lbl small dim p1" data-k="h-p1l">Puffer 1</text>
          <text x="615" y="74" text-anchor="middle" class="lbl on-tank" data-k="h-p2o">–</text>
          <text x="615" y="525" text-anchor="middle" class="lbl on-tank" data-k="h-p2u">–</text>
          <text x="765" y="74" text-anchor="middle" class="lbl on-tank p1" data-k="h-p1o"></text>
          <text x="765" y="525" text-anchor="middle" class="lbl on-tank p1" data-k="h-p1u"></text>
        </g>
        <g class="hz h-ww"><rect x="450" y="545" width="70" height="80" rx="14" class="tank" fill="#e8823a"/><text x="485" y="538" text-anchor="middle" class="lbl small dim">🚿 WW</text><text x="485" y="592" text-anchor="middle" class="lbl small on-tank" data-k="h-ww-t">–</text></g>
        <g class="hz h-kessel"><rect x="850" y="25" width="200" height="95" rx="16" class="box"/><text x="866" y="56" class="lbl" data-k="h-kessel-lbl">🛢️ Kessel</text><text x="866" y="92" class="lbl dim" data-k="h-kessel-st"></text></g>
        <g class="hz"><rect x="980" y="330" width="80" height="230" rx="14" class="box"/>
          ${Array.from({ length: 5 }, (_, i) => `<rect x="${991 + i * 13}" y="348" width="7" height="194" rx="3" class="rib"/>`).join("")}
          <text x="1020" y="632" text-anchor="middle" class="lbl small dim">Heizkörper</text></g>
        <g class="hz hk2"><rect x="1080" y="330" width="80" height="230" rx="14" class="box"/><path d="M1092,350 H1148 V375 H1092 V400 H1148 V425 H1092 V450 H1148 V475 H1092 V500 H1148 V525 H1092 V545" class="rib-fb" data-k="h-hk2-sym"/><path d="M1094,348 V542 M1107,348 V542 M1120,348 V542 M1133,348 V542 M1146,348 V542" class="rib-hk" data-k="h-hk2-rib"/><text x="1120" y="632" text-anchor="middle" class="lbl small dim" data-k="h-hk2-l">Heizkreis 2</text></g>
        <g class="hz hk3"><rect x="1210" y="330" width="80" height="230" rx="14" class="box"/><path d="M1222,350 H1278 V375 H1222 V400 H1278 V425 H1222 V450 H1278 V475 H1222 V500 H1278 V525 H1222 V545" class="rib-fb" data-k="h-hk3-sym"/><path d="M1224,348 V542 M1237,348 V542 M1250,348 V542 M1263,348 V542 M1276,348 V542" class="rib-hk" data-k="h-hk3-rib"/><text x="1250" y="632" text-anchor="middle" class="lbl small dim" data-k="h-hk3-l">Heizkreis 3</text></g>
        <g class="hz h-st"><rect x="575" y="572" width="140" height="56" rx="10" class="box st-box"/><path d="M585,580 L705,580 M585,596 L705,596 M585,612 L705,612" class="st-lin"/><text x="645" y="603" text-anchor="middle" class="lbl small" data-k="h-st-t">☀️ Solar</text></g>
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
        <div class="chips km-alle"><span class="dim small">Alle:</span><button data-km-alle="sonne">☀️ Sonne</button><button data-km-alle="immer">🔁 Immer</button><button data-km-alle="aus">⏹ Aus</button><span class="km-sep"></span><span class="dim small">Profil:</span><button data-km-prof-alle="eco" title="Eco für alle">🌱</button><button data-km-prof-alle="standard" title="Standard für alle">⚖️</button><button data-km-prof-alle="turbo" title="Turbo für alle">🚀</button><button data-km-prof-alle="getunt" title="Getunt für alle (wo vorhanden)">🎯</button><button class="ghost" data-k="km-tune-alle" title="Alle nacheinander tunen">🎯 Alle tunen</button><span class="km-sep"></span><button class="ghost" data-k="km-pool">🎯 Solo-Pool</button><button class="ghost" data-k="km-stat-btn">📊 Statistik</button><button class="ghost" data-k="km-edit">✎ Bearbeiten</button></div>
      </div>
      <div class="km-kopf" data-k="km-kopf"></div>
      <div class="km-hinw" data-k="km-hinw"></div>
      <div class="km-grid" data-k="km-grid"></div>
      <div class="km-stat" data-k="km-stat" hidden></div>
    </section>
    <div class="modal" data-k="km-tmodal" hidden>
      <div class="modal-box">
        <h3>🎯 Auto-Tune: <span data-k="km-t-name"></span></h3>
        <p class="dim small" data-k="km-t-alle" hidden>Die Miner werden <b>nacheinander</b> getunt – immer nur einer, die anderen laufen normal weiter. Gut für die Nacht.</p>
        <p class="dim">Der Tuner probiert Takt und Kernspannung in kleinen Schritten aus – nur Werte, die der Miner selbst anbietet. Jede Stufe läuft ca. 12 Minuten (Neustart + Messung). Ein Durchlauf dauert einige Stunden; der Miner startet dabei mehrmals neu.</p>
        <div class="km-ziel">
          <label><input type="radio" name="km-ziel" value="effizienz" checked> <b>Beste Effizienz</b> – möglichst wenig Watt je TH (leise, kühl, ideal für Sonnenstrom)</label>
          <label><input type="radio" name="km-ziel" value="hashrate"> <b>Höchste Hashrate</b> – so schnell wie es innerhalb der Grenzen stabil läuft</label>
        </div>
        <p class="dim small">Sicherheit: Abbruch der Stufe ab Chip <span data-k="km-t-tmax">65</span> °C oder Spannungsregler <span data-k="km-t-vrmax">80</span> °C, bei Absturz oder zu vielen Fehlern. Am Ende wird die beste stabile Einstellung als Profil „🎯 Getunt“ gespeichert und aktiviert. Abbrechen jederzeit – dann geht der Miner zurück auf sein vorheriges Profil.</p>
        <div class="ed-actions static"><button class="primary" data-k="km-t-go">Auto-Tune starten</button><button class="ghost" data-k="km-t-cancel">Abbrechen</button></div>
      </div>
    </div>
    <div class="modal" data-k="km-pmodal" hidden>
      <div class="modal-box">
        <div class="card-head"><h3>Solo-Pool für alle kleinen Miner</h3><button class="ghost small" data-k="km-p-close">✕</button></div>
        <p class="dim small">Trägt Pool und deine Bitcoin-Adresse bei allen kleinen Miner mit IP-Adresse ein (AxeOS) und startet sie neu. Worker-Name = Name des Miners. Findet einer einen Block, geht die Belohnung direkt an diese Adresse.</p>
        <div class="lo-form km-pform">
          <label>Solo-Pool<input data-k="km-p-url" placeholder="stratum+tcp://solo.ckpool.org:3333"></label>
          <label>Deine Bitcoin-Adresse<input data-k="km-p-adr" placeholder="bc1q…"></label>
        </div>
        <div class="ed-actions static"><button class="primary" data-k="km-p-go">An alle senden</button><button class="ghost" data-k="km-p-cancel">Schließen</button><span class="ed-msg" data-k="km-p-msg"></span></div>
        <div data-k="km-p-erg"></div>
        <h4>🛟 Ersatz-Pool</h4>
        <p class="dim small">Springt automatisch ein, wenn der Solo-Pool ausfällt (AxeOS „Fallback“). Gleiche Adresse und Worker wie oben.</p>
        <div class="lo-form km-pform"><label>Ersatz-Pool<input data-k="km-p-ers" placeholder="stratum+tcp://public-pool.io:21496"></label></div>
        <div class="ed-actions static"><button class="ghost" data-k="km-p-ers-go">Ersatz-Pool an alle senden</button><span class="ed-msg" data-k="km-p-ers-msg"></span></div>
        <div data-k="km-p-ers-erg"></div>
      </div>
    </div>
    <div class="modal" data-k="km-modal" hidden>
      <div class="modal-box km-box">
        <div class="card-head"><h3>Kleine Miner bearbeiten</h3><button class="ghost small" data-k="km-m-close">✕</button></div>
        <p class="dim small">Bis zu 30 Stück. <b>Schalter</b> (z. B. Steckdose) zum Ein- und Ausschalten – ohne Schalter wird nur angezeigt. <b>IP-Adresse</b> für Bitaxe, NerdQAxe & Co. (AxeOS): Leistung, Hashrate, Temperatur und beste Difficulty kommen dann direkt vom Miner. Ohne IP zählt die Nennleistung bzw. ein Leistungssensor.</p>
        <div class="table-wrap"><table class="km-tab"><thead><tr><th>Name</th><th>Schalter</th><th>IP-Adresse (AxeOS)</th><th>Leistungssensor</th><th>Watt</th><th>GH/s</th><th></th></tr></thead><tbody data-k="km-rows"></tbody></table></div>
        <datalist id="km-dl-sw"></datalist><datalist id="km-dl-w"></datalist>
        <div class="km-such"><button class="ghost" data-k="km-such">🔍 Im Netz suchen</button><input data-k="km-netz" placeholder="automatisch (z. B. 192.168.1.0/24)"><span class="ed-msg" data-k="km-such-msg"></span></div>
        <div data-k="km-such-erg"></div>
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
.hand-svg .vport { fill: #9aa0a6; stroke: var(--card-background-color, #fff); stroke-width: 1.5; }
.hand-svg .vport.auf { fill: #2da44e; }
.hand-svg .hpipe.weg { stroke: var(--s21-orange, #f7931a); opacity: .45; }
.hand-svg .hflow { fill: none; stroke: rgba(255,255,255,.9); stroke-width: 2.5; stroke-dasharray: 3 13; stroke-linecap: round; display: none; pointer-events: none; }
.hand-svg .hflow.an { display: inline; animation: hflow 0.9s linear infinite; }
@keyframes hflow { to { stroke-dashoffset: -16; } }
.h-row .z { font-size: 12px; color: var(--secondary-text-color); }
.h-row .z button { border: 0; background: transparent; cursor: pointer; font: inherit; color: var(--s21-orange, #f7931a); padding: 0 4px; }
.h-warn { margin: 0 0 12px; padding: 10px 14px; border-radius: 12px; background: rgba(229,83,75,.12); border: 1px solid #e5534b; font-size: 14px; }
.hand-svg .h-dev.fehlt { opacity: .25; }
.hand-svg .hpipe { fill: none; stroke: #9aa0a6; stroke-width: 9; stroke-linejoin: round; opacity: .55; }
.hand-svg .hpipe.thin { stroke-width: 5; }
.hand-svg .hpipe.an { stroke: var(--s21-orange, #f7931a); opacity: 1; }
@media (max-width: 760px) { .hand-svg .h-fo { display: none; } }
.hand-svg .rib-fb { fill: none; stroke: #e5534b; stroke-width: 4; stroke-linejoin: round; opacity: .7; }
.hand-svg .rib-hk { stroke: var(--divider-color, #ccc); stroke-width: 7; stroke-linecap: round; }
.hand-svg .st-box { fill: #1f3b57; }
.hand-svg .st-lin { stroke: #6fa8dc; stroke-width: 2; }
.hand-svg .h-st text { fill: #fff; }
.hand-svg.ohne-hk2 .hk2, .hand-svg.ohne-hk3 .hk3, .hand-svg.ohne-st .h-st, .hand-svg.ohne-p3 .p3, .hand-svg.ein-puffer .p1 { display: none; }
.hand-svg.ueb .hz, .hand-svg.ueb .puf, .hand-svg.ohne-kamin .kam, .hand-svg.ohne-ww .h-ww, .hand-svg.ohne-kessel .h-kessel, .hand-svg.ohne-nk .h-nk { display: none; }
.hand-svg.luft .h-g, .hand-svg.luft .h-pipes, .hand-svg.luft .puf, .hand-svg.luft .h-nk { display: none; }
@keyframes s21spin { to { transform: rotate(360deg); } }
.hc { font: 11px/1.2 var(--paper-font-body1_-_font-family, Roboto, sans-serif); display: flex; flex-direction: column; gap: 3px; background: var(--card-background-color, #fff); border: 1px solid var(--divider-color, #ddd); border-radius: 10px; padding: 4px; box-shadow: 0 1px 4px rgba(0,0,0,.12); color: var(--primary-text-color); }
.hc.leer { display: none; }
.hc .r { display: flex; gap: 3px; }
.hand-svg .hc button, .hc button { display: inline-flex; align-items: center; justify-content: center; flex: 1 1 0; min-width: 0; min-height: 0; height: 22px; margin: 0; padding: 0 2px; line-height: 20px; border-radius: 7px; border: 1px solid var(--divider-color, #ccc); background: transparent; color: inherit; font: inherit; font-weight: 600; cursor: pointer; box-shadow: none; }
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
.h-row .seg2 button { display: inline-flex; align-items: center; justify-content: center; vertical-align: middle; min-height: 0; height: 32px; min-width: 64px; margin: 0; box-shadow: none; padding: 0 12px; border-radius: 999px; border: 1px solid var(--divider-color, #ccc); background: transparent; color: var(--primary-text-color); font: inherit; font-size: 13px; cursor: pointer; }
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
.km-sep { width: 1px; height: 18px; background: var(--divider-color, #ccc); margin: 0 4px; }
.km-prof { display: flex; gap: 3px; flex-wrap: wrap; align-items: center; margin-top: 4px; }
.km-prof button { padding: 3px 8px; border-radius: 999px; border: 1px solid var(--divider-color, #ccc); background: transparent; color: var(--primary-text-color); font: inherit; font-size: 12px; cursor: pointer; }
.km-prof button.on { background: #1e88e5; border-color: #1e88e5; color: #fff; font-weight: 600; }
.km-prof button:disabled { opacity: .35; cursor: default; }
.km-prof .tune { margin-left: auto; }
.km-tz { font-size: 11.5px; color: var(--secondary-text-color); margin-top: 3px; line-height: 1.35; }
.km-tz b { color: var(--primary-text-color); }
.km-tl { margin-top: 4px; padding: 6px 8px; border-radius: 10px; background: rgba(30,136,229,.1); font-size: 12px; }
.km-tl .bar { height: 5px; border-radius: 3px; background: rgba(127,127,127,.2); overflow: hidden; margin: 4px 0; } .km-tl .bar i { display: block; height: 100%; background: #1e88e5; }
.km-tl table { width: 100%; border-collapse: collapse; font-size: 11px; margin-top: 4px; } .km-tl td { padding: 1px 3px; border-bottom: 1px solid rgba(127,127,127,.15); }
.km-tl button { padding: 2px 8px; border-radius: 999px; border: 1px solid var(--divider-color, #ccc); background: transparent; color: var(--primary-text-color); font: inherit; font-size: 11.5px; cursor: pointer; }
.km-ziel { display: flex; flex-direction: column; gap: 8px; margin: 10px 0; } .km-ziel label { display: flex; gap: 8px; align-items: flex-start; font-size: 13.5px; }
.km-modi button { padding: 3px 8px; font-size: 12px; }
.km-modi button.on { background: var(--s21-orange, #f7931a); border-color: var(--s21-orange, #f7931a); color: #fff; font-weight: 600; }
.km-such { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin: 8px 0; }
.km-such input { padding: 6px 9px; border-radius: 8px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: var(--primary-text-color); font: inherit; min-width: 230px; }
.km-fund { display: grid; gap: 4px; margin: 4px 0 10px; font-size: 13px; }
.km-fund label { display: flex; gap: 8px; align-items: center; }
.km-pform { display: grid; gap: 10px; margin: 10px 0; }
.km-pform label { display: grid; gap: 4px; font-size: 13px; }
.km-pform input { padding: 7px 9px; border-radius: 8px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: var(--primary-text-color); font: inherit; }
.km-stat { margin-top: 12px; }
.km-stat h4 { margin: 14px 0 6px; }
.km-hinw p { margin: 4px 0 8px; }
.km-stat table { width: 100%; border-collapse: collapse; font-size: 13px; }
.km-stat th, .km-stat td { padding: 5px 6px; text-align: right; border-bottom: 1px solid var(--divider-color, #eee); white-space: nowrap; }
.km-stat th:first-child, .km-stat td:first-child, .km-stat th:nth-child(2), .km-stat td:nth-child(2) { text-align: left; }
.km-t .warn { color: #e5534b; font-size: 12px; }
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
    this.$("h-svg").querySelectorAll("path[data-hp]").forEach((p) => {
      const f = p.cloneNode();
      f.setAttribute("class", "hflow");
      f.removeAttribute("data-hp");
      f.dataset.hpf = p.dataset.hp;
      p.after(f);
    });
    v.addEventListener("click", async (ev) => {
      const b = ev.target.closest("button");
      if (!b || b.disabled) return;
      if (b.dataset.hz) {
        if (confirm("Pumpe gewartet? Der Wartungszähler beginnt wieder bei 0 (Laufzeit und Starts gesamt bleiben).")) await this._handWs(b.dataset.hz, "zaehler_reset");
        return;
      }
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
    /* Baukasten: Puffer-Anzahl, Heizkreise, Solarthermie */
    const nP = Math.max(1, Math.min(3, Number(s.puffer_anzahl) || 2));
    const nHk = Math.max(1, Math.min(3, Number(s.hk_anzahl) || 1));
    svg.classList.toggle("ohne-p3", nP < 3);
    svg.classList.toggle("ein-puffer", nP === 1);
    svg.classList.toggle("ohne-hk2", nHk < 2);
    svg.classList.toggle("ohne-hk3", nHk < 3);
    svg.classList.toggle("ohne-st", !Number(s.st_aktiv));
    svg.setAttribute("viewBox", `0 0 ${nHk >= 3 ? 1400 : nHk === 2 ? 1270 : 1100} 640`);
    if (this._hGeo !== nP) {
      this._hGeo = nP;
      const p2 = this.$("h-svg").querySelector('[fill="url(#hp2g)"]');
      const p1 = this.$("h-p1");
      const setx = (el, x, w) => {
        el.setAttribute("x", x);
        el.setAttribute("width", w);
      };
      const tx = (k, x) => this.$(k) && this.$(k).setAttribute("x", x);
      if (nP === 1) {
        setx(p2, 560, 260);
        ["h-p2l", "h-p2o", "h-p2u"].forEach((k) => tx(k, 690));
        this.$("h-pverb").setAttribute("d", "");
      } else if (nP === 3) {
        setx(p2, 560, 76);
        setx(p1, 744, 76);
        ["h-p2l", "h-p2o", "h-p2u"].forEach((k) => tx(k, 598));
        ["h-p1l", "h-p1o", "h-p1u"].forEach((k) => tx(k, 782));
        this.$("h-pverb").setAttribute("d", "M636,90 H652 M636,490 H652 M728,90 H744 M728,490 H744");
      } else {
        setx(p2, 560, 110);
        setx(p1, 710, 110);
        ["h-p2l", "h-p2o", "h-p2u"].forEach((k) => tx(k, 615));
        ["h-p1l", "h-p1o", "h-p1u"].forEach((k) => tx(k, 765));
        this.$("h-pverb").setAttribute("d", "M670,90 H710 M670,490 H710");
      }
    }
    this._set("h-p2l", nP === 1 ? "Puffer" : "Puffer 2");
    for (const n of [2, 3]) {
      const fb = s[`hk${n}_art`] === "fussboden";
      this.$(`h-hk${n}-sym`).style.display = fb ? "" : "none";
      this.$(`h-hk${n}-rib`).style.display = fb ? "none" : "";
      this._set(`h-hk${n}-l`, `${fb ? "Fußboden" : "Heizkörper"} ${n}`);
    }
    {
      const kt = this.num("st_kollektor");
      this._set("h-st-t", `☀️ Solar ${Number.isFinite(kt) ? fmt(kt, 0) + " °C" : ""}`);
    }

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
    root.querySelector("#hp3t").setAttribute("stop-color", tc(this.num("puffer3_oben")));
    root.querySelector("#hp3b").setAttribute("stop-color", tc(this.num("puffer3_unten")));
    this._set("h-p3o", Number.isFinite(this.num("puffer3_oben")) ? `${fmt(this.num("puffer3_oben"), 0)}°` : "");
    this._set("h-p3u", Number.isFinite(this.num("puffer3_unten")) ? `${fmt(this.num("puffer3_unten"), 0)}°` : "");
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
    const wpA = A.wp || {};
    this._set("h-kessel-st", wpA.sg ? `SG ${wpA.sg}: ${{ 1: "Sperre", 2: "Normal", 3: "Empfehlung", 4: "Anlauf" }[wpA.sg]}` : br === true ? "Brenner an" : br === false ? "Brenner aus" : "");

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
      const zz = (A.pumpen_zaehler || {})[g.rolle];
      const zTxt = zz ? `<div class="z">⏱ ${fmt(zz.h, zz.h < 100 ? 1 : 0)} h · ${fmt(zz.starts)} Starts (heute ${fmt(zz.heute)})${Number(s.pumpe_wartung_h) > 0 ? ` · seit Wartung ${fmt(zz.wartung_h, 0)} von ${fmt(Number(s.pumpe_wartung_h))} h` : ""}<button data-hz="${g.rolle}" title="Wartungszähler zurücksetzen">🔧 gewartet</button></div>` : "";
      rows.push(`<div class="h-row ${isHand ? "ist-hand" : ""}"><div class="ico">${g.icon}</div><div><b>${escapeHtml(g.name)}</b>${zTxt}<small>${z.offline ? "offline" : escapeHtml(z.txt || "")}${isHand ? ` · Hand seit ${new Date(hand[g.rolle].seit * 1000).toLocaleTimeString(h.locale(), { hour: "2-digit", minute: "2-digit" })}` : " · Automatik"}${zw}${z.schaltbar === false ? " · nur Messwert, nicht schaltbar" : ""}</small></div>${z.offline ? "" : this._handCtl(g, z, isHand, true)}</div>`);
    }
    // Pumpen/Leitungen einfärben
    const an = (r) => this._onOff(r) === true;
    const pipe = (k, on, weg = false) => {
      const p = root.querySelector(`[data-hp="${k}"]`);
      if (p) {
        p.classList.toggle("an", !!on);
        p.classList.toggle("weg", !on && !!weg);
      }
      const f = root.querySelector(`[data-hpf="${k}"]`);
      if (f) f.classList.toggle("an", !!on);
    };
    pipe("m-hot", minerOn && (an("kuehlpumpe") || an("pumpe_kuehler")));
    pipe("m-cold", minerOn && (an("kuehlpumpe") || an("pumpe_kuehler")));
    pipe("nk", an("pumpe_kuehler"));
    pipe("wt", an("pumpe2"));
    pipe("kamin", an("kamin_pumpe"));
    pipe("ww", an("ww_ventil"));
    const zirk = an("zirkpumpe");
    const drin = this.id("ventil") ? this._pufferImSystem() : true;
    ["hk-vl", "hk-vl2", "hk-rl"].forEach((k2) => pipe(k2, zirk, true));
    pipe("v-puf", zirk && drin !== false, drin !== false);
    pipe("kessel", zirk && drin === false, drin === false);
    pipe("hk2-vl", an("hk2_pumpe"), true);
    pipe("hk2-rl", an("hk2_pumpe"), true);
    pipe("hk3-vl", an("hk3_pumpe"), true);
    pipe("hk3-rl", an("hk3_pumpe"), true);
    pipe("st", this.id("st_pumpe") ? this._onOff("st_pumpe") === true : false);
    const vd = root.querySelector('[data-hdev="ventil"]');
    if (vd) {
      vd.querySelector('[data-port="puffer"]').classList.toggle("auf", drin === true);
      vd.querySelector('[data-port="kessel"]').classList.toggle("auf", drin === false);
    }
    this._set("h-nk-st", this.id("pumpe_kuehler") ? (an("pumpe_kuehler") ? "Pumpe an" : "Pumpe aus") : "");

    const minerRow = `<div class="h-row ${mHand ? "ist-hand" : ""}"><div class="ico">⛏️</div><div><b>Miner</b><small>${minerOn ? `${fmt(leistung)} W` : "aus"} · ${mHand ? "Handbetrieb – Start, Stopp und Leistung von dir" : "Automatik – die Regelung startet und stoppt"}</small></div><div class="seg2"><button data-hm="Automatik" class="${mHand ? "" : "on"}">Auto</button><button data-hm="Hand" class="${mHand ? "on" : ""}">Hand</button></div><div class="seg2"><button data-hm="start" class="ein ${minerOn ? "on" : ""}" ${mHand ? "" : "disabled"}>Start</button><button data-hm="stop" class="aus ${minerOn ? "" : "on"}" ${mHand ? "" : "disabled"}>Stopp</button></div></div>`;
    const km = A.kleinminer || {};
    const kmRow = km.anzahl ? `<div class="h-row"><div class="ico">🎰</div><div><b>Kleine Miner</b><small>${fmt(km.laufen || 0)} von ${fmt(km.anzahl)} laufen · Modus je Miner unter ⛏️ Mining</small></div></div>` : "";
    const listHtml = minerRow + rows.join("") + kmRow;
    const list = this.$("h-list");
    const fokus = this.shadowRoot.activeElement;
    if (list.innerHTML !== listHtml && !(fokus && list.contains(fokus) && fokus.tagName === "INPUT")) list.innerHTML = listHtml;

    const warn = this.$("h-warn");
    warn.hidden = !A.ventil_warnung;
    if (A.ventil_warnung && warn.textContent !== `🔀 ${A.ventil_warnung}`) warn.textContent = `🔀 ${A.ventil_warnung}`;
    const ban = this.$("h-banner");
    const n = Object.keys(hand).length;
    ban.hidden = !n && !mHand;
    const bt = [n ? `🖐️ <b>${n} ${n === 1 ? "Gerät" : "Geräte"} im Handbetrieb:</b> ${escapeHtml(namen.join(", "))} – die Regelung schaltet ${n === 1 ? "es" : "sie"} nicht.` : "", mHand ? "⛏️ <b>Miner im Handbetrieb</b> – startet und stoppt nur auf Knopfdruck." : ""].filter(Boolean).join("<br>");
    if (ban.innerHTML !== bt) ban.innerHTML = bt;
    const zh = Number(s.hand_zurueck_h) || 0;
    this._set("h-zurueck", zh > 0 ? `Handbetrieb endet automatisch nach ${fmt(zh)} h (⚙ Einstellungen › Heizung › Handbetrieb & Pumpen).` : "Handbetrieb bleibt, bis du ihn zurückstellst. Unter ⚙ Einstellungen › Heizung › Handbetrieb & Pumpen kannst du eine automatische Rückkehr einstellen.");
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

  P._kmProfil = function (l) {
    if (!l.api) return "";
    const PR = [["eco", "🌱 Eco", "sparsam: weniger Takt und Spannung"], ["standard", "⚖️ Std", "Werkseinstellung"], ["turbo", "🚀 Turbo", "mehr Takt – fällt bei Hitze auf Standard zurück"], ["getunt", "🎯 Getunt", "Ergebnis des Auto-Tunes"]];
    const t = l.tune;
    const lauf = t && t.status === "laeuft";
    const g = l.getunt;
    const jth = Number.isFinite(l.jth) && l.jth ? ` · ${fmt(l.jth, 1)} J/TH` : "";
    const ist = l.freq ? `${fmt(l.freq)} MHz${l.volt ? ` · ${fmt(l.volt)} mV` : ""}${jth}${Number.isFinite(l.vr_temp) && l.vr_temp ? ` · VR ${fmt(l.vr_temp)} °C` : ""}` : "";
    let tz = "";
    const PN = { eco: "🌱 Eco", standard: "⚖️ Standard", turbo: "🚀 Turbo", getunt: "🎯 Getunt" };
    const extra = [];
    if (l.auto_grund) extra.push(`⚙️ ${escapeHtml(l.auto_grund)} → ${PN[l.profil] || l.profil}${l.basis && l.basis !== l.profil ? ` (gewählt: ${PN[l.basis] || l.basis})` : ""}`);
    if (l.tune_wartet) extra.push("🎯 wartet auf Auto-Tune");
    if (l.fallback) extra.push("🛟 läuft auf dem Ersatz-Pool");
    if (l.pool_still) extra.push(`⛏️ seit ${fmt(l.pool_still)} min keine Shares`);
    if (l.fw_neu) extra.push(`⬆️ AxeOS ${escapeHtml(l.fw_neu)} verfügbar${l.version ? ` (hat ${escapeHtml(l.version)})` : ""}`);
    if (extra.length) tz += `<div class="km-tz">${extra.join("<br>")}</div>`;
    if (lauf) {
      const pct = t.schritte_max ? Math.min(100, ((t.schritt - 1) / t.schritte_max) * 100) : 0;
      const ph = { setzen: "stellt ein", startet: "startet neu", misst: "misst" }[t.phase] || "";
      tz += `<div class="km-tl"><b>🎯 Auto-Tune (${t.ziel === "hashrate" ? "Hashrate" : "Effizienz"})</b> – Stufe ${fmt(t.schritt)}${t.schritte_max ? ` von max. ${fmt(t.schritte_max)}` : ""}${t.grund ? `: ${escapeHtml(t.grund)}` : ""} ${ph ? `– ${ph}` : ""}
        <div class="bar"><i style="width:${pct}%"></i></div>${t.rest_min != null ? `noch höchstens ca. ${t.rest_min >= 60 ? `${fmt(t.rest_min / 60, 1)} h` : `${fmt(t.rest_min)} min`} · ` : ""}<button data-km-tune-stop="1">Abbrechen</button> <button data-km-tune-tab="${escapeHtml(l.id)}">Messwerte</button></div>`;
    } else if (t && t.status === "abgebrochen") {
      tz += `<div class="km-tz">🎯 Letzter Auto-Tune abgebrochen: ${escapeHtml(t.grund || "")}</div>`;
    }
    const tab = this._kmTuneTab === l.id && t && (t.ergebnisse || []).length
      ? `<div class="km-tl"><table>${t.ergebnisse.map((e) => `<tr><td>${fmt(e.f)} MHz${e.v ? ` / ${fmt(e.v)} mV` : ""}</td><td>${e.gh ? `${fmt(e.gh)} GH/s` : ""}</td><td>${e.jth ? `${fmt(e.jth, 1)} J/TH` : ""}</td><td>${e.temp ? `${fmt(e.temp)} °C` : ""}</td><td>${e.stabil ? "✓" : `✗ ${escapeHtml(e.grund || (e.quote ? `${fmt(e.quote)} %` : ""))}`}</td></tr>`).join("")}</table></div>`
      : "";
    return `<div class="km-prof">${PR.map(([k, txt, tip]) => `<button data-km-prof="${k}" class="${l.profil === k ? "on" : ""}" title="${tip}" ${lauf || !l.profile_ok || (k === "getunt" && !g) ? "disabled" : ""}>${txt}</button>`).join("")}<button class="tune" data-km-tune="1" ${lauf || !l.profile_ok ? "disabled" : ""} title="Beste Einstellung automatisch suchen">🎯 Tune</button>${!lauf && t && (t.ergebnisse || []).length ? `<button data-km-tune-tab="${escapeHtml(l.id)}" title="Messwerte des letzten Tunes">📋</button>` : ""}</div>
      ${ist ? `<div class="km-tz">${ist}${g && l.profil === "getunt" ? ` · getunt ${escapeHtml(g.datum || "")} (${g.ziel === "hashrate" ? "Hashrate" : "Effizienz"})` : ""}</div>` : ""}${!l.profile_ok && l.api_ok ? `<div class="km-tz">Profile/Tune: AxeOS meldet keine Takt-Optionen (Firmware aktualisieren).</div>` : ""}${tz}${tab}`;
  };

  P._kmSetup = function () {
    const card = this.$("km-card");
    if (!card || card._ok) return;
    card._ok = true;
    card.addEventListener("click", async (ev) => {
      const b = ev.target.closest("button");
      if (!b) return;
      if (b.dataset.kmAlle) return this._kmWs({ aktion: "alle", modus: b.dataset.kmAlle });
      if (b.dataset.kmProfAlle) {
        if (!confirm("Profil für alle kleinen Miner mit IP setzen? Sie starten dabei neu.")) return;
        return this._kmWs({ aktion: "profil_alle", profil: b.dataset.kmProfAlle });
      }
      if (b.dataset.kmProf) return this._kmWs({ aktion: "profil", ziel: b.closest("[data-kmid]").dataset.kmid, profil: b.dataset.kmProf });
      if (b.dataset.kmTune) {
        const id = b.closest("[data-kmid]").dataset.kmid;
        const m = ((((this._settings || {}).km || {}).liste) || []).find((x) => x.id === id) || {};
        this._kmTuneId = id;
        this.$("km-t-name").textContent = m.name || id;
        this.$("km-t-alle").hidden = true;
        const st = this._settings || {};
        this.$("km-t-tmax").textContent = fmt(Number(st.km_tune_temp) || 65);
        this.$("km-t-vrmax").textContent = fmt(Number(st.km_tune_vr) || 80);
        const z = st.km_tune_ziel === "hashrate" ? "hashrate" : "effizienz";
        this.shadowRoot.querySelectorAll('input[name="km-ziel"]').forEach((r) => (r.checked = r.value === z));
        this.$("km-tmodal").hidden = false;
        return;
      }
      if (b.dataset.kmTuneStop) {
        if (!confirm("Auto-Tune abbrechen? Der Miner geht zurück auf sein vorheriges Profil.")) return;
        return this._kmWs({ aktion: "tune_abbruch", ziel: b.closest("[data-kmid]").dataset.kmid });
      }
      if (b.dataset.kmTuneTab) {
        this._kmTuneTab = this._kmTuneTab === b.dataset.kmTuneTab ? null : b.dataset.kmTuneTab;
        this._kmSig = null;
        return this._renderKm();
      }
      if (b.dataset.kmModus) return this._kmWs({ aktion: "modus", ziel: b.closest("[data-kmid]").dataset.kmid, modus: b.dataset.kmModus });
      if (b.dataset.kmNeu) {
        if (confirm("Diesen Miner neu starten?")) this._kmWs({ aktion: "neustart", ziel: b.closest("[data-kmid]").dataset.kmid });
        return;
      }
      if (b.dataset.k === "km-tune-alle") {
        const st = this._settings || {};
        this._kmTuneId = "__alle";
        this.$("km-t-name").textContent = "alle kleinen Miner";
        this.$("km-t-alle").hidden = false;
        this.$("km-t-tmax").textContent = fmt(Number(st.km_tune_temp) || 65);
        this.$("km-t-vrmax").textContent = fmt(Number(st.km_tune_vr) || 80);
        const z = st.km_tune_ziel === "hashrate" ? "hashrate" : "effizienz";
        this.shadowRoot.querySelectorAll('input[name="km-ziel"]').forEach((r) => (r.checked = r.value === z));
        this.$("km-tmodal").hidden = false;
        return;
      }
      if (b.dataset.kmPstatReset) {
        if (confirm("Profil-Vergleich zurücksetzen?")) this._kmWs({ aktion: "pstat_reset" });
        return;
      }
      if (b.dataset.k === "km-edit" || b.dataset.kmLeer) this._kmEdit();
      if (b.dataset.k === "km-stat-btn") {
        this._kmStatAuf = !this._kmStatAuf;
        this._kmSig = null;
        this._renderKm();
      }
      if (b.dataset.k === "km-pool") {
        const st = this._settings || {};
        this.$("km-p-url").value = st.solo_pool || "stratum+tcp://solo.ckpool.org:3333";
        this.$("km-p-adr").value = st.solo_adresse || "";
        this.$("km-p-ers").value = st.km_ersatz_pool || "stratum+tcp://public-pool.io:21496";
        this.$("km-p-ers-msg").textContent = "";
        this.$("km-p-ers-erg").innerHTML = "";
        this.$("km-p-msg").textContent = "";
        this.$("km-p-erg").innerHTML = "";
        this.$("km-pmodal").hidden = false;
      }
    });
    ["km-p-close", "km-p-cancel"].forEach((k) => this.$(k).addEventListener("click", () => (this.$("km-pmodal").hidden = true)));
    this.$("km-t-cancel").addEventListener("click", () => (this.$("km-tmodal").hidden = true));
    this.$("km-t-go").addEventListener("click", async () => {
      const r = this.shadowRoot.querySelector('input[name="km-ziel"]:checked');
      const alle = this._kmTuneId === "__alle";
      const ok = await this._kmWs(alle ? { aktion: "tune_alle", tune_ziel: r ? r.value : "effizienz" } : { aktion: "tune_start", ziel: this._kmTuneId, tune_ziel: r ? r.value : "effizienz" });
      if (ok) this.$("km-tmodal").hidden = true;
    });
    this.$("km-p-go").addEventListener("click", async () => {
      const n = ((((this._settings || {}).km || {}).liste) || []).filter((m) => m.ip).length;
      if (!n) return (this.$("km-p-msg").textContent = "Kein kleiner Miner mit IP-Adresse eingetragen.");
      if (!confirm(`Pool und Adresse an ${n} Miner senden? Sie starten dabei neu.`)) return;
      this.$("km-p-msg").textContent = "Sendet …";
      try {
        const r = await this._hass.callWS({ type: "s21_heizung/kleinminer", aktion: "pool_alle", pool: this.$("km-p-url").value.trim(), adresse: this.$("km-p-adr").value.trim() });
        if (r.settings) this._settings = { ...this._settings, ...r.settings };
        const ok = r.ergebnis.filter((x) => !x.fehler).length;
        this.$("km-p-msg").textContent = `${ok} von ${r.ergebnis.length} umgestellt.`;
        this.$("km-p-erg").innerHTML = `<ul class="dim small">${r.ergebnis.map((x) => `<li>${x.fehler ? "⚠" : "✓"} ${escapeHtml(x.name)}${x.fehler ? ` – ${escapeHtml(x.fehler)}` : ""}</li>`).join("")}</ul>`;
      } catch (e) {
        this.$("km-p-msg").textContent = e.message || String(e);
      }
    });
    this.$("km-p-ers-go").addEventListener("click", async () => {
      const n = ((((this._settings || {}).km || {}).liste) || []).filter((m) => m.ip).length;
      if (!n) return (this.$("km-p-ers-msg").textContent = "Kein kleiner Miner mit IP-Adresse eingetragen.");
      if (!confirm(`Ersatz-Pool an ${n} Miner senden? Sie starten dabei neu.`)) return;
      this.$("km-p-ers-msg").textContent = "Sendet …";
      try {
        const r = await this._hass.callWS({ type: "s21_heizung/kleinminer", aktion: "ersatz_alle", pool: this.$("km-p-ers").value.trim() });
        if (r.settings) this._settings = { ...this._settings, ...r.settings };
        const ok = r.ergebnis.filter((x) => !x.fehler).length;
        this.$("km-p-ers-msg").textContent = `${ok} von ${r.ergebnis.length} eingetragen.`;
        this.$("km-p-ers-erg").innerHTML = `<ul class="dim small">${r.ergebnis.map((x) => `<li>${x.fehler ? "⚠" : "✓"} ${escapeHtml(x.name)}${x.fehler ? ` – ${escapeHtml(x.fehler)}` : ""}</li>`).join("")}</ul>`;
      } catch (e) {
        this.$("km-p-ers-msg").textContent = e.message || String(e);
      }
    });
    this.$("km-such").addEventListener("click", async () => {
      this.$("km-such-msg").textContent = "Sucht … (bis zu 30 s)";
      this.$("km-such-erg").innerHTML = "";
      try {
        const r = await this._hass.callWS({ type: "s21_heizung/kleinminer", aktion: "suchen", subnetz: this.$("km-netz").value.trim() });
        const da = new Set([...this.$("km-rows").querySelectorAll('[data-f="ip"]')].map((i) => i.value.trim()));
        const neu = r.miner.filter((x) => !da.has(x.ip));
        this.$("km-such-msg").textContent = `${r.miner.length} gefunden in ${r.subnetz}${r.miner.length && !neu.length ? " – alle schon eingetragen" : ""}.`;
        if (!neu.length) return;
        this.$("km-such-erg").innerHTML = `<div class="km-fund">${neu.map((x, i) => `<label><input type="checkbox" checked data-fi="${i}"> <b>${escapeHtml(x.host || x.ip)}</b> ${escapeHtml(x.ip)} · ${escapeHtml(x.modell)} · ${fmt(x.gh)} GH/s · ${fmt(x.w, 1)} W</label>`).join("")}</div><button class="primary small" data-k="km-fund-ok">Ausgewählte übernehmen</button>`;
        this.$("km-fund-ok").addEventListener("click", () => {
          const rows = this.$("km-rows");
          this.$("km-such-erg").querySelectorAll("[data-fi]").forEach((c) => {
            const x = neu[Number(c.dataset.fi)];
            if (!c.checked || rows.children.length >= 30) return;
            rows.insertAdjacentHTML("beforeend", this._kmZeile({ name: x.host || `Bitaxe ${rows.children.length + 1}`, ip: x.ip, watt: Math.max(5, Math.round((x.w || 15) * 1.1)), modus: "sonne" }));
          });
          this.$("km-such-erg").innerHTML = "";
          this.$("km-such-msg").textContent = "Übernommen – Schalter optional eintragen, dann Speichern.";
        });
      } catch (e) {
        this.$("km-such-msg").textContent = e.message || String(e);
      }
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
        const warn = [l.pool_ok === false ? "⚠ nicht auf deinem Solo-Pool" : "", l.bloecke ? `🎉 ${fmt(l.bloecke)} Block gefunden!` : ""].filter(Boolean).join(" · ");
        return `<div class="km-t ${l.laeuft ? "laeuft" : ""} ${heiss ? "heiss" : ""}" data-kmid="${escapeHtml(m.id)}">
          <div class="n"><span>${escapeHtml(m.name)}</span><small>${escapeHtml(l.modell || "")}</small></div>
          <div class="w">${werte.map((x) => `<span>${x}</span>`).join("")}</div>
          <div class="g">${escapeHtml(info)}${l.stufe === "drossel" ? " ⬇" : ""}</div>${warn ? `<div class="warn">${escapeHtml(warn)}</div>` : ""}
          ${this._kmProfil(l)}
          <div class="km-modi">${m.schalter || l.steuerbar ? MOD.map(([k, t]) => `<button data-km-modus="${k}" class="${m.modus === k ? "on" : ""}" title="${k === "frei" ? "nicht steuern, nur anzeigen" : ""}">${t}</button>`).join("") : `<span class="dim small">nur Anzeige – kein Schalter${m.ip ? " (Pause braucht AxeOS ab 2.14)" : ""}</span>`}${m.ip ? `<button data-km-neu="1" title="neu starten">↻</button>` : ""}</div>
        </div>`;
      })
      .join("");
    const hw = this.$("km-hinw");
    if (hw) {
      const st = this._settings || {};
      const h = [];
      if ((A.tune_warte || []).length) h.push(`🎯 Auto-Tune-Warteschlange: ${A.tune_warte.map(escapeHtml).join(", ")}`);
      if (Number(st.km_auto_profil)) h.push("⚙️ Profil folgt dem Überschuss");
      if (Number(st.km_nacht_aktiv)) h.push(`🌙 Nachts ${fmt(Number(st.km_nacht_von) || 0)}–${fmt(Number(st.km_nacht_bis) || 0)} Uhr: ${escapeHtml(st.km_nacht_profil || "eco")}`);
      hw.innerHTML = h.length ? `<p class="dim small">${h.join(" · ")}</p>` : "";
    }
    const sb = this.$("km-stat");
    sb.hidden = !this._kmStatAuf;
    if (this._kmStatAuf) {
      const stats = (A.stats || []).slice().sort((x, y) => (y.best || 0) - (x.best || 0));
      const ct = (e) => (Number.isFinite(e) ? `${fmt(e, 2)} €` : "–");
      const kwhT = (k) => `${fmt(k, k < 10 ? 2 : 1)} kWh`;
      sb.innerHTML = stats.length
        ? `<div class="table-wrap"><table><thead><tr><th>#</th><th>Miner</th><th>🏆 Beste Diff</th><th>Monat kWh</th><th>davon PV</th><th>Monat Netzkosten</th><th>Monat Laufzeit</th><th>Monat Shares</th><th>12 Mon. kWh</th><th>12 Mon. Kosten</th><th>Blöcke</th></tr></thead><tbody>${stats
            .map((x, i) => `<tr><td>${i + 1}</td><td>${escapeHtml(x.name)}</td><td>${diffTxt(x.best)}</td><td>${kwhT(x.monat.kwh)}</td><td>${x.monat.kwh ? fmt((x.monat.pv_kwh / x.monat.kwh) * 100) + " %" : "–"}</td><td>${ct(x.monat.eur)}</td><td>${fmt(x.monat.h, 0)} h</td><td>${fmt(x.monat.shares)}</td><td>${kwhT(x.jahr.kwh)}</td><td>${ct(x.jahr.eur)}</td><td>${x.bloecke ? "🎉 " + fmt(x.bloecke) : "–"}</td></tr>`)
            .join("")}</tbody></table></div><p class="dim small">Rangliste nach bester Difficulty. Kosten = Strom aus dem Netz zum aktuellen Preis (im Modus Sonne zählt alles als PV). Gezählt wird ab Version 2.11.</p>`
        : `<p class="dim">Noch keine Daten.</p>`;
      const ps = A.profil_stats || [];
      const PN = { eco: "🌱 Eco", standard: "⚖️ Standard", turbo: "🚀 Turbo", getunt: "🎯 Getunt" };
      const best = ps.filter((x) => x.jth).sort((x, y) => x.jth - y.jth)[0];
      sb.innerHTML += `<h4>Profil-Vergleich</h4>${ps.length
        ? `<div class="table-wrap"><table><thead><tr><th>Profil</th><th></th><th>Laufzeit</th><th>Ø Leistung</th><th>Ø Hashrate</th><th>J/TH</th><th>Strom</th><th>Shares je kWh</th></tr></thead><tbody>${ps
            .map((x) => `<tr><td>${PN[x.profil] || x.profil}</td><td>${best && best.profil === x.profil ? "🏅 effizientestes" : ""}</td><td>${fmt(x.h, x.h < 10 ? 1 : 0)} h</td><td>${fmt(x.w, 1)} W</td><td>${fmt(x.gh)} GH/s</td><td>${x.jth ? fmt(x.jth, 1) : "–"}</td><td>${fmt(x.kwh, x.kwh < 10 ? 2 : 1)} kWh</td><td>${x.shares_kwh != null ? fmt(x.shares_kwh) : "–"}</td></tr>`)
            .join("")}</tbody></table></div><p class="dim small">Summe aller kleinen Miner mit IP. Je mehr Hashes pro kWh, desto mehr Lose für dasselbe Geld. <button class="ghost small" data-km-pstat-reset="1">Zurücksetzen</button></p>`
        : `<p class="dim small">Noch keine Daten – wird ab jetzt je Profil gezählt.</p>`}`;
    }
  };
}
