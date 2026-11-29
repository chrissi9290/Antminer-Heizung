# S21 Heizung für Home Assistant

Eigene Vollbild-Seite in der Home-Assistant-Seitenleiste für eine Heizung mit einem Antminer S21 (Braiins OS, Wasserkühlung, Pufferspeicher), dazu Kamin, Ölheizung und Heizkreis.

## Reiter

**🔥 Übersicht**
- Anlagenschema mit PV, Miner, Kühlkreis und Puffer. Im Kühlerbetrieb zeigt es den Notkühler.
- Leistungsring, Schalter für Automatik und Miner, Betriebsart **Puffer / Kühler** (für von Hand umgestellte Hähne; die Integration stellt dafür `select.s21_heizung_betriebsart` bereit), drei Regel-Modi
- Wärme in den Puffer: gemessen oder geschätzt, Puffer netto, „voll in …“, gespeicherte kWh
- Bilanz für heute, Monat (mit Kalender) und 12 Monate, PV-Prognose, Miner-Gesundheit mit Wartungszähler, Zeitleiste
- Verläufe über 24 h, 7 Tage oder 30 Tage

**🏠 Anlage**
- Gesamtschema: Kamin, Miner, beide Puffer, Ölheizung, Heizkörper, Dreiwegeventil, mit Fluss-Animation je Kreis
- **Kamin und Ölheizung an-/abwählbar** (Schalter oben auf der Seite oder in den Einstellungen)
- **Ölbrenner über die Stromaufnahme (Shelly):** Brenner an/aus, Laufzeit, Liter, Kosten und Wärme für heute und diesen Monat (geschätzt über die Düsengröße)
- Aktive Wärmequellen, gespeicherte Energie
- Wärmepreis je kWh: Holz, Öl, Miner nach Bitcoin-Ertrag, Netzstrom
- Heute und diesen Monat erzeugt: Miner und Kamin
- Temperaturen des Heizsystems über 24 h

**⛏️ Mining**
- Hashrate, Effizienz, Leistung und Board-Temperaturen über 7 oder 30 Tage
- Effizienzkurve mit „Sweet Spot“ (J/TH je Leistung)
- Hashboards im Detail (Hashrate, Temperatur, Frequenz, Spannung, Chips), Lüfter, Pool

**📊 Auswertung**
- Amortisation: Investition, Vorteil seit Inbetriebnahme, voraussichtliches Datum
- Monatsbalken (Wärme aus PV, Netz und Kühlerbetrieb) mit Vorteil je Monat
- Heizperioden Juli bis Juni im Vergleich
- **Monatsbericht als PDF** (Druckdialog → „Als PDF speichern“)

**⚙️ Einstellungen**
- Regel-Grenzwerte als Schieberegler
- Preise (Strom, Öl, Holz), Anlage, Gesundheit, Investitionen, Inbetriebnahme
- **Push-Nachrichten** auf das Handy bei Notaus, Pumpenausfall oder Miner offline, mit den Knöpfen „Pumpe einschalten“ und „Miner stoppen“ in der Nachricht, dazu eine Testnachricht
- **Alle Sensoren zuordnen**, mit Live-Wert und Prüfung. Optionale Felder bleiben leer, wenn du sie nicht hast.

Oben rechts: **⛶ Wandansicht** (Vollbild für ein Tablet) und **✎** (Sensoren zuordnen).

Die Regelung steckt im Paket `packages/s21_heizung.yaml`, die Integration liefert Oberfläche, Auswertung und Push-Nachrichten.

## Voraussetzungen

- Home Assistant 2024.12 oder neuer
- [hass-miner](https://github.com/Schnitzel/hass-miner) für den S21
- Das Paket `packages/s21_heizung.yaml` unter `/config/packages/`, dazu in der `configuration.yaml`:
  ```yaml
  homeassistant:
    packages: !include_dir_named packages
  ```
- Für Push-Nachrichten die Home-Assistant-App auf dem Handy (Dienst `notify.mobile_app_…`)

## Installation über HACS

1. HACS → ⋮ → **Benutzerdefinierte Repositories** → URL dieses Repositorys, Typ **Integration**
2. **S21 Heizung** herunterladen und Home Assistant neu starten
3. Einstellungen → Geräte & Dienste → **Integration hinzufügen** → „S21 Heizung“
4. In der Seitenleiste **S21 Heizung** öffnen → **⚙️ Einstellungen** → Sensoren zuordnen und speichern

## Hinweise

- **PV-Überschuss:** Dein Netz-/PV-Sensor wird im Paket eingetragen (negativ = Überschuss). Das Paket liefert `sensor.s21_pv_uberschuss` (positiv = Überschuss), und diesen Sensor ordnest du auf der Seite zu.
- **Statistiken:** Bilanz, Kalender, Mining-Verläufe und Amortisation nutzen die Langzeit-Statistiken von Home Assistant. Die Sensoren brauchen dafür `state_class: measurement`; hass-miner- und Shelly-Sensoren haben das.
- **Kamin-Wärme:** Mit einem Wärmemengen-Sensor in kWh (z. B. vom Resol-Regler) zeigt die Seite die Kamin-Wärme pro Tag und Monat sowie den Holzverbrauch.
- **Dreiwegeventil:** Als Cover gilt „zu“ = Puffer im System. Als Schalter gilt „an“ = Puffer im System. Mit „Ventil umgekehrt“ lässt sich das tauschen.
- **Bitcoin-Ertrag:** Er ist geschätzt aus Energie, Effizienz und Netzwerk-Schwierigkeit (3,125 BTC pro Block, ohne Gebühren). Kurs und Schwierigkeit holt der Browser stündlich von mempool.space.
- **Wärmeleistung:** Mit einem optionalen Durchflusssensor wird sie gemessen, sonst als Anteil der Miner-Leistung geschätzt (Standard 90 %).
- **Wartungszähler:** Er startet, sobald du einmal „Wartung erledigt“ tippst.
- **Amortisation:** Sie schwankt mit der Jahreszeit. Die Seite zeigt zwei Hochrechnungen, einmal nach dem Tempo der letzten 30 Tage und einmal nach dem Schnitt seit Start.
- **Ölverbrauch:** Er wird geschätzt. Der Brenner gilt als „an“, sobald die Stromaufnahme in der Mitte zwischen Stillstand und Betrieb liegt (Standard 10 W / 180 W). Liter = Laufzeit × Düsendurchsatz (Standard 2,0 l/h). Am besten trägst du die Werte vom Typenschild der Düse und deine gemessenen Watt in den Einstellungen ein.
