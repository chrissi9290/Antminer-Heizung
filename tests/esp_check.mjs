import { espYaml, TEILE } from "../custom_components/s21_heizung/frontend/s21-heizung-espsensor.js";
const tanks = [
  { form: "quader", anzahl: 3, hoehe_cm: 150, liter_je: 1000, tabelle: [] },
  { form: "zylinder_liegend", anzahl: 1, hoehe_cm: 160, laenge_cm: 300, liter_je: 6000, tabelle: [] },
  { form: "tabelle", anzahl: 2, tabelle: [[0, 0], [50, 400], [140, 1500]] },
  null,
];
const out = {};
for (const board of ["esp32dev", "esp32-c3-devkitm-1", "d1_mini"]) {
  tanks.forEach((tank, ti) => {
    const g = { name: "Heizraum \"1\"", geraet: "Heizraum ESP", board, teile: [
      { typ: "ds18b20", pin: "GPIO4", fuehler: [{ name: "Puffer oben", adresse: "0x1c0000031edd2a28" }, { name: "Puffer unten", adresse: "" }] },
      { typ: "ultraschall", trig: "GPIO5", echo: "GPIO18", einbau_cm: 3, name: "Öltank" },
      { typ: "sml", rx: "GPIO16", name: "Stromzähler" },
      { typ: "impuls", pin: "GPIO13", name: "Gaszähler", einheit: "m³", imp_je: 100 },
      { typ: "klima", chip: "bme280", sda: "GPIO21", scl: "GPIO22", name: "Keller" },
      { typ: "klima", chip: "sht3x", sda: "GPIO21", scl: "GPIO22", name: "Bad" },
      { typ: "taster", pin: "GPIO0", name: "Taster" },
      { typ: "relais", pin: "GPIO26", name: "Pumpe Garten", invert: true },
      { typ: "ultraschall", us_typ: "a02", rx: "GPIO32", einbau_cm: 0, name: "Tank 2" },
      { typ: "pzem", rx: "GPIO16", tx: "GPIO17", name: "Heizstab" },
      { typ: "waerme", pin: "GPIO4", vl_adr: "0x1", rl_adr: "0x2", fluss: "GPIO14", imp_je_l: 360, name: "WP" },
      { typ: "druck", pin: board === "d1_mini" ? "A0" : "GPIO34", max_bar: 5, teiler: 1.5, min_bar: 1, name: "Heizung" },
      { typ: "thermo", clk: "GPIO19", miso: "GPIO23", cs: "GPIO15", name: "Abgas" },
      { typ: "netz230", pin: "GPIO33", name: "Brenner" },
      { typ: "leck", pin: "GPIO35", name: "Leck" },
      { typ: "waechter", pin: "GPIO4", adresse: "", miner: "GPIO27", pumpe: "GPIO25", invert: false, grenze: 60, wieder: 50, auto: ti % 2 === 0, fehler_s: 30, offline_min: ti },
    ] };
    const r = espYaml(g, { tank });
    if (/undefined|NaN(?!;)/.test(r.yaml.replace(/return NAN;/g, ""))) throw new Error("undefined/NaN\n" + r.yaml);
    out[`${board}|${ti}`] = r.yaml;
    if (ti === 3 && !r.warn.some((w) => w.includes("Tankform"))) throw new Error("Tank-Warnung fehlt");
    if (!r.warn.some((w) => w.includes("Adresse"))) throw new Error("Adress-Warnung fehlt");
  });
}
const d = espYaml({ board: "esp32dev", teile: [{ typ: "relais", pin: "GPIO26" }, { typ: "taster", pin: "GPIO26" }] });
if (!d.warn.some((w) => w.includes("doppelt"))) throw new Error("Doppel-Pin nicht erkannt");
process.stdout.write(JSON.stringify(out));
