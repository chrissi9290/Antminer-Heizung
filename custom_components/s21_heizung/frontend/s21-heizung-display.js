import { ESPS_HTML, ESPS_CSS, installEspSensor } from "./s21-heizung-espsensor.js?v=6.0.0";
/* Ansichten: ESP-Display-Baukasten (mehrere Displays, Seiten, Bausteine, Vorschau, ESPHome-Code) und Menü-Reihenfolge */

export const DSP_NAV = `<button data-view="display">🎛️ Ansichten</button>`;

/* ------------------------------------------------------------------ Hardware */
export const TYPEN = {
  ssd1306: { n: '0,96" OLED SSD1306 – 128×64 (I²C)', w: 128, h: 64, mono: true, bus: "i2c", modell: "SSD1306 128x64" },
  ssd1306_32: { n: '0,91" OLED SSD1306 – 128×32 (I²C)', w: 128, h: 32, mono: true, bus: "i2c", modell: "SSD1306 128x32" },
  sh1106: { n: '1,3" OLED SH1106 – 128×64 (I²C)', w: 128, h: 64, mono: true, bus: "i2c", modell: "SH1106 128x64" },
  ssd1309: { n: '2,42" OLED SSD1309 – 128×64 (I²C)', w: 128, h: 64, mono: true, bus: "i2c", modell: "SSD1309 128x64" },
  st7789_240: { n: '1,3"/1,54" TFT ST7789 – 240×240 (SPI)', w: 240, h: 240, bus: "spi", art: "mipi", nw: 240, nh: 240, rot: 0, invert: true },
  st7789_320: { n: '2,0" TFT ST7789 – 320×240 (SPI)', w: 320, h: 240, bus: "spi", art: "mipi", nw: 240, nh: 320, rot: 90, invert: true },
  ili9341: { n: '2,4"/2,8" TFT ILI9341 – 320×240 (SPI)', w: 320, h: 240, bus: "spi", art: "ili", modell: "ILI9341", rot: 90 },
  ili9488: { n: '3,5" TFT ILI9488 – 480×320 (SPI, ESP32 mit PSRAM)', w: 480, h: 320, bus: "spi", art: "ili", modell: "ILI9488", rot: 90, psram: true },
  cyd: { n: 'ESP32-2432S028 „Cheap Yellow Display“ 2,8" mit Touch', w: 320, h: 240, fest: "esp32dev", art: "cyd", touch: true },
  tdisplay: { n: 'LilyGO TTGO T-Display 1,14" – 240×135', w: 240, h: 135, fest: "esp32dev", art: "tdisplay", tasten: ["GPIO0", "GPIO35"] },
  epd29: { n: '2,9" E-Paper Waveshare (V2) – 296×128', w: 296, h: 128, mono: true, epd: true, bus: "spi", modell: "2.90inv2", rot: 90 },
  epd42: { n: '4,2" E-Paper Waveshare – 400×300', w: 400, h: 300, mono: true, epd: true, bus: "spi", modell: "4.20in", rot: 0 },
};

export const BOARDS = {
  esp32dev: { n: "ESP32 DevKit (WROOM)", pins: { sda: "GPIO21", scl: "GPIO22", clk: "GPIO18", mosi: "GPIO23", cs: "GPIO5", dc: "GPIO16", rst: "GPIO17", busy: "GPIO4" } },
  "esp32-c3-devkitm-1": { n: "ESP32-C3 (SuperMini / DevKitM)", pins: { sda: "GPIO8", scl: "GPIO9", clk: "GPIO4", mosi: "GPIO6", cs: "GPIO7", dc: "GPIO5", rst: "GPIO10", busy: "GPIO3" } },
  "esp32-s3-devkitc-1": { n: "ESP32-S3 DevKitC", pins: { sda: "GPIO8", scl: "GPIO9", clk: "GPIO12", mosi: "GPIO11", cs: "GPIO10", dc: "GPIO13", rst: "GPIO14", busy: "GPIO15" } },
  d1_mini: { n: "ESP8266 Wemos D1 mini", pins: { sda: "D2", scl: "D1", clk: "D5", mosi: "D7", cs: "D8", dc: "D3", rst: "D4", busy: "D6" } },
};

/* ------------------------------------------------------------------ Bausteine */
export const BAUSTEINE = {
  titel: { n: "Überschrift", f: ["label"], halb: false },
  gross: { n: "Großer Wert", f: ["ent", "label", "einheit", "nk"], halb: true },
  wert: { n: "Wert-Zeile (Name … Wert)", f: ["ent", "label", "einheit", "nk"], halb: true },
  balken: { n: "Balken (z. B. Akku %)", f: ["ent", "label", "einheit", "nk", "min", "max"], halb: true },
  puffer: { n: "Pufferspeicher (Grafik)", f: ["ent", "ent2", "ent3", "label"], halb: false },
  fluss: { n: "Energiefluss (PV, Netz, Haus, Akku)", f: ["ent", "ent2", "ent3", "ent4"], halb: false },
  graph: { n: "Verlauf (Kurve)", f: ["ent", "label", "stunden", "hoehe"], halb: false },
  raeume: { n: "Räume mit Temperatur", f: ["label"], halb: false },
  an_aus: { n: "An/Aus-Zustand", f: ["ent", "label"], halb: true },
  status: { n: "Status-Text (Hauszentrale)", f: ["ent"], halb: false },
  uhr: { n: "Uhrzeit & Datum", f: [], halb: false },
  text: { n: "Freier Text", f: ["text"], halb: true },
  linie: { n: "Trennlinie", f: [], halb: false },
};
const FELD = {
  ent: "Entität", ent2: "Entität 2", ent3: "Entität 3", ent4: "Entität 4", label: "Beschriftung", einheit: "Einheit", nk: "Nachkomma", min: "Min", max: "Max", stunden: "Stunden", hoehe: "Höhe % (0 = auto)", text: "Text",
};
const FELD_SPEZIAL = { puffer: { ent: "Puffer oben", ent2: "Puffer Mitte (optional)", ent3: "Puffer unten" }, fluss: { ent: "PV-Erzeugung", ent2: "Netz (+ Bezug)", ent3: "Hausverbrauch", ent4: "Akku-Leistung" } };

/* ------------------------------------------------------------------ Layout (eine Quelle für Vorschau und ESPHome-Code) */
export function masse(d) {
  const T = TYPEN[d.typ] || TYPEN.ssd1306;
  const W = T.w, H = T.h;
  const k = Math.min(W, H);
  const S = Math.max(10, Math.round(k * 0.075));
  const M = Math.round(S * 1.4);
  const G = Math.max(M + 4, Math.round(S * (k <= 64 ? 2.0 : 2.4)));
  const p = Math.max(2, Math.round(k * 0.025));
  return { T, W, H, S, M, G, p, gap: Math.max(1, Math.round(p / 2)) };
}

const zeichen = (w, px) => Math.max(3, Math.floor(w / (px * 0.56)));

/* ctx: { art(eid) -> "num"|"bin"|"txt", raeume: [{name, ent}] } */
function wertV(b, ctx, e = b.ent) {
  const a = e ? ctx.art(e) : "txt";
  if (!e) return { k: "lit", s: "–" };
  if (a === "bin") return { k: "bin", e };
  if (a === "num") return { k: "num", e, nk: b.nk ?? 1, u: b.einheit || "" };
  return { k: "txt", e, max: 30 };
}

function blockOps(b, x, y, w, m, ctx) {
  const { S, M, G, H, p } = m;
  const ops = [];
  const T = (x0, y0, f, c, a, v, extra = {}) => ops.push({ t: "txt", x: Math.round(x0), y: Math.round(y0), f, c, a, v, ...extra });
  const lit = (s) => ({ k: "lit", s: String(s ?? "") });
  let h = S + 2;
  switch (b.typ) {
    case "titel":
      T(x, y, "m", "akz", "l", lit(b.label || "Titel"));
      ops.push({ t: "hline", x, y: y + M + 1, w, c: "dim" });
      h = M + 3;
      break;
    case "text":
      T(x, y, "k", "vorn", "l", lit(b.text || ""));
      break;
    case "wert": {
      const v = wertV(b, ctx);
      if (v.k === "txt") v.max = zeichen(w * 0.55, S);
      T(x, y, "k", "dim", "l", lit(b.label || ""));
      T(x + w, y, "k", v.k === "bin" ? "bin" : "vorn", "r", v);
      break;
    }
    case "an_aus":
      T(x, y, "k", "vorn", "l", lit(b.label || ""));
      T(x + w, y, "k", "bin", "r", { k: "bin", e: b.ent || "" });
      break;
    case "status":
      T(x, y, "k", "vorn", "l", { k: "txt", e: b.ent || "", max: zeichen(w, S) }, { alarm: true });
      break;
    case "gross": {
      let yy = y;
      if (b.label) {
        T(x, yy, "k", "dim", "l", lit(b.label));
        yy += S + 1;
      }
      const v = wertV(b, ctx);
      if (v.k === "txt") v.max = zeichen(w, G);
      T(x, yy, "g", "akz", "l", v);
      h = yy - y + G;
      break;
    }
    case "balken": {
      const bh = Math.max(4, Math.round(S * 0.6));
      T(x, y, "k", "dim", "l", lit(b.label || ""));
      T(x + w, y, "k", "vorn", "r", wertV(b, ctx));
      ops.push({ t: "bar", x, y: y + S + 2, w, h: bh, e: b.ent || "", min: Number(b.min ?? 0), max: Number(b.max ?? 100) });
      h = S + 2 + bh;
      break;
    }
    case "puffer": {
      const es = [b.ent, b.ent2, b.ent3].map((e, i) => [e, ["oben", "Mitte", "unten"][i]]).filter((z) => z[0]);
      const n = Math.max(1, es.length);
      const zh = S + 3;
      const th = n * zh + 2;
      const tw = Math.max(12, Math.round(Math.min(w * 0.22, th * 0.7)));
      ops.push({ t: "tank", x, y, w: tw, h: th, es: es.map((z) => z[0]) });
      const tx = x + tw + p * 2;
      if (b.label) T(tx, y, "k", "akz", "l", lit(b.label));
      es.forEach(([e, n2], i) => {
        const yy = y + 1 + i * zh + (b.label && n < 3 ? zh : 0);
        T(tx, yy, "k", "dim", "l", lit(n2));
        T(x + w, yy, "k", "vorn", "r", { k: "num", e, nk: 1, u: "°C" });
      });
      h = th + (b.label && n < 3 ? zh : 0);
      break;
    }
    case "uhr":
      T(x + w / 2, y, "g", "vorn", "c", { k: "uhr" });
      T(x + w / 2, y + G + 1, "k", "dim", "c", { k: "datum" });
      h = G + S + 2;
      break;
    case "graph": {
      let yy = y;
      if (b.label) {
        T(x, yy, "k", "dim", "l", lit(b.label));
        T(x + w, yy, "k", "vorn", "r", wertV(b, ctx));
        yy += S + 1;
      }
      const gh = Math.max(12, b.hoehe ? Math.round((H * b.hoehe) / 100) : Math.max(3 * S, Math.round(H * 0.32)));
      ops.push({ t: "graph", x, y: yy, w: Math.round(w), h: gh, e: b.ent || "", std: b.stunden || 24 });
      h = yy - y + gh;
      break;
    }
    case "fluss": {
      const tw = (w - p) / 2;
      const th = S + M + 2;
      [["PV", b.ent], ["Netz", b.ent2], ["Haus", b.ent3], ["Akku", b.ent4]].forEach(([n2, e], i) => {
        const tx = x + (i % 2) * (tw + p);
        const ty = y + Math.floor(i / 2) * (th + p);
        ops.push({ t: "rect", x: Math.round(tx), y: Math.round(ty), w: Math.round(tw), h: th, c: "dim" });
        T(tx + 3, ty + 1, "k", "dim", "l", lit(n2));
        T(tx + tw - 3, ty + S + 1, "m", e ? "vorn" : "dim", "r", e ? { k: "watt", e } : lit("–"));
      });
      h = 2 * th + p;
      break;
    }
    case "raeume": {
      const rs = (ctx.raeume || []).slice(0, 12);
      let yy = y;
      if (b.label) {
        T(x, yy, "m", "akz", "l", lit(b.label));
        yy += M + 2;
      }
      if (!rs.length) T(x, yy, "k", "dim", "l", lit("keine Räume angelegt"));
      rs.forEach((r, i) => {
        T(x, yy + i * (S + 2), "k", "vorn", "l", lit(r.name.slice(0, zeichen(w * 0.65, S))));
        T(x + w, yy + i * (S + 2), "k", "akz", "r", r.ent ? { k: "num", e: r.ent, nk: 1, u: "°" } : lit("–"));
      });
      h = yy - y + Math.max(1, rs.length) * (S + 2);
      break;
    }
    case "linie":
      ops.push({ t: "hline", x, y: y + 1, w, c: "dim" });
      h = 3;
      break;
    default:
      break;
  }
  return { ops, h: Math.round(h) };
}

export function layout(d, ctx) {
  const m = masse(d);
  const { W, H, p, gap } = m;
  const warn = [];
  const seiten = (d.seiten || []).map((s, si) => {
    const ops = [];
    let y = p;
    const bl = s.bloecke || [];
    for (let i = 0; i < bl.length; i++) {
      const b = bl[i];
      const halb = b.breite === "halb" && (BAUSTEINE[b.typ] || {}).halb;
      const n = bl[i + 1];
      if (halb && n && n.breite === "halb" && (BAUSTEINE[n.typ] || {}).halb) {
        const w2 = (W - 3 * p) / 2;
        const a = blockOps(b, p, y, w2, m, ctx);
        const c = blockOps(n, p * 2 + w2, y, w2, m, ctx);
        ops.push(...a.ops, ...c.ops);
        y += Math.max(a.h, c.h) + gap;
        i++;
      } else {
        const a = blockOps(b, p, y, W - 2 * p, m, ctx);
        ops.push(...a.ops);
        y += a.h + gap;
      }
    }
    const ueber = Math.max(0, Math.round(y - gap - (H - p)));
    if (ueber > 0) warn.push(`Seite ${si + 1} „${s.name}“ ist ${ueber} px zu hoch – Bausteine entfernen oder nebeneinander („halb“) setzen.`);
    if (!bl.length) warn.push(`Seite ${si + 1} „${s.name}“ ist leer.`);
    return { name: s.name, ops, ueber };
  });
  const T = m.T;
  const board = T.fest || d.board;
  if (board === "d1_mini" && !T.mono) warn.push("Farb-Displays brauchen mehr Speicher, als ein ESP8266 hat – bitte einen ESP32 nehmen.");
  if (T.psram) warn.push("Dieses Display braucht einen ESP32 mit PSRAM (z. B. ESP32-S3 N16R8 oder WROVER) – in ESPHome dann „psram:“ ergänzen.");
  if (T.epd && (d.seiten || []).length > 1 && Number(d.wechsel_s) > 0 && Number(d.wechsel_s) < 60) warn.push("E-Paper ist langsam und nutzt sich bei häufigem Umblättern ab – Seitenwechsel besser ab 60 s.");
  return { ...m, seiten, warn };
}

/* ------------------------------------------------------------------ ESPHome-Code */
const cf = (x) => {
  const t = String(Number(x));
  return (/[.e]/.test(t) ? t : t + ".0") + "f";
};
const cstrPlain = (s) => `"${String(s).replace(/\\/g, "\\\\").replace(/"/g, '\\"')}"`;
const GLYPHEN_BASIS = " !%()+,-./0123456789:;<=>?ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyzÄÖÜäöüß°€²³µ–·&#*_|@[]'„“…";
/* nur Zeichen, die in der Roboto-Schrift sicher vorhanden sind (keine Emojis) */
export const schriftTauglich = (s) => [...String(s ?? "")].filter((ch) => /[\u0020-\u024F\u00B0-\u00FF\u2013\u2014\u2018-\u201E\u2026\u20AC]/.test(ch) && ch !== "\\" && ch !== '"').join("").trim();

export function yaml(d, ctx, info = {}) {
  const L = layout(d, ctx);
  const { T, S, M, G, W, H } = L;
  const mono = !!T.mono;
  const board = T.fest || d.board || "esp32dev";
  const B = BOARDS[board] || BOARDS.esp32dev;
  const pin = { ...B.pins, ...(d.pins || {}) };
  const esp8266 = board === "d1_mini";
  /* Entitäten einsammeln */
  const ids = new Map();
  const reg = (kind, e) => {
    if (!e) return null;
    const key = `${kind}|${e}`;
    if (!ids.has(key)) ids.set(key, { kind, e, id: `${kind === "num" ? "s" : kind === "bin" ? "b" : "t"}_${ids.size + 1}` });
    return ids.get(key).id;
  };
  const graphs = [];
  let zeit = false;
  const zeichenSet = new Set(GLYPHEN_BASIS);
  const C = (c) => (mono ? "COLOR_ON" : { vorn: "C_VORN", dim: "C_DIM", akz: "C_AKZ", rot: "C_ROT", blau: "C_BLAU", gruen: "C_GRUEN" }[c] || "C_VORN");
  const A = (a) => `TextAlign::TOP_${a === "r" ? "RIGHT" : a === "c" ? "CENTER" : "LEFT"}`;
  const F = (f) => `id(f_${f})`;
  const opCode = (o) => {
    if (o.t === "txt") {
      const v = o.v;
      const pos = `${o.x}, ${o.y}, ${F(o.f)}`;
      if (v.k === "lit") {
        const s0 = schriftTauglich(v.s);
        [...s0].forEach((ch) => zeichenSet.add(ch));
        return s0 ? `it.print(${pos}, ${C(o.c)}, ${A(o.a)}, ${cstrPlain(s0)});` : "";
      }
      if (v.k === "num") {
        const id = reg("num", v.e);
        const u = schriftTauglich(v.u);
        [...u].forEach((ch) => zeichenSet.add(ch));
        const fmt = `%.${Math.max(0, Math.min(3, Number(v.nk) || 0))}f${u ? (/^[°%]/.test(u) ? "" : " ") + u.replace(/%/g, "%%") : ""}`;
        return `if (id(${id}).has_state() && !std::isnan(id(${id}).state)) it.printf(${pos}, ${C(o.c)}, ${A(o.a)}, "${fmt.replace(/"/g, '\\"')}", id(${id}).state); else it.print(${pos}, ${C("dim")}, ${A(o.a)}, "–");`;
      }
      if (v.k === "watt") {
        const id = reg("num", v.e);
        return `{ float v = id(${id}).state; if (std::isnan(v)) it.print(${pos}, ${C("dim")}, ${A(o.a)}, "–"); else if (fabsf(v) >= 1000) it.printf(${pos}, ${C(o.c)}, ${A(o.a)}, "%.1f kW", v / 1000.0f); else it.printf(${pos}, ${C(o.c)}, ${A(o.a)}, "%.0f W", v); }`;
      }
      if (v.k === "txt") {
        if (!v.e) return "";
        const id = reg("txt", v.e);
        const col = o.alarm && !mono ? `(id(${id}).state.find("NOTAUS") != std::string::npos ? C_ROT : ${C(o.c)})` : C(o.c);
        return `it.printf(${pos}, ${col}, ${A(o.a)}, "%s", id(${id}).state.substr(0, ${v.max}).c_str());`;
      }
      if (v.k === "bin") {
        if (!v.e) return "";
        const id = reg("bin", v.e);
        return `it.print(${pos}, id(${id}).state ? ${C("akz")} : ${C("dim")}, ${A(o.a)}, id(${id}).state ? "an" : "aus");`;
      }
      if (v.k === "uhr") {
        zeit = true;
        return `{ auto t = id(ha_zeit).now(); if (t.is_valid()) it.strftime(${pos}, ${C(o.c)}, ${A(o.a)}, "%H:%M", t); }`;
      }
      if (v.k === "datum") {
        zeit = true;
        return `{ auto t = id(ha_zeit).now(); if (t.is_valid()) { static const char *wt[] = {"So", "Mo", "Di", "Mi", "Do", "Fr", "Sa"}; it.printf(${pos}, ${C(o.c)}, ${A(o.a)}, "%s, %02d.%02d.%04d", wt[(t.day_of_week + 6) % 7], t.day_of_month, t.month, t.year); } }`;
      }
      return "";
    }
    if (o.t === "hline") return `it.horizontal_line(${o.x}, ${o.y}, ${Math.round(o.w)}, ${C(o.c)});`;
    if (o.t === "rect") return `it.rectangle(${o.x}, ${o.y}, ${o.w}, ${o.h}, ${C(o.c)});`;
    if (o.t === "bar") {
      if (!o.e) return `it.rectangle(${o.x}, ${o.y}, ${Math.round(o.w)}, ${o.h}, ${C("dim")});`;
      const id = reg("num", o.e);
      const span = o.max - o.min || 1;
      return `{ float v = id(${id}).state; float f = std::isnan(v) ? 0.0f : std::max(0.0f, std::min(1.0f, (v - (${cf(o.min)})) / (${cf(span)}))); it.rectangle(${o.x}, ${o.y}, ${Math.round(o.w)}, ${o.h}, ${C("dim")}); it.filled_rectangle(${o.x}, ${o.y}, (int) (${Math.round(o.w)} * f), ${o.h}, ${C("akz")}); }`;
    }
    if (o.t === "tank") {
      const n = Math.max(1, o.es.length);
      const bh = Math.floor((o.h - 2) / n);
      const teile = o.es.map((e, i) => {
        const id = reg("num", e);
        const yy = o.y + 1 + i * bh;
        return mono ? (i ? `it.horizontal_line(${o.x}, ${yy}, ${o.w}, COLOR_ON);` : "") : `it.filled_rectangle(${o.x + 1}, ${yy}, ${o.w - 2}, ${i === n - 1 ? o.h - 2 - i * bh : bh}, tf(id(${id}).state));`;
      });
      return `{ ${mono ? "" : "auto tf = [](float t) -> Color { if (std::isnan(t)) return Color(70, 70, 70); if (t < 30) return Color(30, 136, 229); if (t < 45) return Color(247, 147, 26); return Color(229, 83, 75); }; "}${teile.join(" ")} it.rectangle(${o.x}, ${o.y}, ${o.w}, ${o.h}, ${C("vorn")}); }`;
    }
    if (o.t === "graph") {
      if (!o.e) return `it.rectangle(${o.x}, ${o.y}, ${o.w}, ${o.h}, ${C("dim")});`;
      const sid = reg("num", o.e);
      const gid = `g_${graphs.length + 1}`;
      graphs.push({ id: gid, sensor: sid, w: o.w, h: o.h, std: o.std });
      return `it.graph(${o.x}, ${o.y}, id(${gid}), ${C("akz")});`;
    }
    return "";
  };
  const bg = mono ? "COLOR_OFF" : "Color(0, 0, 0)";
  const farben = mono ? "" : "const auto C_VORN = Color(235, 235, 235); const auto C_DIM = Color(140, 140, 140); const auto C_AKZ = Color(247, 147, 26); const auto C_ROT = Color(229, 83, 75); const auto C_BLAU = Color(30, 136, 229); const auto C_GRUEN = Color(46, 157, 87);";
  const lambdas = L.seiten.map((s) => [`it.fill(${bg});`, farben, ...s.ops.map(opCode)].filter(Boolean));
  const ind = (n, zeilen) => zeilen.map((z) => " ".repeat(n) + z).join("\n");
  const mehrere = lambdas.length > 1;
  const lambdaYaml = mehrere
    ? `    pages:\n${lambdas.map((z, i) => `      - id: seite_${i + 1}  # ${String(L.seiten[i].name).replace(/\n/g, " ")}\n        lambda: |-\n${ind(10, z)}`).join("\n")}`
    : `    lambda: |-\n${ind(6, lambdas[0] || ["it.fill(COLOR_OFF);"])}`;

  /* Hardware */
  const upd = T.epd ? "60s" : "5s";
  const drehen = (b0) => ((Number(b0 || 0) + Number(d.drehen || 0)) % 360);
  const extra = [];
  let bus = "";
  let disp = "";
  if (T.art === "cyd") {
    bus = `spi:\n  - id: tft_spi\n    clk_pin: GPIO14\n    mosi_pin: GPIO13\n    miso_pin: GPIO12\n  - id: touch_spi\n    clk_pin: GPIO25\n    mosi_pin: GPIO32\n    miso_pin: GPIO39`;
    disp = `  - platform: ili9xxx\n    id: disp\n    spi_id: tft_spi\n    model: ILI9341\n    cs_pin: GPIO15\n    dc_pin: GPIO2\n    invert_colors: false\n    rotation: ${drehen(90)}\n    update_interval: ${upd}`;
    extra.push(`output:\n  - platform: ledc\n    pin: GPIO21\n    id: hintergrund\n\nlight:\n  - platform: monochromatic\n    output: hintergrund\n    name: "Display Licht"\n    restore_mode: ALWAYS_ON`);
    extra.push(`touchscreen:\n  - platform: xpt2046\n    id: touch\n    spi_id: touch_spi\n    cs_pin: GPIO33\n    interrupt_pin: GPIO36\n    on_touch:\n      - display.page.show_next: disp\n      - component.update: disp`);
  } else if (T.art === "tdisplay") {
    bus = `spi:\n  clk_pin: GPIO18\n  mosi_pin: GPIO19`;
    disp = `  - platform: mipi_spi\n    id: disp\n    model: ST7789V\n    dimensions:\n      width: 135\n      height: 240\n      offset_width: 52\n      offset_height: 40\n    invert_colors: true\n    cs_pin: GPIO5\n    dc_pin: GPIO16\n    reset_pin: GPIO23\n    rotation: ${drehen(90)}\n    update_interval: ${upd}`;
    extra.push(`output:\n  - platform: ledc\n    pin: GPIO4\n    id: hintergrund\n\nlight:\n  - platform: monochromatic\n    output: hintergrund\n    name: "Display Licht"\n    restore_mode: ALWAYS_ON`);
  } else if (T.bus === "i2c") {
    bus = `i2c:\n  sda: ${pin.sda}\n  scl: ${pin.scl}`;
    disp = `  - platform: ssd1306_i2c\n    id: disp\n    model: "${T.modell}"\n    address: 0x3C\n${drehen(0) ? `    rotation: ${drehen(0)}\n` : ""}    update_interval: ${upd}`;
  } else if (T.epd) {
    bus = `spi:\n  clk_pin: ${pin.clk}\n  mosi_pin: ${pin.mosi}`;
    disp = `  - platform: waveshare_epaper\n    id: disp\n    model: ${T.modell}\n    cs_pin: ${pin.cs}\n    dc_pin: ${pin.dc}\n    busy_pin: ${pin.busy}\n    reset_pin: ${pin.rst}\n    full_update_every: 30\n${drehen(T.rot) ? `    rotation: ${drehen(T.rot)}\n` : ""}    update_interval: ${upd}`;
  } else if (T.art === "mipi") {
    bus = `spi:\n  clk_pin: ${pin.clk}\n  mosi_pin: ${pin.mosi}`;
    disp = `  - platform: mipi_spi\n    id: disp\n    model: ST7789V\n    dimensions:\n      width: ${T.nw}\n      height: ${T.nh}\n    invert_colors: ${T.invert ? "true" : "false"}\n    cs_pin: ${pin.cs}\n    dc_pin: ${pin.dc}\n    reset_pin: ${pin.rst}\n${drehen(T.rot) ? `    rotation: ${drehen(T.rot)}\n` : ""}    update_interval: ${upd}`;
  } else {
    bus = `spi:\n  clk_pin: ${pin.clk}\n  mosi_pin: ${pin.mosi}`;
    disp = `  - platform: ili9xxx\n    id: disp\n    model: ${T.modell}\n    cs_pin: ${pin.cs}\n    dc_pin: ${pin.dc}\n    reset_pin: ${pin.rst}\n    invert_colors: false\n    rotation: ${drehen(T.rot)}\n    update_interval: ${upd}`;
  }
  if (pin.bl && !["cyd", "tdisplay"].includes(T.art) && !T.mono) extra.push(`output:\n  - platform: ${esp8266 ? "esp8266_pwm" : "ledc"}\n    pin: ${pin.bl}\n    id: hintergrund\n\nlight:\n  - platform: monochromatic\n    output: hintergrund\n    name: "Display Licht"\n    restore_mode: ALWAYS_ON`);

  /* Seitenwechsel */
  const nachVorn = `      - display.page.show_next: disp\n      - component.update: disp`;
  const tasten = [];
  const tA = d.taste || (T.tasten ? T.tasten[0] : "");
  const tZ = d.taste_zurueck || (T.tasten ? T.tasten[1] : "");
  if (mehrere && tA) tasten.push(`  - platform: gpio\n    pin:\n      number: ${tA}\n      inverted: true\n      mode:\n        input: true\n        pullup: ${tA === "GPIO35" ? "false" : "true"}\n    name: "Seite weiter"\n    internal: true\n    on_press:\n${nachVorn}`);
  if (mehrere && tZ) tasten.push(`  - platform: gpio\n    pin:\n      number: ${tZ}\n      inverted: true\n      mode:\n        input: true\n        pullup: ${tZ === "GPIO35" ? "false" : "true"}\n    name: "Seite zurück"\n    internal: true\n    on_press:\n      - display.page.show_previous: disp\n      - component.update: disp`);
  if (mehrere && Number(d.wechsel_s) > 0) extra.push(`interval:\n  - interval: ${Math.round(Number(d.wechsel_s))}s\n    then:\n${nachVorn.replace(/^ {6}/gm, "      ")}`);
  if (!mehrere) {
    const i = extra.findIndex((x) => x.startsWith("touchscreen"));
    if (i >= 0) extra[i] = extra[i].replace(/\n    on_touch:[\s\S]*$/, "");
  }

  /* Sensoren */
  const ha = (e, id, kind) => {
    const attr = ctx.attr ? ctx.attr(e) : "";
    return `  - platform: homeassistant\n    id: ${id}\n    entity_id: ${e}\n${attr && kind === "num" ? `    attribute: ${attr}\n` : ""}    internal: true`;
  };
  const alle = [...ids.values()];
  const sensor = alle.filter((x) => x.kind === "num").map((x) => ha(x.e, x.id, "num"));
  const binary = [...alle.filter((x) => x.kind === "bin").map((x) => ha(x.e, x.id, "bin")), ...tasten];
  const text = alle.filter((x) => x.kind === "txt").map((x) => ha(x.e, x.id, "txt"));
  const glyphen = [...zeichenSet].filter((ch) => ch !== "\n" && ch !== "\\" && ch !== '"').join("").replace(/'/g, "''");
  const fonts = [["k", S, "Roboto"], ["m", M, "Roboto@700"], ["g", G, "Roboto@700"]]
    .map(([n, px, f]) => `  - file: "gfonts://${f}"\n    id: f_${n}\n    size: ${px}\n    glyphs: ['${glyphen}']`)
    .join("\n");
  const plat = board === "d1_mini" ? `esp8266:\n  board: d1_mini` : `esp32:\n  board: ${board}\n  framework:\n    type: esp-idf`;
  const name = String(d.geraet || "hauszentrale-display").toLowerCase().replace(/[^a-z0-9-]/g, "-").replace(/^-+|-+$/g, "").slice(0, 30) || "hauszentrale-display";
  const teile = [
    `# Hauszentrale – ESP-Display „${d.name || name}“ (${T.n.replace(/"/g, "″")}), erzeugt ${info.datum || ""}`.trim(),
    `# ${L.seiten.length} Seite(n): ${L.seiten.map((s) => s.name).join(", ")}`,
    `esphome:\n  name: ${name}\n  friendly_name: "${String(d.name || name).replace(/"/g, "'")}"`,
    plat,
    `logger:\n\napi:\n\nota:\n  - platform: esphome\n\nwifi:\n  ssid: !secret wifi_ssid\n  password: !secret wifi_password`,
    zeit ? `time:\n  - platform: homeassistant\n    id: ha_zeit` : "",
    `font:\n${fonts}`,
    sensor.length ? `sensor:\n${sensor.join("\n")}` : "",
    binary.length ? `binary_sensor:\n${binary.join("\n")}` : "",
    text.length ? `text_sensor:\n${text.join("\n")}` : "",
    graphs.length ? `graph:\n${graphs.map((g) => `  - id: ${g.id}\n    sensor: ${g.sensor}\n    duration: ${g.std}h\n    width: ${g.w}\n    height: ${g.h}`).join("\n")}` : "",
    bus,
    ...extra,
    `display:\n${disp}\n${lambdaYaml}`,
  ].filter(Boolean);
  return { yaml: teile.join("\n\n") + "\n", warn: L.warn, layout: L };
}

/* ------------------------------------------------------------------ Vorlagen */
export function vorlage(art, rolle) {
  const r = (k) => rolle(k) || "";
  const V = {
    leer: { name: "Neue Seite", bloecke: [] },
    heizung: { name: "Heizung", bloecke: [{ typ: "titel", label: "Heizung" }, { typ: "puffer", ent: r("puffer_oben"), ent3: r("puffer_unten") }, { typ: "wert", ent: r("leistung"), label: "Miner", einheit: "W", nk: 0 }, { typ: "wert", ent: r("aussentemp"), label: "Außen", einheit: "°C", nk: 1 }, { typ: "status", ent: r("status") || "sensor.s21_heizung_status" }] },
    kompakt: { name: "Kompakt", bloecke: [{ typ: "gross", ent: r("puffer_oben"), label: "Puffer", einheit: "°", nk: 0, breite: "halb" }, { typ: "gross", ent: r("aussentemp"), label: "Außen", einheit: "°", nk: 0, breite: "halb" }, { typ: "status", ent: r("status") || "sensor.s21_heizung_status" }] },
    energie: { name: "Energie", bloecke: [{ typ: "titel", label: "Energie" }, { typ: "fluss", ent: r("pv_erzeugung"), ent2: r("netz"), ent3: r("haus_verbrauch"), ent4: r("speicher_leistung") }, { typ: "balken", ent: r("speicher_soc"), label: "Akku", einheit: "%", nk: 0, min: 0, max: 100 }] },
    raeume: { name: "Räume", bloecke: [{ typ: "raeume", label: "Räume" }] },
    uhr: { name: "Uhr", bloecke: [{ typ: "uhr" }, { typ: "linie" }, { typ: "wert", ent: r("aussentemp"), label: "Außen", einheit: "°C", nk: 1 }] },
    verlauf: { name: "Verlauf", bloecke: [{ typ: "graph", ent: r("puffer_oben"), label: "Puffer 24 h", stunden: 24 }] },
  };
  return JSON.parse(JSON.stringify(V[art] || V.leer));
}
export const VORLAGEN = [["heizung", "Heizung (Puffer, Miner, Status)"], ["kompakt", "Kompakt (2 große Werte)"], ["energie", "Energie (PV, Netz, Haus, Akku)"], ["raeume", "Räume"], ["uhr", "Uhr & Außen"], ["verlauf", "Verlauf (Kurve)"], ["leer", "Leere Seite"]];

/* ------------------------------------------------------------------ Oberfläche */
export const DSP_HTML = `
  <!-- ===================== ANSICHTEN ===================== -->
  <div class="view" data-view="display">
    <section class="card">
      <div class="card-head"><h3>📟 ESP-Displays</h3><span class="badge">Baukasten</span></div>
      <p class="dim small">Stell dir für jedes Display selbst zusammen, was darauf steht – mit beliebig vielen Seiten. Die Vorschau zeigt deine echten Werte. Danach den fertigen ESPHome-Code kopieren und im ESPHome Builder als Gerät einfügen.</p>
      <div class="dsp-tabs" data-k="dsp-tabs"></div>
    </section>
    <div class="dsp-grid" data-k="dsp-body"></div>
    ${ESPS_HTML}
    <section class="card">
      <div class="card-head"><h3>🧭 Menü der Hauszentrale</h3></div>
      <p class="dim small">Reihenfolge der Seiten oben in der Leiste und welche angezeigt werden. Ausblenden versteckt nur den Menüpunkt – die Funktion läuft weiter.</p>
      <div class="dsp-nav" data-k="dsp-nav"></div>
      <div class="ed-actions static"><button class="primary small" data-k="dsp-nav-save">Speichern</button><button class="ghost small" data-k="dsp-nav-reset">Standard-Reihenfolge</button><span class="ed-msg" data-k="dsp-nav-msg"></span></div>
    </section>
  </div>`;

export const DSP_CSS = ESPS_CSS + `
.dsp-tabs { display: flex; flex-wrap: wrap; gap: 6px; }
.dsp-tabs button, .dsp-stabs button { padding: 6px 12px; border-radius: 999px; border: 1px solid var(--divider-color, #ccc); background: transparent; color: var(--primary-text-color); font: inherit; font-size: 13px; cursor: pointer; }
.dsp-tabs button.sel, .dsp-stabs button.sel { background: var(--primary-color, #f08a24); color: #fff; border-color: transparent; }
.dsp-grid { display: grid; grid-template-columns: minmax(320px, 1fr) minmax(320px, 1fr); gap: 16px; margin-top: 16px; align-items: start; }
@media (max-width: 900px) { .dsp-grid { grid-template-columns: 1fr; } }
.dsp-f { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 8px 12px; font-size: 13px; }
.dsp-f label { display: flex; flex-direction: column; gap: 3px; color: var(--secondary-text-color); }
.dsp-f input, .dsp-f select, .dsp-b input, .dsp-b select { padding: 6px 8px; border-radius: 8px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: var(--primary-text-color); font: inherit; font-size: 13px; min-width: 0; }
.dsp-stabs { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; margin: 6px 0 10px; }
.dsp-b { border: 1px solid rgba(127,127,127,.22); border-radius: 12px; padding: 8px 10px; margin-bottom: 8px; display: flex; flex-direction: column; gap: 6px; }
.dsp-b .kopf { display: flex; gap: 6px; align-items: center; flex-wrap: wrap; }
.dsp-b .kopf b { flex: 1; font-size: 13.5px; }
.dsp-b .kopf button, .dsp-nav button.mini { padding: 2px 8px; border-radius: 8px; border: 1px solid var(--divider-color, #ccc); background: transparent; color: var(--primary-text-color); cursor: pointer; font-size: 13px; }
.dsp-b .felder { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 6px 8px; font-size: 12px; color: var(--secondary-text-color); }
.dsp-b .felder label { display: flex; flex-direction: column; gap: 2px; }
.dsp-vor { display: flex; flex-direction: column; align-items: center; gap: 10px; }
.dsp-vor canvas { image-rendering: pixelated; border-radius: 6px; box-shadow: 0 0 0 6px #222, 0 4px 18px rgba(0,0,0,.35); max-width: 100%; }
.dsp-thumbs { display: flex; flex-wrap: wrap; gap: 8px; justify-content: center; }
.dsp-thumbs canvas { cursor: pointer; box-shadow: 0 0 0 3px #333; opacity: .7; } .dsp-thumbs canvas.sel { opacity: 1; box-shadow: 0 0 0 3px var(--primary-color, #f08a24); }
.dsp-warn { background: rgba(224,161,0,.14); border-radius: 10px; padding: 6px 10px; font-size: 12.5px; }
.dsp-code { width: 100%; min-height: 260px; font-family: ui-monospace, Menlo, Consolas, monospace; font-size: 12px; border-radius: 10px; border: 1px solid var(--divider-color, #ccc); background: rgba(127,127,127,.06); color: var(--primary-text-color); padding: 8px; box-sizing: border-box; }
.dsp-nav { display: flex; flex-direction: column; gap: 4px; max-width: 520px; }
.dsp-nav .z { display: flex; align-items: center; gap: 8px; padding: 4px 8px; border-radius: 8px; background: rgba(127,127,127,.06); font-size: 14px; }
.dsp-nav .z span { flex: 1; } .dsp-nav .z.aus span { opacity: .45; text-decoration: line-through; }
.dsp-unsaved { color: #e0a100; font-weight: 600; font-size: 12.5px; }
`;

export function installDisplay(cls, h) {
  installEspSensor(cls, h);
  const { escapeHtml } = h;
  const esc = escapeHtml;
  const P = cls.prototype;

  P._dspCtx = function () {
    const st = (this._hass && this._hass.states) || {};
    const art = (e) => {
      const dom = e.split(".")[0];
      if (["climate", "weather"].includes(dom)) return "num";
      if (["binary_sensor", "switch", "input_boolean", "light", "fan", "lock"].includes(dom)) return "bin";
      const s = st[e];
      if (!s) return dom === "sensor" || dom === "number" || dom === "input_number" ? "num" : "txt";
      if (s.attributes && s.attributes.unit_of_measurement) return "num";
      return s.state !== "" && !isNaN(Number(s.state)) ? "num" : ["on", "off"].includes(s.state) ? "bin" : "txt";
    };
    const attr = (e) => (e.startsWith("climate.") ? "current_temperature" : e.startsWith("weather.") ? "temperature" : "");
    const raeume = (((this._settings || {}).raeume || {}).liste || []).map((r) => ({ name: r.name, ent: r.sensor || (r.thermostate || [])[0] || "" }));
    return { art, attr, raeume };
  };

  P._dspWert = function (v) {
    const st = (this._hass && this._hass.states) || {};
    const zahl = (e) => {
      const s = st[e];
      if (!s) return NaN;
      const a = this._dspCtx().attr(e);
      return Number(a ? (s.attributes || {})[a] : s.state);
    };
    const d = (x, n) => x.toLocaleString("en-US", { minimumFractionDigits: n, maximumFractionDigits: n, useGrouping: false });
    if (v.k === "lit") return v.s;
    if (v.k === "num") {
      const x = zahl(v.e);
      return isFinite(x) ? d(x, Math.max(0, Math.min(3, Number(v.nk) || 0))) + (v.u ? (/^[°%]/.test(v.u) ? "" : " ") + v.u : "") : "–";
    }
    if (v.k === "watt") {
      const x = zahl(v.e);
      return !isFinite(x) ? "–" : Math.abs(x) >= 1000 ? d(x / 1000, 1) + " kW" : d(x, 0) + " W";
    }
    if (v.k === "txt") return String((st[v.e] || {}).state ?? "–").slice(0, v.max);
    if (v.k === "bin") return ["on", "open", "home", "true"].includes((st[v.e] || {}).state) ? "an" : "aus";
    const n = new Date();
    if (v.k === "uhr") return n.toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" });
    if (v.k === "datum") return ["So", "Mo", "Di", "Mi", "Do", "Fr", "Sa"][n.getDay()] + ", " + n.toLocaleDateString("de-DE", { day: "2-digit", month: "2-digit", year: "numeric" });
    return "";
  };

  P._dspMalen = function (cv, L, si, skala) {
    const T = L.T;
    cv.width = L.W;
    cv.height = L.H;
    cv.style.width = Math.round(L.W * skala) + "px";
    cv.style.height = Math.round(L.H * skala) + "px";
    const g = cv.getContext("2d");
    const pal = T.epd
      ? { bg: "#f4f3ec", vorn: "#111", dim: "#111", akz: "#111", rot: "#111" }
      : T.mono
        ? { bg: "#000", vorn: "#dff1ff", dim: "#dff1ff", akz: "#dff1ff", rot: "#dff1ff" }
        : { bg: "#000", vorn: "#ebebeb", dim: "#8c8c8c", akz: "#f7931a", rot: "#e5534b" };
    g.fillStyle = pal.bg;
    g.fillRect(0, 0, L.W, L.H);
    const s = L.seiten[si];
    if (!s) return;
    const st = (this._hass && this._hass.states) || {};
    const px = { k: L.S, m: L.M, g: L.G };
    g.textBaseline = "top";
    const farbe = (c) => pal[c] || pal.vorn;
    s.ops.forEach((o) => {
      if (o.t === "txt") {
        g.font = `${o.f === "k" ? 400 : 700} ${px[o.f]}px Roboto, "Segoe UI", Arial, sans-serif`;
        let txt = this._dspWert(o.v);
        let c = farbe(o.c);
        if (o.c === "bin") c = txt === "an" ? pal.akz : pal.dim;
        if (o.alarm && /NOTAUS/.test(txt)) c = pal.rot;
        g.fillStyle = c;
        g.textAlign = o.a === "r" ? "right" : o.a === "c" ? "center" : "left";
        g.fillText(txt, o.x, o.y + 1);
      } else if (o.t === "hline") {
        g.fillStyle = farbe(o.c);
        g.fillRect(o.x, o.y, o.w, 1);
      } else if (o.t === "rect") {
        g.strokeStyle = farbe(o.c);
        g.lineWidth = 1;
        g.strokeRect(o.x + 0.5, o.y + 0.5, o.w - 1, o.h - 1);
      } else if (o.t === "bar") {
        const v = Number((st[o.e] || {}).state);
        const f = isFinite(v) ? Math.max(0, Math.min(1, (v - o.min) / (o.max - o.min || 1))) : 0;
        g.strokeStyle = pal.dim;
        g.strokeRect(o.x + 0.5, o.y + 0.5, o.w - 1, o.h - 1);
        g.fillStyle = pal.akz;
        g.fillRect(o.x, o.y, Math.round(o.w * f), o.h);
      } else if (o.t === "tank") {
        const n = Math.max(1, o.es.length);
        const bh = Math.floor((o.h - 2) / n);
        o.es.forEach((e, i) => {
          const t = Number((st[e] || {}).state);
          const yy = o.y + 1 + i * bh;
          if (T.mono) {
            if (i) {
              g.fillStyle = pal.vorn;
              g.fillRect(o.x, yy, o.w, 1);
            }
          } else {
            g.fillStyle = !isFinite(t) ? "#464646" : t < 30 ? "#1e88e5" : t < 45 ? "#f7931a" : "#e5534b";
            g.fillRect(o.x + 1, yy, o.w - 2, i === n - 1 ? o.h - 2 - i * bh : bh);
          }
        });
        g.strokeStyle = pal.vorn;
        g.strokeRect(o.x + 0.5, o.y + 0.5, o.w - 1, o.h - 1);
      } else if (o.t === "graph") {
        g.strokeStyle = pal.dim;
        g.strokeRect(o.x + 0.5, o.y + 0.5, o.w - 1, o.h - 1);
        g.strokeStyle = pal.akz;
        g.beginPath();
        for (let x = 0; x < o.w - 2; x++) {
          const yy = o.y + o.h / 2 + Math.sin((x / o.w) * 6.2) * (o.h / 3.2) * Math.cos(x / 23);
          if (x) g.lineTo(o.x + 1 + x, yy);
          else g.moveTo(o.x + 1, yy);
        }
        g.stroke();
      }
    });
    if (s.ueber > 0) {
      g.fillStyle = "rgba(229,83,75,.85)";
      g.fillRect(0, L.H - 3, L.W, 3);
    }
  };

  /* ---------- Zustand ---------- */
  P._dspNeu = function () {
    const rolle = (k) => (this.id ? this.id(k) : "");
    return { id: "", name: `Display ${(this._dsp || []).length + 1}`, geraet: `hauszentrale-display-${(this._dsp || []).length + 1}`, typ: "ssd1306", board: "esp32dev", pins: {}, wechsel_s: 10, taste: "", taste_zurueck: "", drehen: 0, seiten: [vorlage("kompakt", rolle), vorlage("uhr", rolle)] };
  };
  P._dspLaden = function () {
    if (this._dspDirty) return;
    this._dsp = JSON.parse(JSON.stringify(((this._settings || {}).displays || {}).liste || []));
    if (this._dspI == null || this._dspI >= this._dsp.length) this._dspI = 0;
    this._dspS = 0;
  };
  P._dspAkt = function () {
    return (this._dsp || [])[this._dspI];
  };

  P._dspZeigen = function () {
    if (this._esZeigen) this._esZeigen();
    this._dspInitEvents();
    this._dspLaden();
    this._dspRender();
    this._dspNavRender();
    clearInterval(this._dspTimer);
    this._dspTimer = setInterval(() => {
      if (this._view !== "display") return clearInterval(this._dspTimer);
      this._dspVorschau();
    }, 5000);
  };

  P._dspRender = function () {
    const body = this.$("dsp-body");
    if (!body) return;
    const liste = this._dsp || [];
    this.$("dsp-tabs").innerHTML = liste.map((d, i) => `<button class="${i === this._dspI ? "sel" : ""}" data-dspwahl="${i}">📟 ${esc(d.name)}</button>`).join("") + `<button data-dspneu>＋ Display</button>${this._dspDirty ? ` <span class="dsp-unsaved">● nicht gespeichert</span>` : ""}`;
    const d = this._dspAkt();
    if (!d) {
      body.innerHTML = `<section class="card"><p>Noch kein Display angelegt.</p><button class="primary" data-dspneu>＋ Erstes Display anlegen</button></section>`;
      return;
    }
    const T = TYPEN[d.typ] || TYPEN.ssd1306;
    const bd = BOARDS[T.fest || d.board] || BOARDS.esp32dev;
    const pins = { ...bd.pins, ...(d.pins || {}) };
    const sel = (k, opts, v) => `<select data-dd="${k}">${opts.map(([a, b]) => `<option value="${esc(a)}" ${String(v) === String(a) ? "selected" : ""}>${esc(b)}</option>`).join("")}</select>`;
    const pinFeld = (k, n) => `<label>${n}<input data-ddpin="${k}" value="${esc(pins[k] || "")}" placeholder="${esc(bd.pins[k] || "")}"></label>`;
    const pinListe = T.fest ? [] : T.bus === "i2c" ? [["sda", "SDA"], ["scl", "SCL"]] : [["clk", "CLK/SCK"], ["mosi", "MOSI/SDA"], ["cs", "CS"], ["dc", "DC"], ["rst", "RST"], ...(T.epd ? [["busy", "BUSY"]] : []), ...(T.mono ? [] : [["bl", "Hintergrundlicht (optional)"]])];
    const s = (d.seiten || [])[this._dspS] || null;
    const ent = (k, v, b) => `<label>${esc(((FELD_SPEZIAL[b.typ] || {})[k]) || FELD[k])}<input data-bf="${k}" list="dsp-dl" value="${esc(v || "")}" placeholder="sensor.…"></label>`;
    const feld = (k, b) => {
      if (k.startsWith("ent")) return ent(k, b[k], b);
      if (k === "nk") return `<label>${FELD.nk}<select data-bf="nk">${[0, 1, 2].map((n) => `<option ${Number(b.nk ?? 1) === n ? "selected" : ""}>${n}</option>`).join("")}</select></label>`;
      const num = ["min", "max", "stunden", "hoehe"].includes(k);
      return `<label>${FELD[k]}<input data-bf="${k}" ${num ? 'type="number"' : ""} value="${esc(b[k] ?? "")}"></label>`;
    };
    const bloecke = s
      ? (s.bloecke || []).map((b, i) => {
          const B = BAUSTEINE[b.typ] || BAUSTEINE.wert;
          return `<div class="dsp-b" data-bi="${i}"><div class="kopf"><b>${esc(B.n)}</b>
            ${B.halb ? `<select data-bf="breite"><option value="voll">ganze Breite</option><option value="halb" ${b.breite === "halb" ? "selected" : ""}>halbe Breite</option></select>` : ""}
            <button data-bauf="${i}" title="nach oben">↑</button><button data-bab="${i}" title="nach unten">↓</button><button data-bweg="${i}" title="entfernen">✕</button></div>
            ${B.f.length ? `<div class="felder">${B.f.map((k) => feld(k, b)).join("")}</div>` : ""}</div>`;
        }).join("")
      : "";
    body.innerHTML = `
      <section class="card">
        <div class="card-head"><h3>⚙️ ${esc(d.name)}</h3></div>
        <div class="dsp-f">
          <label>Name<input data-dd="name" value="${esc(d.name)}"></label>
          <label>Gerätename in ESPHome<input data-dd="geraet" value="${esc(d.geraet)}"></label>
          <label style="grid-column:1/-1">Display${sel("typ", Object.entries(TYPEN).map(([k, v]) => [k, v.n]), d.typ)}</label>
          ${T.fest ? `<label>Board<input value="fest eingebaut (ESP32)" disabled></label>` : `<label>Board${sel("board", Object.entries(BOARDS).map(([k, v]) => [k, v.n]), d.board)}</label>`}
          <label>Drehen${sel("drehen", [[0, "normal"], [180, "um 180° gedreht"]], d.drehen)}</label>
          <label>Seite automatisch weiter${sel("wechsel_s", [[0, "aus"], [5, "alle 5 s"], [10, "alle 10 s"], [15, "alle 15 s"], [30, "alle 30 s"], [60, "jede Minute"], [300, "alle 5 min"]], d.wechsel_s)}</label>
          <label>Taste „weiter“ (GPIO, optional)<input data-dd="taste" value="${esc(d.taste || "")}" placeholder="${esc(T.tasten ? T.tasten[0] : "z. B. GPIO0")}"></label>
          <label>Taste „zurück“ (optional)<input data-dd="taste_zurueck" value="${esc(d.taste_zurueck || "")}" placeholder="${esc(T.tasten ? T.tasten[1] : "")}"></label>
        </div>
        ${T.touch ? `<p class="dim small">👆 Touch: Antippen blättert zur nächsten Seite.</p>` : ""}
        ${pinListe.length ? `<details><summary class="dim small">Anschlüsse (Pins) – nur ändern, wenn du anders verkabelt hast</summary><div class="dsp-f" style="margin-top:6px">${pinListe.map(([k, n]) => pinFeld(k, n)).join("")}</div>
          <p class="dim small">${T.bus === "i2c" ? "OLED: VCC an 3,3 V, GND an GND, SDA/SCL wie oben." : "TFT/E-Paper: VCC an 3,3 V, GND an GND, die übrigen Leitungen wie oben."}</p></details>` : ""}
        <div class="ed-actions static"><button class="ghost small" data-dspweg>🗑 Display löschen</button><button class="ghost small" data-dspkopie>⧉ Kopieren</button></div>
      </section>
      <section class="card">
        <div class="card-head"><h3>👁️ Vorschau</h3><span class="dim small">${T.w}×${T.h} px · echte Werte</span></div>
        <div class="dsp-vor"><canvas data-k="dsp-cv"></canvas><div class="dsp-thumbs" data-k="dsp-thumbs"></div><div data-k="dsp-warn" style="width:100%"></div></div>
      </section>
      <section class="card" style="grid-column:1/-1">
        <div class="card-head"><h3>📄 Seiten & Inhalt</h3></div>
        <div class="dsp-stabs">${(d.seiten || []).map((x, i) => `<button class="${i === this._dspS ? "sel" : ""}" data-dspseite="${i}">${i + 1}. ${esc(x.name)}</button>`).join("")}
          <select data-k="dsp-vorlage"><option value="">＋ Seite hinzufügen …</option>${VORLAGEN.map(([k, n]) => `<option value="${k}">${esc(n)}</option>`).join("")}</select></div>
        ${s ? `<div class="dsp-f" style="margin-bottom:8px"><label>Name der Seite<input data-sd="name" value="${esc(s.name)}"></label>
            <div class="ed-actions static" style="align-self:end"><button class="ghost small" data-sauf>← früher</button><button class="ghost small" data-sab>später →</button><button class="ghost small" data-sweg>🗑 Seite löschen</button></div></div>
          ${bloecke || `<p class="dim">Noch leer – unten einen Baustein hinzufügen.</p>`}
          <div class="ed-actions static"><select data-k="dsp-baustein"><option value="">＋ Baustein hinzufügen …</option>${Object.entries(BAUSTEINE).map(([k, v]) => `<option value="${k}">${esc(v.n)}</option>`).join("")}</select></div>` : `<p class="dim">Noch keine Seite – oben eine Vorlage wählen.</p>`}
      </section>
      <section class="card" style="grid-column:1/-1">
        <div class="card-head"><h3>🧾 ESPHome-Code</h3></div>
        <div class="ed-actions static"><button class="primary" data-dspsave>💾 Speichern</button><button class="ghost" data-dspcode>Code anzeigen</button><button class="ghost" data-dspcopy>📋 Kopieren</button><button class="ghost" data-dspdl>⬇ Als Datei</button><span class="ed-msg" data-k="dsp-msg"></span></div>
        <textarea class="dsp-code" data-k="dsp-code" readonly hidden></textarea>
        <details><summary class="dim small">So kommt der Code aufs Display</summary><ol class="small dim">
          <li>In Home Assistant den <b>ESPHome Builder</b> öffnen › „+ Neues Gerät“ › Namen wie oben eingeben › „Überspringen“.</li>
          <li>Beim neuen Gerät „Bearbeiten“, alles ersetzen durch den Code hier. Den <code>api:</code>-Schlüssel, den ESPHome vorgeschlagen hat, kannst du unter <code>api:</code> wieder einfügen.</li>
          <li>WLAN-Daten stehen in den ESPHome-„Secrets“ (<code>wifi_ssid</code>, <code>wifi_password</code>).</li>
          <li>„Installieren“ › beim ersten Mal per USB-Kabel, danach drahtlos.</li>
          <li>Home Assistant findet das Display danach meist von selbst (Einstellungen › Geräte & Dienste › ESPHome) – dort „Hinzufügen“ bestätigen.</li>
        </ol></details>
      </section>
      <datalist id="dsp-dl">${Object.keys((this._hass && this._hass.states) || {})
        .filter((e) => /^(sensor|binary_sensor|switch|input_boolean|input_number|number|climate|weather|light|select|input_select)\./.test(e))
        .sort()
        .map((e) => `<option value="${esc(e)}">${esc(((this._hass.states[e] || {}).attributes || {}).friendly_name || "")}</option>`)
        .join("")}</datalist>`;
    this._dspVorschau();
  };

  P._dspVorschau = function () {
    const d = this._dspAkt();
    const cv = this.$("dsp-cv");
    if (!d || !cv) return;
    const L = layout(d, this._dspCtx());
    if (this._dspS >= L.seiten.length) this._dspS = Math.max(0, L.seiten.length - 1);
    const skala = Math.max(1, Math.min(3, Math.floor(440 / L.W) || 1, Math.floor(360 / L.H) || 1));
    this._dspMalen(cv, L, this._dspS, skala);
    const th = this.$("dsp-thumbs");
    if (th) {
      if (th.children.length !== L.seiten.length) th.innerHTML = L.seiten.map((_, i) => `<canvas data-dspthumb="${i}"></canvas>`).join("");
      [...th.children].forEach((c, i) => {
        c.classList.toggle("sel", i === this._dspS);
        this._dspMalen(c, L, i, Math.min(1, 120 / L.W));
      });
    }
    const w = this.$("dsp-warn");
    if (w) w.innerHTML = L.warn.map((x) => `<div class="dsp-warn">⚠️ ${esc(x)}</div>`).join("");
  };

  P._dspAendern = function (struktur) {
    this._dspDirty = true;
    if (struktur) this._dspRender();
    else {
      this._dspVorschau();
      const t = this.$("dsp-tabs");
      if (t && !t.querySelector(".dsp-unsaved")) t.insertAdjacentHTML("beforeend", ` <span class="dsp-unsaved">● nicht gespeichert</span>`);
    }
    const ta = this.$("dsp-code");
    if (ta && !ta.hidden) ta.value = this._dspYaml();
  };

  P._dspYaml = function () {
    return yaml(this._dspAkt(), this._dspCtx(), { datum: new Date().toLocaleDateString("de-DE") }).yaml;
  };

  P._dspSpeichern = async function () {
    const ok = await this._putSettings({ displays: { liste: this._dsp } });
    if (ok) {
      this._dspDirty = false;
      this._dsp = JSON.parse(JSON.stringify(((this._settings || {}).displays || {}).liste || this._dsp));
      this._dspRender();
      const m = this.$("dsp-msg");
      if (m) m.textContent = "✓ gespeichert";
    }
    return ok;
  };

  P._dspInitEvents = function () {
    const root = this.shadowRoot.querySelector('.view[data-view="display"]');
    if (!root || root._ok) return;
    root._ok = true;
    const tauschen = (arr, i, j) => {
      if (j < 0 || j >= arr.length) return false;
      [arr[i], arr[j]] = [arr[j], arr[i]];
      return true;
    };
    root.addEventListener("click", async (ev) => {
      const t = ev.target;
      const q = (s) => t.closest(s);
      const d = this._dspAkt();
      const seite = d && (d.seiten || [])[this._dspS];
      if (q("[data-dspneu]")) {
        this._dsp = this._dsp || [];
        this._dsp.push(this._dspNeu());
        this._dspI = this._dsp.length - 1;
        this._dspS = 0;
        return this._dspAendern(true);
      }
      const w = q("[data-dspwahl]");
      if (w) {
        this._dspI = Number(w.dataset.dspwahl);
        this._dspS = 0;
        return this._dspRender();
      }
      if (q("[data-dspweg]")) {
        if (!confirm(`Display „${d.name}“ löschen?`)) return;
        this._dsp.splice(this._dspI, 1);
        this._dspI = 0;
        return this._dspAendern(true);
      }
      if (q("[data-dspkopie]")) {
        const k = JSON.parse(JSON.stringify(d));
        k.id = "";
        k.name += " (Kopie)";
        k.geraet += "-2";
        this._dsp.push(k);
        this._dspI = this._dsp.length - 1;
        return this._dspAendern(true);
      }
      const sw = q("[data-dspseite]") || q("[data-dspthumb]");
      if (sw) {
        this._dspS = Number(sw.dataset.dspseite ?? sw.dataset.dspthumb);
        return this._dspRender();
      }
      if (seite && q("[data-sauf]") && tauschen(d.seiten, this._dspS, this._dspS - 1)) {
        this._dspS--;
        return this._dspAendern(true);
      }
      if (seite && q("[data-sab]") && tauschen(d.seiten, this._dspS, this._dspS + 1)) {
        this._dspS++;
        return this._dspAendern(true);
      }
      if (seite && q("[data-sweg]")) {
        if (!confirm(`Seite „${seite.name}“ löschen?`)) return;
        d.seiten.splice(this._dspS, 1);
        this._dspS = Math.max(0, this._dspS - 1);
        return this._dspAendern(true);
      }
      const bu = q("[data-bauf]"), bd = q("[data-bab]"), bw = q("[data-bweg]");
      if (seite && (bu || bd || bw)) {
        const i = Number((bu || bd || bw).dataset[bu ? "bauf" : bd ? "bab" : "bweg"]);
        if (bw) seite.bloecke.splice(i, 1);
        else if (!tauschen(seite.bloecke, i, bu ? i - 1 : i + 1)) return;
        return this._dspAendern(true);
      }
      if (q("[data-dspsave]")) return this._dspSpeichern();
      if (q("[data-dspcode]") || q("[data-dspcopy]") || q("[data-dspdl]")) {
        const ta = this.$("dsp-code");
        ta.value = this._dspYaml();
        ta.hidden = false;
        const m = this.$("dsp-msg");
        if (q("[data-dspcopy]")) {
          try {
            await navigator.clipboard.writeText(ta.value);
            m.textContent = "Kopiert ✓";
          } catch (e) {
            ta.select();
            m.textContent = "Bitte markieren und kopieren (Strg+C).";
          }
        }
        if (q("[data-dspdl]")) {
          const a = document.createElement("a");
          a.href = URL.createObjectURL(new Blob([ta.value], { type: "text/yaml" }));
          a.download = `${d.geraet || "display"}.yaml`;
          a.click();
          setTimeout(() => URL.revokeObjectURL(a.href), 2000);
        }
        if (this._dspDirty && m && !q("[data-dspcopy]")) m.textContent = "Hinweis: Änderungen noch nicht gespeichert.";
        return;
      }
      /* Menü */
      const nu = q("[data-navauf]"), nd = q("[data-navab]");
      if (nu || nd) {
        const i = Number((nu || nd).dataset[nu ? "navauf" : "navab"]);
        if (tauschen(this._navEntwurf, i, nu ? i - 1 : i + 1)) this._dspNavRender(true);
        return;
      }
      if (q("[data-k=dsp-nav-save]")) {
        const reihe = this._navEntwurf.map((x) => x.v);
        const aus = this._navEntwurf.filter((x) => x.aus).map((x) => x.v);
        if (await this._putSettings({ nav_reihe: reihe, nav_aus: aus })) {
          this._ansichtSig = null;
          this._ansichtAnwenden();
          this.$("dsp-nav-msg").textContent = "✓ gespeichert";
        }
        return;
      }
      if (q("[data-k=dsp-nav-reset]")) {
        if (await this._putSettings({ nav_reihe: [], nav_aus: [] })) {
          this._ansichtSig = null;
          this._ansichtAnwenden();
          this._navEntwurf = null;
          this._dspNavRender();
        }
      }
    });
    root.addEventListener("input", (ev) => {
      const t = ev.target;
      const d = this._dspAkt();
      if (!d) return;
      if (t.dataset.dd && t.tagName === "INPUT") {
        d[t.dataset.dd] = t.dataset.dd.startsWith("taste") ? t.value.trim().toUpperCase() : t.value;
        return this._dspAendern(false);
      }
      if (t.dataset.ddpin != null) {
        d.pins = { ...(d.pins || {}), [t.dataset.ddpin]: t.value.trim().toUpperCase() };
        return this._dspAendern(false);
      }
      if (t.dataset.sd) {
        d.seiten[this._dspS].name = t.value;
        const b = this.shadowRoot.querySelector(`[data-dspseite="${this._dspS}"]`);
        if (b) b.textContent = `${this._dspS + 1}. ${t.value}`;
        return this._dspAendern(false);
      }
      if (t.dataset.bf && t.tagName === "INPUT") {
        const b = d.seiten[this._dspS].bloecke[Number(t.closest("[data-bi]").dataset.bi)];
        const k = t.dataset.bf;
        b[k] = t.type === "number" ? (t.value === "" ? undefined : Number(t.value)) : t.value;
        return this._dspAendern(false);
      }
    });
    root.addEventListener("change", (ev) => {
      const t = ev.target;
      const d = this._dspAkt();
      if (t.dataset.navaus != null) {
        this._navEntwurf[Number(t.dataset.navaus)].aus = !t.checked;
        return this._dspNavRender(true);
      }
      if (!d) return;
      const rolle = (k) => (this.id ? this.id(k) : "");
      if (t.dataset.k === "dsp-vorlage" && t.value) {
        d.seiten = d.seiten || [];
        d.seiten.push(vorlage(t.value, rolle));
        this._dspS = d.seiten.length - 1;
        return this._dspAendern(true);
      }
      if (t.dataset.k === "dsp-baustein" && t.value) {
        const vor = { gross: { ent: rolle("puffer_oben"), label: "Puffer", einheit: "°C", nk: 1 }, wert: { ent: rolle("aussentemp"), label: "Außen", einheit: "°C", nk: 1 }, balken: { ent: rolle("speicher_soc"), label: "Akku", einheit: "%", nk: 0, min: 0, max: 100 }, puffer: { ent: rolle("puffer_oben"), ent3: rolle("puffer_unten") }, fluss: { ent: rolle("pv_erzeugung"), ent2: rolle("netz"), ent3: rolle("haus_verbrauch"), ent4: rolle("speicher_leistung") }, graph: { ent: rolle("puffer_oben"), label: "Puffer", stunden: 24 }, status: { ent: rolle("status") || "sensor.s21_heizung_status" }, titel: { label: "Titel" }, raeume: { label: "Räume" }, text: { text: "Text" }, an_aus: { label: "Pumpe" } }[t.value] || {};
        d.seiten[this._dspS].bloecke.push({ typ: t.value, breite: "voll", ...vor });
        return this._dspAendern(true);
      }
      if (t.dataset.dd && t.tagName === "SELECT") {
        const v = t.value;
        d[t.dataset.dd] = ["wechsel_s", "drehen"].includes(t.dataset.dd) ? Number(v) : v;
        return this._dspAendern(t.dataset.dd === "typ" || t.dataset.dd === "board");
      }
      if (t.dataset.bf && t.tagName === "SELECT") {
        const b = d.seiten[this._dspS].bloecke[Number(t.closest("[data-bi]").dataset.bi)];
        b[t.dataset.bf] = t.dataset.bf === "nk" ? Number(t.value) : t.value;
        return this._dspAendern(false);
      }
    });
  };

  /* ---------- Menü-Reihenfolge ---------- */
  P._navStandard = function () {
    const nav = this.$("nav");
    if (!this._navOrig && nav) this._navOrig = [...nav.querySelectorAll("[data-view]")].map((b) => b.dataset.view);
    return this._navOrig || [];
  };
  P._navOrdnen = function () {
    const nav = this.$("nav");
    if (!nav) return;
    const std = this._navStandard();
    const s = this._settings || {};
    const reihe = [...(s.nav_reihe || []).filter((v) => std.includes(v)), ...std.filter((v) => !(s.nav_reihe || []).includes(v))];
    reihe.forEach((v) => {
      const b = nav.querySelector(`:scope > [data-view="${v}"]`);
      if (b) nav.appendChild(b);
    });
  };
  P._dspNavRender = function (entwurf) {
    const box = this.$("dsp-nav");
    if (!box) return;
    const nav = this.$("nav");
    const std = this._navStandard();
    const s = this._settings || {};
    if (!entwurf || !this._navEntwurf) {
      const reihe = [...(s.nav_reihe || []).filter((v) => std.includes(v)), ...std.filter((v) => !(s.nav_reihe || []).includes(v))];
      this._navEntwurf = reihe.map((v) => ({ v, aus: (s.nav_aus || []).includes(v) }));
    }
    const name = (v) => {
      const b = nav && nav.querySelector(`[data-view="${v}"]`);
      return b ? b.textContent.trim() : v;
    };
    const fAus = (v) => Number(s[`f_${v}`] ?? 1) === 0;
    box.innerHTML = this._navEntwurf
      .map((x, i) => `<div class="z ${x.aus ? "aus" : ""}"><input type="checkbox" data-navaus="${i}" ${x.aus ? "" : "checked"} ${["settings", "display", "geraete"].includes(x.v) ? "disabled" : ""}><span>${esc(name(x.v))}${fAus(x.v) ? ` <small class="dim">(Funktion in den Einstellungen aus)</small>` : ""}</span><button class="mini" data-navauf="${i}">↑</button><button class="mini" data-navab="${i}">↓</button></div>`)
      .join("");
  };
}
