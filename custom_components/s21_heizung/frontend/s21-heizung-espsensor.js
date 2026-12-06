/* ESP-Sensor-Baukasten: Temperaturfühler, Öltank per Ultraschall, Stromzähler-Lesekopf, Impulszähler, Raumklima,
   Taster, Relais und der Sicherheitswächter – fertiger ESPHome-Code zum Kopieren. */

/* eigene Board-Liste (kein Import aus dem Display-Modul – sonst kreisen die Module) */
const BOARDS = {
  esp32dev: { n: "ESP32 DevKit (WROOM)" },
  "esp32-c3-devkitm-1": { n: "ESP32-C3 (SuperMini / DevKitM)" },
  "esp32-s3-devkitc-1": { n: "ESP32-S3 DevKitC" },
  d1_mini: { n: "ESP8266 Wemos D1 mini" },
};

/* Standard-Pins je Board (frei wählbar) */
const STD = {
  esp32dev: { eingang2: "GPIO32", onewire: "GPIO4", trig: "GPIO5", echo: "GPIO18", rx: "GPIO16", tx: "GPIO17", rx2: "GPIO25", impuls: "GPIO13", impuls2: "GPIO14", taster: "GPIO0", eingang: "GPIO33", relais: "GPIO26", relais2: "GPIO27", sda: "GPIO21", scl: "GPIO22", adc: "GPIO34", clk: "GPIO19", miso: "GPIO23", cs: "GPIO15" },
  "esp32-c3-devkitm-1": { eingang2: "GPIO1", onewire: "GPIO3", trig: "GPIO4", echo: "GPIO5", rx: "GPIO20", tx: "GPIO21", rx2: "GPIO20", impuls: "GPIO6", impuls2: "GPIO2", taster: "GPIO9", eingang: "GPIO2", relais: "GPIO7", relais2: "GPIO10", sda: "GPIO8", scl: "GPIO1", adc: "GPIO0", clk: "GPIO4", miso: "GPIO5", cs: "GPIO6" },
  "esp32-s3-devkitc-1": { eingang2: "GPIO21", onewire: "GPIO4", trig: "GPIO5", echo: "GPIO6", rx: "GPIO18", tx: "GPIO17", rx2: "GPIO44", impuls: "GPIO7", impuls2: "GPIO10", taster: "GPIO0", eingang: "GPIO11", relais: "GPIO15", relais2: "GPIO16", sda: "GPIO8", scl: "GPIO9", adc: "GPIO1", clk: "GPIO12", miso: "GPIO13", cs: "GPIO14" },
  d1_mini: { eingang2: "D1", onewire: "D4", trig: "D5", echo: "D6", rx: "D7", tx: "D8", rx2: "D7", impuls: "D1", impuls2: "D2", taster: "D3", eingang: "D2", relais: "D2", relais2: "D8", sda: "D2", scl: "D1", adc: "A0", clk: "D5", miso: "D6", cs: "D8" },
};

export const TEILE = {
  ds18b20: { n: "🌡️ Temperaturfühler DS18B20 (Puffer, Vor-/Rücklauf …)", f: [["pin", "Datenleitung", "onewire"], ["fuehler", "Fühler"]] },
  ultraschall: { n: "🛢️ Öltank-Füllstand per Ultraschall (A02YYUW oder JSN-SR04T)", f: [["us_typ", "Sensor"], ["rx", "RX (nur A02YYUW, TX vom Sensor)", "rx2"], ["trig", "Trigger (nur JSN-SR04T)", "trig"], ["echo", "Echo (nur JSN-SR04T)", "echo"], ["einbau_cm", "Sensor sitzt … cm über der Tankoberkante (meist 0)"], ["name", "Name"]] },
  sml: { n: "⚡ Stromzähler-Lesekopf (IR, SML)", f: [["rx", "RX-Pin vom Lesekopf", "rx"], ["name", "Name"]] },
  impuls: { n: "💧 Impulszähler (Wasser, Gas – Reed-Kontakt)", f: [["pin", "Eingang", "impuls"], ["name", "Name"], ["einheit", "Einheit"], ["imp_je", "Impulse je Einheit"]] },
  klima: { n: "🌤️ Raumklima (BME280 / SHT3x / AHT20)", f: [["chip", "Sensor"], ["sda", "SDA", "sda"], ["scl", "SCL", "scl"], ["name", "Name"]] },
  taster: { n: "🔘 Taster / Kontakt", f: [["pin", "Eingang", "taster"], ["name", "Name"]] },
  relais: { n: "🔌 Relais", f: [["pin", "Ausgang", "relais"], ["name", "Name"], ["invert", "Relais schaltet bei LOW"]] },
  pzem: { n: "⚡ Leistungsmesser PZEM-004T (Heizstab, Wärmepumpe, Miner bis 100 A)", f: [["rx", "RX (TX vom PZEM)", "rx"], ["tx", "TX (RX vom PZEM)", "tx"], ["name", "Name"]] },
  waerme: { n: "🔥 Wärmemengenzähler (2 Fühler + Durchflusssensor)", f: [["pin", "Fühler-Datenleitung", "onewire"], ["vl_adr", "Adresse Vorlauf-Fühler"], ["rl_adr", "Adresse Rücklauf-Fühler"], ["fluss", "Durchfluss-Impulse", "impuls2"], ["imp_je_l", "Impulse je Liter (Datenblatt)"], ["name", "Name"]] },
  druck: { n: "💧 Anlagendruck (Drucksensor 0,5–4,5 V)", f: [["pin", "Analog-Eingang", "adc"], ["max_bar", "Messbereich bis … bar"], ["teiler", "Spannungsteiler-Faktor (10k/20k = 1,5)"], ["min_bar", "Warnung unter … bar"], ["name", "Name"]] },
  thermo: { n: "🌡️ Abgas-/Kamintemperatur (Thermoelement MAX6675, bis 1000 °C)", f: [["clk", "CLK", "clk"], ["miso", "SO / MISO", "miso"], ["cs", "CS", "cs"], ["name", "Name"]] },
  netz230: { n: "🔎 230-V-Erkennung (Optokoppler: Brenner, Pumpe, Verdichter läuft)", f: [["pin", "Eingang", "eingang"], ["name", "Name"], ["invert", "Signal ist bei 230 V HIGH (nicht LOW)"]] },
  leck: { n: "🚱 Wassermelder (Leck unter Puffer, Wärmepumpe, Waschmaschine)", f: [["pin", "Eingang", "eingang2"], ["name", "Name"]] },
  waechter: { n: "🛡️ Sicherheitswächter (Notaus direkt am ESP)", f: [["pin", "Fühler-Datenleitung", "onewire"], ["adresse", "Fühler-Adresse (optional)"], ["miner", "Relais Miner-Strom", "relais"], ["pumpe", "Relais Pumpe (optional)", "relais2"], ["invert", "Relais schalten bei LOW"], ["grenze", "Notaus ab °C"], ["wieder", "Freigabe unter °C"], ["auto", "nach Abkühlen automatisch freigeben"], ["fehler_s", "Notaus, wenn der Fühler … s nichts liefert"], ["offline_min", "Miner aus, wenn Home Assistant … min weg ist (0 = nie)"]] },
};

/* Wofür in der Hauszentrale – welche Rolle der neue Sensor bekommt */
export const WOFUER = {
  ds18b20: "Puffer oben/unten, Vor-/Rücklauf, Warmwasser – Rollen „Puffer …“, „Heizkreis Vorlauf“, „Warmwasser Temperatur“.",
  ultraschall: "Öltank: „… Abstand“ als Rolle „Öltank Ultraschall-Abstand“ (die Hauszentrale rechnet selbst in Liter, einmal am Tag) – oder „… Liter“ als „Öltank Füllstand“.",
  sml: "Netz-Zähler (Bezug/Einspeisung/Leistung) – Rolle „Netz-/PV-Sensor“; Grundlage für Energieplan, Autarkie und Wallbox.",
  impuls: "Wasser- oder Gaszähler – Verbrauch im Haushalt, Gasheizung je Gradtag.",
  klima: "Räume, Keller, Heizraum – Rollen der Räume, Feuchte-Warnung.",
  taster: "Boost-Knopf, Türkontakt, Fensterkontakt.",
  relais: "Heizstab, SG-Ready-Kontakte, Pumpe, Ladeventil – überall als Schalter zuordnen.",
  pzem: "Leistung und Zähler von Heizstab, Wärmepumpe, Miner – Rolle „Wärmepumpe Leistung“ bzw. als Verbraucher in Effizienz und Grundlast.",
  waerme: "Echte Wärmeleistung und kWh – Rollen „Wärmepumpe Wärmeleistung“ / „Wärmemengenzähler“ oder „Kamin Wärmemenge“; damit lernt die Hauszentrale den COP.",
  druck: "Anlagendruck mit Warnung bei zu wenig Druck (Leck, Nachfüllen).",
  thermo: "Abgastemperatur Kamin oder Ölkessel – „Kamin brennt“, Abbrand, Schornstein-Check.",
  netz230: "„Brenner läuft“ (Ölverbrauch aus Laufzeit × Düse), „Pumpe läuft“, „Verdichter läuft“ – ohne in die Steuerung einzugreifen.",
  leck: "Wassermelder: sofortige Push-Meldung bei Wasser am Boden.",
  waechter: "Notaus des Miners direkt am ESP – unabhängig von Home Assistant.",
};

/* Einkaufsliste: [Artikel, Menge, ca. € je Stück] – Richtpreise, schwanken je Händler */
export const KAUF = {
  _board: { esp32dev: ["ESP32 DevKit (WROOM-32)", 1, 7], "esp32-c3-devkitm-1": ["ESP32-C3 SuperMini", 1, 4], "esp32-s3-devkitc-1": ["ESP32-S3 DevKitC", 1, 12], d1_mini: ["Wemos D1 mini (ESP8266)", 1, 4] },
  _immer: [["USB-Netzteil 5 V / 1 A + Kabel", 1, 6], ["Gehäuse (Verteilerdose/Abzweigdose)", 1, 5], ["Dupont-Kabel oder Litze + Wago-Klemmen", 1, 5]],
  ds18b20: (t) => [["DS18B20 wasserdicht (Edelstahlhülse, 1–3 m Kabel)", Math.max(1, (t.fuehler || []).length), 2.5], ["Widerstand 4,7 kΩ (Pull-up)", 1, 0.1], ["Wärmeleitpaste + Rohrschelle/Kabelbinder bzw. Tauchhülse", 1, 4]],
  ultraschall: (t) => (t.us_typ !== "a02" ? [["JSN-SR04T wasserdicht (Totzone ca. 25 cm!)", 1, 7]] : [["A02YYUW Ultraschall wasserdicht, UART (3–450 cm)", 1, 15]]).concat([["Verschraubung/Adapter für die Messöffnung (1½″ oder 2″)", 1, 6], ["4-adriges Kabel bis zum ESP (LiYY)", 1, 4]]),
  sml: () => [["IR-Lesekopf TTL (z. B. Hichi IR TTL oder bitShake SmartMeterReader TTL)", 1, 20]],
  impuls: () => [["Reed-Kontakt bzw. Impulsgeber passend zum Zähler", 1, 8]],
  klima: (t) => [[t.chip === "sht3x" ? "SHT31 Modul (I²C)" : t.chip === "aht20" ? "AHT20 Modul (I²C)" : "BME280 Modul (I²C, 3,3 V)", 1, 4]],
  taster: () => [["Taster oder Reed-Kontakt", 1, 2]],
  relais: () => [["Relaismodul 1-Kanal 3,3 V-fähig (mit Optokoppler) oder Solid-State-Relais", 1, 3]],
  pzem: () => [["PZEM-004T v3.0 mit Stromwandler (100 A)", 1, 12]],
  waerme: (t) => [["DS18B20 wasserdicht (Vor- und Rücklauf)", 2, 2.5], ["Widerstand 4,7 kΩ", 1, 0.1], ["Durchflusssensor mit Impulsausgang (z. B. YF-B10, 1″) – passend zum Rohr", 1, 12], ["Spannungsteiler 10 k/20 k für das 5-V-Impulssignal", 1, 0.2]],
  druck: () => [["Drucksensor 5 V, 0–5 bar (0,5–4,5 V), G¼", 1, 12], ["Widerstände 10 kΩ + 20 kΩ (Spannungsteiler)", 1, 0.2], ["T-Stück / Kugelhahn G¼ am Manometer-Anschluss", 1, 8]],
  thermo: () => [["MAX6675 Modul + Thermoelement Typ K (Schraubfühler)", 1, 8]],
  netz230: () => [["AC-230-V-Optokoppler-Modul (z. B. „AC 220V Optocoupler Isolation Module“)", 1, 4]],
  leck: () => [["Wassermelder-Sonde (2 Kontakte) oder Wasserstopp-Kontaktfühler", 1, 4]],
  waechter: (t) => [["DS18B20 wasserdicht", 1, 2.5], ["Widerstand 4,7 kΩ", 1, 0.1], ["Relaismodul bzw. Schütz-Ansteuerung (Elektrofachkraft!)", t.pumpe ? 2 : 1, 4]],
};

export function einkaufsliste(g) {
  const zeilen = [];
  const add = (a, n, p) => {
    const z = zeilen.find((x) => x[0] === a);
    if (z) z[1] += n;
    else zeilen.push([a, n, p]);
  };
  const b = KAUF._board[g.board || "esp32dev"];
  if (b) add(...b);
  (g.teile || []).forEach((t) => (KAUF[t.typ] ? KAUF[t.typ](t) : []).forEach((z) => add(...z)));
  if ((g.teile || []).length) KAUF._immer.forEach((z) => add(...z));
  const summe = zeilen.reduce((s, z) => s + z[1] * z[2], 0);
  return { zeilen, summe };
}

const VORGABE = {
  ds18b20: { fuehler: [{ name: "Puffer oben", adresse: "" }, { name: "Puffer unten", adresse: "" }] },
  ultraschall: { us_typ: "a02", einbau_cm: 0, name: "Öltank" },
  pzem: { name: "Heizstab" },
  waerme: { vl_adr: "", rl_adr: "", imp_je_l: 360, name: "Wärmepumpe" },
  druck: { max_bar: 5, teiler: 1.5, min_bar: 1.0, name: "Heizung" },
  thermo: { name: "Abgas" },
  netz230: { name: "Ölbrenner läuft", invert: false },
  leck: { name: "Wassermelder Keller" },
  sml: { name: "Stromzähler" },
  impuls: { name: "Wasserzähler", einheit: "m³", imp_je: 1000 },
  klima: { chip: "bme280", name: "Keller" },
  taster: { name: "Taster" },
  relais: { name: "Relais", invert: false },
  waechter: { adresse: "", miner: "", pumpe: "", invert: false, grenze: 60, wieder: 50, auto: false, fehler_s: 30, offline_min: 0 },
};

const id_ = (s) => String(s || "x").toLowerCase().replace(/ä/g, "ae").replace(/ö/g, "oe").replace(/ü/g, "ue").replace(/ß/g, "ss").replace(/[^a-z0-9]+/g, "_").replace(/^_|_$/g, "").slice(0, 24) || "x";
const q = (s) => `"${String(s ?? "").replace(/\\/g, "").replace(/"/g, "'")}"`;
/* C++-Fließkommazahl: „160“ → „160.0f“ (160f wäre ungültig) */
const F = (x) => {
  const t = String(Number(x));
  return (/[.e]/.test(t) ? t : t + ".0") + "f";
};
const zahl = (v, d) => (Number.isFinite(Number(v)) && v !== "" && v != null ? Number(v) : d);
const pinYaml = (pin, ind, { pullup = false, invert = false } = {}) =>
  pullup || invert ? `\n${ind}  number: ${pin}${pullup ? `\n${ind}  mode:\n${ind}    input: true\n${ind}    pullup: true` : ""}${invert ? `\n${ind}  inverted: true` : ""}` : ` ${pin}`;

/* C++: Füllhöhe (cm) → Anteil 0..1 je nach Tankform (gleiche Rechnung wie oeltank.py) */
function tankLambda(t) {
  const H = t.form === "tabelle" ? (t.tabelle[t.tabelle.length - 1] || [0])[0] : t.hoehe_cm;
  if (t.form === "zylinder_liegend") return `float r = ${F(H / 2)}; float hh = std::max(0.0f, std::min(${F(H)}, h)); float a = r * r * acosf((r - hh) / r) - (r - hh) * sqrtf(std::max(0.0f, 2 * r * hh - hh * hh)); return a / (3.14159265f * r * r);`;
  if (t.form === "tabelle") {
    const cm = t.tabelle.map((z) => `${F(z[0])}`).join(", ");
    const l = t.tabelle.map((z) => `${F(z[1])}`).join(", ");
    return `static const float cm[] = {${cm}}; static const float l[] = {${l}}; const int n = ${t.tabelle.length}; if (h <= cm[0]) return cm[0] > 0 ? l[0] / l[n - 1] * h / cm[0] : l[0] / l[n - 1]; for (int i = 1; i < n; i++) if (h <= cm[i]) return (l[i - 1] + (l[i] - l[i - 1]) * (h - cm[i - 1]) / (cm[i] - cm[i - 1])) / l[n - 1]; return 1.0f;`;
  }
  return `return std::max(0.0f, std::min(1.0f, h / ${F(H)}));`;
}
function tankVoll(t) {
  if (t.form === "tabelle") return (t.tabelle[t.tabelle.length - 1] || [0, 0])[1];
  if (t.liter_je > 0) return t.liter_je;
  const L = t.laenge_cm;
  const B = t.breite_cm;
  const H = t.hoehe_cm;
  if (t.form === "quader") return (L * B * H) / 1000;
  if (t.form === "zylinder_liegend") return (Math.PI * (H / 2) ** 2 * L) / 1000;
  return (Math.PI * ((B || L) / 2) ** 2 * H) / 1000;
}

/* ------------------------------------------------------------------ ESPHome-Code */
export function espYaml(g, ctx = {}) {
  const board = g.board || "esp32dev";
  const esp8266 = board === "d1_mini";
  const name = String(g.geraet || "hauszentrale-sensoren").toLowerCase().replace(/[^a-z0-9-]/g, "-").replace(/^-+|-+$/g, "").slice(0, 30) || "hauszentrale-sensoren";
  const S = { globals: [], one_wire: [], i2c: [], spi: [], uart: [], modbus: [], sml: [], sensor: [], binary_sensor: [], switch: [], button: [], interval: [], text: [] };
  const warn = [];
  const pins = new Map();
  const nutze = (pin, wer) => {
    if (!pin) return;
    if (pins.has(pin) && pins.get(pin) !== wer) warn.push(`Pin ${pin} wird doppelt benutzt (${pins.get(pin)} und ${wer}).`);
    pins.set(pin, wer);
  };
  const busse = new Map(); // one_wire je Pin
  const bus = (pin) => {
    if (!busse.has(pin)) {
      const bid = `bus_${busse.size + 1}`;
      busse.set(pin, bid);
      S.one_wire.push(`  - platform: gpio\n    pin: ${pin}\n    id: ${bid}`);
      nutze(pin, "1-Wire");
    }
    return busse.get(pin);
  };
  let i2c = null;
  (g.teile || []).forEach((t, i) => {
    const n = i + 1;
    const nm = t.name || TEILE[t.typ]?.n || t.typ;
    if (t.typ === "ds18b20") {
      const b = bus(t.pin || "GPIO4");
      (t.fuehler || []).forEach((f, j) => {
        const adr = String(f.adresse || "").trim();
        S.sensor.push(`  - platform: dallas_temp\n    one_wire_id: ${b}\n    ${adr ? `address: ${adr}` : `index: ${j}`}\n    name: ${q(f.name || `Fühler ${j + 1}`)}\n    update_interval: 30s\n    accuracy_decimals: 1`);
        if (!adr && (t.fuehler || []).length > 1) warn.push(`„${f.name}“ hat noch keine Adresse – nach dem ersten Start im ESPHome-Protokoll ablesen und eintragen, sonst können Fühler vertauscht sein.`);
      });
    } else if (t.typ === "ultraschall") {
      const tank = ctx.tank;
      const k = `us_${n}`;
      if (t.us_typ !== "a02") {
        nutze(t.trig, "Ultraschall Trigger");
        nutze(t.echo, "Ultraschall Echo");
        S.sensor.push(`  - platform: ultrasonic\n    trigger_pin: ${t.trig}\n    echo_pin: ${t.echo}\n    name: ${q(nm + " Abstand")}\n    id: ${k}\n    unit_of_measurement: cm\n    accuracy_decimals: 1\n    update_interval: 60s\n    timeout: 4m\n    filters:\n      - multiply: 100\n      - median:\n          window_size: 9\n          send_every: 1\n          send_first_at: 1`);
        warn.push("JSN-SR04T misst erst ab ca. 25 cm – sitzt der Sensor näher als 25 cm über dem höchsten Ölstand, lieber den A02YYUW nehmen.");
      } else {
        nutze(t.rx, "A02YYUW");
        const u = `uart_us_${n}`;
        S.uart.push(`  - id: ${u}\n    rx_pin: ${t.rx}\n    baud_rate: 9600`);
        S.sensor.push(`  - platform: a02yyuw\n    uart_id: ${u}\n    name: ${q(nm + " Abstand")}\n    id: ${k}\n    unit_of_measurement: cm\n    accuracy_decimals: 1\n    filters:\n      - multiply: 0.1\n      - throttle_average: 60s\n      - median:\n          window_size: 9\n          send_every: 1\n          send_first_at: 1`);
      }
      if (tank) {
        const H = tank.form === "tabelle" ? (tank.tabelle[tank.tabelle.length - 1] || [0])[0] : tank.hoehe_cm;
        const voll = tankVoll(tank) * (tank.anzahl || 1);
        const off = zahl(t.einbau_cm, 0);
        S.sensor.push(`  - platform: template\n    name: ${q(nm + " Füllhöhe")}\n    id: ${k}_h\n    unit_of_measurement: cm\n    accuracy_decimals: 1\n    update_interval: 60s\n    lambda: |-\n      if (std::isnan(id(${k}).state)) return NAN;\n      return std::max(0.0f, std::min(${F(H)}, ${F(H)} - (id(${k}).state - ${F(off)})));`);
        S.sensor.push(`  - platform: template\n    name: ${q(nm + " Liter")}\n    unit_of_measurement: L\n    device_class: volume_storage\n    state_class: measurement\n    accuracy_decimals: 0\n    update_interval: 60s\n    lambda: |-\n      float h = id(${k}_h).state;\n      if (std::isnan(h)) return NAN;\n      auto anteil = [](float h) -> float { ${tankLambda(tank)} };\n      return anteil(h) * ${Math.round(voll)}.0f;`);
        S.sensor.push(`  - platform: template\n    name: ${q(nm + " Füllstand")}\n    unit_of_measurement: "%"\n    accuracy_decimals: 0\n    update_interval: 60s\n    lambda: |-\n      float h = id(${k}_h).state;\n      if (std::isnan(h)) return NAN;\n      auto anteil = [](float h) -> float { ${tankLambda(tank)} };\n      return anteil(h) * 100.0f;`);
      } else warn.push("Ultraschall: Der ESP liefert jetzt nur den Abstand – das reicht: als „Öltank Ultraschall-Abstand“ zuordnen, die Hauszentrale rechnet mit der Tankform (Haushalt › Öl) in Liter. Mit eingetragener Tankform rechnet auch der ESP selbst Liter und %.");
    } else if (t.typ === "sml") {
      nutze(t.rx, "Lesekopf");
      const u = `uart_sml_${n}`;
      S.uart.push(`  - id: ${u}\n    rx_pin: ${t.rx}\n    baud_rate: 9600\n    data_bits: 8\n    parity: NONE\n    stop_bits: 1`);
      S.sml.push(`  - id: sml_${n}\n    uart_id: ${u}`);
      S.sensor.push(`  - platform: sml\n    sml_id: sml_${n}\n    name: ${q(nm + " Bezug")}\n    obis_code: "1-0:1.8.0"\n    unit_of_measurement: kWh\n    accuracy_decimals: 3\n    device_class: energy\n    state_class: total_increasing\n    filters:\n      - multiply: 0.001`);
      S.sensor.push(`  - platform: sml\n    sml_id: sml_${n}\n    name: ${q(nm + " Einspeisung")}\n    obis_code: "1-0:2.8.0"\n    unit_of_measurement: kWh\n    accuracy_decimals: 3\n    device_class: energy\n    state_class: total_increasing\n    filters:\n      - multiply: 0.001`);
      S.sensor.push(`  - platform: sml\n    sml_id: sml_${n}\n    name: ${q(nm + " Leistung")}\n    obis_code: "1-0:16.7.0"\n    unit_of_measurement: W\n    accuracy_decimals: 0\n    device_class: power\n    state_class: measurement`);
    } else if (t.typ === "impuls") {
      nutze(t.pin, nm);
      const imp = Math.max(0.001, zahl(t.imp_je, 1000));
      const e = t.einheit || "m³";
      const dc = /m³|l/i.test(e) ? (/gas/i.test(nm) ? "gas" : "water") : "energy";
      S.sensor.push(`  - platform: pulse_meter\n    pin:${pinYaml(t.pin, "    ", { pullup: true, invert: true })}\n    name: ${q(nm + " Durchfluss")}\n    unit_of_measurement: ${q(e + "/h")}\n    internal_filter: 100ms\n    accuracy_decimals: 3\n    filters:\n      - multiply: ${(60 / imp).toPrecision(6)}\n    total:\n      name: ${q(nm)}\n      unit_of_measurement: ${q(e)}\n      device_class: ${dc}\n      state_class: total_increasing\n      accuracy_decimals: 3\n      filters:\n        - multiply: ${(1 / imp).toPrecision(6)}`);
    } else if (t.typ === "klima") {
      if (!i2c) {
        i2c = { sda: t.sda, scl: t.scl };
        nutze(t.sda, "I²C SDA");
        nutze(t.scl, "I²C SCL");
        S.i2c.push(`  sda: ${t.sda}\n  scl: ${t.scl}`);
      }
      const chip = t.chip || "bme280";
      if (chip === "bme280") S.sensor.push(`  - platform: bme280_i2c\n    address: 0x76\n    temperature:\n      name: ${q(nm + " Temperatur")}\n    humidity:\n      name: ${q(nm + " Luftfeuchte")}\n    pressure:\n      name: ${q(nm + " Luftdruck")}\n    update_interval: 60s`);
      else if (chip === "sht3x") S.sensor.push(`  - platform: sht3xd\n    address: 0x44\n    temperature:\n      name: ${q(nm + " Temperatur")}\n    humidity:\n      name: ${q(nm + " Luftfeuchte")}\n    update_interval: 60s`);
      else S.sensor.push(`  - platform: aht10\n    variant: AHT20\n    temperature:\n      name: ${q(nm + " Temperatur")}\n    humidity:\n      name: ${q(nm + " Luftfeuchte")}\n    update_interval: 60s`);
    } else if (t.typ === "taster") {
      nutze(t.pin, nm);
      S.binary_sensor.push(`  - platform: gpio\n    pin:${pinYaml(t.pin, "    ", { pullup: true, invert: true })}\n    name: ${q(nm)}\n    filters:\n      - delayed_on_off: 50ms`);
    } else if (t.typ === "relais") {
      nutze(t.pin, nm);
      S.switch.push(`  - platform: gpio\n    pin:${pinYaml(t.pin, "    ", { invert: !!t.invert })}\n    name: ${q(nm)}\n    restore_mode: ALWAYS_OFF`);
    } else if (t.typ === "pzem") {
      nutze(t.rx, "PZEM RX");
      nutze(t.tx, "PZEM TX");
      const u = `uart_pzem_${n}`;
      S.uart.push(`  - id: ${u}\n    rx_pin: ${t.rx}\n    tx_pin: ${t.tx}\n    baud_rate: 9600\n    stop_bits: 1`);
      S.modbus.push(`  - id: modbus_${n}\n    uart_id: ${u}`);
      S.sensor.push(`  - platform: pzemac\n    modbus_id: modbus_${n}\n    update_interval: 10s\n    power:\n      name: ${q(nm + " Leistung")}\n    energy:\n      name: ${q(nm + " Energie")}\n      filters:\n        - multiply: 0.001\n      unit_of_measurement: kWh\n      device_class: energy\n      state_class: total_increasing\n    voltage:\n      name: ${q(nm + " Spannung")}\n    current:\n      name: ${q(nm + " Strom")}`);
      if (S.modbus.length > 1) warn.push("Mehrere PZEM an einem Bus brauchen verschiedene Adressen – einfacher: je PZEM eigene RX/TX-Pins.");
    } else if (t.typ === "waerme") {
      const b = bus(t.pin || "GPIO4");
      nutze(t.fluss, "Durchfluss");
      const k = `wm_${n}`;
      const adr = (a, j) => (String(a || "").trim() ? `address: ${String(a).trim()}` : `index: ${j}`);
      S.sensor.push(`  - platform: dallas_temp\n    one_wire_id: ${b}\n    ${adr(t.vl_adr, 0)}\n    id: ${k}_vl\n    name: ${q(nm + " Vorlauf")}\n    update_interval: 10s\n    accuracy_decimals: 1`);
      S.sensor.push(`  - platform: dallas_temp\n    one_wire_id: ${b}\n    ${adr(t.rl_adr, 1)}\n    id: ${k}_rl\n    name: ${q(nm + " Rücklauf")}\n    update_interval: 10s\n    accuracy_decimals: 1`);
      const ipl = Math.max(1, zahl(t.imp_je_l, 360));
      S.sensor.push(`  - platform: pulse_meter\n    pin: ${t.fluss}\n    id: ${k}_fluss\n    name: ${q(nm + " Durchfluss")}\n    unit_of_measurement: "l/min"\n    accuracy_decimals: 2\n    internal_filter: 2ms\n    timeout: 30s\n    filters:\n      - multiply: ${(1 / ipl).toPrecision(6)}`);
      S.sensor.push(`  - platform: template\n    id: ${k}_w\n    name: ${q(nm + " Wärmeleistung")}\n    unit_of_measurement: W\n    device_class: power\n    state_class: measurement\n    accuracy_decimals: 0\n    update_interval: 10s\n    lambda: |-\n      float q = id(${k}_fluss).state, vl = id(${k}_vl).state, rl = id(${k}_rl).state;\n      if (std::isnan(q) || std::isnan(vl) || std::isnan(rl) || q < 0.2f) return 0.0f;\n      // Wasser: 4186 J/(kg·K), 1 l ≈ 1 kg  →  W = l/min / 60 × 4186 × ΔT\n      return std::max(0.0f, q / 60.0f * 4186.0f * (vl - rl));`);
      S.sensor.push(`  - platform: integration\n    sensor: ${k}_w\n    name: ${q(nm + " Wärmemenge")}\n    time_unit: h\n    unit_of_measurement: kWh\n    device_class: energy\n    state_class: total_increasing\n    accuracy_decimals: 2\n    restore: true\n    filters:\n      - multiply: 0.001`);
      if (!String(t.vl_adr || "").trim() || !String(t.rl_adr || "").trim()) warn.push("Wärmemengenzähler: Fühler-Adressen eintragen (aus dem ESPHome-Protokoll), sonst können Vor- und Rücklauf vertauscht sein.");
      warn.push("Wärmemengenzähler: Durchflusssensoren liefern 5-V-Impulse – über einen Spannungsteiler (10 k / 20 k) an den ESP. Die Impulse je Liter stehen im Datenblatt (YF-B10 ca. 360).");
    } else if (t.typ === "druck") {
      nutze(t.pin, "Drucksensor");
      const mx = zahl(t.max_bar, 5), tf = zahl(t.teiler, 1.5), mi = zahl(t.min_bar, 1);
      S.sensor.push(`  - platform: adc\n    pin: ${t.pin}\n    id: druck_${n}\n    name: ${q(nm + " Druck")}\n    unit_of_measurement: bar\n    device_class: pressure\n    state_class: measurement\n    accuracy_decimals: 2\n    update_interval: 5s\n${esp8266 ? "" : "    attenuation: 12db\n"}    filters:\n      - multiply: ${F(tf).replace("f", "")}\n      - lambda: return std::max(0.0f, (x - 0.5f) / 4.0f * ${F(mx)});\n      - sliding_window_moving_average:\n          window_size: 12\n          send_every: 6`);
      S.binary_sensor.push(`  - platform: template\n    name: ${q(nm + " Druck zu niedrig")}\n    device_class: problem\n    lambda: return id(druck_${n}).state < ${F(mi)};\n    filters:\n      - delayed_on: 60s`);
      if (esp8266) warn.push("Drucksensor am ESP8266: A0 misst nur bis 1 V (D1 mini bis 3,2 V) – Spannungsteiler anpassen, besser ESP32.");
    } else if (t.typ === "thermo") {
      nutze(t.clk, "SPI CLK");
      nutze(t.miso, "SPI MISO");
      nutze(t.cs, nm + " CS");
      if (!S.spi.length) S.spi.push(`  clk_pin: ${t.clk}\n  miso_pin: ${t.miso}`);
      S.sensor.push(`  - platform: max6675\n    cs_pin: ${t.cs}\n    name: ${q(nm + " Temperatur")}\n    update_interval: 10s`);
    } else if (t.typ === "netz230") {
      nutze(t.pin, nm);
      S.binary_sensor.push(`  - platform: gpio\n    pin:${pinYaml(t.pin, "    ", { pullup: true, invert: !t.invert })}\n    name: ${q(nm)}\n    device_class: running\n    filters:\n      # 50 Hz pulsiert – erst nach 1 s ohne Impuls gilt „aus“\n      - delayed_off: 1s\n      - delayed_on: 200ms`);
    } else if (t.typ === "leck") {
      nutze(t.pin, nm);
      S.binary_sensor.push(`  - platform: gpio\n    pin:${pinYaml(t.pin, "    ", { pullup: true, invert: true })}\n    name: ${q(nm)}\n    device_class: moisture\n    filters:\n      - delayed_on: 2s`);
    } else if (t.typ === "waechter") {
      const b = bus(t.pin || "GPIO4");
      nutze(t.miner, "Wächter Miner-Relais");
      if (t.pumpe) nutze(t.pumpe, "Wächter Pumpen-Relais");
      const gr = zahl(t.grenze, 60);
      const wi = Math.min(gr - 1, zahl(t.wieder, gr - 10));
      const fs = Math.max(5, zahl(t.fehler_s, 30));
      const off = Math.max(0, zahl(t.offline_min, 0));
      const adr = String(t.adresse || "").trim();
      S.globals.push(`  - id: waechter_alarm\n    type: bool\n    restore_value: true\n    initial_value: "false"`);
      S.sensor.push(`  - platform: dallas_temp\n    one_wire_id: ${b}\n    ${adr ? `address: ${adr}` : "index: 0"}\n    id: waechter_temp\n    name: "Wächter Temperatur"\n    update_interval: 5s\n    accuracy_decimals: 1`);
      S.switch.push(`  - platform: gpio\n    id: waechter_miner\n    pin:${pinYaml(t.miner, "    ", { invert: !!t.invert })}\n    internal: true\n    restore_mode: RESTORE_DEFAULT_ON`);
      S.switch.push(`  - platform: template\n    name: "Miner Strom"\n    lambda: return id(waechter_miner).state;\n    turn_on_action:\n      - if:\n          condition:\n            lambda: return !id(waechter_alarm);\n          then:\n            - switch.turn_on: waechter_miner\n    turn_off_action:\n      - switch.turn_off: waechter_miner`);
      if (t.pumpe) S.switch.push(`  - platform: gpio\n    id: waechter_pumpe\n    name: "Pumpe"\n    pin:${pinYaml(t.pumpe, "    ", { invert: !!t.invert })}\n    restore_mode: RESTORE_DEFAULT_ON`);
      S.binary_sensor.push(`  - platform: template\n    name: "Wächter Notaus"\n    device_class: problem\n    lambda: return id(waechter_alarm);`);
      S.button.push(`  - platform: template\n    name: "Wächter zurücksetzen"\n    on_press:\n      - lambda: |-\n          float t = id(waechter_temp).state;\n          if (!std::isnan(t) && t < ${F(wi)}) { id(waechter_alarm) = false; ESP_LOGI("waechter", "freigegeben bei %.1f °C", t); }\n          else ESP_LOGW("waechter", "noch zu warm oder Fühler fehlt – nicht freigegeben");`);
      S.interval.push(`  - interval: 2s\n    then:\n      - lambda: |-\n          static uint32_t fehler_seit = 0;\n          static uint32_t weg_seit = 0;\n          float t = id(waechter_temp).state;\n          uint32_t jetzt = millis();\n          bool fehlt = std::isnan(t);\n          if (fehlt) { if (!fehler_seit) fehler_seit = jetzt; } else { fehler_seit = 0; }\n          const char *grund = nullptr;\n          if (!fehlt && t >= ${F(gr)}) grund = "zu heiß";\n          else if (fehlt && jetzt - fehler_seit > ${fs * 1000}UL) grund = "Fühler liefert nichts";\n${off ? `          if (!api::global_api_server->is_connected()) { if (!weg_seit) weg_seit = jetzt; } else { weg_seit = 0; }\n          if (!grund && weg_seit && jetzt - weg_seit > ${off * 60000}UL) grund = "keine Verbindung zu Home Assistant";\n` : ""}          if (grund && !id(waechter_alarm)) {\n            id(waechter_alarm) = true;\n            ESP_LOGW("waechter", "NOTAUS: %s (%.1f °C)", grund, t);\n          }\n          if (id(waechter_alarm)) {\n            if (id(waechter_miner).state) id(waechter_miner).turn_off();\n${t.pumpe ? "            if (!id(waechter_pumpe).state) id(waechter_pumpe).turn_on();\n" : ""}${t.auto ? `            if (!fehlt && t <= ${F(wi)} && !weg_seit) { id(waechter_alarm) = false; ESP_LOGI("waechter", "automatisch freigegeben"); }\n` : ""}          }`);
      if (!adr) warn.push("Wächter: Fühler-Adresse eintragen, wenn am selben Draht noch andere Fühler hängen.");
    }
  });
  if (esp8266 && S.sml.length) warn.push("Lesekopf am ESP8266: RX-Pin nur D7 (GPIO13) mit Software-UART – besser einen ESP32 nehmen.");
  const plat = esp8266 ? `esp8266:\n  board: d1_mini` : `esp32:\n  board: ${board}\n  framework:\n    type: esp-idf`;
  const teile = [
    `# Hauszentrale – ESP-Sensoren „${String(g.name || name).replace(/\n/g, " ")}“`,
    `esphome:\n  name: ${name}\n  friendly_name: ${q(g.name || name)}`,
    plat,
    `logger:\n\napi:\n\nota:\n  - platform: esphome\n\nwifi:\n  ssid: !secret wifi_ssid\n  password: !secret wifi_password\n  ap: {}\n\ncaptive_portal:`,
    S.globals.length ? `globals:\n${S.globals.join("\n")}` : "",
    S.one_wire.length ? `one_wire:\n${S.one_wire.join("\n")}` : "",
    S.i2c.length ? `i2c:\n${S.i2c[0]}` : "",
    S.spi.length ? `spi:\n${S.spi[0]}` : "",
    S.uart.length ? `uart:\n${S.uart.join("\n")}` : "",
    S.modbus.length ? `modbus:\n${S.modbus.join("\n")}` : "",
    S.sml.length ? `sml:\n${S.sml.join("\n")}` : "",
    S.sensor.length ? `sensor:\n${S.sensor.join("\n")}` : "",
    S.binary_sensor.length ? `binary_sensor:\n${S.binary_sensor.join("\n")}` : "",
    S.switch.length ? `switch:\n${S.switch.join("\n")}` : "",
    S.button.length ? `button:\n${S.button.join("\n")}` : "",
    S.interval.length ? `interval:\n${S.interval.join("\n")}` : "",
  ].filter(Boolean);
  return { yaml: teile.join("\n\n") + "\n", warn };
}

/* ------------------------------------------------------------------ Oberfläche */
export const ESPS_HTML = `
    <section class="card">
      <div class="card-head"><h3>🔧 ESP-Sensoren</h3><span class="badge">Baukasten</span></div>
      <p class="dim small">Fühler, Zähler-Leser, Öltank-Füllstand, Relais und der Sicherheitswächter – zusammenklicken, Code kopieren, im ESPHome Builder einfügen. Die neuen Sensoren erscheinen danach in Home Assistant und lassen sich in der Hauszentrale zuordnen.</p>
      <div class="dsp-tabs" data-k="es-tabs"></div>
      <div data-k="es-body"></div>
    </section>`;

export const ESPS_CSS = `
.es-t { border: 1px solid rgba(127,127,127,.22); border-radius: 12px; padding: 8px 10px; margin-bottom: 8px; display: flex; flex-direction: column; gap: 6px; }
.es-t .kopf { display: flex; gap: 6px; align-items: center; } .es-t .kopf b { flex: 1; font-size: 13.5px; }
.es-t .kopf button { padding: 2px 8px; border-radius: 8px; border: 1px solid var(--divider-color, #ccc); background: transparent; color: var(--primary-text-color); cursor: pointer; }
.es-f { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 6px 8px; font-size: 12px; color: var(--secondary-text-color); }
.es-f label { display: flex; flex-direction: column; gap: 2px; } .es-f label.ck { flex-direction: row; align-items: center; gap: 6px; }
.es-f input, .es-f select, .es-g input, .es-g select { padding: 5px 7px; border-radius: 8px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: var(--primary-text-color); font: inherit; font-size: 13px; min-width: 0; }
.es-fl { display: grid; grid-template-columns: 1fr 1.4fr auto; gap: 4px 6px; grid-column: 1 / -1; align-items: center; }
.es-g { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 8px 12px; font-size: 13px; margin-bottom: 10px; }
.es-g label { display: flex; flex-direction: column; gap: 3px; color: var(--secondary-text-color); }
.es-kauf { margin: 8px 0; font-size: 13px; }
.es-kauf summary { cursor: pointer; }
.es-kt { width: 100%; border-collapse: collapse; margin: 6px 0; }
.es-kt td { padding: 4px 6px; border-bottom: 1px solid rgba(127,127,127,.15); }
.es-kt td:first-child { width: 36px; color: var(--secondary-text-color); } .es-kt td:last-child { text-align: right; white-space: nowrap; }
.es-ideen { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 8px; margin: 8px 0; }
.es-ideen div { background: rgba(127,127,127,.07); border-radius: 12px; padding: 8px 10px; font-size: 12.5px; }
.es-ideen b { display: block; font-size: 13px; margin-bottom: 2px; }
.es-warn { background: rgba(224,161,0,.14); border-radius: 10px; padding: 6px 10px; font-size: 12.5px; margin: 4px 0; }
.es-sicher { background: rgba(229,83,75,.10); border-radius: 10px; padding: 8px 10px; font-size: 12.5px; }
`;

export function installEspSensor(cls, h) {
  const esc = h.escapeHtml;
  const P = cls.prototype;

  P._esLaden = function () {
    if (this._esDirty) return;
    this._es = JSON.parse(JSON.stringify(((this._settings || {}).esp_sensoren || {}).liste || []));
    if (this._esI == null || this._esI >= this._es.length) this._esI = 0;
  };
  P._esCtx = function () {
    const t = (this._settings || {}).oeltank;
    return { tank: t && (t.hoehe_cm > 0 || (t.tabelle || []).length >= 2) ? t : null };
  };

  P._esZeigen = function () {
    this._esEvents();
    this._esLaden();
    this._esRender();
  };

  P._esRender = function () {
    const tabs = this.$("es-tabs");
    const body = this.$("es-body");
    if (!tabs || !body) return;
    const l = this._es || [];
    tabs.innerHTML = l.map((g, i) => `<button class="${i === this._esI ? "sel" : ""}" data-eswahl="${i}">🔧 ${esc(g.name)}</button>`).join("") + `<button data-esneu>＋ ESP</button>${this._esDirty ? ` <span class="dsp-unsaved">● nicht gespeichert</span>` : ""}`;
    const g = l[this._esI];
    const ideen = `<details class="es-kauf" ${g ? "" : "open"}><summary><b>💡 Was kann ich mit einem ESP alles bauen?</b></summary><div class="es-ideen">${Object.entries(TEILE).map(([k, v]) => {
      const e = einkaufsliste({ board: "", teile: [{ typ: k, ...(VORGABE[k] || {}) }] });
      return `<div><b>${esc(v.n)}</b>${esc(WOFUER[k] || "")}<br><span class="dim">Teile ca. ${e.summe.toFixed(0)} € (ohne ESP)</span></div>`;
    }).join("")}</div><p class="dim small">Ein ESP32 kann viele Bausteine gleichzeitig – z. B. Puffer-Fühler, Öltank, Brenner-Erkennung und Anlagendruck in einem Gehäuse im Heizraum.</p></details>`;
    if (!g) {
      body.innerHTML = `<p class="dim">Noch kein ESP angelegt – oben „＋ ESP“.</p>${ideen}`;
      return;
    }
    const std = STD[g.board] || STD.esp32dev;
    const feld = (t, i, [k, label, pinArt]) => {
      const v = t[k] ?? (pinArt ? std[pinArt] : "");
      if (k === "fuehler")
        return `<div class="es-fl"><span>Name</span><span>Adresse (aus dem ESPHome-Protokoll, optional)</span><span></span>${(t.fuehler || []).map((f, j) => `<input data-esfl="${i}:${j}:name" value="${esc(f.name)}"><input data-esfl="${i}:${j}:adresse" value="${esc(f.adresse || "")}" placeholder="0x1c0000031edd2a28"><button class="ghost small" data-esflweg="${i}:${j}">✕</button>`).join("")}<button class="ghost small" data-esflneu="${i}">＋ Fühler</button></div>`;
      if (k === "us_typ") return `<label>${label}<select data-esf="${i}:us_typ">${[["a02", "A02YYUW (UART, ab 3 cm – empfohlen)"], ["jsn", "JSN-SR04T (Trig/Echo, ab ca. 25 cm)"]].map(([a, b]) => `<option value="${a}" ${(v || "jsn") === a ? "selected" : ""}>${b}</option>`).join("")}</select></label>`;
      if (k === "chip") return `<label>${label}<select data-esf="${i}:chip">${[["bme280", "BME280 (Temp., Feuchte, Druck)"], ["sht3x", "SHT30/31"], ["aht20", "AHT20"]].map(([a, b]) => `<option value="${a}" ${v === a ? "selected" : ""}>${b}</option>`).join("")}</select></label>`;
      if (["invert", "auto"].includes(k)) return `<label class="ck"><input type="checkbox" data-esf="${i}:${k}" ${v ? "checked" : ""}> ${label}</label>`;
      return `<label>${label}<input data-esf="${i}:${k}" value="${esc(v)}"></label>`;
    };
    const r = espYaml(g, this._esCtx());
    body.innerHTML = `
      <div class="es-g">
        <label>Name<input data-esg="name" value="${esc(g.name)}"></label>
        <label>Gerätename in ESPHome<input data-esg="geraet" value="${esc(g.geraet)}"></label>
        <label>Board<select data-esg="board">${Object.entries(BOARDS).map(([k, b]) => `<option value="${k}" ${g.board === k ? "selected" : ""}>${esc(b.n)}</option>`).join("")}</select></label>
      </div>
      ${(g.teile || []).map((t, i) => `<div class="es-t"><div class="kopf"><b>${esc(TEILE[t.typ].n)}</b><button data-esauf="${i}">↑</button><button data-esab="${i}">↓</button><button data-esweg="${i}">✕</button></div>
        <div class="es-f">${TEILE[t.typ].f.map((f) => feld(t, i, f)).join("")}</div>
        ${t.typ === "waechter" ? `<div class="es-sicher">⚠️ Der Wächter schaltet den Miner über ein Relais bzw. einen Schütz ab – der Anschluss an 230 V gehört in die Hand einer Elektrofachkraft. Er ersetzt keine Sicherheitseinrichtungen der Anlage (Überdruckventil, STB). Bei Notaus läuft die Pumpe weiter, damit die Wärme abgeführt wird; wieder frei gibt der Knopf „Wächter zurücksetzen“ in Home Assistant, sobald es kühler als die Freigabe-Temperatur ist.</div>` : ""}
        ${WOFUER[t.typ] ? `<p class="dim small">🎯 ${esc(WOFUER[t.typ])}</p>` : ""}
        ${t.typ === "ultraschall" ? `<p class="dim small">Sensor oben in die Messöffnung des Tanks, Schallkopf genau senkrecht aufs Öl, nicht über Rohren oder Rippen. Die Tankform kommt aus Haushalt › Öl. Am einfachsten „${esc((t.name || "Öltank") + " Abstand")}“ als <b>Öltank Ultraschall-Abstand</b> zuordnen – die Hauszentrale nimmt dann einmal am Tag einen ruhigen Wert, rechnet den Verbrauch je Tag und erkennt Tankungen selbst.</p>` : ""}
        ${t.typ === "netz230" ? `<div class="es-sicher">⚠️ 230 V: Das Optokoppler-Modul wird parallel zum Brenner/zur Pumpe angeschlossen – das macht eine Elektrofachkraft. Der ESP bleibt dabei galvanisch getrennt.</div>` : ""}
        ${t.typ === "pzem" ? `<div class="es-sicher">⚠️ Der PZEM wird an 230 V angeschlossen (Spannung) und der Stromwandler um einen Leiter gelegt – Anschluss durch eine Elektrofachkraft. Der PZEM braucht 5 V; seine TX-Leitung ist mit 3,3 V am ESP verträglich.</div>` : ""}
        ${t.typ === "sml" ? `<p class="dim small">Lesekopf (z. B. Hichi, bitShake) magnetisch auf die IR-Schnittstelle. Für die momentane Leistung muss am Zähler oft erst die PIN vom Netzbetreiber eingegeben werden.</p>` : ""}
        ${t.typ === "impuls" ? `<p class="dim small">Gaszähler mit Reed-Kontakt: meist 100 Impulse je m³ (letzte Rolle 0,01). Wasserzähler mit Impulsgeber: oft 1000 je m³. Der Zählerstand beginnt bei 0 – die Hauszentrale rechnet mit Differenzen.</p>` : ""}
      </div>`).join("")}
      ${(() => {
        const e = einkaufsliste(g);
        return e.zeilen.length ? `<details class="es-kauf" open><summary><b>🛒 Einkaufsliste</b> – ca. ${e.summe.toFixed(0)} €</summary><table class="es-kt">${e.zeilen.map(([a, n, p]) => `<tr><td>${n}×</td><td>${esc(a)}</td><td>ca. ${(n * p).toLocaleString("de-DE", { maximumFractionDigits: n * p < 1 ? 2 : 0, minimumFractionDigits: n * p < 1 ? 2 : 0 })} €</td></tr>`).join("")}</table><p class="dim small">Richtpreise (Elektronik-Händler bzw. große Versandhändler), schwanken stark. Arbeiten an 230 V nur durch eine Elektrofachkraft.</p></details>` : "";
      })()}
      <div class="ed-actions static"><select data-esplus><option value="">＋ Baustein hinzufügen …</option>${Object.entries(TEILE).map(([k, v]) => `<option value="${k}">${esc(v.n)}</option>`).join("")}</select></div>
      ${r.warn.map((w) => `<div class="es-warn">⚠️ ${esc(w)}</div>`).join("")}
      <div class="ed-actions static"><button class="primary" data-essave>💾 Speichern</button><button class="ghost" data-escode>Code anzeigen</button><button class="ghost" data-escopy>📋 Kopieren</button><button class="ghost" data-esdl>⬇ Als Datei</button><button class="ghost" data-esloesch>🗑 ESP löschen</button><span class="ed-msg" data-k="es-msg"></span></div>
      <textarea class="dsp-code" data-k="es-code" readonly ${this._esCodeAuf ? "" : "hidden"}>${esc(r.yaml)}</textarea>
      ${ideen}`;
  };

  P._esAendern = function (neuZeichnen = true) {
    this._esDirty = true;
    if (neuZeichnen) this._esRender();
    else {
      const ta = this.$("es-code");
      if (ta && !ta.hidden) ta.value = espYaml(this._es[this._esI], this._esCtx()).yaml;
      const tabs = this.$("es-tabs");
      if (tabs && !tabs.querySelector(".dsp-unsaved")) tabs.insertAdjacentHTML("beforeend", ` <span class="dsp-unsaved">● nicht gespeichert</span>`);
    }
  };

  P._esEvents = function () {
    const root = this.shadowRoot.querySelector('.view[data-view="display"]');
    if (!root || root._esOk) return;
    root._esOk = true;
    const tausch = (a, i, j) => {
      if (j < 0 || j >= a.length) return false;
      [a[i], a[j]] = [a[j], a[i]];
      return true;
    };
    root.addEventListener("click", async (ev) => {
      const t = ev.target;
      const c = (s) => t.closest(s);
      const g = (this._es || [])[this._esI];
      if (c("[data-esneu]")) {
        this._es = this._es || [];
        this._es.push({ name: `ESP ${this._es.length + 1}`, geraet: `hauszentrale-sensoren-${this._es.length + 1}`, board: "esp32dev", teile: [] });
        this._esI = this._es.length - 1;
        return this._esAendern();
      }
      const w = c("[data-eswahl]");
      if (w) {
        this._esI = Number(w.dataset.eswahl);
        return this._esRender();
      }
      if (!g) return;
      const auf = c("[data-esauf]"), ab = c("[data-esab]"), weg = c("[data-esweg]");
      if (auf || ab || weg) {
        const i = Number((auf || ab || weg).dataset[auf ? "esauf" : ab ? "esab" : "esweg"]);
        if (weg) g.teile.splice(i, 1);
        else if (!tausch(g.teile, i, auf ? i - 1 : i + 1)) return;
        return this._esAendern();
      }
      const fn = c("[data-esflneu]");
      if (fn) {
        g.teile[Number(fn.dataset.esflneu)].fuehler.push({ name: `Fühler ${g.teile[Number(fn.dataset.esflneu)].fuehler.length + 1}`, adresse: "" });
        return this._esAendern();
      }
      const fw = c("[data-esflweg]");
      if (fw) {
        const [i, j] = fw.dataset.esflweg.split(":").map(Number);
        g.teile[i].fuehler.splice(j, 1);
        return this._esAendern();
      }
      if (c("[data-esloesch]")) {
        if (!confirm(`„${g.name}“ löschen?`)) return;
        this._es.splice(this._esI, 1);
        this._esI = 0;
        return this._esAendern();
      }
      if (c("[data-essave]")) {
        if (await this._putSettings({ esp_sensoren: { liste: this._es } })) {
          this._esDirty = false;
          this._esLaden();
          this._esRender();
          this.$("es-msg").textContent = "✓ gespeichert";
        }
        return;
      }
      if (c("[data-escode]") || c("[data-escopy]") || c("[data-esdl]")) {
        const y = espYaml(g, this._esCtx()).yaml;
        const ta = this.$("es-code");
        ta.value = y;
        ta.hidden = false;
        this._esCodeAuf = true;
        if (c("[data-escopy]")) {
          try {
            await navigator.clipboard.writeText(y);
            this.$("es-msg").textContent = "Kopiert ✓";
          } catch (e) {
            ta.select();
            this.$("es-msg").textContent = "Bitte markieren und kopieren (Strg+C).";
          }
        }
        if (c("[data-esdl]")) {
          const a = document.createElement("a");
          a.href = URL.createObjectURL(new Blob([y], { type: "text/yaml" }));
          a.download = `${g.geraet || "sensoren"}.yaml`;
          a.click();
          setTimeout(() => URL.revokeObjectURL(a.href), 2000);
        }
      }
    });
    root.addEventListener("input", (ev) => {
      const t = ev.target;
      const g = (this._es || [])[this._esI];
      if (!g) return;
      if (t.dataset.esg && t.tagName === "INPUT") {
        g[t.dataset.esg] = t.value;
        return this._esAendern(false);
      }
      if (t.dataset.esf && t.type !== "checkbox" && t.tagName === "INPUT") {
        const [i, k] = t.dataset.esf.split(":");
        g.teile[Number(i)][k] = ["trig", "echo", "rx", "tx", "pin", "sda", "scl", "miner", "pumpe", "fluss", "clk", "miso", "cs"].includes(k) ? t.value.trim().toUpperCase() : t.value;
        return this._esAendern(false);
      }
      if (t.dataset.esfl) {
        const [i, j, k] = t.dataset.esfl.split(":");
        g.teile[Number(i)].fuehler[Number(j)][k] = t.value.trim();
        return this._esAendern(false);
      }
    });
    root.addEventListener("change", (ev) => {
      const t = ev.target;
      const g = (this._es || [])[this._esI];
      if (!g) return;
      if (t.dataset.esplus != null && t.value) {
        const std = STD[g.board] || STD.esp32dev;
        const neu = { typ: t.value, ...JSON.parse(JSON.stringify(VORGABE[t.value])) };
        TEILE[t.value].f.forEach(([k, , pinArt]) => {
          if (pinArt && !neu[k]) neu[k] = std[pinArt];
        });
        if (t.value === "waechter" && !neu.pumpe) neu.pumpe = "";
        g.teile.push(neu);
        return this._esAendern();
      }
      if (t.dataset.esg && t.tagName === "SELECT") {
        g[t.dataset.esg] = t.value;
        return this._esAendern();
      }
      if (t.dataset.esf && (t.type === "checkbox" || t.tagName === "SELECT")) {
        const [i, k] = t.dataset.esf.split(":");
        g.teile[Number(i)][k] = t.type === "checkbox" ? t.checked : t.value;
        return this._esAendern(false);
      }
    });
  };
}
