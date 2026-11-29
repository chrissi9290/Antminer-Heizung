# S21 Heizung für Home Assistant

Eigene Vollbild-Seite in der Home-Assistant-Seitenleiste für eine Heizung mit einem Antminer S21 (Braiins OS, Wasserkühlung, Pufferspeicher).

- Anlagenschema: PV, Miner, Kühlkreis mit Pumpe, Puffer mit Füllgrad und Heizkreis, mit Fluss-Animation
- Leistungsring mit Zielmarke, Automatik- und Miner-Schalter, Moduswahl
- Kennzahlen, 24-h-Verläufe mit Tooltip, Hashboards, Pool
- Alle Grenzwerte als Schieberegler
- Notaus- und Pumpenwarnungen
- Diagnose, welche Entitäten fehlen
- Passt sich an helles und dunkles Theme sowie an Handy und Tablet an

Die **Regelung** selbst steckt im Paket `packages/s21_heizung.yaml`. Die Integration liefert die Oberfläche.

## Voraussetzungen

- Home Assistant 2024.12 oder neuer
- [hass-miner](https://github.com/Schnitzel/hass-miner), eingerichtet für den S21
- Das Paket `packages/s21_heizung.yaml` aus diesem Repository unter `/config/packages/`, dazu in der `configuration.yaml`:
  ```yaml
  homeassistant:
    packages: !include_dir_named packages
  ```

## Installation über HACS

1. HACS → ⋮ → **Benutzerdefinierte Repositories** → URL dieses Repositorys, Typ **Integration**
2. **S21 Heizung** herunterladen und Home Assistant neu starten
3. Einstellungen → Geräte & Dienste → **Integration hinzufügen** → „S21 Heizung“
4. In drei Schritten die Entitäten auswählen (Anlage, Miner, Steuerung). Felder, die du nicht hast, leer lassen.
5. In der Seitenleiste erscheint **S21 Heizung**.

Entitäten später ändern: Einstellungen → Geräte & Dienste → S21 Heizung → **Konfigurieren**.

## Manuelle Installation

Den Ordner `custom_components/s21_heizung` nach `/config/custom_components/` kopieren, neu starten und weiter ab Schritt 3.

## Hinweise

- **PV-Überschuss:** Der Sensor muss in Watt messen, positiv bedeutet Überschuss bzw. Einspeisung.
- **Füllgrad:** 0 % bei 20 °C Mitteltemperatur, 100 % bei der Abschaltgrenze „Aus bei Puffer unten“.
- **Leitungen im Schema:** Die heißere der beiden Wassertemperaturen wird oben als Vorlauf angezeigt.
- **Dreiwegeventil:** „zu“ bedeutet Puffer im System.
