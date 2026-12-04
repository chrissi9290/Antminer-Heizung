// Prüft den Display-Baukasten: Layout und ESPHome-Code für alle Display-Typen und Vorlagen
import { TYPEN, BOARDS, VORLAGEN, vorlage, yaml, layout } from "../custom_components/s21_heizung/frontend/s21-heizung-display.js";
const rollen = { puffer_oben: "sensor.puffer_oben", puffer_unten: "sensor.puffer_unten", leistung: "sensor.miner_w", aussentemp: "sensor.aussen", status: "sensor.s21_heizung_status", pv_erzeugung: "sensor.pv", netz: "sensor.netz", haus_verbrauch: "sensor.haus", speicher_leistung: "sensor.akku_w", speicher_soc: "sensor.akku" };
const ctx = { art: (e) => (e.startsWith("binary_sensor.") || e.startsWith("switch.") ? "bin" : e.includes("status") ? "txt" : "num"), attr: (e) => (e.startsWith("climate.") ? "current_temperature" : ""), raeume: [{ name: "Wohnzimmer 🛋", ent: "climate.wohn" }, { name: "Bad", ent: "sensor.bad_t" }] };
const out = {};
for (const typ of Object.keys(TYPEN)) {
  for (const board of Object.keys(BOARDS)) {
    const d = { name: `Test "${typ}" 🔥`, geraet: `Test ${typ}`, typ, board, pins: {}, wechsel_s: 10, taste: "GPIO0", drehen: 180, seiten: VORLAGEN.map(([k]) => vorlage(k, (r) => rollen[r])) };
    d.seiten[0].bloecke.push({ typ: "an_aus", ent: "switch.pumpe", label: "Pumpe", breite: "halb" }, { typ: "text", text: "100% \"Test\" \\ ok", breite: "halb" });
    const r = yaml(d, ctx, { datum: "03.12.2026" });
    out[`${typ}|${board}`] = r.yaml;
    if (!/display:\n/.test(r.yaml) || !/pages:/.test(r.yaml)) throw new Error("kein display/pages: " + typ);
    if (/undefined|NaN/.test(r.yaml)) throw new Error("undefined im Code: " + typ + "\n" + r.yaml.match(/.*(undefined|NaN).*/)[0]);
  }
}
// eine Seite: lambda direkt, kein interval
const e1 = yaml({ name: "E", geraet: "e", typ: "ssd1306", board: "esp32dev", wechsel_s: 10, seiten: [vorlage("kompakt", (r) => rollen[r])] }, ctx);
if (/pages:|\ninterval:/.test(e1.yaml) || !/\n    lambda: \|-\n      it.fill\(COLOR_OFF\);/.test(e1.yaml)) throw new Error("Einzelseite falsch\n" + e1.yaml);
// Überlauf wird gemeldet
const voll = { typ: "ssd1306", board: "esp32dev", seiten: [{ name: "Voll", bloecke: Array.from({ length: 9 }, () => ({ typ: "wert", ent: "sensor.x", label: "x" })) }] };
const L = layout(voll, ctx);
if (!L.seiten[0].ueber || !L.warn.some((w) => w.includes("zu hoch"))) throw new Error("Überlauf nicht erkannt");
// halbe Breite nebeneinander
const halb = layout({ typ: "ili9341", board: "esp32dev", seiten: [{ name: "H", bloecke: [{ typ: "gross", ent: "sensor.a", breite: "halb" }, { typ: "gross", ent: "sensor.b", breite: "halb" }] }] }, ctx);
const xs = halb.seiten[0].ops.filter((o) => o.t === "txt").map((o) => o.x);
if (new Set(xs).size < 2) throw new Error("halb nicht nebeneinander");
// ESP8266 + Farbe warnt
if (!layout({ typ: "ili9341", board: "d1_mini", seiten: [] }, ctx).warn.some((w) => w.includes("ESP8266"))) throw new Error("ESP8266-Warnung fehlt");
process.stdout.write(JSON.stringify(out));
