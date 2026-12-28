# Änderungen – Hauszentrale

Neueste Version oben. Eine Zeile je Neuerung steht auch in der App unter „Was ist neu“.

## 8.1.1

- Öltank: „Tank einrichten / ändern“ (Form, Maße, Anzahl Behälter) wird jetzt auch angezeigt, wenn ein Füllstands- oder Ultraschall-Sensor zugeordnet ist – vorher war es dann ausgeblendet, obwohl der Abstands-Sensor die Tankform zum Umrechnen braucht

## 8.1.0

- **🔥 Öl & Wärmepumpe** – neue Seite in der Hauszentrale und Dashboard-Karte `type: custom:hauszentrale-oelwp-card` (Optionen `verlauf`, `werte`, `titel`):
  - Puffer oben/Mitte/unten als große Anzeigen (unter 45 °C blau, 45–60 °C grün, über 60 °C orange, über 75 °C rot) plus Regelwert „Puffer Mitte“ und 24-h-Verlauf
  - Wärmepumpe Ein/Aus mit Vorlauf, Rücklauf, Außentemperatur, Leistung und COP (soweit vorhanden)
  - Öl-Freigabe grün „freigegeben“ / rot „gesperrt“
  - Umschalter Automatik / Hand (`select.s21_heizung_oel_wp`) – in Hand schaltet die Automatik nichts; die Knöpfe sind nur in Hand aktiv
  - Wert-Eintragungen als Zahlen-Entitäten (`number.s21_heizung_ow_*`) direkt in der Karte änderbar: WP Puffer-Soll 50 °C, WP wieder ein unter 45 °C, WP-Sperre über Puffer Mitte 55 °C, WP-Sperre über Puffer unten/Rücklauf 55 °C, Öl frei unter 45 °C, Öl sperren über 50 °C, Frostschutz 35 °C, Mindestlaufzeit WP 20 min, Mindestzeit Öl 30 min, Meldung Puffer heiß 75 °C
- **Automatik** (⚙ › Heizung › Öl & Wärmepumpe einschalten): Wärmepumpe ein unter dem Wiedereinschalt-Wert, aus bei Soll (nach der Mindestlaufzeit) oder sofort bei der Sperre (Puffer Mitte bzw. Puffer unten/Rücklauf zur Wärmepumpe – Schutz, wenn der Kamin den Puffer auf 75–80 °C lädt). Öl frei unter dem Freigabe-Wert nur, wenn die Wärmepumpe den Puffer nicht hält (unter −5 °C außen, Puffer fällt trotz laufender WP um 1 K in 30 min, WP gesperrt/nicht erreichbar/nicht vorhanden); gesperrt über dem Sperr-Wert nach der Mindestzeit. Frostschutz: unter 35 °C immer frei. Fehlender Puffer-Fühler → Öl frei. Nach jedem Neustart: Automatik aktiv und Öl frei, bis neu entschieden ist. Meldungen: Öl freigegeben, Puffer heiß, Puffer Mitte unter Frostschutz (höchstens alle 6 h)
- Es wird ausschließlich die Freigabe (Shelly in T2) geschaltet – keine Sicherheitsfunktion der Ölheizung wird berührt
- Neue Fühler/Schalter unter ⚙ › Sensoren: „Puffer 1 Mitte“, „Puffer 2 Mitte“ (ohne Mitte-Fühler wird aus oben/unten gemittelt), „Öl-Freigabe“; „Wärmepumpe Ein/Aus“ nimmt jetzt auch eine climate-Entität (z. B. `climate.foxair` aus ha-foxair: Ein = Heizen, Aus = Off)
- Ist „Öl & Wärmepumpe“ aktiv, schaltet die Strategie den Wärmepumpen-Freigabeschalter nicht mehr (keine Doppelregelung)

## 8.0.0

- **🧠 Hausverstand** (neue Seite): plant Hausspeicher, Miner, Wärmepumpe und Puffer **gemeinsam** für 48 Stunden (dynamische Programmierung über Speicher-Ladestand und Puffer-Wärme) – Ziel geringste Kosten, der Wärmebedarf wird immer gedeckt (fehlt Wärme, rechnet er mit Öl/Kamin zu deren Preis). Rechnet alle 15 Minuten neu und zeigt im selben Modell zum Vergleich „bisherige Regelung“ (Energieplan + Fahrplan) und „nichts tun“, mit Diagramm und kurzen Sätzen, was er vorhat
- **Erst vergleichen, dann steuern:** standardmäßig nur Vergleich. „Hausverstand steuern lassen“ übernimmt die Speicher-Aktion (laden/halten/normal) und die Miner-Leistung der aktuellen Stunde; Handbetrieb, negative Preise, Notaus und alle Sicherheitsgrenzen bleiben vorrangig (⚙ › Strom & Speicher › Hausverstand; Mining-Ertrag optional als Einnahme)
- **🎛️ Spielwiese:** größerer Speicher, mehr PV, Miner-/Wärmepumpen-Leistung, Puffergröße und -höchsttemperatur, Öl-/Kaminpreis, fester Strompreis – durchgerechnet für die nächsten 48 h oder für bis zu 90 aufgezeichnete Tage (rollend, wie im echten Betrieb), mit Hochrechnung aufs Jahr
- **📏 Vergleich mit Richtwerten** (ohne Server): Autarkie, Eigenverbrauch, nächtliche Grundlast, PV-Ertrag gegenüber dem Üblichen, Heizwärme je m² (neue Einstellung Wohnfläche), Miner-J/TH gegenüber Herstellerangabe, Speicher-Wirkungsgrad – mit Ampel und Tipp
- **🩺 Selbstlernende Fehlerdiagnose:** täglich um 11 Uhr; mehr Wärmebedarf als gelernt (3 Tage > 15 %), Grundlast-Sprung, Speicher trotz Sonne nicht voll → Push und Logbuch. „Passt so“ macht die Prüfung für dieses Haus unempfindlicher
- **📜 Rezepte:** eigene Regel-Einstellungen als JSON-Rezept speichern und weitergeben; drei eingebaute Rezepte. Beim Übernehmen Vorschau mit Abwählen einzelner Werte und Sicherung des alten Stands; Passwörter, Tokens, Adressen, Sensoren, Preise und Anlagendaten kommen nie in ein Rezept

## 7.5.0

- **Wochenbrief** (sonntags 18 Uhr) und **Monatsbrief** (am 1. um 9 Uhr) als Push: gespart, Sonne, Netzbezug, Autarkie, Miner-Wärme, Vergleich zur Vorwoche/zum Vormonat, offene Pinnwand-Notizen (⚙ › Push-Nachrichten)
- **Duschen-Zähler:** wie viele warme Duschen noch im Warmwasser/Puffer stecken (Schichtung oben/unten, Mischung mit Kaltwasser) – auf der Familienseite, in der Puffer-Karte, als Sensor `sensor.s21_heizung_duschen`; optional Push unter X Duschen (⚙ › Warmwasser & Duschen)
- **Familien-Pinnwand** auf „👪 Familie“: jeder (auch ohne Admin-Rechte) kann Notizen anheften und abhaken, optional mit Ablaufdatum
- **„Was kostet mich …?“** (☀️ Heute): typische Vorgänge oder eigene kWh/Stunden – Kosten jetzt, beste Zeit heute und bis morgen, mit Sonnenanteil (Sonnenstrom zählt mit der entgangenen Vergütung)
- **Gäste-Links** (⚙ › Check, Sicherung & Hilfe): Seite `/hauszentrale/gast/<code>` ohne Anmeldung mit Ampel, warmem Wasser, Außentemperatur und WLAN inkl. QR-Code; läuft nach der gewählten Zeit ab, jederzeit widerrufbar
- **Sensor-Wächter:** Netz-/PV-/Haus-Sensor ≥ 2 h unverändert → Push, Speicher mit Leistungsvorgabe regeln sich solange selbst; Wasser am Miner ≥ 45 min unverändert bei laufendem Miner → Push und (abschaltbar) Notaus; Puffer-Fühler → nur Warnung (⚙ › Sensor-Wächter)
- **Negative Strompreise:** Hausspeicher wird aus dem Netz voll geladen (abschaltbar); optional Einspeisung abregeln über eine number-/switch-/button-Entität
- **Miner-Gesundheit** (📈 Effizienz): je Braiins-Miner Tageswerte für Hashrate, J/TH, heißesten Chip, Wasser-Einlass und Hashrate je Board; Warnung bei −5 % Hashrate, +5 % J/TH, +5 K Chip bei gleicher Wassertemperatur oder einem Board 15 % unter den anderen (Push höchstens wöchentlich)
- **Kostenlos laden – was bringt's?** (📈 Effizienz): gemessene kWh Auto → Haus plus Rechner (kWh je Tag, Tage je Woche, Wirkungsgrad)
- **Jahresrückblick** (📈 Effizienz): gespart, Sonne, Netz, Miner-Wärme, sonnigster und bester Tag, beste Woche, Tage ganz ohne Netz, Monate – zum Drucken
- **Neue Sensoren für Handy-Widgets & Dashboards:** `sensor.s21_heizung_ampel` (grün/gelb/rot mit Text), `sensor.s21_heizung_heute_gespart` (€), `sensor.s21_heizung_duschen`
- Eigene App: Parameter `gross=1` (125 %) oder Faktor für Wand und Tablet

## 7.4.1

- **Wanddisplay / Tablet (z. B. Shelly Wall Display):** die eigene App versteht Parameter und merkt sie sich auf dem Gerät (auch über die Anmeldung hinweg): `ansicht=` familie | heute | overview | speicher | raeume | kompakt | wand (große Wandansicht), `zurueck=` Sekunden ohne Berührung bis zur Rückkehr zur Startansicht, `leiste=0` blendet die Knöpfe unten rechts aus. `ansicht=normal` setzt zurück. Beispiel: `http://192.168.1.99:8123/hauszentrale?ansicht=familie&zurueck=120&leiste=0`

## 7.4.0

- **Neue Seite „📋 Logbuch“**
  - **Testprotokoll:** 16 Funktionen, die an echter Technik bestätigt werden sollten (Hoymiles lokal, Speicher-Modus, Mittagsspitze, Start abfangen, Fertig-Meldung, Fenster vermutet, Wetter-Aktion, Nacht-Sicherung, Rauchmelder-Sperre, Stromausfall, §14a, Bidi, Push, App …). „Zuletzt ausgelöst“ trägt die Hauszentrale selbst ein, du setzt ✓/✗ und eine Notiz (gespeichert)
  - **Zeitleiste „Was hat die Hauszentrale gemacht?“:** jeder schaltende Dienstaufruf (lesbar mit Gerätenamen und Wert), Speicher-Modus (lokal/Cloud), Mittagsspitze, Konflikt, Heizungs-Hinweise, Fenster vermutet, Haushaltsgeräte, Push-Nachrichten, Rauchmelder, Stromausfall, §14a, Wetter, Sicherungen – gleiche Einträge innerhalb 10 min zusammengefasst, 7 Tage gespeichert, filterbar
  - **Lern-Bericht:** Grundlast nachts (mit Trend), Puffer-Abkühlung, Wärmebedarf des Hauses bei −10/0/+10 °C und Heizgrenze, Heizkurve, Wärmetauscher, Speicher-Wirkungsgrad (seit Nullstart), PV-Prognose-Abweichung, angepasste Fenster-Erkennung – jeweils mit Tipp und „wie belastbar“
  - **Fehlerbericht herunterladen:** Diagnose, Selbsttest, Fehlerprotokoll, Zeitleiste 48 h, Testprotokoll und Geräte – Passwörter, Tokens, Seriennummern und Adressen geschwärzt. Neue Schnittstelle `s21_heizung/ereignisse`
- **Eigene App: mehrere Häuser** – Knopf „🏠“ unten rechts: weitere Home Assistants (mit Hauszentrale) per Adresse und langlebigem Zugriffstoken hinzufügen, prüfen und umschalten
- **Zählerstand per Foto** (Haushalt › Zähler, manuelle Zähler): Foto aufnehmen, Ziffern werden im Browser erkannt (Tesseract, beim ersten Mal aus dem Internet geladen) und plausibel zum letzten Stand vorgeschlagen; Foto bleibt zum Vergleichen sichtbar


- **Einrichtungs-Check mit Ampel** (⚙ › Check, Sicherung & Hilfe): Note 0–100 (−15 je Fehler, −5 je Hinweis) mit Ampel. Neue Prüfungen: eingefrorene Leistungssensoren (seit ≥ 3 h unverändert), PV-Erzeugung mitten in der Nacht, Speicher-Ladestand außerhalb 0–100 %, Push-Dienst fehlt oder existiert nicht mehr. Jeder Punkt hat **„Jetzt beheben“** (springt zur richtigen Seite und hebt das Feld hervor), dazu **„Test-Push senden“** (neue Schnittstelle `s21_heizung/push_test`)
- **„Warum?“ erweitert:** Speicher (Plan dieser Stunde, Mittagsspitze, Konflikt, „regelt sich selbst“, Fehler), Wallbox und bidirektionale Autos (§14a, Rauchmelder-Sperre, Ziel/Abfahrt) und auffällige Räume (Fenster offen – auch vermutet –, zu kalt) – jeweils mit Knopf „Ändern ›“
- **Übersetzungen** (Englisch, Niederländisch, Französisch, Spanisch) für Heute, Familie, Ersparnis, Mining-Bilanz, Energie-Karte, App/Tailscale, Check, Sicherungen und die neuen Einstellungen
- **Nächtliche Sicherung:** jede Nacht um 3:17 Uhr mit allem Gelernten (Einstellung „Jede Nacht automatisch sichern“, Standard an), die letzten 14 Nächte bleiben; Sicherungen vor Updates werden getrennt davon (letzte 10) aufgehoben. Liste zeigt 🌙/⬆, mit „Einspielen“, Download und „Jetzt sichern“
- **Nur beobachten – Simulations-Bilanz:** „Hättest du sie machen lassen: rund X € in N Tagen“ – Schätzung aus dem Energieplan (Mittel der stündlich gerechneten Plan-Ersparnis gegenüber „nichts tun“), dazu die Zahl der Schaltvorgänge. Wird gespeichert
- **Tarif-Vergleich:** Verbrauchsprofil aus den eigenen Stundenwerten seit dem Nullstart; neu **Einspeisung: feste Vergütung gegen Börsenwert** zu den Uhrzeiten, in denen tatsächlich eingespeist wird
- **Wetterwarnung zum Haus:** DWD-Warnungen ab einstellbarer Stufe (Standard „markant“) werden eingeordnet (Sturm, Gewitter/Hagel, Starkregen, Frost/Glätte, Hitze) und kommen mit passenden Tipps aufs Handy. Optional: Raffstores/Jalousien bei Sturm hochfahren, Rollläden bei Hitze tagsüber schließen (⚙ › Wetter & Müll)

## 7.2.1

- **Fenster-offen-Erkennung ohne Kontakt** (🔧 Heizung optimieren › „Fenster-offen-Erkennung über die Temperatur“) deutlich vorsichtiger:
  - Vergleich mit dem Median vor 3–6 min statt mit dem Höchstwert – ein einzelner Ausreißer nach oben löst nicht mehr aus
  - mindestens 3 Messwerte über ≥ 3 min; ein einzelner Sprung (Messfehler, Fühlerwechsel, Thermostat offline) zählt nicht
  - nur wenn es draußen mindestens 5 K kälter ist als drinnen
  - ohne Raumfühler (nur Thermostat-Temperatur) 0,5 K höhere Schwelle und keine Erkennung, solange der Raum über dem Soll lag (der Fühler am Heizkörper kühlt nach dem Schließen des Ventils ab)
  - endet von selbst, sobald die Temperatur wieder um 0,3 K steigt
  - vermutete Fenster heißen „🪟 offen?“ / „Fenster offen? (Temperatursturz …)“; Knopf **„War nicht offen“** beendet sofort, gibt dem Raum 2 h Ruhe und macht die Erkennung dort dauerhaft 0,3 K unempfindlicher (bis +1,5 K, wird gespeichert)

## 7.2.0

- **Neue Seite „☀️ Heute“** mit vier Karten:
  - **Plan & Wirklichkeit:** je Stunde PV-Prognose gegen gemessene PV, Netzbezug, Speicher-Plan (Energieplan), Miner-Plan (Fahrplan) und Strompreis; die besten Stunden für große Geräte, Puffer voll um / nachheizen ab, geplante Haushaltsgeräte, Mittagsspitze. Neue Schnittstelle `s21_heizung/heute`
  - **Autarkie-Uhr:** 24 Stunden als Ring (grün ohne Netz, gelb teilweise, rot Netz), Tage blätterbar, aktuelle und längste Strecke ohne Netz
  - **Puffer:** Thermometer je Puffer (Farbverlauf oben/unten), nutzbare kWh über der Mindesttemperatur, „reicht ohne Nachheizen bis“ (gelernte Abkühlung), voll um / Miner-Kamin muss ran ab
  - **Wochenvergleich:** Montag bis heute gegen die gleichen Tage der Vorwoche – PV, Netz, Einspeisung, Autarkie, Ersparnis – mit einem Satz zum Warum
- **Familienansicht „👪 Familie“:** große Kacheln ohne Knöpfe – Ampel (Sonnenstrom übrig / Sonne+Speicher / Netz), warmes Wasser, Hausspeicher, Sonne heute, beste Zeit für große Geräte, heute gespart, Außentemperatur. Benutzer ohne Admin-Rechte landen beim ersten Öffnen dort
- **Dashboard-Karte „Hauszentrale – Energie auf einen Blick“** (`custom:energiezentrale-energie-card`): PV, Haus, Netz, Speicher, Wärmepumpe, Auto, Miner, Puffer, heute gespart, Ampel. In der eigenen App: Knopf „Kompakt“ zeigt diese Karte und die Kompakt-Karte (merkt sich die Wahl, auch `app.html?ansicht=kompakt`)
- **Haushaltsgeräte (🔧 Heizung optimieren › Geräte):** mit Leistungsmessung kommt „✅ … ist fertig“ (Laufzeit, kWh), sobald das Gerät 10 min ruht – auch ohne Planung. Neu **„Start abfangen“**: Gerät ganz normal einschalten; lohnt Warten (≥ 5 ct, ≥ 15 min), schaltet die Hauszentrale die Steckdose ab und zur besten Zeit wieder ein (Push „⏸ wartet bis …“). Schwelle „läuft ab … W“ einstellbar
- **Mining-Abwärme-Bilanz** (📈 Effizienz): je Monat Sats, Ertrag, Strom (davon Sonne), Stromkosten, Wärme, ersetztes Öl (€ und Liter) und das Ergebnis gegen reines Ölheizen – nur seit dem Neustart bei null
- **Jahresübersicht zum Drucken / als PDF** (Knopf in „Ersparnis seit dem Neustart“): PV, Eigenverbrauch, Einspeisung, Bezug, Akku je Monat, Vergütung und Ersparnis
- **Notfall Rauch/Gas:** sperrt zusätzlich Wärmepumpe (SG-Ready 1), Wallbox und Auto-Laden, bis der Melder frei ist (auch nach Neustart); Alarm zusätzlich an alle Handys mit der Home-Assistant-App (beides abschaltbar)

## 7.1.0

- **Eigene App (PWA):** die Hauszentrale ohne die Oberfläche von Home Assistant unter `http(s)://<home-assistant>/hauszentrale`. Einmal mit dem normalen Home-Assistant-Login anmelden (OAuth, Zugang bleibt auf dem Gerät), dann „Zum Startbildschirm hinzufügen“. Familienmitglieder mit eigenem Home-Assistant-Benutzer ohne Admin-Rechte sehen alles, können aber nichts ändern („nur ansehen“). Live-Werte über die Home-Assistant-Verbindung, automatisches Neuverbinden nach dem Aufwachen. Anleitung für **Tailscale** (Zugriff von unterwegs mit HTTPS, ohne Portfreigabe) unter ⚙ › Check & Hilfe
- **Ersparnis seit dem Neustart** (📈 Effizienz): € je Baustein – Solar direkt, Speicher, Einspeisung, Auto → Haus, Miner-Wärme (statt Öl), Wärmepumpe (statt Öl) – heute, gesamt, je Tag und ab 14 Tagen aufs Jahr. Nur aus der eigenen Energiefluss-Aufzeichnung, nichts rückwirkend. Neue Schnittstelle `s21_heizung/ersparnis`
- **Mittagsspitze abfangen** (⚙ › Solar & Speicher): reicht die PV-Prognose sicher für einen vollen Speicher (Überschuss ≥ 1,4 × freier Platz), laden die per Leistungsvorgabe geregelten Speicher (z. B. Zendure) zwischen „von“ und „bis“ nur mit dem Teil der Einspeisung über der Grenze (automatisch: Einspeisegrenze − 300 W bzw. halbe Anlage). Danach wird wieder alles geladen. Bei Nulleinspeisung aus. Hinweis auf der Speicher-Seite
- **Hoymiles HYS/HAS/HYT: Betriebsart lokal umschalten** – neues Häkchen beim DTU-Stick. Eigenverbrauch/Halten/Zwangsladen werden über `hoymiles-wifi` direkt am Stick gesetzt; klappt das nicht, schaltet die Cloud wie bisher. „Testen“ zeigt, womit zuletzt geschaltet wurde
- Energiefluss: Strom aus dem Auto ins Haus (bidirektional) ist eine eigene Quelle „Auto → Haus“ (vorher als Netzbezug gezählt)
- GitHub: jede neue Version bekommt automatisch ein Release mit diesen Notizen – HACS zeigt dann Versionsnummer und Versionshinweise

## 7.0.6

- **Solar-Seite: eigene Aufzeichnung statt Energie-Dashboard** – die Energiefluss-Bilanz der Hauszentrale speichert jetzt je Stunde PV, Netzbezug, Einspeisung, Akku laden/entladen (kWh); Tagesverlauf, 7/30 Tage, 12 Monate und „Bilanz & Amortisation“ rechnen nur damit, also ab dem Neustart bei null. Neue Schnittstelle `s21_heizung/eigene_energie`. Bilanz zeigt „Seit …“ und rechnet erst ab einem Monat Aufzeichnung aufs Jahr hoch

## 7.0.5

- Hoymiles lokal: Seriennummern werden direkt vom Protobuf-Objekt genommen und als Ganzzahl übergeben (vorher Text aus der JSON-Umwandlung → „required argument is not an integer“); Wechselrichter-Seriennummer aus der Geräteliste des Sticks; Fehlermeldung mit Schritt (Stick-Info / Wechselrichter suchen / Daten lesen) und den gefundenen Seriennummern; nach einem Fehler wird beim nächsten Mal neu gesucht

## 7.0.4

- **Umladen zwischen Speichern erkennen:** lädt ein Speicher (> 200 W), während ein anderer abgibt, länger als 90 s → rote Meldung auf der Speicher-Seite mit Ursache (z. B. „Zendure regelt sich selbst – nur lesen“) und Knopf „… von der Hauszentrale regeln lassen“ (schaltet „steuern“ ein; dann greift der Schutz gegen Umladen aus 7.0.2); Eintrag im Geräte-Protokoll

## 7.0.3

- **Hoymiles HYS/HAS/HYT: Werte lokal vom DTU-Stick** über die Bibliothek `hoymiles-wifi` (wird von Home Assistant automatisch installiert, keine weitere Integration): neues Feld „DTU-Stick lokal – IP“; Abfrage alle 35 s (nicht schneller – sonst kann der Stick die Cloud-Verbindung verlieren); Ladestand, Akku, Netz und PV werden aus den Feldnamen erkannt, bei Bedarf selbst festlegbar („Felder lokal“, mit Faktor und Vorzeichen); „Testen“ zeigt Quelle, erkannte Felder und alle lokalen Rohdaten. Die Cloud wird nur noch alle 5 min gelesen (Betriebsart, Rechte) und springt ein, wenn lokal nichts kommt. Steuern weiter über die Cloud

## 7.0.2

- **Kein Umladen zwischen Speichern:** Die per Leistungsvorgabe geregelten Speicher (z. B. Zendure) rechnen heraus, was andere Speicher (eigene Automatik, Cloud-Betriebsarten wie Hoymiles) gerade laden bzw. abgeben – sie decken nur noch den echten Hausbedarf und laden nur aus echtem Überschuss. Eintrag im Geräte-Protokoll, wenn dadurch Leistung zurückgehalten wird
- Speicher mit Betriebsarten (Hoymiles): lädt er trotz „Normal/Halten“ aus dem Netz oder aus einem anderen Speicher, wird die Betriebsart erneut gesendet (höchstens alle 10 min) – die Cloud übernimmt Umschaltungen manchmal nicht beim ersten Mal

## 7.0.1

- PV-Rollen (Solaranlage 1–5): negative Werte gelten als 0 (PV verbraucht nichts – negativ ist z. B. die Wechselrichter-Leistung eines Hybrid-Wechselrichters, der aus dem Netz lädt); dadurch stimmt der Hausverbrauch wieder (vorher 0 W); Hinweis auf der Speicher-Seite mit dem betroffenen Sensor
- Kapazität je Speicher: bei Geräten der Hauszentrale die Kapazität des Geräts (vorher die des Speicher-Platzes – nach dem Zusammenlegen der Doppelten waren 16 und 10 kWh vertauscht); gilt für Anzeige, gemeinsamen Ladestand und Energieplan

## 7.0.0

- **Neu starten bei null** (⚙ › Check & Hilfe): löscht Einstellungen (Werkszustand), Grenzwerte, Statistiken, Zähler, Rekorde, Rückblick, Energiefluss-Bilanz, Auto-/Speicher-Zähler, Wärmetauscher-Messungen und alles Gelernte; legt das CSV-Archiv beiseite und löscht auf Wunsch den Verlauf/die Langzeit-Statistik der eigenen Hauszentrale-Entitäten in Home Assistant (zugeordnete Sensoren bleiben unberührt). Die Sensor-Zuordnung bleibt, Geräte (mit Zugangsdaten) und Push-Dienst auf Wunsch. Vorher automatische Sicherung mit allem (unter „Automatische Sicherungen“ wieder einspielbar). Bestätigung durch Eintippen von „NULL“; danach startet die Hauszentrale neu, auf Wunsch mit dem Einrichtungs-Assistenten

## 6.9.1

- **Hoymiles HYS (Cloud):** Akku-Richtung aus `flows` (in: 10 = lädt, out: 10 = gibt ab), ohne Akku-Eintrag aus `real_power` (negativ = lädt aus dem Netz); PV aus `pv_power`, sonst Wechselrichter-Leistung + Ladeleistung, nie negativ (vorher wurde `real_power` als PV angezeigt – beim Laden aus dem Netz z. B. −2,8 kW); Zeitstempel der Cloud-Werte auf der Speicher-Seite (Cloud erneuert nur etwa alle 5 Minuten); „Testen“ zeigt PV, Netz, Stand und die Rohdaten
- Doppelte Cloud-Geräte: gleiches Konto + Treiber gelten als dieselbe Anlage, wenn bei einem die Anlagen-Nummer fehlt

## 6.9.0

- **Wärmetauscher-Check** (Seite Effizienz): Abstand warm (Miner-Vorlauf − Puffer-Vorlauf) und kalt, LMTD, übertragene Leistung (Durchfluss × Wärmekapazität × Spreizung, sonst Miner-Leistung × Wasseranteil), Übertragungsfähigkeit UA in W/K; nur im ruhigen Betrieb (Miner > 10 min, Leistung stabil), Tagesmedian, Neuzustand = erste 7 Tage oder per Knopf; Push (höchstens monatlich), wenn bei üblicher Leistung mehr als 3 K (einstellbar) zusätzlicher Abstand nötig ist; Wärmekapazität einstellbar (Glykol)
- **§14a:** Dimmsignal begrenzt jetzt auch Wallboxen (Strom), ladende Autos (bidirektional) und hebt die Wärmepumpe nicht an (SG-Ready, Überschuss-Meldung 0); Budget = Grenze − Wärmepumpe für die Autos, der Miner bekommt, was übrig bleibt. **Modul 3** (Netzentgelt nach Uhrzeit) wird jetzt auch bei festem Tarif und Preis-Sensor in Energieplan und aktuellem Preis berücksichtigt
- **Stromausfall-Ablauf:** Erkennung über Rolle „Netz ausgefallen / Inselbetrieb“ oder „Netzspannung“ (unter 180 V für 10 s); Miner aus und gesperrt, Wallboxen/Autos laden nicht (V2H ins Haus bleibt), Wärmepumpe gesperrt (einstellbar), Heizstab und eigene Schalter aus; nach 2 min stabilem Netz wieder an; Push bei Beginn (mit Restlaufzeit) und Ende. Karte „Wenn der Strom ausfällt“ auf der Speicher-Seite mit Restlaufzeit aus Speichern + Auto
- **Auto-Wochenplan:** je Wochentag Abfahrt und Ziel-Ladestand (leer = keine Abfahrt), gilt für Abfahrt-Sichern, Entladegrenze und Energieplan; Zähler „Auto → Haus“ und „zu Hause geladen“ (je Tag, 60 Tage, bleibt über Neustarts) mit gespartem Netzstrom
- **Sicherung:** mit allem Gelernten (wird beim Einspielen zurückgeschrieben, die Hauszentrale lädt neu) und Option „ohne Passwörter“; beim Einspielen einer solchen Sicherung bleiben die gespeicherten Passwörter erhalten. Dateiname „hauszentrale-sicherung-…“

## 6.8.0

- **Anlage:** Puffer-Seite des Wärmetauschers zeigt wieder „Wasser Miner 1/2“ (oder eigene Fühler „Wärmetauscher → Puffer“), die Miner-Seite die neuen Fühler „Miner Vorlauf/Rücklauf“; Miner-Vorlauf zählt beim Übertemperatur-Notaus mit
- **Speicher doppelt:** gleiche Geräte (Art, Treiber, Adresse/Seriennummer/Zugang) werden beim Laden und Speichern zusammengelegt; beim Anlegen auf der Speicher-Seite wird ein vorhandenes Gerät ersetzt statt doppelt angelegt; Speicher-Plätze, die auf gelöschte Geräte zeigen, werden frei und nicht mehr angezeigt
- Hinweis bei „Steuerung“: verbunden, aber nur lesen → „steuern“ anhaken
- **Bis zu 5 Batteriespeicher** (Speicher 4/5: Ladestand, Leistung, Kapazität, Vorzeichen) und Auswahl „Wie viele Batteriespeicher?“ (automatisch oder 1–5); „Wie viele Solaranlagen?“ (1–5) jetzt unter Einstellungen › Solar & Speicher, auch ohne eigene Prognose

## 6.7.0

- **Bidirektional: Hausspeicher aus dem Auto füllen** – Leistung (Standard 3.500 W) und Ziel (Standard 95 %) einstellbar; fährt sanft hoch, nimmt zurück, sobald Strom ins Netz ginge, Hysterese 3 %, Fahrreserve gilt immer
- **„Ich lade auswärts / auf Arbeit“:** kein Netzladen zu Hause (Abfahrt, Reserve, Energieplan), Autostrom wird nicht „aufgehoben“, sondern immer zuerst genutzt (Auto vor Hausspeicher)
- Beides auch im Einrichtungs-Assistenten
- **Seite 🏠 Anlage:** Wärmetauscher zwischen Miner und Puffer (sichtbar, wenn die Wärmetauscher-Pumpe oder einer der neuen Fühler zugeordnet ist); neue Rollen „Miner Vorlauf → Wärmetauscher“, „Miner Rücklauf ← Wärmetauscher“, „Wärmetauscher → Puffer Vorlauf“, „Puffer → Wärmetauscher Rücklauf“ (ohne eigene Fühler weiter aus „Wasser Miner 1/2“); Vorlauf-Leitungen warm (Bernstein → Rot), Rücklauf-Leitungen blau, mit Fluss-Animation – auch bei Kamin, Wärmepumpe, Kessel und Heizkreis

## 6.6.0

- **Bidirektionales Laden (V2H / V2G):** neue Geräteart „Bidirektionale Wallbox“. Vorgabe in W (+ laden / − entladen) mit Fahrreserve (nie darunter), Ziel-Ladestand zur Abfahrt (Wochentage wählbar; notfalls wird rechtzeitig mit voller Leistung geladen, vor der Abfahrt nur so tief entladen, wie bis dahin wieder nachgeladen werden kann), Modi V2H / nur PV / schnell / aus, „Hausspeicher zuerst“ (Totband und sanftes Zurücknehmen, damit beide nicht gegeneinander regeln), kleinste Lade-/Entladeleistung, Anlauf-/Abschaltverzögerung beim PV-Laden; ohne Auto-Ladestand wird nie entladen
- **Anbindung:** Modbus TCP mit eigenen Registern (Leistung, Ladestand, steckt, Vorgabe, Start-/Stopp-Folgen), MQTT (Themen, JSON-Feld) und HTTP/JSON – ohne fremde Integration. Katalog mit Hinweisen zu Quasar 2, BMW Wallbox Professional, E3/DC EDISN, ambiCHARGE, Kathrein KWB, SALIA/Mobilize
- **Energieplan:** je Auto ein Stundenplan – laden in den günstigsten Stunden vor der Abfahrt (PV-Überschuss zählt zuerst), „aufheben“ wenn Netzstrom jetzt billig und später deutlich teurer ist (Wirkungsgrad und Verschleiß eingerechnet), V2G-Einspeisung nur wenn eingeschaltet und ab einstellbarem Preis/Ladestand; bei DWD-Unwetterwarnung bleibt das Auto voll
- Einrichtungs-Assistent (Schritt E-Auto), Seite 🧩 Geräte (Formular, Modus-Knöpfe, Verbindungstest), Seite 🔋 Speicher (Karte „Auto als Speicher“), Energiefluss (Auto → Haus), Sensoren `sensor.hauszentrale_<auto>_leistung` und `_soc`
- Hinweis zu V2G: Smart Meter, Anmeldung beim Netzbetreiber, VDE-AR-N 4105:2026-03, MiSpeL

## 6.5.0

- **Öltank-Sensor:** neue Rolle „Öltank Ultraschall-Abstand“ (cm → Liter über die Tankform), weiterhin „Öltank Füllstand“ (l/%). Einmal am Tag (einstellbar, Standard 4 Uhr) ein Median-Wert als Messung → Verbrauch zwischen den Tagen, Ø je Tag (7/30 Tage), Monate, Gradtage; Tankungen werden am Anstieg erkannt und eingetragen; Rauschen erzeugt keinen Schein-Verbrauch mehr
- **Öl-Bestellhelfer:** Bestell-Datum aus Stand, Verbrauch, Reserve und Lieferzeit, Push „Heizöl bestellen“, passende Menge
- **ESP-Baukasten:** A02YYUW (UART) neben JSN-SR04T, PZEM-004T, Wärmemengenzähler (2 Fühler + Durchfluss), Anlagendruck (0,5–4,5 V), Thermoelement MAX6675, 230-V-Optokoppler (Brenner/Pumpe/Verdichter läuft), Wassermelder; je Baustein „Wofür in der Hauszentrale“, Einkaufsliste mit Richtpreisen, Übersicht „Was kann ich bauen?“; Anleitung in `docs/ESP-Bausteine.md`
- **Morgen-Briefing** (Übersicht + optional Push zur gewählten Uhrzeit)
- **Effizienz:** Stromrechnung im Voraus (Abschlag vs. Hochrechnung), Einspeise-/Bezugs-Check gegen Zählerstände (neue Rollen „Stromzähler Bezug/Einspeisung“), Tarif-Vergleich (feste und dynamische Tarife, Börse der letzten 4 Wochen gewichtet mit dem eigenen Verbrauchsprofil), hydraulischer Abgleich je Raum

## 6.4.0

- **Seite 📈 Effizienz:** Autarkie-Ziel (Jahr/Monat/Heute, Netzstrom je Verbraucher), Dauerverbraucher (Grundlast 1–5 Uhr, Kosten im Jahr, Trend, je Shelly/Tasmota-Gerät), PV-Gesundheit, Wärmepumpe (Takten mit Rat, Effizienz und Abtauen je Monat, Arbeitszahl), Heizkurven-Vorschlag aus Räumen und Vorlauf, „Was wäre wenn?“ (mehr kWp, dynamischer Tarif, Wärmepumpe statt Öl/Gas)
- Wärmepumpen-Messung (COP je Außentemperatur, Takten, Abtauen) läuft jetzt für jede Wärmepumpe mit Messwerten, nicht nur mit Puffer-Strategie
- **Warmwasser mit Sonnenstrom** (Heizstab-Schalter oder „Warmwasser einmal laden“ der Wärmepumpe, Zeitfenster, Ziel, Verzögerungen)
- **Dashboard-Karte** `custom:energiezentrale-heizung-card` („Heizung live“)
- Korrekturen „Heizung live“: Füllstand wie Seite Anlage, Kessel „heizt (Regulär)“ bei getrenntem Puffer, Vorlauf-Beschriftung, Sonne mit Erzeugung statt negativem Überschuss, Außentemperatur auch aus Wetter, lesbare Beschriftung; Seite Anlage erklärt 0 % („nutzbar ab … °C“)
- Wallboxen fließen in den Energiefluss ein
- **Hoymiles HYS:** Anmeldung über Web-, Installer- und S-Miles-Home-Profil sowie alte Anmeldung; genaue Fehlermeldung je Versuch; 60 s Zeit für Cloud-Antworten (vorher 12 s – häufigste Ursache für „keine Verbindung“); Betriebsart wird seltener abgefragt

## 6.3.0

- **Was kostet die Wärme gerade?** (Fahrplan): Kosten je kWh Wärme für alle gewählten Heizungen – Wärmepumpe mit COP je Außentemperatur (gelernt aus Strom-/Wärmezähler, sonst Datenblatt A2/W35 und A7/W35 mit Vorlauf-Korrektur), Miner (Strom − Bitcoin-Ertrag), Heizstab, Öl, Gas, Pellets, Holz, Fernwärme; Auswahl per Antippen, WP-Strom wahlweise eigener Tarif oder Hausstrom/Börse; Prognose heute/morgen; Hinweise, was für eine genaue Rechnung fehlt
- „Lohnt sich das?“ vergleicht den Miner jetzt mit der günstigsten automatisch laufenden Heizung – also auch mit der Wärmepumpe bei der aktuellen Außentemperatur
- **Neues Design** (Modern, Akzentfarbe wählbar; Klassisch weiter verfügbar)
- **Heizung live** in der Übersicht: alle Wärmequellen, alle Puffer (1–3) und Warmwasser mit Füllstand und Temperaturen, Heizkreise
- **Übersicht anpassen:** Karten aus-/einblenden und sortieren

## 6.2.0

- **Hoymiles HYS-LV / HAS-LV / HYT-HV direkt** (Treiber „hoymiles_cloud“): Werte und Betriebsart über die S-Miles Cloud – Normal = Eigenverbrauch mit Mindest-Ladestand, Halten = Reserve auf aktuellem Ladestand, Laden = Zwangsladen bzw. Notstrom-Modus bis zum Ziel. Schaltet nur bei Änderung. Erkennt fehlende Bedienrechte des Kontos und erklärt die Lösung. Neue Abhängigkeit: `argon2-cffi` (für die S-Miles-Anmeldung)
- **Anleitungen** Schritt für Schritt im Einrichtungs-Assistenten, auf der Speicher-Seite und unter Geräte – für Speicher, Wallboxen und Wärmepumpen
- **Mehrere Speicher**: Speicher mit Leistungsvorgabe teilen sich die Regelung nach verfügbarer Energie bzw. freiem Platz und Rangfolge – kein Gegeneinander-Regeln mehr; im Assistenten lassen sich mehrere Speicher übernehmen (Speicher 1–3)
- **Wallboxen direkt**: go-e (API v2), KEBA (UDP), Alfen (Modbus), openWB 2.x (Modbus), Easee (Cloud); Modi PV / Min+PV / Schnell / Aus, Start- und Stoppverzögerung, 1/3-Phasen-Umschaltung, optional Vorrang vor dem Hausspeicher
- **Wärmepumpen direkt über Modbus**: Lambda und iDM bekommen laufend den PV-Überschuss; Stiebel Eltron (ISG) und NIBE S-Serie über SG-Ready per Modbus; folgt Energieplan, Strategie und §14a-Sperre
- **Notstrom-Reserve bei Unwetter**: amtliche DWD-Warnungen (über Bright Sky) für den Standort; Reserve wird gehalten bzw. vorher geladen; Handbetrieb 12 h
- **Speicher-Rechner**: „Lohnt sich ein (größerer) Speicher?“ aus den gemessenen Stundenwerten, mit Amortisation

## 6.1.0

- **Neue Seite „🔋 Speicher“:** Wechselrichter und Batterien als Live-Bild (PV, Haus, Netz, bis zu 3 Speicher mit Füllstand, Leistung, kWh und Restlaufzeit); Steuerung mit Automatik/Laden/Halten/Normal, Dauer, Ladeziel und Grenzen; Plan der nächsten 24 Stunden; Einrichtung mit Hersteller-Auswahl, Verbindungstest, Probelauf und „Speichern & zuordnen“ – direkt verbunden oder über Home-Assistant-Entitäten mit Steuerungsart
- Energieplan und Einstellungen verweisen für die Speicher-Einrichtung auf die neue Seite

## 6.0.0 – Energiemanager für alle

- **Neuer Einrichtungs-Assistent, Energie zuerst:** PV, Speicher, Wärmepumpe, E-Auto, Heizung – Miner als Bonus; Stromtarif mit Anbieter-Auswahl, Speicher mit Hersteller-Auswahl und Verbindungstest
- **Speicher direkt verbunden** (eigener Modbus-Client, ohne fremde Bibliothek): SMA Smart Energy und Sunny Boy Storage, Huawei SUN2000/LUNA2000, Sungrow SH, Fox ESS H3, Marstek Venus (Gen 2/3, auch RS485-Wandler), Victron ESS, Fronius GEN24 und andere SunSpec-Speicher; Zendure SolarFlow/Hyper über die lokale Schnittstelle; Hoymiles MS-A2 über MQTT; „eigene Register“ für alle anderen Modbus-Geräte. Balkonspeicher werden auf Nulleinspeisung geregelt. Verbindungstest, Probelauf mit Vorzeichen-Prüfung, „Nur beobachten“ wird beachtet
- **Shelly (Gen 1–4), Tasmota, ESPHome (web_server) direkt:** Werte als `sensor.hauszentrale_…`, Schalter als `switch.hauszentrale_…`
- **Strompreise selbst geholt:** energy-charts.info (Fraunhofer ISE, alle wichtigen Gebotszonen), aWATTar, Tibber (Endpreise mit Zugangsschlüssel); Anbieter-Vorlagen für DE, AT, NL, BE, Skandinavien, PL; Endpreis = Börse × MwSt + Aufschlag; **§ 14a Modul 3** (Netzentgelt nach Uhrzeit, je Quartal)
- **Energieplan:** Verbraucher mit Frist (E-Auto mit Ladestand, Warmwasser mit Legionellen-Tag, Heizstab, Sonstiges) werden in die günstigsten/sonnigsten Stunden gelegt und geschaltet; das E-Auto wird nicht aus dem Hausspeicher geladen; Speicher-Steuerungsart „direkt verbunden“
- **Plan gegen Wirklichkeit:** tägliche Nachrechnung (Kosten, Sonne, Verbrauch), Selbstkorrektur des Verbrauchs, gemessener Speicher-Wirkungsgrad fließt in den Plan
- **Box-Check** auf der Seite Geräte & System
- README neu: Energie zuerst, Miner als Bonus

## 5.9.0

- **⚡ Energieplan (eigener Energiemanager):** plant bis zu 48 h voraus mit Strompreis (Börse, fehlende Stunden aus gelerntem Muster), PV-Prognose je Stunde, gelerntem Hausverbrauch und geplantem Miner-Netzstrom; Hausspeicher je Stunde *normal / halten / aus dem Netz laden* per dynamischer Programmierung über den Ladestand (mit Wirkungsgrad, Abnutzung je kWh und ruhigem Plan); jede Stunde mit Begründung, Ersparnis gegenüber „ohne Plan“, Diagramm und Liste „Was geplant ist“; rechnet alle 15 min mit dem echten Ladestand neu
- **Speicher-Steuerung** wahlweise über Schalter (Netzladen + Entladesperre), Betriebsart-Auswahl des Wechselrichters, Reserve/Mindest-Ladestand oder eigene Skripte – oder nur als Empfehlung
- **Wärmepumpe nach Preis und Sonne:** verschiebbarer Teil des Tagesverbrauchs (Tagesverbrauch je Außentemperatur gelernt) in günstige/sonnige Stunden, SG-Ready-Empfehlung bzw. Sperre; **Räume** auf Wunsch etwas wärmer/kühler und früher vorheizen
- **Von Hand:** Speicher laden/halten/normal, Wärmepumpe anheben/sperren für 1–24 h; **feste Zeitfenster** im Fahrplan
- Seite **Fahrplan** jetzt auch ohne Miner; Selbsttest prüft die Energieplan-Einrichtung
- Ersetzt „Speicher aus dem Netz laden“, solange der Energieplan eingeschaltet ist

## 5.8.0

- **Neue Seite „🧩 Geräte & System“:** Geräte und Dienste direkt in der Hauszentrale hinzufügen – über die Einrichtungs-Assistenten von Home Assistant, ohne Home Assistant zu öffnen; im Netz gefundene Geräte mit einem Klick übernehmen; Zigbee anlernen (ZHA und Zigbee2MQTT); Geräte umbenennen und Räumen zuordnen (auch neue Räume); Dienste neu laden, Optionen ändern, entfernen; Updates installieren, Datensicherung, Neustart
- **Box-Modus:** Hauszentrale als einzige Oberfläche – Seitenleiste von Home Assistant aus, Hauszentrale als Startseite, jederzeit kurz einblendbar
- **Anleitung „Hauszentrale-Box“** für Raspberry Pi im README

## 5.7.1

- Öl-Messungen, Tankungen und Zählerstände auch **nachträglich mit Datum** – alles wird neu durchgerechnet; Liste aller Eingaben mit Löschen; Hinweis bei Zählerständen, die kleiner sind als davor

## 5.7.0

- **Verbrauchs-Auswertung** für Öl, Gas, Strom, Wärmepumpe, Wasser: Ø je Tag, Hochrechnung mit Kosten, Monate mit Vorjahr, Zeiträume zwischen den Eingaben, Jahre; bei Heizung Grundlast und Verbrauch je Gradtag; Gas in kWh; Wärmepumpe mit JAZ
- **ESP-Sensor-Baukasten:** DS18B20, Öltank per Ultraschall (in Litern), Stromzähler-Lesekopf (SML), Impulszähler, Raumklima, Taster, Relais
- **Sicherheitswächter** direkt am ESP (Notaus bei Übertemperatur, Fühlerausfall, optional ohne Home Assistant)
- **Notfall-Mappe** zum Ausdrucken
- **Bericht für den Heizungsbauer** zum Ausdrucken oder als PDF

## 5.6.0

- **Öltank ohne Sensor:** Form, Maße oder Typenschild-Inhalt und Anzahl verbundener Behälter eintragen, alle paar Wochen die Füllhöhe messen – die Hauszentrale rechnet die Liter aus (auch liegende Rundtanks und Peiltabellen), zeigt den Tank als Bild, verbucht den Verbrauch zwischen den Messungen und vergleicht ihn mit der Brenner-Schätzung

## 5.5.0

- **Kamera- und Klingel-Melder selbst wählen:** je Kamera eigene Melder, alle Auswahllisten mit Suche und „alle anzeigen“; Ereignis-Entitäten (`event.*`) lösen aus
- **Akku-Gesundheit:** gemessene Kapazität je Speicher, Gesundheit in %, Vollzyklen, Wirkungsgrad, Vergleich mit dem Vorjahr
- **PV-Wächter:** schwache Uhrzeiten (Verschattung) und Monatsvergleich mit dem Vorjahr (Verschmutzung, Alterung)
- **Tarif-Check:** zusätzlich eigener Wärmepumpen-Tarif
- **Kalender:** Regeln für Urlaub, Gäste, Homeoffice … (Räume, Anwesenheit, Warmwasser)
- **Eigenes Datenarchiv:** CSV je Monat unter `config/s21_heizung_archiv`, Download einzeln oder als ZIP

## 5.4.2

- README neu: die Hauszentrale als Ganzes (PV & Strom, Mining, Heizung & Wärmepumpe, Zuhause, Lernen, Displays) mit neuen Bildern; Änderungen stehen jetzt in CHANGELOG.md
- Leerer oranger Balken oben auf der Übersicht entfernt

## 5.4.1

- „Heizung optimieren“ und „Zuhause“ luden nicht (Fehler „expected str at 'id'“) – behoben; damit funktionieren auch Szenen, Geräte-Start, Zeitplan übernehmen und Raumfühler speichern
- Vorzeichen je Hausspeicher einstellbar (Einstellungen › Hausspeicher)

## 5.4 – Ansichten: ESP-Displays & Menü

Neue Seite **🎛️ Ansichten**:

- **Display-Baukasten** für ESPHome – 12 gängige Displays (OLED, TFT, Cheap Yellow Display mit Touch, TTGO T-Display, E-Paper), mehrere Displays, beliebig viele Seiten
- **13 Bausteine** frei kombinierbar: große Werte, Wert-Zeilen, Balken, Puffer-Grafik, Energiefluss, Verlauf, Räume, Uhr, Status, An/Aus, Text, Linie – auch zwei nebeneinander
- **Vorschau mit echten Werten** und fertiger ESPHome-Code zum Kopieren oder Herunterladen; Seitenwechsel automatisch, per Taste oder Touch
- **Menü sortieren** – Reihenfolge der Seiten oben in der Leiste festlegen und Seiten ausblenden

## 5.3 – lernt mit & spart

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

## 5.2 – Heizung optimieren (auch ohne Miner)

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

## 5.1

- **Alles in der Hauszentrale einstellbar:** eigene Räume (Name, Symbol, Geräte, Reihenfolge) und Personen (Handys/Tracker, Kind oder Erwachsen) – einmal aus Home Assistant übernehmen, danach unabhängig von den HA-Bereichen und -Personen. Die Hauszentrale spricht Geräte nur über `adapter.py` an; für einen Betrieb ohne Home Assistant wird diese Schicht ersetzt (z. B. MQTT, ESPHome, Shelly, ONVIF).
- **Türklingel:** Push mit Kamerabild, Klingel-Fenster mit Live-Bild im Panel, Klingel-Liste mit Fotos, Ruhezeit (leise Mitteilung), Licht an im Dunkeln.
- **Bewegungslicht je Raum:** Melder und Lichter wählen, Helligkeit tags/nachts, aus nach X Minuten, nur im Dunkeln (Sonne oder Lux-Sensor); fasst von Hand geschaltetes Licht nicht an.
- **Notfall & Melder:** Wasser → Hauptventil zu, optional Miner + Pumpen aus; Rauch/Gas/CO → Licht an, Rollläden hoch, Miner aus; Frost-Warnung; Melder-Liste mit Erreichbarkeit und Batterie.
- **Familie:** Push beim Heimkommen/Losgehen je Person, „spätestens zu Hause um“ mit Wochentagen, Wochenübersicht.

## 5.0 – Hauszentrale

Aus der Energiezentrale wird die **Hauszentrale**: Mining, PV und Heizung laufen weiter wie bisher, dazu kommen Räume, Licht & Geräte, Anwesenheit und eine Überwachungszentrale. Keine zusätzliche Integration nötig – genutzt wird, was in Home Assistant schon da ist.

- **🛋️ Zuhause:** Räume kommen aus den Home-Assistant-Bereichen (Entität oder Gerät einem Bereich zugeordnet). Lichter mit Helligkeit, Steckdosen, Rollläden, Schlösser, Medien, Thermostate; Sensoren (Temperatur, Feuchte, CO₂, schwache Batterien), offene Fenster/Türen, Bewegung, Rauch/Wasser. Antippen schaltet, lange drücken öffnet den HA-Dialog.
- **✨ Szenen:** jetzigen Zustand eines Raums oder des Hauses speichern; „Alles Licht aus“ und „Alles aus“ je Raum.
- **👥 Anwesenheit:** Personen/Handys (`person.*`, `device_tracker.*`), Haustür-Kontakte und Stromverbrauch (gelernter Hausverbrauch). Zustände zu Hause / alle weg / Urlaub / Nachtruhe; von Hand „Bin da“, „Weg“, „Urlaub (Tage)“.
  - Beim Gehen: Licht aus, gewählte Geräte aus, Räume auf Abwesend, Leise-Modus der Miner ausgesetzt. Beim Kommen: Heizung normal, im Dunkeln Begrüßungslicht. Anwesenheits-Simulation, Push beim Gehen/Kommen.
- **📹 Überwachung:** alle `camera.*`; Modi Aus / Nur außen / Voll / Automatisch. Auslöser automatisch: Personen-/Bewegungsmelder der Kameras, Bewegungsmelder, Tür- und Fensterkontakte (oder eigene Auswahl, Außen-Liste, Ignorieren).
  - Bei Alarm: Schnappschuss (gespeichert unter `config/s21_heizung_wache/`, abrufbar nur angemeldet), Push mit Kamerabild und Knöpfen „Unscharf“ / „Licht an“ / „Alles gut“, optional Licht an und Sirene, Verzögerung für heimkommende Bewohner. Ereignis-Liste mit Bildern, automatisches Aufräumen nach X Tagen.

## 4.2

- **NiceHash-Vergleich repariert:** Marktpreis richtig umgerechnet (NiceHash „paying“ = BTC je H/s und Tag × 10⁸), eigener Hashprice notfalls selbst aus Kurs und Difficulty berechnet, Anzeige was fehlt. Eingabefelder für eigene Hashrate, J/TH, Gebühr und einen eigenen Verkaufspreis; € pro Tag für die eigene Hashrate.
- **Ziele mit Autopilot** (Seite Mining): Sats-Ziel bis Datum und Netzstrom-Budget je Monat. Fortschritt, Soll-Strich, Tempo, Prognose, was pro Tag fehlt. Autopilot: bei Rückstand in Stunden unter X ct mit Netzstrom aufholen; bei aufgebrauchtem Budget nur noch PV. Push bei 80/100 % und bei erreichtem Ziel.
- **Energiefluss-Rückblick** (Übersicht › Energiefluss): Tag/Woche/Monat/Jahr als Flussbild (Strom: PV/Akku/Netz → Haus, Wärmepumpe, Akku, Miner, kleine Miner, Einspeisung; Wärme: Miner, WP-Strom, Umweltwärme), mit Eigenverbrauch und Autarkie.
- **Einstellungs-Vorschau:** Regel-Grenzwerte und ausgewählte Einstellungen werden vor dem Speichern über die letzten 7 Tage nachgerechnet – mit der echten Regel und einem einfachen Puffermodell.
- **Notbetrieb bei Sensor-Ausfall:** PV-Überschuss aus Prognose und gelerntem Hausverbrauch (60 %, nur Mindestleistung), fehlender Puffer-Fühler aus dem anderen plus gelernter Schichtung, beide fehlend → Miner-Rücklauf. Ohne Wasser-Fühler kein Betrieb. Hinweis, Push, automatische Rückkehr.

## 4.1

- **❓ Warum?** (Knopf oben rechts): erklärt jede aktuelle Entscheidung in Klartext – Miner, Wärmepumpe, kleine Miner, Pumpen, Verbraucher. Direkt aus den Regelgrößen, ohne Sprachmodell und ohne Cloud.
- **Strategie lernt mit:** wertet jeden Morgen den Vortag aus – Überschuss-Korrektur (tatsächlich ÷ geplant) und welche Vorliebe (Miner / neutral / Wärmepumpe etwas bevorzugen) mehr gebracht hat als die bessere feste Regel. Erst wird jede Variante probiert, danach meist die beste genommen. Abschaltbar.
- **Hausverbrauch gelernt** je Wochentag und Stunde (Heatmap) – ersetzt die feste Grundlast in Tages-Strategie und 48-Stunden-Plan, sobald genug gemessen ist.
- **Strompreis-Schätzung** für Stunden ohne Börsenpreis aus dem gelernten Wochenmuster, aufs aktuelle Preisniveau skaliert; im 48-Stunden-Plan blass markiert.
- **Lernender Normalzustand:** Hashrate je kW, Wasser-Spreizung je kW, COP der Wärmepumpe und kleine Miner je Lage; nach 2 Stunden deutlich schlechter als sonst → Push (höchstens 1× am Tag je Wert).
- **Hashrate verkaufen statt minen?** Stündlicher Vergleich mit dem öffentlichen NiceHash-Preis (SHA-256, ohne Konto) in ct je kWh; Push, wenn Verkaufen 6 h lang deutlich mehr bringt. Umgestellt wird nichts automatisch.
- **Saison-Assistent:** erkennt Beginn und Ende der Heizsaison (Saison + Wetterprognose) und schlägt passende Umstellungen vor – jede mit „Übernehmen“ oder „Nein danke“.

## 4.0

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

## 3.11

- **Heizkurven-Berater:** sammelt alle 30 min Außentemperatur, Heizkreis-Vorlauf und die Abweichung des kältesten Raums; empfiehlt eine flachere/niedrigere Heizkurve mit COP-Gewinn und € pro Jahr. Optional: Puffer-Solltemperatur der Wärmepumpe automatisch auf den heute nötigen Vorlauf (+3 K) setzen.
- **Kälte-Vorsorge:** Frost unter X °C, Temperatursturz oder Unwetter in den nächsten zwei Tagen → Puffer vorher mit Sonne oder in günstigen Stunden laden, Push.
- **Gesundheit der Wärmepumpe:** Abtau-Erkennung (Vorlauf unter Rücklauf; Anzahl, Dauer, Energie), Spreizung zu groß/klein, Vorlauf zu hoch, COP 20 % unter dem gelernten Wert – Push (höchstens alle 12 h je Art).
- **Rückblick:** je Tag Plan (vom Vorabend) gegen Wirklichkeit und die Alternativen „nur Wärmepumpe“ / „nur Miner“ mit derselben Sonne; Summen für 7 und 30 Tage.
- **Monats- und Jahresbericht** (Wärme je Quelle, Arbeitszahl, Mining, Einspeisung, Ersparnis, CO₂) zum Drucken/als PDF; Push am Monatsende.
- **Was wäre, wenn:** rechnet mit Außentemperatur und PV-Erzeugung aus der Home-Assistant-Statistik (bis 1 Jahr) durch, was mehr PV, weitere Miner, ein größerer Puffer, eine andere Wärmepumpe oder eine andere Einspeisevergütung gebracht hätten – mit Amortisation.
- Die Wärme der Wärmepumpe zählt jetzt beim gelernten Wärmebedarf des Hauses mit.

## 3.10

- **Günstige Stunden (dynamischer Tarif):** Rest-Wärme lädt die Wärmepumpe in den billigsten Stunden der nächsten 24 h in den Puffer vor; die Strategie rechnet mit diesem Preis.
- **Puffer überladen:** bei Sonne über die normale Grenze hinaus (bis einstellbar 60 °C) – per SG-Ready Stufe 4 und/oder Solltemperatur-Entität, nur wenn der COP ≥ 2 ist und es sich gegenüber dem Miner lohnt.
- **Warmwasser zur besten Zeit:** Einmal-Ladung und Legionellenschaltung der Wärmepumpe zur sonnigsten Stunde (10–16 Uhr).
- **Takt-Wächter:** Starts je Stunde/Tag, Ø Laufzeit, Kurzläufe, Push bei Takten.
- **Energiemanager:** Wärmepumpe bekommt einen festen Platz in der Reihenfolge; die Strategie tauscht Wärmepumpe und Miner je Tag. E-Autos vor der Wärme werden im 3-Tage-Plan abgezogen; Wallbox-Modus „Ziel“ lädt mit dynamischem Tarif in den günstigsten Stunden vor der Abfahrt.

## 3.9

- **Neue Seite „Strategie“ (Miner oder Wärmepumpe?)** für heute, morgen und übermorgen: PV-Prognose, Überschuss, Wärmebedarf nach Außentemperatur, COP tagsüber/nachts. Der Überschuss wird so verteilt, dass möglichst viel Wärme aus der Sonne kommt, nichts unnötig eingespeist wird und unterm Strich das meiste Geld bleibt (Mining-Ertrag + Einspeisung − Kosten der Restwärme). Vergleich mit „nur Wärmepumpe“ und „nur Miner“.
- **Wärmepumpe als aktive Heizung:** Strategie steuert per SG-Ready oder Freigabe-Schalter; der Miner hält so lange Überschuss für die Wärmepumpe frei. Springt sie nicht an, übernimmt der Miner.
- **Modus:** automatisch (empfohlen), eigene Schwelle („Miner ab X kWh PV-Prognose“, mit Empfehlung), immer Wärmepumpe oder immer Miner zuerst.
- **COP:** aus Datenblatt (A2/A7, Vorlauf) und selbst gemessen – Wärme aus Wärmeleistungs-Sensor, Wärmemengenzähler oder Durchfluss × Spreizung. Gemessene JAZ (7/30/365 Tage).
- **Wärmepreis-Vergleich** je Tag: Wärmepumpe/Miner mit Sonnen- oder Netzstrom, Zusatzheizung.

## 3.8.1

- **Wärmepumpe am Puffer** als eigene Einheit in der Anlage (Ausstattung › „Wärmepumpe lädt den Puffer“): Stromaufnahme, geschätzte Wärme über die JAZ, Vor-/Rücklauf, Betriebsmeldung und SG-Ready-Stufe. Neue optionale Sensoren: Wärmepumpe läuft, Vorlauf, Rücklauf.

## 3.8

- **Profil folgt dem Überschuss:** kleine Miner (AxeOS) laufen bei viel Sonne im 🚀 Turbo, bei wenig im 🌱 Eco statt auszugehen, sonst im gewählten Profil. Höchstens ein Wechsel alle 15 min.
- **Nacht-Profil:** zu frei wählbaren Zeiten automatisch Eco (leise) oder ein anderes Profil.
- **Alle tunen:** alle Bitaxe nacheinander automatisch tunen.
- **Pool-Wächter:** keine neuen Shares seit 30 min → Push und automatischer Neustart. **Ersatz-Pool** (Fallback) mit einem Klick an alle Miner.
- **Push-Nachrichten mit Knöpfen** (HA-App): Eco, Neu starten, Vorheriges Profil …
- **Profil-Vergleich** (Laufzeit, Ø Watt, Ø Hashrate, J/TH, Shares je kWh) in der Statistik der kleinen Miner.
- **Hinweis auf neue AxeOS-Firmware** (Kachel + einmal Push).
- **Diagnose-Datei anonymisiert** und **Fehlerprotokoll** im Panel (⚙ Einstellungen › Check & Hilfe).

## 3.7

- **Profile für kleine Miner** (AxeOS mit IP): 🌱 Eco, ⚖️ Standard, 🚀 Turbo, 🎯 Getunt – je Miner oder für alle. Turbo fällt bei Hitze automatisch auf Standard zurück.
- **🎯 Auto-Tune:** probiert Takt und Kernspannung in Stufen (nur Werte, die der Miner anbietet), Ziel wählbar: beste Effizienz oder höchste Hashrate. Grenzen für Chip- und Spannungsregler-Temperatur, Abbruch bei Absturz/Fehlern. Das Ergebnis wird als Profil „Getunt“ gespeichert.

## 3.6

- **Funktionen wählen** (⚙ Einstellungen › ✅ Funktionen): nicht angehakte Seiten verschwinden aus der Leiste und den Einstellungen.
- **Negative Strompreise** ausnutzen: Miner, Heizstab, Speicher, Wallbox, kleine Miner fahren hoch – mit Push.
- **Abwärme-Klappe** (Luftkühlung: Winter ins Haus, Sommer nach draußen) und **Aufstellraum-Wächter** (drosselt bei Hitze, warnt bei Frost).
- **Sommer/Winter automatisch** nach Heizgrenze.
- **Abzeichen & Wochenziel** auf der Mining-Seite.

## 3.5

- **Einfache Oberfläche** für reines Überschuss-Mining (⚙ Push, Berichte & Oberfläche › Oberfläche).
- **Fehlerbericht für Tester** (Check & Hilfe): anonymisiert, mit einem Klick kopieren.
- **Fühler-Check** läuft ständig: vertauscht, eingefroren, nicht erreichbar, falsche Einheit.
- **Update-Hinweis** in der Übersicht.
- **Stromfresser-Finder** (Grundlast + Messsteckdosen nachts), **Tagesbericht** am Abend (an/aus), **Urlaubsmodus** (`switch.energiezentrale_urlaub`) mit Anwesenheits-Simulation.
- **Einspeisegrenze:** % der Anlage, feste Watt oder Nulleinspeisung – abgeregelter Strom geht an den Miner.
- **Steuer-Liste** mit Sonnenanteil, Stromkosten und Ergebnis je Tag.

## 3.4

- **Fensterkontakt:** Fenster auf → Thermostate des Raums auf 10 °C (einstellbar), Fenster zu → sofort zurück zum Zeitplan. Reagiert sofort (Verzögerung 30 s einstellbar), hat Vorrang vor Boost, mehrere Kontakte je Raum (mit Komma).
- **Dashboard-Kachel Räume:** `type: custom:energiezentrale-raeume-card` (Optionen: `raeume: [Wohnzimmer, Bad]`, `spalten: 2`, `boost_min: 60`, `kompakt: true`, `abwesend: false`, `title`).

## 3.3

- **🏡 Haushalt (neue Seite):** Geräte-Planer (günstigster Start nach Sonne und Strompreis, automatisch per Steckdose oder Push), Zählerstände mit Hochrechnung und Abschlags-Check, Öltank und Holzvorrat mit Verbrauch und Reichweite, Warmwasser-Hygiene (Legionellen) mit Nachweis, Wartungskalender mit Erinnerungen.
- **Prognose für 7 Tage** in der Übersicht: nur Solar oder Solar & Wärme (Einstellung „Prognose für 7 Tage“).
- **Raumklima:** Luftfeuchte und CO₂ je Raum, Schimmelgefahr an der kalten Wand, Push „lüften“.
- **Heizkreis-Sensoren:** Heizung Vorlauf/Rücklauf, Puffer → Heizung, Durchfluss. Mit Durchfluss (Sensor oder Nennwert) wird die Wärme an die Heizkörper gemessen und für den Wärmebedarf genutzt.

## 3.2

- **Räume:** 🧳 Abwesenheits-Schalter mit Dauer (auch als `switch.energiezentrale_abwesend` für Automationen), „Alle Räume auf … °C“, Puffer-voll-Betrieb (ab X % Füllung alle Räume auf Y °C).
- **Tagesplan aus der Prognose:** abends Platz im Puffer für den Sonnenstrom von morgen.
- **Kamin-Assistent:** Abbrand und Nachlegen erkennen, Push „jetzt nachlegen“ / „Puffer voll“.
- **Miner-Wächter:** Hashrate zu niedrig, keine Shares, Pool gewechselt.
- **Ausblick:** nächste Difficulty-Anpassung und Halving mit neuer Grenze.
- **Kompakt-Karte** fürs Handy: `type: custom:energiezentrale-kompakt-card` (Option `boost_min`).

## 3.0 – jetzt „Energiezentrale“
Aus der Antminer Heizung ist die **Energiezentrale** geworden – Heizen, Strom und Haus an einem Ort. Technisch bleibt alles kompatibel (Domain `s21_heizung`, Seite `/s21-heizung`), Einstellungen und Sensoren bleiben erhalten.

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

## 2.11
- **Stromtarif wählbar** (⚙ Einstellungen › Strom & Speicher › Preise): Festpreis oder Dynamisch (Strombörse). Bei Festpreis sind Strombörse, Preisgrenzen, Preis-Sensor und Speicher-Netzladen ausgeblendet und ausgeschaltet.
- **Handbetrieb:** Dreiwegeventil zeigt den offenen Weg (Puffer/Kessel), Rohre zeigen die Fließrichtung. Je Pumpe Betriebsstunden, Starts (gesamt/heute) und Wartungszähler mit „🔧 gewartet“; optional Push bei Takten und fälliger Wartung. Warnung, wenn das Ventil auf Puffer steht, der Vorlauf aber kalt bleibt, oder wenn es nach dem Umschalten seine Stellung nicht ändert.
- **Kleine Miner:** 🔍 Suche im Heimnetz (AxeOS), 🎯 Solo-Pool und Bitcoin-Adresse an alle senden, 📊 Statistik je Miner (Rangliste nach bester Difficulty, kWh, PV-Anteil, Netzkosten, Laufzeit, Shares), Takt drosseln statt ausschalten (optional), Ein/Aus ohne Steckdose über die Pause-Funktion von AxeOS (ab 2.14). Blockfund wird direkt aus AxeOS gemeldet.

## 2.10
- **Handbetrieb-Seite (🖐️):** Die Anlage als Bild mit allen Pumpen und Ventilen. Über jedem Gerät steht **Auto/Hand** – in Hand schaltest du es selbst ein und aus, das Dreiwegeventil stellst du auf Puffer oder Kessel. Auch der Miner lässt sich dort auf Hand stellen, starten, stoppen und in der Leistung einstellen. Die Regelung lässt Geräte in Hand in Ruhe; die Sicherheit bleibt aktiv (Notaus schaltet Pumpen an und Miner aus, die Warmwasser-Grenze schließt das Ladeventil). Optional endet der Handbetrieb nach einer einstellbaren Zeit von selbst.
- **Kleine Miner (Lotto/Solo):** Bis zu 30 Bitaxe, NerdQAxe, NerdMiner & Co. unter ⛏️ Mining. Je Miner ein Schalter (z. B. Steckdose) und optional die IP-Adresse (AxeOS: Leistung, Hashrate, Temperatur, beste Difficulty). Modus je Miner: ☀️ Sonne (nur Überschuss, wahlweise vor oder nach dem großen Miner bzw. an ihrem Platz im Energiemanager), 🔁 Immer, ⏹ Aus, 👁 Frei (nur anzeigen). Pause bei zu hoher Temperatur, Block-Chance und Push, falls wirklich ein Block gefunden wird.
- Einstellungen: „Große & kleine Miner“ statt „Miner“.

## 2.9
- **Bis zu 5 Solaranlagen mit je 2 Dachrichtungen:** Unter ⚙ Einstellungen › Solar & Prognose die Anzahl der Solaranlagen (Wechselrichter) wählen, dann je Anlage „Eine Richtung“ oder „Zwei Richtungen“ – jede Richtung mit Leistung, Ausrichtung und Neigung, dazu die Leistungsgrenze des Wechselrichters. Die Felder erscheinen sofort beim Umstellen.
- Behoben: Ausrichtung Ost/Südost/Nordost ließ sich nicht speichern. Bisherige Dachflächen werden automatisch in Solaranlagen übernommen; PV-Erzeugung als Sensor für Solaranlage 1–5.

## 2.8.1
- **Einstellungen übersichtlich in Fenstern:** Reiter „Anlage & Regelung“, „Sensoren & Miner“, „Einstellungen“ und „Check, Sicherung & Hilfe“. Die Einstellungen sind nach Solar & Prognose, Strom & Speicher, Heizung, Miner sowie Push & Kosten sortiert, jede Gruppe (z. B. jede Dachfläche) in einem eigenen Kasten. Der zuletzt gewählte Reiter bleibt gemerkt.

## 2.8
- **Bis zu 4 Dachflächen** in der eigenen PV-Prognose (z. B. Anlage 1 mit Ost + West und Anlage 2 mit Süd). Jede Fläche hat Leistung, Neigung und Ausrichtung und gehört zu einer von bis zu 4 Anlagen/Wechselrichtern; jede Anlage kann eine eigene Leistungsgrenze haben (die Flächen eines Wechselrichters werden erst zusammengezählt und dann begrenzt).
- **PV-Erzeugung 3 und 4** als Sensoren; Solar-Seite, Lernen der Prognose und PV-Überwachung zählen alle Wechselrichter zusammen.

## 2.7
- **Eigene PV-Prognose – ohne andere Integration.** Unter ⚙ Einstellungen › PV-Prognose Leistung (kWp), Neigung und Ausrichtung eintragen (bis zu zwei Dachflächen, z. B. Ost/West). Wetterdaten wahlweise:
  - **Open-Meteo:** Einstrahlung auf die geneigte Modulfläche je Stunde, direkt abgerufen (kostenlos, ohne Konto, Daten CC BY 4.0), oder
  - **nur deine Wetter-Entität:** Bewölkung je Stunde + eigenes Sonnenstands- und Klarhimmelmodell.
- **Selbstlernend:** Die Prognose wird jede Stunde mit der echten Erzeugung verglichen und je Tagesstunde nachkalibriert (letzte 30 Tage) – so lernt sie Verschattung am Morgen/Abend, Schnee oder falsche Angaben.
- Neue Sensoren `sensor.s21_heizung_pv_prognose_heute`, `_rest`, `_morgen`, `_jetzt`. Die Prognose kann im **Energie-Dashboard** als Solarprognose gewählt werden.
- Regelung, Fahrplan, Netzladen, PV-Überwachung und Solar-Seite nutzen automatisch die eigene Prognose. Wer Forecast.Solar/Solcast behalten will, stellt „Prognose kommt von“ auf „Andere Integration“.

## 2.6
- **Energiemanager** (Solar-Seite): Rangfolge für den Sonnenstrom per Ziehen oder ▲▼, z. B. Speicher → E-Auto → Miner → Heizstab. Bis zu 8 Verbraucher:
  - **Wallbox / E-Auto** (Ladestrom in A über eine Zahl-Entität, z. B. von go-e, Easee, openWB, Wallbox; Schalter „Laden erlauben“; Phasen; Mindest-/Höchststrom). Modi: Aus, Nur Sonne, Sonne + Minimum, Sofort, **Ziel** (z. B. 80 % bis 7 Uhr – lädt mit Sonne und schaltet auf volle Leistung, wenn es sonst nicht mehr reicht).
  - **Regelbar** (Heizstab o. Ä. mit Leistung in W oder %), **Schalter** (fester Verbrauch). Mit Mindestlaufzeit, Ein- und Ausschaltverzögerung.
  - Der Hausspeicher wird nicht gesteuert, bekommt aber seinen Platz in der Reihenfolge; der Miner erhält seinen Anteil als PV-Zuteilung für die normale Regelung.
- **PV-Überwachung:** vergleicht jeden Tag den Ertrag mit der Prognose (Push, wenn 3 Tage am Stück deutlich unter dem Üblichen), meldet einen Wechselrichter, der am Tag 30 min nichts liefert, und – bei zwei Wechselrichtern – wenn sich ihr Verhältnis stark ändert.
- **Speicher aus dem Netz laden:** mit dynamischem Tarif in den günstigsten Stunden bis zur eingestellten Uhrzeit, wenn morgen wenig PV erwartet wird und der Preis deutlich unter den teuren Stunden danach liegt. Gesteuert über einen Schalter (z. B. ein input_boolean mit Automation für deinen Wechselrichter).
- **Tarif-Rechner:** „Lohnt ein dynamischer Stromtarif?“ – rechnet den echten Netzbezug der letzten 12 Monate Stunde für Stunde mit den Börsenpreisen (energy-charts.info, Fraunhofer ISE, Daten Bundesnetzagentur | SMARD.de, CC BY 4.0) nach, auch mit Miner in den billigsten Stunden.

## 2.5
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

## 2.4
- **Anlagen-Check** (⚙ Einstellungen): findet fehlende oder offline Sensoren, falsche Einheiten (°F, kW, GH/s), vertauschte Fühler (Puffer oben/unten, Wasser 1/2), ein falsches Vorzeichen am Netzsensor, eine stehende Pumpe bei laufendem Miner, unpassende Grenzwerte und Lücken in der Ausstattung.
- **Weitere Zusatzheizungen:** Wärmepumpe (WP-Tarif und Jahresarbeitszahl), Pellets und Fernwärme. Alle Vergleiche, der Wärmepreis, die Rentabilität und der Jahresbericht rechnen damit.
- **Heizung ohne Puffer:** Der Miner speist direkt in den Heizkreis. Geregelt wird über Heizkreis-Vorlauf und -Rücklauf („Aus bei Puffer unten“ gilt dann für den Rücklauf); steht die Heizkreispumpe, stoppt der Miner sofort.
- **§14a EnWG:** Steuersignal des Netzbetreibers zuordnen – solange gedimmt, begrenzt die Integration die Leistung aller Miner sofort auf den eingestellten Wert (Standard 4,2 kW). Den Netzentgelt-Rabatt (Modul 1 Pauschale, Modul 2 je kWh) zeigen Jahresbericht und Miner-Vergleich.
- **Kamin-Tipp per Push:** Ab einer einstellbaren Uhrzeit prüft die Integration den Fahrplan; wird der Puffer vor der eingestellten Abendstunde leer, kommt ein Hinweis mit Außentemperatur und PV-Prognose für morgen.
- **Leistung nach Temperatur:** Zwischen „Drosseln ab“ und „Nur noch Mindestleistung bei“ wird die Leistung stufenlos zurückgenommen – wahlweise nach Miner-Wasser oder Puffer unten. Weniger Takten, weniger Notaus.
- **Automatische Sicherung vor jedem Update** (Ordner `s21_heizung_sicherungen`, die letzten 10; Einspielen direkt auf der Seite) und ein Fenster **„Was ist neu“** nach dem Update.
- **Eigenes Logo** im Ordner `brand/` (ab Home Assistant 2026.3) und Vorbereitung für die HACS-Standardliste (siehe `docs/VEROEFFENTLICHEN.md`).

## 2.3
- **Ausstattung wählen:** Unter ⚙ Einstellungen › Anwendung stellst du ein, ob du einen Kamin hast, welche Zusatzheizung (keine, Öl oder Gas), ob Warmwasser über den Puffer läuft und ob ein Hausspeicher da ist. Sensoren, Einstellungen und Auswertungen zeigen nur noch, was dazu passt – bei reinem Überschuss-Mining verschwinden Puffer, Kamin, Kessel und Pumpen komplett.
- **Gasheizung:** Gaspreis, Wirkungsgrad, Brennwert und Kesselleistung; alle Vergleiche („Vorteil gegenüber Gas“, „Gas gespart“, Wärmepreis, Jahresbericht, Rentabilität) rechnen mit Gas statt Öl.
- **Puffer-Mindesttemperaturen:** Puffer oben und unten mindestens – daraus berechnen sich Füllgrad (0 % = beide auf Minimum) und nutzbare Wärme. Temperaturen unter dem Minimum werden mit ↓ markiert.
- **Pool-Vergleich sofort:** Mit Braiins-Pool-Token erscheinen gleich Pool-Hashrate, heutige Gutschrift, Guthaben und Worker; klare Hinweise bei falschem Token oder wenn der Miner gar nicht auf Braiins Pool mint.
- Einrichtungs-Assistent mit neuem Schritt „Deine Heizung“.

## 2.2
- **Akku später laden:** Reicht die PV-Prognose sicher, um den Hausspeicher heute noch zu füllen, minen die Miner schon vormittags.
- **Wolken-Erkennung:** Bei stark schwankender PV hält der Miner eine stabile, vorsichtige Leistung.
- **Einspeisegrenze nutzen:** Steht die Einspeisung am Limit (z. B. 60/70 %), tastet sich der Miner an den sonst abgeregelten Strom heran.
- **Rangfolge:** Bei mehreren Minern startet der effizienteste (J/TH) zuerst.
- **Leise-Modus:** zu festen Zeiten höchstens x W je Miner (z. B. nachts).
- **Pool-Vergleich (Braiins Pool):** echte Gutschriften gegen die Erwartung aus der Hashrate – mit Zugangstoken (nur Lesen).
- **Jahresbericht** als PDF, Jahres-Teilen-Bild und Push Anfang Januar.
- **Steuer-Liste (CSV):** jeder Tag mit sats, Tageskurs und Euro-Wert bei Zufluss – mit Pool-Token die echten Gutschriften. Eine Aufstellung, keine Steuerberatung.
- **Miner-Vergleich:** Was hätte ein anderes Modell mit deiner echten Energie gebracht, und wann amortisiert es sich?

## 2.1: Überschuss-Mining
Beim Einrichten (und jederzeit unter Einstellungen → Anwendung) wählst du **Heizung** oder **Überschuss-Mining**:
- Die Miner nutzen nur PV-Strom, der sonst eingespeist würde – **kein Puffer nötig**, für **luftgekühlte** Miner (ohne Pumpen, Notaus über die Board-Temperatur) und **Hydro**-Miner mit Kühler.
- **Mining oder Einspeisen?** Gemint wird nur, wenn Bitcoin je kWh mehr bringt als deine Einspeisevergütung (abschaltbar).
- **Hausspeicher zuerst**, **mehrere Miner werden gestuft** (laufende bleiben an, solange es reicht), PV-Überschuss wird über einige Minuten **geglättet**, nach einem Stopp gibt es eine **Pause** gegen Takten.
- **Energiefluss-Bild** (PV, Haus, Akku, Netz, Miner) und eigene **Auswertung**: PV selbst genutzt, sats je kWh, Eigenverbrauch durch Mining, Mehrerlös gegenüber Einspeisung.
- Strategie **Strombörse**: zusätzlich mit Netzstrom minen, wenn der Strom billiger ist als der Bitcoin-Ertrag je kWh (z. B. negative Preise).
- Umschalten auch per Automation: `select.s21_heizung_anwendung` (`Heizung` / `Überschuss-Mining`).

## 2.0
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

## 2.2.0
- Überschuss-Mining: Akku später laden nach PV-Prognose, Wolken-Erkennung, Einspeisegrenze nutzen
- Mehrere Miner: effizientester zuerst
- Leise-Modus mit Zeitfenster und Leistungsgrenze
- Pool-Vergleich über die Braiins-Pool-API, Tageswerte werden gespeichert
- Jahresbericht (PDF, Teilen-Bild, Push), Steuer-Liste als CSV, Miner-Vergleich

## 2.1.0
- Neue Anwendung **Überschuss-Mining** neben Heizung, jederzeit umschaltbar (Einstellungen, Assistent oder `select.s21_heizung_anwendung`)
- Luftgekühlte Miner ohne Pumpen und Wasserfühler (Notaus über Board-Temperatur), Hydro-Miner über den Kühler
- Mining nur, wenn es mehr bringt als die Einspeisung; Glättung, Mindestpause, Stufung mehrerer Miner ohne Flattern
- Energiefluss-Bild, Überschuss-Bilanz je Monat (PV → Miner, sats je kWh, Eigenverbrauch, Mehrerlös), neuer optionaler Sensor „PV-Erzeugung“
- Assistent fragt zuerst: Heizung oder Überschuss-Mining, Hydro oder Luft

## 2.0.0
- Einrichtungs-Assistent, Demo-Modus, englische Oberfläche, Diagnose-Download
- „Lohnt sich das?“: Rentabilitätsgrenze (Bitcoin je kWh + Wärmewert gegen Strompreis), optional als Steuerung
- Wärmebedarf des Hauses lernen (Tagesbilanz je Außentemperatur), Fahrplan nutzt ihn als Ersatz für noch nicht gelernte Abkühlung
- Strombörse: Planung über den ganzen Zeitraum in 500-W-Schritten statt ganzer Stunden mit Volllast
- Dashboard-Karte `custom:antminer-heizung-card`
- Energie-Zähler für Energie-Dashboard und Statistik

## 1.7.0
- Fahrplan-Steuerung: Strategien Regelung, PV, Strombörse (günstigste Stunden mit Soll-Temperatur), Wärmebedarf (Soll Tag/Nacht) und Manuell (Zeitfenster je Wochentag: an mit x W, aus, Puffer auf Temperatur)
- Soll-Temperatur als gestrichelte Linie im Fahrplan; beim Wechsel der Vorgabe regelt die Automatik sofort neu

## 1.6.0
- Fahrplan als eigener Reiter: großes Diagramm, Strompreis-Streifen, günstige/teure Stunden markiert, Tabelle Stunde für Stunde mit Begründung
- Dynamischer Strompreis (Tibber, aWATTar, Nord Pool, EPEX Spot u. a.): echte Preise für Gewinn, Netzkosten und Fahrplan; optional Steuerung „günstig laden / teuer nur PV“

## 1.5.0
- Fahrplan heute & morgen auf der Übersicht: Laufzeiten, Leistung (PV/Netz), Pufferverlauf, „Puffer voll“ und „Kamin/Öl nötig ab“
- Solo-Lotto per Klick: Miner auf einen Solo-Pool umstellen und zurück, bisherige Pools werden gesichert; optionaler Lotto-Tag
- Miner-Labor: Karte „Miner direkt · Braiins“ mit Tuner-Status, Fehlern in Klartext, Pools und Such-LED
- Teilen-Bild mit echten Zahlen (Monat, Vormonat, gesamt); Monatswerte werden ab dieser Version gezählt

## 1.4.4
- Pumpen je Betriebsart: im Pufferbetrieb laufen Miner-Pumpe und Wärmetauscher-Pumpe, im Kühlerbetrieb nur die Notkühler-Pumpe. Beim Umschalten wechselt die Integration die Pumpen selbst (erst die neue an, dann die alten aus); Notaus und Pumpenüberwachung prüfen immer die Pumpe der aktiven Betriebsart

## 1.4.3
- Direktverbindung: Frequenz und Spannung je Hashboard werden bei Braiins OS zusätzlich direkt vom Miner gelesen

## 1.4.2
- Sensoren automatisch suchen: Beim Öffnen der Zuordnung schlägt die Seite passende Sensoren für leere Felder vor (Puffer, Wasser, Netz, Kamin/Resol, Ölheizung, Ventil, Pumpen, Außentemperatur, Wetter, PV-Prognose, Hausspeicher, Warmwasser, hass-miner). Vorschläge sind orange markiert und werden erst mit „Speichern“ übernommen

## 1.4.1
- Direktverbindung liefert jetzt auch Soll-Hashrate, Pool, angenommene und abgelehnte Shares, Laufzeit, Lüfter, Effizienz, Ø Temperatur und aktive Chips – bereits verbundene Miner werden beim Neustart automatisch nachgetragen

## 1.4.0
- Miner direkt verbinden – ohne hass-miner: IP eintragen oder im Netzwerk suchen, Zugangsdaten optional, automatische Zuordnung aller Miner-Sensoren, Neustart und Trennen auf der Seite

## 1.3.0
- Neuer Reiter „Miner-Labor“: Profile Eco/Normal/Turbo/Auto, Wächter mit automatischem Neustart, Hashboard-Wärmebild mit Warnung, Solo-Lotto, Erfolge und Rekorde

## 1.2.0
- Hausspeicher zuerst laden (mit Mindest-Ladestand und optionaler Speicher-Leistung)
- Netzbezug-Grenze mit sofortiger Leistungsreduzierung
- Miner pausiert, wenn der Kamin läuft (wählbar); Resol-VBus-Werte direkt nutzbar
- Effizienztest mit eigenem Fenster und Sweet-Spot-Regelung
- Wärmezähler in kWh fürs Energie-Dashboard
- Alles kostenlos, keine Premium-Sperren

## 1.1.0
- Neuer Name: Antminer Heizung – für alle wassergekühlten Antminer. Interne Kennung und Entitäten bleiben gleich, ein Update ist ohne Neueinrichtung möglich.
- Bis zu vier Miner in einem Kühlkreis
- Gewinn pro Stunde mit Live-Bitcoin-Daten, brutto und nach Netzstrom
- Lernende Abkühlkurve für „Reicht bis“
- Sicherung herunterladen und einspielen
