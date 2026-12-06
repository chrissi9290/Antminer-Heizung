# ESP-Bausteine für die Hauszentrale

Alle Bausteine stellst du in der Hauszentrale unter **ESP-Displays & Sensoren › 🔧 ESP-Sensoren** zusammen. Die Seite erzeugt den fertigen ESPHome-Code und eine Einkaufsliste. Den Code fügst du im ESPHome Builder ein und spielst ihn auf. Danach ordnest du die neuen Sensoren in der Hauszentrale den passenden Rollen zu.

> ⚠️ Alles, was an 230 V angeschlossen wird (Optokoppler, PZEM, Relais für den Miner), gehört in die Hand einer Elektrofachkraft.

## 🛢️ Öltank per Ultraschall

**Empfohlener Sensor:** A02YYUW. Er ist wasserdicht, nutzt UART und misst ab 3 cm. Der JSN-SR04T geht auch, misst aber erst ab etwa 25 cm. Ist der Tank fast voll, kommt sein Schallkopf zu nah ans Öl.

**Verdrahtung A02YYUW → ESP32**

| Sensor | ESP32 |
|---|---|
| rot (VCC) | 3V3 oder 5V |
| schwarz (GND) | GND |
| gelb (TX) | GPIO25 (RX im Baukasten) |
| weiß (RX) | offen lassen (Sensor sendet dann laufend) |

**Einbau:** Den Sensor in die Messöffnung oben am Tank setzen, mit passendem Adapter (1½″ oder 2″). Der Schallkopf muss senkrecht aufs Öl zeigen, nicht über Rohre oder Rippen.

**In der Hauszentrale:**
1. Unter Haushalt › Öl die Tankform eintragen.
2. „Öltank Abstand“ der Rolle **Öltank Ultraschall-Abstand** zuordnen.

Die Hauszentrale nimmt dann einmal am Tag einen ruhigen Wert, standardmäßig um 4 Uhr. Das ist der Median der letzten Stunde, so stören Rauschen und kurze Sprünge nicht. Daraus berechnet sie:
- den Verbrauch je Tag (Ø der letzten 7 und 30 Tage)
- je Monat und je Gradtag
- wie lange der Vorrat reicht

Tankungen erkennt sie selbst. Vor dem Erreichen der Reserve meldet sie per Push „Heizöl bestellen“; die Lieferzeit ist einstellbar.

## 🔎 Brenner läuft (230-V-Optokoppler)

Das Modul wird parallel zum Brenner- oder Pumpenanschluss gesetzt. Am ESP liefert es einen Eingang, standardmäßig GPIO33. Wenn der Brenner läuft, kommt ein 50-Hz-Pulsen an; der Baukasten glättet es mit 1 s Nachlauf. Den Sensor der Rolle **Brenner läuft** zuordnen. Dann zählt die Hauszentrale die Laufzeit und schätzt daraus den Ölverbrauch, auch ohne Füllstand-Sensor.

## 💧 Anlagendruck

Benötigt wird ein Drucksensor mit 5 V und 0,5–4,5 V Ausgang, z. B. 0–5 bar mit G¼-Gewinde, eingebaut an einem T-Stück am Manometer-Anschluss. Am ESP32 kommt ein Spannungsteiler davor: 10 kΩ von der Signalleitung zum ADC-Pin und 20 kΩ vom ADC-Pin nach GND. Fällt der Druck unter die eingestellte Grenze, meldet der Baustein „Druck zu niedrig“.

## 🔥 Wärmemengenzähler

Er besteht aus zwei DS18B20 (Vor- und Rücklauf, an einem gemeinsamen Draht mit 4,7 kΩ Pull-up) und einem Durchflusssensor mit Impulsausgang, z. B. YF-B10 mit etwa 360 Impulsen je Liter. Dessen 5-V-Impulse laufen über einen 10 k/20 k-Teiler an den ESP. Gerechnet wird Wärmeleistung = l/min ÷ 60 × 4186 × ΔT. Dazu entsteht ein kWh-Zähler. Damit lernt die Hauszentrale den echten COP der Wärmepumpe bzw. die Wärmemenge des Kamins.

## ⚡ Leistungsmesser PZEM-004T

Er misst Leistung, Energie, Spannung und Strom eines Verbrauchers, z. B. Heizstab, Wärmepumpe oder Miner. Verdrahtung: PZEM-TX an ESP-RX (GPIO16), PZEM-RX an ESP-TX (GPIO17), 5 V und GND. Die Spannung wird an 230 V abgenommen; der Stromwandler wird um einen Leiter gelegt.

## 🌡️ Abgastemperatur (MAX6675 + Thermoelement Typ K)

Misst bis etwa 1000 °C, gut für das Abgasrohr von Kamin oder Kessel. Angeschlossen wird es per SPI an CLK, SO und CS.

## 🚱 Wassermelder

Zwei Kontakte auf den Boden legen, z. B. unter Puffer, Wärmepumpe oder Waschmaschine. Der Eingang hat einen Pull-up. Bei Wasser kommt sofort eine Meldung.

## Weitere Bausteine

- DS18B20-Fühler
- Stromzähler-Lesekopf (SML)
- Impulszähler für Wasser und Gas
- Raumklima (BME280, SHT3x, AHT20)
- Taster
- Relais
- Sicherheitswächter für den Miner

Alle Bausteine passen gemeinsam auf einen ESP32. Typisch für den Heizraum sind: Puffer-Fühler, Öltank, Brenner-Erkennung, Anlagendruck und Wassermelder in einem Gehäuse, für zusammen etwa 70–80 € Material.
