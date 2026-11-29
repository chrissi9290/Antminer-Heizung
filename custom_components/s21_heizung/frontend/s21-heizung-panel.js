/*
 * S21 Heizung – Vollbild-Seite für Home Assistant
 * Ohne externe Abhängigkeiten. Liest alle Werte live aus dem hass-Objekt.
 */
const PANEL_VERSION = "0.1.0";

const NUMBER_ROLES = [
  ["min_watt", "Mindestleistung"],
  ["max_watt", "Maximalleistung"],
  ["puffer_aus", "Aus bei Puffer unten"],
  ["puffer_ein", "Wieder ein bei Puffer unten"],
  ["vorrang_unter", "Wärmevorrang unter (Puffer oben)"],
  ["vorrang_watt", "Leistung bei Wärmevorrang"],
  ["wasser_max", "Notaus Wassertemperatur"],
];

const DIAG_GROUPS = {
  Anlage: ["puffer_oben", "puffer_unten", "wasser1", "wasser2", "leistung", "pv", "kuehlpumpe", "zirkpumpe", "ventil"],
  Miner: ["miner_switch", "power_limit", "hashrate", "expected_hashrate", "efficiency", "avg_temp", "fluid_temp",
    "board1_temp", "board2_temp", "board3_temp", "board1_hash", "board2_hash", "board3_hash", "chips", "pool",
    "accepted", "rejected", "uptime"],
  Steuerung: ["regler", "modus", "status", "heizbedarf", "min_watt", "max_watt", "puffer_aus", "puffer_ein",
    "vorrang_unter", "vorrang_watt", "wasser_max", "standardwerte"],
};

const MODES = ["Nur PV-Überschuss", "PV + Wärmevorrang", "Nur Wärme"];
const MODE_ICONS = { "Nur PV-Überschuss": "☀️", "PV + Wärmevorrang": "⚖️", "Nur Wärme": "🔥" };

const HIST_HOURS = 24;
const HIST_REFRESH_MS = 5 * 60 * 1000;

/* ---------- Hilfsfunktionen ---------- */
const fmt = (v, d = 0) =>
  Number.isFinite(v) ? v.toLocaleString("de-DE", { minimumFractionDigits: d, maximumFractionDigits: d }) : "–";

function tempColor(t) {
  if (!Number.isFinite(t)) return "#8a8f98";
  // Blau (25 °C) -> Bernstein (45 °C) -> Rot (65 °C), ohne Grün
  const stops = [[25, [74, 144, 226]], [45, [245, 166, 35]], [65, [229, 83, 75]]];
  if (t <= stops[0][0]) return `rgb(${stops[0][1]})`;
  for (let i = 1; i < stops.length; i++) {
    const [t1, c1] = stops[i];
    const [t0, c0] = stops[i - 1];
    if (t <= t1) {
      const f = (t - t0) / (t1 - t0);
      return `rgb(${c0.map((c, k) => Math.round(c + (c1[k] - c) * f)).join(",")})`;
    }
  }
  return `rgb(${stops[stops.length - 1][1]})`;
}

function escapeHtml(s) {
  return String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

/* ---------- Panel ---------- */
class S21HeizungPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._built = false;
    this._cfg = {};
    this._dragging = {};
    this._hist = null;
    this._histAt = 0;
    this._histLoading = false;
  }

  set panel(p) {
    this._panel = p;
    this._cfg = (p && p.config && p.config.entities) || {};
  }

  set narrow(n) {
    this._narrow = n;
    if (this._menu) this._menu.narrow = n;
  }

  set hass(h) {
    this._hass = h;
    if (!this._built) this._build();
    if (this._menu) this._menu.hass = h;
    this._update();
    this._maybeLoadHistory();
  }

  connectedCallback() {
    this._tick = setInterval(() => this._hass && this._update(), 30000);
  }

  disconnectedCallback() {
    clearInterval(this._tick);
  }

  /* ----- Zugriff auf Entitäten ----- */
  id(role) {
    return this._cfg[role];
  }
  st(role) {
    const id = this.id(role);
    return id && this._hass ? this._hass.states[id] : undefined;
  }
  num(role) {
    const s = this.st(role);
    if (!s) return NaN;
    const v = parseFloat(s.state);
    return Number.isFinite(v) ? v : NaN;
  }
  on(role) {
    const s = this.st(role);
    return !!s && s.state === "on";
  }
  avail(role) {
    const s = this.st(role);
    return !!s && s.state !== "unavailable" && s.state !== "unknown";
  }
  unit(role, fallback = "") {
    const s = this.st(role);
    return (s && s.attributes.unit_of_measurement) || fallback;
  }
  call(domain, service, data) {
    return this._hass.callService(domain, service, data);
  }

  /* ----- Aufbau ----- */
  _build() {
    this._built = true;
    const root = this.shadowRoot;
    root.innerHTML = `<style>${STYLE}</style>${TEMPLATE}`;
    this._menu = root.querySelector("ha-menu-button");
    if (this._menu) {
      this._menu.hass = this._hass;
      this._menu.narrow = this._narrow;
    }
    this.$ = (k) => root.querySelector(`[data-k="${k}"]`);

    // Bedienung
    this.$("regler").addEventListener("click", () => {
      if (this.id("regler")) this.call("input_boolean", "toggle", { entity_id: this.id("regler") });
    });
    this.$("miner-btn").addEventListener("click", () => {
      if (!this.id("miner_switch")) return;
      const on = this.on("miner_switch");
      if (on && !confirm("Miner wirklich manuell stoppen?")) return;
      this.call("switch", on ? "turn_off" : "turn_on", { entity_id: this.id("miner_switch") });
    });
    const modes = this.$("modes");
    modes.innerHTML = MODES.map(
      (m) => `<button class="seg" data-mode="${escapeHtml(m)}"><span>${MODE_ICONS[m]}</span>${escapeHtml(m)}</button>`
    ).join("");
    modes.querySelectorAll("button").forEach((b) =>
      b.addEventListener("click", () => {
        if (this.id("modus"))
          this.call("input_select", "select_option", { entity_id: this.id("modus"), option: b.dataset.mode });
      })
    );

    // Einstellungen
    const settings = this.$("settings");
    settings.innerHTML = NUMBER_ROLES.map(
      ([role, label]) => `
      <div class="setting" data-role="${role}">
        <div class="setting-head"><span>${label}</span><b data-v="${role}">–</b></div>
        <input type="range" data-r="${role}">
      </div>`
    ).join("");
    settings.querySelectorAll("input[type=range]").forEach((inp) => {
      const role = inp.dataset.r;
      inp.addEventListener("input", () => {
        this._dragging[role] = true;
        settings.querySelector(`[data-v="${role}"]`).textContent = `${inp.value} ${this.unit(role)}`;
      });
      inp.addEventListener("change", () => {
        this._dragging[role] = false;
        this.call("input_number", "set_value", { entity_id: this.id(role), value: parseFloat(inp.value) });
      });
    });
    this.$("defaults").addEventListener("click", () => {
      if (!this.id("standardwerte")) return;
      if (confirm("Alle Einstellungen auf Standardwerte zurücksetzen?"))
        this.call("script", "turn_on", { entity_id: this.id("standardwerte") });
    });

    // Diagramme: Hover
    ["chart-power", "chart-temp"].forEach((k) => {
      const wrap = this.$(k);
      wrap.addEventListener("pointermove", (ev) => this._hover(wrap, ev));
      wrap.addEventListener("pointerleave", () => this._hover(wrap, null));
    });
  }

  /* ----- Aktualisierung ----- */
  _set(k, text) {
    const el = this.$(k);
    if (el && el.textContent !== text) el.textContent = text;
  }

  _update() {
    if (!this._built || !this._hass) return;

    const oben = this.num("puffer_oben");
    const unten = this.num("puffer_unten");
    const w1 = this.num("wasser1");
    const w2 = this.num("wasser2");
    const heiss = Math.max(w1, w2);
    const kalt = Math.min(w1, w2);
    const leistung = this.num("leistung");
    const pv = this.num("pv");
    const ziel = this.num("power_limit");
    const maxW = Number.isFinite(this.num("max_watt")) ? this.num("max_watt") : 3500;
    const aus = Number.isFinite(this.num("puffer_aus")) ? this.num("puffer_aus") : 58;
    const minerOn = this.on("miner_switch") || leistung > 200;
    const pumpOn = this.on("kuehlpumpe");
    const zirkOn = this.on("zirkpumpe");
    const reglerOn = this.on("regler");
    const status = this.st("status") ? this.st("status").state : "";
    const modus = this.st("modus") ? this.st("modus").state : "";
    const bedarf = this.on("heizbedarf");

    // Füllgrad: 0 % bei 20 °C im Mittel, 100 % bei der Abschaltgrenze
    let fill = NaN;
    if (Number.isFinite(oben) && Number.isFinite(unten))
      fill = Math.max(0, Math.min(100, (((oben + unten) / 2 - 20) / (aus - 20)) * 100));

    /* Kopf */
    const pill = this.$("pill");
    let pillCls = "idle";
    let pillTxt = "Gestoppt";
    if (status.includes("NOTAUS")) [pillCls, pillTxt] = ["alarm", "Notaus"];
    else if (!reglerOn) [pillCls, pillTxt] = ["warn", "Regler aus"];
    else if (minerOn) [pillCls, pillTxt] = ["ok", "Heizt"];
    pill.className = `pill ${pillCls}`;
    this._set("pill-text", pillTxt);
    this._set("status", status && status !== "unknown" ? status : "Noch kein Status – Regler einschalten");

    /* Alarme */
    const alarms = [];
    if (status.includes("NOTAUS")) alarms.push(status);
    if (this.id("kuehlpumpe") && !this.avail("kuehlpumpe") && leistung > 200)
      alarms.push("Kühlerpumpe nicht erreichbar, obwohl der Miner Strom zieht – sofort prüfen!");
    if (Number.isFinite(heiss) && Number.isFinite(this.num("wasser_max")) && heiss >= this.num("wasser_max") - 3)
      alarms.push(`Wasser ${fmt(heiss, 1)} °C – nahe an der Notaus-Grenze (${fmt(this.num("wasser_max"))} °C)`);
    const alarmEl = this.$("alarms");
    const alarmHtml = alarms.map((a) => `<div class="alarm">⚠️ ${escapeHtml(a)}</div>`).join("");
    if (alarmEl.innerHTML !== alarmHtml) alarmEl.innerHTML = alarmHtml;

    /* Schema */
    const root = this.shadowRoot;
    root.querySelector("#g-top").setAttribute("stop-color", tempColor(oben));
    root.querySelector("#g-bot").setAttribute("stop-color", tempColor(unten));
    this._set("s-fill", Number.isFinite(fill) ? `${fmt(fill)} %` : "–");
    this._set("s-oben", `${fmt(oben, 1)} °C`);
    this._set("s-unten", `${fmt(unten, 1)} °C`);
    this._set("s-pv", Number.isFinite(pv) ? `${fmt(pv)} W` : "–");
    this._set("s-leistung", `${fmt(leistung)} W`);
    this._set("s-hash", this.avail("hashrate") ? `${fmt(this.num("hashrate"), 1)} ${this.unit("hashrate", "TH/s")}` : "–");
    this._set("s-heiss", `${fmt(heiss, 1)} °C`);
    this._set("s-kalt", `${fmt(kalt, 1)} °C`);
    this._set("s-spreiz", Number.isFinite(heiss - kalt) ? `Δ ${fmt(heiss - kalt, 1)} K` : "");
    root.querySelector("#pipe-hot").style.stroke = tempColor(heiss);
    root.querySelector("#pipe-cold").style.stroke = tempColor(kalt);
    const flowing = minerOn && pumpOn;
    root.querySelector("svg.schema").classList.toggle("flow", flowing);
    root.querySelector("#pump").classList.toggle("spin", pumpOn);
    root.querySelector("#pump").classList.toggle("dead", !!this.id("kuehlpumpe") && !this.avail("kuehlpumpe"));
    root.querySelector("#zirk").classList.toggle("spin", zirkOn);
    root.querySelector("#miner-box").classList.toggle("active", minerOn);
    root.querySelector("#sun").classList.toggle("bright", pv > 300);
    const v = this.st("ventil");
    let ventilTxt = "–";
    if (v) ventilTxt = v.state === "closed" ? "Puffer im System" : v.state === "open" ? "Puffer getrennt" : v.state;
    this._set("s-ventil", ventilTxt);
    this._set("s-pumpe", !this.id("kuehlpumpe") ? "" : !this.avail("kuehlpumpe") ? "offline" : pumpOn ? "an" : "aus");
    this._set("s-zirk", !this.id("zirkpumpe") ? "" : zirkOn ? "an" : "aus");

    /* Steuerung */
    const regBtn = this.$("regler");
    regBtn.classList.toggle("on", reglerOn);
    this._set("regler-txt", reglerOn ? "Automatik an" : "Automatik aus");
    const minerBtn = this.$("miner-btn");
    minerBtn.classList.toggle("on", this.on("miner_switch"));
    this._set("miner-txt", this.on("miner_switch") ? "Miner läuft" : "Miner gestoppt");
    this.$("modes").querySelectorAll("button").forEach((b) => b.classList.toggle("sel", b.dataset.mode === modus));
    this._set("bedarf", this.st("heizbedarf") ? (bedarf ? "🔥 Heizbedarf" : "✅ Puffer warm") : "–");

    // Leistungsring
    const frac = Number.isFinite(leistung) ? Math.min(1, Math.max(0, leistung / maxW)) : 0;
    const C = 2 * Math.PI * 70;
    const arc = root.querySelector("#ring-val");
    arc.setAttribute("stroke-dasharray", `${(C * 0.75 * frac).toFixed(1)} ${C}`);
    const zf = Number.isFinite(ziel) ? Math.min(1, Math.max(0, ziel / maxW)) : NaN;
    const marker = root.querySelector("#ring-target");
    if (Number.isFinite(zf)) {
      const ang = (135 + 270 * zf) * (Math.PI / 180);
      marker.setAttribute("cx", (90 + 70 * Math.cos(ang)).toFixed(1));
      marker.setAttribute("cy", (90 + 70 * Math.sin(ang)).toFixed(1));
      marker.style.display = "";
    } else marker.style.display = "none";
    this._set("ring-w", fmt(leistung));
    this._set("ring-ziel", Number.isFinite(ziel) ? `Ziel ${fmt(ziel)} W` : "Ziel –");

    /* Kennzahlen */
    this._set("k-leistung", `${fmt(leistung)} W`);
    this._set("k-waerme", `${fmt(leistung / 1000, 2)} kW`);
    this._set("k-pv", Number.isFinite(pv) ? `${fmt(pv)} W` : "–");
    this._set("k-hash", this.avail("hashrate") ? `${fmt(this.num("hashrate"), 1)} ${this.unit("hashrate", "TH/s")}` : "–");
    this._set("k-eff", this.avail("efficiency") ? `${fmt(this.num("efficiency"), 1)} ${this.unit("efficiency", "J/TH")}` : "–");
    this._set("k-spreiz", Number.isFinite(heiss - kalt) ? `${fmt(heiss - kalt, 1)} K` : "–");

    /* Hashboards */
    const boards = [1, 2, 3].map((n) => ({
      n,
      t: this.num(`board${n}_temp`),
      h: this.num(`board${n}_hash`),
      hu: this.unit(`board${n}_hash`, "TH/s"),
    }));
    const bHtml = boards
      .map(
        (b) => `
      <div class="board">
        <div class="board-head"><span>Board ${b.n}</span><b>${fmt(b.h, 1)} ${escapeHtml(b.hu)}</b></div>
        <div class="bar"><div style="width:${Number.isFinite(b.t) ? Math.min(100, (b.t / 90) * 100) : 0}%;background:${tempColor(b.t)}"></div></div>
        <div class="board-foot">${fmt(b.t, 0)} °C</div>
      </div>`
      )
      .join("");
    const boardsEl = this.$("boards");
    if (boardsEl.innerHTML !== bHtml) boardsEl.innerHTML = bHtml;
    this._set("m-avg", this.avail("avg_temp") ? `${fmt(this.num("avg_temp"), 1)} °C` : "–");
    this._set("m-fluid", this.avail("fluid_temp") ? `${fmt(this.num("fluid_temp"), 1)} °C` : "–");
    this._set("m-chips", this.avail("chips") ? fmt(this.num("chips")) : "–");
    this._set("m-soll", this.avail("expected_hashrate") ? `${fmt(this.num("expected_hashrate"), 1)} ${this.unit("expected_hashrate", "TH/s")}` : "–");
    this._set("m-pool", this.st("pool") ? this.st("pool").state : "–");
    const acc = this.num("accepted");
    const rej = this.num("rejected");
    this._set("m-shares", `${fmt(acc)} / ${fmt(rej)}`);
    this._set("m-reject", Number.isFinite(acc + rej) && acc + rej > 0 ? `${fmt((rej / (acc + rej)) * 100, 2)} % abgelehnt` : "");
    this._set("m-uptime", this._uptime());

    /* Einstellungen */
    NUMBER_ROLES.forEach(([role]) => {
      const s = this.st(role);
      const box = this.shadowRoot.querySelector(`.setting[data-role="${role}"]`);
      box.classList.toggle("missing", !s);
      if (!s || this._dragging[role]) return;
      const inp = box.querySelector("input");
      const a = s.attributes;
      if (inp.min != a.min) inp.min = a.min;
      if (inp.max != a.max) inp.max = a.max;
      if (inp.step != a.step) inp.step = a.step;
      if (inp.value != s.state) inp.value = s.state;
      box.querySelector(`[data-v="${role}"]`).textContent = `${fmt(parseFloat(s.state))} ${a.unit_of_measurement || ""}`;
    });

    /* Diagnose */
    let missing = 0;
    const dHtml = Object.entries(DIAG_GROUPS)
      .map(([group, roles]) => {
        const rows = roles
          .map((r) => {
            const id = this.id(r);
            const s = id ? this._hass.states[id] : undefined;
            let cls = "ok";
            let txt = s ? s.state : "";
            if (!id) [cls, txt] = ["none", "nicht zugeordnet"];
            else if (!s) [cls, txt] = ["bad", "nicht gefunden"];
            else if (s.state === "unavailable" || s.state === "unknown") cls = "warn";
            if (cls === "bad" || cls === "warn") missing++;
            return `<tr class="${cls}"><td>${escapeHtml(r)}</td><td><code>${escapeHtml(id || "–")}</code></td><td>${escapeHtml(txt)}</td></tr>`;
          })
          .join("");
        return `<h4>${group}</h4><table>${rows}</table>`;
      })
      .join("");
    const diagEl = this.$("diag");
    if (diagEl.innerHTML !== dHtml) diagEl.innerHTML = dHtml;
    this._set("diag-count", missing ? `${missing} Entitäten fehlen oder sind nicht verfügbar` : "Alle Entitäten gefunden");
    this.$("diag-sum").classList.toggle("bad", missing > 0);

    if (this._hist) this._drawCharts();
  }

  _uptime() {
    const s = this.st("uptime");
    if (!s) return "–";
    const v = parseFloat(s.state);
    if (!Number.isFinite(v)) return s.state;
    const unit = s.attributes.unit_of_measurement || "s";
    const sec = unit === "s" ? v : unit === "min" ? v * 60 : unit === "h" ? v * 3600 : unit === "d" ? v * 86400 : v;
    const d = Math.floor(sec / 86400);
    const h = Math.floor((sec % 86400) / 3600);
    const m = Math.floor((sec % 3600) / 60);
    return d ? `${d} d ${h} h` : `${h} h ${m} min`;
  }

  /* ----- Verlauf ----- */
  async _maybeLoadHistory() {
    if (this._histLoading || Date.now() - this._histAt < HIST_REFRESH_MS) return;
    const roles = ["leistung", "pv", "power_limit", "puffer_oben", "puffer_unten", "wasser1", "wasser2"];
    const ids = roles.map((r) => this.id(r)).filter((id) => id && this._hass.states[id]);
    if (!ids.length) return;
    this._histLoading = true;
    try {
      const start = new Date(Date.now() - HIST_HOURS * 3600 * 1000);
      const res = await this._hass.callWS({
        type: "history/history_during_period",
        start_time: start.toISOString(),
        entity_ids: ids,
        minimal_response: true,
        no_attributes: true,
        significant_changes_only: false,
      });
      const hist = {};
      for (const [id, arr] of Object.entries(res || {})) {
        hist[id] = arr
          .map((p) => [((p.lu ?? p.lc) || 0) * 1000, parseFloat(p.s)])
          .filter(([t, v]) => t > 0 && Number.isFinite(v));
      }
      this._hist = hist;
      this._histStart = start.getTime();
      this._histAt = Date.now();
      this._drawCharts();
    } catch (e) {
      console.warn("S21 Heizung: Verlauf konnte nicht geladen werden", e);
      this._histAt = Date.now() - HIST_REFRESH_MS + 60000; // in 1 min erneut
    } finally {
      this._histLoading = false;
    }
  }

  _series(defs) {
    const now = Date.now();
    return defs
      .filter(([role]) => this.id(role) && this._hist[this.id(role)])
      .map(([role, name, color, dash]) => {
        const pts = this._hist[this.id(role)].slice();
        const cur = this.num(role);
        if (Number.isFinite(cur)) pts.push([now, cur]);
        return { name, color, dash, pts };
      });
  }

  _drawCharts() {
    if (!this._hist) return;
    this._chart(
      "chart-power",
      this._series([
        ["leistung", "Miner", "var(--s21-orange)"],
        ["power_limit", "Ziel", "var(--s21-orange)", "4 4"],
        ["pv", "PV-Überschuss", "var(--s21-yellow)"],
      ]),
      "W",
      0
    );
    this._chart(
      "chart-temp",
      this._series([
        ["puffer_oben", "Puffer oben", "#e5534b"],
        ["puffer_unten", "Puffer unten", "#4a90e2"],
        ["wasser1", "Wasser 1", "#c678dd"],
        ["wasser2", "Wasser 2", "#2fb7a5"],
      ]),
      "°C",
      1
    );
  }

  _chart(key, series, unit, dec) {
    const wrap = this.$(key);
    const W = 600;
    const H = 220;
    const P = { l: 44, r: 10, t: 10, b: 24 };
    const t0 = this._histStart;
    const t1 = Date.now();
    let lo = Infinity;
    let hi = -Infinity;
    series.forEach((s) => s.pts.forEach(([, v]) => ((lo = Math.min(lo, v)), (hi = Math.max(hi, v)))));
    if (!Number.isFinite(lo)) {
      wrap.querySelector(".chart-svg").innerHTML = `<text x="${W / 2}" y="${H / 2}" text-anchor="middle" class="axis">Keine Daten</text>`;
      wrap._meta = null;
      return;
    }
    if (unit === "W") lo = Math.min(0, lo);
    const pad = (hi - lo) * 0.08 || 1;
    lo -= unit === "W" ? 0 : pad;
    hi += pad;
    const x = (t) => P.l + ((t - t0) / (t1 - t0)) * (W - P.l - P.r);
    const y = (v) => H - P.b - ((v - lo) / (hi - lo)) * (H - P.t - P.b);

    let g = "";
    for (let i = 0; i <= 4; i++) {
      const v = lo + ((hi - lo) * i) / 4;
      g += `<line x1="${P.l}" x2="${W - P.r}" y1="${y(v)}" y2="${y(v)}" class="gl"/>`;
      g += `<text x="${P.l - 6}" y="${y(v) + 4}" text-anchor="end" class="axis">${fmt(v, unit === "W" ? 0 : 0)}</text>`;
    }
    for (let h = 0; h <= HIST_HOURS; h += 6) {
      const t = t1 - (HIST_HOURS - h) * 3600 * 1000;
      const d = new Date(t);
      g += `<text x="${x(t)}" y="${H - 6}" text-anchor="middle" class="axis">${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}</text>`;
    }
    const paths = series
      .map((s) => {
        // Stufenlinie: Wert gilt bis zur nächsten Änderung
        let d = "";
        s.pts.forEach(([t, v], i) => {
          const tx = x(Math.max(t, t0));
          if (i === 0) d += `M${tx.toFixed(1)},${y(v).toFixed(1)}`;
          else d += `H${tx.toFixed(1)}V${y(v).toFixed(1)}`;
        });
        return `<path d="${d}" fill="none" stroke="${s.color}" stroke-width="2" ${s.dash ? `stroke-dasharray="${s.dash}"` : ""} stroke-linejoin="round"/>`;
      })
      .join("");
    wrap.querySelector(".chart-svg").innerHTML = g + paths + `<line class="cursor" y1="${P.t}" y2="${H - P.b}" x1="-10" x2="-10"/>`;
    wrap.querySelector(".legend").innerHTML = series
      .map((s) => `<span><i style="background:${s.color}"></i>${escapeHtml(s.name)}</span>`)
      .join("");
    wrap._meta = { series, x, t0, t1, P, W, unit, dec };
  }

  _hover(wrap, ev) {
    const tip = wrap.querySelector(".tip");
    const cursor = wrap.querySelector(".cursor");
    const m = wrap._meta;
    if (!ev || !m || !cursor) {
      tip.style.display = "none";
      if (cursor) cursor.setAttribute("x1", -10), cursor.setAttribute("x2", -10);
      return;
    }
    const svg = wrap.querySelector(".chart-svg");
    const r = svg.getBoundingClientRect();
    const sx = ((ev.clientX - r.left) / r.width) * m.W;
    if (sx < m.P.l || sx > m.W - m.P.r) return this._hover(wrap, null);
    const t = m.t0 + ((sx - m.P.l) / (m.W - m.P.l - m.P.r)) * (m.t1 - m.t0);
    cursor.setAttribute("x1", sx);
    cursor.setAttribute("x2", sx);
    const d = new Date(t);
    const rows = m.series
      .map((s) => {
        let val = NaN;
        for (const [pt, pv] of s.pts) {
          if (pt <= t) val = pv;
          else break;
        }
        return `<div><i style="background:${s.color}"></i>${escapeHtml(s.name)} <b>${fmt(val, m.dec)} ${m.unit}</b></div>`;
      })
      .join("");
    tip.innerHTML = `<div class="tip-time">${d.toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" })}</div>${rows}`;
    tip.style.display = "block";
    const px = ev.clientX - wrap.getBoundingClientRect().left;
    tip.style.left = `${Math.min(px + 12, wrap.clientWidth - 190)}px`;
  }
}

/* ---------- Vorlage ---------- */
const TEMPLATE = `
<div class="topbar">
  <ha-menu-button></ha-menu-button>
  <div class="title">
    <div class="h1">S21 Heizung</div>
    <div class="sub" data-k="status">–</div>
  </div>
  <div class="pill idle" data-k="pill"><span class="dot"></span><span data-k="pill-text">–</span></div>
</div>

<div class="page">
  <div data-k="alarms"></div>

  <div class="grid top">
    <section class="card schema-card">
      <svg class="schema" viewBox="0 0 760 330" preserveAspectRatio="xMidYMid meet">
        <defs>
          <linearGradient id="tank" x1="0" y1="0" x2="0" y2="1">
            <stop id="g-top" offset="0%" stop-color="#e5534b"/>
            <stop id="g-bot" offset="100%" stop-color="#4a90e2"/>
          </linearGradient>
          <filter id="glow"><feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
        </defs>

        <!-- PV -->
        <g id="sun" transform="translate(140,52)">
          <circle r="20" class="sun-core"/>
          ${Array.from({ length: 8 }, (_, i) => `<line class="ray" x1="0" y1="-28" x2="0" y2="-36" transform="rotate(${i * 45})"/>`).join("")}
          <text x="34" y="6" class="lbl-big" data-k="s-pv">–</text>
          <text x="34" y="-14" class="lbl">PV-Überschuss</text>
        </g>
        <path d="M140,92 V140" class="wire"/>

        <!-- Miner -->
        <g id="miner-box">
          <rect x="40" y="140" width="200" height="150" rx="18" class="box"/>
          <text x="60" y="170" class="lbl">ANTMINER S21 · Braiins</text>
          <text x="60" y="212" class="lbl-huge" data-k="s-leistung">–</text>
          <text x="60" y="240" class="lbl" data-k="s-hash">–</text>
          <g class="fan" transform="translate(205,258)"><circle r="16" class="fan-ring"/><path d="M0,-12 L4,0 L0,12 L-4,0Z M-12,0 L0,4 L12,0 L0,-4Z" class="fan-blade"/></g>
        </g>

        <!-- Leitungen -->
        <path id="pipe-hot" d="M240,175 H470" class="pipe"/>
        <path d="M240,175 H470" class="flowline"/>
        <path id="pipe-cold" d="M470,270 H240" class="pipe"/>
        <path d="M470,270 H240" class="flowline"/>
        <text x="300" y="163" class="lbl" data-k="s-heiss">–</text>
        <text x="300" y="255" class="lbl" data-k="s-kalt">–</text>
        <text x="410" y="163" class="lbl dim" data-k="s-spreiz"></text>

        <!-- Kühlerpumpe -->
        <g id="pump" transform="translate(395,270)">
          <circle r="17" class="pump-body"/>
          <g class="impeller"><path d="M0,-11 L3,0 L0,11 L-3,0Z M-11,0 L0,3 L11,0 L0,-3Z"/></g>
        </g>
        <text x="395" y="310" text-anchor="middle" class="lbl dim">Kühlerpumpe <tspan data-k="s-pumpe"></tspan></text>

        <!-- Puffer -->
        <rect x="470" y="30" width="140" height="280" rx="28" fill="url(#tank)" class="tank"/>
        <rect x="470" y="30" width="140" height="280" rx="28" class="tank-glass"/>
        <text x="540" y="168" text-anchor="middle" class="lbl-huge on-tank" data-k="s-fill">–</text>
        <text x="540" y="192" text-anchor="middle" class="lbl on-tank">Füllung</text>
        <text x="540" y="60" text-anchor="middle" class="lbl on-tank" data-k="s-oben">–</text>
        <text x="540" y="292" text-anchor="middle" class="lbl on-tank" data-k="s-unten">–</text>
        <text x="540" y="22" text-anchor="middle" class="lbl dim">Puffer 2 × 500 l</text>

        <!-- Heizkreis -->
        <path d="M610,90 H700 V250 H610" class="pipe heat"/>
        <g id="zirk" transform="translate(700,170)">
          <circle r="14" class="pump-body"/>
          <g class="impeller"><path d="M0,-9 L2.5,0 L0,9 L-2.5,0Z M-9,0 L0,2.5 L9,0 L0,-2.5Z"/></g>
        </g>
        <text x="652" y="80" class="lbl dim">Heizkreis</text>
        <text x="620" y="276" class="lbl dim" data-k="s-ventil">–</text>
        <text x="620" y="296" class="lbl dim">Zirkulation <tspan data-k="s-zirk"></tspan></text>
      </svg>
    </section>

    <section class="card control">
      <div class="ring-wrap">
        <svg viewBox="0 0 180 180" class="ring">
          <circle cx="90" cy="90" r="70" class="ring-bg" stroke-dasharray="${(2 * Math.PI * 70 * 0.75).toFixed(1)} 999" transform="rotate(135 90 90)"/>
          <circle id="ring-val" cx="90" cy="90" r="70" class="ring-fg" stroke-dasharray="0 999" transform="rotate(135 90 90)"/>
          <circle id="ring-target" r="6" class="ring-target"/>
          <text x="90" y="92" text-anchor="middle" class="ring-num" data-k="ring-w">–</text>
          <text x="90" y="114" text-anchor="middle" class="ring-unit">Watt</text>
          <text x="90" y="150" text-anchor="middle" class="ring-unit" data-k="ring-ziel">–</text>
        </svg>
      </div>
      <div class="bedarf" data-k="bedarf">–</div>
      <div class="toggles">
        <button class="toggle" data-k="regler"><span class="knob"></span><span data-k="regler-txt">–</span></button>
        <button class="toggle" data-k="miner-btn"><span class="knob"></span><span data-k="miner-txt">–</span></button>
      </div>
      <div class="seg-group" data-k="modes"></div>
    </section>
  </div>

  <div class="kpis">
    <div class="kpi"><span>Leistung</span><b data-k="k-leistung">–</b></div>
    <div class="kpi"><span>Wärme ≈</span><b data-k="k-waerme">–</b></div>
    <div class="kpi"><span>PV-Überschuss</span><b data-k="k-pv">–</b></div>
    <div class="kpi"><span>Hashrate</span><b data-k="k-hash">–</b></div>
    <div class="kpi"><span>Effizienz</span><b data-k="k-eff">–</b></div>
    <div class="kpi"><span>Spreizung</span><b data-k="k-spreiz">–</b></div>
  </div>

  <div class="grid two">
    <section class="card">
      <h3>Leistung · 24 h</h3>
      <div class="chart" data-k="chart-power"><svg class="chart-svg" viewBox="0 0 600 220"></svg><div class="legend"></div><div class="tip"></div></div>
    </section>
    <section class="card">
      <h3>Temperaturen · 24 h</h3>
      <div class="chart" data-k="chart-temp"><svg class="chart-svg" viewBox="0 0 600 220"></svg><div class="legend"></div><div class="tip"></div></div>
    </section>
  </div>

  <div class="grid two">
    <section class="card">
      <h3>Hashboards</h3>
      <div class="boards" data-k="boards"></div>
      <div class="facts">
        <div><span>Ø Temperatur</span><b data-k="m-avg">–</b></div>
        <div><span>Kühlmittel</span><b data-k="m-fluid">–</b></div>
        <div><span>Aktive Chips</span><b data-k="m-chips">–</b></div>
        <div><span>Soll-Hashrate</span><b data-k="m-soll">–</b></div>
      </div>
    </section>
    <section class="card">
      <h3>Pool</h3>
      <div class="facts">
        <div class="wide"><span>Pool</span><b data-k="m-pool">–</b></div>
        <div><span>Shares ok / abgelehnt</span><b data-k="m-shares">–</b></div>
        <div><span>Quote</span><b data-k="m-reject">–</b></div>
        <div><span>Laufzeit</span><b data-k="m-uptime">–</b></div>
      </div>
    </section>
  </div>

  <section class="card">
    <h3>Einstellungen</h3>
    <div class="settings" data-k="settings"></div>
    <button class="ghost" data-k="defaults">Standardwerte setzen</button>
  </section>

  <section class="card">
    <details>
      <summary data-k="diag-sum"><span data-k="diag-count">–</span><span class="dim"> · Diagnose der zugeordneten Entitäten</span></summary>
      <p class="dim">Ändern unter Einstellungen → Geräte &amp; Dienste → S21 Heizung → Konfigurieren.</p>
      <div data-k="diag"></div>
    </details>
  </section>

  <div class="foot">S21 Heizung v${PANEL_VERSION}</div>
</div>
`;

/* ---------- Stil ---------- */
const STYLE = `
:host {
  --s21-orange: #f08a24;
  --s21-yellow: #f5c518;
  --s21-ok: #2fb76b;
  --s21-warn: #f0a020;
  --s21-alarm: #e5534b;
  --s21-radius: 20px;
  display: block;
  min-height: 100vh;
  background: var(--primary-background-color);
  color: var(--primary-text-color);
  font-family: var(--paper-font-body1_-_font-family, Roboto, system-ui, sans-serif);
}
* { box-sizing: border-box; }
.topbar {
  position: sticky; top: 0; z-index: 3;
  display: flex; align-items: center; gap: 12px;
  padding: 10px 20px;
  background: linear-gradient(120deg, rgba(240,138,36,.95), rgba(229,83,75,.92));
  color: #fff;
  box-shadow: 0 4px 20px rgba(0,0,0,.15);
}
.title { flex: 1; min-width: 0; }
.h1 { font-size: 22px; font-weight: 700; letter-spacing: .2px; }
.sub { font-size: 13px; opacity: .92; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.pill { display: flex; align-items: center; gap: 8px; padding: 6px 14px; border-radius: 999px; background: rgba(255,255,255,.18); font-weight: 600; font-size: 14px; backdrop-filter: blur(6px); }
.pill .dot { width: 10px; height: 10px; border-radius: 50%; background: #ccc; }
.pill.ok .dot { background: #7dffb0; box-shadow: 0 0 10px #7dffb0; animation: pulse 2s infinite; }
.pill.warn .dot { background: #ffe08a; }
.pill.alarm { background: #fff; color: var(--s21-alarm); }
.pill.alarm .dot { background: var(--s21-alarm); animation: pulse .8s infinite; }
@keyframes pulse { 50% { opacity: .35; } }

.page { max-width: 1400px; margin: 0 auto; padding: 20px; display: flex; flex-direction: column; gap: 18px; }
.grid { display: grid; gap: 18px; }
.grid.top { grid-template-columns: minmax(0, 2.2fr) minmax(280px, 1fr); }
.grid.two { grid-template-columns: repeat(2, minmax(0, 1fr)); }
@media (max-width: 980px) { .grid.top, .grid.two { grid-template-columns: 1fr; } }

.card {
  background: var(--card-background-color, #fff);
  border-radius: var(--s21-radius);
  padding: 18px 20px;
  box-shadow: 0 1px 2px rgba(0,0,0,.06), 0 8px 24px rgba(0,0,0,.06);
  border: 1px solid var(--divider-color, rgba(0,0,0,.06));
}
h3 { margin: 0 0 12px; font-size: 15px; font-weight: 600; color: var(--secondary-text-color); text-transform: uppercase; letter-spacing: .6px; }
.dim { color: var(--secondary-text-color); fill: var(--secondary-text-color); }

.alarm { background: var(--s21-alarm); color: #fff; padding: 14px 18px; border-radius: 14px; font-weight: 600; margin-bottom: 10px; animation: pulse 2s infinite; }

/* Schema */
.schema-card { padding: 10px; }
svg.schema { width: 100%; height: auto; display: block; }
.lbl { font-size: 14px; fill: var(--primary-text-color); }
.lbl-big { font-size: 22px; font-weight: 700; fill: var(--primary-text-color); }
.lbl-huge { font-size: 34px; font-weight: 800; fill: var(--primary-text-color); }
.on-tank { fill: #fff; paint-order: stroke; stroke: rgba(0,0,0,.25); stroke-width: 3px; }
.box { fill: var(--secondary-background-color, #f3f3f3); stroke: var(--divider-color, #ddd); stroke-width: 2; transition: all .4s; }
#miner-box.active .box { stroke: var(--s21-orange); filter: url(#glow); }
.fan-ring { fill: none; stroke: var(--secondary-text-color); stroke-width: 2; opacity: .5; }
.fan-blade { fill: var(--secondary-text-color); opacity: .6; transform-origin: 0 0; }
#miner-box.active .fan-blade { animation: spin 1s linear infinite; }
.pipe { fill: none; stroke-width: 12; stroke-linecap: round; stroke: #8a8f98; transition: stroke 1s; }
.pipe.heat { stroke: var(--divider-color, #ccc); stroke-width: 8; }
.flowline { fill: none; stroke: rgba(255,255,255,.75); stroke-width: 3; stroke-dasharray: 2 18; stroke-linecap: round; opacity: 0; }
svg.flow .flowline { opacity: 1; animation: flow 1s linear infinite; }
@keyframes flow { to { stroke-dashoffset: -20; } }
.pump-body { fill: var(--card-background-color, #fff); stroke: var(--secondary-text-color); stroke-width: 2.5; }
.impeller path { fill: var(--secondary-text-color); }
#pump.spin .impeller, #zirk.spin .impeller { animation: spin .9s linear infinite; }
#pump.spin .pump-body, #zirk.spin .pump-body { stroke: #4a90e2; }
#pump.dead .pump-body { stroke: var(--s21-alarm); stroke-dasharray: 4 3; }
@keyframes spin { to { transform: rotate(360deg); } }
.tank { transition: all 1s; }
.tank-glass { fill: url(#tank); fill-opacity: 0; stroke: rgba(0,0,0,.15); stroke-width: 2; }
.sun-core { fill: #c9c9c9; transition: fill .6s; }
.ray { stroke: #c9c9c9; stroke-width: 3; stroke-linecap: round; }
#sun.bright .sun-core { fill: var(--s21-yellow); filter: url(#glow); }
#sun.bright .ray { stroke: var(--s21-yellow); }
.wire { stroke: var(--divider-color, #ccc); stroke-width: 2; stroke-dasharray: 4 4; fill: none; }

/* Steuerung */
.control { display: flex; flex-direction: column; align-items: stretch; gap: 14px; }
.ring-wrap { display: flex; justify-content: center; }
.ring { width: 220px; max-width: 100%; }
.ring-bg { fill: none; stroke: var(--divider-color, #e5e5e5); stroke-width: 14; stroke-linecap: round; }
.ring-fg { fill: none; stroke: var(--s21-orange); stroke-width: 14; stroke-linecap: round; transition: stroke-dasharray 1s; }
.ring-target { fill: var(--card-background-color, #fff); stroke: var(--primary-text-color); stroke-width: 3; }
.ring-num { font-size: 36px; font-weight: 800; fill: var(--primary-text-color); }
.ring-unit { font-size: 13px; fill: var(--secondary-text-color); }
.bedarf { text-align: center; font-weight: 600; }
.toggles { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
button { font: inherit; cursor: pointer; }
.toggle {
  display: flex; align-items: center; gap: 10px; padding: 12px 14px; border-radius: 14px;
  border: 1px solid var(--divider-color, #ddd); background: var(--secondary-background-color, #f5f5f5); color: var(--primary-text-color);
  transition: all .25s; text-align: left; font-weight: 600; font-size: 14px;
}
.toggle .knob { flex: none; width: 34px; height: 20px; border-radius: 10px; background: #bbb; position: relative; transition: background .25s; }
.toggle .knob::after { content: ""; position: absolute; top: 2px; left: 2px; width: 16px; height: 16px; border-radius: 50%; background: #fff; transition: left .25s; }
.toggle.on { border-color: var(--s21-ok); }
.toggle.on .knob { background: var(--s21-ok); }
.toggle.on .knob::after { left: 16px; }
.seg-group { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; background: var(--secondary-background-color, #f2f2f2); padding: 5px; border-radius: 14px; }
.seg { border: none; background: transparent; color: var(--secondary-text-color); padding: 10px 6px; border-radius: 10px; font-size: 12px; font-weight: 600; display: flex; flex-direction: column; align-items: center; gap: 4px; transition: all .25s; }
.seg span { font-size: 18px; }
.seg.sel { background: var(--card-background-color, #fff); color: var(--primary-text-color); box-shadow: 0 2px 8px rgba(0,0,0,.12); }

/* Kennzahlen */
.kpis { display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 12px; }
@media (max-width: 1100px) { .kpis { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
@media (max-width: 560px) { .kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
.kpi { background: var(--card-background-color, #fff); border-radius: 16px; padding: 14px 16px; border: 1px solid var(--divider-color, rgba(0,0,0,.06)); display: flex; flex-direction: column; gap: 4px; }
.kpi span { font-size: 12px; color: var(--secondary-text-color); text-transform: uppercase; letter-spacing: .5px; }
.kpi b { font-size: 22px; font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

/* Diagramme */
.chart { position: relative; }
.chart-svg { width: 100%; height: auto; display: block; touch-action: pan-y; }
line.gl { stroke: var(--divider-color, #e5e5e5); stroke-width: 1; }
.axis { font-size: 11px; fill: var(--secondary-text-color); }
.cursor { stroke: var(--secondary-text-color); stroke-width: 1; stroke-dasharray: 3 3; }
.legend { display: flex; flex-wrap: wrap; gap: 14px; font-size: 12px; color: var(--secondary-text-color); margin-top: 6px; }
.legend i, .tip i { display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: 5px; vertical-align: middle; }
.tip { display: none; position: absolute; top: 6px; width: 180px; pointer-events: none; background: var(--card-background-color, #fff); border: 1px solid var(--divider-color, #ddd); border-radius: 10px; padding: 8px 10px; font-size: 12px; box-shadow: 0 6px 20px rgba(0,0,0,.15); }
.tip-time { font-weight: 700; margin-bottom: 4px; }

/* Miner */
.boards { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 14px; }
.board { background: var(--secondary-background-color, #f5f5f5); border-radius: 14px; padding: 12px; }
.board-head { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 2px 6px; font-size: 13px; margin-bottom: 8px; }
.board-head b { white-space: nowrap; }
.bar { height: 8px; border-radius: 4px; background: var(--divider-color, #ddd); overflow: hidden; }
.bar div { height: 100%; border-radius: 4px; transition: width 1s; }
.board-foot { font-size: 20px; font-weight: 700; margin-top: 6px; }
.facts { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px 18px; }
.facts div { display: flex; flex-direction: column; gap: 2px; min-width: 0; }
.facts .wide { grid-column: 1 / -1; }
.facts span { font-size: 12px; color: var(--secondary-text-color); }
.facts b { font-size: 16px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }

/* Einstellungen */
.settings { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 16px 28px; margin-bottom: 14px; }
.setting-head { display: flex; justify-content: space-between; font-size: 14px; margin-bottom: 6px; }
.setting.missing { opacity: .4; pointer-events: none; }
input[type=range] { width: 100%; accent-color: var(--s21-orange); }
.ghost { border: 1px solid var(--divider-color, #ccc); background: transparent; color: var(--primary-text-color); padding: 8px 16px; border-radius: 10px; }

/* Diagnose */
summary { cursor: pointer; font-weight: 600; }
summary.bad > span:first-child { color: var(--s21-alarm); }
table { width: 100%; border-collapse: collapse; font-size: 13px; margin-bottom: 10px; }
td { padding: 5px 8px; border-bottom: 1px solid var(--divider-color, #eee); }
td:first-child { width: 160px; color: var(--secondary-text-color); }
tr.bad td:last-child { color: var(--s21-alarm); font-weight: 600; }
tr.warn td:last-child { color: var(--s21-warn); font-weight: 600; }
tr.none td { opacity: .5; }
h4 { margin: 12px 0 4px; }
code { font-size: 12px; }
.foot { text-align: center; font-size: 12px; color: var(--secondary-text-color); padding-bottom: 10px; }
`;

if (!customElements.get("s21-heizung-panel")) customElements.define("s21-heizung-panel", S21HeizungPanel);
