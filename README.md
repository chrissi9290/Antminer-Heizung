# ⚡ Hauszentrale – Heizen, Strom und Haus in Home Assistant

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://hacs.xyz)
[![Prüfen](https://github.com/chrissi9290/Antminer-Heizung/actions/workflows/validate.yml/badge.svg)](https://github.com/chrissi9290/Antminer-Heizung/actions/workflows/validate.yml)

Eine Home-Assistant-Integration, die **wassergekühlte Antminer** (z. B. S21 Hydro, S19 Hydro – mit Braiins OS, VNish oder Bitmain-Firmware) zur **Heizung** macht – mit einem Miner oder bis zu vier im selben Kühlkreis. Sie läuft mit Pufferspeicher, PV-Überschuss, Kamin, Ölheizung und Warmwasser. Dazu gehört eine eigene Vollbild-Seite in der Seitenleiste. Alle Sensoren, Grenzwerte und Abläufe stellst du **direkt auf der Seite** ein, ohne YAML.

![Übersicht](docs/uebersicht.png)

> Die Bilder zeigen Beispieldaten. 🇬🇧 [English README](README.en.md)

### Neu in 5.4 – Ansichten: ESP-Displays & Menü

Neue Seite **🎛️ Ansichten**:

- **Display-Baukasten** für ESPHome – 12 gängige Displays (OLED, TFT, Cheap Yellow Display mit Touch, TTGO T-Display, E-Paper), mehrere Displays, beliebig viele Seiten
- **13 Bausteine** frei kombinierbar: große Werte, Wert-Zeilen, Balken, Puffer-Grafik, Energiefluss, Verlauf, Räume, Uhr, Status, An/Aus, Text, Linie – auch zwei nebeneinander
- **Vorschau mit echten Werten** und fertiger ESPHome-Code zum Kopieren oder Herunterladen; Seitenwechsel automatisch, per Taste oder Touch
- **Menü sortieren** – Reihenfolge der Seiten oben in der Leiste festlegen und Seiten ausblenden

### Neu in 5.3 – lernt mit & spart

> 5.3.2: Jeder Raum kann einen eigenen Temperaturfühler bekommen – auf Wunsch nur zum Messen & Lernen, die Thermostate bleiben unberührt.
>
> 5.3.1: Die Integration heißt jetzt überall „Hauszentrale“ (vorher „Energiezentrale“ / „S21 Heizung“). Entitäts-IDs und Automationen bleiben gleich.

Auf der Seite **🔧 Heizung optimieren**, Bereich „Lernt mit & spart“:

- **Raum-Wärmemodell** – jeder Raum lernt Auskühlung, Heizleistung und Sonnengewinn; Vorheizen mit Wetterprognose, Hinweis, ab wann Nachtabsenkung nichts bringt
- **Sonnengewinn je Raum** – Sonnenräume heizen vormittags weniger, wenn Sonne kommt
- **Wetter-Vorsteuerung** – Heizkurve folgt der Prognose der nächsten Stunden
- **Zeitpläne aus der Nutzung** – Vorschläge aus den Bewegungsmeldern, mit „Übernehmen“
- **Warmwasser nach Gewohnheit** – Zapfzeiten lernen, vorher laden, Zirkulation nur dann
- **Geräte zur besten Zeit** – günstigste Startzeit für Wasch-/Spülmaschine, optional per Steckdose
- **Energiekosten-Prognose** – Monat, Abrechnungsjahr gegen Abschläge, Vorjahr wetterbereinigt

### Neu in 5.2 – Heizung optimieren (auch ohne Miner)

- **Ohne Miner nutzbar:** Einstellung `hat_miner` (Funktionen bzw. Einrichtungs-Assistent). Ohne Miner keine Miner-Regelung, Mining-/Labor-/Fahrplan-Seiten und Miner-Karten ausgeblendet; Strategie rechnet ohne Miner.
- **Vorlauf so niedrig wie möglich:** aus Ventilöffnung der Thermostate (`valve_position`, `pi_heating_demand` … oder „heizt“) und erreichter Komforttemperatur der letzten 3 Tage. Auf Wunsch automatisch: Heizkurven-Wert (Zahl-/Klima-Entität) höchstens alle 48 h um einen Schritt, mit Grenzen.
- **Hydraulischer Abgleich:** je Raum Aufheizrate, Ventilöffnung, Komfort erreicht → „zu wenig“ / „zu viel“ mit Voreinstellungs-Hinweis.
- **Wärmepumpe:** Takt-Analyse mit Ursachen (mild, Thermostate zu, Vorlauf zu hoch, kleiner Puffer), JAZ 30 Tage/12 Monate, COP gegen Datenblatt je Außentemperatur, Abtau-Anteil, temperaturbereinigter Trend.
- **Haus als Wärmespeicher:** +0,5 K (einstellbar) bei PV-Überschuss, günstigsten Stunden oder wärmster Tageszeit.
- **Heizen nach Anwesenheit:** je Raum Personen wählen; ist keiner da, Spartemperatur.
- **Fenster offen ohne Kontakt:** Temperatursturz (Standard 0,8 K in 5 min) → Raum spart 15 min.
- **Lohnt die Nachtabsenkung?** 4 Wochen im Wochenwechsel, Vergleich Wärme je Gradtag, Ergebnis in € je Jahr.
- **Gebäude-Steckbrief:** aus Wärme-/Gaszähler, Wärmepumpen-Wärmemenge oder Puffermessung: W/K, Heizlast bei Norm-Außentemperatur, Heizgrenze, Jahresbedarf (typisches Jahr), Dimensionierung, Wärmepreise WP/Gas/Öl/Pellets, Sanierungs-Richtwerte.
- **Komfort & Kosten je Raum:** Ø ist/soll, Stunden zu kalt/zu warm, Anteil, was +1 K im Jahr kostet; Monatsbericht als Push.

### Neu in 5.1

- **Alles in der Hauszentrale einstellbar:** eigene Räume (Name, Symbol, Geräte, Reihenfolge) und Personen (Handys/Tracker, Kind oder Erwachsen) – einmal aus Home Assistant übernehmen, danach unabhängig von den HA-Bereichen und -Personen. Die Hauszentrale spricht Geräte nur über `adapter.py` an; für einen Betrieb ohne Home Assistant wird diese Schicht ersetzt (z. B. MQTT, ESPHome, Shelly, ONVIF).
- **Türklingel:** Push mit Kamerabild, Klingel-Fenster mit Live-Bild im Panel, Klingel-Liste mit Fotos, Ruhezeit (leise Mitteilung), Licht an im Dunkeln.
- **Bewegungslicht je Raum:** Melder und Lichter wählen, Helligkeit tags/nachts, aus nach X Minuten, nur im Dunkeln (Sonne oder Lux-Sensor); fasst von Hand geschaltetes Licht nicht an.
- **Notfall & Melder:** Wasser → Hauptventil zu, optional Miner + Pumpen aus; Rauch/Gas/CO → Licht an, Rollläden hoch, Miner aus; Frost-Warnung; Melder-Liste mit Erreichbarkeit und Batterie.
- **Familie:** Push beim Heimkommen/Losgehen je Person, „spätestens zu Hause um“ mit Wochentagen, Wochenübersicht.

### Neu in 5.0 – Hauszentrale

Aus der Hauszentrale wird die **Hauszentrale**: Mining, PV und Heizung laufen weiter wie bisher, dazu kommen Räume, Licht & Geräte, Anwesenheit und eine Überwachungszentrale. Keine zusätzliche Integration nötig – genutzt wird, was in Home Assistant schon da ist.

- **🛋️ Zuhause:** Räume kommen aus den Home-Assistant-Bereichen (Entität oder Gerät einem Bereich zugeordnet). Lichter mit Helligkeit, Steckdosen, Rollläden, Schlösser, Medien, Thermostate; Sensoren (Temperatur, Feuchte, CO₂, schwache Batterien), offene Fenster/Türen, Bewegung, Rauch/Wasser. Antippen schaltet, lange drücken öffnet den HA-Dialog.
- **✨ Szenen:** jetzigen Zustand eines Raums oder des Hauses speichern; „Alles Licht aus“ und „Alles aus“ je Raum.
- **👥 Anwesenheit:** Personen/Handys (`person.*`, `device_tracker.*`), Haustür-Kontakte und Stromverbrauch (gelernter Hausverbrauch). Zustände zu Hause / alle weg / Urlaub / Nachtruhe; von Hand „Bin da“, „Weg“, „Urlaub (Tage)“.
  - Beim Gehen: Licht aus, gewählte Geräte aus, Räume auf Abwesend, Leise-Modus der Miner ausgesetzt. Beim Kommen: Heizung normal, im Dunkeln Begrüßungslicht. Anwesenheits-Simulation, Push beim Gehen/Kommen.
- **📹 Überwachung:** alle `camera.*`; Modi Aus / Nur außen / Voll / Automatisch. Auslöser automatisch: Personen-/Bewegungsmelder der Kameras, Bewegungsmelder, Tür- und Fensterkontakte (oder eigene Auswahl, Außen-Liste, Ignorieren).
  - Bei Alarm: Schnappschuss (gespeichert unter `config/s21_heizung_wache/`, abrufbar nur angemeldet), Push mit Kamerabild und Knöpfen „Unscharf“ / „Licht an“ / „Alles gut“, optional Licht an und Sirene, Verzögerung für heimkommende Bewohner. Ereignis-Liste mit Bildern, automatisches Aufräumen nach X Tagen.

### Neu in 4.2

- **NiceHash-Vergleich repariert:** Marktpreis richtig umgerechnet (NiceHash „paying“ = BTC je H/s und Tag × 10⁸), eigener Hashprice notfalls selbst aus Kurs und Difficulty berechnet, Anzeige was fehlt. Eingabefelder für eigene Hashrate, J/TH, Gebühr und einen eigenen Verkaufspreis; € pro Tag für die eigene Hashrate.
- **Ziele mit Autopilot** (Seite Mining): Sats-Ziel bis Datum und Netzstrom-Budget je Monat. Fortschritt, Soll-Strich, Tempo, Prognose, was pro Tag fehlt. Autopilot: bei Rückstand in Stunden unter X ct mit Netzstrom aufholen; bei aufgebrauchtem Budget nur noch PV. Push bei 80/100 % und bei erreichtem Ziel.
- **Energiefluss-Rückblick** (Übersicht › Energiefluss): Tag/Woche/Monat/Jahr als Flussbild (Strom: PV/Akku/Netz → Haus, Wärmepumpe, Akku, Miner, kleine Miner, Einspeisung; Wärme: Miner, WP-Strom, Umweltwärme), mit Eigenverbrauch und Autarkie.
- **Einstellungs-Vorschau:** Regel-Grenzwerte und ausgewählte Einstellungen werden vor dem Speichern über die letzten 7 Tage nachgerechnet – mit der echten Regel und einem einfachen Puffermodell.
- **Notbetrieb bei Sensor-Ausfall:** PV-Überschuss aus Prognose und gelerntem Hausverbrauch (60 %, nur Mindestleistung), fehlender Puffer-Fühler aus dem anderen plus gelernter Schichtung, beide fehlend → Miner-Rücklauf. Ohne Wasser-Fühler kein Betrieb. Hinweis, Push, automatische Rückkehr.

### Neu in 4.1

- **❓ Warum?** (Knopf oben rechts): erklärt jede aktuelle Entscheidung in Klartext – Miner, Wärmepumpe, kleine Miner, Pumpen, Verbraucher. Direkt aus den Regelgrößen, ohne Sprachmodell und ohne Cloud.
- **Strategie lernt mit:** wertet jeden Morgen den Vortag aus – Überschuss-Korrektur (tatsächlich ÷ geplant) und welche Vorliebe (Miner / neutral / Wärmepumpe etwas bevorzugen) mehr gebracht hat als die bessere feste Regel. Erst wird jede Variante probiert, danach meist die beste genommen. Abschaltbar.
- **Hausverbrauch gelernt** je Wochentag und Stunde (Heatmap) – ersetzt die feste Grundlast in Tages-Strategie und 48-Stunden-Plan, sobald genug gemessen ist.
- **Strompreis-Schätzung** für Stunden ohne Börsenpreis aus dem gelernten Wochenmuster, aufs aktuelle Preisniveau skaliert; im 48-Stunden-Plan blass markiert.
- **Lernender Normalzustand:** Hashrate je kW, Wasser-Spreizung je kW, COP der Wärmepumpe und kleine Miner je Lage; nach 2 Stunden deutlich schlechter als sonst → Push (höchstens 1× am Tag je Wert).
- **Hashrate verkaufen statt minen?** Stündlicher Vergleich mit dem öffentlichen NiceHash-Preis (SHA-256, ohne Konto) in ct je kWh; Push, wenn Verkaufen 6 h lang deutlich mehr bringt. Umgestellt wird nichts automatisch.
- **Saison-Assistent:** erkennt Beginn und Ende der Heizsaison (Saison + Wetterprognose) und schlägt passende Umstellungen vor – jede mit „Übernehmen“ oder „Nein danke“.

### Neu in 4.0

- **Statistiken zurücksetzen** (⚙ › Check & Hilfe) mit Bestätigungsdialog; optional auch alles Gelernte. Einstellungen und Zuordnung bleiben.
- **Nur beobachten:** rechnet und entscheidet wie immer, schaltet aber nichts (Dienste, Miner-API, AxeOS). Liste „hätte geschaltet“; Sicherheitsabschaltungen gelten weiter.
- **Selbsttest:** fehlende/offline Sensoren, falsche Einheiten (W/kWh/°C), unplausible Werte, Vorzeichen am Netzsensor, vertauschte Fühler, widersprüchliche Einstellungen – nach dem Start, alle 6 h, im Anlagen-Check; Push bei Fehlern.
- **Einfach/Experte:** Einstellungen zeigen standardmäßig nur die wichtigen Werte.
- **Assistent:** neue Schritte für Wärmepumpe, PV-Erzeugung, Akku, Räume und „Erst nur beobachten“. **Demo** um Strategie/Wärmepumpe erweitert.
- **Energiefluss live** (Übersicht) und als Dashboard-Karte `type: custom:energiezentrale-fluss-card` (Optionen: `title`, `kompakt: true`).
- **48-Stunden-Plan für alles** (Seite Strategie): stündlich PV-Prognose, Preis, Außentemperatur, Wärmebedarf; Verteilung auf Akku, E-Auto, Wärmepumpe, Miner in der Reihenfolge des Energiemanagers; Puffer als Wärmespeicher; Rest-Wärme in den günstigsten Stunden (die Wärmepumpe folgt dem Plan).
- **Mehr Miner-Typen** über pyasic: WhatsMiner (API-/RPC-Passwort), Avalon Nano/Mini/Q (Arbeitsmodus Eco/Standard/Super statt Leistungsziel), LuxOS, VNish, IceRiver; Anzeige von Hersteller/Firmware mit Hinweisen.
- **Wärmepumpe lädt Puffer 1, 2 oder 3** (mit eigenem Inhalt) – Strategie und Schaubild richten sich danach.
- **Tests:** `python3 tests/run_all.py` (läuft auch automatisch bei jedem Push).

## Neu in 3.11

- **Heizkurven-Berater:** sammelt alle 30 min Außentemperatur, Heizkreis-Vorlauf und die Abweichung des kältesten Raums; empfiehlt eine flachere/niedrigere Heizkurve mit COP-Gewinn und € pro Jahr. Optional: Puffer-Solltemperatur der Wärmepumpe automatisch auf den heute nötigen Vorlauf (+3 K) setzen.
- **Kälte-Vorsorge:** Frost unter X °C, Temperatursturz oder Unwetter in den nächsten zwei Tagen → Puffer vorher mit Sonne oder in günstigen Stunden laden, Push.
- **Gesundheit der Wärmepumpe:** Abtau-Erkennung (Vorlauf unter Rücklauf; Anzahl, Dauer, Energie), Spreizung zu groß/klein, Vorlauf zu hoch, COP 20 % unter dem gelernten Wert – Push (höchstens alle 12 h je Art).
- **Rückblick:** je Tag Plan (vom Vorabend) gegen Wirklichkeit und die Alternativen „nur Wärmepumpe“ / „nur Miner“ mit derselben Sonne; Summen für 7 und 30 Tage.
- **Monats- und Jahresbericht** (Wärme je Quelle, Arbeitszahl, Mining, Einspeisung, Ersparnis, CO₂) zum Drucken/als PDF; Push am Monatsende.
- **Was wäre, wenn:** rechnet mit Außentemperatur und PV-Erzeugung aus der Home-Assistant-Statistik (bis 1 Jahr) durch, was mehr PV, weitere Miner, ein größerer Puffer, eine andere Wärmepumpe oder eine andere Einspeisevergütung gebracht hätten – mit Amortisation.
- Die Wärme der Wärmepumpe zählt jetzt beim gelernten Wärmebedarf des Hauses mit.

## Neu in 3.10

- **Günstige Stunden (dynamischer Tarif):** Rest-Wärme lädt die Wärmepumpe in den billigsten Stunden der nächsten 24 h in den Puffer vor; die Strategie rechnet mit diesem Preis.
- **Puffer überladen:** bei Sonne über die normale Grenze hinaus (bis einstellbar 60 °C) – per SG-Ready Stufe 4 und/oder Solltemperatur-Entität, nur wenn der COP ≥ 2 ist und es sich gegenüber dem Miner lohnt.
- **Warmwasser zur besten Zeit:** Einmal-Ladung und Legionellenschaltung der Wärmepumpe zur sonnigsten Stunde (10–16 Uhr).
- **Takt-Wächter:** Starts je Stunde/Tag, Ø Laufzeit, Kurzläufe, Push bei Takten.
- **Energiemanager:** Wärmepumpe bekommt einen festen Platz in der Reihenfolge; die Strategie tauscht Wärmepumpe und Miner je Tag. E-Autos vor der Wärme werden im 3-Tage-Plan abgezogen; Wallbox-Modus „Ziel“ lädt mit dynamischem Tarif in den günstigsten Stunden vor der Abfahrt.

## Neu in 3.9

- **Neue Seite „Strategie“ (Miner oder Wärmepumpe?)** für heute, morgen und übermorgen: PV-Prognose, Überschuss, Wärmebedarf nach Außentemperatur, COP tagsüber/nachts. Der Überschuss wird so verteilt, dass möglichst viel Wärme aus der Sonne kommt, nichts unnötig eingespeist wird und unterm Strich das meiste Geld bleibt (Mining-Ertrag + Einspeisung − Kosten der Restwärme). Vergleich mit „nur Wärmepumpe“ und „nur Miner“.
- **Wärmepumpe als aktive Heizung:** Strategie steuert per SG-Ready oder Freigabe-Schalter; der Miner hält so lange Überschuss für die Wärmepumpe frei. Springt sie nicht an, übernimmt der Miner.
- **Modus:** automatisch (empfohlen), eigene Schwelle („Miner ab X kWh PV-Prognose“, mit Empfehlung), immer Wärmepumpe oder immer Miner zuerst.
- **COP:** aus Datenblatt (A2/A7, Vorlauf) und selbst gemessen – Wärme aus Wärmeleistungs-Sensor, Wärmemengenzähler oder Durchfluss × Spreizung. Gemessene JAZ (7/30/365 Tage).
- **Wärmepreis-Vergleich** je Tag: Wärmepumpe/Miner mit Sonnen- oder Netzstrom, Zusatzheizung.

## Neu in 3.8.1

- **Wärmepumpe am Puffer** als eigene Einheit in der Anlage (Ausstattung › „Wärmepumpe lädt den Puffer“): Stromaufnahme, geschätzte Wärme über die JAZ, Vor-/Rücklauf, Betriebsmeldung und SG-Ready-Stufe. Neue optionale Sensoren: Wärmepumpe läuft, Vorlauf, Rücklauf.

## Neu in 3.8

- **Profil folgt dem Überschuss:** kleine Miner (AxeOS) laufen bei viel Sonne im 🚀 Turbo, bei wenig im 🌱 Eco statt auszugehen, sonst im gewählten Profil. Höchstens ein Wechsel alle 15 min.
- **Nacht-Profil:** zu frei wählbaren Zeiten automatisch Eco (leise) oder ein anderes Profil.
- **Alle tunen:** alle Bitaxe nacheinander automatisch tunen.
- **Pool-Wächter:** keine neuen Shares seit 30 min → Push und automatischer Neustart. **Ersatz-Pool** (Fallback) mit einem Klick an alle Miner.
- **Push-Nachrichten mit Knöpfen** (HA-App): Eco, Neu starten, Vorheriges Profil …
- **Profil-Vergleich** (Laufzeit, Ø Watt, Ø Hashrate, J/TH, Shares je kWh) in der Statistik der kleinen Miner.
- **Hinweis auf neue AxeOS-Firmware** (Kachel + einmal Push).
- **Diagnose-Datei anonymisiert** und **Fehlerprotokoll** im Panel (⚙ Einstellungen › Check & Hilfe).

## Neu in 3.7

- **Profile für kleine Miner** (AxeOS mit IP): 🌱 Eco, ⚖️ Standard, 🚀 Turbo, 🎯 Getunt – je Miner oder für alle. Turbo fällt bei Hitze automatisch auf Standard zurück.
- **🎯 Auto-Tune:** probiert Takt und Kernspannung in Stufen (nur Werte, die der Miner anbietet), Ziel wählbar: beste Effizienz oder höchste Hashrate. Grenzen für Chip- und Spannungsregler-Temperatur, Abbruch bei Absturz/Fehlern. Das Ergebnis wird als Profil „Getunt“ gespeichert.

## Neu in 3.6

- **Funktionen wählen** (⚙ Einstellungen › ✅ Funktionen): nicht angehakte Seiten verschwinden aus der Leiste und den Einstellungen.
- **Negative Strompreise** ausnutzen: Miner, Heizstab, Speicher, Wallbox, kleine Miner fahren hoch – mit Push.
- **Abwärme-Klappe** (Luftkühlung: Winter ins Haus, Sommer nach draußen) und **Aufstellraum-Wächter** (drosselt bei Hitze, warnt bei Frost).
- **Sommer/Winter automatisch** nach Heizgrenze.
- **Abzeichen & Wochenziel** auf der Mining-Seite.

## Neu in 3.5

- **Einfache Oberfläche** für reines Überschuss-Mining (⚙ Push, Berichte & Oberfläche › Oberfläche).
- **Fehlerbericht für Tester** (Check & Hilfe): anonymisiert, mit einem Klick kopieren.
- **Fühler-Check** läuft ständig: vertauscht, eingefroren, nicht erreichbar, falsche Einheit.
- **Update-Hinweis** in der Übersicht.
- **Stromfresser-Finder** (Grundlast + Messsteckdosen nachts), **Tagesbericht** am Abend (an/aus), **Urlaubsmodus** (`switch.energiezentrale_urlaub`) mit Anwesenheits-Simulation.
- **Einspeisegrenze:** % der Anlage, feste Watt oder Nulleinspeisung – abgeregelter Strom geht an den Miner.
- **Steuer-Liste** mit Sonnenanteil, Stromkosten und Ergebnis je Tag.

## Neu in 3.4

- **Fensterkontakt:** Fenster auf → Thermostate des Raums auf 10 °C (einstellbar), Fenster zu → sofort zurück zum Zeitplan. Reagiert sofort (Verzögerung 30 s einstellbar), hat Vorrang vor Boost, mehrere Kontakte je Raum (mit Komma).
- **Dashboard-Kachel Räume:** `type: custom:energiezentrale-raeume-card` (Optionen: `raeume: [Wohnzimmer, Bad]`, `spalten: 2`, `boost_min: 60`, `kompakt: true`, `abwesend: false`, `title`).

## Neu in 3.3

- **🏡 Haushalt (neue Seite):** Geräte-Planer (günstigster Start nach Sonne und Strompreis, automatisch per Steckdose oder Push), Zählerstände mit Hochrechnung und Abschlags-Check, Öltank und Holzvorrat mit Verbrauch und Reichweite, Warmwasser-Hygiene (Legionellen) mit Nachweis, Wartungskalender mit Erinnerungen.
- **Prognose für 7 Tage** in der Übersicht: nur Solar oder Solar & Wärme (Einstellung „Prognose für 7 Tage“).
- **Raumklima:** Luftfeuchte und CO₂ je Raum, Schimmelgefahr an der kalten Wand, Push „lüften“.
- **Heizkreis-Sensoren:** Heizung Vorlauf/Rücklauf, Puffer → Heizung, Durchfluss. Mit Durchfluss (Sensor oder Nennwert) wird die Wärme an die Heizkörper gemessen und für den Wärmebedarf genutzt.

## Neu in 3.2

- **Räume:** 🧳 Abwesenheits-Schalter mit Dauer (auch als `switch.energiezentrale_abwesend` für Automationen), „Alle Räume auf … °C“, Puffer-voll-Betrieb (ab X % Füllung alle Räume auf Y °C).
- **Tagesplan aus der Prognose:** abends Platz im Puffer für den Sonnenstrom von morgen.
- **Kamin-Assistent:** Abbrand und Nachlegen erkennen, Push „jetzt nachlegen“ / „Puffer voll“.
- **Miner-Wächter:** Hashrate zu niedrig, keine Shares, Pool gewechselt.
- **Ausblick:** nächste Difficulty-Anpassung und Halving mit neuer Grenze.
- **Kompakt-Karte** fürs Handy: `type: custom:energiezentrale-kompakt-card` (Option `boost_min`).

## Neu in 3.0 – jetzt „Hauszentrale“
Aus der Antminer Heizung ist die **Hauszentrale** geworden – Heizen, Strom und Haus an einem Ort. Technisch bleibt alles kompatibel (Domain `s21_heizung`, Seite `/s21-heizung`), Einstellungen und Sensoren bleiben erhalten.

- **🌡️ Räume & Thermostate:** Je Raum ein oder mehrere Thermostate (`climate.…`), optional Raumsensor und Fensterkontakt. Zeitpläne je Wochentag, Absenkung, Manuell, Aus, **Boost** mit Dauer (30 min – 4 h). **Raumsensor-Korrektur** (Thermostat wird so nachgestellt, dass es im Raum stimmt). **Puffer-Sparbetrieb:** Fällt Puffer oben unter X °C, heizen alle Räume nur noch auf die Spartemperatur, bis der Puffer wieder X + Hysterese hat – dann gilt wieder der Zeitplan. **Lernen:** Aufheizrate je Raum (rechtzeitig vorheizen) und die **Heizkurve** (Vorlauf je Außentemperatur) – auf Wunsch stellt sie den Puffer-Sollwert im Fahrplan ein. Hinweise, wenn ein Raum sein Soll nicht erreicht oder zu warm wird.
- **⛅ Wetter & Müll:** Wetterbericht mit Ortssuche (Open-Meteo), 48-Stunden-Verlauf, 10 Tage, Sonnenauf-/untergang, UV, Wind und **DWD-Unwetterwarnungen** (Bright Sky) mit Push. **Müllkalender** aus der Integration [Waste Collection Schedule](https://github.com/mampfes/hacs_waste_collection_schedule) (wird automatisch erkannt) oder direkt über den iCal-Link deiner Gemeinde – mit Farben je Tonne und Push am Vorabend.
- **Dashboard-Karten:** `custom:energiezentrale-muell-card` (Option `anzahl`) und `custom:energiezentrale-wetter-card` (Option `tage`), auch in der Kartenauswahl.
- **Anlagen-Baukasten:** 1–3 Pufferspeicher, bis zu 3 Heizkreise (Heizkörper oder Fußbodenheizung) und Solarthermie – die Handbetrieb-Seite zeichnet genau deine Anlage.
- **Wärmepumpe per SG-Ready:** Bei PV-Überschuss bekommt die Wärmepumpe die Einschaltempfehlung – automatisch, wenn sie mehr bringt als der Miner (JAZ × Wärmepreis gegen Wärme + Mining-Ertrag), oder fest per Vorrang. Optional Sperre bei §14a.
- **Solarthermie:** Kollektor wird angezeigt; vormittags bei guter Prognose lässt der Miner Platz im Puffer.
- **Frostschutz:** Bei Frost wird der Notkühler-Kreis regelmäßig kurz umgewälzt.
- **🐷 Sats-Spardose:** Bitcoin-Adresse(n) nur lesend über mempool.space – Kontostand, Eingänge, Sparziel, Push bei neuen Sats.
- **🧮 Kaufberater** (Auswertung): Lohnt sich ein Miner bei mir? Mit Wohnfläche, Dämmstandard, Heizung, PV und Strompreis.
- **📟 ESPHome-Display-Generator** (Check & Hilfe): fertiger Code für OLED/TFT neben der Heizung.
- **Erklärmodus:** ⓘ an Fachbegriffen in den Einstellungen und eine Begriffsliste unter Hilfe.
- **Sprachen:** Deutsch, English, Français, Nederlands, Español.

### Neu in 2.11
- **Stromtarif wählbar** (⚙ Einstellungen › Strom & Speicher › Preise): Festpreis oder Dynamisch (Strombörse). Bei Festpreis sind Strombörse, Preisgrenzen, Preis-Sensor und Speicher-Netzladen ausgeblendet und ausgeschaltet.
- **Handbetrieb:** Dreiwegeventil zeigt den offenen Weg (Puffer/Kessel), Rohre zeigen die Fließrichtung. Je Pumpe Betriebsstunden, Starts (gesamt/heute) und Wartungszähler mit „🔧 gewartet“; optional Push bei Takten und fälliger Wartung. Warnung, wenn das Ventil auf Puffer steht, der Vorlauf aber kalt bleibt, oder wenn es nach dem Umschalten seine Stellung nicht ändert.
- **Kleine Miner:** 🔍 Suche im Heimnetz (AxeOS), 🎯 Solo-Pool und Bitcoin-Adresse an alle senden, 📊 Statistik je Miner (Rangliste nach bester Difficulty, kWh, PV-Anteil, Netzkosten, Laufzeit, Shares), Takt drosseln statt ausschalten (optional), Ein/Aus ohne Steckdose über die Pause-Funktion von AxeOS (ab 2.14). Blockfund wird direkt aus AxeOS gemeldet.

### Neu in 2.10
- **Handbetrieb-Seite (🖐️):** Die Anlage als Bild mit allen Pumpen und Ventilen. Über jedem Gerät steht **Auto/Hand** – in Hand schaltest du es selbst ein und aus, das Dreiwegeventil stellst du auf Puffer oder Kessel. Auch der Miner lässt sich dort auf Hand stellen, starten, stoppen und in der Leistung einstellen. Die Regelung lässt Geräte in Hand in Ruhe; die Sicherheit bleibt aktiv (Notaus schaltet Pumpen an und Miner aus, die Warmwasser-Grenze schließt das Ladeventil). Optional endet der Handbetrieb nach einer einstellbaren Zeit von selbst.
- **Kleine Miner (Lotto/Solo):** Bis zu 30 Bitaxe, NerdQAxe, NerdMiner & Co. unter ⛏️ Mining. Je Miner ein Schalter (z. B. Steckdose) und optional die IP-Adresse (AxeOS: Leistung, Hashrate, Temperatur, beste Difficulty). Modus je Miner: ☀️ Sonne (nur Überschuss, wahlweise vor oder nach dem großen Miner bzw. an ihrem Platz im Energiemanager), 🔁 Immer, ⏹ Aus, 👁 Frei (nur anzeigen). Pause bei zu hoher Temperatur, Block-Chance und Push, falls wirklich ein Block gefunden wird.
- Einstellungen: „Große & kleine Miner“ statt „Miner“.

### Neu in 2.9
- **Bis zu 5 Solaranlagen mit je 2 Dachrichtungen:** Unter ⚙ Einstellungen › Solar & Prognose die Anzahl der Solaranlagen (Wechselrichter) wählen, dann je Anlage „Eine Richtung“ oder „Zwei Richtungen“ – jede Richtung mit Leistung, Ausrichtung und Neigung, dazu die Leistungsgrenze des Wechselrichters. Die Felder erscheinen sofort beim Umstellen.
- Behoben: Ausrichtung Ost/Südost/Nordost ließ sich nicht speichern. Bisherige Dachflächen werden automatisch in Solaranlagen übernommen; PV-Erzeugung als Sensor für Solaranlage 1–5.

### Neu in 2.8.1
- **Einstellungen übersichtlich in Fenstern:** Reiter „Anlage & Regelung“, „Sensoren & Miner“, „Einstellungen“ und „Check, Sicherung & Hilfe“. Die Einstellungen sind nach Solar & Prognose, Strom & Speicher, Heizung, Miner sowie Push & Kosten sortiert, jede Gruppe (z. B. jede Dachfläche) in einem eigenen Kasten. Der zuletzt gewählte Reiter bleibt gemerkt.

### Neu in 2.8
- **Bis zu 4 Dachflächen** in der eigenen PV-Prognose (z. B. Anlage 1 mit Ost + West und Anlage 2 mit Süd). Jede Fläche hat Leistung, Neigung und Ausrichtung und gehört zu einer von bis zu 4 Anlagen/Wechselrichtern; jede Anlage kann eine eigene Leistungsgrenze haben (die Flächen eines Wechselrichters werden erst zusammengezählt und dann begrenzt).
- **PV-Erzeugung 3 und 4** als Sensoren; Solar-Seite, Lernen der Prognose und PV-Überwachung zählen alle Wechselrichter zusammen.

### Neu in 2.7
- **Eigene PV-Prognose – ohne andere Integration.** Unter ⚙ Einstellungen › PV-Prognose Leistung (kWp), Neigung und Ausrichtung eintragen (bis zu zwei Dachflächen, z. B. Ost/West). Wetterdaten wahlweise:
  - **Open-Meteo:** Einstrahlung auf die geneigte Modulfläche je Stunde, direkt abgerufen (kostenlos, ohne Konto, Daten CC BY 4.0), oder
  - **nur deine Wetter-Entität:** Bewölkung je Stunde + eigenes Sonnenstands- und Klarhimmelmodell.
- **Selbstlernend:** Die Prognose wird jede Stunde mit der echten Erzeugung verglichen und je Tagesstunde nachkalibriert (letzte 30 Tage) – so lernt sie Verschattung am Morgen/Abend, Schnee oder falsche Angaben.
- Neue Sensoren `sensor.s21_heizung_pv_prognose_heute`, `_rest`, `_morgen`, `_jetzt`. Die Prognose kann im **Energie-Dashboard** als Solarprognose gewählt werden.
- Regelung, Fahrplan, Netzladen, PV-Überwachung und Solar-Seite nutzen automatisch die eigene Prognose. Wer Forecast.Solar/Solcast behalten will, stellt „Prognose kommt von“ auf „Andere Integration“.

### Neu in 2.6
- **Energiemanager** (Solar-Seite): Rangfolge für den Sonnenstrom per Ziehen oder ▲▼, z. B. Speicher → E-Auto → Miner → Heizstab. Bis zu 8 Verbraucher:
  - **Wallbox / E-Auto** (Ladestrom in A über eine Zahl-Entität, z. B. von go-e, Easee, openWB, Wallbox; Schalter „Laden erlauben“; Phasen; Mindest-/Höchststrom). Modi: Aus, Nur Sonne, Sonne + Minimum, Sofort, **Ziel** (z. B. 80 % bis 7 Uhr – lädt mit Sonne und schaltet auf volle Leistung, wenn es sonst nicht mehr reicht).
  - **Regelbar** (Heizstab o. Ä. mit Leistung in W oder %), **Schalter** (fester Verbrauch). Mit Mindestlaufzeit, Ein- und Ausschaltverzögerung.
  - Der Hausspeicher wird nicht gesteuert, bekommt aber seinen Platz in der Reihenfolge; der Miner erhält seinen Anteil als PV-Zuteilung für die normale Regelung.
- **PV-Überwachung:** vergleicht jeden Tag den Ertrag mit der Prognose (Push, wenn 3 Tage am Stück deutlich unter dem Üblichen), meldet einen Wechselrichter, der am Tag 30 min nichts liefert, und – bei zwei Wechselrichtern – wenn sich ihr Verhältnis stark ändert.
- **Speicher aus dem Netz laden:** mit dynamischem Tarif in den günstigsten Stunden bis zur eingestellten Uhrzeit, wenn morgen wenig PV erwartet wird und der Preis deutlich unter den teuren Stunden danach liegt. Gesteuert über einen Schalter (z. B. ein input_boolean mit Automation für deinen Wechselrichter).
- **Tarif-Rechner:** „Lohnt ein dynamischer Stromtarif?“ – rechnet den echten Netzbezug der letzten 12 Monate Stunde für Stunde mit den Börsenpreisen (energy-charts.info, Fraunhofer ISE, Daten Bundesnetzagentur | SMARD.de, CC BY 4.0) nach, auch mit Miner in den billigsten Stunden.

### Neu in 2.5
- **Solar-Seite (☀️):** einschaltbar unter ⚙ Einstellungen › Anwendung („PV-Anlage – Solar-Seite anzeigen“). Zeigt:
  - Energiefluss live (PV, Netz, Haus, Speicher, Miner) mit Eigenverbrauch, Autarkie, Auslastung der Anlage und Prognose jetzt
  - Heute: erzeugt, verbraucht, eingespeist, bezogen, Ersparnis, CO₂ und „Wohin ging der Sonnenstrom?“, dazu die Tageskurve mit Prognose
  - Prognose heute/noch/morgen mit Stundenbalken und den besten 3-Stunden-Fenstern für große Verbraucher
  - Speicher einzeln und gesamt mit „voll um“ / „leer um“
  - Verlauf 7 Tage, 30 Tage und 12 Monate mit Tabelle
  - Bilanz seit Inbetriebnahme mit Amortisation und CO₂
  - Hinweis „Jetzt Großverbraucher einschalten“ bei Überschuss und vollem Speicher
- Energiewerte kommen automatisch aus dem **Energie-Dashboard** von Home Assistant (sonst als Näherung aus den Leistungs-Sensoren); die Stundenprognose aus Forecast.Solar/Solcast im Energie-Dashboard oder aus Solcast-Attributen.
- **Bis zu 3 Hausspeicher** mit eigener Kapazität. Regelung (Speicher zuerst, Akku später laden) und Anzeige rechnen mit dem gemeinsamen, nach Kapazität gewichteten Ladestand.
- Neue Sensoren: PV-Erzeugung 2 (zweiter Wechselrichter), Hausverbrauch, PV-Prognose heute gesamt und jetzt.

### Neu in 2.4
- **Anlagen-Check** (⚙ Einstellungen): findet fehlende oder offline Sensoren, falsche Einheiten (°F, kW, GH/s), vertauschte Fühler (Puffer oben/unten, Wasser 1/2), ein falsches Vorzeichen am Netzsensor, eine stehende Pumpe bei laufendem Miner, unpassende Grenzwerte und Lücken in der Ausstattung.
- **Weitere Zusatzheizungen:** Wärmepumpe (WP-Tarif und Jahresarbeitszahl), Pellets und Fernwärme. Alle Vergleiche, der Wärmepreis, die Rentabilität und der Jahresbericht rechnen damit.
- **Heizung ohne Puffer:** Der Miner speist direkt in den Heizkreis. Geregelt wird über Heizkreis-Vorlauf und -Rücklauf („Aus bei Puffer unten“ gilt dann für den Rücklauf); steht die Heizkreispumpe, stoppt der Miner sofort.
- **§14a EnWG:** Steuersignal des Netzbetreibers zuordnen – solange gedimmt, begrenzt die Integration die Leistung aller Miner sofort auf den eingestellten Wert (Standard 4,2 kW). Den Netzentgelt-Rabatt (Modul 1 Pauschale, Modul 2 je kWh) zeigen Jahresbericht und Miner-Vergleich.
- **Kamin-Tipp per Push:** Ab einer einstellbaren Uhrzeit prüft die Integration den Fahrplan; wird der Puffer vor der eingestellten Abendstunde leer, kommt ein Hinweis mit Außentemperatur und PV-Prognose für morgen.
- **Leistung nach Temperatur:** Zwischen „Drosseln ab“ und „Nur noch Mindestleistung bei“ wird die Leistung stufenlos zurückgenommen – wahlweise nach Miner-Wasser oder Puffer unten. Weniger Takten, weniger Notaus.
- **Automatische Sicherung vor jedem Update** (Ordner `s21_heizung_sicherungen`, die letzten 10; Einspielen direkt auf der Seite) und ein Fenster **„Was ist neu“** nach dem Update.
- **Eigenes Logo** im Ordner `brand/` (ab Home Assistant 2026.3) und Vorbereitung für die HACS-Standardliste (siehe `docs/VEROEFFENTLICHEN.md`).

### Neu in 2.3
- **Ausstattung wählen:** Unter ⚙ Einstellungen › Anwendung stellst du ein, ob du einen Kamin hast, welche Zusatzheizung (keine, Öl oder Gas), ob Warmwasser über den Puffer läuft und ob ein Hausspeicher da ist. Sensoren, Einstellungen und Auswertungen zeigen nur noch, was dazu passt – bei reinem Überschuss-Mining verschwinden Puffer, Kamin, Kessel und Pumpen komplett.
- **Gasheizung:** Gaspreis, Wirkungsgrad, Brennwert und Kesselleistung; alle Vergleiche („Vorteil gegenüber Gas“, „Gas gespart“, Wärmepreis, Jahresbericht, Rentabilität) rechnen mit Gas statt Öl.
- **Puffer-Mindesttemperaturen:** Puffer oben und unten mindestens – daraus berechnen sich Füllgrad (0 % = beide auf Minimum) und nutzbare Wärme. Temperaturen unter dem Minimum werden mit ↓ markiert.
- **Pool-Vergleich sofort:** Mit Braiins-Pool-Token erscheinen gleich Pool-Hashrate, heutige Gutschrift, Guthaben und Worker; klare Hinweise bei falschem Token oder wenn der Miner gar nicht auf Braiins Pool mint.
- Einrichtungs-Assistent mit neuem Schritt „Deine Heizung“.

### Neu in 2.2
- **Akku später laden:** Reicht die PV-Prognose sicher, um den Hausspeicher heute noch zu füllen, minen die Miner schon vormittags.
- **Wolken-Erkennung:** Bei stark schwankender PV hält der Miner eine stabile, vorsichtige Leistung.
- **Einspeisegrenze nutzen:** Steht die Einspeisung am Limit (z. B. 60/70 %), tastet sich der Miner an den sonst abgeregelten Strom heran.
- **Rangfolge:** Bei mehreren Minern startet der effizienteste (J/TH) zuerst.
- **Leise-Modus:** zu festen Zeiten höchstens x W je Miner (z. B. nachts).
- **Pool-Vergleich (Braiins Pool):** echte Gutschriften gegen die Erwartung aus der Hashrate – mit Zugangstoken (nur Lesen).
- **Jahresbericht** als PDF, Jahres-Teilen-Bild und Push Anfang Januar.
- **Steuer-Liste (CSV):** jeder Tag mit sats, Tageskurs und Euro-Wert bei Zufluss – mit Pool-Token die echten Gutschriften. Eine Aufstellung, keine Steuerberatung.
- **Miner-Vergleich:** Was hätte ein anderes Modell mit deiner echten Energie gebracht, und wann amortisiert es sich?

### Neu in 2.1: Überschuss-Mining
Beim Einrichten (und jederzeit unter Einstellungen → Anwendung) wählst du **Heizung** oder **Überschuss-Mining**:
- Die Miner nutzen nur PV-Strom, der sonst eingespeist würde – **kein Puffer nötig**, für **luftgekühlte** Miner (ohne Pumpen, Notaus über die Board-Temperatur) und **Hydro**-Miner mit Kühler.
- **Mining oder Einspeisen?** Gemint wird nur, wenn Bitcoin je kWh mehr bringt als deine Einspeisevergütung (abschaltbar).
- **Hausspeicher zuerst**, **mehrere Miner werden gestuft** (laufende bleiben an, solange es reicht), PV-Überschuss wird über einige Minuten **geglättet**, nach einem Stopp gibt es eine **Pause** gegen Takten.
- **Energiefluss-Bild** (PV, Haus, Akku, Netz, Miner) und eigene **Auswertung**: PV selbst genutzt, sats je kWh, Eigenverbrauch durch Mining, Mehrerlös gegenüber Einspeisung.
- Strategie **Strombörse**: zusätzlich mit Netzstrom minen, wenn der Strom billiger ist als der Bitcoin-Ertrag je kWh (z. B. negative Preise).
- Umschalten auch per Automation: `select.s21_heizung_anwendung` (`Heizung` / `Überschuss-Mining`).

### Neu in 2.0
- **Online-Demo** zum Ausprobieren ohne Installation: `docs/demo` – auf GitHub unter Settings → Pages → „Deploy from branch“, Ordner `/docs` einschalten, dann erreichbar unter `https://chrissi9290.github.io/Antminer-Heizung/demo/` (mit `?lang=en` auf Englisch).
- **Einrichtungs-Assistent:** Schritt für Schritt Miner, Puffer, Strom, Pumpen – passende Sensoren werden vorgeschlagen.
- **Demo-Modus:** Die ganze Seite mit Beispieldaten ausprobieren, ohne dass etwas geschaltet wird.
- **Englisch:** Seite und Dashboard-Karte auf Deutsch oder Englisch (folgt der Home-Assistant-Sprache, umstellbar).
- **Diagnose-Download** für Fehlerberichte, Passwörter geschwärzt.
- **Lohnt sich das?** Live-Grenze, bis zu welchem Strompreis Mining + Wärme günstiger ist als Öl/Holz – auf Wunsch steuert die Automatik danach.
- **Wärmebedarf des Hauses lernen:** kWh pro Tag je Außentemperatur, Heizgrenze, Vorhersage für heute und morgen.
- **Klügere Strombörse:** plant Netzstrom über den ganzen Zeitraum, auch Vorladen in billigen Nächten, in feinen Leistungsstufen.
- **Dashboard-Karte** `custom:antminer-heizung-card` für jedes Dashboard.
- **Energie-Dashboard:** Zähler für Miner-Strom, Netz- und PV-Anteil, Wärme, erheizte Sats und Ertrag.

---

## Was die Integration kann

### Regelung
- **Automatik oder Hand.** Im Automatikbetrieb regelt die Integration Start, Stopp und Leistung selbst. Im Handbetrieb startest und stoppst du per Knopf auf der Seite.
- **Fester Start- und Stoppablauf:**
  - **Start:** Erst laufen die Umwälzpumpen an, gleichzeitig oder nacheinander. Nach einer einstellbaren Vorlaufzeit startet der Miner.
  - **Stopp:** Erst geht der Miner aus. Die Pumpen laufen nach und schalten dann ab.
- **Drei Modi:**
  - **Nur PV-Überschuss**
  - **PV + Wärmevorrang:** Bei kaltem Puffer läuft der Miner mit einer Mindestleistung, notfalls mit Netzstrom.
  - **Nur Wärme**
- **PV-Prognose:** Kommt heute noch genug Sonne, heizt der Miner morgens nicht mit Netzstrom vor.
- **Vorheizen nach Wetterbericht:** Bei einer kalten Nacht oder wenig Sonne am nächsten Tag darf der Puffer tagsüber höher geladen werden.
- **Warmwasser-Vorrang:** Erst wird der Warmwasserspeicher bis zur Solltemperatur geladen, dann der Puffer.
- **Betriebsart Puffer / Kühler** für von Hand umgestellte Hähne. Im Kühlerbetrieb läuft der Miner nur mit PV.
- **Hausspeicher zuerst:** Der Miner startet erst ab einem einstellbaren Ladestand des Hausakkus und zieht ihn nie leer.
- **Netzbezug-Grenze:** Das Haus bezieht nie mehr als eingestellt – der Miner regelt innerhalb von Sekunden herunter.
- **Kamin hat Vorrang:** Auf Wunsch pausiert der Miner, solange der Kamin läuft. Erkennung über Pumpe, Drehzahl (z. B. Resol VBus über ESPHome) oder Kesseltemperatur.
- **Effizienztest:** Über 5–6 Stunden fährt der Miner Leistungsstufen auf- und abwärts ab und findet den Sweet Spot (beste J/TH). Auf Wunsch wird Netzstrom nur bis zum Sweet Spot genutzt.
- **Bis zu vier Miner:** Die Regelung verteilt die Gesamtleistung – so wenige Miner wie nötig, alle gleich stark – und startet sie nacheinander mit einstellbarem Abstand.

### Ertrag und Lernen
- **Gewinn pro Stunde:** Bitcoin-Ertrag aus der **gemessenen Hashrate**, live mit Kurs, Schwierigkeit und Blockbelohnung inklusive Gebühren (mempool.space), abzüglich Pool-Gebühr. Daneben der Gewinn **nach Netzstrom**: Nur Strom, den der Miner aus dem Netz zieht, kostet Geld – PV-Überschuss zählt kostenlos. Als Balkendiagramm für jede Stunde der letzten 24 h.
- **„Reicht bis“ lernt mit:** Die Integration misst, wie schnell dein Puffer ohne Wärmezufuhr abkühlt – getrennt nach Außentemperatur – und rechnet damit, wann er leer ist.
- **Sicherung:** Alle Einstellungen, Zuordnungen, Grenzwerte und die gelernte Kurve als Datei herunterladen und wieder einspielen.

### Sicherheit
Die Sicherheitsprüfungen laufen immer, auch im Handbetrieb:
- **Notaus**, wenn das Wasser zu heiß ist, die Kühlerpumpe aus oder nicht erreichbar ist oder ein Temperaturfühler ausfällt.
- **Startsperre**, solange das Wasser zu heiß ist.
- **Push-Nachricht aufs Handy** mit den Knöpfen „Pumpe einschalten“ und „Miner stoppen“.

### Seite in Home Assistant

| | |
|---|---|
| **🔥 Übersicht:** Schema mit PV, Miner, Puffer, Warmwasser und Notkühler, Leistungsring, Hand/Automatik, Bilanz mit Kalender, PV-Prognose, Miner-Gesundheit, Zeitleiste, „Puffer reicht bis …“ | ![](docs/hand.png) |
| **🏠 Anlage:** Kamin, Miner, zwei Puffer, Warmwasser, Ölheizung oder Umwälzpumpe, Dreiwegeventil, Wärmepreis je kWh, Ölverbrauch über die Stromaufnahme | ![](docs/anlage.png) |
| **⛏️ Mining:** alle Miner im Überblick, Hashrate, Effizienz, Temperaturen über 7 oder 30 Tage, Effizienzkurve mit Sweet Spot, Hashboards, Lüfter | ![](docs/mining.png) |
| **📊 Auswertung:** Amortisation, Monate, Heizperioden, Monatsbericht als PDF | ![](docs/auswertung.png) |
| **⚙️ Einstellungen:** alle Grenzwerte, Pumpen-Ablauf, Preise, Push-Nachrichten, Sensor-Zuordnung | ![](docs/einstellungen.png) |
| **⛶ Wandansicht** für ein Tablet | ![](docs/wandansicht.png) |

Hell und dunkel, Handy und Tablet: ![](docs/dunkel.png)

---

## Voraussetzungen

- Home Assistant **2024.12** oder neuer
- [HACS](https://hacs.xyz)
- ein Miner im selben Netz wie Home Assistant – die Verbindung baut die Seite selbst auf (Einstellungen › Miner verbinden). [hass-miner](https://github.com/Schnitzel/hass-miner) ist nicht mehr nötig, funktioniert aber weiterhin
- Schaltbare Kühlerpumpe (z. B. Shelly) und Temperaturfühler am Wasserkreis des Miners
- Optional:
  - Netz- oder PV-Sensor für den Überschuss
  - Forecast.Solar für die Prognose
  - eine Wetter-Entität
  - Kamin-Regler (z. B. Resol über VBus)
  - Shelly an der Ölheizung
  - Warmwasser-Fühler mit Ladeventil
  - Home-Assistant-App für Push-Nachrichten

---

## Installation

1. **HACS → ⋮ → Benutzerdefinierte Repositories**
   URL `https://github.com/chrissi9290/Antminer-Heizung`, Typ **Integration** → Hinzufügen
2. **Hauszentrale** suchen → **Herunterladen**
3. **Home Assistant neu starten**
4. **Einstellungen → Geräte & Dienste → Integration hinzufügen → „Hauszentrale“**
5. In der Seitenleiste erscheint **Hauszentrale**.

## Einrichtung Schritt für Schritt

Alles passiert auf der Seite unter **⚙️ Einstellungen**.

1. **Sensoren zuordnen** (ganz unten). Tipp die Entity-ID ein oder wähl sie aus der Liste. Rechts siehst du sofort den aktuellen Wert: grün heißt passt, rot heißt nicht gefunden.
   - **Miner-Kreis & Puffer:** Puffer oben und unten, Wasser 1 und 2, Miner-Leistung, Kühlerpumpe
   - **Netz-/PV-Sensor:** dein Zähler, so wie er misst. Die Integration erzeugt daraus `sensor.s21_heizung_pv_ueberschuss` (positiv = Überschuss).
   - **Miner:** am einfachsten über **Einstellungen › Miner verbinden** – IP eintragen (oder im Netzwerk suchen), fertig. Schalter, Leistungsziel, Hashrate, Temperaturen und Hashboards werden dann automatisch zugeordnet. Wer hass-miner nutzt, kann dessen Entitäten weiter von Hand zuordnen
   - **Pumpen & Wetter:** 2. Umwälzpumpe, Wetter-Entität
   - Optional: Kamin, Ölheizung, Warmwasser, PV-Prognose, Hausspeicher
   - **Speichern**
2. **Anlage:** Bei „Netzsensor: Überschuss ist negativ“ den Haken setzen, wenn dein Zähler Einspeisung negativ meldet. Dazu Puffervolumen, Kamin und Ölheizung an oder ab.
3. **Regelung & Pumpen-Ablauf:** Vorlaufzeit (Standard 30 s), Nachlaufzeit (180 s), ob die 2. Pumpe mitläuft und ob beide Pumpen gleichzeitig starten.
4. **Grenzwerte** (Schieberegler oben): Mindest- und Maximalleistung, Puffer aus und ein, Notaus-Wassertemperatur, Leistung im Handbetrieb, Warmwasser-Soll.
5. **Preise und Investition** für Bilanz und Amortisation.
6. **Push-Nachrichten:** dein Handy auswählen, dann **„Testnachricht senden“**.
7. Auf der **Übersicht** **🤖 Automatik** wählen, oder **✋ Hand** und **▶ Starten**.

### Umstieg vom alten YAML-Paket (`s21_heizung.yaml`)

Ab Version 1.0 steckt die Regelung in der Integration.
- Grenzwerte, Modus und Betriebsart übernimmt sie beim ersten Start aus dem Paket.
- Die alten Paket-Automationen schaltet sie automatisch ab.
- Danach kannst du `packages/s21_heizung.yaml` löschen und Home Assistant neu starten.

## Eigene Entitäten der Integration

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

## Wie gerechnet wird

- **Wärme:** Sie wird geschätzt aus der Miner-Leistung mal Anteil ins Wasser (Standard 90 %). Mit einem Durchflusssensor wird sie gemessen.
- **Puffer netto:** aus dem Temperaturverlauf, mit 1,163 Wh pro Liter und Kelvin
- **Reicht bis:** aus der gelernten Abkühlrate (K/h) für die aktuelle Außentemperatur; solange noch nichts gelernt ist, aus dem Verlauf der letzten 30 Minuten
- **Bilanz:** aus den Langzeit-Statistiken von Home Assistant. Der Netzanteil zählt nur, wenn Strom bezogen wird. Strom aus dem Hausspeicher zählt als PV.
- **Öl:** Die Brennerlaufzeit kommt aus der Stromaufnahme. Liter = Laufzeit × Düsendurchsatz.
- **Ertrag pro Stunde:** Hashrate × 3600 / (Schwierigkeit × 2³²) × mittlere Blockbelohnung der letzten 144 Blöcke × (1 − Pool-Gebühr) × Kurs. Ein eigener Kurs-Sensor kann eingetragen werden.
- **Gewinn nach Netzstrom:** Ertrag − Netzanteil des Miners × Strompreis. Der Netzanteil ist der Teil der Miner-Leistung, der nicht vom PV-Überschuss gedeckt ist.
- **Bilanz-Bitcoin-Ertrag** (Monate, Auswertung): geschätzt aus Energie und Effizienz, auch für Zeiträume vor Version 1.1.

## Sicherheit

> ⚠️ Die Integration ersetzt keine hardwareseitige Absicherung.

Ein wassergekühlter Miner braucht zusätzlich:
- einen Strömungs- oder Temperaturwächter direkt am Miner
- die Abschaltung in Braiins OS (Chip-Temperatur)
- ein Sicherheitsventil und einen Ausgleichsbehälter im Wasserkreis

Die Software-Notabschaltung hängt davon ab, dass Home Assistant, WLAN und die Shellys laufen.

Hinweis für Deutschland: Steuerbare Verbraucher über 4,2 kW fallen unter § 14a EnWG. Ein S21 lässt sich auf 3,5 kW begrenzen; bei mehreren Minern begrenzt du die Gesamtleistung über „Maximalleistung je Miner“.

## Haftungsausschluss

Nutzung auf eigene Gefahr. Keine Gewähr für Schäden an Hardware, Anlage oder Gebäude. Arbeiten an Heizung und Elektrik nur durch Fachleute.

## Lizenz

[MIT](LICENSE)

## Miner-Labor (eigener Reiter)

- **Profile Eco / Normal / Turbo / Auto:** Eco begrenzt auf den Sweet Spot, Turbo erlaubt volle Leistung, Auto wählt selbst (Turbo bei kaltem Puffer und viel PV, Eco nachts und im Kühlerbetrieb). Auch als `select.s21_heizung_profil` für Automationen.
- **Wächter:** Zieht ein Miner Strom, liefert aber keine Hashrate, kommt eine Push-Nachricht. Auf Wunsch startet die Integration ihn neu – erst über den Schalter, danach per `miner.reboot` (IP in den Einstellungen), höchstens 3× in 24 Stunden.
- **Hashboard-Wärmebild:** alle drei Boards mit Temperatur, Hashrate, Frequenz, Spannung und aktiven Chips; ein schwächelndes Board wird markiert und per Push gemeldet.
- **Solo-Lotto:** dein Anteil am Bitcoin-Netz, Chance auf einen eigenen Block pro Tag und Jahr, Hauptgewinn in €. Mit einem Klick auf einen Solo-Pool umstellen und zurück (Braiins-OS+-API), auf Wunsch automatisch an einem festen Wochentag („Lotto-Tag“).
- **Miner direkt · Braiins:** Autotuning-Status, Fehlermeldungen in Klartext mit Hinweis, was zu tun ist, Pools mit bestem Share, Such-LED per Knopf.
- **Teilen-Bild:** erzeugt aus deinen echten Zahlen (Monat, Vormonat oder gesamt) ein Bild zum Teilen – für WhatsApp, Instagram & Co.
- **Erfolge und Rekorde:** Meilensteine (Sats, kWh Wärme, Betriebsstunden, Tage ohne Ölbrenner, Ertrag) mit Push, dazu Rekorde wie höchste Hashrate, bester Tag und längste Laufzeit.

## Fahrplan heute & morgen

Auf der Übersicht rechnet die Integration Stunde für Stunde voraus, was die Automatik tun wird: wann der Miner läuft, mit wie viel Watt, wie viel davon aus PV und wie viel aus dem Netz, wie sich der Puffer entwickelt, wann er voll ist und ab wann Kamin oder Öl nötig werden. Dafür nutzt sie dieselbe Regel-Logik wie die Automatik, die PV-Prognose für heute und morgen, die stündliche Wettervorhersage und die gelernte Abkühlung des Puffers. Neu gerechnet wird alle 15 Minuten. Der Fahrplan hat einen eigenen Reiter mit großem Diagramm, Strompreis-Streifen und Tabelle Stunde für Stunde; die Übersicht zeigt eine Kurzfassung.

### Fahrplan-Steuerung

Oben auf der Fahrplan-Seite wählst du, wer den Miner in der Automatik führt:

| Strategie | Was passiert |
|---|---|
| ⚙️ Regelung | wie bisher (PV-Überschuss, Wärmevorrang, Grenzwerte); der Plan ist nur Vorschau |
| ☀️ PV | nur PV-Überschuss, Puffer bis zur Abschalttemperatur, nie Netzstrom |
| 💶 Strombörse | PV immer; Netzstrom nur in den günstigsten Stunden und nur so viel, dass Puffer oben nie unter das Soll fällt (Soll Tag/Nacht einstellbar); unter „Günstig unter x ct“ wird immer geladen |
| 🔥 Wärmebedarf | Puffer auf Soll-Temperatur (Tag/Nacht) halten, PV-Überschuss lädt zusätzlich |
| ✋ Manuell | eigene Zeitfenster je Wochentag: Miner an (x W), Miner aus oder Puffer auf Temperatur; außerhalb: Regelung, nur PV oder aus |

Die Vorgabe greift nur in der Steuerung „Automatik“. Notaus, Wasser-Höchsttemperatur, Pumpenüberwachung, Kamin-Stopp und Netzbezug-Grenze gelten immer.

### Dynamischer Strompreis

Wer einen Börsenstrom-Tarif hat (Tibber, aWATTar, Nord Pool, EPEX Spot …), ordnet unter „Sensoren zuordnen“ den Preis-Sensor als **Dynamischer Strompreis** zu. Gelesen werden Preislisten aus den Attributen (raw_today/raw_tomorrow, data, prices, forecast …), bei Tibber über den Dienst `tibber.get_prices`; Viertelstundenpreise werden je Stunde gemittelt, die Einheit (€/kWh, ct/kWh, €/MWh) wird erkannt. Dann rechnen Gewinn und Fahrplan mit dem echten Preis.

Optional steuert die Automatik nach Preis (Reiter Fahrplan → „Nach Strompreis steuern“):
- **Günstig** (unter x ct oder die N günstigsten Stunden des Tages): der Puffer wird mit Netzstrom bis kurz unter die Abschalttemperatur geladen
- **Teuer** (ab x ct): kein Netzstrom, nur PV-Überschuss; der Wärmevorrang pausiert, Kamin und Öl bleiben Reserve
- Sicherheitsgrenzen, Kamin-Stopp, Netzbezug-Grenze und Kühlerbetrieb gelten weiter

## Miner direkt verbinden

Unter **Einstellungen › Miner verbinden** verbindet sich die Integration selbst mit bis zu vier Minern – mit derselben Bibliothek wie hass-miner ([pyasic](https://github.com/UpstreamData/pyasic)), also für Braiins OS, VNish und Bitmain-Firmware. Alternativ gibt es eine Verbindung direkt über die Braiins-OS+-API.

- IP eintragen oder **Im Netzwerk suchen**, dann **Verbinden**
- Benutzer und Passwort nur, wenn du sie in der Weboberfläche des Miners geändert hast
- danach werden die eigenen Entitäten (`switch.s21_heizung_miner1_mining`, `number.s21_heizung_miner1_leistungsziel`, `sensor.s21_heizung_miner1_…`) automatisch zugeordnet. Eigene Zuordnungen, etwa eine Steckdose für die Leistungsmessung, bleiben erhalten
- beim ersten Verbinden installiert Home Assistant pyasic (Version 0.78.8, wie hass-miner) nach
- Umstieg von hass-miner: verbinden, prüfen, dass alles läuft, dann hass-miner entfernen

## Kostenlos

Alle Funktionen sind kostenlos und Open Source – ohne Lizenzschlüssel, ohne Konto, ohne Datenübertragung an Dritte (außer den Bitcoin-Kursdaten von mempool.space).

## Dashboard-Karte

Die Karte wird automatisch geladen. Im Dashboard „Karte hinzufügen“ → „Hauszentrale“ wählen oder per YAML:

```yaml
type: custom:antminer-heizung-card
fahrplan: true   # Mini-Fahrplan der nächsten 24 h
title: Heizung   # optional
```

## Energie-Dashboard

Neue Zähler (Langzeitstatistik): `sensor.s21_heizung_strom` (Miner-Strom), `sensor.s21_heizung_netzstrom`, `sensor.s21_heizung_pvstrom`, `sensor.s21_heizung_waerme` (Wärme ins Wasser), `sensor.s21_heizung_sats` und `sensor.s21_heizung_ertrag_gesamt` (€). Miner-Strom kannst du im Energie-Dashboard unter „Einzelne Geräte“ hinzufügen.

## Änderungen

**2.2.0**
- Überschuss-Mining: Akku später laden nach PV-Prognose, Wolken-Erkennung, Einspeisegrenze nutzen
- Mehrere Miner: effizientester zuerst
- Leise-Modus mit Zeitfenster und Leistungsgrenze
- Pool-Vergleich über die Braiins-Pool-API, Tageswerte werden gespeichert
- Jahresbericht (PDF, Teilen-Bild, Push), Steuer-Liste als CSV, Miner-Vergleich

**2.1.0**
- Neue Anwendung **Überschuss-Mining** neben Heizung, jederzeit umschaltbar (Einstellungen, Assistent oder `select.s21_heizung_anwendung`)
- Luftgekühlte Miner ohne Pumpen und Wasserfühler (Notaus über Board-Temperatur), Hydro-Miner über den Kühler
- Mining nur, wenn es mehr bringt als die Einspeisung; Glättung, Mindestpause, Stufung mehrerer Miner ohne Flattern
- Energiefluss-Bild, Überschuss-Bilanz je Monat (PV → Miner, sats je kWh, Eigenverbrauch, Mehrerlös), neuer optionaler Sensor „PV-Erzeugung“
- Assistent fragt zuerst: Heizung oder Überschuss-Mining, Hydro oder Luft

**2.0.0**
- Einrichtungs-Assistent, Demo-Modus, englische Oberfläche, Diagnose-Download
- „Lohnt sich das?“: Rentabilitätsgrenze (Bitcoin je kWh + Wärmewert gegen Strompreis), optional als Steuerung
- Wärmebedarf des Hauses lernen (Tagesbilanz je Außentemperatur), Fahrplan nutzt ihn als Ersatz für noch nicht gelernte Abkühlung
- Strombörse: Planung über den ganzen Zeitraum in 500-W-Schritten statt ganzer Stunden mit Volllast
- Dashboard-Karte `custom:antminer-heizung-card`
- Energie-Zähler für Energie-Dashboard und Statistik

**1.7.0**
- Fahrplan-Steuerung: Strategien Regelung, PV, Strombörse (günstigste Stunden mit Soll-Temperatur), Wärmebedarf (Soll Tag/Nacht) und Manuell (Zeitfenster je Wochentag: an mit x W, aus, Puffer auf Temperatur)
- Soll-Temperatur als gestrichelte Linie im Fahrplan; beim Wechsel der Vorgabe regelt die Automatik sofort neu

**1.6.0**
- Fahrplan als eigener Reiter: großes Diagramm, Strompreis-Streifen, günstige/teure Stunden markiert, Tabelle Stunde für Stunde mit Begründung
- Dynamischer Strompreis (Tibber, aWATTar, Nord Pool, EPEX Spot u. a.): echte Preise für Gewinn, Netzkosten und Fahrplan; optional Steuerung „günstig laden / teuer nur PV“

**1.5.0**
- Fahrplan heute & morgen auf der Übersicht: Laufzeiten, Leistung (PV/Netz), Pufferverlauf, „Puffer voll“ und „Kamin/Öl nötig ab“
- Solo-Lotto per Klick: Miner auf einen Solo-Pool umstellen und zurück, bisherige Pools werden gesichert; optionaler Lotto-Tag
- Miner-Labor: Karte „Miner direkt · Braiins“ mit Tuner-Status, Fehlern in Klartext, Pools und Such-LED
- Teilen-Bild mit echten Zahlen (Monat, Vormonat, gesamt); Monatswerte werden ab dieser Version gezählt

**1.4.4**
- Pumpen je Betriebsart: im Pufferbetrieb laufen Miner-Pumpe und Wärmetauscher-Pumpe, im Kühlerbetrieb nur die Notkühler-Pumpe. Beim Umschalten wechselt die Integration die Pumpen selbst (erst die neue an, dann die alten aus); Notaus und Pumpenüberwachung prüfen immer die Pumpe der aktiven Betriebsart

**1.4.3**
- Direktverbindung: Frequenz und Spannung je Hashboard werden bei Braiins OS zusätzlich direkt vom Miner gelesen

**1.4.2**
- Sensoren automatisch suchen: Beim Öffnen der Zuordnung schlägt die Seite passende Sensoren für leere Felder vor (Puffer, Wasser, Netz, Kamin/Resol, Ölheizung, Ventil, Pumpen, Außentemperatur, Wetter, PV-Prognose, Hausspeicher, Warmwasser, hass-miner). Vorschläge sind orange markiert und werden erst mit „Speichern“ übernommen

**1.4.1**
- Direktverbindung liefert jetzt auch Soll-Hashrate, Pool, angenommene und abgelehnte Shares, Laufzeit, Lüfter, Effizienz, Ø Temperatur und aktive Chips – bereits verbundene Miner werden beim Neustart automatisch nachgetragen

**1.4.0**
- Miner direkt verbinden – ohne hass-miner: IP eintragen oder im Netzwerk suchen, Zugangsdaten optional, automatische Zuordnung aller Miner-Sensoren, Neustart und Trennen auf der Seite

**1.3.0**
- Neuer Reiter „Miner-Labor“: Profile Eco/Normal/Turbo/Auto, Wächter mit automatischem Neustart, Hashboard-Wärmebild mit Warnung, Solo-Lotto, Erfolge und Rekorde

**1.2.0**
- Hausspeicher zuerst laden (mit Mindest-Ladestand und optionaler Speicher-Leistung)
- Netzbezug-Grenze mit sofortiger Leistungsreduzierung
- Miner pausiert, wenn der Kamin läuft (wählbar); Resol-VBus-Werte direkt nutzbar
- Effizienztest mit eigenem Fenster und Sweet-Spot-Regelung
- Wärmezähler in kWh fürs Energie-Dashboard
- Alles kostenlos, keine Premium-Sperren

**1.1.0**
- Neuer Name: Hauszentrale – für alle wassergekühlten Antminer. Interne Kennung und Entitäten bleiben gleich, ein Update ist ohne Neueinrichtung möglich.
- Bis zu vier Miner in einem Kühlkreis
- Gewinn pro Stunde mit Live-Bitcoin-Daten, brutto und nach Netzstrom
- Lernende Abkühlkurve für „Reicht bis“
- Sicherung herunterladen und einspielen
