/* Hauszentrale – Räume & Thermostate, Wetter & Müll, Sats-Spardose, Kaufberater, ESPHome-Generator, Erklärmodus */

export const HAUS_NAV = `<button data-view="raeume">🌡️ Räume</button><button data-view="zuhause">⛅ Wetter & Müll</button>`;

const TAGE = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"];

/* WMO-Wettercodes → Symbol (Tag/Nacht) und Text */
const WMO = {
  0: ["☀️", "🌙", "Klar"], 1: ["🌤️", "🌙", "Überwiegend klar"], 2: ["⛅", "☁️", "Teils bewölkt"], 3: ["☁️", "☁️", "Bedeckt"],
  45: ["🌫️", "🌫️", "Nebel"], 48: ["🌫️", "🌫️", "Reifnebel"], 51: ["🌦️", "🌧️", "Leichter Niesel"], 53: ["🌦️", "🌧️", "Niesel"], 55: ["🌧️", "🌧️", "Starker Niesel"],
  56: ["🌧️", "🌧️", "Gefrierender Niesel"], 57: ["🌧️", "🌧️", "Gefrierender Niesel"], 61: ["🌦️", "🌧️", "Leichter Regen"], 63: ["🌧️", "🌧️", "Regen"], 65: ["🌧️", "🌧️", "Starker Regen"],
  66: ["🌧️", "🌧️", "Gefrierender Regen"], 67: ["🌧️", "🌧️", "Gefrierender Regen"], 71: ["🌨️", "🌨️", "Leichter Schnee"], 73: ["🌨️", "🌨️", "Schnee"], 75: ["❄️", "❄️", "Starker Schnee"],
  77: ["🌨️", "🌨️", "Schneegriesel"], 80: ["🌦️", "🌧️", "Regenschauer"], 81: ["🌧️", "🌧️", "Regenschauer"], 82: ["⛈️", "⛈️", "Heftige Schauer"],
  85: ["🌨️", "🌨️", "Schneeschauer"], 86: ["❄️", "❄️", "Schneeschauer"], 95: ["⛈️", "⛈️", "Gewitter"], 96: ["⛈️", "⛈️", "Gewitter mit Hagel"], 99: ["⛈️", "⛈️", "Gewitter mit Hagel"],
};
export const wmo = (c, tag = 1) => {
  const w = WMO[c] || ["🌡️", "🌡️", "–"];
  return { icon: tag ? w[0] : w[1], text: w[2] };
};

/* Erklärmodus: Begriffe in einfachen Worten */
export const GLOSSAR = {
  "Sweet Spot": "Die Leistung, bei der dein Miner am wenigsten Strom je Terahash braucht (beste J/TH). Läuft er darüber, wird jede zusätzliche Kilowattstunde teurer.",
  "J/TH": "Joule je Terahash – wie viel Energie der Miner für eine Billion Rechenversuche braucht. Kleiner ist besser.",
  "Hashrate": "Rechenleistung des Miners: wie viele Versuche je Sekunde, einen Bitcoin-Block zu finden (TH/s = Billionen je Sekunde).",
  "Difficulty": "Schwierigkeit im Bitcoin-Netz. Je höher, desto mehr Versuche braucht es im Schnitt für einen Block. Die „beste Difficulty“ deines Miners ist sein bisher bester Versuch.",
  "Hashprice": "Was ein Terahash Rechenleistung pro Tag ungefähr einbringt – hängt von Bitcoin-Kurs, Difficulty und Gebühren ab.",
  "Solo-Mining": "Der Miner sucht ganz allein einen Block. Meistens bekommt er nichts – findet er aber einen, gehört die ganze Belohnung (gerade gut 3 BTC) dir. Wie Lotto.",
  "Pool": "Viele Miner rechnen zusammen und teilen die Belohnung. Kleine, aber regelmäßige Erträge.",
  "Hysterese": "Abstand zwischen Ein- und Ausschalten, damit nichts ständig hin- und herschaltet. Beispiel: aus bei 55 °C, wieder an erst bei 50 °C.",
  "Spreizung": "Temperaturunterschied zwischen warmem Vorlauf und kühlerem Rücklauf. Zu groß = zu wenig Durchfluss, zu klein = Pumpe zu stark oder kaum Wärmeabnahme.",
  "Vorlauf": "Wasser, das von der Wärmequelle zu den Heizkörpern fließt (das warme).",
  "Rücklauf": "Wasser, das von den Heizkörpern zurückkommt (das kühlere).",
  "Puffer": "Großer Wassertank, der Wärme speichert. Der Miner lädt ihn, die Heizung nimmt sich daraus, wenn sie Wärme braucht.",
  "Heizkurve": "Wie warm das Heizwasser bei einer Außentemperatur sein muss, damit die Räume warm werden. Kälter draußen = wärmerer Vorlauf.",
  "PV-Überschuss": "Solarstrom, der gerade nicht im Haus gebraucht wird und sonst ins Netz ginge.",
  "SG-Ready": "Zwei Schaltkontakte an vielen Wärmepumpen. Damit kann man ihr sagen: „Jetzt ist günstiger Strom da, lauf mehr“ – oder sie sperren.",
  "JAZ": "Jahresarbeitszahl der Wärmepumpe: wie viele kWh Wärme sie aus einer kWh Strom macht (z. B. 3,5).",
  "§14a": "Regel im Energiewirtschaftsgesetz: Der Netzbetreiber darf große Verbraucher (Wärmepumpe, Wallbox) kurz drosseln, dafür gibt es günstigere Netzentgelte.",
  "Dynamischer Tarif": "Strompreis, der sich stündlich nach der Börse richtet (Tibber, aWATTar …). Nachts oder bei viel Wind oft billig.",
  "SOC": "State of Charge – Ladestand des Hausspeichers in Prozent.",
  "Notaus": "Sicherheitsabschaltung: Miner sofort aus, Pumpen an – z. B. wenn das Wasser zu heiß wird oder eine Pumpe ausfällt.",
};

export const HAUS_HTML = `
  <!-- ===================== RÄUME ===================== -->
  <div class="view" data-view="raeume">
    <div class="card-head page-head">
      <h3>Räume</h3>
      <div class="chips r-kopf">
        <label class="chk"><input type="checkbox" data-k="r-aktiv"> Thermostate steuern</label>
        <span class="dim small">Alle:</span><button data-r-alle="auto">📅 Zeitplan</button><button data-r-alle="aus">⏹ Aus</button>
        <button class="primary small" data-k="r-edit">✎ Räume bearbeiten</button>
      </div>
    </div>
    <div class="r-zentral">
      <div class="r-z-box" data-k="r-abw-box">
        <button class="r-abw" data-k="r-abw">🧳 Abwesend</button>
        <select data-k="r-abw-dauer" title="Wie lange?"><option value="0">bis ich zurück bin</option><option value="24">1 Tag</option><option value="72">3 Tage</option><option value="168">1 Woche</option><option value="336">2 Wochen</option></select>
        <span class="dim small" data-k="r-abw-txt"></span>
      </div>
      <div class="r-z-box">
        <span class="dim small">Alle Räume auf</span>
        <input type="number" step="0.5" min="5" max="30" data-k="r-alle-temp" value="21"> °C
        <button data-k="r-alle-set">Setzen</button>
      </div>
      <div class="r-z-box" data-k="r-puffer"></div>
    </div>
    <div class="h-banner" data-k="r-abw-banner" hidden></div>
    <div class="h-banner" data-k="r-spar" hidden></div>
    <div class="h-banner ok" data-k="r-voll" hidden></div>
    <div data-k="r-hinweise"></div>
    <div class="r-grid" data-k="r-grid"></div>
    <div class="grid two">
      <section class="card">
        <div class="card-head"><h3>Gelernte Heizkurve</h3><span class="badge" data-k="hk-badge">–</span></div>
        <div data-k="hk-body"></div>
      </section>
      <section class="card">
        <h3>So lernt die Heizung</h3>
        <p class="dim small">Jeder Raum lernt, wie schnell er warm wird (K/h). Damit beginnt das Aufheizen so früh, dass die Wunschtemperatur pünktlich zum Zeitplan erreicht ist – nicht früher als nötig. Mit Raumsensor wird das Thermostat so nachgestellt, dass es im Raum stimmt (Heizkörper-Fühler messen oft 1–3 K zu viel). Hält jeder Raum sein Soll, merkt sich die Integration die Vorlauftemperatur bei der Außentemperatur – daraus entsteht die Heizkurve. Auf Wunsch stellt sie damit die Puffer-Solltemperatur im Fahrplan ein (⚙ Einstellungen › Räume & Zuhause).</p>
        <p class="dim small">Puffer-Sparbetrieb: Fällt der Puffer unter die eingestellte Temperatur, gehen alle Räume auf die Spartemperatur, bis er wieder warm ist – dann gilt wieder der Zeitplan.</p>
      </section>
    </div>
    <div class="modal" data-k="r-modal" hidden>
      <div class="modal-box r-box">
        <div class="card-head"><h3>Räume bearbeiten</h3><button class="ghost small" data-k="r-m-close">✕</button></div>
        <p class="dim small">Je Raum ein oder mehrere Thermostate (climate.…), optional ein Raumsensor (genauer) und ein Fensterkontakt. Zeitplan: in den Zeitfenstern gilt die eingetragene Temperatur, sonst die Absenkung.</p>
        <div data-k="r-rows"></div>
        <datalist id="r-dl-cl"></datalist><datalist id="r-dl-t"></datalist><datalist id="r-dl-f"></datalist><datalist id="r-dl-h"></datalist><datalist id="r-dl-c"></datalist>
        <div class="ed-actions static"><button class="ghost" data-k="r-add">＋ Raum hinzufügen</button><button class="primary" data-k="r-save">Speichern</button><button class="ghost" data-k="r-cancel">Abbrechen</button><span class="ed-msg" data-k="r-msg"></span></div>
      </div>
    </div>
  </div>

  <!-- ===================== WETTER & MÜLL ===================== -->
  <div class="view" data-view="zuhause">
    <div class="card-head page-head">
      <h3 data-k="w-ort">Wetter</h3>
      <div class="w-such"><input data-k="w-q" placeholder="Ort oder PLZ suchen …"><button class="ghost small" data-k="w-go">🔍</button><button class="ghost small" data-k="w-home" title="Standort von Home Assistant">🏠</button><button class="ghost small" data-k="w-neu" title="neu laden">↻</button></div>
    </div>
    <div data-k="w-treffer"></div>
    <div data-k="w-warn"></div>
    <div class="grid two w-top">
      <section class="card w-jetzt" data-k="w-jetzt"><p class="dim">Wird geladen …</p></section>
      <section class="card" data-k="mu-card">
        <div class="card-head"><h3>🗑️ Müllabfuhr</h3><button class="ghost small" data-k="mu-set">⚙</button></div>
        <div data-k="mu-body"><p class="dim">Wird geladen …</p></div>
        <div class="mu-form" data-k="mu-form" hidden>
          <label>Kalender (leer = automatisch Waste Collection Schedule)<input data-k="mu-kal" placeholder="calendar.abfall"></label>
          <label>oder iCal-Link deiner Gemeinde<input data-k="mu-ical" placeholder="https://…/abfuhrkalender.ics"></label>
          <label class="chk"><input type="checkbox" data-k="mu-push"> Push am Vorabend um <input type="number" min="12" max="23" data-k="mu-uhr" class="mini"> Uhr</label>
          <div class="ed-actions static"><button class="primary small" data-k="mu-save">Speichern</button><span class="ed-msg" data-k="mu-msg"></span></div>
        </div>
      </section>
    </div>
    <section class="card">
      <h3>Nächste 48 Stunden</h3>
      <div class="w-stunden" data-k="w-stunden"></div>
    </section>
    <section class="card">
      <h3>10 Tage</h3>
      <div class="w-tage" data-k="w-tage"></div>
      <p class="dim small">Wetterdaten: Open-Meteo.com (CC BY 4.0) · Warnungen: Deutscher Wetterdienst über Bright Sky</p>
    </section>
  </div>`;

export const SPAR_HTML = `
    <section class="card" data-k="sp-card">
      <div class="card-head"><h3>🐷 Sats-Spardose</h3><button class="ghost small" data-k="sp-set">⚙</button></div>
      <div data-k="sp-body"></div>
      <div class="mu-form" data-k="sp-form" hidden>
        <label>Bitcoin-Adresse(n), nur lesend über mempool.space (mehrere mit Komma)<input data-k="sp-adr" placeholder="bc1q…"></label>
        <label>Sparziel<span class="u"><input type="number" min="0" step="10000" data-k="sp-ziel"> sats</span></label>
        <label class="chk"><input type="checkbox" data-k="sp-push"> Push bei neuen Sats</label>
        <div class="ed-actions static"><button class="primary small" data-k="sp-save">Speichern</button><span class="ed-msg" data-k="sp-msg"></span></div>
      </div>
    </section>`;

export const KB_HTML = `
    <section class="card" data-k="kb-card">
      <div class="card-head"><h3>🧮 Lohnt sich ein Miner bei mir?</h3><span class="badge">Kaufberater</span></div>
      <p class="dim small">Für alle, die noch keinen Miner haben oder einen zweiten überlegen – rechnet nur mit deinen Angaben, ohne Hardware.</p>
      <div class="lo-form kb-form">
        <label>Wohnfläche<span class="u"><input type="number" min="20" step="5" data-kb="flaeche" value="140"> m²</span></label>
        <label>Haus<select data-kb="daemm"><option value="200">Altbau, unsaniert (≈ 200 kWh/m²)</option><option value="140" selected>teilsaniert (≈ 140 kWh/m²)</option><option value="90">gut saniert (≈ 90 kWh/m²)</option><option value="55">Neubau (≈ 55 kWh/m²)</option><option value="25">Passivhaus (≈ 25 kWh/m²)</option></select></label>
        <label>Heizung heute<select data-kb="heiz"><option value="oel">Öl</option><option value="gas">Gas</option><option value="wp">Wärmepumpe</option><option value="pellets">Pellets</option></select></label>
        <label>Preis der Wärme heute<span class="u"><input type="number" min="1" step="0.5" data-kb="waerme_ct" value="13"> ct/kWh</span></label>
        <label>PV-Anlage<span class="u"><input type="number" min="0" step="0.5" data-kb="kwp" value="10"> kWp</span></label>
        <label>Strompreis<span class="u"><input type="number" min="1" step="0.5" data-kb="strom_ct" value="30"> ct/kWh</span></label>
        <label>Einspeisevergütung<span class="u"><input type="number" min="0" step="0.1" data-kb="einsp_ct" value="8"> ct/kWh</span></label>
        <label>Miner<select data-kb="modell"></select></label>
        <label>Kaufpreis<span class="u"><input type="number" min="0" step="50" data-kb="preis" value="3500"> €</span></label>
        <label>Nur mit PV-Überschuss<select data-kb="nur_pv"><option value="0">nein – auch Netzstrom zum Heizen</option><option value="1">ja – nur Sonnenstrom</option></select></label>
      </div>
      <div data-k="kb-body"></div>
    </section>`;

export const ESP_HTML = `
  <section data-stab="check" class="card">
    <div class="card-head"><h3>📟 ESPHome-Display</h3><span class="badge">Generator</span></div>
    <p class="dim small">Fertiger ESPHome-Code für ein kleines Display neben der Heizung: Puffer, Miner, Status und Notaus. In ESPHome als neues Gerät einfügen, WLAN-Daten in secrets.yaml.</p>
    <div class="lo-form esp-form">
      <label>Display<select data-esp="typ"><option value="ssd1306">0,96" OLED SSD1306 (I²C, 128×64)</option><option value="st7789">1,3" TFT ST7789 (SPI, 240×240)</option><option value="ili9341">2,8" TFT ILI9341 (SPI, 320×240)</option></select></label>
      <label>Board<select data-esp="board"><option value="esp32dev">ESP32 DevKit</option><option value="esp32-c3-devkitm-1">ESP32-C3</option><option value="d1_mini">ESP8266 D1 mini</option></select></label>
      <label>Gerätename<input data-esp="name" value="energiezentrale-display"></label>
    </div>
    <div class="ed-actions static"><button class="primary small" data-k="esp-go">Code erzeugen</button><button class="ghost small" data-k="esp-copy">📋 Kopieren</button><span class="ed-msg" data-k="esp-msg"></span></div>
    <textarea class="esp-code" data-k="esp-code" readonly hidden></textarea>
  </section>
  <section data-stab="check" class="card">
    <h3>❓ Begriffe einfach erklärt</h3>
    <div class="gl-list" data-k="gl-list"></div>
  </section>`;

export const HAUS_CSS = `
.r-kopf { display: flex; flex-wrap: wrap; gap: 6px 10px; align-items: center; }
.r-klima { font-size: 12.5px; color: var(--secondary-text-color); margin: 2px 0 4px; } .r-klima .kl-w { color: #e53935; font-weight: 600; } .r-klima .kl-m { color: #f9a825; font-weight: 600; }
.r-zentral { display: flex; flex-wrap: wrap; gap: 10px; margin: 0 0 12px; }
.r-z-box { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; background: var(--card-background-color, #fff); border: 1px solid var(--divider-color, transparent); border-radius: 14px; padding: 8px 12px; }
.r-z-box:empty { display: none; }
.r-z-box input[type=number] { width: 64px; padding: 5px 6px; border-radius: 8px; border: 1px solid var(--divider-color, #ccc); background: transparent; color: var(--primary-text-color); font: inherit; }
.r-z-box select { padding: 5px 6px; border-radius: 8px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: var(--primary-text-color); font: inherit; font-size: 12.5px; }
.r-z-box button { padding: 6px 12px; border-radius: 999px; border: 1px solid var(--divider-color, #ccc); background: transparent; color: var(--primary-text-color); font: inherit; font-size: 13px; cursor: pointer; }
.r-z-box button.r-abw.an { background: #1e88e5; border-color: #1e88e5; color: #fff; font-weight: 700; }
.r-pbar { display: inline-block; width: 90px; height: 8px; border-radius: 4px; background: var(--secondary-background-color, #eee); overflow: hidden; }
.r-pbar i { display: block; height: 100%; background: linear-gradient(90deg, #1e88e5, #ef6c00); }
.h-banner.ok { background: rgba(239,108,0,.12); border-color: rgba(239,108,0,.35); }
.r-kopf button { padding: 5px 11px; border-radius: 999px; border: 1px solid var(--divider-color, #ccc); background: transparent; color: var(--primary-text-color); font: inherit; font-size: 12.5px; cursor: pointer; }
.r-kopf button.primary { background: var(--s21-orange, #f7931a); border-color: var(--s21-orange, #f7931a); color: #fff; }
.r-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 12px; margin-bottom: 14px; }
.r-t { background: var(--card-background-color, #fff); border-radius: 18px; padding: 14px 16px; box-shadow: var(--ha-card-box-shadow, 0 1px 3px rgba(0,0,0,.08)); display: grid; gap: 8px; border: 1px solid var(--divider-color, transparent); }
.r-t.heizt { box-shadow: inset 4px 0 0 var(--s21-orange, #f7931a), var(--ha-card-box-shadow, 0 1px 3px rgba(0,0,0,.08)); }
.r-t.boost { border-color: #e5534b; }
.r-t .k { display: flex; justify-content: space-between; align-items: baseline; gap: 8px; }
.r-t .k b { font-size: 16px; }
.r-t .k small { color: var(--secondary-text-color); font-size: 12px; }
.r-t .t { display: flex; align-items: baseline; gap: 10px; }
.r-t .t .ist { font-size: 34px; font-weight: 700; line-height: 1; }
.r-t .t .soll { font-size: 15px; color: var(--secondary-text-color); }
.r-t .g { font-size: 12.5px; color: var(--secondary-text-color); min-height: 16px; }
.r-t .seg3 { display: flex; gap: 4px; flex-wrap: wrap; }
.r-t .seg3 button, .r-t .pm button { padding: 4px 10px; border-radius: 999px; border: 1px solid var(--divider-color, #ccc); background: transparent; color: var(--primary-text-color); font: inherit; font-size: 12.5px; cursor: pointer; }
.r-t .seg3 button.on { background: var(--s21-orange, #f7931a); border-color: var(--s21-orange, #f7931a); color: #fff; font-weight: 600; }
.r-t .pm { display: flex; align-items: center; gap: 6px; font-size: 13px; }
.r-t .boost-b { background: #e5534b !important; border-color: #e5534b !important; color: #fff !important; }
.r-bar { position: relative; height: 10px; border-radius: 6px; background: var(--secondary-background-color, rgba(127,127,127,.12)); overflow: hidden; }
.r-bar i { position: absolute; top: 0; bottom: 0; background: rgba(247,147,26,.75); }
.r-bar b { position: absolute; top: -2px; bottom: -2px; width: 2px; background: var(--primary-text-color); }
.r-box { max-width: 980px; width: calc(100vw - 32px); }
.r-ed { border: 1px solid var(--divider-color, #ddd); border-radius: 14px; padding: 10px 12px; margin: 8px 0; display: grid; gap: 8px; }
.r-ed .rw { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 8px; }
.r-ed label { display: grid; gap: 3px; font-size: 12.5px; color: var(--secondary-text-color); }
.r-ed .r-chk { display: flex; align-items: flex-start; gap: 5px; font-size: 11.5px; } .r-ed .r-chk input { width: auto; margin: 0; }
.r-ed input, .r-ed select { padding: 6px 8px; border-radius: 8px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: var(--primary-text-color); font: inherit; font-size: 13.5px; }
.r-plan { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; font-size: 13px; }
.r-plan .tg label { display: inline-flex; align-items: center; gap: 2px; margin-right: 4px; color: var(--primary-text-color); }
.r-plan input[type=time] { width: 96px; }
.r-plan input.mini, .mu-form input.mini { width: 64px; }
.r-ed .del { border: 0; background: transparent; cursor: pointer; font-size: 15px; }
.w-such { display: flex; gap: 6px; align-items: center; }
.w-such input { padding: 6px 10px; border-radius: 999px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: var(--primary-text-color); font: inherit; min-width: 220px; }
.w-treffer { display: flex; flex-wrap: wrap; gap: 6px; margin: 0 0 10px; }
.w-treffer button { padding: 6px 12px; border-radius: 999px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: var(--primary-text-color); font: inherit; font-size: 13px; cursor: pointer; }
.w-warn { margin: 0 0 12px; padding: 10px 14px; border-radius: 12px; background: rgba(229,83,75,.1); border: 1px solid #e5534b; font-size: 13.5px; }
.w-warn.minor { background: rgba(253,216,53,.15); border-color: #f9a825; }
.w-warn b { display: block; }
.w-jetzt .w-big { display: flex; align-items: center; gap: 16px; }
.w-jetzt .w-big .w-ic { font-size: 64px; line-height: 1; }
.w-jetzt .w-big .w-tt { font-size: 46px; font-weight: 700; line-height: 1; }
.w-jetzt .facts { display: grid; grid-template-columns: repeat(auto-fit, minmax(120px, 1fr)); gap: 8px 14px; margin-top: 12px; font-size: 13px; }
.w-jetzt .facts span { display: block; color: var(--secondary-text-color); font-size: 12px; }
.w-stunden { overflow-x: auto; }
.w-stunden svg { min-width: 760px; width: 100%; height: auto; }
.w-tage { display: grid; gap: 4px; }
.w-tag { display: grid; grid-template-columns: 70px 36px 1fr 64px 70px 80px; gap: 10px; align-items: center; font-size: 13.5px; padding: 6px 4px; border-bottom: 1px solid var(--divider-color, #eee); }
.w-tag .ic { font-size: 22px; text-align: center; }
.w-tag .rng { position: relative; height: 8px; border-radius: 4px; background: var(--secondary-background-color, rgba(127,127,127,.12)); }
.w-tag .rng i { position: absolute; top: 0; bottom: 0; border-radius: 4px; background: linear-gradient(90deg, #4a90e2, #f7931a, #e5534b); }
.w-tag .mm { color: #1e88e5; }
@media (max-width: 640px) { .w-tag { grid-template-columns: 52px 30px 1fr 56px; } .w-tag .x { display: none; } }
.mu-list { display: grid; gap: 6px; }
.mu-z { display: grid; grid-template-columns: 14px 1fr auto; gap: 10px; align-items: center; padding: 8px 10px; border-radius: 12px; background: var(--secondary-background-color, rgba(127,127,127,.08)); font-size: 14px; }
.mu-z i { width: 14px; height: 14px; border-radius: 50%; display: block; }
.mu-z.bald { outline: 2px solid var(--s21-orange, #f7931a); }
.mu-z small { color: var(--secondary-text-color); }
.mu-form[hidden] { display: none; }
.mu-form { display: grid; gap: 8px; margin-top: 10px; font-size: 13px; }
.mu-form label { display: grid; gap: 4px; }
.mu-form label.chk { display: flex; align-items: center; gap: 6px; }
.mu-form input { padding: 6px 9px; border-radius: 8px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: var(--primary-text-color); font: inherit; }
.sp-big { font-size: 30px; font-weight: 700; }
.sp-bar { height: 12px; border-radius: 6px; background: var(--secondary-background-color, rgba(127,127,127,.12)); overflow: hidden; margin: 8px 0; }
.sp-bar i { display: block; height: 100%; background: linear-gradient(90deg, #f7931a, #fdd835); }
.sp-list { font-size: 13px; display: grid; gap: 3px; }
.kb-form { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 10px; }
.kb-erg { display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 10px; margin-top: 14px; }
.kb-erg div { background: var(--secondary-background-color, rgba(127,127,127,.08)); border-radius: 12px; padding: 10px 12px; }
.kb-erg span { display: block; font-size: 12px; color: var(--secondary-text-color); }
.kb-erg b { font-size: 19px; }
.esp-form { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 10px; }
.esp-code { width: 100%; min-height: 320px; margin-top: 10px; font: 12px/1.4 ui-monospace, monospace; border-radius: 10px; border: 1px solid var(--divider-color, #ccc); background: var(--secondary-background-color, #f6f6f6); color: var(--primary-text-color); padding: 10px; box-sizing: border-box; }
.gl-list { display: grid; gap: 8px; font-size: 13.5px; }
.gl-list b { display: block; }
.info-i { display: inline-flex; align-items: center; justify-content: center; width: 17px; height: 17px; margin-left: 5px; border-radius: 50%; border: 1px solid var(--secondary-text-color); color: var(--secondary-text-color); font-size: 11px; font-weight: 700; cursor: pointer; background: transparent; padding: 0; vertical-align: middle; line-height: 1; }
.info-pop { position: fixed; z-index: 20; max-width: 320px; background: var(--card-background-color, #fff); color: var(--primary-text-color); border: 1px solid var(--divider-color, #ccc); border-radius: 12px; padding: 10px 12px; font-size: 13px; box-shadow: 0 6px 24px rgba(0,0,0,.2); }
.info-pop b { display: block; margin-bottom: 4px; }
`;

/* Felder in den Einstellungen mit Erklärung (Schlüssel → Begriff) */
export const INFO_FELDER = {
  sweet_spot_w: "Sweet Spot", effizienz_aktiv: "Sweet Spot", pool_gebuehr: "Pool", fp_hyst: "Hysterese", ww_hyst: "Hysterese", spreizung_max: "Spreizung",
  r_spar_hyst: "Hysterese", hk_auto: "Heizkurve", wp_sg_aktiv: "SG-Ready", wp_jaz: "JAZ", p14a_aktiv: "§14a", tarif_art: "Dynamischer Tarif",
  speicher_min_soc: "SOC", puffer_liter: "Puffer", km_max_temp: "Solo-Mining", km_rang: "PV-Überschuss", wasser_max: "Notaus",
};

export function installHaus(cls, h) {
  const { fmt, escapeHtml } = h;
  const P = cls.prototype;
  const attrs = (self) => ((self.st("status") || {}).attributes || {});
  const grad = (v, d = 1) => (Number.isFinite(v) ? `${fmt(v, d)} °C` : "–");
  const uhr = (t) => new Date(t).toLocaleTimeString(h.locale(), { hour: "2-digit", minute: "2-digit" });
  const tagName = (d) => new Date(d).toLocaleDateString(h.locale(), { weekday: "short" });
  const datum = (d) => new Date(d).toLocaleDateString(h.locale(), { day: "2-digit", month: "2-digit" });

  /* ===================== Erklärmodus ===================== */
  P._info = function (begriff, anker) {
    const text = GLOSSAR[begriff];
    if (!text) return;
    let pop = this.shadowRoot.querySelector(".info-pop");
    if (!pop) {
      pop = document.createElement("div");
      pop.className = "info-pop";
      this.shadowRoot.appendChild(pop);
      this.shadowRoot.addEventListener("click", (ev) => {
        if (!ev.target.closest(".info-i") && !ev.target.closest(".info-pop")) pop.hidden = true;
      });
    }
    pop.innerHTML = `<b>${escapeHtml(begriff)}</b>${escapeHtml(text)}`;
    pop.hidden = false;
    const r = anker.getBoundingClientRect();
    pop.style.left = `${Math.max(8, Math.min(window.innerWidth - 330, r.left - 10))}px`;
    pop.style.top = `${Math.min(window.innerHeight - 140, r.bottom + 6)}px`;
  };
  P._infoAnbringen = function (root) {
    if (!root) return;
    for (const [key, begriff] of Object.entries(INFO_FELDER)) {
      const inp = root.querySelector(`[data-set="${key}"]`);
      if (!inp) continue;
      const lab = inp.closest("label, .bz-row, .row, div");
      const ziel = lab && (lab.querySelector("span, .lbl") || lab);
      if (!ziel || ziel.querySelector(".info-i")) continue;
      ziel.insertAdjacentHTML("beforeend", `<button type="button" class="info-i" data-info="${escapeHtml(begriff)}">i</button>`);
    }
  };
  P._infoSetup = function () {
    if (this._infoOk) return;
    this._infoOk = true;
    this.shadowRoot.addEventListener("click", (ev) => {
      const b = ev.target.closest(".info-i");
      if (!b) return;
      ev.preventDefault();
      ev.stopPropagation();
      this._info(b.dataset.info, b);
    });
    const gl = this.$("gl-list");
    if (gl) gl.innerHTML = Object.entries(GLOSSAR).map(([k, v]) => `<div><b>${escapeHtml(k)}</b>${escapeHtml(v)}</div>`).join("");
  };

  /* ===================== Räume ===================== */
  P._raeumeWs = async function (data) {
    try {
      const r = await this._hass.callWS({ type: "s21_heizung/raeume", ...data });
      if (r && r.settings) this._settings = { ...this._settings, ...r.settings };
      this._rSig = null;
      this._renderRaeume();
      return r;
    } catch (e) {
      alert(e.message || String(e));
      return null;
    }
  };

  P._raeumeSetup = function () {
    const v = this.shadowRoot.querySelector('.view[data-view="raeume"]');
    if (!v || v._ok) return;
    v._ok = true;
    v.addEventListener("click", async (ev) => {
      const b = ev.target.closest("button");
      if (!b) return;
      const t = b.closest("[data-rid]");
      const rid = t && t.dataset.rid;
      if (b.dataset.rAlle) return this._raeumeWs({ aktion: "alle_modus", modus: b.dataset.rAlle });
      if (b.dataset.rModus) return this._raeumeWs({ aktion: "modus", ziel: rid, modus: b.dataset.rModus });
      if (b.dataset.rPm) {
        const raum = ((this._settings.raeume || {}).liste || []).find((x) => x.id === rid) || {};
        return this._raeumeWs({ aktion: "modus", ziel: rid, modus: "manuell", temp: (Number(raum.manuell) || 21) + Number(b.dataset.rPm) });
      }
      if (b.dataset.rBoost) {
        if (b.dataset.rBoost === "aus") return this._raeumeWs({ aktion: "boost_aus", ziel: rid });
        const sel = t.querySelector("[data-r-bmin]");
        return this._raeumeWs({ aktion: "boost", ziel: rid, minuten: Number(sel ? sel.value : 60), temp: Number((this._settings || {}).r_boost_temp) || 24 });
      }
      if (b.dataset.k === "r-edit") return this._raeumeEdit();
      if (b.dataset.k === "r-abw") {
        const an = !(attrs(this).raeume || {}).abwesend;
        return this._raeumeWs({ aktion: "abwesend", an, stunden: an ? Number(this.$("r-abw-dauer").value) || 0 : 0 });
      }
      if (b.dataset.k === "r-alle-set") {
        const t = Number(this.$("r-alle-temp").value);
        if (!(t >= 5 && t <= 30)) return;
        return this._raeumeWs({ aktion: "alle_modus", modus: "manuell", temp: t });
      }
      if (b.dataset.rDel) return b.closest(".r-ed").remove();
      if (b.dataset.rPlanAdd) {
        b.closest(".r-ed").querySelector(".r-plans").insertAdjacentHTML("beforeend", this._rPlanZeile({ tage: [0, 1, 2, 3, 4], von: "06:00", bis: "22:00", temp: 21 }));
        return;
      }
      if (b.dataset.rPlanDel) return b.closest(".r-plan").remove();
    });
    this.$("r-aktiv").addEventListener("change", async (ev) => {
      await this._putSettings({ raeume_aktiv: ev.target.checked ? 1 : 0 });
      this._rSig = null;
      this._renderRaeume();
    });
    ["r-m-close", "r-cancel"].forEach((k) => this.$(k).addEventListener("click", () => (this.$("r-modal").hidden = true)));
    this.$("r-add").addEventListener("click", () => {
      const rows = this.$("r-rows");
      rows.insertAdjacentHTML("beforeend", this._rZeile({ name: `Raum ${rows.children.length + 1}`, thermostate: [], eco: 18, modus: "auto", manuell: 21, plan: [{ tage: [0, 1, 2, 3, 4], von: "06:00", bis: "22:00", temp: 21 }, { tage: [5, 6], von: "07:00", bis: "23:00", temp: 21 }] }));
    });
    this.$("r-save").addEventListener("click", async () => {
      const liste = [...this.$("r-rows").querySelectorAll(".r-ed")].map((ed) => {
        const g = (k) => (ed.querySelector(`[data-rf="${k}"]`) || {}).value || "";
        return {
          id: ed.dataset.id || "",
          name: g("name").trim(),
          thermostate: g("thermostate").split(/[,\s]+/).map((x) => x.trim()).filter(Boolean),
          sensor: g("sensor").trim(),
          nachfuehren: !!(ed.querySelector("[data-rf-nach]") || {}).checked,
          fenster: g("fenster").trim(),
          feuchte: g("feuchte").trim(),
          co2: g("co2").trim(),
          eco: Number(g("eco")) || 18,
          manuell: Number(ed.dataset.manuell) || 21,
          modus: ed.dataset.modus || "auto",
          plan: [...ed.querySelectorAll(".r-plan")].map((p) => ({
            tage: [...p.querySelectorAll("[data-tag]")].filter((c) => c.checked).map((c) => Number(c.dataset.tag)),
            von: p.querySelector("[data-pv]").value,
            bis: p.querySelector("[data-pb]").value === "00:00" ? "24:00" : p.querySelector("[data-pb]").value,
            temp: Number(p.querySelector("[data-pt]").value) || 21,
          })),
        };
      });
      this.$("r-msg").textContent = "Speichert …";
      const r = await this._raeumeWs({ aktion: "liste", liste });
      if (r) {
        this.$("r-msg").textContent = "";
        this.$("r-modal").hidden = true;
      } else this.$("r-msg").textContent = "Nicht gespeichert.";
    });
  };

  P._rPlanZeile = function (p) {
    return `<div class="r-plan"><span class="tg">${TAGE.map((t, i) => `<label><input type="checkbox" data-tag="${i}" ${p.tage.includes(i) ? "checked" : ""}>${t}</label>`).join("")}</span>
      <input type="time" data-pv value="${escapeHtml(p.von)}"> – <input type="time" data-pb value="${escapeHtml(p.bis === "24:00" ? "00:00" : p.bis)}">
      <input type="number" class="mini" min="5" max="30" step="0.5" data-pt value="${p.temp}"> °C <button class="del" data-r-plan-del="1" title="Zeitfenster löschen">🗑</button></div>`;
  };

  P._rZeile = function (r) {
    const v = (x) => escapeHtml(String(x ?? ""));
    return `<div class="r-ed" data-id="${v(r.id)}" data-modus="${v(r.modus)}" data-manuell="${v(r.manuell)}">
      <div class="rw">
        <label>Name<input data-rf="name" value="${v(r.name)}" maxlength="40"></label>
        <label>Thermostate (mit Komma)<input data-rf="thermostate" list="r-dl-cl" value="${v((r.thermostate || []).join(", "))}" placeholder="climate.wohnzimmer"></label>
        <label>Raumtemperatur-Fühler (separat, optional)<input data-rf="sensor" list="r-dl-t" value="${v(r.sensor)}" placeholder="sensor.wohnzimmer_temperatur">
          <span class="r-chk"><input type="checkbox" data-rf-nach ${r.sensor && r.nachfuehren !== false ? "checked" : ""}><span>Thermostate danach nachführen – aus = nur messen &amp; lernen</span></span></label>
        <label>Fensterkontakte (optional, mit Komma)<input data-rf="fenster" list="r-dl-f" value="${v(r.fenster)}" placeholder="binary_sensor.fenster_bad, binary_sensor.tuer_bad"></label>
        <label>Luftfeuchte (optional)<input data-rf="feuchte" list="r-dl-h" value="${v(r.feuchte)}" placeholder="sensor.bad_luftfeuchte"></label>
        <label>CO₂ (optional)<input data-rf="co2" list="r-dl-c" value="${v(r.co2)}" placeholder="sensor.wohnzimmer_co2"></label>
        <label>Absenkung<span class="u"><input data-rf="eco" type="number" min="5" max="30" step="0.5" value="${v(r.eco)}"> °C</span></label>
      </div>
      <div class="r-plans">${(r.plan || []).map((p) => this._rPlanZeile(p)).join("")}</div>
      <div class="ed-actions static"><button class="ghost small" data-r-plan-add="1">＋ Zeitfenster</button><button class="del" data-r-del="1" title="Raum entfernen">🗑 Raum entfernen</button></div>
    </div>`;
  };

  P._raeumeEdit = function () {
    const st = this._hass.states;
    const ids = Object.keys(st).sort();
    const opt = (f) => ids.filter(f).map((e) => `<option value="${e}">${escapeHtml((st[e].attributes || {}).friendly_name || "")}</option>`).join("");
    this.shadowRoot.querySelector("#r-dl-cl").innerHTML = opt((e) => e.startsWith("climate."));
    this.shadowRoot.querySelector("#r-dl-t").innerHTML = opt((e) => e.startsWith("sensor.") && /°C|°F/.test(String((st[e].attributes || {}).unit_of_measurement || "")));
    this.shadowRoot.querySelector("#r-dl-f").innerHTML = opt((e) => e.startsWith("binary_sensor.") && /window|door|opening|fenster|tuer|tür/i.test(e + String((st[e].attributes || {}).device_class || "")));
    this.shadowRoot.querySelector("#r-dl-h").innerHTML = opt((e) => e.startsWith("sensor.") && ((st[e].attributes || {}).device_class === "humidity" || /feucht|humid/i.test(e)));
    this.shadowRoot.querySelector("#r-dl-c").innerHTML = opt((e) => e.startsWith("sensor.") && ((st[e].attributes || {}).device_class === "carbon_dioxide" || /co2/i.test(e)));
    let liste = ((this._settings || {}).raeume || {}).liste || [];
    if (!liste.length) {
      /* Vorschlag: je Thermostat ein Raum */
      liste = ids.filter((e) => e.startsWith("climate.")).slice(0, 24).map((e) => ({ name: (st[e].attributes || {}).friendly_name || e.slice(8), thermostate: [e], eco: 18, modus: "auto", manuell: 21, plan: [{ tage: [0, 1, 2, 3, 4], von: "06:00", bis: "22:00", temp: 21 }, { tage: [5, 6], von: "07:00", bis: "23:00", temp: 21 }] }));
    }
    this.$("r-rows").innerHTML = liste.map((r) => this._rZeile(r)).join("");
    this.$("r-msg").textContent = liste.length && !(((this._settings || {}).raeume || {}).liste || []).length ? "Vorschlag: ein Raum je gefundenem Thermostat – anpassen und speichern." : "";
    this.$("r-modal").hidden = false;
  };

  P._rKlima = function (k) {
    if (!k) return "";
    const teile = [];
    if (Number.isFinite(k.rh)) teile.push(`💧 ${fmt(k.rh)} %`);
    if (Number.isFinite(k.co2)) teile.push(`<span class="${k.co2 >= 1200 ? "kl-w" : ""}">CO₂ ${fmt(k.co2)} ppm</span>`);
    if (k.schimmel && k.schimmel !== "gering") teile.push(`<span class="kl-${k.schimmel === "hoch" ? "w" : "m"}" title="Feuchte an der kältesten Wandstelle ca. ${fmt(k.wand_rh)} % · Taupunkt ${fmt(k.taupunkt, 1)} °C">🍄 Schimmel ${k.schimmel === "hoch" ? "gefahr" : "beobachten"}</span>`);
    if (k.lueften) teile.push(`<span class="kl-w">🪟 lüften${k.lueften_hilft === false ? " (draußen feuchter – kurz!)" : ""}</span>`);
    return teile.length ? `<div class="r-klima">${teile.join(" · ")}</div>` : "";
  };

  P._rTagesbalken = function (r) {
    const d = new Date();
    const wd = (d.getDay() + 6) % 7;
    const seg = [];
    for (const p of r.plan || []) {
      if (!p.tage.includes(wd)) continue;
      const [vh, vm] = p.von.split(":").map(Number);
      const [bh, bm] = p.bis.split(":").map(Number);
      const a = (vh * 60 + vm) / 14.4;
      let e = (bh * 60 + bm) / 14.4;
      if (e <= a) e = 100;
      seg.push(`<i style="left:${a}%;width:${e - a}%" title="${p.von}–${p.bis} · ${fmt(p.temp, 1)} °C"></i>`);
    }
    const jetzt = (d.getHours() * 60 + d.getMinutes()) / 14.4;
    return `<div class="r-bar">${seg.join("")}<b style="left:${jetzt}%"></b></div>`;
  };

  P._renderRaeume = function () {
    this._raeumeSetup();
    const A = attrs(this).raeume || {};
    const s = this._settings || {};
    const cfg = (s.raeume || {}).liste || [];
    this.$("r-aktiv").checked = !!Number(s.raeume_aktiv);
    const sig = JSON.stringify([A, cfg, s.raeume_aktiv, s.r_voll_aktiv, s.r_voll_pct, s.r_voll_temp, s.r_abwesend_temp, Math.floor(Date.now() / 60000)]);
    if (sig === this._rSig) return;
    this._rSig = sig;
    const abw = !!A.abwesend;
    const ab = this.$("r-abw");
    ab.classList.toggle("an", abw);
    ab.textContent = abw ? "🧳 Abwesend – zurück?" : "🧳 Abwesend";
    this.$("r-abw-dauer").hidden = abw;
    const at = Number(s.r_abwesend_temp) || 16;
    this.$("r-abw-txt").textContent = abw ? (A.abwesend_bis ? `bis ${new Date(A.abwesend_bis * 1000).toLocaleString(this._locale ? this._locale() : "de-DE", { weekday: "short", day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" })}` : "bis du zurück bist") : `alle Räume ${fmt(at, 1)} °C`;
    const abb = this.$("r-abw-banner");
    abb.hidden = !abw;
    abb.textContent = abw ? `🧳 Abwesend – alle Räume halten ${fmt(at, 1)} °C (Fensterkontakt und „Aus“ gelten weiter).` : "";
    const pp = A.puffer_pct;
    this.$("r-puffer").innerHTML = pp == null ? "" : `<span class="dim small">Puffer</span><span class="r-pbar"><i style="width:${Math.max(0, Math.min(100, pp))}%"></i></span><b>${fmt(pp)} %</b>${Number(s.r_voll_aktiv) ? `<span class="dim small">· voll ab ${fmt(Number(s.r_voll_pct) || 90)} %</span>` : ""}`;
    const vb = this.$("r-voll");
    vb.hidden = !A.voll || abw;
    vb.textContent = A.voll ? `🔥 Puffer voll (${fmt(pp)} %) – alle Räume heizen auf mindestens ${fmt(Number(s.r_voll_temp) || 22, 1)} °C${Number(s.r_voll_nur_tag ?? 1) ? " (06–22 Uhr)" : ""}, bis der Puffer unter ${fmt((Number(s.r_voll_pct) || 90) - (Number(s.r_voll_hyst) || 10))} % fällt.` : "";
    const sp = this.$("r-spar");
    sp.hidden = !A.spar;
    sp.textContent = A.spar ? `🛢️ Puffer unter ${fmt(Number(s.r_spar_unter) || 35)} °C – alle Räume heizen nur auf ${fmt(Number(s.r_spar_temp) || 18)} °C, bis der Puffer wieder ${fmt((Number(s.r_spar_unter) || 35) + (Number(s.r_spar_hyst) || 3))} °C hat.` : "";
    this.$("r-hinweise").innerHTML = (A.hinweise || []).map((x) => `<div class="h-warn">💡 ${escapeHtml(x)}</div>`).join("");
    if (!cfg.length) {
      this.$("r-grid").innerHTML = `<section class="card"><p>Noch keine Räume. Mit „Räume bearbeiten“ werden deine Thermostate (climate.…) als Vorschlag übernommen.</p><button class="primary" data-k="r-edit">✎ Räume einrichten</button></section>`;
    } else {
      const live = Object.fromEntries((A.liste || []).map((x) => [x.id, x]));
      this.$("r-grid").innerHTML = cfg
        .map((r) => {
          const l = live[r.id] || {};
          const boost = l.boost_bis && l.boost_bis * 1000 > Date.now();
          const rest = boost ? Math.max(1, Math.round((l.boost_bis * 1000 - Date.now()) / 60000)) : 0;
          const icons = [l.heizt ? "🔥" : "", l.fenster ? "🪟 offen" : "", l.offline ? "📵 offline" : "", Number.isFinite(l.batterie) && l.batterie < 20 ? `🪫 ${fmt(l.batterie)} %` : ""].filter(Boolean).join(" ");
          return `<div class="r-t ${l.heizt ? "heizt" : ""} ${boost ? "boost" : ""}" data-rid="${escapeHtml(r.id)}">
            <div class="k"><b>${escapeHtml(r.name)}</b><small>${icons}</small></div>
            <div class="t"><span class="ist">${Number.isFinite(l.ist) ? fmt(l.ist, 1) : "–"}°</span><span class="soll">→ ${l.soll == null ? "aus" : grad(l.soll)}${Number.isFinite(l.ziel) && l.ziel !== l.soll ? ` <small title="am Thermostat eingestellt (Raumsensor-Korrektur)">(Thermostat ${fmt(l.ziel, 1)})</small>` : ""}</span></div>
            <div class="g">${escapeHtml(l.grund || (Number(s.raeume_aktiv) ? "" : "Steuerung aus – oben einschalten"))}${Number.isFinite(l.rate) ? ` · heizt ${fmt(l.rate, 1)} K/h` : ""}</div>
            ${this._rKlima(l.klima)}
            ${this._rTagesbalken(r)}
            <div class="seg3"><button data-r-modus="auto" class="${r.modus === "auto" ? "on" : ""}">📅 Zeitplan</button><button data-r-modus="manuell" class="${r.modus === "manuell" ? "on" : ""}">✋ ${fmt(r.manuell, 1)} °C</button><button data-r-modus="aus" class="${r.modus === "aus" ? "on" : ""}">⏹ Aus</button></div>
            <div class="pm">${r.modus === "manuell" ? `<button data-r-pm="-0.5">−</button><button data-r-pm="0.5">＋</button>` : ""}
              ${boost ? `<button class="boost-b" data-r-boost="aus">🚀 Boost noch ${rest} min – beenden</button>` : `<button data-r-boost="an">🚀 Boost</button><select data-r-bmin><option value="30">30 min</option><option value="60" selected>1 h</option><option value="120">2 h</option><option value="240">4 h</option></select>`}</div>
          </div>`;
        })
        .join("");
    }
    // Heizkurve
    const hk = A.heizkurve || {};
    const pts = hk.punkte || [];
    this._set("hk-badge", hk.a != null ? `${fmt(pts.length)} Messpunkte` : pts.length ? `lernt – ${fmt(pts.length)} Punkte` : "lernt noch");
    let html;
    if (hk.a == null) {
      html = `<p class="dim">Noch zu wenig Messpunkte. Gemessen wird, wenn alle Räume ihr Soll halten und der Heizkreis läuft – je Außentemperatur ein Punkt (höchstens alle 30 min). Nach einigen Tagen mit unterschiedlichen Temperaturen steht die Kurve.</p>`;
    } else {
      const W = 520, H = 200, L = 36, B = 24;
      const xmin = -15, xmax = 20, ymin = 20, ymax = 75;
      const x = (t) => L + ((t - xmin) / (xmax - xmin)) * (W - L - 8);
      const y = (v) => H - B - ((v - ymin) / (ymax - ymin)) * (H - B - 8);
      const ax = [-10, -5, 0, 5, 10, 15].map((t) => `<text x="${x(t)}" y="${H - 6}" text-anchor="middle" class="axis">${t}°</text><line x1="${x(t)}" x2="${x(t)}" y1="8" y2="${H - B}" class="grid"/>`).join("");
      const ay = [30, 40, 50, 60, 70].map((v) => `<text x="${L - 4}" y="${y(v) + 4}" text-anchor="end" class="axis">${v}</text><line x1="${L}" x2="${W - 8}" y1="${y(v)}" y2="${y(v)}" class="grid"/>`).join("");
      const dots = pts.map((p) => `<circle cx="${x(p[0])}" cy="${y(p[1])}" r="3.5" fill="#f7931a" opacity=".8"/>`).join("");
      const line = `<line x1="${x(xmin)}" y1="${y(hk.a + hk.b * xmin)}" x2="${x(xmax)}" y2="${y(hk.a + hk.b * xmax)}" stroke="#4a90e2" stroke-width="2.5"/>`;
      const au = Number(this.num("aussentemp"));
      html = `<svg viewBox="0 0 ${W} ${H}" class="chart-svg">${ax}${ay}${line}${dots}</svg>
        <p>Vorlauf ≈ <b>${fmt(hk.a, 1)} °C bei 0 °C</b> · <b>+${fmt(Math.abs(hk.b), 1)} K je Grad kälter</b>${hk.puffer_soll ? ` · jetzt nötig: Puffer oben mind. <b>${fmt(hk.puffer_soll, 0)} °C</b>` : ""}${Number.isFinite(au) ? ` (außen ${fmt(au, 1)} °C)` : ""}.</p>
        <p class="dim small">${Number(s.hk_auto) ? "✔ Der Fahrplan nutzt diese Kurve als Puffer-Soll." : "Tipp: Unter ⚙ Einstellungen › Räume & Zuhause „Puffer-Soll nach Heizkurve“ einschalten – dann lädt der Miner nur so warm wie nötig (spart Strom, mehr Effizienz)."}</p>`;
    }
    this.$("hk-body").innerHTML = html;
  };

  /* ===================== Wetter & Müll ===================== */
  P._zuhauseSetup = function () {
    const v = this.shadowRoot.querySelector('.view[data-view="zuhause"]');
    if (!v || v._ok) return;
    v._ok = true;
    const suchen = async () => {
      const q = this.$("w-q").value.trim();
      if (q.length < 2) return;
      try {
        const r = await this._hass.callWS({ type: "s21_heizung/zuhause", aktion: "ort_suchen", q });
        this.$("w-treffer").innerHTML = (r.orte || []).length
          ? `<div class="w-treffer">${r.orte.map((o, i) => `<button data-ort="${i}">📍 ${escapeHtml(o.name)}${o.plz ? " " + escapeHtml(o.plz) : ""} <small class="dim">${escapeHtml(o.region)}</small></button>`).join("")}</div>`
          : `<p class="dim">Nichts gefunden.</p>`;
        this._orte = r.orte || [];
      } catch (e) {
        this.$("w-treffer").textContent = e.message || String(e);
      }
    };
    this.$("w-go").addEventListener("click", suchen);
    this.$("w-q").addEventListener("keydown", (ev) => ev.key === "Enter" && suchen());
    this.$("w-treffer").addEventListener("click", async (ev) => {
      const b = ev.target.closest("[data-ort]");
      if (!b) return;
      const o = this._orte[Number(b.dataset.ort)];
      await this._putSettings({ wetter_ort: `${o.name}${o.region ? ", " + o.region.split(",")[0] : ""}`, wetter_lat: o.lat, wetter_lon: o.lon });
      this.$("w-treffer").innerHTML = "";
      this.$("w-q").value = "";
      this._ladeWetter(true);
    });
    this.$("w-home").addEventListener("click", async () => {
      await this._putSettings({ wetter_ort: "", wetter_lat: 0, wetter_lon: 0 });
      this._ladeWetter(true);
    });
    this.$("w-neu").addEventListener("click", () => {
      this._ladeWetter(true);
      this._ladeMuell(true);
    });
    this.$("mu-set").addEventListener("click", () => {
      const f = this.$("mu-form");
      f.hidden = !f.hidden;
      const s = this._settings || {};
      this.$("mu-kal").value = s.muell_kalender || "";
      this.$("mu-ical").value = s.muell_ical || "";
      this.$("mu-push").checked = !!Number(s.muell_push ?? 1);
      this.$("mu-uhr").value = s.muell_push_uhr || 18;
    });
    this.$("mu-save").addEventListener("click", async () => {
      await this._putSettings({ muell_kalender: this.$("mu-kal").value.trim(), muell_ical: this.$("mu-ical").value.trim(), muell_push: this.$("mu-push").checked ? 1 : 0, muell_push_uhr: Number(this.$("mu-uhr").value) || 18 });
      this.$("mu-form").hidden = true;
      this._ladeMuell(true);
    });
  };

  P._ladeWetter = async function (neu = false) {
    if (this._wLaedt) return;
    if (!neu && this._wetter && Date.now() - this._wetter.at < 10 * 60000) return this._renderWetter();
    this._wLaedt = true;
    try {
      const r = await this._hass.callWS({ type: "s21_heizung/zuhause", aktion: "wetter", neu });
      this._wetter = { ...r, at: Date.now() };
    } catch (e) {
      this._wetter = { fehler: e.message || String(e), at: Date.now() };
    }
    this._wLaedt = false;
    this._renderWetter();
  };

  P._ladeMuell = async function (neu = false) {
    if (!neu && this._muell && Date.now() - this._muell.at < 10 * 60000) return this._renderMuell();
    try {
      const r = await this._hass.callWS({ type: "s21_heizung/zuhause", aktion: "muell", neu });
      this._muell = { ...r, at: Date.now() };
    } catch (e) {
      this._muell = { fehler: e.message || String(e), termine: [], at: Date.now() };
    }
    this._renderMuell();
  };

  P._renderZuhause = function () {
    this._zuhauseSetup();
    this._ladeWetter();
    this._ladeMuell();
  };

  P._renderWetter = function () {
    const W = this._wetter || {};
    const d = W.daten || {};
    this._set("w-ort", `Wetter · ${W.ort || "Zuhause"}`);
    // Warnungen
    const warn = W.warnungen || [];
    this.$("w-warn").innerHTML = warn
      .map((a) => `<div class="w-warn ${["minor"].includes(a.stufe) ? "minor" : ""}"><b>⚠️ ${escapeHtml(a.titel)}</b>${a.von ? `${new Date(a.von).toLocaleString(h.locale(), { weekday: "short", hour: "2-digit", minute: "2-digit" })} – ${a.bis ? new Date(a.bis).toLocaleString(h.locale(), { weekday: "short", hour: "2-digit", minute: "2-digit" }) : "?"}<br>` : ""}${escapeHtml(a.text)}</div>`)
      .join("");
    const c = d.current;
    if (!c) {
      this.$("w-jetzt").innerHTML = `<p class="dim">${escapeHtml(W.fehler || "Wird geladen …")}</p>`;
      return;
    }
    const w = wmo(c.weather_code, c.is_day);
    const dy = d.daily || {};
    const richt = ["N", "NO", "O", "SO", "S", "SW", "W", "NW"][Math.round((c.wind_direction_10m || 0) / 45) % 8];
    this.$("w-jetzt").innerHTML = `<div class="w-big"><span class="w-ic">${w.icon}</span><div><div class="w-tt">${fmt(c.temperature_2m, 1)}°</div><div class="w-tx">${escapeHtml(w.text)} · gefühlt ${fmt(c.apparent_temperature, 0)}°</div><div class="dim">heute ${fmt((dy.temperature_2m_min || [])[0], 0)}° / ${fmt((dy.temperature_2m_max || [])[0], 0)}°</div></div></div>
      <div class="facts">
        <div><span>Wind</span>${fmt(c.wind_speed_10m, 0)} km/h ${richt}${c.wind_gusts_10m ? ` (Böen ${fmt(c.wind_gusts_10m, 0)})` : ""}</div>
        <div><span>Luftfeuchte</span>${fmt(c.relative_humidity_2m, 0)} %</div>
        <div><span>Luftdruck</span>${fmt(c.pressure_msl, 0)} hPa</div>
        <div><span>Regen heute</span>${fmt((dy.precipitation_sum || [])[0], 1)} mm · ${fmt((dy.precipitation_probability_max || [])[0], 0)} %</div>
        <div><span>Sonne</span>🌅 ${dy.sunrise ? uhr(dy.sunrise[0]) : "–"} · 🌇 ${dy.sunset ? uhr(dy.sunset[0]) : "–"}</div>
        <div><span>Sonnenstunden / UV</span>${fmt(((dy.sunshine_duration || [])[0] || 0) / 3600, 1)} h · UV ${fmt((dy.uv_index_max || [])[0], 0)}</div>
      </div>`;
    // 48 h
    const hr = d.hourly || {};
    const t0 = Date.now() - 3600e3;
    const idx = (hr.time || []).map((t, i) => [Date.parse(t), i]).filter(([t]) => t >= t0).slice(0, 48);
    if (idx.length) {
      const temps = idx.map(([, i]) => hr.temperature_2m[i]);
      const tmin = Math.floor(Math.min(...temps) - 1), tmax = Math.ceil(Math.max(...temps) + 1);
      const Wd = 960, Hd = 220, L = 30, T = 34, B = 40;
      const sx = (k) => L + (k / (idx.length - 1)) * (Wd - L - 10);
      const sy = (v) => T + (1 - (v - tmin) / Math.max(1, tmax - tmin)) * (Hd - T - B);
      const pfad = temps.map((v, k) => `${k ? "L" : "M"}${sx(k).toFixed(1)},${sy(v).toFixed(1)}`).join(" ");
      const regen = idx.map(([, i], k) => {
        const mm = hr.precipitation[i] || 0;
        const hgt = Math.min(40, mm * 12);
        return mm > 0 ? `<rect x="${sx(k) - 6}" y="${Hd - B - hgt}" width="12" height="${hgt}" fill="#1e88e5" opacity=".55"/>` : "";
      }).join("");
      const prob = idx.map(([, i], k) => (k % 3 === 0 && hr.precipitation_probability[i] >= 20 ? `<text x="${sx(k)}" y="${Hd - B + 30}" text-anchor="middle" class="axis" fill="#1e88e5">${hr.precipitation_probability[i]}%</text>` : "")).join("");
      const ic = idx.map(([t, i], k) => (k % 3 === 0 ? `<text x="${sx(k)}" y="20" text-anchor="middle" font-size="16">${wmo(hr.weather_code[i], hr.is_day[i]).icon}</text><text x="${sx(k)}" y="${sy(hr.temperature_2m[i]) - 8}" text-anchor="middle" class="axis">${fmt(Math.round(hr.temperature_2m[i]) || 0)}°</text><text x="${sx(k)}" y="${Hd - B + 16}" text-anchor="middle" class="axis">${new Date(t).getHours()}h</text>` : "")).join("");
      const mitternacht = idx.map(([t], k) => (new Date(t).getHours() === 0 ? `<line x1="${sx(k)}" x2="${sx(k)}" y1="26" y2="${Hd - B}" class="grid" stroke-dasharray="4 4"/><text x="${sx(k) + 4}" y="36" class="axis">${tagName(t)}</text>` : "")).join("");
      this.$("w-stunden").innerHTML = `<svg viewBox="0 0 ${Wd} ${Hd}">${mitternacht}${regen}<path d="${pfad}" fill="none" stroke="#f7931a" stroke-width="2.5"/>${ic}${prob}</svg>`;
    }
    // 10 Tage
    const n = (dy.time || []).length;
    if (n) {
      const lo = Math.min(...dy.temperature_2m_min), hi = Math.max(...dy.temperature_2m_max);
      const pos = (v) => ((v - lo) / Math.max(1, hi - lo)) * 100;
      this.$("w-tage").innerHTML = dy.time
        .map((t, i) => `<div class="w-tag"><b>${i === 0 ? "Heute" : tagName(t)} <small class="dim">${datum(t)}</small></b><span class="ic">${wmo(dy.weather_code[i], 1).icon}</span>
          <div class="rng" title="${fmt(dy.temperature_2m_min[i], 0)}° / ${fmt(dy.temperature_2m_max[i], 0)}°"><i style="left:${pos(dy.temperature_2m_min[i])}%;width:${Math.max(3, pos(dy.temperature_2m_max[i]) - pos(dy.temperature_2m_min[i]))}%"></i></div>
          <span>${fmt(Math.round(dy.temperature_2m_min[i]) || 0)}° / <b>${fmt(Math.round(dy.temperature_2m_max[i]) || 0)}°</b></span>
          <span class="mm">${dy.precipitation_sum[i] > 0.1 ? `💧 ${fmt(dy.precipitation_sum[i], 1)} mm` : ""}</span>
          <span class="x dim">💨 ${fmt(dy.wind_speed_10m_max[i], 0)} km/h</span></div>`)
        .join("");
    }
  };

  P._renderMuell = function () {
    const M = this._muell || {};
    const t = M.termine || [];
    const wann = (x) => (x.tage === 0 ? "heute" : x.tage === 1 ? "morgen" : `in ${x.tage} Tagen`);
    this.$("mu-body").innerHTML = t.length
      ? `<div class="mu-list">${t.slice(0, 8).map((x) => `<div class="mu-z ${x.tage <= 1 ? "bald" : ""}"><i style="background:${x.farbe}"></i><span><b>${escapeHtml(x.name)}</b><br><small>${new Date(x.datum).toLocaleDateString(h.locale(), { weekday: "long", day: "2-digit", month: "2-digit" })}</small></span><b>${wann(x)}</b></div>`).join("")}</div><p class="dim small">${escapeHtml(M.quelle || "")}</p>`
      : `<p class="dim">${escapeHtml(M.fehler || "Keine Termine in den nächsten 90 Tagen.")}</p><p class="dim small">Installiere „Waste Collection Schedule“ (HACS) – die Termine kommen dann automatisch. Oder trage über ⚙ den iCal-Link deiner Gemeinde ein (steht meist auf der Abfall-Webseite unter „Kalender exportieren“).</p>`;
  };

  /* ===================== Sats-Spardose ===================== */
  P._spardoseSetup = function () {
    const c = this.$("sp-card");
    if (!c || c._ok) return;
    c._ok = true;
    this.$("sp-set").addEventListener("click", () => {
      const f = this.$("sp-form");
      f.hidden = !f.hidden;
      const s = this._settings || {};
      this.$("sp-adr").value = s.spar_adressen || "";
      this.$("sp-ziel").value = s.spar_ziel_sats || "";
      this.$("sp-push").checked = !!Number(s.spar_push ?? 1);
    });
    this.$("sp-save").addEventListener("click", async () => {
      await this._putSettings({ spar_adressen: this.$("sp-adr").value.trim(), spar_ziel_sats: Number(this.$("sp-ziel").value) || 0, spar_push: this.$("sp-push").checked ? 1 : 0 });
      this.$("sp-form").hidden = true;
      this._ladeSpardose(true);
    });
  };
  P._ladeSpardose = async function (neu = false) {
    if (!neu && this._spar && Date.now() - this._spar.at < 5 * 60000) return this._renderSpardose();
    try {
      const r = await this._hass.callWS({ type: "s21_heizung/zuhause", aktion: "spardose", neu });
      this._spar = { ...r, at: Date.now() };
    } catch (e) {
      this._spar = { fehler: e.message || String(e), at: Date.now() };
    }
    this._renderSpardose();
  };
  P._renderSpardose = function () {
    this._spardoseSetup();
    const S = this._spar || {};
    const body = this.$("sp-body");
    if (!body) return;
    if (!S.adressen) {
      body.innerHTML = `<p class="dim">Trag über ⚙ deine Bitcoin-Adresse ein (z. B. die Auszahlungsadresse vom Pool oder deine Solo-Adresse) – die Spardose zeigt dann Kontostand, neue Eingänge und dein Sparziel. Nur lesend, kein Zugriff auf dein Wallet.</p>`;
      return;
    }
    const eur = this._btc && this._btc.eur ? ((S.sats || 0) / 1e8) * this._btc.eur : NaN;
    const ziel = Number(S.ziel) || 0;
    const pct = ziel ? Math.min(100, ((S.sats || 0) / ziel) * 100) : 0;
    body.innerHTML = `<div class="sp-big">${fmt(S.sats || 0)} sats</div><div class="dim">${Number.isFinite(eur) ? `≈ ${fmt(eur, 2)} €` : ""}${S.unbestaetigt ? ` · ${fmt(S.unbestaetigt)} sats unbestätigt` : ""}</div>
      ${ziel ? `<div class="sp-bar"><i style="width:${pct}%"></i></div><div class="small">${fmt(pct, 1)} % von ${fmt(ziel)} sats${pct < 100 ? ` – noch ${fmt(ziel - (S.sats || 0))}` : " – Ziel erreicht! 🎉"}</div>` : ""}
      ${(S.eingang || []).length ? `<h4>Letzte Eingänge</h4><div class="sp-list">${S.eingang.slice(0, 8).map((x) => `<div>+${fmt(x.sats)} sats <span class="dim">${x.zeit ? new Date(x.zeit * 1000).toLocaleDateString(h.locale()) : "unbestätigt"}</span></div>`).join("")}</div>` : ""}
      ${S.fehler ? `<p class="dim small">${escapeHtml(S.fehler)}</p>` : ""}`;
  };

  /* ===================== Kaufberater ===================== */
  const MODELLE = [
    ["Antminer S21 XP Hydro", 473, 5676, 7500], ["Antminer S21+ Hydro", 395, 5925, 5500], ["Antminer S21 Hydro", 335, 5360, 4500], ["Antminer S19 XP Hydro", 255, 5304, 2500],
    ["Antminer S21", 200, 3500, 3200], ["Avalon Mini 3 (Heizlüfter)", 37.5, 800, 900], ["Avalon Nano 3S", 6, 140, 250], ["Bitaxe Gamma", 1.2, 18, 150],
  ];
  P._kbSetup = function () {
    const c = this.$("kb-card");
    if (!c || c._ok) return;
    c._ok = true;
    const sel = c.querySelector('[data-kb="modell"]');
    sel.innerHTML = MODELLE.map((m, i) => `<option value="${i}" ${i === 2 ? "selected" : ""}>${m[0]} – ${fmt(m[1])} TH/s, ${fmt(m[2])} W</option>`).join("");
    sel.addEventListener("change", () => {
      c.querySelector('[data-kb="preis"]').value = MODELLE[Number(sel.value)][3];
      this._renderKb();
    });
    c.querySelector('[data-kb="heiz"]').addEventListener("change", (ev) => {
      c.querySelector('[data-kb="waerme_ct"]').value = { oel: 13, gas: 12, wp: 10, pellets: 9 }[ev.target.value];
      this._renderKb();
    });
    c.addEventListener("input", () => this._renderKb());
  };
  P._renderKb = function () {
    this._kbSetup();
    const c = this.$("kb-card");
    if (!c) return;
    const g = (k) => Number(c.querySelector(`[data-kb="${k}"]`).value) || 0;
    const m = MODELLE[g("modell")] || MODELLE[2];
    const bedarf = g("flaeche") * g("daemm"); // kWh Wärme/Jahr
    const minerKw = m[2] / 1000;
    const waermeKw = minerKw * 0.95;
    const nurPv = !!g("nur_pv");
    /* PV: ca. 950 kWh/kWp, davon in der Heizzeit (Okt–Apr) ~30 %, als Überschuss nutzbar ~55 % */
    const pvHeiz = g("kwp") * 950 * 0.3 * 0.55;
    const pvSommer = g("kwp") * 950 * 0.7 * 0.5; // Sommer-Überschuss (nur Warmwasser/Kühler)
    const wwBedarf = Math.min(3000, bedarf * 0.15);
    const heizStrom = Math.min(bedarf / 0.95, nurPv ? pvHeiz : bedarf / 0.95);
    const strom = heizStrom + Math.min(pvSommer, wwBedarf / 0.95);
    const ausPv = Math.min(strom, pvHeiz + Math.min(pvSommer, wwBedarf / 0.95));
    const ausNetz = Math.max(0, strom - ausPv);
    const waerme = strom * 0.95;
    const stunden = strom / minerKw;
    let hp = 0.035; // €/TH/Tag
    if (this._btc && this._btc.eur && this._btc.diff) {
      const satsThTag = (86400 * 1e12) / (this._btc.diff * 2 ** 32) * (this._btc.reward || 3.2) * 1e8;
      hp = (satsThTag / 1e8) * this._btc.eur;
    }
    const ertrag = m[1] * (stunden / 24) * hp * 0.97;
    const gespart = waerme * (g("waerme_ct") / 100);
    const kosten = ausNetz * (g("strom_ct") / 100) + ausPv * (g("einsp_ct") / 100);
    const plus = gespart + ertrag - kosten;
    const amort = plus > 0 ? g("preis") / plus : Infinity;
    const deckung = Math.min(100, (waerme / bedarf) * 100);
    const box = (t, v, sub = "") => `<div><span>${t}</span><b>${v}</b>${sub ? `<span>${sub}</span>` : ""}</div>`;
    this.$("kb-body").innerHTML = `<div class="kb-erg">
      ${box("Wärmebedarf Haus", `${fmt(bedarf)} kWh/Jahr`)}
      ${box("Miner liefert", `${fmt(waerme)} kWh Wärme`, `${fmt(deckung)} % deines Bedarfs · ${fmt(stunden)} h Laufzeit`)}
      ${box("Strom dafür", `${fmt(strom)} kWh`, `${fmt(ausPv)} aus PV · ${fmt(ausNetz)} aus dem Netz`)}
      ${box("Heizkosten gespart", `${fmt(gespart)} €/Jahr`)}
      ${box("Bitcoin-Ertrag", `${fmt(ertrag)} €/Jahr`, `Hashprice ≈ ${fmt(hp * 100, 1)} ct je TH/Tag`)}
      ${box("Stromkosten", `${fmt(kosten)} €/Jahr`, "Netz + entgangene Einspeisung")}
      ${box("Unterm Strich", `${plus >= 0 ? "+" : ""}${fmt(plus)} €/Jahr`)}
      ${box("Amortisation", Number.isFinite(amort) ? `${fmt(amort, 1)} Jahre` : "rechnet sich nicht")}
    </div><p class="dim small">Grobe Schätzung mit typischen Annahmen (PV ≈ 950 kWh/kWp, davon im Winter wenig nutzbar; Bitcoin-Kurs und Difficulty von heute, 3 % Pool-Gebühr). Steigende Difficulty und das nächste Halving senken den Ertrag mit der Zeit. ${minerKw > 3 && bedarf < 12000 ? "<b>Hinweis:</b> Für dein Haus ist der Miner eher groß – ein Puffer (≥ 800 l) ist Pflicht, sonst taktet er." : ""}</p>`;
  };

  /* ===================== ESPHome-Generator ===================== */
  P._espSetup = function () {
    const go = this.$("esp-go");
    if (!go || go._ok) return;
    go._ok = true;
    go.addEventListener("click", () => {
      const ta = this.$("esp-code");
      ta.value = this._espYaml();
      ta.hidden = false;
      this.$("esp-msg").textContent = "";
    });
    this.$("esp-copy").addEventListener("click", async () => {
      const ta = this.$("esp-code");
      if (ta.hidden) ta.value = this._espYaml();
      ta.hidden = false;
      try {
        await navigator.clipboard.writeText(ta.value);
        this.$("esp-msg").textContent = "Kopiert ✓";
      } catch (e) {
        ta.select();
        this.$("esp-msg").textContent = "Bitte markieren und kopieren (Strg+C).";
      }
    });
  };
  P._espYaml = function () {
    const q = (k) => this.shadowRoot.querySelector(`[data-esp="${k}"]`).value;
    const typ = q("typ"), board = q("board"), name = (q("name") || "energiezentrale-display").toLowerCase().replace(/[^a-z0-9-]/g, "-");
    const e = (r) => this.id(r) || "";
    const sens = [["po", e("puffer_oben"), "Puffer oben"], ["pu", e("puffer_unten"), "Puffer unten"], ["mw", e("leistung"), "Miner Leistung"], ["wa", e("wasser2") || e("wasser1"), "Wasser Miner"], ["au", e("aussentemp"), "Außen"]].filter((x) => x[1] && x[1].startsWith("sensor."));
    const plat = board.startsWith("esp32") ? `esp32:\n  board: ${board}\n  framework:\n    type: arduino` : `esp8266:\n  board: ${board}`;
    const pins = board === "d1_mini" ? { sda: "D2", scl: "D1", clk: "D5", mosi: "D7", cs: "D8", dc: "D3", rst: "D4" } : board.includes("c3") ? { sda: "GPIO8", scl: "GPIO9", clk: "GPIO4", mosi: "GPIO6", cs: "GPIO7", dc: "GPIO5", rst: "GPIO10" } : { sda: "GPIO21", scl: "GPIO22", clk: "GPIO18", mosi: "GPIO23", cs: "GPIO5", dc: "GPIO16", rst: "GPIO17" };
    const klein = typ === "ssd1306";
    const fonts = klein ? `  - file: "gfonts://Roboto"\n    id: f_s\n    size: 11\n  - file: "gfonts://Roboto@700"\n    id: f_b\n    size: 18` : `  - file: "gfonts://Roboto"\n    id: f_s\n    size: 18\n  - file: "gfonts://Roboto@700"\n    id: f_b\n    size: 40`;
    const hw = klein
      ? `i2c:\n  sda: ${pins.sda}\n  scl: ${pins.scl}\n\ndisplay:\n  - platform: ssd1306_i2c\n    model: "SSD1306 128x64"\n    address: 0x3C\n    update_interval: 5s\n    lambda: |-`
      : `spi:\n  clk_pin: ${pins.clk}\n  mosi_pin: ${pins.mosi}\n\ndisplay:\n  - platform: ${typ === "st7789" ? "mipi_spi\n    model: ST7789V\n    dimensions:\n      width: 240\n      height: 240" : "ili9xxx\n    model: ILI9341\n    rotation: 90"}\n    cs_pin: ${pins.cs}\n    dc_pin: ${pins.dc}\n    reset_pin: ${pins.rst}\n    update_interval: 5s\n    lambda: |-`;
    const st = e("status");
    const zeilen = klein
      ? `      it.printf(0, 0, id(f_b), "%.1f°", id(po).state);\n      it.printf(128, 0, id(f_s), TextAlign::TOP_RIGHT, "unten %.0f°", id(pu).state);\n      it.printf(0, 24, id(f_s), "Miner %.0f W", id(mw).state);\n      it.printf(0, 38, id(f_s), "%s", id(status_txt).state.substr(0, 21).c_str());\n      if (id(status_txt).state.find("NOTAUS") != std::string::npos) it.filled_rectangle(0, 54, 128, 10);`
      : `      auto rot = Color(229, 83, 75); auto org = Color(247, 147, 26);\n      bool notaus = id(status_txt).state.find("NOTAUS") != std::string::npos;\n      it.fill(notaus ? rot : Color::BLACK);\n      it.print(10, 8, id(f_s), org, "Puffer oben");\n      it.printf(10, 30, id(f_b), "%.1f°C", id(po).state);\n      it.printf(10, 80, id(f_s), "unten %.1f°C", id(pu).state);\n      it.printf(10, 110, id(f_s), org, "Miner %.0f W", id(mw).state);\n      it.printf(10, 140, id(f_s), "%s", id(status_txt).state.substr(0, 22).c_str());`;
    return `# Hauszentrale – ESPHome-Display (erzeugt ${new Date().toLocaleDateString(h.locale())})\nesphome:\n  name: ${name}\n  friendly_name: Hauszentrale Display\n\n${plat}\n\nlogger:\napi:\nota:\n  - platform: esphome\nwifi:\n  ssid: !secret wifi_ssid\n  password: !secret wifi_password\n\nfont:\n${fonts}\n\nsensor:\n${sens.map(([id, ent, n]) => `  - platform: homeassistant\n    id: ${id}\n    entity_id: ${ent}\n    internal: true  # ${n}`).join("\n") || "  []"}\n\ntext_sensor:\n  - platform: homeassistant\n    id: status_txt\n    entity_id: ${st || "sensor.s21_heizung_status"}\n    internal: true\n\n${hw}\n${zeilen}\n`;
  };
}
