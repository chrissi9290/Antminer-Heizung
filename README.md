# 🔥 S21 Heizung – Heizen mit dem Antminer S21 in Home Assistant

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://hacs.xyz)
[![Prüfen](https://github.com/chrissi9290/Antminer-Heizung/actions/workflows/validate.yml/badge.svg)](https://github.com/chrissi9290/Antminer-Heizung/actions/workflows/validate.yml)

Eine Home-Assistant-Integration, die einen **wassergekühlten Antminer S21** (Braiins OS) zur **Heizung** macht. Sie läuft mit Pufferspeicher, PV-Überschuss, Kamin, Ölheizung und Warmwasser. Dazu gehört eine eigene Vollbild-Seite in der Seitenleiste. Alle Sensoren, Grenzwerte und Abläufe stellst du **direkt auf der Seite** ein, ohne YAML.

![Übersicht](docs/uebersicht.png)

> Die Bilder zeigen Beispieldaten.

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
| **⛏️ Mining:** Hashrate, Effizienz, Temperaturen über 7 oder 30 Tage, Effizienzkurve mit Sweet Spot, Hashboards, Lüfter | ![](docs/mining.png) |
| **📊 Auswertung:** Amortisation, Monate, Heizperioden, Monatsbericht als PDF | ![](docs/auswertung.png) |
| **⚙️ Einstellungen:** alle Grenzwerte, Pumpen-Ablauf, Preise, Push-Nachrichten, Sensor-Zuordnung | ![](docs/einstellungen.png) |
| **⛶ Wandansicht** für ein Tablet | ![](docs/wandansicht.png) |

Hell und dunkel, Handy und Tablet: ![](docs/dunkel.png)

---

## Voraussetzungen

- Home Assistant **2024.12** oder neuer
- [HACS](https://hacs.xyz)
- [hass-miner](https://github.com/Schnitzel/hass-miner), eingerichtet für den S21 (Braiins OS oder VNish)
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
2. **S21 Heizung** suchen → **Herunterladen**
3. **Home Assistant neu starten**
4. **Einstellungen → Geräte & Dienste → Integration hinzufügen → „S21 Heizung“**
5. In der Seitenleiste erscheint **S21 Heizung**.

## Einrichtung Schritt für Schritt

Alles passiert auf der Seite unter **⚙️ Einstellungen**.

1. **Sensoren zuordnen** (ganz unten). Tipp die Entity-ID ein oder wähl sie aus der Liste. Rechts siehst du sofort den aktuellen Wert: grün heißt passt, rot heißt nicht gefunden.
   - **Miner-Kreis & Puffer:** Puffer oben und unten, Wasser 1 und 2, Miner-Leistung, Kühlerpumpe
   - **Netz-/PV-Sensor:** dein Zähler, so wie er misst. Die Integration erzeugt daraus `sensor.s21_heizung_pv_ueberschuss` (positiv = Überschuss).
   - **Miner (hass-miner):** Schalter, Power Limit, Hashrate und so weiter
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
| `binary_sensor.s21_heizung_heizbedarf` | Heizbedarf des Puffers |
| Dienst `s21_heizung.start` / `s21_heizung.stop` | Start/Stopp mit Pumpen-Ablauf (Handbetrieb) |

Damit lässt sich die Heizung auch in eigenen Automationen, Dashboards oder per Sprache steuern.

## Wie gerechnet wird

- **Wärme:** Sie wird geschätzt aus der Miner-Leistung mal Anteil ins Wasser (Standard 90 %). Mit einem Durchflusssensor wird sie gemessen.
- **Puffer netto / reicht bis:** aus dem Temperaturverlauf, mit 1,163 Wh pro Liter und Kelvin
- **Bilanz:** aus den Langzeit-Statistiken von Home Assistant. Der Netzanteil zählt nur, wenn Strom bezogen wird. Strom aus dem Hausspeicher zählt als PV.
- **Öl:** Die Brennerlaufzeit kommt aus der Stromaufnahme. Liter = Laufzeit × Düsendurchsatz.
- **Bitcoin-Ertrag:** geschätzt aus Energie, Effizienz und Netzwerk-Schwierigkeit (3,125 BTC pro Block, ohne Gebühren). Kurs und Schwierigkeit kommen von mempool.space.

## Sicherheit

> ⚠️ Die Integration ersetzt keine hardwareseitige Absicherung.

Ein wassergekühlter Miner braucht zusätzlich:
- einen Strömungs- oder Temperaturwächter direkt am Miner
- die Abschaltung in Braiins OS (Chip-Temperatur)
- ein Sicherheitsventil und einen Ausgleichsbehälter im Wasserkreis

Die Software-Notabschaltung hängt davon ab, dass Home Assistant, WLAN und die Shellys laufen.

Hinweis für Deutschland: Steuerbare Verbraucher über 4,2 kW fallen unter § 14a EnWG. Der S21 lässt sich hier auf 3,5 kW begrenzen.

## Haftungsausschluss

Nutzung auf eigene Gefahr. Keine Gewähr für Schäden an Hardware, Anlage oder Gebäude. Arbeiten an Heizung und Elektrik nur durch Fachleute.

## Lizenz

[MIT](LICENSE)
