# 🏠 Hauszentrale für Home Assistant

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://hacs.xyz)
![Lizenz](https://img.shields.io/badge/Lizenz-MIT-green.svg)

**Dein eigener Energiemanager:** Sonne, Hausspeicher, dynamischer Strompreis, Wärmepumpe, E-Auto und Räume – vorausschauend geplant, jede Entscheidung mit Begründung. Dazu Heizung, Licht, Anwesenheit und Kameras auf einer Seite. Und wer einen Bitcoin-Miner hat, heizt mit seiner Abwärme – als Bonus.

Die Hauszentrale läuft in Home Assistant mit eigener Vollbild-Seite – oder als **eigenständige Box** auf einem Raspberry Pi. Speicher (SMA, Huawei, Sungrow, Fox ESS, Marstek, Victron, Fronius, Zendure, Hoymiles …), Shelly, Tasmota und ESPHome spricht sie **direkt** an, Börsenstrompreise holt sie **selbst**. Sie **regelt selbst**, **lernt dein Haus kennen** und zeigt, wo sich Geld sparen lässt. Alles wird **direkt auf der Seite eingestellt** – ohne YAML, ohne Cloud, ohne Abo.

![Übersicht mit Energiefluss](docs/uebersicht.png)

> Die Bilder zeigen den eingebauten Demo-Modus mit Beispieldaten. 🇬🇧 [English README](README.en.md) · 📝 [Alle Änderungen](CHANGELOG.md)

## Für wen?

| Du hast … | Die Hauszentrale … |
|---|---|
| ☀️ **eine PV-Anlage** (auch Balkonkraftwerk) | plant mit eigener PV-Prognose, verteilt den Überschuss klug und zeigt Eigenverbrauch und Autarkie |
| 🔋 **einen Hausspeicher** | lädt ihn in günstigen Stunden aus dem Netz, hebt ihn für teure Stunden auf, regelt Balkonspeicher auf Nulleinspeisung – direkt angebunden |
| 📈 **einen dynamischen Tarif** (Tibber, Octopus, Rabot, Ostrom, aWATTar …) | holt die Börsenpreise selbst, rechnet deinen Aufschlag und das Netzentgelt nach Uhrzeit (§ 14a Modul 3) ein |
| ♨️ **eine Wärmepumpe** | lässt sie bei Sonne und günstigem Strom vorwärmen, sperrt in teuren Stunden (SG-Ready), analysiert Takten, JAZ und COP |
| 🚗 **ein E-Auto** | lädt bis zur Abfahrt in den günstigsten oder sonnigsten Stunden – ohne den Hausspeicher ins Auto zu leeren |
| 🔥 **eine andere Heizung** | regelt Räume mit Zeitplänen, senkt den Vorlauf, findet Fehler im hydraulischen Abgleich |
| 🏠 **ein smartes Zuhause** | bündelt Räume, Licht, Rollläden, Szenen, Anwesenheit, Kameras, Klingel und Notfall-Melder auf einer Seite |
| ⛏️ **Bonus: Bitcoin-Miner** | macht sie zur Heizung oder zum Überschuss-Verbraucher – mit Pumpen-Ablauf, Notaus, Ertrag und Gewinn nach Strom |

Der Einrichtungs-Assistent fragt, was du hast – und nur danach. Alles andere bleibt ausgeblendet.

---

## Was die Hauszentrale kann

### ⚡ Energieplan & direkt verbundene Geräte

- **Energieplan bis 48 Stunden:** Hausspeicher (normal / halten / aus dem Netz laden), Wärmepumpe (anheben / sperren), Räume, E-Auto, Warmwasser und Heizstab – optimiert über Preis, Sonne und gelernten Verbrauch, jede Stunde mit Begründung und Ersparnis
- **Plan gegen Wirklichkeit:** jeden Tag nachgerechnet; der Plan korrigiert Verbrauch und Speicher-Wirkungsgrad selbst
- **Speicher direkt (ohne weitere Integration):** SMA Smart Energy / Sunny Boy Storage, Huawei LUNA2000, Sungrow SH, Fox ESS H3, Marstek Venus, Victron ESS, Fronius GEN24 (SunSpec), Zendure SolarFlow/Hyper (lokale Schnittstelle), Hoymiles MS-A2 (MQTT), Hoymiles HYS/HAS/HYT-Hybrid (S-Miles Cloud) – dazu „eigene Register“ für jedes andere Modbus-Gerät; Verbindungstest und Probelauf prüfen alles vor dem ersten Schalten
- **Mehrere Speicher** (z. B. Zendure + Hoymiles) teilen sich die Arbeit nach Ladestand, Größe und Rangfolge – ohne gegeneinander zu regeln
- **Wallboxen direkt:** go-e, KEBA, Alfen, openWB 2.x, Easee – Ladestrom folgt dem PV-Überschuss, 1/3 Phasen automatisch, Modi PV / Min+PV / Schnell
- **Bidirektionales Laden (V2H, optional V2G):** das E-Auto als zweiter Hausspeicher – Fahrreserve, Abfahrtszeit mit Ziel-Ladestand, Hausspeicher zuerst, Energieplan lädt günstig und hebt den Autoakku für teure Stunden auf; Anbindung über Modbus-Register, MQTT oder HTTP
- **Wärmepumpen direkt über Modbus:** Lambda und iDM bekommen den PV-Überschuss; Stiebel Eltron (ISG) und NIBE S-Serie SG-Ready ohne Relais
- **Notstrom-Reserve bei Unwetter** (amtliche DWD-Warnungen) und **Speicher-Rechner** („Lohnt sich ein größerer Speicher?“ aus deinen echten Messwerten)
- **Anleitungen Schritt für Schritt** für jedes Gerät direkt im Einrichtungs-Assistenten
- **Seite 🔋 Speicher:** Wechselrichter und Batterien als Live-Bild, Steuerung von Hand, Plan der nächsten 24 Stunden und die Einrichtung mit Hersteller-Auswahl, Verbindungstest und Probelauf
- **Shelly, Tasmota, ESPHome direkt:** Zähler, Steckdosen, Relais (z. B. SG-Ready, Heizstab) ohne Umweg
- **Strompreise selbst geholt:** Börse (energy-charts.info, alle wichtigen Zonen Europas), aWATTar oder Tibber (Endpreise), mit Anbieter-Vorlagen und Netzentgelt nach Uhrzeit (§ 14a Modul 3)

### ☀️ PV & Strom

- **⚡ Energieplan – eigener Energiemanager („eigene KI“, lokal):** plant bis zu 48 Stunden voraus, wann der Hausspeicher aus dem Netz lädt, wann er für teure Stunden aufgehoben wird und wann er normal arbeitet. Grundlage sind Strompreis, PV-Prognose und gelernter Verbrauch. Jede Entscheidung steht mit Begründung im Fahrplan, dazu die Ersparnis. Läuft auch ohne Miner.
- **Wärmepumpe und Räume nach Preis und Sonne:** Vorwärmen in günstigen oder sonnigen Stunden, Sperre in teuren Stunden (SG-Ready). Räume auf Wunsch etwas wärmer oder kühler.
- **Jederzeit von Hand:** Speicher laden, halten oder normal, Wärmepumpe anheben oder sperren. Feste Zeitfenster gehen immer vor.
- **Energiefluss live und im Rückblick** (Tag, Woche, Monat, Jahr) – PV, Akku, Netz, Haus, Wärmepumpe, E-Auto, Miner, Einspeisung; auch als Dashboard-Karte
- **Energiemanager:** Reihenfolge der Verbraucher frei wählbar (Akku, E-Auto/Wallbox, Wärmepumpe, Heizstab, Miner …), Einspeisegrenze und Nulleinspeisung, negative Strompreise ausnutzen
- **48-Stunden-Plan** aus PV-Prognose, Strompreis, Wetter und gelerntem Hausverbrauch
- **Dynamischer Strompreis** (Tibber, aWATTar, Nord Pool, EPEX …): in den günstigsten Stunden laden, in teuren nur Sonne
- **Bis zu 3 Hausspeicher** mit Mindest-Ladestand; Vorzeichen der Leistung je Speicher einstellbar
- **Akku-Gesundheit:** gemessene Kapazität, Vollzyklen und Wirkungsgrad je Speicher – mit Vergleich zum Vorjahr
- **PV-Wächter:** Ausfall, schwache Tage, Verschattung zu bestimmten Uhrzeiten, Verschmutzung im Vorjahresvergleich
- **Tarif-Check:** Lohnt ein dynamischer Tarif oder ein eigener Wärmepumpen-Tarif? Mit deinem echten Verbrauch und echten Börsenpreisen nachgerechnet
- **Geräte zur besten Zeit:** Wasch- und Spülmaschine starten, wenn Sonne oder Strom am günstigsten ist – auf Wunsch automatisch per Steckdose
- **Energiekosten-Prognose:** Monat für Monat, hochgerechnet aufs Abrechnungsjahr gegen deine Abschläge – mit Warnung, wenn eine Nachzahlung droht
- **Zählerstände mit Auswertung:** Öl, Gas, Strom, Wärmepumpe, Wasser – Ø je Tag, Monate mit Vorjahr, Hochrechnung, Kosten, bei Heizung je Gradtag
- **Stromfresser-Finder, Tagesbericht, Steuer-Liste**

### ⛏️ Heizen und Überschuss-Mining mit Bitcoin-Minern
- **Wassergekühlte Antminer** (S21/S19 Hydro u. a., Braiins OS, VNish, Bitmain-Firmware) als Heizung – bis zu vier im selben Kühlkreis, mit festem Start-/Stopp-Ablauf der Pumpen
- **Luftgekühlte Miner** und **kleine Miner** (Bitaxe, NerdQAxe – AxeOS) für Überschuss-Mining, mit Profilen Eco/Standard/Turbo und Auto-Tune
- **Modi:** nur PV-Überschuss, PV + Wärmevorrang, nur Wärme; Warmwasser-Vorrang, Kamin-Vorrang, Netzbezug-Grenze, Hausspeicher zuerst
- **Fahrplan heute & morgen** mit Strategien (Regelung, PV, Strombörse, Wärmebedarf, manuell)
- **Ertrag und Gewinn** pro Stunde aus der gemessenen Hashrate – PV-Strom zählt kostenlos; Ziele mit Autopilot, Vergleich mit dem NiceHash-Preis, Solo-Lotto
- **Miner direkt verbinden** (pyasic oder Braiins-API) – ohne Zusatz-Integration
- **Sicherheit:** Notaus bei zu heißem Wasser, Pumpenausfall oder Fühlerfehler, Startsperre, Push mit Knöpfen, Notbetrieb bei Sensor-Ausfall

### 🔥 Heizung & Wärmepumpe
- **Räume & Thermostate:** Zeitpläne je Wochentag, Absenkung, Boost, Fensterkontakt, Abwesenheit; **eigener Raumfühler je Raum** – wahlweise nur zum Messen und Lernen
- **Vorlauf so niedrig wie möglich** – aus Ventilöffnung und erreichtem Komfort, auf Wunsch automatisch
- **Hydraulischer Abgleich** je Raum mit konkretem Hinweis („Ventil 1–2 Stufen höher“)
- **Wärmepumpe:** Takt-Analyse mit Ursache, JAZ 30 Tage/12 Monate, COP gegen Datenblatt, Abtau-Anteil, Puffer überladen bei Sonne, SG-Ready
- **Haus als Wärmespeicher**, **Heizen nach Anwesenheit**, **Fenster offen ohne Kontakt**, **„Lohnt die Nachtabsenkung?“** als echter Test
- **Bericht für den Heizungsbauer:** Temperaturen, wirksame Heizkurve, Takten, JAZ und Abgleich auf ein paar Seiten – zum Ausdrucken
- **Gebäude-Steckbrief:** Heizlast, Heizgrenze, Jahresbedarf, Wärmepreise von Wärmepumpe, Gas, Öl und Pellets im Vergleich
- **Anlagen-Baukasten:** bis 3 Puffer, 3 Heizkreise, Solarthermie, Kamin (z. B. Resol VBus), Ölheizung, Warmwasser
- **Öltank ohne Sensor:** Tankform und Maße eintragen, ab und zu mit dem Zollstock messen – Liter, Verbrauch und Reichweite rechnet die Hauszentrale

![Heizung optimieren](docs/heizopt.png)

### 🧠 Lernt mit & spart
- **Raum-Wärmemodell:** jeder Raum lernt, wie schnell er auskühlt, wie stark die Heizung wärmt und wie viel die Sonne bringt – Vorheizen startet damit auf die Minute
- **Sonnengewinn je Raum** und **Wetter-Vorsteuerung** der Heizkurve
- **Zeitpläne aus der Nutzung** – Vorschläge aus den Bewegungsmeldern mit Ersparnis und „Übernehmen“
- **Warmwasser nach Gewohnheit** – Zapfzeiten lernen, vorher laden, Zirkulationspumpe nur dann
- **Hausverbrauch, Puffer-Abkühlung, Wärmebedarf, Strompreismuster** – alles wird gelernt und fließt in die Planung
- **❓ Warum?** erklärt jede aktuelle Entscheidung in Klartext
- **Eigenes Datenarchiv:** alle wichtigen Werte als CSV je Monat – unabhängig von der Statistik von Home Assistant

### 🛋️ Zuhause & Sicherheit
- **Räume** mit Licht, Steckdosen, Rollläden, Schlössern, Medien und Sensoren – einmal aus Home Assistant übernehmen, danach frei einstellbar
- **Szenen** aus dem jetzigen Zustand, „Alles aus“ je Raum
- **Anwesenheit** über Handys, Haustür und Stromverbrauch: beim Gehen Licht und Geräte aus, Heizung runter; beim Kommen Begrüßungslicht; Urlaub mit Anwesenheits-Simulation
- **Überwachung** mit allen Kameras: Modi aus / nur außen / voll / automatisch, Schnappschuss und Push mit Kamerabild, Ereignis-Liste
- **Türklingel** mit Live-Bild, **Bewegungslicht** je Raum, **Notfall-Melder** (Wasser → Hauptventil zu, Rauch/CO → Licht an, Rollläden hoch, Miner aus), Familien-Push
- **Kalender:** „Urlaub“, „Gäste“, „Homeoffice“ im Kalender – Heizung, Anwesenheit und Warmwasser richten sich danach
- **Kamera-Melder frei wählbar:** je Kamera eigene Melder, Klingel-Taster aus allen Entitäten
- **Notfall-Mappe:** Nummern, Absperrungen, Sicherungen – zum Ausdrucken
- **Wetter & Müll:** DWD-Unwetterwarnungen, Müllkalender mit Erinnerung

![Zuhause](docs/zuhause.png)

### 🧩 Geräte & System

- Geräte und Dienste **direkt in der Hauszentrale hinzufügen** – Shelly, ESPHome, Fritz!Box, Wechselrichter, Tibber, Zigbee … über die Einrichtungs-Assistenten von Home Assistant
- im Netz **gefundene Geräte** mit einem Klick übernehmen, **Zigbee anlernen**, Geräte umbenennen und **Räumen zuordnen**
- **Updates**, Datensicherung und Neustart – und der **Box-Modus**: Hauszentrale als einzige Oberfläche (siehe *Hauszentrale-Box*)

### 🎛️ Ansichten & Displays
- **ESP-Display-Baukasten:** 12 gängige Displays (OLED, TFT, Cheap Yellow Display mit Touch, TTGO T-Display, E-Paper), beliebig viele Seiten, 13 Bausteine, Vorschau mit echten Werten – und fertiger ESPHome-Code zum Kopieren
- **ESP-Sensor-Baukasten:** Temperaturfühler, Öltank per Ultraschall, Stromzähler-Lesekopf, Impulszähler, Raumklima, Relais – und ein **Sicherheitswächter**, der den Miner direkt am ESP abschaltet
- **Menü sortieren und ausblenden** – die Leiste so, wie du sie brauchst
- **Wandansicht** fürs Tablet, hell und dunkel, Handy und Tablet, 5 Sprachen (Deutsch, English, Français, Nederlands, Español)
- **Dashboard-Karten** für Energiefluss, Räume, Müll, Wetter und die Heizung

![ESP-Display-Baukasten](docs/ansichten.png)

---

## Voraussetzungen

- Home Assistant **2024.12** oder neuer
- [HACS](https://hacs.xyz)
- Alles andere ist **optional** – die Hauszentrale nutzt, was schon in Home Assistant ist:
  - **PV & Strom:** Netz-Zähler, PV-Erzeugung, Hausspeicher, PV-Prognose (z. B. Forecast.Solar), Strompreis-Sensor
  - **Heizung:** Thermostate (`climate.*`), Raumfühler, Fensterkontakte, Wärmepumpen-Werte, Puffer- und Warmwasserfühler
  - **Zuhause:** Lichter, Steckdosen, Rollläden, Handys (`person.*`), Türkontakte, Bewegungsmelder, Kameras
  - **Miner:** im selben Netz wie Home Assistant; für wassergekühlte Miner eine schaltbare Pumpe und Temperaturfühler am Wasserkreis
  - **Push:** die Home-Assistant-App aufs Handy

## Installation

1. **HACS → ⋮ → Benutzerdefinierte Repositories**
   URL `https://github.com/chrissi9290/Antminer-Heizung`, Typ **Integration** → Hinzufügen
2. **Hauszentrale** suchen → **Herunterladen**
3. **Home Assistant neu starten**
4. **Einstellungen → Geräte & Dienste → Integration hinzufügen → „Hauszentrale“**
5. In der Seitenleiste erscheint **Hauszentrale**. Beim ersten Öffnen startet der **Einrichtungs-Assistent**.

## Einrichtung

Der Assistent fragt Schritt für Schritt, was du hast (PV, Akku, Wärmepumpe, Miner, Räume …), und schlägt passende Sensoren selbst vor. Danach geht alles auf der Seite unter **⚙️ Einstellungen**:

1. **Funktionen:** abhaken, was du nutzt – der Rest verschwindet aus Menü und Einstellungen.
2. **Sensoren zuordnen:** Entity-ID eintippen oder **🔎 Automatisch suchen**. Rechts siehst du sofort den Wert: grün passt, rot fehlt.
3. **Vorzeichen prüfen:** Netz-Zähler („Überschuss ist negativ“) und je Hausspeicher („Sensor zeigt Laden negativ“).
4. **Räume** einrichten (🌡️ Räume › Räume bearbeiten) und **Zuhause** einmal aus Home Assistant übernehmen.
5. **Miner** (falls vorhanden): Einstellungen › Miner verbinden – IP eintragen oder im Netz suchen.
6. **Push:** Handy wählen, „Testnachricht senden“.
7. Erst unsicher? **„Nur beobachten“** einschalten – die Hauszentrale rechnet und entscheidet, schaltet aber nichts.

Ausprobieren ohne eigene Geräte: **Demo-Modus** im Assistenten.

---

## 📦 Hauszentrale-Box (Raspberry Pi)

Die Hauszentrale kann auch als **eigenständiges Gerät** laufen: ein kleiner Raspberry Pi im Schrank, ein Tablet an der Wand – und man sieht nur die Hauszentrale. Home Assistant arbeitet unsichtbar im Hintergrund und kümmert sich um die Verbindung zu den Geräten.

**Was du brauchst**

- Raspberry Pi 5 (4 GB reichen, 8 GB mit Luft) mit offiziellem Netzteil
- eine **SSD** (z. B. M.2-HAT + 128-GB-SSD) – SD-Karten halten den Dauerbetrieb nicht lange durch
- Netzwerkkabel zum Router
- optional: Zigbee-Stick (z. B. SONOFF ZBDongle-E, Home Assistant Connect ZBT-1) mit USB-Verlängerung
- optional: ein Tablet als Wandanzeige

**Einrichten (ca. 30 Minuten)**

1. **Raspberry Pi Imager** am PC starten → *Gerät:* Raspberry Pi 5 → *Betriebssystem:* „Other specific-purpose OS › Home assistants and home automation › Home Assistant“ → auf die SSD schreiben.
2. SSD an den Pi, Netzwerkkabel, Strom. Nach ein paar Minuten im Browser `http://homeassistant.local:8123` öffnen und das Konto anlegen.
3. **HACS** installieren (Anleitung auf hacs.xyz), dann wie oben unter *Installation* die **Hauszentrale** hinzufügen.
4. In der Hauszentrale den **Einrichtungs-Assistenten** durchlaufen.
5. Seite **🧩 Geräte & System** → **Box-Modus** einschalten. Ab jetzt öffnet sich direkt die Hauszentrale, die Seitenleiste von Home Assistant ist weg.
6. **Speicher, Shelly & Co.** verbindest du am einfachsten im Einrichtungs-Assistenten bzw. unter *Geräte & System › Direkt verbunden*. **Weitere Geräte hinzufügen** geht ab jetzt dort: Neue Geräte im Netz tauchen unter „Gefunden im Netz“ auf, alles andere unter „Gerät / Dienst hinzufügen“ suchen (Shelly, Fritz!Box, Wechselrichter, Tibber …). Zigbee-Geräte unter „Zigbee & Funk“ anlernen.
7. Danach die neuen Werte zuordnen: **⚙️ Einstellungen › Sensoren › 🔎 Automatisch suchen**.

**Tablet an der Wand**

- Home-Assistant-App installieren, mit der Box verbinden – sie öffnet direkt die Hauszentrale.
- Oder im Browser `http://homeassistant.local:8123/s21-heizung` als Startseite bzw. „Zum Startbildschirm hinzufügen“; Vollbild über das ⛶-Symbol oben rechts.
- Tablet dauerhaft am Netzteil: Bildschirm-Zeitlimit hoch, Akku-Schutz (Laden bis 80 %) einschalten, falls vorhanden.

**Gut zu wissen**

- Updates für Home Assistant und die Hauszentrale erscheinen auf der Seite *Geräte & System* und lassen sich dort installieren. Vorher **💾 Datensicherung jetzt** drücken.
- Sicherungen zusätzlich auf einen USB-Stick oder ins Netz legen (in Home Assistant: Einstellungen › System › Sicherungen) – fällt die SSD aus, ist mit einer Sicherung in 20 Minuten alles wieder da.
- Wer doch mal in Home Assistant muss: *Geräte & System › Box-Modus › „Home Assistant kurz einblenden“*.
- Die Hauszentrale als Integration funktioniert weiter wie bisher – der Box-Modus ist nur ein Schalter, kein eigenes System.

---

## Für Fortgeschrittene

### Eigene Entitäten

| Entität | Zweck |
|---|---|
| `select.s21_heizung_steuerung` | Automatik / Hand |
| `select.s21_heizung_modus` | Nur PV-Überschuss / PV + Wärmevorrang / Nur Wärme |
| `select.s21_heizung_betriebsart` | Puffer / Kühler |
| `number.s21_heizung_*` | Grenzwerte (Leistung, Puffer, Notaus, Warmwasser …) |
| `sensor.s21_heizung_status` | Was die Regelung gerade tut (Attribute: Phase, Ziel, Grund …) |
| `sensor.s21_heizung_pv_ueberschuss` | PV-Überschuss, positiv |
| `sensor.s21_heizung_miner_leistung` | Leistung aller Miner zusammen |
| `sensor.s21_heizung_ertrag` | Bitcoin-Ertrag in €/h |
| `sensor.s21_heizung_gewinn` | Gewinn in €/h nach Netzstrom |
| `sensor.s21_heizung_waerme` | Wärme vom Miner ins Wasser in kWh – im Energie-Dashboard als Gerät eintragbar |
| `binary_sensor.s21_heizung_heizbedarf` | Heizbedarf des Puffers |
| Dienst `s21_heizung.start` / `s21_heizung.stop` | Start/Stopp mit Pumpen-Ablauf (Handbetrieb) |

Damit lässt sich die Heizung auch in eigenen Automationen, Dashboards oder per Sprache steuern.

### Wie gerechnet wird

- **Wärme:** Sie wird geschätzt aus der Miner-Leistung mal Anteil ins Wasser (Standard 90 %). Mit einem Durchflusssensor wird sie gemessen.
- **Puffer netto:** aus dem Temperaturverlauf, mit 1,163 Wh pro Liter und Kelvin
- **Reicht bis:** aus der gelernten Abkühlrate (K/h) für die aktuelle Außentemperatur; solange noch nichts gelernt ist, aus dem Verlauf der letzten 30 Minuten
- **Bilanz:** aus den Langzeit-Statistiken von Home Assistant. Der Netzanteil zählt nur, wenn Strom bezogen wird. Strom aus dem Hausspeicher zählt als PV.
- **Öl:** Die Brennerlaufzeit kommt aus der Stromaufnahme. Liter = Laufzeit × Düsendurchsatz.
- **Ertrag pro Stunde:** Hashrate × 3600 / (Schwierigkeit × 2³²) × mittlere Blockbelohnung der letzten 144 Blöcke × (1 − Pool-Gebühr) × Kurs. Ein eigener Kurs-Sensor kann eingetragen werden.
- **Gewinn nach Netzstrom:** Ertrag − Netzanteil des Miners × Strompreis. Der Netzanteil ist der Teil der Miner-Leistung, der nicht vom PV-Überschuss gedeckt ist.
- **Bilanz-Bitcoin-Ertrag** (Monate, Auswertung): geschätzt aus Energie und Effizienz, auch für Zeiträume vor Version 1.1.

### Miner-Labor

- **Profile Eco / Normal / Turbo / Auto:** Eco begrenzt auf den Sweet Spot, Turbo erlaubt volle Leistung, Auto wählt selbst (Turbo bei kaltem Puffer und viel PV, Eco nachts und im Kühlerbetrieb). Auch als `select.s21_heizung_profil` für Automationen.
- **Wächter:** Zieht ein Miner Strom, liefert aber keine Hashrate, kommt eine Push-Nachricht. Auf Wunsch startet die Integration ihn neu – erst über den Schalter, danach per `miner.reboot` (IP in den Einstellungen), höchstens 3× in 24 Stunden.
- **Hashboard-Wärmebild:** alle drei Boards mit Temperatur, Hashrate, Frequenz, Spannung und aktiven Chips; ein schwächelndes Board wird markiert und per Push gemeldet.
- **Solo-Lotto:** dein Anteil am Bitcoin-Netz, Chance auf einen eigenen Block pro Tag und Jahr, Hauptgewinn in €. Mit einem Klick auf einen Solo-Pool umstellen und zurück (Braiins-OS+-API), auf Wunsch automatisch an einem festen Wochentag („Lotto-Tag“).
- **Miner direkt · Braiins:** Autotuning-Status, Fehlermeldungen in Klartext mit Hinweis, was zu tun ist, Pools mit bestem Share, Such-LED per Knopf.
- **Teilen-Bild:** erzeugt aus deinen echten Zahlen (Monat, Vormonat oder gesamt) ein Bild zum Teilen – für WhatsApp, Instagram & Co.
- **Erfolge und Rekorde:** Meilensteine (Sats, kWh Wärme, Betriebsstunden, Tage ohne Ölbrenner, Ertrag) mit Push, dazu Rekorde wie höchste Hashrate, bester Tag und längste Laufzeit.

### Fahrplan heute & morgen

Auf der Übersicht rechnet die Integration Stunde für Stunde voraus, was die Automatik tun wird: wann der Miner läuft, mit wie viel Watt, wie viel davon aus PV und wie viel aus dem Netz, wie sich der Puffer entwickelt, wann er voll ist und ab wann Kamin oder Öl nötig werden. Dafür nutzt sie dieselbe Regel-Logik wie die Automatik, die PV-Prognose für heute und morgen, die stündliche Wettervorhersage und die gelernte Abkühlung des Puffers. Neu gerechnet wird alle 15 Minuten. Der Fahrplan hat einen eigenen Reiter mit großem Diagramm, Strompreis-Streifen und Tabelle Stunde für Stunde; die Übersicht zeigt eine Kurzfassung.

#### Fahrplan-Steuerung

Oben auf der Fahrplan-Seite wählst du, wer den Miner in der Automatik führt:

| Strategie | Was passiert |
|---|---|
| ⚙️ Regelung | wie bisher (PV-Überschuss, Wärmevorrang, Grenzwerte); der Plan ist nur Vorschau |
| ☀️ PV | nur PV-Überschuss, Puffer bis zur Abschalttemperatur, nie Netzstrom |
| 💶 Strombörse | PV immer; Netzstrom nur in den günstigsten Stunden und nur so viel, dass Puffer oben nie unter das Soll fällt (Soll Tag/Nacht einstellbar); unter „Günstig unter x ct“ wird immer geladen |
| 🔥 Wärmebedarf | Puffer auf Soll-Temperatur (Tag/Nacht) halten, PV-Überschuss lädt zusätzlich |
| ✋ Manuell | eigene Zeitfenster je Wochentag: Miner an (x W), Miner aus oder Puffer auf Temperatur; außerhalb: Regelung, nur PV oder aus |

Die Vorgabe greift nur in der Steuerung „Automatik“. Notaus, Wasser-Höchsttemperatur, Pumpenüberwachung, Kamin-Stopp und Netzbezug-Grenze gelten immer.

#### Dynamischer Strompreis

Wer einen Börsenstrom-Tarif hat (Tibber, aWATTar, Nord Pool, EPEX Spot …), ordnet unter „Sensoren zuordnen“ den Preis-Sensor als **Dynamischer Strompreis** zu. Gelesen werden Preislisten aus den Attributen (raw_today/raw_tomorrow, data, prices, forecast …), bei Tibber über den Dienst `tibber.get_prices`; Viertelstundenpreise werden je Stunde gemittelt, die Einheit (€/kWh, ct/kWh, €/MWh) wird erkannt. Dann rechnen Gewinn und Fahrplan mit dem echten Preis.

Optional steuert die Automatik nach Preis (Reiter Fahrplan → „Nach Strompreis steuern“):
- **Günstig** (unter x ct oder die N günstigsten Stunden des Tages): der Puffer wird mit Netzstrom bis kurz unter die Abschalttemperatur geladen
- **Teuer** (ab x ct): kein Netzstrom, nur PV-Überschuss; der Wärmevorrang pausiert, Kamin und Öl bleiben Reserve
- Sicherheitsgrenzen, Kamin-Stopp, Netzbezug-Grenze und Kühlerbetrieb gelten weiter

### Miner direkt verbinden

Unter **Einstellungen › Miner verbinden** verbindet sich die Integration selbst mit bis zu vier Minern – mit derselben Bibliothek wie hass-miner ([pyasic](https://github.com/UpstreamData/pyasic)), also für Braiins OS, VNish und Bitmain-Firmware. Alternativ gibt es eine Verbindung direkt über die Braiins-OS+-API.

- IP eintragen oder **Im Netzwerk suchen**, dann **Verbinden**
- Benutzer und Passwort nur, wenn du sie in der Weboberfläche des Miners geändert hast
- danach werden die eigenen Entitäten (`switch.s21_heizung_miner1_mining`, `number.s21_heizung_miner1_leistungsziel`, `sensor.s21_heizung_miner1_…`) automatisch zugeordnet. Eigene Zuordnungen, etwa eine Steckdose für die Leistungsmessung, bleiben erhalten
- beim ersten Verbinden installiert Home Assistant pyasic (Version 0.78.8, wie hass-miner) nach
- Umstieg von hass-miner: verbinden, prüfen, dass alles läuft, dann hass-miner entfernen

### Dashboard-Karten

Die Karte wird automatisch geladen. Im Dashboard „Karte hinzufügen“ → „Hauszentrale“ wählen oder per YAML:

```yaml
type: custom:antminer-heizung-card
fahrplan: true   # Mini-Fahrplan der nächsten 24 h
title: Heizung   # optional
```

Weitere Karten (im Dashboard unter „Karte hinzufügen“ oder per YAML):

| Karte | Inhalt |
|---|---|
| `custom:energiezentrale-fluss-card` | Energiefluss live (`title`, `kompakt: true`) |
| `custom:energiezentrale-raeume-card` | Räume mit Temperatur und Boost (`raeume`, `spalten`, `boost_min`, `kompakt`) |
| `custom:energiezentrale-kompakt-card` | Kompakt-Karte fürs Handy |
| `custom:energiezentrale-wetter-card` | Wetter (`tage`) |
| `custom:energiezentrale-muell-card` | Müllabfuhr (`anzahl`) |

### Energie-Dashboard

Neue Zähler (Langzeitstatistik): `sensor.s21_heizung_strom` (Miner-Strom), `sensor.s21_heizung_netzstrom`, `sensor.s21_heizung_pvstrom`, `sensor.s21_heizung_waerme` (Wärme ins Wasser), `sensor.s21_heizung_sats` und `sensor.s21_heizung_ertrag_gesamt` (€). Miner-Strom kannst du im Energie-Dashboard unter „Einzelne Geräte“ hinzufügen.

---

## Sicherheit beim Heizen mit Minern

> ⚠️ Die Integration ersetzt keine hardwareseitige Absicherung.

Ein wassergekühlter Miner braucht zusätzlich:
- einen Strömungs- oder Temperaturwächter direkt am Miner
- die Abschaltung in Braiins OS (Chip-Temperatur)
- ein Sicherheitsventil und einen Ausgleichsbehälter im Wasserkreis

Die Software-Notabschaltung hängt davon ab, dass Home Assistant, WLAN und die Shellys laufen.

Hinweis für Deutschland: Steuerbare Verbraucher über 4,2 kW fallen unter § 14a EnWG. Ein S21 lässt sich auf 3,5 kW begrenzen; bei mehreren Minern begrenzt du die Gesamtleistung über „Maximalleistung je Miner“.

## Kostenlos & privat

Alle Funktionen sind kostenlos und Open Source – ohne Lizenzschlüssel, ohne Konto, ohne Cloud. Daten verlassen dein Haus nur für öffentliche Abfragen, die du nutzt, und für Geräte, die nur eine Hersteller-Cloud haben und die du selbst einträgst (Hoymiles HYS über S-Miles, Easee) (Börsenstrompreise von energy-charts.info – Fraunhofer ISE, CC BY 4.0 – oder aWATTar, Tibber-Preise mit deinem Schlüssel, Bitcoin-Kurs von mempool.space, Wetter von Open-Meteo, DWD-Warnungen über Bright Sky, NiceHash-Preis).

Die Registerangaben für die Speicher-Treiber stützen sich auf die Modbus-Dokumentationen der Hersteller und die erprobten Gerätevorlagen und Treiber des Open-Source-Projekts [evcc](https://evcc.io) – danke dafür. Der Ablauf der S-Miles-Cloud (Hoymiles) folgt der Untersuchung im Projekt homeassistant-hoymiles-cloud.

## Haftungsausschluss

Nutzung auf eigene Gefahr. Keine Gewähr für Schäden an Hardware, Anlage oder Gebäude. Arbeiten an Heizung und Elektrik nur durch Fachleute.

## Lizenz

[MIT](LICENSE)
