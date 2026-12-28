/*
 * Hauszentrale – Vollbild-Seite für Home Assistant
 * Ohne externe Abhängigkeiten. Liest alle Werte live aus dem hass-Objekt.
 */
import { installSolar, SOLAR_HTML, SOLAR_CSS, SOLAR_NAV } from "./s21-heizung-solar.js?v=8.1.1";
import { installEnergie, EM_HTML, EXTRA_HTML, ENERGIE_CSS } from "./s21-heizung-energie.js?v=8.1.1";
import { installHand, HAND_NAV, HAND_HTML, KM_HTML, HAND_CSS } from "./s21-heizung-hand.js?v=8.1.1";
import { installHaus, HAUS_NAV, HAUS_HTML, SPAR_HTML, KB_HTML, ESP_HTML, HAUS_CSS } from "./s21-heizung-haus.js?v=8.1.1";
import { flussSvg, FLUSS_CSS } from "./s21-heizung-fluss.js?v=8.1.1";
import { installZiele, ZIEL_HTML, ZIEL_CSS, NB_HTML } from "./s21-heizung-ziele.js?v=8.1.1";
import { installZentrale, ZENTRALE_NAV, ZENTRALE_HTML, ZENTRALE_CSS } from "./s21-heizung-zentrale.js?v=8.1.1";
import { installHeizopt, HO_NAV, HO_HTML, HO_CSS } from "./s21-heizung-heizopt.js?v=8.1.1";
import { installDisplay, DSP_NAV, DSP_HTML, DSP_CSS } from "./s21-heizung-display.js?v=8.1.1";
import { installSpeicher, SP_NAV, SP_HTML, SP_CSS } from "./s21-heizung-speicher.js?v=8.1.1";
import { installDesign, DESIGN_CSS, HZW_HTML, UB_HTML } from "./s21-heizung-design.js?v=8.1.1";
import { installEffizienz, EFZ_NAV, EFZ_HTML, EFZ_CSS, BRIEF_HTML } from "./s21-heizung-effizienz.js?v=8.1.1";
import { installHeute, HEUTE_NAV, HEUTE_HTML, HEUTE_CSS } from "./s21-heizung-heute.js?v=8.1.1";
import { installLogbuch, LOGBUCH_NAV, LOGBUCH_HTML, LOGBUCH_CSS } from "./s21-heizung-logbuch.js?v=8.1.1";
import { installHausverstand, HAUSVERSTAND_NAV, HAUSVERSTAND_HTML, HAUSVERSTAND_CSS } from "./s21-heizung-hausverstand.js?v=8.1.1";
import "./s21-heizung-oelwp.js?v=8.1.1";
import { installDirekt, DX_CSS } from "./s21-heizung-direkt.js?v=8.1.1";
import { installStart, START_CSS } from "./s21-heizung-start.js?v=8.1.1";
import { installEplan, EP_HTML, EP_CSS } from "./s21-heizung-eplan.js?v=8.1.1";
import { installBox, BOX_NAV, BOX_HTML, BOX_CSS } from "./s21-heizung-box.js?v=8.1.1";
import { installMehr, KAL_HTML, ARCHIV_HTML, MEHR_CSS } from "./s21-heizung-mehr.js?v=8.1.1";
import { installBerichte, BERICHTE_CSS } from "./s21-heizung-berichte.js?v=8.1.1";
import { installStrategie, STRAT_NAV, STRAT_HTML, STRAT_CSS, WARUM_HTML } from "./s21-heizung-strategie.js?v=8.1.1";
import { installHaushalt, HH_NAV, HH_HTML, HH_CSS, WOCHE_HTML, CHECK_HTML, UPDATE_HTML, ABZ_HTML } from "./s21-heizung-haushalt.js?v=8.1.1";

const festEur = (x) => { const v = Number(x) || 0; return v >= 1.5 ? v / 100 : v > 0 && v < 0.03 ? v * 100 : v; };
const PANEL_VERSION = "8.1.1";

/* Neuerungen für „Was ist neu“ (neueste zuerst) */
const CHANGELOG = [
  ["8.1.1", [
    ["Öltank: Form, Maße und Anzahl der Behälter lassen sich jetzt auch mit Füllstands-Sensor ändern (Haushalt › Öl › „Tank einrichten / ändern“)."],
  ]],
  ["8.1.0", [
    ["<b>🔥 Öl & Wärmepumpe</b> (neue Seite und Dashboard-Karte <code>custom:hauszentrale-oelwp-card</code>): Puffer oben/Mitte/unten in Farbe mit 24-h-Verlauf, Wärmepumpe Ein/Aus mit Vorlauf/Rücklauf/Außen/Leistung/COP, Öl freigegeben/gesperrt, Automatik/Hand und alle Sollwerte direkt änderbar."],
    ["<b>Automatik nach Puffer Mitte:</b> Wärmepumpe mit Hysterese und Mindestlaufzeit, Schutzsperre bei heißem Puffer (Kamin), Öl nur als Reserve, wenn die Wärmepumpe den Puffer nicht hält, Frostschutz, nach Neustart sicher „Öl frei“, Meldungen."],
    ["Wärmepumpe auch als <b>climate</b> schaltbar (z. B. ha-foxair). Neue Fühler „Puffer 1/2 Mitte“ und „Öl-Freigabe“ unter ⚙ › Sensoren."],
  ]],
  ["8.0.0", [
    ["<b>🧠 Hausverstand:</b> ein gemeinsamer 48-Stunden-Plan für Speicher, Miner, Wärmepumpe und Puffer – geringste Kosten bei gleichem Komfort. Läuft erst nur im Vergleich (Hausverstand / bisherige Regelung / nichts tun); mit einem Knopf übernimmt er Speicher und Miner."],
    ["<b>🎛️ Spielwiese:</b> „Was wäre, wenn …?“ – größerer Speicher, mehr PV, zweiter Miner, Wärmepumpe, größerer Puffer, fester Strompreis – für die nächsten 48 h oder die aufgezeichneten Tage."],
    ["<b>📏 Wie steht mein Haus da?</b> Autarkie, Eigenverbrauch, Grundlast, PV-Ertrag, Heizwärme je m², Miner-J/TH und Speicher-Wirkungsgrad neben typischen Werten – eingebaut, ohne Server."],
    ["<b>🩺 Fehlerdiagnose:</b> meldet, wenn das Haus vom Gelernten abweicht (mehr Wärmebedarf, Grundlast-Sprung, Speicher wird nicht voll) – mit „Passt so“ lernt sie dazu."],
    ["<b>📜 Rezepte:</b> Einstellungen als Vorlage speichern, teilen und übernehmen – ohne Passwörter, Sensoren oder Anlagendaten, mit Vorschau und Zurück-Rezept."],
  ]],
  ["7.5.0", [
    ["<b>📬 Wochen- und Monatsbrief</b> als Push (So 18 Uhr / am 1.): gespart, Sonne, Netz, Autarkie, Miner-Wärme, Vergleich zur Vorwoche."],
    ["<b>🚿 Duschen-Zähler</b> (Familie, Puffer-Karte, Sensor fürs Dashboard) und optional Push, wenn warmes Wasser knapp wird."],
    ["<b>📌 Familien-Pinnwand</b> auf der Familienseite – jeder darf Notizen anheften, mit Ablaufdatum."],
    ["<b>💡 Was kostet mich …?</b> (☀️ Heute): Waschmaschine, Trockner, Auto, Sauna … – jetzt, beste Zeit heute und bis morgen, mit Sonnenanteil."],
    ["<b>🎟️ Gäste-Links</b> (⚙ › Check): Seite ohne Anmeldung mit Ampel, warmem Wasser, Wetter und WLAN-QR-Code, läuft von selbst ab."],
    ["<b>🧊 Sensor-Wächter:</b> eingefrorene Netz-/PV-Sensoren → Speicher regelt sich selbst; eingefrorene Miner-Wasserfühler → Warnung und Notaus."],
    ["<b>💸 Negative Preise:</b> Speicher wird dann aus dem Netz voll geladen, optional wird die Einspeisung abgeregelt."],
    ["<b>🩺 Miner-Gesundheit</b>, <b>🚗 Kostenlos-laden-Rechner</b> und <b>🎉 Jahresrückblick</b> auf 📈 Effizienz; neue Sensoren Ampel, heute gespart und warme Duschen für Handy-Widgets."],
  ]],
  ["7.4.1", [
    ["<b>📟 Wanddisplay & Tablet:</b> die eigene App startet mit Parametern direkt in einer Ansicht und springt nach einer Weile ohne Berührung dorthin zurück – z. B. <code>…/hauszentrale?ansicht=familie&amp;zurueck=120&amp;leiste=0</code> (Ansichten: familie, heute, overview, speicher, raeume, kompakt, wand)."],
  ]],
  ["7.4.0", [
    ["<b>📋 Neue Seite „Logbuch“</b> mit <b>Testprotokoll</b> (alle noch unbestätigten Funktionen, „zuletzt ausgelöst“ trägt die Hauszentrale selbst ein, du hakst ✓/✗ mit Notiz ab), <b>Zeitleiste</b> „Was hat die Hauszentrale gemacht?“ (geschaltet, Speicher, Heizung, Geräte, Push, Sicherheit, Wetter – bis 7 Tage, filterbar), <b>Lern-Bericht</b> (Grundlast, Puffer-Abkühlung, Wärmebedarf, Heizkurve, Wärmetauscher, Speicher-Wirkungsgrad, PV-Prognose) und <b>Fehlerbericht</b> zum Herunterladen (ohne Passwörter)."],
    ["<b>🏠 Mehrere Häuser in der eigenen App:</b> weitere Home-Assistant-Häuser mit Adresse und Zugriffstoken hinzufügen und unten rechts umschalten."],
    ["<b>📷 Zählerstand per Foto:</b> beim manuellen Zähler fotografieren – die Ziffern werden erkannt und eingetragen, du prüfst und speicherst."],
  ]],
  ["7.3.0", [
    ["<b>🩺 Einrichtungs-Check mit Ampel</b> (⚙ › Check): Note von 0–100, neue Prüfungen (eingefrorene Sensoren, PV nachts, Speicher über 100 %, Push-Dienst weg), <b>„Jetzt beheben“</b> springt direkt zum richtigen Feld, <b>Test-Push</b> per Knopf."],
    ["<b>❓ Warum?</b> erklärt jetzt auch Speicher (inkl. Plan, Mittagsspitze, „regelt sich selbst“), Wallbox/Auto und auffällige Räume – mit Knopf „Ändern ›“ zur passenden Seite."],
    ["<b>🌍 Übersetzungen</b> für die neuen Seiten (Heute, Familie, Ersparnis, Mining-Bilanz, App, Check) auf Englisch, Niederländisch, Französisch und Spanisch."],
    ["<b>💾 Jede Nacht automatisch sichern</b> (3:17 Uhr, mit allem Gelernten, die letzten 14) – Liste mit „Einspielen“ und „Jetzt sichern“ unter ⚙ › Check, Sicherung & Hilfe."],
    ["<b>👁️ Nur beobachten:</b> neue Schätzung „Hättest du sie machen lassen: rund X €“ aus dem Energieplan."],
    ["<b>💱 Tarif-Vergleich</b> rechnet mit deinen eigenen Stundenwerten und vergleicht neu die Einspeisung: feste Vergütung gegen Börsenwert zu deinen Einspeise-Stunden."],
    ["<b>🌪️ Wetterwarnung zum Haus:</b> Push mit passenden Tipps (Sturm, Gewitter, Starkregen, Frost, Hitze); auf Wunsch fahren Raffstores bei Sturm hoch und Rollläden bei Hitze tagsüber zu (⚙ › Wetter &amp; Müll)."],
  ]],
  ["7.2.1", [
    ["<b>🪟 Fenster ohne Kontakt:</b> keine Fehlalarme mehr durch einzelne Ausreißer, Messsprünge, mildes Wetter oder den Thermostat-Fühler, der nach dem Schließen des Ventils abkühlt. Vermutete Fenster heißen jetzt „offen?“ und haben den Knopf <b>„War nicht offen“</b> – der Raum wird dann sofort normal geregelt und künftig unempfindlicher. Die Vermutung endet von selbst, sobald es wieder wärmer wird."],
  ]],
  ["7.2.0", [
    ["<b>☀️ Neue Seite „Heute“:</b> Plan und Wirklichkeit des Tages (PV-Prognose gegen gemessen, Netz, Speicher-Plan, Miner-Plan, Strompreis, beste Stunden für große Geräte, Puffer voll/nachheizen), <b>Autarkie-Uhr</b> (24 Stunden als Ring, Rekord ohne Netz am Stück), <b>Puffer als Thermometer</b> mit „reicht bis“ und <b>Wochenvergleich</b> mit Begründung."],
    ["<b>👪 Familienansicht:</b> große, einfache Kacheln – Ampel „Jetzt Sonnenstrom“, warmes Wasser, Speicher, beste Zeit, heute gespart. Benutzer ohne Admin-Rechte landen beim ersten Öffnen dort."],
    ["<b>⚡ Neue Dashboard-Karte „Energie auf einen Blick“</b> – in der eigenen App per Knopf „Kompakt“ als Startansicht."],
    ["<b>🧺 Geräte:</b> „fertig“ kommt als Push, sobald ein Gerät mit Leistungsmessung 10 min ruht – auch ohne Planung. Neu „Start abfangen“: Gerät normal starten, die Hauszentrale schaltet die Steckdose ab und zur besten Zeit wieder ein."],
    ["<b>⛏️ Mining-Abwärme-Bilanz</b> je Monat (📈 Effizienz) und <b>🧾 Jahresübersicht</b> zum Drucken/als PDF (PV, Eigenverbrauch, Einspeisung, Vergütung)."],
    ["<b>🔥 Rauch-/Gasmelder:</b> sperrt jetzt auch Wärmepumpe, Wallbox und Auto-Laden und schickt den Alarm an alle Handys mit der Home-Assistant-App."],
  ]],
  ["7.1.0", [
    ["<b>📱 Eigene App:</b> die Hauszentrale ohne Home-Assistant-Oberfläche unter <code>…/hauszentrale</code> – einmal anmelden, zum Startbildschirm hinzufügen. Familie ohne Admin-Rechte sieht alles, kann nichts verstellen. Anleitung für Tailscale (unterwegs, ohne Portfreigabe) unter ⚙ › Check &amp; Hilfe."],
    ["<b>💶 Ersparnis seit dem Neustart</b> (📈 Effizienz): Euro je Baustein – Solar direkt, Speicher, Einspeisung, Auto → Haus, Miner-Wärme, Wärmepumpe – heute, gesamt und je Tag, nur aus der eigenen Aufzeichnung."],
    ["<b>🌞 Mittagsspitze abfangen</b> (⚙ › Solar &amp; Speicher): reicht die Prognose sicher für einen vollen Speicher, lädt er vormittags nur mit dem Teil über der Grenze – mittags bleibt Platz für die Spitze."],
    ["<b>⚡ Hoymiles lokal umschalten:</b> neues Häkchen beim DTU-Stick – die Betriebsart wird direkt am Stick gesetzt, die Cloud springt ein, wenn das nicht klappt."],
    ["Energiefluss: Strom aus dem Auto ins Haus ist jetzt eine eigene Quelle (vorher als Netzbezug gezählt)."],
  ]],
  ["7.0.6", [
    ["<b>☀️ Solar-Seite nur noch mit eigenen Daten:</b> Verlauf, Tabelle und Bilanz kommen aus der Aufzeichnung der Hauszentrale (ab dem Neustart bei null) – nicht mehr aus dem Energie-Dashboard von Home Assistant, dessen Geräte-Zähler falsche Summen geliefert hatten."],
  ]],
  ["7.0.5", [
    ["<b>Hoymiles lokal:</b> Seriennummern von Stick und Wechselrichter werden als Zahl übergeben (Fehler „required argument is not an integer“). Fehlermeldung nennt jetzt den Schritt und die gefundenen Seriennummern."],
  ]],
  ["7.0.4", [
    ["<b>🔁 Speicher laden sich gegenseitig?</b> Die Speicher-Seite erkennt es (länger als 90 s), nennt die Ursache und bietet die Abhilfe mit einem Knopf an: den Speicher, der sich selbst regelt, von der Hauszentrale regeln lassen."],
  ]],
  ["7.0.3", [
    ["<b>⚡ Hoymiles lokal:</b> Ladestand und Leistung direkt vom DTU-Stick (alle 35 s statt alle 5 min aus der Cloud) – Umschalten weiter über die Cloud. IP des Sticks beim Speicher eintragen; fällt lokal aus, kommen die Werte automatisch aus der Cloud."],
  ]],
  ["7.0.2", [
    ["<b>🔋 Kein Umladen zwischen Speichern:</b> Lädt ein Speicher (z. B. Hoymiles in eigener Regie), gibt der andere (z. B. Zendure) nur noch ab, was das Haus wirklich braucht – und lädt nicht mit dem, was ein anderer abgibt. Lädt ein Speicher trotz „Normal“ weiter aus dem Netz, wird die Betriebsart neu gesendet."],
  ]],
  ["7.0.1", [
    ["<b>Speicher-Seite:</b> negative Werte eines PV-Sensors (z. B. Wechselrichter-Leistung beim Laden aus dem Netz) zählen als 0 – Hausverbrauch stimmt wieder, mit Hinweis auf den Sensor. Kapazität je Speicher kommt vom Gerät selbst, nicht mehr vom Platz."],
  ]],
  ["7.0.0", [
    ["<b>🧹 Neu starten bei null</b> (⚙ › Check & Hilfe): alle Einstellungen, Statistiken, Zähler, Verläufe und alles Gelernte weg – nur die Sensor-Zuordnung bleibt (Geräte und Push auf Wunsch). Vorher automatische Sicherung."],
  ]],
  ["6.9.1", [
    ["<b>Hoymiles:</b> Laden/Abgeben wird richtig erkannt, PV ist nie mehr negativ (die „−2,8 kW Sonne“ war die Wechselrichter-Leistung beim Laden aus dem Netz). Die Speicher-Seite zeigt, wie alt die Cloud-Werte sind (die Cloud erneuert nur etwa alle 5 Minuten). „Testen“ zeigt die Rohdaten."],
    ["Doppelt angelegte Cloud-Speicher (gleiches Konto, einmal mit, einmal ohne Anlagen-Nummer) werden zusammengelegt."],
  ]],
  ["6.9.0", [
    ["<b>🔁 Wärmetauscher-Check</b> (Effizienz): Temperaturabstand warm/kalt, übertragene Leistung, Verlauf je Tag – Push, wenn er verkalkt oder verschmutzt."],
    ["<b>§14a für alles:</b> gedimmt werden jetzt auch Wallbox, ladende Autos und das Anheben der Wärmepumpe – die Wärmepumpe geht vor, der Miner bekommt den Rest. Netzentgelt nach Uhrzeit (Modul 3) gilt auch beim festen Tarif."],
    ["<b>⚡ Stromausfall-Ablauf</b> (Speicher): Miner, Wallbox, Heizstab, Wärmepumpe und eigene Schalter aus, Push mit Restlaufzeit – danach alles wieder an. Immer sichtbar: wie lange Speicher + Auto reichen."],
    ["<b>🚗 Wochenplan fürs Auto:</b> jeder Tag eigene Abfahrt und eigenes Ziel; Zähler „Auto → Haus“ mit gespartem Netzstrom."],
    ["<b>💾 Sicherung</b> jetzt mit allem Gelernten und wahlweise ohne Passwörter (beim Einspielen bleiben die gespeicherten Passwörter)."],
  ]],
  ["6.8.0", [
    ["<b>🏠 Anlage:</b> Temperaturen Wärmetauscher → Puffer wieder da („Wasser Miner 1/2“), Miner-Seite mit den neuen Fühlern."],
    ["<b>🔋 Speicher nicht mehr doppelt:</b> dasselbe Gerät (gleiche Seriennummer/Adresse) wird nur einmal geführt – bestehende Doppelte werden automatisch entfernt."],
    ["<b>Bis zu 5 Batteriespeicher und 5 Solaranlagen</b> – Anzahl unter Einstellungen › Solar & Speicher wählen."],
  ]],
  ["6.7.0", [
    ["<b>🔁 Hausspeicher aus dem Auto füllen:</b> das Auto gibt eine feste Leistung (z. B. 3.500 W) ab, bis der Hausspeicher voll ist – nie ins Netz, nie unter die Fahrreserve."],
    ["<b>Laden auswärts / auf Arbeit:</b> zu Hause wird das Auto nie aus dem Netz geladen, sein Strom wird immer zuerst genutzt."],
    ["<b>🏠 Anlage mit Wärmetauscher:</b> Miner → Wärmetauscher → Puffer, eigene Vorlauf-/Rücklauf-Fühler auf beiden Seiten; Vorlauf warm, Rücklauf blau, mit Fluss."],
  ]],
  ["6.6.0", [
    ["<b>🔁 Bidirektionales Laden:</b> das E-Auto als zweiter Hausspeicher (V2H) – mit Fahrreserve, Abfahrtszeit und Ziel-Ladestand. Der Hausspeicher kommt zuerst, das Auto springt ein, wenn er nicht reicht."],
    ["<b>Energieplan fürs Auto:</b> lädt in den günstigsten Stunden vor der Abfahrt, hebt den Autoakku auf, wenn Netzstrom gerade billig ist, und speist auf Wunsch (V2G) in teuren Stunden ein. Bei Unwetterwarnung bleibt das Auto voll."],
    ["<b>Anbindung ohne fremde Integration:</b> Modbus mit eigenen Registern, MQTT oder HTTP – dazu Hinweise zu Quasar 2, BMW Wallbox Professional, E3/DC EDISN, ambiCHARGE, Kathrein KWB. Auch im Einrichtungs-Assistenten."],
    ["<b>🔋 Speicher-Seite:</b> neue Karte „Auto als Speicher“ mit Ladestand, Reserve, Ziel und Plan der nächsten 24 Stunden."],
  ]],
  ["6.5.0", [
    ["<b>🛢️ Öltank mit Sensor:</b> Ultraschall-Abstand (oder Liter/%) – einmal am Tag ein ruhiger Wert, Ø Verbrauch 7/30 Tage, Tankungen automatisch erkannt, <b>Bestell-Erinnerung</b> mit Lieferzeit."],
    ["<b>🔧 Neue ESP-Bausteine:</b> A02YYUW-Ultraschall, Leistungsmesser PZEM-004T, Wärmemengenzähler, Anlagendruck, Abgastemperatur, Brenner-läuft-Erkennung (230 V), Wassermelder – mit Einkaufsliste und „Was kann ich bauen?“."],
    ["<b>☀️ Morgen-Briefing</b> in der Übersicht (auf Wunsch als Push): Wetter, Sonne, günstige Stunden, Plan und To-dos."],
    ["<b>Effizienz:</b> Stromrechnung im Voraus, Einspeisung & Bezug gegen den Zählerstand prüfen, Tarif-Vergleich mit Börsenpreisen und deinem Verbrauchsprofil, hydraulischer Abgleich."],
  ]],
  ["6.4.0", [
    ["<b>📈 Neue Seite „Effizienz“:</b> Autarkie-Ziel mit Fortschritt und wer Netzstrom zieht, Dauerverbraucher (Grundlast nachts, je Gerät mit Shelly/Tasmota), PV-Gesundheit, Wärmepumpe (Takten, Abtauen, COP je Monat), Heizkurven-Vorschlag und „Was wäre wenn?“ (mehr PV, dynamischer Tarif, Wärmepumpe statt Öl)."],
    ["<b>🚿 Warmwasser mit Sonnenstrom:</b> mittags mit Überschuss höher laden – per Heizstab-Schalter oder Warmwasser-Knopf der Wärmepumpe."],
    ["<b>Dashboard-Karte „Heizung live“</b> (custom:energiezentrale-heizung-card)."],
    ["<b>Korrekturen:</b> Füllstand der Puffer jetzt überall gleich gerechnet (wie auf der Seite Anlage, mit Hinweis „nutzbar ab … °C“), Kessel zeigt „heizt (Regulär)“, Sonne ohne negative Werte, Texte auf den Tanks lesbar. Hoymiles: mehrere Anmeldewege und längere Wartezeit für die Cloud."],
  ]],
  ["6.3.0", [
    ["<b>✨ Neues Design:</b> moderner Kopf, Karten und Navigation – Akzentfarbe wählbar (Türkis, Blau, Violett, Grün, Orange, Rosé), „Klassisch“ bleibt verfügbar."],
    ["<b>🔥 Heizung live:</b> alle Heizungen (Wärmepumpe, Miner, Kamin, Kessel, Sonne) und alle vorhandenen Puffer samt Warmwasser in einem Bild."],
    ["<b>✏️ Übersicht anpassen:</b> Karten ein- und ausblenden und die Reihenfolge ändern."],
    ["<b>🌡️ Was kostet die Wärme gerade?</b> Alle gewählten Heizungen im Vergleich – die Wärmepumpe mit COP nach Außentemperatur. Die günstigste Heizung ist jetzt der Maßstab für „Lohnt sich das?“."],
  ]],
  ["6.2.0", [
    ["<b>Hoymiles HYS / HAS / HYT direkt:</b> über die S-Miles Cloud – ohne weitere Integration. Erkennt, wenn dein Konto die Betriebsart nicht ändern darf, und sagt, was zu tun ist. Schritt-für-Schritt-Anleitung im Assistenten."],
    ["<b>📋 Anleitungen im Einrichtungs-Assistenten</b> für Speicher, Wallboxen und Wärmepumpen – direkt beim Gerät."],
    ["<b>Mehrere Speicher klug aufteilen:</b> z. B. Zendure + Hoymiles – nach Ladestand und Größe, mit Rangfolge, ohne gegeneinander zu arbeiten."],
    ["<b>🚗 Wallboxen direkt:</b> go-e, KEBA, Alfen, openWB 2, Easee – Strom folgt dem PV-Überschuss, 1/3 Phasen automatisch, Modi PV / Min+PV / Schnell."],
    ["<b>♨️ Wärmepumpen direkt über Modbus:</b> Lambda und iDM bekommen den PV-Überschuss, Stiebel Eltron (ISG) und NIBE S-Serie SG-Ready ohne Relais."],
    ["<b>⛈️ Notstrom-Reserve:</b> bei Unwetterwarnung des DWD hält der Speicher die Reserve – oder von Hand für 12 h."],
    ["<b>💡 Lohnt sich ein größerer Speicher?</b> Aus deinen echten Messwerten: Ersparnis und Amortisation für 5/10/15 kWh mehr."],
  ]],
  ["6.1.0", [
    ["<b>🔋 Neue Seite „Speicher“:</b> Wechselrichter und Batterien als Bild – Sonne, Haus, Netz und Speicher mit Füllstand und Fluss live, wie beim Puffer. Darunter die Steuerung (Automatik, Laden, Halten, Normal, Grenzen), der Plan der nächsten 24 Stunden mit Begründung und die Einrichtung: Hersteller und Modell wählen, Verbindung testen, Probelauf – direkt oder über Home Assistant.", "<b>New battery page.</b>"],
  ]],
  ["6.0.0", [
    ["<b>🧭 Neuer Einrichtungs-Assistent – Energie zuerst:</b> Was hast du? PV, Speicher, Wärmepumpe, E-Auto, Heizung – und als Bonus einen Miner. Der Assistent fragt nur danach: Zähler, Stromtarif (Anbieter wählen), Speicher (Hersteller wählen, Verbindung testen), Wärmepumpe, E-Auto, Energieplan.", "<b>New setup wizard, energy first.</b>"],
    ["<b>⚡ Speicher direkt verbunden – ohne weitere Integration:</b> SMA, Huawei, Sungrow, Fox ESS, Marstek, Victron, Fronius GEN24, Zendure SolarFlow/Hyper (lokal), Hoymiles MS-A2 (MQTT) und „eigene Register“ für jedes andere Modbus-Gerät. Balkonspeicher regelt die Hauszentrale selbst auf Nulleinspeisung. Mit Verbindungstest und Probelauf.", "<b>Batteries connected directly.</b>"],
    ["<b>🔌 Shelly, Tasmota, ESPHome direkt:</b> Zähler, Steckdosen und Relais ohne Umweg – ihre Werte erscheinen als sensor.hauszentrale_… und lassen sich überall zuordnen.", "<b>Shelly, Tasmota, ESPHome directly.</b>"],
    ["<b>📈 Strompreise selbst geholt:</b> Börse (alle wichtigen Zonen Europas), aWATTar oder Tibber – mit Vorlagen für Tibber, Octopus, Rabot, Ostrom, 1KOMMA5°, EWS, Frank Energie u. a. und dem Netzentgelt nach Uhrzeit (§ 14a Modul 3).", "<b>Spot prices fetched directly.</b>"],
    ["<b>🚗 E-Auto, Warmwasser & Heizstab im Energieplan:</b> fertig bis zur Frist, in den günstigsten oder sonnigsten Stunden – der Hausspeicher wird nicht ins Auto entleert.", "<b>EV, hot water, heating rod in the energy plan.</b>"],
    ["<b>🎯 Plan gegen Wirklichkeit:</b> Jeden Tag wird nachgerechnet, was der Plan erwartet hat und was wirklich war. Der Plan korrigiert Verbrauch und Speicher-Wirkungsgrad selbst.", "<b>Plan vs. reality.</b>"],
    ["<b>🩺 Box-Check</b> (Geräte & System): Sicherung, Updates, Zeitzone, Standort, SD-Karte oder SSD, Speicherplatz.", "<b>Box check.</b>"],
  ]],
  ["5.9.0", [
    ["<b>⚡ Energieplan – eigener Energiemanager:</b> Plant bis zu 48 Stunden voraus: Hausspeicher laden, halten oder normal, je nach Strompreis, Sonne und gelerntem Verbrauch. Zeigt jede Entscheidung mit Begründung und die Ersparnis (Seite 📅 Fahrplan). Funktioniert auch ganz ohne Miner.", "<b>Energy plan.</b>"],
    ["<b>♨️ Wärmepumpe nach Preis und Sonne:</b> Ein Teil des Tagesverbrauchs wandert in günstige oder sonnige Stunden (SG-Ready-Empfehlung), in teuren Stunden auf Wunsch Sperre. Räume können mitziehen: etwas wärmer bei günstigem Strom, etwas kühler bei teurem.", "<b>Heat pump by price and sun.</b>"],
    ["<b>✋ Von Hand & 📅 feste Zeiten:</b> Speicher jederzeit laden, halten oder normal – Wärmepumpe anheben oder sperren, für 1–24 h. Feste Zeitfenster im Fahrplan (z. B. täglich 02–05 Uhr laden) gehen immer vor.", "<b>Manual control and fixed windows.</b>"],
  ]],
  ["5.8.0", [
    ["<b>🧩 Neue Seite „Geräte & System“:</b> Geräte und Dienste direkt in der Hauszentrale hinzufügen (Shelly, ESPHome, Fritz!Box, Wechselrichter, Zigbee …) – mit den Einrichtungs-Assistenten von Home Assistant, ohne Home Assistant zu öffnen. Dazu: im Netz gefundene Geräte, Zigbee anlernen, Geräte umbenennen und Räumen zuordnen, Dienste neu laden oder entfernen, Updates, Datensicherung, Neustart.", "<b>Devices & system page.</b>"],
    ["<b>🖥️ Box-Modus:</b> Die Hauszentrale wird die einzige Oberfläche – Seitenleiste von Home Assistant aus, Hauszentrale als Startseite. Ideal für einen Raspberry Pi als „Hauszentrale-Box“ mit Tablet an der Wand. Anleitung im README.", "<b>Box mode.</b>"],
  ]],
  ["5.7.1", [
    ["<b>📅 Nachträglich eintragen:</b> Öl-Messungen, „Stand setzen“, Tankungen und Zählerstände lassen sich mit beliebigem vergangenem Datum eintragen – die Auswertung wird jedes Mal komplett neu gerechnet, egal in welcher Reihenfolge. Alle Eingaben stehen in einer Liste und lassen sich einzeln löschen; ein Zählerstand, der kleiner ist als davor, wird angezeigt.", "<b>Enter readings retroactively.</b>"],
  ]],
  ["5.7.0", [
    ["<b>📊 Verbrauchs-Auswertung für Öl, Gas, Strom, Wärmepumpe, Wasser:</b> Nach jeder Eingabe – Ø je Tag (zuletzt, 30 Tage, gesamt), Hochrechnung aufs Jahr mit Kosten, Monate mit Vorjahr, jeder Zeitraum zwischen zwei Eingaben, Jahre. Bei Heizung zusätzlich Grundlast (Warmwasser) und Verbrauch je Gradtag – so sind kalte und milde Monate vergleichbar. Gas in kWh (Brennwert × Zustandszahl), Preis je kWh wie auf der Rechnung; Wärmepumpen-Zähler mit Jahresarbeitszahl, wenn ein Wärmemengenzähler dabei ist. „Stand setzen“ beim Öl zählt jetzt wie eine Messung.", "<b>Consumption analysis for oil, gas, heat pump.</b>"],
    ["<b>🔧 ESP-Sensor-Baukasten</b> (Seite Ansichten): Temperaturfühler DS18B20, Öltank-Füllstand per Ultraschall (rechnet gleich in Liter nach deiner Tankform), Stromzähler-Lesekopf, Impulszähler für Gas und Wasser, Raumklima, Taster, Relais – fertiger ESPHome-Code.", "<b>ESP sensor builder.</b>"],
    ["<b>🛡️ Sicherheitswächter:</b> Notaus direkt am ESP – schaltet den Miner ab, wenn das Wasser zu heiß wird, der Fühler ausfällt oder (wahlweise) Home Assistant weg ist; die Pumpe läuft weiter.", "<b>Safety watchdog on the ESP.</b>"],
    ["<b>🆘 Notfall-Mappe</b> (Seite Haushalt): wichtige Nummern, wo Wasser, Gas und Strom abgedreht werden, Sicherungen – zum Ausdrucken.", "<b>Emergency folder.</b>"],
    ["<b>🧰 Bericht für den Heizungsbauer</b> (Seite Heizung optimieren): Anlage, Temperaturen im Zeitraum, wirksame Heizkurve, Takten, JAZ, Abgleich, Gebäude – zum Ausdrucken oder als PDF.", "<b>Report for the heating engineer.</b>"],
  ]],
  ["5.6.0", [
    ["<b>🛢️ Öltank ohne Sensor:</b> Form (rechteckig, liegender oder stehender Rundtank, Peiltabelle), Maße oder Inhalt vom Typenschild und Anzahl verbundener Behälter eintragen – dann alle paar Wochen mit dem Zollstock messen. Die Hauszentrale rechnet die Liter aus, zeigt den Tank als Bild, verbucht den Verbrauch zwischen den Messungen und sagt, wie lange das Öl reicht (Seite Haushalt).", "<b>Oil tank by dipstick measurement.</b>"],
  ]],
  ["5.5.0", [
    ["<b>📹 Kamera- und Klingel-Melder selbst wählen:</b> Unter Überwachung › Einstellungen für jede Kamera eigene Melder (z. B. „Person erkannt“); alle Listen mit Suche und „alle anzeigen“ – auch Melder, die nicht automatisch erkannt wurden. Ereignis-Entitäten (event.*) zählen jetzt als Auslöser.", "<b>Choose camera and doorbell sensors yourself.</b>"],
    ["<b>🔋 Akku-Gesundheit:</b> nutzbare Kapazität je Speicher aus Ladestand und Leistung gelernt, Vollzyklen, Wirkungsgrad, Vergleich mit dem Vorjahr (Seite Solar).", "<b>Battery health.</b>"],
    ["<b>☀️ PV-Wächter erweitert:</b> erkennt schwache Uhrzeiten (Verschattung) und vergleicht jeden Monat mit dem Vorjahr (Verschmutzung, Alterung).", "<b>PV shading and soiling check.</b>"],
    ["<b>💶 Tarif-Check erweitert:</b> rechnet zusätzlich einen eigenen Wärmepumpen-Tarif durch – mit dem Sonnenstrom, den die Wärmepumpe dann nicht mehr nutzen kann.", "<b>Heat pump tariff check.</b>"],
    ["<b>📅 Kalender:</b> Urlaub, Gäste, Homeoffice … aus Kalendern lesen – Räume warm oder sparsam, Anwesenheit auf Urlaub, Warmwasser vorher laden (Seite Zuhause).", "<b>Calendar rules.</b>"],
    ["<b>🗄️ Eigenes Datenarchiv:</b> die Hauszentrale schreibt ihre Werte selbst als CSV je Monat mit – unabhängig von Home Assistant, Download einzeln oder als ZIP (Seite Auswertung).", "<b>Own data archive (CSV).</b>"],
  ]],
  ["5.4.2", [
    ["<b>📖 Neue Anleitung:</b> Das README beschreibt jetzt die ganze Hauszentrale – PV & Strom, Mining, Heizung & Wärmepumpe, Zuhause, Lernen und Displays – mit neuen Bildern.", "<b>New README.</b>"],
    ["<b>Übersicht:</b> Der leere orange Balken oben ist weg.", "<b>Removed empty orange bar on the overview.</b>"],
  ]],
  ["5.4.1", [
    ["<b>🔧 „Heizung optimieren“ und „Zuhause“ luden nicht:</b> Fehler „expected str at 'id'“ – ein Feldname kollidierte mit der Nachrichten-Nummer von Home Assistant. Behoben; damit funktionieren auch Szenen, Geräte-Start, Zeitplan übernehmen und Raumfühler speichern.", "<b>Fixed “expected str at 'id'” on the optimiser and home pages.</b>"],
    ["<b>🔋 Vorzeichen je Speicher:</b> Unter Einstellungen › Hausspeicher lässt sich für jeden Speicher einzeln einstellen, ob sein Sensor Laden negativ anzeigt (positiv = Abgabe ins Haus).", "<b>Charge sign per battery.</b>"],
  ]],
  ["5.4.0", [
    ["<b>📟 Display-Baukasten:</b> Neue Seite „🎛️ Ansichten“. 12 gängige ESP-Displays zur Auswahl (OLED SSD1306/SH1106/SSD1309, TFT ST7789/ILI9341/ILI9488, Cheap Yellow Display mit Touch, TTGO T-Display, E-Paper 2,9\"/4,2\"), beliebig viele Displays und Seiten, 13 Bausteine (große Werte, Puffer-Grafik, Energiefluss, Verlauf, Räume, Uhr …), Vorlagen, Vorschau mit echten Werten und fertiger ESPHome-Code zum Kopieren oder Herunterladen.", "<b>ESP display builder.</b>"],
    ["<b>🧭 Menü sortieren:</b> Reihenfolge der Seiten oben in der Leiste selbst festlegen und einzelne Seiten ausblenden.", "<b>Reorder and hide menu tabs.</b>"],
  ]],
  ["5.3.3", [
    ["<b>🔧 „Heizung optimieren“ blieb leer:</b> Wurde die Seite geöffnet, während die Hauszentrale noch startete, kam nichts mehr. Jetzt steht „lädt …“, die Seite lädt von selbst nach und zeigt bei einem Fehler den Grund an.", "<b>Heating optimiser page no longer stays empty.</b>"],
    ["<b>„Startet …“ im Kopf:</b> Im Handbetrieb (und ohne Miner) blieb der Status nach einem Neustart auf „Startet …“ stehen – jetzt steht dort z. B. „Handbetrieb – Miner aus“.", "<b>Status no longer stuck at “Starting …”.</b>"],
  ]],
  ["5.3.2", [
    ["<b>📍 Eigener Raumfühler je Raum:</b> Jeder Raum kann einen separaten Temperaturfühler bekommen – wahlweise nur zum Messen & Lernen, ohne die Thermostate zu beeinflussen. Ist ein Fühler eingetragen, lernt die Hauszentrale nur mit ihm. Einstellbar unter „🌡️ Räume“ und direkt bei „Lernt mit & spart“ › Raum-Wärmemodell.", "<b>Separate room sensor per room (measure & learn only).</b>"],
  ]],
  ["5.3.1", [
    ["<b>🏠 Neuer Name überall:</b> Die Integration heißt jetzt auch in Home Assistant, HACS und bei den Entitäten „Hauszentrale“. Entitäts-IDs, Automationen und Einstellungen bleiben unverändert.", "<b>Renamed to Hauszentrale everywhere.</b>"],
    ["<b>📝 Beschreibung beim Aktualisieren:</b> Neue Releases bekommen automatisch die Neuerungen als Text, den HACS beim Aktualisieren anzeigt.", "<b>Release notes in HACS.</b>"],
  ]],
  ["5.3.0", [
    ["<b>🧠 Raum-Wärmemodell:</b> Jeder Raum lernt, wie schnell er auskühlt, wie stark die Heizung wärmt und wie viel die Sonne bringt. Vorheizen startet damit inkl. Wetterprognose auf die Minute; zeigt auch, ab wann Nachtabsenkung nichts mehr bringt.", "<b>Room thermal model.</b>"],
    ["<b>☀️ Sonnengewinn je Raum:</b> Sonnenräume heizen vormittags weniger, wenn laut Prognose Sonne kommt.", "<b>Solar gain per room.</b>"],
    ["<b>🌦️ Wetter-Vorsteuerung:</b> Die Heizkurve folgt der Prognose der nächsten Stunden statt der aktuellen Außentemperatur.", "<b>Weather feed-forward.</b>"],
    ["<b>🔁 Zeitpläne aus der Nutzung:</b> Aus den Bewegungsmeldern werden Komfortzeiten vorgeschlagen – mit Ersparnis und „Übernehmen“.", "<b>Schedule suggestions.</b>"],
    ["<b>🚿 Warmwasser nach Gewohnheit:</b> Zapfzeiten werden gelernt; Warmwasser wird kurz vorher geladen, die Zirkulationspumpe läuft nur dann.", "<b>Hot water by habit.</b>"],
    ["<b>🧺 Geräte zur besten Zeit:</b> Waschmaschine, Spülmaschine & Co. – günstigste Startzeit aus PV-Prognose und Strompreis, mit Steckdose auch automatisch.", "<b>Appliances at the best time.</b>"],
    ["<b>📅 Energiekosten-Prognose:</b> Strom und Heizung je Monat, Hochrechnung aufs Abrechnungsjahr gegen die Abschläge, Vorjahr wetterbereinigt; Push, wenn eine Nachzahlung droht.", "<b>Energy cost forecast.</b>"],
  ]],
  ["5.2.0", [
    ["<b>🧩 Auch ohne Miner:</b> Neue Einstellung „Ich habe einen Bitcoin-Miner“ (auch im Einrichtungs-Assistenten). Ohne Miner blendet die Hauszentrale Mining, Labor, Fahrplan und Miner-Karten aus und kümmert sich um Heizung, Räume und Haus.", "<b>Works without a miner.</b>"],
    ["<b>🔧 Neue Seite „Heizung optimieren“:</b> Vorlauf so niedrig wie möglich (aus Ventilöffnung und erreichter Raumtemperatur, auf Wunsch automatisch), hydraulischer Abgleich mit Hinweisen je Raum, Takt-Analyse mit Ursachen, JAZ gegen Datenblatt mit Abtau-Anteil und Trend.", "<b>Heating optimiser.</b>"],
    ["<b>🏠 Haus als Wärmespeicher:</b> Räume tagsüber etwas wärmer bei Sonne, billigem Strom oder zur wärmsten Stunde – auch ohne Puffer.", "<b>Building as heat storage.</b>"],
    ["<b>👥 Heizen nach Anwesenheit</b> je Raum, <b>🪟 Fenster-offen-Erkennung ohne Kontakt</b> (Temperatursturz) und der <b>🌙 4-Wochen-Test</b>, ob sich die Nachtabsenkung bei dir lohnt.", "<b>Presence heating, window detection, setback test.</b>"],
    ["<b>🧾 Gebäude-Steckbrief:</b> Wärmeverlust (W/K), Heizlast, Heizgrenze, Jahresbedarf, passt die Wärmepumpe, Wärmepreise im Vergleich und was Sanieren bringt. <b>📊 Komfort & Kosten je Raum</b> mit Monatsbericht.", "<b>Building profile & room report.</b>"],
  ]],
  ["5.1.0", [
    ["<b>🏗️ Alles in der Hauszentrale einstellbar:</b> Räume (Name, Symbol, Geräte, Reihenfolge) und Personen (Handys, Kind/Erwachsen) werden jetzt hier gepflegt – einmal aus Home Assistant übernehmen, danach unabhängig. Geräte laufen über eine eigene Adapter-Schicht, damit die Hauszentrale später auch ohne Home Assistant betrieben werden kann.", "<b>Own rooms & people.</b>"],
    ["<b>🔔 Türklingel mit Bild:</b> Push mit Kamerabild, Klingel-Fenster im Panel mit Live-Bild, Klingel-Liste mit Fotos, Ruhezeit mit leiser Mitteilung, optional Licht an im Dunkeln.", "<b>Doorbell with picture.</b>"],
    ["<b>🏃 Bewegungslicht je Raum:</b> Licht bei Bewegung, nachts gedimmt, aus nach X Minuten ohne Bewegung; nur im Dunkeln (Sonnenstand oder Helligkeitssensor). Von Hand eingeschaltetes Licht bleibt unberührt.", "<b>Motion lighting.</b>"],
    ["<b>🧯 Notfall-Abläufe:</b> Wasser → Hauptventil zu (optional Miner und Pumpen aus); Rauch/Gas/CO → alle Lichter an, Rollläden hoch, Miner aus; Frostwarnung. Melder-Übersicht mit Erreichbarkeit und Batterie, täglicher Hinweis bei Problemen.", "<b>Emergency routines.</b>"],
    ["<b>👨‍👩‍👧 Familie:</b> Push, wenn ein Kind heimkommt oder losgeht, „Spätestens zu Hause um“ je Wochentag, Wochenübersicht mit Stunden zu Hause und Kommen/Gehen.", "<b>Family.</b>"],
  ]],
  ["5.0.0", [
    ["<b>🏠 Aus der Hauszentrale wird die Hauszentrale.</b> Mining, PV und Heizung laufen wie bisher – dazu kommen das ganze Haus und die Sicherheit. Alle Einstellungen und alles Gelernte bleiben.", "<b>Home control centre.</b>"],
    ["<b>🛋️ Zuhause:</b> Alle Räume aus den Home-Assistant-Bereichen – ohne doppelte Pflege. Lampen (mit Helligkeit), Steckdosen, Rollläden, Schlösser, Fernseher und Thermostate antippen zum Schalten, lange drücken für Details. Temperatur, Luftfeuchte, offene Fenster und Bewegung je Raum. „Alles aus“ je Raum und fürs ganze Haus.", "<b>Rooms</b> from HA areas."],
    ["<b>✨ Szenen:</b> Den jetzigen Zustand eines Raums oder des ganzen Hauses als Szene speichern und mit einem Tipp wieder abrufen.", "<b>Scenes.</b>"],
    ["<b>👥 Anwesenheit:</b> erkennt aus Handys (HA-App/Router), Haustür und Stromverbrauch, ob jemand da ist – zu Hause, alle weg, Urlaub, Nachtruhe. Beim Gehen: Licht und gewählte Geräte aus, Heizung spart, Miner ohne Leise-Modus. Beim Kommen: Heizung normal, im Dunkeln Licht zur Begrüßung. Dazu Anwesenheits-Simulation im Urlaub.", "<b>Presence detection.</b>"],
    ["<b>📹 Überwachung:</b> Alle vorhandenen Kameras auf einer Seite (antippen = Live-Bild). Aus / Nur außen / Voll scharf / Automatisch (voll, wenn alle weg sind, nachts nur außen). Alarm mit Schnappschuss, Push mit Kamerabild und Knöpfen „Unscharf“ und „Licht an“, optional Licht an und Sirene, Ereignis-Liste mit Bildern.", "<b>Surveillance centre.</b>"],
  ]],
  ["4.2.0", [
    ["<b>💱 NiceHash-Vergleich repariert:</b> richtige Umrechnung des Marktpreises, eigener Hashprice wird notfalls selbst berechnet, und die Karte sagt genau, was fehlt. Neu: Werte zum Eintragen – eigene Hashrate, Effizienz, Gebühr oder ein eigener Verkaufspreis – und € pro Tag für deine Hashrate.", "<b>NiceHash comparison fixed</b> + inputs."],
    ["<b>🎯 Ziele mit Autopilot</b> (Seite Mining): Sats-Ziel bis zu einem Datum und Netzstrom-Budget je Monat – mit Fortschritt, Prognose und was pro Tag fehlt. Autopilot holt bei Rückstand in günstigen Stunden auf und stoppt Netzstrom, wenn das Budget aufgebraucht ist.", "<b>Goals with autopilot.</b>"],
    ["<b>🌊 Energiefluss-Rückblick:</b> Auf der Übersicht neben „Live“ jetzt Tag, Woche, Monat und Jahr als Flussbild – wohin der Strom ging und woher die Wärme kam, mit Eigenverbrauch und Autarkie.", "<b>Energy flow history</b> (Sankey)."],
    ["<b>🧪 Einstellungs-Vorschau:</b> Beim Verschieben eines Grenzwerts oder Ändern einer Regel-Einstellung zeigt die Hauszentrale sofort, was das in den letzten 7 Tagen bewirkt hätte – Laufzeit, kWh, Netzstrom, Wärme und €.", "<b>Settings preview.</b>"],
    ["<b>🛟 Notbetrieb:</b> Fällt ein Sensor aus (PV, Puffer oben/unten), läuft die Anlage mit einer sicheren Ersatzregel weiter statt abzuschalten – mit Hinweis oben, Push und automatischer Rückkehr. Ohne Wasser-Fühler bleibt der Miner aus.", "<b>Fail-safe mode.</b>"],
    ["Hausverbrauch wird ohne PV-Erzeugungssensor nur noch nachts gelernt (vorher konnten sonnige Stunden zu niedrig gelernt werden).", "House load learning fix."],
  ]],
  ["4.1.0", [
    ["<b>❓ Warum?</b> Oben rechts: jede aktuelle Entscheidung in Klartext – warum der Miner läuft oder steht, was die Wärmepumpe macht, kleine Miner, Pumpen, Verbraucher. Direkt aus den echten Werten, ohne Cloud.", "<b>Why?</b> button explains every decision."],
    ["<b>🧠 Strategie lernt mit:</b> Jeden Morgen wird der Vortag ausgewertet – wie viel Überschuss es wirklich gab und ob „Miner etwas bevorzugen“, „neutral“ oder „Wärmepumpe etwas bevorzugen“ am meisten gebracht hat. Danach wird meist die beste Variante genommen.", "<b>Self-learning strategy.</b>"],
    ["<b>🏠 Hausverbrauch gelernt:</b> je Wochentag und Stunde (Heatmap auf der Strategie-Seite) – statt einer festen Grundlast in der Überschuss-Planung und im 48-Stunden-Plan.", "<b>Learned house load</b> per weekday/hour."],
    ["<b>💶 Strompreis-Schätzung:</b> Für Stunden ohne Börsenpreis (meist ab morgen Mittag) schätzt der 48-Stunden-Plan den Preis aus dem gelernten Wochenmuster – im Diagramm blass markiert.", "<b>Price forecast</b> for hours without exchange prices."],
    ["<b>📉 Lernender Normalzustand:</b> Hashrate je kW, Wasser-Spreizung, COP und kleine Miner werden je Lage gelernt. Bleibt ein Wert 2 Stunden deutlich schlechter als sonst, kommt eine Nachricht – bevor etwas kaputtgeht.", "<b>Anomaly warnings.</b>"],
    ["<b>💱 Hashrate verkaufen statt minen?</b> Stündlicher Vergleich mit dem NiceHash-Marktpreis (ohne Konto), in ct je kWh. Lohnt Verkaufen deutlich mehr, kommt eine Nachricht.", "<b>NiceHash comparison.</b>"],
    ["<b>🍂 Saison-Assistent:</b> Zu Beginn und Ende der Heizsaison passende Umstellungen (Anwendung, Frostschutz, Kamin, Kälte-Vorsorge …) – jede mit „Übernehmen“.", "<b>Season assistant.</b>"],
  ]],
  ["4.0.0", [
    ["<b>⚡ Energiefluss live:</b> PV, Netz, Akku, Haus, Miner, Wärmepumpe, E-Auto, kleine Miner und Puffer animiert – auf der Übersicht und als Dashboard-Karte <code>custom:energiezentrale-fluss-card</code>.", "<b>Live energy flow</b> + dashboard card."],
    ["<b>🗓️ 48-Stunden-Plan für alles:</b> Stunde für Stunde Akku, E-Auto, Wärmepumpe (Sonne/Netz), Miner, Einspeisung und Puffer – die Wärmepumpe lädt nach diesem Plan in den günstigsten Stunden.", "<b>48-hour plan</b> for all consumers."],
    ["<b>⛏️ Mehr Miner-Typen:</b> WhatsMiner (mit API-Passwort), Avalon Nano/Mini/Q (Arbeitsmodus statt Leistungsziel), LuxOS, VNish, IceRiver – Hersteller/Firmware und Hinweise in der Miner-Liste.", "<b>More miner types.</b>"],
    ["<b>Puffer je Quelle:</b> Wärmepumpe lädt wahlweise Puffer 1, 2 oder 3 (mit eigenem Inhalt).", "<b>Heat pump buffer selection.</b>"],
    ["<b>Aufgeräumt:</b> automatische Tests für alle Regeln (41 Testläufe) laufen bei jedem Update mit.", "<b>Automated tests.</b>"],
    ["<b>🔄 Statistiken zurücksetzen</b> (⚙ › Check &amp; Hilfe): Auswertung, Zähler, Rekorde, Rückblick auf null – mit Bestätigung, optional auch alles Gelernte.", "<b>Reset statistics</b> with confirmation."],
    ["<b>👁️ Nur beobachten:</b> alles rechnen, nichts schalten – mit Liste, was getan worden wäre. Sicherheitsabschaltungen gelten trotzdem.", "<b>Observe-only mode.</b>"],
    ["<b>🩺 Selbsttest:</b> Sensoren, Einheiten, Vorzeichen, vertauschte Fühler und Einstellungen – kurz nach dem Start, alle 6 h und im Anlagen-Check; Push bei Fehlern.", "<b>Self-test.</b>"],
    ["<b>🙂 Wichtige / 🔧 Alle Einstellungen:</b> standardmäßig nur das Nötige, Feineinstellungen per Klick.", "<b>Simple/expert settings.</b>"],
    ["<b>🧭 Assistent erweitert:</b> Wärmepumpe, PV-Erzeugung, Akku, Räume – und „Erst nur beobachten“. <b>🎬 Demo</b> zeigt jetzt auch Strategie, Wärmepumpe und Selbsttest.", "<b>Wizard & demo extended.</b>"],
  ]],
  ["3.11.0", [
    ["<b>🌡️ Heizkurven-Berater:</b> lernt aus Räumen, Vorlauf und Außentemperatur, wie weit die Heizkurve runter darf – mit COP-Gewinn und € pro Jahr. Puffer auf Wunsch nur so warm laden wie nötig.", "<b>Heating curve advisor.</b>"],
    ["<b>❄️ Kälte-Vorsorge:</b> vor Frost, Temperatursturz oder Unwetter den Puffer laden.", "<b>Cold-snap preparation.</b>"],
    ["<b>🩺 Gesundheit der Wärmepumpe:</b> Abtau-Erkennung (Anzahl, Energie), Spreizung, Vorlauf und COP-Abfall – Push, bevor etwas kaputt geht.", "<b>Heat pump health & defrost detection.</b>"],
    ["<b>📊 Rückblick:</b> jeden Tag Plan gegen Wirklichkeit – und was „nur Wärmepumpe“ oder „nur Miner“ gebracht hätten.", "<b>Review: plan vs. actual.</b>"],
    ["<b>📄 Monats- und Jahresbericht als PDF</b> und Push am Monatsende.", "<b>Monthly/yearly PDF report.</b>"],
    ["<b>🔮 Was wäre, wenn:</b> mehr PV, weiterer Miner, größerer Puffer, andere Wärmepumpe – mit deinen echten Tagen aus der HA-Statistik.", "<b>What-if simulator.</b>"],
    ["Wärmepumpen-Wärme zählt jetzt beim gelernten Wärmebedarf des Hauses mit.", "Heat pump heat counted in house heat demand."],
  ]],
  ["3.10.0", [
    ["<b>💶 Günstige Stunden:</b> Die Wärme, die nicht aus der Sonne kommt, lädt die Wärmepumpe in den billigsten Stunden in den Puffer vor (dynamischer Tarif).", "<b>Cheapest hours</b> for grid heating."],
    ["<b>🔋 Puffer überladen:</b> Bei Sonne lädt die Wärmepumpe den Puffer höher (SG-Ready 4 oder Solltemperatur) – nur wenn der COP das hergibt.", "<b>Buffer overcharging</b> with PV."],
    ["<b>🚿 Warmwasser zur besten Zeit</b> und Legionellenschaltung zur sonnigsten Stunde.", "<b>Hot water at the best hour.</b>"],
    ["<b>🔁 Takt-Wächter:</b> Starts, Laufzeiten, Kurzläufe – Push, wenn die Wärmepumpe taktet.", "<b>Short-cycling watchdog.</b>"],
    ["<b>♨️ Wärmepumpe im Energiemanager:</b> eigener Platz in der Reihenfolge, die Strategie tauscht Wärmepumpe und Miner je Tag. E-Auto vor der Wärme wird im Plan berücksichtigt; Ziel-Laden nutzt die günstigsten Stunden.", "<b>Heat pump in the energy manager</b>, EV aware."],
    ["COP-Modell genauer: höherer Vorlauf nach dem Carnot-Verhältnis.", "Better COP model."],
  ]],
  ["3.9.0", [
    ["<b>🧭 Neue Seite „Strategie“:</b> Miner oder Wärmepumpe? Für heute, morgen und übermorgen wird der PV-Überschuss so verteilt, dass möglichst viel Wärme aus der Sonne kommt, nichts verschenkt wird und das meiste Geld bleibt – mit Außentemperatur, Wärmebedarf, COP und Preisen.", "<b>New Strategy page:</b> miner or heat pump, today + 2 days."],
    ["<b>♨️ Wärmepumpe als aktive Heizung:</b> bekommt den Überschuss zuerst (SG-Ready oder Freigabe-Schalter), der Miner wartet. Startet sie nicht, übernimmt der Miner.", "<b>Heat pump as active heat source.</b>"],
    ["<b>📈 COP messen und lernen</b> (Wärme ÷ Strom, aus Wärmesensor, Wärmemengenzähler oder Durchfluss × Spreizung), gemessene JAZ, Datenblatt-Kurve.", "<b>COP measured and learned.</b>"],
    ["<b>🎚️ Schwelle:</b> Miner ab X kWh PV-Prognose – mit Empfehlung und Kurve.", "<b>Threshold with recommendation.</b>"],
  ]],
  ["3.8.1", [
    ["<b>♨️ Wärmepumpe am Puffer:</b> als eigene Einheit in der Anlage – mit Leistung, geschätzter Wärme (JAZ), Vor- und Rücklauf und SG-Ready-Stufe. Einschalten unter Ausstattung „Wärmepumpe lädt den Puffer“.", "<b>Heat pump at the buffer</b> shown as its own unit."],
  ]],
  ["3.8.0", [
    ["<b>⚙️ Profil folgt dem Überschuss:</b> kleine Miner laufen bei viel Sonne im Turbo, bei wenig im Eco statt auszugehen.", "<b>Profile follows surplus.</b>"],
    ["<b>🌙 Nacht-Profil:</b> nachts automatisch leise (Eco) – Zeiten frei wählbar.", "<b>Night profile.</b>"],
    ["<b>🎯 Alle tunen:</b> alle Bitaxe nacheinander, z. B. über Nacht.", "<b>Tune all, one after another.</b>"],
    ["<b>⛏️ Pool-Wächter & 🛟 Ersatz-Pool:</b> keine Shares mehr → Push und Neustart; Ersatz-Pool für alle mit einem Klick.", "<b>Pool watchdog & fallback pool.</b>"],
    ["<b>🔔 Push mit Knöpfen:</b> z. B. „Turbo zu heiß → Eco“, „Tune fertig → Vorheriges Profil“, „Keine Shares → Neu starten“.", "<b>Actionable notifications.</b>"],
    ["<b>📊 Profil-Vergleich</b> in der Statistik, <b>⬆️ Hinweis auf neue AxeOS-Versionen</b>.", "<b>Profile comparison, firmware hint.</b>"],
    ["<b>🩺 Diagnose-Datei</b> jetzt anonymisiert (IP, Adressen, Standort), dazu ein <b>Fehlerprotokoll</b> unter ⚙ Einstellungen › Check & Hilfe.", "<b>Anonymous diagnostics, error log.</b>"],
  ]],
  ["3.7.0", [
    ["<b>Kleine Miner – Profile:</b> 🌱 Eco, ⚖️ Standard, 🚀 Turbo und 🎯 Getunt je Miner oder für alle (AxeOS mit IP). Turbo fällt bei Hitze automatisch auf Standard zurück.", "<b>Small miners – profiles:</b> Eco, Standard, Turbo, Tuned."],
    ["<b>🎯 Auto-Tune:</b> sucht Takt und Kernspannung für beste Effizienz oder höchste Hashrate (wählbar) – mit Temperatur-, Spannungs- und Stabilitätsgrenzen; Ergebnis wird Profil „Getunt“.", "<b>🎯 Auto-tune:</b> best efficiency or highest hashrate."],
  ]],
  ["3.6.1", [
    ["Neuinstallation: Es werden nur noch Sensoren vorbelegt, die es in der eigenen Anlage wirklich gibt.", "Fresh install: only existing sensors are pre-assigned."],
  ]],
  ["3.6.0", [
    ["<b>✅ Funktionen wählen:</b> ⚙ Einstellungen › Funktionen – was nicht angehakt ist, verschwindet aus der Leiste oben und aus den Einstellungen.", "<b>✅ Choose features:</b> unticked pages disappear from the menu and settings."],
    ["<b>💸 Negative Strompreise:</b> Miner, Heizstab, Speicher, Wallbox und kleine Miner fahren hoch, dazu ein Push.", "<b>💸 Negative prices:</b> everything ramps up."],
    ["<b>🌀 Abwärme-Klappe</b> für luftgekühlte Miner und <b>🌡️ Aufstellraum-Wächter</b> (drosselt bei Hitze, warnt bei Frost).", "<b>🌀 Exhaust flap</b> and <b>🌡️ miner-room guard</b>."],
    ["<b>☀️/❄️ Sommer & Winter automatisch</b> nach Heizgrenze – mit Push.", "<b>☀️/❄️ Automatic summer/winter mode.</b>"],
    ["<b>🏅 Abzeichen & Wochenziel</b> auf der Mining-Seite.", "<b>🏅 Badges & weekly goal</b> on the mining page."],
  ]],
  ["3.5.0", [
    ["<b>Einfache Oberfläche für Mining:</b> Bei Überschuss-Mining werden Anlage, Handbetrieb und Heizungs-Einstellungen ausgeblendet (⚙ Oberfläche: Automatisch / Einfach / Komplett).", "<b>Simple mining UI:</b> heating pages hidden for surplus mining."],
    ["<b>🐞 Fehlerbericht für Tester</b> (Check & Hilfe): mit einem Klick kopieren – IPs, Adressen, Passwörter und Standort unkenntlich.", "<b>🐞 Tester bug report:</b> anonymised, one click."],
    ["<b>🌡️ Fühler-Check</b> läuft ständig: vertauschte Fühler, eingefrorene oder nicht erreichbare Sensoren, falsche Einheiten.", "<b>🌡️ Sensor check</b> runs continuously."],
    ["<b>🚀 Update-Hinweis</b> in der Übersicht, sobald eine neue Version erscheint.", "<b>🚀 Update notice</b> on the overview."],
    ["<b>🔌 Stromfresser-Finder</b>, <b>📋 Tagesbericht</b> am Abend (an/aus), <b>🏝️ Urlaubsmodus</b> mit Anwesenheits-Simulation.", "<b>🔌 Standby finder</b>, <b>📋 daily report</b>, <b>🏝️ holiday mode</b>."],
    ["<b>Einspeisegrenze:</b> 60/70 %-Regel, feste Grenze oder Nulleinspeisung – der Miner tastet sich an den sonst abgeregelten Strom heran. <b>Steuer-Liste</b> jetzt mit Sonnenanteil, Stromkosten und Ergebnis.", "<b>Feed-in limit</b> incl. zero export; <b>tax list</b> with power costs."],
  ]],
  ["3.4.0", [
    ["<b>🪟 Fensterkontakt:</b> Fenster auf → Thermostate des Raums auf 10 °C (einstellbar), Fenster zu → sofort zurück zum Zeitplan. Reagiert sofort (nach 30 s Verzögerung), hat Vorrang vor Boost, mehrere Kontakte je Raum möglich.", "<b>🪟 Window contact:</b> window open → 10 °C, closed → back to schedule, reacts immediately."],
    ["<b>Dashboard-Kachel Räume:</b> <code>custom:energiezentrale-raeume-card</code> – alle Räume mit Ist/Soll, Fenster, Feuchte, Zeitplan/Manuell/Aus, Boost und Abwesend.", "<b>Rooms dashboard card:</b> all rooms as tiles."],
  ]],
  ["3.3.0", [
    ["<b>🏡 Neue Seite Haushalt:</b> Geräte-Planer (Waschmaschine & Co. zum günstigsten Zeitpunkt starten), Zählerstände mit Abschlags-Check, Öltank & Holzvorrat mit Reichweite, Warmwasser-Hygiene mit Nachweis und Wartungskalender.", "<b>🏡 New household page:</b> appliance planner, meter readings with instalment check, oil & wood stock, hot-water hygiene, maintenance calendar."],
    ["<b>📅 Prognose für 7 Tage</b> in der Übersicht – nur Solar oder Solar & Wärme (abschaltbar).", "<b>📅 7-day forecast</b> on the overview – solar only or solar & heat."],
    ["<b>🪟 Raumklima:</b> Luftfeuchte- und CO₂-Sensor je Raum, Schimmelgefahr an der kalten Wand und Push „lüften“, wenn es draußen trockener ist.", "<b>🪟 Indoor climate:</b> humidity & CO₂ per room, mould risk and “ventilate” push."],
    ["<b>Heizkreis:</b> neue Sensoren Heizung Vorlauf/Rücklauf, Puffer → Heizung und Durchfluss. Mit Durchfluss wird die Wärme an die Heizkörper gemessen und für den Wärmebedarf genutzt.", "<b>Heating circuit:</b> new flow/return sensors; with a flow rate, heat to the radiators is measured."],
  ]],
  ["3.2.0", [
    ["<b>🌡️ Räume:</b> Abwesenheits-Schalter (auch als <code>switch.energiezentrale_abwesend</code> für Automationen) mit Dauer, „Alle Räume auf … °C“ und Puffer-voll-Betrieb: ab einem einstellbaren Füllstand heizen alle Räume auf deine Temperatur.", "<b>🌡️ Rooms:</b> away switch (also as an entity), “all rooms to … °C” and buffer-full mode."],
    ["<b>🌙 Tagesplan aus der Prognose:</b> Lohnt Netzstrom morgen nicht, lässt der Miner abends Platz im Puffer für den Sonnenstrom.", "<b>🌙 Day plan:</b> leaves room in the buffer for tomorrow's solar power."],
    ["<b>🪵 Kamin-Assistent:</b> erkennt Anheizen, Abbrand und Nachlegen – Push „jetzt nachlegen“ oder „Puffer voll, nicht mehr nachlegen“.", "<b>🪵 Stove assistant:</b> detects burn-down and refuelling."],
    ["<b>🩺 Miner-Wächter:</b> meldet zu niedrige Hashrate, kleine Miner ohne Shares und Pool-Wechsel.", "<b>🩺 Miner watchdog:</b> low hashrate, no shares, pool changes."],
    ["<b>🔭 Ausblick:</b> nächste Difficulty-Anpassung und Halving mit neuer Rentabilitätsgrenze.", "<b>🔭 Outlook:</b> next difficulty adjustment and halving."],
    ["<b>📱 Kompakt-Karte</b> fürs Handy: Ampel, Werte und große Knöpfe (Boost, Abwesend, Miner, Automatik).", "<b>📱 Compact card</b> for phones."],
  ]],
  ["3.1.0", [
    ["<b>„Lohnt sich das?“ mit Sonne:</b> rechnet den Sonnenanteil am Miner-Strom mit ein (Sonnenstrom kostet nur die entgangene Einspeisevergütung) und zeigt eine Prognose für heute und morgen – Wärmebedarf, PV-Prognose, Mischpreis, Ersparnis ggü. Öl und ob Heizen mit Netzstrom lohnt.", "<b>“Worth it?” with solar:</b> includes the solar share of miner power and shows a forecast for today and tomorrow – heat demand, PV forecast, mixed price, savings vs. oil."],
    ["<b>Stromtarif:</b> Ist der Tarif nicht ausdrücklich gewählt, gilt jetzt der Festpreis (früher reichte ein zugeordneter Preis-Sensor für „dynamisch“). Neu: Aufschlag für Sensoren, die nur den reinen Börsenpreis liefern.", "<b>Tariff:</b> if not chosen explicitly, the fixed price now applies. New: surcharge for sensors that deliver the raw exchange price."],
  ]],
  ["3.0.1", [
    ["„Lohnt sich das?“ zeigt, mit welchem Strompreis gerechnet wird, und warnt bei unplausiblen Werten. Ein Festpreis in Cent (z. B. 30) wird automatisch als 0,30 €/kWh verstanden.", "“Is it worth it?” shows which power price is used and warns about implausible values. A fixed price entered in cents (e.g. 30) is read as 0.30 €/kWh."],
    ["Fehler „expected str at 'id'“ beim Speichern der Räume und bei Kleinminer-Aktionen behoben.", "Fixed error “expected str at 'id'” when saving rooms and in small-miner actions."],
  ]],
  ["3.0.0", [
    ["<b>Neuer Name: Hauszentrale</b> – Heizen, Strom und Haus an einem Ort. Einstellungen und Sensoren bleiben, wie sie sind.", "<b>New name: Hauszentrale</b> – heating, power and home in one place. Settings and sensors stay as they are."],
    ["<b>🌡️ Räume:</b> Heizkörperthermostate mit Zeitplänen, Boost mit Dauer, Fensterkontakt, Raumsensor-Korrektur, Puffer-Sparbetrieb (alle Räume absenken, bis der Puffer wieder warm ist), lernt die Aufheizzeit je Raum und die Heizkurve – auf Wunsch stellt sie den Puffer-Sollwert ein.", "<b>🌡️ Rooms:</b> radiator thermostats with schedules, timed boost, window contact, room sensor correction, buffer saving mode, learns warm-up time per room and the heating curve – optionally sets the buffer target."],
    ["<b>⛅ Wetter & Müll:</b> Wetterbericht mit Ortssuche, 48-h-Verlauf, 10 Tage und DWD-Warnungen; Müllkalender aus Waste Collection Schedule oder iCal-Link mit Erinnerung am Vorabend – dazu zwei Dashboard-Karten.", "<b>⛅ Weather & waste:</b> forecast with place search, 48 h, 10 days and DWD warnings; waste calendar from Waste Collection Schedule or iCal link with reminder the evening before – plus two dashboard cards."],
    ["<b>Anlagen-Baukasten</b> (1–3 Puffer, bis 3 Heizkreise, Solarthermie), <b>Wärmepumpe per SG-Ready</b>, <b>Frostschutz</b>, <b>Sats-Spardose</b>, <b>Kaufberater</b>, <b>ESPHome-Display-Generator</b>, <b>Erklärmodus</b> (ⓘ) und die Sprachen <b>Français, Nederlands, Español</b>.", "<b>System builder</b> (1–3 buffers, up to 3 heating circuits, solar thermal), <b>heat pump via SG-Ready</b>, <b>frost protection</b>, <b>sats piggy bank</b>, <b>buying guide</b>, <b>ESPHome display generator</b>, <b>explain mode</b> (ⓘ) and the languages <b>Français, Nederlands, Español</b>."],
  ]],
  ["2.11.0", [
    ["<b>Stromtarif wählbar:</b> Festpreis oder Dynamisch (Strombörse). Bei Festpreis sind Strombörse, Preisgrenzen und Speicher-Netzladen ausgeblendet.", "<b>Tariff selectable:</b> fixed price or dynamic (spot market). With a fixed price, spot market, price limits and grid charging are hidden."],
    ["<b>Handbetrieb:</b> Das Dreiwegeventil zeigt, welcher Weg offen ist (Puffer oder Kessel), und die Rohre zeigen die Fließrichtung. Je Pumpe Laufzeit, Starts und Wartungszähler; Push bei Takten oder fälliger Wartung. Warnung, wenn die Temperaturen nicht zur Ventilstellung passen.", "<b>Manual mode:</b> the 3-way valve shows which path is open (buffer or boiler) and pipes show the flow direction. Per pump runtime, starts and maintenance counter; push on short-cycling or due service. Warning when temperatures don't match the valve position."],
    ["<b>Kleine Miner:</b> im Netz suchen, Solo-Pool und Adresse an alle senden, Statistik je Miner (Rangliste, kWh, Kosten, Shares), Takt drosseln statt ausschalten, und Ein/Aus ohne Steckdose über die AxeOS-Pause.", "<b>Small miners:</b> network search, send solo pool and address to all, statistics per miner (ranking, kWh, cost, shares), throttle the clock instead of switching off, and on/off without a plug via AxeOS pause."],
  ]],
  ["2.10.0", [
    ["<b>Handbetrieb-Seite:</b> die ganze Anlage als Bild, über jeder Pumpe und jedem Ventil Auto/Hand – in Hand schaltest du Ein/Aus bzw. stellst das Dreiwegeventil auf Puffer oder Kessel. Den Miner startest und stoppst du dort ebenfalls. Notaus und Warmwasser-Grenze greifen weiterhin.", "<b>Manual page:</b> the whole system as a diagram, with Auto/Manual above every pump and valve – in manual you switch on/off or set the 3-way valve to buffer or boiler. You can also start and stop the miner there. Emergency stop and hot-water limit stay active."],
    ["<b>Kleine Miner (Lotto/Solo):</b> bis zu 30 Bitaxe, NerdQAxe, NerdMiner & Co. – je Miner Sonne (nur Überschuss), Immer, Aus oder Frei. Mit IP-Adresse kommen Leistung, Hashrate, Temperatur und beste Difficulty direkt vom Miner (AxeOS), dazu die Block-Chance. Temperaturschutz und eigener Platz im Energiemanager.", "<b>Small miners (lottery/solo):</b> up to 30 Bitaxe, NerdQAxe, NerdMiner & co. – per miner Solar (surplus only), Always, Off or Free. With an IP address, power, hashrate, temperature and best difficulty come straight from the miner (AxeOS), plus the block chance. Temperature protection and its own place in the energy manager."],
    ["Einstellungen › Miner aufgeteilt in große und kleine Miner.", "Settings › miners split into large and small miners."],
  ]],
  ["2.9.0", [
    ["<b>Bis zu 5 Solaranlagen</b> wählbar, jede mit einer oder zwei Dachrichtungen (z. B. Ost/West) – Leistung, Ausrichtung und Neigung je Richtung, dazu eine Leistungsgrenze je Wechselrichter. Die Felder erscheinen sofort beim Umstellen.", "<b>Up to 5 PV systems</b>, each with one or two roof orientations (e.g. east/west) – capacity, azimuth and tilt per orientation, plus a power limit per inverter. The fields appear immediately when switching."],
    ["Ausrichtung Ost/Südost/Nordost ließ sich nicht speichern („darf nicht negativ sein“) – behoben. Bisherige Dachflächen werden automatisch übernommen; PV-Erzeugung jetzt für Solaranlage 1–5.", "East/south-east/north-east orientation could not be saved (“must not be negative”) – fixed. Existing roof areas are migrated automatically; PV production now for system 1–5."],
  ]],
  ["2.8.1", [
    ["<b>Einstellungen in Fenstern:</b> oben Reiter für Anlage, Sensoren, Einstellungen und Check/Sicherung; die Einstellungen selbst sortiert nach Solar, Strom, Heizung, Miner und Push – jede Gruppe in einem eigenen Kasten.", "<b>Settings in windows:</b> tabs for system, sensors, settings and check/backup; the settings themselves sorted by solar, power, heating, miner and push – each group in its own box."],
  ]],
  ["2.8.0", [
    ["<b>Bis zu 4 Dachflächen</b> in der eigenen PV-Prognose, jede mit Leistung, Neigung und Ausrichtung – und zugeordnet zu bis zu 4 Anlagen/Wechselrichtern mit eigener Leistungsgrenze.", "<b>Up to 4 roof areas</b> in the own PV forecast, each with capacity, tilt and orientation – assigned to up to 4 systems/inverters with their own power limit."],
    ["PV-Erzeugung 3 und 4 zuordenbar; Solar-Seite, Lernen und Überwachung zählen alle Wechselrichter zusammen.", "PV production 3 and 4 can be assigned; solar page, learning and monitoring add up all inverters."],
  ]],
  ["2.7.0", [
    ["<b>Eigene PV-Prognose</b> – keine andere Integration mehr nötig: Einstrahlung von Open-Meteo (oder nur deine Wetter-Entität) für bis zu zwei Dachflächen, lernt mit der echten Erzeugung nach (Verschattung, Ausrichtung).", "<b>Own PV forecast</b> – no other integration needed: irradiance from Open-Meteo (or just your weather entity) for up to two roof areas, recalibrated with real production (shading, orientation)."],
    ["Neue Sensoren „PV-Prognose heute / heute noch / morgen / jetzt“; die Prognose steht auch im Energie-Dashboard zur Auswahl.", "New sensors “PV forecast today / remaining / tomorrow / now”; the forecast can also be selected in the energy dashboard."],
  ]],
  ["2.6.0", [
    ["<b>Energiemanager</b> auf der Solar-Seite: Rangfolge für den Sonnenstrom (z. B. Speicher → E-Auto → Miner → Heizstab) per Ziehen festlegen. Steuert Wallboxen, regelbare Verbraucher und Schalter.", "<b>Energy manager</b> on the solar page: set the order for solar power by drag and drop (e.g. battery → EV → miner → immersion heater). Controls wallboxes, adjustable loads and switches."],
    ["<b>Wallbox / E-Auto:</b> Aus, Nur Sonne, Sonne + Minimum, Sofort und Ziel (z. B. 80 % bis 7 Uhr).", "<b>Wallbox / EV:</b> off, solar only, solar + minimum, now and target (e.g. 80 % by 7 am)."],
    ["<b>PV-Überwachung:</b> Push, wenn die Anlage mehrere Tage deutlich unter der Prognose liegt, ein Wechselrichter am Tag nichts liefert oder zwei Wechselrichter auseinanderlaufen.", "<b>PV monitoring:</b> push when the system is clearly below forecast for several days, an inverter delivers nothing during the day or two inverters diverge."],
    ["<b>Speicher aus dem Netz laden</b> in den billigsten Nachtstunden, wenn morgen wenig Sonne kommt (dynamischer Tarif).", "<b>Charge the battery from the grid</b> in the cheapest night hours when little sun is expected tomorrow (dynamic tariff)."],
    ["<b>Tarif-Rechner:</b> Lohnt ein dynamischer Stromtarif? Mit deinem echten Netzbezug und den Börsenpreisen der letzten 12 Monate.", "<b>Tariff calculator:</b> is a dynamic tariff worth it? Using your real grid import and the spot prices of the last 12 months."],
  ]],
  ["2.5.0", [
    ["<b>Neue Solar-Seite</b> (☀️, unter ⚙ Einstellungen › Anwendung einschaltbar): Energiefluss live, Eigenverbrauch und Autarkie, Tageskurve mit Prognose, beste Zeitfenster, Verlauf über 7 Tage, 30 Tage und 12 Monate, Ersparnis, CO₂ und Amortisation.", "<b>New solar page</b> (☀️, enable under ⚙ Settings › Application): live energy flow, self-consumption and self-sufficiency, daily curve with forecast, best time windows, history for 7 days, 30 days and 12 months, savings, CO₂ and payback."],
    ["<b>Bis zu 3 Hausspeicher</b> – Regelung und Anzeige rechnen mit dem gemeinsamen Ladestand (nach Kapazität gewichtet).", "<b>Up to 3 home batteries</b> – control and display use the combined state of charge (weighted by capacity)."],
    ["Zweiter PV-Wechselrichter, Hausverbrauch und Prognose-Sensoren zuordenbar; Energie-Werte kommen automatisch aus dem Energie-Dashboard von Home Assistant.", "Second PV inverter, house consumption and forecast sensors can be assigned; energy values come automatically from the Home Assistant energy dashboard."],
  ]],
  ["2.4.0", [
    ["<b>Anlagen-Check</b> unter ⚙ Einstellungen: findet fehlende Sensoren, falsche Einheiten, vertauschte Fühler, falsches Vorzeichen am Netzsensor und unpassende Grenzwerte.", "<b>System check</b> under ⚙ Settings: finds missing sensors, wrong units, swapped sensors, a wrong grid-sensor sign and unsuitable limits."],
    ["<b>Weitere Zusatzheizungen:</b> Wärmepumpe (mit JAZ), Pellets und Fernwärme – alle Vergleiche rechnen damit.", "<b>More backup heating types:</b> heat pump (with SPF), pellets and district heating – all comparisons use them."],
    ["<b>Heizung ohne Puffer:</b> Der Miner speist direkt in den Heizkreis und regelt über Vor- und Rücklauf; steht die Heizkreispumpe, stoppt er sofort.", "<b>Heating without buffer:</b> the miner feeds the heating circuit directly and is controlled via flow and return; if the heating pump stops, it stops immediately."],
    ["<b>§14a EnWG:</b> Steuersignal des Netzbetreibers befolgen (Leistung begrenzen) und den Netzentgelt-Rabatt in der Auswertung zeigen.", "<b>§14a EnWG:</b> follow the grid operator's control signal (limit power) and show the grid-fee discount in the analysis."],
    ["<b>Kamin-Tipp per Push:</b> Wird der Puffer heute Abend leer, kommt nachmittags ein Hinweis.", "<b>Stove tip by push:</b> if the buffer runs empty this evening, you get a hint in the afternoon."],
    ["<b>Leistung nach Temperatur:</b> Leistung vor der Abschaltgrenze stufenlos zurücknehmen – Start und Ende selbst einstellbar.", "<b>Power by temperature:</b> reduce power smoothly before the switch-off limit – start and end are adjustable."],
    ["<b>Automatische Sicherung</b> vor jedem Update und dieses Fenster mit den Neuerungen.", "<b>Automatic backup</b> before every update and this window with the news."],
  ]],
  ["2.3.0", [
    ["Ausstattung wählbar (Kamin, Öl/Gas, Warmwasser, Hausspeicher) – nur passende Sensoren und Einstellungen sichtbar.", "Selectable equipment (stove, oil/gas, hot water, home battery) – only matching sensors and settings are shown."],
    ["Puffer-Mindesttemperaturen oben und unten für Füllgrad und nutzbare Wärme.", "Buffer minimum temperatures top and bottom for fill level and usable heat."],
    ["Pool-Vergleich zeigt Braiins-Pool-Daten sofort.", "Pool comparison shows Braiins Pool data right away."],
  ]],
];

const SETTINGS_DEFAULT = {
  kessel: "oel",
  solar_seite: 0,
  prog_quelle: "eigen",
  pv_anlagen: 1,
  a1_richtungen: 1, a1_kwp1: 10, a1_neigung1: 30, a1_ausrichtung1: 0, a1_kwp2: 5, a1_neigung2: 30, a1_ausrichtung2: 90, a1_wr_max_kw: 0,
  a2_richtungen: 1, a2_kwp1: 5, a2_neigung1: 30, a2_ausrichtung1: 0, a2_kwp2: 5, a2_neigung2: 30, a2_ausrichtung2: 90, a2_wr_max_kw: 0,
  a3_richtungen: 1, a3_kwp1: 5, a3_neigung1: 30, a3_ausrichtung1: 0, a3_kwp2: 5, a3_neigung2: 30, a3_ausrichtung2: 90, a3_wr_max_kw: 0,
  a4_richtungen: 1, a4_kwp1: 5, a4_neigung1: 30, a4_ausrichtung1: 0, a4_kwp2: 5, a4_neigung2: 30, a4_ausrichtung2: 90, a4_wr_max_kw: 0,
  a5_richtungen: 1, a5_kwp1: 5, a5_neigung1: 30, a5_ausrichtung1: 0, a5_kwp2: 5, a5_neigung2: 30, a5_ausrichtung2: 90, a5_wr_max_kw: 0,
  km_rang: 0,
  km_reserve_w: 30,
  km_start_s: 120,
  km_stopp_s: 300,
  km_max_temp: 75,
  km_drosseln: 0,
  hand_zurueck_h: 0,
  puffer_anzahl: 2, hk_anzahl: 1, hk1_art: "heizkoerper", hk2_art: "fussboden", hk3_art: "heizkoerper", st_aktiv: 0,
  beobachten: 0, experte: 0, ki_lernen: 1, hashmarkt: 1, hashmarkt_push_pct: 15, saison_assistent: 1, notbetrieb: 1, hashmarkt_th: 0, hashmarkt_jth: 0, hashmarkt_gebuehr: 2, hashmarkt_btc_ph: 0, ziel_sats: 0, ziel_sats_bis: "", ziel_sats_ab: "", ziel_netz_eur: 0, ziel_autopilot: 0, ziel_max_ct: 15, wp_puffer: 0, wp_puffer_nr: 1, wp_puffer_liter: 0, strat_aktiv: 0, strat_modus: "auto", strat_schwelle_kwh: 12, wp_steuerung: "sg", wp_nenn_kw: 8, wp_cop_a2: 3.8, wp_cop_a7: 4.6, wp_vl_puffer: 45, wp_el_min_kw: 0.6, wp_el_max_kw: 2.5, wp_grenze_aussen: -20, wp_anlauf_min: 10, wp_netz_unter: 40, strat_netz_billig: 0, wp_ueberladen: 0, wp_ueberladen_max: 60, wp_ww_beste: 0, wp_ww_unter: 45, wp_legio_tag: 7, wp_takt_max: 3, wp_takt_kurz_min: 10, em_ziel_billig: 1, wp_vl_auto: 0, kv_aktiv: 0, kv_grenze: -5, kv_sturz: 8, kv_ziel: 60, wp_abtau_max: 3, wp_spreizung_max: 10, wp_sg_aktiv: 0, wp_vorrang: "auto", wp_sg_ab_w: 1500, wp_puffer_max: 55, wp_halte_min: 15, wp_sg_p14a: 0,
  st_platz_k: 5, st_platz_bis: 12, st_prognose_kwh: 15, frost_aktiv: 0, frost_temp: 3, frost_intervall_min: 60, frost_lauf_min: 3,
  raeume_aktiv: 0, r_korrektur: 1, r_vorheizen: 1, r_vorheiz_max_h: 2, r_frost_temp: 7, r_fenster_temp: 10, r_fenster_verz_s: 30, r_boost_temp: 24, r_boost_min: 60, r_spar_aktiv: 0, r_spar_unter: 35, r_spar_hyst: 3, r_spar_temp: 18, r_voll_aktiv: 0, r_voll_pct: 90, r_voll_hyst: 10, r_voll_temp: 22, r_voll_nur_tag: 1, r_abwesend_temp: 16, pv_platz_aktiv: 0, pv_platz_max_k: 10, pv_platz_ab: 16, hk_auto: 0,
  wetter_push: 1, wetter_aktion_ab: "moderate", wetter_sturm_hoch: "", wetter_hitze_zu: "", muell_push: 1, muell_push_uhr: 18, muell_ical: "", muell_kalender: "", spar_adressen: "", spar_ziel_sats: 0, spar_push: 1,
  pumpe_wartung_h: 0,
  pumpe_takt_max: 0,
  prog_modell: "openmeteo",
  pv_neigung: 30,
  pv_ausrichtung: 0,
  pv2_kwp: 0,
  pv2_neigung: 30,
  pv2_ausrichtung: 0,
  pv3_kwp: 0,
  pv3_neigung: 30,
  pv3_ausrichtung: 0,
  pv4_kwp: 0,
  pv4_neigung: 30,
  pv4_ausrichtung: 0,
  pv1_wr: 1,
  pv2_wr: 1,
  pv3_wr: 2,
  pv4_wr: 2,
  wr2_max_kw: 0,
  wr3_max_kw: 0,
  wr4_max_kw: 0,
  pv_verlust: 14,
  pv_wr_max_kw: 0,
  prog_lernen: 1,
  em_aktiv: 0,
  em: { liste: [], rang: ["speicher", "miner"] },
  speicher_max_w: 5000,
  pv_check: 1,
  pv_check_grenze: 65,
  netzladen_aktiv: 0,
  ep_aktiv: 0, ep_akku_art: "keine", ep_netzladen: 1, ep_ziel_soc: 90, ep_min_soc: 10, ep_lade_w: 3000, ep_entlade_w: 5000, ep_wirkungsgrad: 90, ep_verschleiss_ct: 2,
  ep_sel_normal: "", ep_sel_halten: "", ep_sel_laden: "", ep_reserve_normal: 10, ep_wp: 0, ep_wp_verschieben: 30, ep_wp_sperren: 0, ep_wp_spread_ct: 4, ep_wp_boost_kw: 1.5,
  ep_wp_kwh_0grad: 20, ep_wp_heizgrenze: 15, ep_wp_ww_kwh: 2, ep_raeume: 0, ep_raeume_liste: [], ep_raum_plus: 1, ep_raum_minus: 0.5, ep_raum_vorlauf_h: 3, ep_fenster: [], ep_lasten: [], ep_wirkungsgrad_auto: 1, notstrom_aktiv: 0, notstrom_soc: 50, autarkie_ziel: 0, briefing_push: 0, briefing_uhr: 7, tarif_vergleich: [], ww_sonne_aktiv: 0, ww_sonne_ziel: 55, ww_sonne_ab_w: 1500, ww_sonne_von: 10, ww_sonne_bis: 16, ww_sonne_leistung_w: 2000, ww_sonne_schalter: "", design: "modern", akzent: "teal", uebersicht_aus: [], uebersicht_reihe: [], hk_vergleich: [], wp_preis_art: "", notstrom_stufe: "severe", notstrom_vorlauf_h: 6, geraete: [], tarif_quelle: "sensor", tarif_anbieter: "", tarif_mwst_pct: 19, tibber_token: "", netz_m3: {},
  netzladen_ziel_soc: 80,
  netzladen_leistung_w: 3000,
  netzladen_max_ct: 25,
  netzladen_spread_ct: 6,
  netzladen_wirkungsgrad: 85,
  netzladen_pv_grenze: 12,
  netzladen_bis_uhr: 7,
  tarif_zone: "DE-LU",
  tarif_netto: 0,
  tarif_aufschlag_ct: 19,
  tarif_grund_dyn: 12,
  tarif_grund_fest: 12,
  pv_kwp: 10,
  pv_kosten: 0,
  pv_seit: 0,
  co2_g_kwh: 380,
  solar_tipp: 1,
  solar_tipp_w: 1500,
  speicher2_kwh: 10,
  speicher3_kwh: 10,
  speicher4_kwh: 10,
  speicher5_kwh: 10,
  speicher_anzahl: 0,
  ausfall_aktiv: 0,
  pv_spitze_aktiv: 0,
  pv_spitze_grenze_w: 0,
  pv_spitze_von: 8,
  pv_spitze_bis: 13,
  ausfall_v: 180,
  ausfall_wp_sperren: 1,
  ausfall_abwerfen: "",
  ausfall_min_soc: 5,
  wt_check: 1,
  wt_warn_k: 3,
  wt_cp: 4.18,
  wp_strompreis: 0.28,
  wp_jaz: 3.5,
  pelletpreis: 0.35,
  pellet_kwh_kg: 4.8,
  pellet_wirkungsgrad: 90,
  fw_preis: 0.14,
  hat_puffer: 1,
  p14a_aktiv: 0,
  p14a_limit_w: 4200,
  p14a_invert: 0,
  p14a_pauschale: 0,
  p14a_rabatt_ct: 0,
  kamin_tipp: 1,
  kamin_tipp_uhr: 15,
  kamin_tipp_bis: 22,
  drossel_aktiv: 0,
  drossel_quelle: "wasser",
  drossel_ab: 60,
  drossel_bis: 66,
  backup_auto: 1,
  backup_nacht: 1,
  neg_netz_laden: 1, neg_abregeln: "", brief_woche: 1, brief_monat: 1, dusche_liter: 40, dusche_min_t: 42, dusche_push_unter: 0, ww_liter: 0,
  sw_aktiv: 1, sw_strom_h: 2, sw_temp_min: 45, sw_stop: 1,
  hv_aktiv: 1, hv_steuern: 0, hv_mining: 0, hv_jth_nenn: 16, wohnflaeche: 0,
  ow_aktiv: 0, ow_aussen_kalt: -5, ow_fall_k: 1,
  ww_vorhanden: 1,
  hat_speicher: 0,
  gaspreis: 0.12,
  gas_wirkungsgrad: 95,
  gas_kwh_m3: 10.5,
  gas_leistung_kw: 15,
  ueb_akku_prognose: 1,
  ueb_wolken: 1,
  einspeise_limit_w: 0,
  ueb_probe_w: 500,
  rang_effizienz: 1,
  leise_aktiv: 0,
  leise_von: 22,
  leise_bis: 7,
  leise_w: 1500,
  pool_token: "",
  jahresbericht_push: 1,
  kuehlung: "hydro",
  ueb_vergleich: 1,
  ueb_mittel_min: 3,
  ueb_intervall_min: 1,
  ueb_pause_min: 5,
  ueb_stufe_hyst_w: 300,
  luft_max_temp: 85,
  strompreis: 0.26,
  einspeiseverguetung: 0.08,
  oelpreis: 1.6,
  oel_kwh_liter: 10,
  kesselwirkungsgrad: 85,
  holzpreis_rm: 80,
  holz_kwh_rm: 2100,
  kamin_wirkungsgrad: 75,
  puffer_liter: 1000,
  wasseranteil: 90,
  speicher_kwh: 16,
  grundlast_w: 400,
  ventil_invert: 0,
  netz_negativ: 1,
  kamin_aktiv: 1,
  oel_aktiv: 1,
  oel_watt_an: 180,
  oel_watt_aus: 10,
  oel_duese_lh: 2,
  regel_intervall_min: 10,
  pumpe2_mit: 1,
  pumpe2_aus: 1,
  pumpen_gleichzeitig: 1,
  pumpen_abstand_s: 10,
  pumpen_vorlauf_s: 30,
  pumpen_nachlauf_s: 180,
  ww_aktiv: 0,
  ww_hyst: 5,
  ww_max: 65,
  ww_liter: 200,
  vorheiz_aktiv: 1,
  vorheiz_temp: 0,
  vorheiz_pv: 5,
  vorheiz_plus: 5,
  puffer_min_nutz: 35,
  puffer_min_unten: 25,
  push_haehne: 1,
  chip_max: 75,
  spreizung_max: 10,
  wartung_intervall_h: 500,
  wartung_letzte: 0,
  invest_s21: 1250,
  invest_kuehler: 500,
  invest_rohre: 150,
  invest_steuerung: 70,
  invest_display: 20,
  invest_sonstiges: 0,
  inbetriebnahme: 0,
  notify_dienst: "",
  push_notaus: 1,
  push_pumpe: 1,
  push_offline: 1,
  miner_anzahl: 1,
  eco_w: 0,
  wache_aktiv: 1,
  wache_min: 10,
  wache_neustart: 0,
  miner_ips: "",
  push_board: 1,
  push_erfolge: 1,
  miner_abstand_s: 10,
  pool_gebuehr: 2,
  speicher_prio: 0,
  speicher_min_soc: 80,
  speicher_hyst: 5,
  speicher_umleiten: 1,
  speicher_vorzeichen: 0,
  speicher2_vorzeichen: 0,
  speicher3_vorzeichen: 0,
  speicher4_vorzeichen: 0,
  speicher5_vorzeichen: 0,
  netz_max_w: 0,
  kamin_stoppt_miner: 0,
  kamin_an_temp: 45,
  kamin_assist: 1,
  km_tune_ziel: "effizienz",
  km_tune_min: 10,
  km_tune_temp: 65,
  km_tune_vr: 80,
  km_tune_min_pct: 94,
  km_auto_profil: 0,
  km_turbo_rest: 40,
  km_nacht_aktiv: 0,
  km_nacht_von: 22,
  km_nacht_bis: 7,
  km_nacht_profil: "eco",
  km_pool_still_min: 30,
  km_pool_neustart: 1,
  km_ersatz_pool: "stratum+tcp://public-pool.io:21496",
  km_fw_hinweis: 1,
  neg_aktiv: 1,
  neg_schwelle_ct: 0,
  neg_push: 1,
  aufstell_ab: 32,
  aufstell_bis: 40,
  aufstell_frost: 3,
  klappe_aktiv: 0,
  klappe_raum_soll: 21,
  klappe_aussen_max: 16,
  klappe_min_min: 10,
  saison_auto: 0,
  heizgrenze: 15,
  saison_sommer: "kuehler",
  abzeichen_aktiv: 1,
  ziel_sats_woche: 0,
  f_fahrplan: 1,
  f_anlage: 1,
  f_hand: 1,
  f_raeume: 1,
  f_haus: 1,
  f_heizopt: 1,
  hat_miner: 1,
  f_sicherheit: 1,
  f_zuhause: 1,
  f_haushalt: 1,
  f_solar: 1,
  f_mining: 1,
  f_auswertung: 1,
  f_labor: 1,
  woche_anzeige: "beides",
  heiz_durchfluss_lh: 0,
  oel_tank_l: 0,
  oel_warn_pct: 20, oel_mess_stunde: 4, oel_sensor_offset_cm: 0, oel_bestell_tage: 21, oel_bestell_l: 0,
  holz_aktiv: 0,
  holz_kwh_ster: 1400,
  wartung_push: 1,
  ww_hyg_aktiv: 0,
  ww_hyg_temp: 60,
  ww_hyg_tage: 7,
  ww_hyg_min: 15,
  ww_hyg_ab: 10,
  ww_hyg_bis: 18,
  ww_hyg_nur_sonne: 0,
  klima_push: 1,
  klima_rh_max: 65,
  klima_co2_max: 1200,
  klima_frsi: 0.7,
  waechter_aktiv: 1,
  waechter_push: 1,
  waechter_pct: 80,
  waechter_min: 15,
  waechter_shares_min: 30,
  kamin_assist_push: 1,
  kamin_nachlegen_k: 8,
  kamin_voll_pct: 85,
  sweet_spot_w: 0,
  effizienz_aktiv: 0,
  test_min_w: 1000,
  test_max_w: 3000,
  test_schritt_w: 250,
  test_minuten: 18,
  test_durchgaenge: 2,
};
// [Abschnitt, Schlüssel, Bezeichnung, Einheit, Schrittweite, Typ]
/* Automatische Sensorsuche: je Rolle Pflicht-Wortgruppen (jede muss passen), Bonus-Wörter, Einheit/Klasse, Ausschlüsse */
const T_C = ["°C", "°F", "K"];
const AUTO_RULES = {
  puffer_oben: { must: [["puffer", "buffer", "pufferspeicher", "speicher"], ["oben", "top", "ob", "oberer", "upper", "hoch"]], plus: ["2", "miner"], units: T_C, not: ["haus", "batter", "akku", "unten"] },
  puffer_unten: { must: [["puffer", "buffer", "pufferspeicher", "speicher"], ["unten", "bottom", "unterer", "lower", "tief"]], plus: ["2", "miner"], units: T_C, not: ["haus", "batter", "akku", "oben"] },
  puffer1_oben: { must: [["puffer", "buffer", "speicher"], ["oben", "top", "oberer", "upper"], ["1", "eins"]], units: T_C, not: ["batter", "akku"] },
  puffer1_unten: { must: [["puffer", "buffer", "speicher"], ["unten", "bottom", "unterer", "lower"], ["1", "eins"]], units: T_C, not: ["batter", "akku"] },
  wasser1: { must: [["miner", "s21", "antminer", "hydro", "kuehl", "mining"], ["ruecklauf", "return", "auslass", "outlet", "aus", "warm", "heiss"]], plus: ["wasser", "water", "fluid"], units: T_C, not: ["board", "chip", "average"] },
  wasser2: { must: [["miner", "s21", "antminer", "hydro", "kuehl", "mining"], ["vorlauf", "einlass", "inlet", "zulauf", "ein", "kalt"]], plus: ["wasser", "water", "fluid"], units: T_C, not: ["board", "chip", "average"] },
  leistung: { must: [["miner", "s21", "antminer", "zyber", "mining"]], plus: ["leistung", "power", "watt"], units: ["W", "kW"], not: ["limit", "ziel", "target", "s21_heizung_miner_leistung", "s21_heizung_pv"] },
  netz: { must: [["netz", "grid", "bezug", "einspeis", "zaehler", "meter", "hausanschluss", "consumption", "import", "export"]], plus: ["leistung", "power", "aktuell", "total"], units: ["W", "kW"], not: ["miner", "s21", "pv_", "solar", "produktion", "production", "batter", "akku", "s21_heizung"] },
  durchfluss: { must: [["durchfluss", "flow", "volumenstrom"]], units: ["L/min", "l/min", "L/h", "l/h", "m³/h"] },
  kuehlpumpe: { must: [["pumpe", "pump"], ["kuehl", "miner", "s21", "cooling", "hydro"]], domains: ["switch"], not: ["notkuehl", "waermetauscher", "lian"] },
  pumpe_kuehler: { must: [["notkuehl", "kuehler_pumpe", "radiator", "lian", "aussenkuehl", "trockenkuehl"]], domains: ["switch"] },
  kamin_temp: { must: [["kamin", "ofen", "holz", "kessel", "resol", "vbus", "deltatherm", "fk"], ["kessel", "temp", "temperatur", "sensor_1", "s1"]], plus: ["kessel"], units: T_C, not: ["ruecklauf", "vorlauf", "puffer"] },
  kamin_heiss: { must: [["kamin", "ofen", "holz", "resol", "vbus"], ["heiss", "hot", "ruecklauf", "zum_puffer"]], units: T_C },
  kamin_kalt: { must: [["kamin", "ofen", "holz", "resol", "vbus"], ["kalt", "cold", "vorlauf", "vom_puffer"]], units: T_C },
  kamin_pumpe: { must: [["kamin", "ofen", "holz", "resol", "vbus", "deltatherm"], ["pumpe", "pump", "relais", "relay", "drehzahl", "speed", "r1"]], domains: ["switch", "binary_sensor", "sensor"] },
  kamin_waerme: { must: [["kamin", "ofen", "resol", "vbus", "waermemenge", "heat_quantity"]], units: ["kWh", "Wh", "MWh"] },
  oel_vorlauf: { must: [["oel", "oil", "heizung", "kessel", "brenner"], ["vorlauf", "flow", "supply"]], units: T_C, not: ["kamin", "miner", "fussboden"] },
  oel_ruecklauf: { must: [["oel", "oil", "heizung", "heizkoerper"], ["ruecklauf", "return"]], units: T_C, not: ["kamin", "miner"] },
  oel_leistung: { must: [["oel", "oil", "brenner", "burner", "heizung", "boiler"]], units: ["W", "kW"], not: ["miner", "warmwasser"] },
  oel_brenner: { must: [["brenner", "burner"]], domains: ["binary_sensor", "switch"] },
  ventil: { must: [["ventil", "valve", "dreiwege", "3wege", "3_wege", "mischer"]], domains: ["cover", "switch"], not: ["warmwasser", "ww_"] },
  zirkpumpe: { must: [["zirk", "umwaelz", "heizkreis", "circulation", "heizungspumpe"]], domains: ["switch"] },
  pumpe2: { must: [["waermetauscher", "tauscher", "wt_pumpe", "pumpe2", "pumpe_2", "puffer_pumpe", "pufferpumpe", "ladepumpe"]], domains: ["switch"] },
  aussentemp: { must: [["aussen", "outdoor", "outside", "draussen", "aussentemperatur"]], units: T_C, alsoWeather: true },
  pv_prognose_rest: { must: [["remaining", "rest", "verbleibend", "noch"], ["production", "prognose", "forecast", "solar", "pv", "energy"]], units: ["kWh", "Wh"] },
  pv_prognose_morgen: { must: [["tomorrow", "morgen"], ["production", "prognose", "forecast", "solar", "pv", "energy"]], units: ["kWh", "Wh"] },
  strompreis_dyn: { must: [["price", "preis", "tibber", "nordpool", "nord_pool", "epex", "awattar", "energi_data", "spot", "tarif"]], plus: ["electricity", "strom", "current", "aktuell", "kwh", "spot", "market"], units: ["EUR/kWh", "€/kWh", "ct/kWh", "Cent/kWh", "EUR/MWh", "€/MWh"], not: ["gas", "fuel", "benzin", "diesel", "btc", "bitcoin", "kurs"] },
  speicher_soc: { must: [["soc", "state_of_charge", "ladestand", "ladezustand", "batterie", "battery", "akku", "speicher"]], plus: ["soc", "state_of_charge", "ladestand", "speicher", "wechselrichter", "inverter"], units: ["%"], not: ["phone", "handy", "iphone", "pixel", "galaxy", "tablet", "ipad", "watch", "uhr", "sensor_battery", "_battery_level", "fernbedienung", "remote", "tuer", "fenster", "thermostat", "rauch"] },
  speicher_leistung: { must: [["batterie", "battery", "akku", "speicher"], ["leistung", "power", "laden", "charge"]], units: ["W", "kW"], not: ["phone", "handy", "pv_zu_batterie", "pv_to_battery", "solar_to_battery", "pv_batterie"] },
  ww_temp: { must: [["warmwasser", "dhw", "hot_water", "trinkwasser", "brauchwasser", "boiler", "ww"]], units: T_C, not: ["kamin", "miner"] },
  ww_ventil: { must: [["warmwasser", "dhw", "ww", "boiler"], ["ventil", "pumpe", "lade", "valve", "pump"]], domains: ["switch", "input_boolean"] },
  wetter: { domains: ["weather"], must: [] },
};
/* hass-miner: Endungen je Rolle (Präfix = Gerätename, z. B. s21) */
const HASSMINER = {
  miner_switch: "switch.{p}_active", power_limit: "number.{p}_power_limit", hashrate: "sensor.{p}_hashrate", expected_hashrate: "sensor.{p}_ideal_hashrate|sensor.{p}_expected_hashrate",
  efficiency: "sensor.{p}_efficiency", avg_temp: "sensor.{p}_average_temperature|sensor.{p}_temperature", fluid_temp: "sensor.{p}_fluid_temperature", chips: "sensor.{p}_total_active_chips",
  pool: "sensor.{p}_active_pool", accepted: "sensor.{p}_pool_accepted_shares", rejected: "sensor.{p}_pool_rejected_shares", uptime: "sensor.{p}_uptime",
  board1_temp: "sensor.{p}_board_0_temperature", board1_hash: "sensor.{p}_board_0_hashrate", board1_freq: "sensor.{p}_board_0_frequency", board1_volt: "sensor.{p}_board_0_voltage", board1_chips: "sensor.{p}_board_0_working_chips",
  board2_temp: "sensor.{p}_board_1_temperature", board2_hash: "sensor.{p}_board_1_hashrate", board2_freq: "sensor.{p}_board_1_frequency", board2_volt: "sensor.{p}_board_1_voltage", board2_chips: "sensor.{p}_board_1_working_chips",
  board3_temp: "sensor.{p}_board_2_temperature", board3_hash: "sensor.{p}_board_2_hashrate", board3_freq: "sensor.{p}_board_2_frequency", board3_volt: "sensor.{p}_board_2_voltage", board3_chips: "sensor.{p}_board_2_working_chips",
  fan1: "sensor.{p}_fan_0_rpm", fan2: "sensor.{p}_fan_1_rpm", fan3: "sensor.{p}_fan_2_rpm", fan4: "sensor.{p}_fan_3_rpm",
};

/* Fenster der Einstellungen: [id, Reiter, Abschnitte] */
const BZ_KATEGORIEN = [
  ["funktionen", "✅ Funktionen", ["Funktionen"]],
  ["solar", "☀️ Solar & Prognose", ["PV-Prognose", "Solar & Speicher", "PV-Überwachung"]],
  ["strom", "⚡ Strom & Speicher", ["Preise", "Negative Strompreise", "Einspeisegrenze", "Netzbezug", "Hausspeicher", "Energieplan (Speicher & Wärmepumpe)", "Speicher aus dem Netz laden", "§14a EnWG (Netzbetreiber)", "Überschuss-Mining", "Hausverstand"]],
  ["heizung", "🔥 Heizung", ["Öl & Wärmepumpe", "Anlagen-Baukasten", "Sommer & Winter", "Handbetrieb & Pumpen", "Wärmepumpe (SG-Ready)", "Wärmepumpe – Daten & Strategie", "Solarthermie", "Frostschutz", "Anlage", "Puffer", "Kamin", "Kessel / Brenner (Schätzung über Stromaufnahme)", "Warmwasser", "Vorheizen nach Wetter", "Tagesplan aus der Prognose", "Regelung & Pumpen-Ablauf", "Leistung nach Temperatur"]],
  ["miner", "⛏️ Große & kleine Miner", ["Große Miner", "Kleine Miner (Lotto / Solo)", "Miner-Labor", "Leise-Modus", "Gesundheit", "Sensor-Wächter", "Aufstellraum & Abwärme", "Abzeichen & Ziele", "Pool"]],
  ["haus", "🏡 Räume & Zuhause", ["Räume", "Raumklima", "Haushalt", "Warmwasser & Duschen", "Wetter & Müll", "Sats-Spardose"]],
  ["push", "🔔 Push, Berichte & Oberfläche", ["Oberfläche", "Push-Nachrichten", "Tagesbericht", "Fühler-Check & Updates", "Urlaub", "Investition"]],
  ["sonst", "… Sonstiges", []],
];

// Einfacher Modus: nur diese Einstellungen (plus alle „… aktiv“-Schalter und Seiten-Schalter)
const BASIS = new Set([
  "beobachten", "netz_negativ", "wasseranteil", "grundlast_w", "ki_lernen", "saison_assistent", "hashmarkt", "notbetrieb",
  "tarif_art", "tarif_netto", "strompreis", "einspeiseverguetung", "oelpreis", "gaspreis", "wp_strompreis", "holzpreis_rm",
  "puffer_liter", "puffer_min_nutz", "puffer_min_unten", "puffer_anzahl", "hk_anzahl", "hk1_art", "hk2_art", "hk3_art",
  "miner_anzahl", "km_reserve_w", "km_auto_profil", "km_nacht_aktiv", "km_tune_ziel",
  "prog_quelle", "pv_anlagen", "a1_richtungen", "a1_kwp1", "a1_ausrichtung1", "a1_neigung1", "a1_kwp2", "a1_ausrichtung2", "a1_neigung2",
  "a2_richtungen", "a2_kwp1", "a2_ausrichtung1", "a2_neigung1", "speicher_kwh", "speicher_prio", "speicher_min_soc",
  "wp_puffer", "wp_sg_aktiv", "wp_puffer_max", "strat_aktiv", "strat_modus", "strat_schwelle_kwh", "wp_steuerung", "wp_nenn_kw", "wp_cop_a2", "wp_cop_a7", "wp_vl_puffer",
  "strat_netz_billig", "wp_ueberladen", "wp_ww_beste", "wp_vl_auto", "kv_aktiv",
  "r_fenster_temp", "r_boost_temp", "ww_max", "frost_temp", "leise_von", "leise_bis", "kamin_assist", "kamin_tipp",
  "notify_dienst", "ansicht", "einspeise_art", "einspeise_limit_w", "netz_max_w", "heizgrenze", "saison_auto",
]);

const SETTINGS_FIELDS = [
  ["PV-Prognose", "prog_quelle", "Prognose kommt von", "", 0, "sel", [["eigen", "Eigene Berechnung (ohne andere Integration)"], ["extern", "Andere Integration (Forecast.Solar, Solcast …)"]]],
  ["PV-Prognose", "prog_modell", "Wetterdaten", "", 0, "sel", [["openmeteo", "Open-Meteo – Einstrahlung je Stunde (genauer)"], ["wetter", "Nur meine Wetter-Entität (Bewölkung)"]]],
  ["PV-Prognose – Solaranlage 1", "a1_richtungen", "Dachrichtungen", "", 0, "sel", [["1", "Eine Richtung"], ["2", "Zwei Richtungen (z. B. Ost/West)"]]],
  ["PV-Prognose – Solaranlage 1", "a1_kwp1", "Richtung 1: Leistung", "kWp", 0.1],
  ["PV-Prognose – Solaranlage 1", "a1_ausrichtung1", "Richtung 1: Ausrichtung", "", 0, "sel", [["-180", "Nord"], ["-135", "Nordost"], ["-90", "Ost"], ["-45", "Südost"], ["0", "Süd"], ["45", "Südwest"], ["90", "West"], ["135", "Nordwest"]]],
  ["PV-Prognose – Solaranlage 1", "a1_neigung1", "Richtung 1: Neigung", "°", 1],
  ["PV-Prognose – Solaranlage 1", "a1_kwp2", "Richtung 2: Leistung", "kWp", 0.1],
  ["PV-Prognose – Solaranlage 1", "a1_ausrichtung2", "Richtung 2: Ausrichtung", "", 0, "sel", [["-180", "Nord"], ["-135", "Nordost"], ["-90", "Ost"], ["-45", "Südost"], ["0", "Süd"], ["45", "Südwest"], ["90", "West"], ["135", "Nordwest"]]],
  ["PV-Prognose – Solaranlage 1", "a1_neigung2", "Richtung 2: Neigung", "°", 1],
  ["PV-Prognose – Solaranlage 1", "a1_wr_max_kw", "Wechselrichter höchstens (0 = ohne Grenze)", "kW", 0.1],
  ["PV-Prognose – Solaranlage 2", "a2_richtungen", "Dachrichtungen", "", 0, "sel", [["1", "Eine Richtung"], ["2", "Zwei Richtungen (z. B. Ost/West)"]]],
  ["PV-Prognose – Solaranlage 2", "a2_kwp1", "Richtung 1: Leistung", "kWp", 0.1],
  ["PV-Prognose – Solaranlage 2", "a2_ausrichtung1", "Richtung 1: Ausrichtung", "", 0, "sel", [["-180", "Nord"], ["-135", "Nordost"], ["-90", "Ost"], ["-45", "Südost"], ["0", "Süd"], ["45", "Südwest"], ["90", "West"], ["135", "Nordwest"]]],
  ["PV-Prognose – Solaranlage 2", "a2_neigung1", "Richtung 1: Neigung", "°", 1],
  ["PV-Prognose – Solaranlage 2", "a2_kwp2", "Richtung 2: Leistung", "kWp", 0.1],
  ["PV-Prognose – Solaranlage 2", "a2_ausrichtung2", "Richtung 2: Ausrichtung", "", 0, "sel", [["-180", "Nord"], ["-135", "Nordost"], ["-90", "Ost"], ["-45", "Südost"], ["0", "Süd"], ["45", "Südwest"], ["90", "West"], ["135", "Nordwest"]]],
  ["PV-Prognose – Solaranlage 2", "a2_neigung2", "Richtung 2: Neigung", "°", 1],
  ["PV-Prognose – Solaranlage 2", "a2_wr_max_kw", "Wechselrichter höchstens (0 = ohne Grenze)", "kW", 0.1],
  ["PV-Prognose – Solaranlage 3", "a3_richtungen", "Dachrichtungen", "", 0, "sel", [["1", "Eine Richtung"], ["2", "Zwei Richtungen (z. B. Ost/West)"]]],
  ["PV-Prognose – Solaranlage 3", "a3_kwp1", "Richtung 1: Leistung", "kWp", 0.1],
  ["PV-Prognose – Solaranlage 3", "a3_ausrichtung1", "Richtung 1: Ausrichtung", "", 0, "sel", [["-180", "Nord"], ["-135", "Nordost"], ["-90", "Ost"], ["-45", "Südost"], ["0", "Süd"], ["45", "Südwest"], ["90", "West"], ["135", "Nordwest"]]],
  ["PV-Prognose – Solaranlage 3", "a3_neigung1", "Richtung 1: Neigung", "°", 1],
  ["PV-Prognose – Solaranlage 3", "a3_kwp2", "Richtung 2: Leistung", "kWp", 0.1],
  ["PV-Prognose – Solaranlage 3", "a3_ausrichtung2", "Richtung 2: Ausrichtung", "", 0, "sel", [["-180", "Nord"], ["-135", "Nordost"], ["-90", "Ost"], ["-45", "Südost"], ["0", "Süd"], ["45", "Südwest"], ["90", "West"], ["135", "Nordwest"]]],
  ["PV-Prognose – Solaranlage 3", "a3_neigung2", "Richtung 2: Neigung", "°", 1],
  ["PV-Prognose – Solaranlage 3", "a3_wr_max_kw", "Wechselrichter höchstens (0 = ohne Grenze)", "kW", 0.1],
  ["PV-Prognose – Solaranlage 4", "a4_richtungen", "Dachrichtungen", "", 0, "sel", [["1", "Eine Richtung"], ["2", "Zwei Richtungen (z. B. Ost/West)"]]],
  ["PV-Prognose – Solaranlage 4", "a4_kwp1", "Richtung 1: Leistung", "kWp", 0.1],
  ["PV-Prognose – Solaranlage 4", "a4_ausrichtung1", "Richtung 1: Ausrichtung", "", 0, "sel", [["-180", "Nord"], ["-135", "Nordost"], ["-90", "Ost"], ["-45", "Südost"], ["0", "Süd"], ["45", "Südwest"], ["90", "West"], ["135", "Nordwest"]]],
  ["PV-Prognose – Solaranlage 4", "a4_neigung1", "Richtung 1: Neigung", "°", 1],
  ["PV-Prognose – Solaranlage 4", "a4_kwp2", "Richtung 2: Leistung", "kWp", 0.1],
  ["PV-Prognose – Solaranlage 4", "a4_ausrichtung2", "Richtung 2: Ausrichtung", "", 0, "sel", [["-180", "Nord"], ["-135", "Nordost"], ["-90", "Ost"], ["-45", "Südost"], ["0", "Süd"], ["45", "Südwest"], ["90", "West"], ["135", "Nordwest"]]],
  ["PV-Prognose – Solaranlage 4", "a4_neigung2", "Richtung 2: Neigung", "°", 1],
  ["PV-Prognose – Solaranlage 4", "a4_wr_max_kw", "Wechselrichter höchstens (0 = ohne Grenze)", "kW", 0.1],
  ["PV-Prognose – Solaranlage 5", "a5_richtungen", "Dachrichtungen", "", 0, "sel", [["1", "Eine Richtung"], ["2", "Zwei Richtungen (z. B. Ost/West)"]]],
  ["PV-Prognose – Solaranlage 5", "a5_kwp1", "Richtung 1: Leistung", "kWp", 0.1],
  ["PV-Prognose – Solaranlage 5", "a5_ausrichtung1", "Richtung 1: Ausrichtung", "", 0, "sel", [["-180", "Nord"], ["-135", "Nordost"], ["-90", "Ost"], ["-45", "Südost"], ["0", "Süd"], ["45", "Südwest"], ["90", "West"], ["135", "Nordwest"]]],
  ["PV-Prognose – Solaranlage 5", "a5_neigung1", "Richtung 1: Neigung", "°", 1],
  ["PV-Prognose – Solaranlage 5", "a5_kwp2", "Richtung 2: Leistung", "kWp", 0.1],
  ["PV-Prognose – Solaranlage 5", "a5_ausrichtung2", "Richtung 2: Ausrichtung", "", 0, "sel", [["-180", "Nord"], ["-135", "Nordost"], ["-90", "Ost"], ["-45", "Südost"], ["0", "Süd"], ["45", "Südwest"], ["90", "West"], ["135", "Nordwest"]]],
  ["PV-Prognose – Solaranlage 5", "a5_neigung2", "Richtung 2: Neigung", "°", 1],
  ["PV-Prognose – Solaranlage 5", "a5_wr_max_kw", "Wechselrichter höchstens (0 = ohne Grenze)", "kW", 0.1],
  ["PV-Prognose", "pv_verlust", "Verluste (Kabel, Wechselrichter, Schmutz)", "%", 1],
  ["PV-Prognose", "prog_lernen", "Mit der echten Erzeugung nachlernen", "", 1, "bool"],
  ["Solar & Speicher", "pv_kosten", "Anschaffung PV + Speicher (für die Amortisation)", "€", 100],
  ["Solar & Speicher", "pv_seit", "Inbetriebnahme der PV", "", 0, "date"],
  ["Solar & Speicher", "co2_g_kwh", "CO₂ je kWh Netzstrom (Strommix)", "g", 10],
  ["Solar & Speicher", "pv_spitze_aktiv", "Mittagsspitze abfangen: an sonnigen Tagen den Speicher erst mit der PV-Spitze laden (nur Speicher mit Leistungsvorgabe, z. B. Zendure)", "", 1, "bool"],
  ["Solar & Speicher", "pv_spitze_grenze_w", "… laden erst ab dieser Einspeisung (0 = automatisch: Einspeisegrenze − 300 W bzw. halbe Anlage)", "W", 100],
  ["Solar & Speicher", "pv_spitze_von", "… aktiv ab", "Uhr", 1],
  ["Solar & Speicher", "pv_spitze_bis", "… aktiv bis (danach lädt der Speicher alles)", "Uhr", 1],
  ["Solar & Speicher", "solar_tipp", "Hinweis „Jetzt Großverbraucher einschalten“", "", 1, "bool"],
  ["Solar & Speicher", "solar_tipp_w", "Hinweis ab Einspeisung von", "W", 100],
  ["Solar & Speicher", "pv_anlagen", "Wie viele Solaranlagen (Wechselrichter)?", "", 0, "sel", [["1", "1"], ["2", "2"], ["3", "3"], ["4", "4"], ["5", "5"]]],
  ["Solar & Speicher", "speicher_anzahl", "Wie viele Batteriespeicher?", "", 0, "sel", [["0", "automatisch (alle eingerichteten)"], ["1", "1"], ["2", "2"], ["3", "3"], ["4", "4"], ["5", "5"]]],
  ["Solar & Speicher", "speicher_kwh", "Speicher 1 nutzbar", "kWh", 0.5],
  ["Solar & Speicher", "speicher2_kwh", "Speicher 2 nutzbar", "kWh", 0.5],
  ["Solar & Speicher", "speicher3_kwh", "Speicher 3 nutzbar", "kWh", 0.5],
  ["Solar & Speicher", "speicher4_kwh", "Speicher 4 nutzbar", "kWh", 0.5],
  ["Solar & Speicher", "speicher5_kwh", "Speicher 5 nutzbar", "kWh", 0.5],
  ["Solar & Speicher", "speicher_max_w", "Größte Ladeleistung aller Speicher (für den Energiemanager)", "W", 100],
  ["PV-Überwachung", "pv_check", "Push, wenn die PV auffällig wenig liefert", "", 1, "bool"],
  ["PV-Überwachung", "pv_check_grenze", "Hinweis unter … des Üblichen", "%", 1],
  ["Energieplan (Speicher & Wärmepumpe)", "ep_aktiv", "Energieplan einschalten: Speicher, Wärmepumpe und Räume vorausschauend nach Strompreis und Sonne steuern (ersetzt „Speicher aus dem Netz laden“)", "", 1, "bool"],
  ["Energieplan (Speicher & Wärmepumpe)", "ep_akku_art", "So wird der Speicher angesprochen (Hersteller wählen und testen: Seite 🔋 Speicher)", "", 0, "sel", [["keine", "gar nicht – nur planen und anzeigen"], ["direkt", "direkt verbunden (🧩 Geräte › Direkt verbunden)"], ["schalter", "Schalter: „aus dem Netz laden“ und „Entladen sperren“"], ["select", "Betriebsart-Auswahl des Wechselrichters"], ["reserve", "Reserve / Mindest-Ladestand (%)"], ["skripte", "eigene Skripte je Betriebsart"]]],
  ["Energieplan (Speicher & Wärmepumpe)", "ep_sel_normal", "Betriebsart für „Normal“ (genau wie in der Auswahl)", "", 0, "text"],
  ["Energieplan (Speicher & Wärmepumpe)", "ep_sel_halten", "Betriebsart für „Halten“ (nicht entladen)", "", 0, "text"],
  ["Energieplan (Speicher & Wärmepumpe)", "ep_sel_laden", "Betriebsart für „Aus dem Netz laden“", "", 0, "text"],
  ["Energieplan (Speicher & Wärmepumpe)", "ep_reserve_normal", "Reserve im Normalbetrieb", "%", 1],
  ["Energieplan (Speicher & Wärmepumpe)", "ep_netzladen", "Laden aus dem Netz erlauben", "", 1, "bool"],
  ["Energieplan (Speicher & Wärmepumpe)", "ep_ziel_soc", "Aus dem Netz höchstens laden bis", "%", 5],
  ["Energieplan (Speicher & Wärmepumpe)", "ep_min_soc", "Speicher nie unter", "%", 5],
  ["Energieplan (Speicher & Wärmepumpe)", "ep_lade_w", "Ladeleistung", "W", 100],
  ["Energieplan (Speicher & Wärmepumpe)", "ep_entlade_w", "Entladeleistung", "W", 100],
  ["Energieplan (Speicher & Wärmepumpe)", "ep_wirkungsgrad", "Wirkungsgrad Laden + Entladen", "%", 1],
  ["Energieplan (Speicher & Wärmepumpe)", "ep_verschleiss_ct", "Abnutzung je kWh aus dem Speicher", "ct/kWh", 0.5],
  ["Energieplan (Speicher & Wärmepumpe)", "ep_wirkungsgrad_auto", "Gemessenen Wirkungsgrad des Speichers verwenden (sobald bekannt)", "", 1, "bool"],
  ["Energieplan (Speicher & Wärmepumpe)", "notstrom_aktiv", "Notstrom-Reserve bei Unwetterwarnung (DWD) halten", "", 1, "bool"],
  ["Energieplan (Speicher & Wärmepumpe)", "notstrom_soc", "Notstrom-Reserve", "%", 5],
  ["Energieplan (Speicher & Wärmepumpe)", "notstrom_vorlauf_h", "Reserve schon so lange vor der Warnung", "h", 1],
  ["Energieplan (Speicher & Wärmepumpe)", "ep_wp", "Wärmepumpe nach Plan laufen lassen (günstige/sonnige Stunden)", "", 1, "bool"],
  ["Energieplan (Speicher & Wärmepumpe)", "ep_wp_verschieben", "Davon verschiebbar (Haus und Wasser als Wärmespeicher)", "% je Tag", 5],
  ["Energieplan (Speicher & Wärmepumpe)", "ep_wp_sperren", "In teuren Stunden sperren (SG-Ready)", "", 1, "bool"],
  ["Energieplan (Speicher & Wärmepumpe)", "ep_wp_spread_ct", "Nur verschieben ab Preisunterschied", "ct/kWh", 0.5],
  ["Energieplan (Speicher & Wärmepumpe)", "ep_wp_boost_kw", "Mehrleistung beim Anheben", "kW", 0.1],
  ["Energieplan (Speicher & Wärmepumpe)", "ep_wp_kwh_0grad", "Verbrauch bei 0 °C, bis gelernt", "kWh/Tag", 1],
  ["Energieplan (Speicher & Wärmepumpe)", "ep_wp_heizgrenze", "Heizgrenze", "°C", 1],
  ["Energieplan (Speicher & Wärmepumpe)", "ep_wp_ww_kwh", "Warmwasser je Tag", "kWh", 0.5],
  ["Energieplan (Speicher & Wärmepumpe)", "ep_raeume", "Räume folgen dem Plan (günstig/Sonne: etwas wärmer, teuer: etwas kühler)", "", 1, "bool"],
  ["Energieplan (Speicher & Wärmepumpe)", "ep_raum_plus", "Wärmer um", "K", 0.5],
  ["Energieplan (Speicher & Wärmepumpe)", "ep_raum_minus", "Kühler um", "K", 0.5],
  ["Energieplan (Speicher & Wärmepumpe)", "ep_raum_vorlauf_h", "Früher vorheizen bis zu", "h", 1],
  ["Speicher aus dem Netz laden", "netzladen_aktiv", "Speicher nachts günstig aus dem Netz laden (dynamischer Tarif)", "", 1, "bool"],
  ["Speicher aus dem Netz laden", "netzladen_ziel_soc", "Laden bis", "%", 1],
  ["Speicher aus dem Netz laden", "netzladen_leistung_w", "Ladeleistung aus dem Netz", "W", 100],
  ["Speicher aus dem Netz laden", "netzladen_max_ct", "Nur bei Preis bis", "ct/kWh", 0.5],
  ["Speicher aus dem Netz laden", "netzladen_spread_ct", "Mindestens so viel billiger als später", "ct/kWh", 0.5],
  ["Speicher aus dem Netz laden", "netzladen_wirkungsgrad", "Wirkungsgrad Laden + Entladen", "%", 1],
  ["Speicher aus dem Netz laden", "netzladen_pv_grenze", "Nicht laden, wenn morgen mehr PV kommt als", "kWh", 1],
  ["Speicher aus dem Netz laden", "netzladen_bis_uhr", "Laden bis spätestens", "Uhr", 1],
  ["Große Miner", "hashmarkt", "💱 Mit NiceHash vergleichen: Hashrate verkaufen statt selbst minen?", "", 1, "bool"],
  ["Große Miner", "hashmarkt_push_pct", "Nachricht, wenn Verkaufen so viel mehr bringt", "%", 1],
  ["Große Miner", "hashmarkt_th", "NiceHash-Vergleich: eigene Hashrate (0 = gemessen)", "TH/s", 1],
  ["Große Miner", "hashmarkt_jth", "NiceHash-Vergleich: Effizienz (0 = gemessen)", "J/TH", 0.1],
  ["Große Miner", "hashmarkt_gebuehr", "NiceHash-Gebühr für Verkäufer", "%", 0.1],
  ["Große Miner", "hashmarkt_btc_ph", "Eigener Verkaufspreis statt Marktpreis (0 = NiceHash)", "BTC/PH/Tag", 0.00001],
  ["Große Miner", "rang_effizienz", "Effizientesten Miner zuerst starten (mehrere Miner)", "", 1, "bool"],
  ["Große Miner", "miner_anzahl", "Anzahl große Miner im Kühlkreis (1–4)", "", 1],
  ["Große Miner", "miner_abstand_s", "Abstand zwischen den Miner-Starts", "s", 1],
  ["Große Miner", "pool_gebuehr", "Pool-Gebühr", "%", 0.1],
  ["Große Miner", "effizienz_aktiv", "Netzstrom-Anteil auf den Sweet Spot begrenzen", "", 1, "bool"],
  ["Große Miner", "sweet_spot_w", "Sweet Spot (aus dem Effizienztest)", "W", 50],
  ["Kleine Miner (Lotto / Solo)", "km_rang", "Überschuss für die kleinen Miner", "", 0, "sel", [["0", "Nach dem großen Miner (nur Rest)"], ["1", "Vor dem großen Miner"]]],
  ["Kleine Miner (Lotto / Solo)", "km_reserve_w", "Puffer beim Einschalten (Einspeisung über Nennleistung)", "W", 5],
  ["Kleine Miner (Lotto / Solo)", "km_start_s", "Einschalten nach … Überschuss", "s", 10],
  ["Kleine Miner (Lotto / Solo)", "km_stopp_s", "Ausschalten nach … ohne Überschuss", "s", 10],
  ["Kleine Miner (Lotto / Solo)", "km_drosseln", "Bei wenig Überschuss im Takt drosseln statt ausschalten (Bitaxe/AxeOS mit IP)", "", 1, "bool"],
  ["Kleine Miner (Lotto / Solo)", "km_max_temp", "Pause, wenn ein Miner heißer ist als (laut AxeOS)", "°C", 1],
  ["Kleine Miner (Lotto / Solo)", "km_tune_ziel", "Auto-Tune: Ziel (voreingestellt)", "", 0, "sel", [["effizienz", "Beste Effizienz (J/TH)"], ["hashrate", "Höchste Hashrate"]]],
  ["Kleine Miner (Lotto / Solo)", "km_tune_min", "Auto-Tune: Messdauer je Stufe", "min", 1],
  ["Kleine Miner (Lotto / Solo)", "km_tune_temp", "Auto-Tune & Turbo: Chip höchstens", "°C", 1],
  ["Kleine Miner (Lotto / Solo)", "km_tune_vr", "Auto-Tune & Turbo: Spannungsregler höchstens", "°C", 1],
  ["Kleine Miner (Lotto / Solo)", "km_tune_min_pct", "Stabil, wenn die Hashrate mindestens … der erwarteten erreicht", "%", 1],
  ["Kleine Miner (Lotto / Solo)", "km_auto_profil", "Profil folgt dem Überschuss (viel Sonne → Turbo, wenig → Eco, sonst gewähltes Profil)", "", 1, "bool"],
  ["Kleine Miner (Lotto / Solo)", "km_turbo_rest", "Turbo erst ab so viel freiem Überschuss je Miner", "W", 5],
  ["Kleine Miner (Lotto / Solo)", "km_nacht_aktiv", "Zeitplan: nachts ein anderes Profil (z. B. leise)", "", 1, "bool"],
  ["Kleine Miner (Lotto / Solo)", "km_nacht_von", "Nacht von", "Uhr", 1],
  ["Kleine Miner (Lotto / Solo)", "km_nacht_bis", "Nacht bis", "Uhr", 1],
  ["Kleine Miner (Lotto / Solo)", "km_nacht_profil", "Profil in der Nacht", "", 0, "sel", [["eco", "🌱 Eco (leise, sparsam)"], ["standard", "⚖️ Standard"], ["getunt", "🎯 Getunt"]]],
  ["Kleine Miner (Lotto / Solo)", "km_pool_still_min", "Pool-Wächter: Alarm, wenn so lange keine Shares (0 = aus)", "min", 5],
  ["Kleine Miner (Lotto / Solo)", "km_pool_neustart", "Pool-Wächter: Miner dann automatisch neu starten", "", 1, "bool"],
  ["Kleine Miner (Lotto / Solo)", "km_fw_hinweis", "Hinweis, wenn eine neue AxeOS-Version erscheint", "", 1, "bool"],
  ["Anlagen-Baukasten", "puffer_anzahl", "Anzahl Pufferspeicher", "", 0, "sel", [["1", "1"], ["2", "2"], ["3", "3"]]],
  ["Anlagen-Baukasten", "hk_anzahl", "Anzahl Heizkreise", "", 0, "sel", [["1", "1"], ["2", "2"], ["3", "3"]]],
  ["Anlagen-Baukasten", "hk1_art", "Heizkreis 1", "", 0, "sel", [["heizkoerper", "Heizkörper"], ["fussboden", "Fußbodenheizung"]]],
  ["Anlagen-Baukasten", "hk2_art", "Heizkreis 2", "", 0, "sel", [["heizkoerper", "Heizkörper"], ["fussboden", "Fußbodenheizung"]]],
  ["Anlagen-Baukasten", "hk3_art", "Heizkreis 3", "", 0, "sel", [["heizkoerper", "Heizkörper"], ["fussboden", "Fußbodenheizung"]]],
  ["Anlagen-Baukasten", "st_aktiv", "Solarthermie vorhanden", "", 1, "bool"],
  ["Wärmepumpe – Daten & Strategie", "strat_aktiv", "Strategie steuert Miner und Wärmepumpe (sonst nur Empfehlung auf der Seite „Strategie“)", "", 1, "bool"],
  ["Wärmepumpe – Daten & Strategie", "strat_modus", "Wer bekommt den PV-Überschuss?", "", 0, "sel", [["auto", "Automatisch – beste Aufteilung je Tag (empfohlen)"], ["schwelle", "Eigene Schwelle nach PV-Prognose"], ["wp", "Immer Wärmepumpe zuerst"], ["miner", "Immer Miner zuerst"]]],
  ["Wärmepumpe – Daten & Strategie", "strat_schwelle_kwh", "Miner ab PV-Prognose (darunter Wärmepumpe)", "kWh", 1],
  ["Wärmepumpe – Daten & Strategie", "wp_steuerung", "Wärmepumpe wird gesteuert über", "", 0, "sel", [["sg", "SG-Ready-Kontakte"], ["schalter", "Freigabe-Schalter"], ["keine", "gar nicht – nur Miner zurückhalten"]]],
  ["Wärmepumpe – Daten & Strategie", "wp_nenn_kw", "Heizleistung bei A2/W35 (Datenblatt)", "kW", 0.5],
  ["Wärmepumpe – Daten & Strategie", "wp_cop_a2", "COP bei A2/W35 (Datenblatt)", "", 0.1],
  ["Wärmepumpe – Daten & Strategie", "wp_cop_a7", "COP bei A7/W35 (Datenblatt)", "", 0.1],
  ["Wärmepumpe – Daten & Strategie", "wp_vl_puffer", "Vorlauf der Wärmepumpe in den Puffer", "°C", 1],
  ["Wärmepumpe – Daten & Strategie", "wp_el_min_kw", "Stromaufnahme kleinste Stufe", "kW", 0.1],
  ["Wärmepumpe – Daten & Strategie", "wp_el_max_kw", "Stromaufnahme größte Stufe", "kW", 0.1],
  ["Wärmepumpe – Daten & Strategie", "wp_grenze_aussen", "Einsatzgrenze (darunter heizt sie nicht)", "°C", 1],
  ["Wärmepumpe – Daten & Strategie", "wp_anlauf_min", "Startet sie nicht binnen … bekommt der Miner den Überschuss", "min", 1],
  ["Wärmepumpe – Daten & Strategie", "strat_netz_billig", "💶 Rest-Wärme in den günstigsten Stunden mit der Wärmepumpe vorladen (dynamischer Tarif)", "", 1, "bool"],
  ["Wärmepumpe – Daten & Strategie", "wp_ueberladen", "🔋 Puffer bei Sonne als Speicher überladen (SG-Ready 4 / Solltemperatur)", "", 1, "bool"],
  ["Wärmepumpe – Daten & Strategie", "wp_ueberladen_max", "Überladen bis Puffer oben", "°C", 1],
  ["Wärmepumpe – Daten & Strategie", "wp_ww_beste", "🚿 Warmwasser der Wärmepumpe zur sonnigsten Stunde laden", "", 1, "bool"],
  ["Wärmepumpe – Daten & Strategie", "wp_ww_unter", "… wenn Warmwasser unter", "°C", 1],
  ["Wärmepumpe – Daten & Strategie", "wp_legio_tag", "Legionellenschaltung zur sonnigsten Stunde am", "", 0, "sel", [["7", "aus"], ["0", "Montag"], ["1", "Dienstag"], ["2", "Mittwoch"], ["3", "Donnerstag"], ["4", "Freitag"], ["5", "Samstag"], ["6", "Sonntag"]]],
  ["Wärmepumpe – Daten & Strategie", "wp_takt_max", "🔁 Takt-Wächter: Push ab … Starts je Stunde (0 = aus)", "", 1],
  ["Wärmepumpe – Daten & Strategie", "wp_takt_kurz_min", "Als Kurzlauf zählen Läufe unter", "min", 1],
  ["Wärmepumpe – Daten & Strategie", "wp_vl_auto", "🌡️ Puffer nur so warm laden, wie die Heizkurve braucht (über die Solltemperatur)", "", 1, "bool"],
  ["Wärmepumpe – Daten & Strategie", "kv_aktiv", "❄️ Kälte-Vorsorge: Puffer vor Frost, Temperatursturz oder Unwetter laden", "", 1, "bool"],
  ["Wärmepumpe – Daten & Strategie", "kv_grenze", "… bei Frost unter", "°C", 1],
  ["Wärmepumpe – Daten & Strategie", "kv_sturz", "… oder Temperatursturz um mindestens", "K", 1],
  ["Wärmepumpe – Daten & Strategie", "kv_ziel", "… Puffer vorher laden bis", "°C", 1],
  ["Wärmepumpe – Daten & Strategie", "wp_abtau_max", "🩺 Push ab … Abtauungen je Stunde (0 = aus)", "", 1],
  ["Wärmepumpe – Daten & Strategie", "wp_spreizung_max", "🩺 Push, wenn die Spreizung im Betrieb größer ist als", "K", 1],
  ["Wärmepumpe – Daten & Strategie", "wp_netz_unter", "Freigabe-Schalter: mit Netzstrom erlauben, wenn Puffer oben unter", "°C", 1],
  ["Wärmepumpe (SG-Ready)", "wp_puffer", "Wärmepumpe lädt den Pufferspeicher (in der Anlage als eigene Einheit)", "", 1, "bool"],
  ["Wärmepumpe (SG-Ready)", "wp_puffer_nr", "… und zwar in", "", 0, "sel", [["1", "Puffer 1"], ["2", "Puffer 2 (Miner-Puffer)"], ["3", "Puffer 3"]]],
  ["Wärmepumpe (SG-Ready)", "wp_puffer_liter", "Inhalt dieses Puffers (0 = Gesamt ÷ Anzahl)", "l", 50],
  ["Wärmepumpe (SG-Ready)", "wp_sg_aktiv", "Wärmepumpe per SG-Ready steuern (Kontakte unter Sensoren zuordnen)", "", 1, "bool"],
  ["Wärmepumpe (SG-Ready)", "wp_vorrang", "PV-Überschuss zuerst für", "", 0, "sel", [["auto", "Automatisch – was mehr bringt"], ["wp", "Wärmepumpe"], ["miner", "Miner"]]],
  ["Wärmepumpe (SG-Ready)", "wp_sg_ab_w", "Wärmepumpe anregen ab Überschuss", "W", 100],
  ["Wärmepumpe (SG-Ready)", "wp_puffer_max", "Nicht mehr anregen ab Puffer", "°C", 1],
  ["Wärmepumpe (SG-Ready)", "wp_halte_min", "Mindestens so lange halten", "min", 1],
  ["Wärmepumpe (SG-Ready)", "wp_sg_p14a", "Bei §14a-Signal sperren (SG 1)", "", 1, "bool"],
  ["Solarthermie", "st_platz_k", "Vormittags Platz im Puffer lassen (Abschalttemperatur senken um)", "K", 1],
  ["Solarthermie", "st_platz_bis", "… bis", "Uhr", 1],
  ["Solarthermie", "st_prognose_kwh", "… wenn die PV-Prognose für heute mindestens", "kWh", 1],
  ["Frostschutz", "frost_aktiv", "Frostschutz für den Notkühler-Kreis", "", 1, "bool"],
  ["Frostschutz", "frost_temp", "Aktiv ab Außentemperatur unter", "°C", 0.5],
  ["Frostschutz", "frost_intervall_min", "Pumpe kurz einschalten alle", "min", 5],
  ["Frostschutz", "frost_lauf_min", "Laufzeit je Durchgang", "min", 1],
  ["Räume", "r_korrektur", "Thermostat mit Raumsensor nachführen (Heizkörper-Fühler messen oft zu viel)", "", 1, "bool"],
  ["Räume", "r_vorheizen", "Rechtzeitig vorheizen (gelernte Aufheizzeit)", "", 1, "bool"],
  ["Räume", "r_vorheiz_max_h", "Höchstens so früh beginnen", "h", 0.5],
  ["Räume", "r_fenster_temp", "Fenster offen: Thermostate des Raums auf", "°C", 0.5],
  ["Räume", "r_fenster_verz_s", "Erst reagieren, wenn das Fenster so lange offen ist", "s", 5],
  ["Räume", "r_boost_temp", "Boost-Temperatur", "°C", 0.5],
  ["Räume", "r_boost_min", "Boost-Dauer (Standard)", "min", 5],
  ["Räume", "r_spar_aktiv", "Puffer-Sparbetrieb: alle Räume absenken, wenn der Puffer zu kalt ist", "", 1, "bool"],
  ["Räume", "r_spar_unter", "Absenken, wenn Puffer oben unter", "°C", 1],
  ["Räume", "r_spar_hyst", "Zeitplan wieder ab Puffer + ", "K", 1],
  ["Räume", "r_spar_temp", "Spartemperatur für alle Räume", "°C", 0.5],
  ["Räume", "r_voll_aktiv", "Puffer-voll-Betrieb: alle Räume wärmer, wenn der Puffer voll ist", "", 1, "bool"],
  ["Räume", "r_voll_pct", "Puffer gilt als voll ab", "%", 1],
  ["Räume", "r_voll_hyst", "Zurück zum Zeitplan, wenn er so viel darunter fällt", "%", 1],
  ["Räume", "r_voll_temp", "Temperatur für alle Räume bei vollem Puffer", "°C", 0.5],
  ["Räume", "r_voll_nur_tag", "Nur tagsüber (06–22 Uhr)", "", 1, "bool"],
  ["Räume", "r_abwesend_temp", "Temperatur bei Abwesenheit", "°C", 0.5],
  ["Raumklima", "klima_push", "Push „lüften“ bei hoher Luftfeuchte, CO₂ oder Schimmelgefahr", "", 1, "bool"],
  ["Raumklima", "klima_rh_max", "Lüften ab Luftfeuchte", "%", 1],
  ["Raumklima", "klima_co2_max", "Lüften ab CO₂", "ppm", 50],
  ["Raumklima", "klima_frsi", "Dämmung der Außenwände (0,7 = Altbau/Mindestschutz, 0,8 = gut, 0,9 = Neubau)", "", 0.05],
  ["Funktionen", "f_fahrplan", "📅 Fahrplan", "", 1, "bool"],
  ["Funktionen", "f_anlage", "🏠 Anlage (Anlagenbild)", "", 1, "bool"],
  ["Funktionen", "f_hand", "🖐 Handbetrieb", "", 1, "bool"],
  ["Funktionen", "hat_miner", "⛏️ Ich habe einen Bitcoin-Miner (aus = nur Heizung, Räume & Hauszentrale)", "", 1, "bool"],
  ["Funktionen", "f_heizopt", "🔧 Heizung optimieren (Vorlauf, Abgleich, Wärmepumpe, Steckbrief)", "", 1, "bool"],
  ["Funktionen", "f_haus", "🛋️ Zuhause: Räume, Licht & Geräte, Anwesenheit", "", 1, "bool"],
  ["Funktionen", "f_sicherheit", "📹 Überwachung: Kameras, Scharf/Unscharf, Alarm", "", 1, "bool"],
  ["Funktionen", "f_raeume", "🌡️ Räume & Thermostate", "", 1, "bool"],
  ["Funktionen", "f_zuhause", "⛅ Wetter & Müll", "", 1, "bool"],
  ["Funktionen", "f_haushalt", "🏡 Haushalt (Geräte, Zähler, Öl & Holz, Wartung, Urlaub)", "", 1, "bool"],
  ["Funktionen", "f_solar", "☀️ Solar & Energiemanager", "", 1, "bool"],
  ["Funktionen", "f_mining", "⛏️ Mining (kleine Miner, Spardose, Abzeichen)", "", 1, "bool"],
  ["Funktionen", "f_auswertung", "📊 Auswertung", "", 1, "bool"],
  ["Funktionen", "f_labor", "🧪 Miner-Labor", "", 1, "bool"],
  ["Negative Strompreise", "neg_aktiv", "Bei negativem Strompreis alles hochfahren (Miner, Heizstab, Speicher, Wallbox)", "", 1, "bool"],
  ["Negative Strompreise", "neg_schwelle_ct", "Ab Strompreis (inkl. Aufschlag) von höchstens", "ct/kWh", 0.5],
  ["Negative Strompreise", "neg_push", "Push bei negativem Strompreis", "", 1, "bool"],
  ["Negative Strompreise", "neg_netz_laden", "Hausspeicher dann aus dem Netz voll laden", "", 1, "bool"],
  ["Negative Strompreise", "neg_abregeln", "Einspeisung abregeln über (number.… auf 0 W, switch.… an oder button.…; leer = nicht)", "", 1, "text"],
  ["Aufstellraum & Abwärme", "aufstell_ab", "Aufstellraum: Miner drosseln ab", "°C", 1],
  ["Aufstellraum & Abwärme", "aufstell_bis", "… auf Mindestleistung bei (3 K darüber aus)", "°C", 1],
  ["Aufstellraum & Abwärme", "aufstell_frost", "Push bei Frostgefahr unter", "°C", 1],
  ["Aufstellraum & Abwärme", "klappe_aktiv", "Abwärme-Klappe steuern (Luftkühlung: Winter ins Haus, Sommer nach draußen)", "", 1, "bool"],
  ["Aufstellraum & Abwärme", "klappe_raum_soll", "Ins Haus, solange der Raum kälter ist als", "°C", 0.5],
  ["Aufstellraum & Abwärme", "klappe_aussen_max", "Nur bis Außentemperatur", "°C", 1],
  ["Aufstellraum & Abwärme", "klappe_min_min", "Frühestens umschalten nach", "min", 1],
  ["Sommer & Winter", "saison_auto", "Sommer- und Winterbetrieb automatisch umschalten", "", 1, "bool"],
  ["Sommer & Winter", "heizgrenze", "Heizgrenze (Ø Außentemperatur der letzten Tage)", "°C", 0.5],
  ["Sommer & Winter", "saison_sommer", "Im Sommer", "", 0, "sel", [["kuehler", "Kühlerbetrieb (Abwärme über Notkühler)"], ["ueberschuss", "Überschuss-Mining"]]],
  ["Abzeichen & Ziele", "abzeichen_aktiv", "Abzeichen sammeln (Push beim Erreichen)", "", 1, "bool"],
  ["Abzeichen & Ziele", "ziel_sats_woche", "Wochenziel (0 = aus)", "sats", 1000],
  ["Oberfläche", "ansicht", "Oberfläche", "", 0, "sel", [["auto", "Automatisch (bei Überschuss-Mining vereinfacht)"], ["mining", "Einfach – nur Mining & Solar"], ["voll", "Komplett – mit Heizung, Anlage, Räumen"]]],
  ["Tagesbericht", "bericht_aktiv", "Tagesbericht am Abend per Push", "", 1, "bool"],
  ["Tagesbericht", "bericht_uhr", "Uhrzeit (Stunde)", "Uhr", 1],
  ["Tagesbericht", "bericht_min", "Minute", "min", 5],
  ["Fühler-Check & Updates", "fuehler_check", "Fühler prüfen (vertauscht, eingefroren, nicht erreichbar, falsche Einheit)", "", 1, "bool"],
  ["Fühler-Check & Updates", "fuehler_push", "Push bei Fühler-Problemen", "", 1, "bool"],
  ["Fühler-Check & Updates", "fuehler_frier_h", "Als eingefroren melden nach", "h", 1],
  ["Fühler-Check & Updates", "fuehler_weg_min", "Als nicht erreichbar melden nach", "min", 5],
  ["Fühler-Check & Updates", "update_check", "Nach neuen Versionen suchen", "", 1, "bool"],
  ["Urlaub", "urlaub_ww", "Warmwasser im Urlaub (0 = aus)", "°C", 1],
  ["Urlaub", "urlaub_lichter", "Anwesenheit simulieren mit diesen Lichtern (mit Komma)", "", 0, "text"],
  ["Urlaub", "urlaub_sim_bis", "Simulation abends bis", "Uhr", 1],
  ["Urlaub", "urlaub_bericht", "Im Urlaub täglich den Tagesbericht schicken", "", 1, "bool"],
  ["Haushalt", "stromfresser_aktiv", "Stromfresser-Finder: Grundlast und Geräte in der Nacht (1–5 Uhr) messen", "", 1, "bool"],
  ["Haushalt", "stromfresser_push", "Push, wenn die Grundlast deutlich steigt", "", 1, "bool"],
  ["Haushalt", "woche_anzeige", "Prognose für 7 Tage in der Übersicht", "", 0, "sel", [["beides", "Solar und Wärme"], ["solar", "Nur Solar"], ["aus", "Aus"]]],
  ["Haushalt", "heiz_durchfluss_lh", "Nenn-Durchfluss Heizkreis ohne Sensor (0 = keine Wärmemessung)", "l/h", 10],
  ["Haushalt", "oel_tank_l", "Öltank Größe (0 = nicht verwalten)", "l", 100],
  ["Haushalt", "oel_warn_pct", "Push, wenn der Öltank unter … fällt", "%", 1],
  ["Haushalt", "briefing_push", "☀️ Morgen-Briefing als Push (Wetter, Sonne, günstige Stunden, To-dos)", "", 1, "bool"],
  ["Haushalt", "briefing_uhr", "Morgen-Briefing um", "Uhr", 1],
  ["Haushalt", "oel_bestell_tage", "🛒 Bestell-Erinnerung: so viele Tage vor der Reserve (Lieferzeit)", "Tage", 1],
  ["Haushalt", "oel_bestell_l", "Reserve, die immer im Tank bleiben soll (0 = Warngrenze)", "l", 50],
  ["Haushalt", "oel_mess_stunde", "📡 Füllstand-Sensor: Tageswert um", "Uhr", 1],
  ["Haushalt", "oel_sensor_offset_cm", "📡 Ultraschall sitzt über der Tankoberkante", "cm", 0.5],
  ["Haushalt", "holz_aktiv", "Holzvorrat verwalten", "", 1, "bool"],
  ["Haushalt", "holz_kwh_ster", "Nutzbare Wärme je Ster Holz", "kWh", 50],
  ["Haushalt", "wartung_push", "Push für fällige Wartungen", "", 1, "bool"],
  ["Räume", "hk_auto", "Puffer-Soll im Fahrplan nach gelernter Heizkurve (Vorlauf + 3 K)", "", 1, "bool"],
  ["Wetter & Müll", "wetter_push", "Push bei Unwetterwarnung (DWD)", "", 1, "bool"],
  ["Wetter & Müll", "muell_push", "Müll-Erinnerung am Vorabend", "", 1, "bool"],
  ["Wetter & Müll", "muell_push_uhr", "Erinnerung um", "Uhr", 1],
  ["Wetter & Müll", "wetter_aktion_ab", "Tipps & Aktionen bei Wetterwarnung ab", "", 0, "sel", [["minor", "jeder Wetterwarnung"], ["moderate", "markanter Warnung (empfohlen)"], ["severe", "Unwetterwarnung"], ["extreme", "nur extremem Unwetter"]]],
  ["Wetter & Müll", "wetter_sturm_hoch", "Bei Sturm hochfahren (cover.…, mit Komma – Raffstores, Jalousien)", "", 1, "text"],
  ["Wetter & Müll", "wetter_hitze_zu", "Bei Hitze tagsüber schließen (cover.…, mit Komma)", "", 1, "text"],
  ["Wetter & Müll", "muell_ical", "iCal-Link der Gemeinde (optional)", "", 1, "text"],
  ["Wetter & Müll", "muell_kalender", "Kalender-Entitäten (leer = Waste Collection Schedule automatisch)", "", 1, "text"],
  ["Sats-Spardose", "spar_adressen", "Bitcoin-Adresse(n) für die Spardose (Komma)", "", 1, "text"],
  ["Sats-Spardose", "spar_ziel_sats", "Sparziel", "sats", 10000],
  ["Sats-Spardose", "spar_push", "Push bei neuen Sats", "", 1, "bool"],
  ["Handbetrieb & Pumpen", "hand_zurueck_h", "Handbetrieb automatisch beenden nach (0 = nie)", "h", 0.5],
  ["Handbetrieb & Pumpen", "pumpe_wartung_h", "Wartungshinweis je Pumpe nach (0 = aus)", "h", 100],
  ["Handbetrieb & Pumpen", "pumpe_takt_max", "Push, wenn eine Pumpe öfter anspringt als (0 = aus)", "× am Tag", 1],
  ["Miner-Labor", "eco_w", "Leistung im Eco-Profil je Miner (0 = Sweet Spot)", "W", 50],
  ["Miner-Labor", "wache_aktiv", "Wächter: Strom ohne Hashrate erkennen", "", 1, "bool"],
  ["Miner-Labor", "wache_min", "Wächter greift ein nach", "min", 1],
  ["Miner-Labor", "wache_neustart", "Hängenden Miner automatisch neu starten (höchstens 3× in 24 h)", "", 1, "bool"],
  ["Miner-Labor", "miner_ips", "IP-Adressen der Miner für Neustart per hass-miner (Komma-getrennt, optional)", "", 1, "text"],
  ["Miner-Labor", "push_board", "Push, wenn ein Hashboard schwächelt", "", 1, "bool"],
  ["Miner-Labor", "push_erfolge", "Push bei neuen Erfolgen", "", 1, "bool"],
  ["Hausspeicher", "speicher_prio", "Hausspeicher zuerst laden", "", 1, "bool"],
  ["Hausspeicher", "speicher_min_soc", "Miner erst ab Ladestand", "%", 1],
  ["Hausspeicher", "speicher_hyst", "Wieder aus, wenn so weit darunter", "%", 1],
  ["Hausspeicher", "speicher_umleiten", "Ladeleistung über dem Mindest-Ladestand darf an den Miner", "", 1, "bool"],
  ["Hausspeicher", "speicher_vorzeichen", "Speicher 1: Sensor zeigt Laden negativ (positiv = Abgabe ins Haus)", "", 1, "bool"],
  ["Hausspeicher", "speicher2_vorzeichen", "Speicher 2: Sensor zeigt Laden negativ (positiv = Abgabe ins Haus)", "", 1, "bool"],
  ["Hausspeicher", "speicher3_vorzeichen", "Speicher 3: Sensor zeigt Laden negativ (positiv = Abgabe ins Haus)", "", 1, "bool"],
  ["Hausspeicher", "speicher4_vorzeichen", "Speicher 4: Sensor zeigt Laden negativ (positiv = Abgabe ins Haus)", "", 1, "bool"],
  ["Hausspeicher", "speicher5_vorzeichen", "Speicher 5: Sensor zeigt Laden negativ (positiv = Abgabe ins Haus)", "", 1, "bool"],
  ["Stromausfall", "ausfall_aktiv", "Bei Stromausfall abschalten, was die Reserve leer zieht (Erkennung: Rolle „Netz ausgefallen“ oder „Netzspannung“)", "", 1, "bool"],
  ["Stromausfall", "ausfall_v", "Netz gilt als weg unter", "V", 5],
  ["Stromausfall", "ausfall_wp_sperren", "Wärmepumpe während des Ausfalls sperren", "", 1, "bool"],
  ["Stromausfall", "ausfall_abwerfen", "Diese Schalter ausschalten (Komma-getrennt, z. B. switch.sauna, switch.trockner) – danach wieder an", "", 0, "text"],
  ["Stromausfall", "ausfall_min_soc", "Rest im Speicher für die Restlaufzeit", "%", 1],
  ["Wärmetauscher", "wt_check", "Wärmetauscher-Check (Temperaturabstand, Leistung, Verschmutzung)", "", 1, "bool"],
  ["Wärmetauscher", "wt_warn_k", "Hinweis ab so viel mehr Temperaturabstand als im Neuzustand", "K", 0.5],
  ["Wärmetauscher", "wt_cp", "Wärmekapazität Kühlmittel (Wasser 4,18 · mit Glykol ≈ 3,8)", "kJ/kg·K", 0.01],
  ["Netzbezug", "netz_max_w", "Höchster Netzbezug des Hauses (0 = aus)", "W", 100],
  ["Kamin", "kamin_stoppt_miner", "Miner pausiert, solange der Kamin läuft (Automatik)", "", 1, "bool"],
  ["Kamin", "kamin_an_temp", "Kamin gilt als an ab Kesseltemperatur", "°C", 1],
  ["Kamin", "kamin_assist", "Kamin-Assistent: Abbrand erkennen und Nachlegen empfehlen", "", 1, "bool"],
  ["Kamin", "kamin_assist_push", "Push „jetzt nachlegen“ / „Puffer voll, nicht mehr nachlegen“", "", 1, "bool"],
  ["Kamin", "kamin_nachlegen_k", "Abbrand, wenn die Kesseltemperatur so weit unter der Spitze liegt", "K", 1],
  ["Kamin", "kamin_voll_pct", "Nicht mehr nachlegen ab Puffer-Füllstand", "%", 1],
  ["Kamin", "kamin_tipp", "Push-Tipp, wenn der Puffer heute Abend leer wird", "", 1, "bool"],
  ["Kamin", "kamin_tipp_uhr", "Tipp prüfen ab", "Uhr", 1],
  ["Kamin", "kamin_tipp_bis", "Tipp, wenn der Puffer vor … leer ist", "Uhr", 1],
  ["Regelung & Pumpen-Ablauf", "regel_intervall_min", "Leistung anpassen alle (Automatik)", "min", 1],
  ["Regelung & Pumpen-Ablauf", "pumpen_vorlauf_s", "Pumpen laufen vor dem Miner-Start", "s", 5],
  ["Regelung & Pumpen-Ablauf", "pumpen_nachlauf_s", "Pumpen laufen nach dem Stopp nach", "s", 10],
  ["Regelung & Pumpen-Ablauf", "pumpe2_mit", "Wärmetauscher-Pumpe im Pufferbetrieb mit dem Miner starten", "", 1, "bool"],
  ["Regelung & Pumpen-Ablauf", "pumpe2_aus", "Wärmetauscher-Pumpe nach dem Nachlauf ausschalten", "", 1, "bool"],
  ["Regelung & Pumpen-Ablauf", "pumpen_gleichzeitig", "Beide Pumpen gleichzeitig starten", "", 1, "bool"],
  ["Regelung & Pumpen-Ablauf", "pumpen_abstand_s", "Abstand zwischen den Pumpen (wenn nacheinander)", "s", 1],
  ["Warmwasser", "ww_aktiv", "Warmwasser-Vorrang aktiv", "", 1, "bool"],
  ["Warmwasser", "ww_hyst", "Ladung startet so weit unter Soll", "K", 1],
  ["Warmwasser", "ww_max", "Sicherheitsgrenze Warmwasser", "°C", 1],
  ["Warmwasser", "ww_hyg_aktiv", "Hygiene: regelmäßig auf Legionellen-Temperatur aufheizen", "", 1, "bool"],
  ["Warmwasser", "ww_hyg_temp", "Hygiene-Temperatur (Sicherheitsgrenze muss höher sein)", "°C", 1],
  ["Warmwasser", "ww_hyg_tage", "Alle … Tage", "Tage", 1],
  ["Warmwasser", "ww_hyg_min", "Temperatur so lange halten", "min", 5],
  ["Warmwasser", "ww_hyg_ab", "Frühestens ab", "Uhr", 1],
  ["Warmwasser", "ww_hyg_bis", "Spätestens bis", "Uhr", 1],
  ["Warmwasser", "ww_hyg_nur_sonne", "Nur mit Sonnenstrom (sonst spätestens 3 h vor Ende auch mit Netzstrom)", "", 1, "bool"],
  ["Warmwasser", "ww_liter", "Speichergröße", "l", 10],
  ["Tagesplan aus der Prognose", "pv_platz_aktiv", "Abends Platz im Puffer für den Sonnenstrom von morgen lassen", "", 1, "bool"],
  ["Tagesplan aus der Prognose", "pv_platz_ab", "Ab dieser Uhrzeit (bis 11 Uhr am Folgetag)", "Uhr", 1],
  ["Tagesplan aus der Prognose", "pv_platz_max_k", "Abschaltgrenze höchstens senken um", "K", 1],
  ["Vorheizen nach Wetter", "vorheiz_aktiv", "Vorheizen aktiv", "", 1, "bool"],
  ["Vorheizen nach Wetter", "vorheiz_temp", "Wenn die Nacht kälter wird als", "°C", 1],
  ["Vorheizen nach Wetter", "vorheiz_pv", "Oder PV-Prognose morgen unter", "kWh", 1],
  ["Vorheizen nach Wetter", "vorheiz_plus", "Abschaltgrenze dann anheben um", "K", 1],
  ["Preise", "tarif_art", "Stromtarif", "", 0, "sel", [["fest", "Festpreis"], ["dynamisch", "Dynamisch (Strombörse – Tibber, aWATTar, Nord Pool …)"]]],
  ["Preise", "tarif_netto", "Preis-Sensor liefert reinen Börsenpreis (ohne Netzentgelt & Steuern)", "", 1, "bool"],
  ["Preise", "tarif_aufschlag_ct", "Aufschlag auf den Börsenpreis (brutto)", "ct/kWh", 0.1],
  ["Preise", "strompreis", "Strompreis Netz", "€/kWh", 0.01],
  ["Preise", "einspeiseverguetung", "Einspeisevergütung", "€/kWh", 0.01],
  ["Preise", "oelpreis", "Heizölpreis", "€/l", 0.01],
  ["Preise", "oel_kwh_liter", "Heizwert Öl", "kWh/l", 0.1],
  ["Preise", "kesselwirkungsgrad", "Wirkungsgrad Ölkessel", "%", 1],
  ["Preise", "gaspreis", "Gaspreis", "€/kWh", 0.005],
  ["Preise", "gas_wirkungsgrad", "Wirkungsgrad Gaskessel", "%", 1],
  ["Preise", "gas_kwh_m3", "Brennwert Gas", "kWh/m³", 0.1],
  ["Preise", "wp_strompreis", "Strompreis Wärmepumpe (WP-Tarif)", "€/kWh", 0.01],
  ["Preise", "wp_jaz", "Jahresarbeitszahl der Wärmepumpe (JAZ)", "", 0.1],
  ["Preise", "pelletpreis", "Pelletpreis", "€/kg", 0.01],
  ["Preise", "pellet_kwh_kg", "Heizwert Pellets", "kWh/kg", 0.1],
  ["Preise", "pellet_wirkungsgrad", "Wirkungsgrad Pelletkessel", "%", 1],
  ["Preise", "fw_preis", "Fernwärme Arbeitspreis", "€/kWh", 0.005],
  ["Preise", "holzpreis_rm", "Holzpreis", "€/rm", 1],
  ["Preise", "holz_kwh_rm", "Heizwert Holz", "kWh/rm", 50],
  ["Preise", "kamin_wirkungsgrad", "Wirkungsgrad Kamin", "%", 1],
  ["Anlage", "beobachten", "👁️ Nur beobachten – alles rechnen, nichts schalten (für die ersten Tage)", "", 1, "bool"],
  ["Anlage", "netz_negativ", "Netzsensor: Überschuss/Einspeisung ist negativ", "", 1, "bool"],
  ["Anlage", "ki_lernen", "🧠 Strategie lernt mit (Überschuss-Korrektur und Vorliebe Miner/Wärmepumpe aus jedem Tag)", "", 1, "bool"],
  ["Anlage", "notbetrieb", "🛟 Notbetrieb: fällt ein Sensor aus, mit sicherer Ersatzregel weiterlaufen (statt abschalten)", "", 1, "bool"],
  ["Anlage", "saison_assistent", "🍂 Saison-Assistent: zu Beginn und Ende der Heizsaison Umstellungen vorschlagen", "", 1, "bool"],
  ["Kessel / Brenner (Schätzung über Stromaufnahme)", "oel_watt_an", "Stromaufnahme, wenn der Brenner läuft", "W", 5],
  ["Kessel / Brenner (Schätzung über Stromaufnahme)", "oel_watt_aus", "Stromaufnahme im Stillstand", "W", 1],
  ["Kessel / Brenner (Schätzung über Stromaufnahme)", "oel_duese_lh", "Öldurchsatz der Düse", "l/h", 0.05],
  ["Kessel / Brenner (Schätzung über Stromaufnahme)", "gas_leistung_kw", "Wärmeleistung, wenn Brenner bzw. Wärmepumpe läuft", "kW", 0.5],
  ["Leistung nach Temperatur", "drossel_aktiv", "Leistung vor der Grenze stufenlos zurücknehmen", "", 1, "bool"],
  ["Leistung nach Temperatur", "drossel_quelle", "Maßgebliche Temperatur", "", 0, "sel", [["wasser", "Miner-Wasser (wärmster Fühler)"], ["puffer", "Puffer unten / Rücklauf"]]],
  ["Leistung nach Temperatur", "drossel_ab", "Drosseln ab", "°C", 1],
  ["Leistung nach Temperatur", "drossel_bis", "Nur noch Mindestleistung bei", "°C", 1],
  ["§14a EnWG (Netzbetreiber)", "p14a_aktiv", "Steuersignal des Netzbetreibers befolgen", "", 1, "bool"],
  ["§14a EnWG (Netzbetreiber)", "p14a_limit_w", "Höchstleistung aller Miner, solange gedimmt", "W", 100],
  ["§14a EnWG (Netzbetreiber)", "p14a_invert", "Signal umgekehrt (aus = gedimmt)", "", 1, "bool"],
  ["§14a EnWG (Netzbetreiber)", "p14a_pauschale", "Rabatt Modul 1 (Pauschale je Jahr)", "€", 1],
  ["§14a EnWG (Netzbetreiber)", "p14a_rabatt_ct", "Rabatt Modul 2 (je kWh Netzstrom)", "ct", 0.1],
  ["Puffer", "puffer_liter", "Puffervolumen gesamt", "l", 50],
  ["Puffer", "puffer_min_nutz", "Puffer oben mindestens (darunter gilt er als leer)", "°C", 1],
  ["Puffer", "puffer_min_unten", "Puffer unten mindestens", "°C", 1],
  ["Anlage", "wasseranteil", "Anteil Miner-Wärme ins Wasser", "%", 1],
  ["Anlage", "grundlast_w", "Hausverbrauch tagsüber", "W", 50],
  ["Anlage", "ventil_invert", "Ventil umgekehrt (auf/an = Puffer im System)", "", 1, "bool"],
  ["Anlage", "backup_auto", "Vor jedem Update automatisch sichern", "", 1, "bool"],
  ["Anlage", "backup_nacht", "Jede Nacht automatisch sichern (mit allem Gelernten, die letzten 14 Nächte)", "", 1, "bool"],
  ["Gesundheit", "waechter_aktiv", "Miner-Wächter: Hashrate, Shares und Pool überwachen", "", 1, "bool"],
  ["Gesundheit", "waechter_push", "Push bei Auffälligkeiten", "", 1, "bool"],
  ["Gesundheit", "waechter_pct", "Melden, wenn die Hashrate unter … % der erwarteten liegt", "%", 1],
  ["Gesundheit", "waechter_min", "… und zwar so lange", "min", 1],
  ["Gesundheit", "waechter_shares_min", "Kleine Miner: melden, wenn so lange kein Share angenommen wurde", "min", 5],
  ["Gesundheit", "chip_max", "Temperaturgrenze Miner", "°C", 1],
  ["Überschuss-Mining", "ueb_vergleich", "Nur minen, wenn Bitcoin je kWh mehr bringt als die Einspeisevergütung", "", 1, "bool"],
  ["Überschuss-Mining", "ueb_mittel_min", "PV-Überschuss mitteln über", "min", 1],
  ["Überschuss-Mining", "ueb_intervall_min", "Leistung anpassen alle", "min", 0.5],
  ["Überschuss-Mining", "ueb_pause_min", "Nach einem Stopp frühestens wieder starten nach", "min", 1],
  ["Überschuss-Mining", "ueb_stufe_hyst_w", "Reserve, bevor ein Miner abgeschaltet wird (Stufung)", "W", 50],
  ["Überschuss-Mining", "luft_max_temp", "Luftgekühlt: Notaus ab Board-Temperatur", "°C", 1],
  ["Überschuss-Mining", "ueb_akku_prognose", "Akku später laden, wenn die PV-Prognose ihn heute sicher noch füllt", "", 1, "bool"],
  ["Überschuss-Mining", "ueb_wolken", "Bei Wolken stabile Leistung halten statt Hoch und Runter", "", 1, "bool"],
  ["Einspeisegrenze", "einspeise_art", "Einspeisegrenze der PV-Anlage", "", 0, "sel", [["keine", "Keine"], ["prozent", "In % der Anlage (z. B. 60 % / 70 %)"], ["watt", "Feste Grenze in Watt"], ["null", "Nulleinspeisung"]]],
  ["Einspeisegrenze", "einspeise_pct", "Grenze in % der Anlagenleistung", "%", 1],
  ["Einspeisegrenze", "einspeise_limit_w", "Grenze in Watt", "W", 100],
  ["Einspeisegrenze", "ueb_probe_w", "An der Grenze herantasten mit", "W/min", 50],
  ["Leise-Modus", "leise_aktiv", "Leise-Modus: Leistung zu festen Zeiten begrenzen", "", 1, "bool"],
  ["Leise-Modus", "leise_von", "Leise von", "Uhr", 1],
  ["Leise-Modus", "leise_bis", "Leise bis", "Uhr", 1],
  ["Leise-Modus", "leise_w", "Höchstens je Miner", "W", 100],
  ["Pool", "pool_token", "Braiins-Pool-Zugangstoken (nur Lesen – für Pool-Vergleich und Steuer-Liste)", "", 0, "text"],
  ["Gesundheit", "spreizung_max", "Spreizung höchstens", "K", 0.5],
  ["Gesundheit", "wartung_intervall_h", "Wartung alle", "h", 50],
  ["Investition", "invest_s21", "Miner (Kaufpreis)", "€", 10],
  ["Investition", "invest_kuehler", "Kühler", "€", 10],
  ["Investition", "invest_rohre", "Rohre, Pumpe, Ausgleichsbehälter", "€", 10],
  ["Investition", "invest_steuerung", "Steuerungszubehör", "€", 10],
  ["Investition", "invest_display", "Display", "€", 5],
  ["Investition", "invest_sonstiges", "Sonstiges", "€", 10],
  ["Investition", "inbetriebnahme", "Inbetriebnahme", "", 1, "date"],
  ["Push-Nachrichten", "notify_dienst", "Handy / Dienst", "", 1, "notify"],
  ["Push-Nachrichten", "brief_woche", "Wochenbrief sonntags 18 Uhr (gespart, Sonne, Netz, Autarkie)", "", 1, "bool"],
  ["Push-Nachrichten", "brief_monat", "Monatsbrief am 1. um 9 Uhr", "", 1, "bool"],
  ["Push-Nachrichten", "dusche_push_unter", "Push, wenn weniger warme Duschen übrig sind als (0 = aus)", "", 1],
  ["Warmwasser & Duschen", "ww_liter", "Liter Warmwasser-/Pufferspeicher für den Duschen-Zähler (0 = Puffer-Liter)", "l", 10],
  ["Warmwasser & Duschen", "dusche_liter", "Liter je Dusche (bei 38 °C)", "l", 5],
  ["Warmwasser & Duschen", "dusche_min_t", "Wasser zählt als warm ab", "°C", 1],
  ["Sensor-Wächter", "sw_aktiv", "Eingefrorene Sensoren erkennen (Wert ändert sich nicht mehr)", "", 1, "bool"],
  ["Sensor-Wächter", "sw_strom_h", "Netz/PV/Haus gelten als eingefroren nach", "h", 0.5],
  ["Sensor-Wächter", "sw_temp_min", "Wasser am Miner gilt als eingefroren nach (Miner läuft)", "min", 5],
  ["Sensor-Wächter", "sw_stop", "Dann Miner zur Sicherheit abschalten (Notaus)", "", 1, "bool"],
  ["Öl & Wärmepumpe", "ow_aktiv", "Öl & Wärmepumpe nach Puffer Mitte regeln (Sollwerte im Dashboard / 🔥 Öl & WP)", "", 1, "bool"],
  ["Öl & Wärmepumpe", "ow_aussen_kalt", "Darunter hält die Wärmepumpe den Puffer nicht allein (Öl darf helfen)", "°C", 0.5],
  ["Öl & Wärmepumpe", "ow_fall_k", "Öl darf helfen, wenn Puffer Mitte trotz laufender Wärmepumpe in 30 min so stark fällt", "K", 0.1],
  ["Hausverstand", "hv_aktiv", "Gemeinsamen 48-Stunden-Plan rechnen (Speicher, Miner, Wärmepumpe, Puffer)", "", 1, "bool"],
  ["Hausverstand", "hv_steuern", "Hausverstand steuert Speicher und Miner (aus = nur Vergleich)", "", 1, "bool"],
  ["Hausverstand", "hv_mining", "Mining-Ertrag als Einnahme mitrechnen (sonst zählt nur die Wärme)", "", 1, "bool"],
  ["Hausverstand", "hv_jth_nenn", "Miner-Effizienz laut Hersteller (für den Vergleich)", "J/TH", 0.5],
  ["Hausverstand", "wohnflaeche", "Beheizte Wohnfläche (für den Heizwärme-Vergleich, 0 = unbekannt)", "m²", 1],
  ["Push-Nachrichten", "push_notaus", "Bei Notaus", "", 1, "bool"],
  ["Push-Nachrichten", "jahresbericht_push", "Jahresbericht Anfang Januar", "", 1, "bool"],
  ["Push-Nachrichten", "push_pumpe", "Wenn Kühlerpumpe nicht erreichbar", "", 1, "bool"],
  ["Push-Nachrichten", "push_offline", "Wenn Miner 5 min offline", "", 1, "bool"],
  ["Push-Nachrichten", "push_haehne", "Vorschlag: Hähne auf Kühler / Puffer umstellen", "", 1, "bool"],
];
const INVEST_KEYS = ["invest_s21", "invest_kuehler", "invest_rohre", "invest_steuerung", "invest_display", "invest_sonstiges"];
const BLOCK_REWARD = 3.125; // BTC pro Block seit April 2024 (ohne Gebühren)
const WH_PER_L_K = 1.163; // Wärmekapazität Wasser
const STATS_REFRESH_MS = 5 * 60 * 1000;
const YEAR_REFRESH_MS = 30 * 60 * 1000;
const MONTHS = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"];
const EVENTS_REFRESH_MS = 5 * 60 * 1000;

const NUMBER_ROLES = [
  ["min_watt", "Mindestleistung je Miner"],
  ["max_watt", "Maximalleistung je Miner"],
  ["puffer_aus", "Aus bei Puffer unten"],
  ["puffer_ein", "Wieder ein bei Puffer unten"],
  ["vorrang_unter", "Wärmevorrang unter (Puffer oben)"],
  ["vorrang_watt", "Leistung bei Wärmevorrang (gesamt)"],
  ["wasser_max", "Notaus Wassertemperatur"],
  ["prognose_schwelle", "Wärmevorrang aussetzen ab PV-Prognose"],
  ["ww_soll", "Warmwasser Soll"],
];
const NUMBER_DEFAULTS = { min_watt: 1000, max_watt: 3000, hand_watt: 2500, puffer_aus: 58, puffer_ein: 50, vorrang_unter: 45, vorrang_watt: 2000, wasser_max: 68, prognose_schwelle: 10, ww_soll: 50 };


const MODES = ["Nur PV-Überschuss", "PV + Wärmevorrang", "Nur Wärme"];
const MODE_ICONS = { "Nur PV-Überschuss": "☀️", "PV + Wärmevorrang": "⚖️", "Nur Wärme": "🔥" };

const HIST_HOURS = 24;
const HIST_REFRESH_MS = 5 * 60 * 1000;

/* ---------- Hilfsfunktionen ---------- */
let LOCALE = "de-DE";
const fmt = (v, d = 0) =>
  Number.isFinite(v) ? v.toLocaleString(LOCALE, { minimumFractionDigits: d, maximumFractionDigits: d }) : "–";

/* Vorlauf immer warm (Bernstein → Rot), Rücklauf immer blau (dunkel → hell) */
function _skala(t, stops) {
  if (!Number.isFinite(t)) return "#8a8f98";
  if (t <= stops[0][0]) return `rgb(${stops[0][1]})`;
  for (let i = 1; i < stops.length; i++) {
    const [t1, c1] = stops[i];
    const [t0, c0] = stops[i - 1];
    if (t <= t1) {
      const f = (t - t0) / (t1 - t0);
      return `rgb(${c0.map((c, k) => Math.round(c + (c1[k] - c) * f)).join(",")})`;
    }
  }
  return `rgb(${stops[stops.length - 1][1]})`;
}
function vlColor(t) {
  return _skala(t, [[30, [245, 166, 35]], [48, [240, 120, 45]], [65, [229, 70, 60]]]);
}
function rlColor(t) {
  return _skala(t, [[20, [36, 86, 196]], [35, [61, 123, 224]], [50, [120, 175, 245]]]);
}
function tempColor(t) {
  if (!Number.isFinite(t)) return "#8a8f98";
  // Blau (25 °C) -> Bernstein (45 °C) -> Rot (65 °C), ohne Grün
  const stops = [[25, [74, 144, 226]], [45, [245, 166, 35]], [65, [229, 83, 75]]];
  if (t <= stops[0][0]) return `rgb(${stops[0][1]})`;
  for (let i = 1; i < stops.length; i++) {
    const [t1, c1] = stops[i];
    const [t0, c0] = stops[i - 1];
    if (t <= t1) {
      const f = (t - t0) / (t1 - t0);
      return `rgb(${c0.map((c, k) => Math.round(c + (c1[k] - c) * f)).join(",")})`;
    }
  }
  return `rgb(${stops[stops.length - 1][1]})`;
}

/* Zahlen in Texten (für die Übersetzung): 2.410 · 0,218 · 12:30 · −5 */
const NUM_RE = /[−-]?\d+(?:[.,:]\d+)*/g;
function enNum(m) {
  if (LOCALE !== "de-DE" || m.includes(":")) return m;
  const groups = m.replace(/^[−-]/, "").split(/[.,]/);
  if (m.split(".").length > 2 && groups.slice(1).some((g) => g.length !== 3)) return m; /* Datum */
  return m.replace(/[.,]/g, (c) => (c === "." ? "," : "."));
}

function escapeHtml(s) {
  return String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

/* ---------- Panel ---------- */
class S21HeizungPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._built = false;
    this._cfg = {};
    this._dragging = {};
    this._hist = null;
    this._histAt = 0;
    this._histLoading = false;
    this._roles = null;
    this._cfgRequested = false;
    this._settings = { ...SETTINGS_DEFAULT };
    this._stats = null;
    this._statsAt = 0;
    this._statsLoading = false;
    this._btc = null;
    this._btcAt = 0;
    this._events = null;
    this._eventsAt = 0;
    this._eventsSig = "";
    this._bilanzTab = "today";
    this._recToday = null;
    this._recAll = null;
    this._yearAt = 0;
    this._modeHist = null;
    this._modeHistAt = 0;
    const n = new Date();
    this._calMonth = new Date(n.getFullYear(), n.getMonth(), 1);
    this._calDay = null;
    this._range = "24h";
    this._rangeData = {};
    this._mining = null;
    this._miningRange = "7d";
    this._anlage = null;
    let v = "overview";
    try {
      v = localStorage.getItem("s21_view") || "overview";
    } catch (e) {}
    this._view = v;
  }

  set panel(p) {
    this._panel = p;
    this._cfg = (p && p.config && p.config.entities) || {};
  }

  set narrow(n) {
    this._narrow = n;
    if (this._menu) this._menu.narrow = n;
  }

  set hass(h) {
    this._realHass = h;
    const owc = this.shadowRoot && this.shadowRoot.querySelector("hauszentrale-oelwp-card");
    if (owc && this._view === "oelwp") owc.hass = h;
    if (!this._lang) {
      let l = null;
      try {
        l = localStorage.getItem("s21_lang");
      } catch (e) {}
      const hl = ((h && h.language) || "de").toLowerCase().slice(0, 2);
      this._lang = l || (["de", "en", "fr", "nl", "es"].includes(hl) ? hl : "en");
    }
    if (this._demo) {
      if (this._menu) this._menu.hass = h;
      return;
    }
    this._setHass(h);
  }

  _setHass(h) {
    this._hass = h;
    if (!this._built) this._build();
    // Familienmitglieder ohne Admin-Rechte landen beim ersten Öffnen auf der einfachen Familienansicht
    if (!this._famGeprueft && h && h.user) {
      this._famGeprueft = true;
      let schon = null;
      try {
        schon = localStorage.getItem("s21_fam_start");
        if (!h.user.is_admin && !schon) localStorage.setItem("s21_fam_start", "1");
      } catch (e) {}
      if (!h.user.is_admin && !schon) setTimeout(() => this._setView("familie"), 0);
    }
    if (this._menu) this._menu.hass = this._realHass || h;
    if (!this._cfgRequested) this._loadConfig();
    if (!this._updTimer) {
      this._updTimer = setTimeout(() => {
        this._updTimer = null;
        this._update();
      }, 400);
    }
    this._maybeLoadHistory();
    this._maybeLoadStats();
    this._maybeLoadEvents();
    this._maybeLoadBtc();
    this._maybeLoadGewinn();
  }

  /* ----- Gewinn pro Stunde ----- */
  async _maybeLoadGewinn() {
    if (this._gwLoading || !this._roles || Date.now() - (this._gwAt || 0) < STATS_REFRESH_MS) return;
    this._gwLoading = true;
    this._gwAt = Date.now();
    try {
      const start = new Date();
      start.setMinutes(0, 0, 0);
      start.setHours(start.getHours() - 23);
      const ids = ["sensor.s21_heizung_ertrag", "sensor.s21_heizung_gewinn"];
      const r = await this._hass.callWS({ type: "recorder/statistics_during_period", start_time: start.toISOString(), statistic_ids: ids, period: "5minute", types: ["mean"] });
      const hours = [];
      for (let i = 0; i < 24; i++) hours.push({ t: start.getTime() + i * 3600e3, e: 0, g: 0, n: 0 });
      const add = (id, key) =>
        ((r && r[id]) || []).forEach((p) => {
          const t = this._ts(p.start);
          const i = Math.floor((t - start.getTime()) / 3600e3);
          if (i >= 0 && i < 24 && Number.isFinite(p.mean)) {
            hours[i][key] += p.mean / 12; // 5-min-Mittel in €/h -> € in 5 min
            if (key === "e") hours[i].n++;
          }
        });
      add(ids[0], "e");
      add(ids[1], "g");
      this._gw = { start: start.getTime(), hours };
    } catch (e) {
      console.warn("Hauszentrale: Gewinn-Statistik nicht verfügbar", e);
    }
    this._gwLoading = false;
    this._renderGewinn();
  }

  _renderGewinn() {
    if (!this.$ || !this.$("gw-chart")) return;
    const eur = (v, d = 2) => (Number.isFinite(v) ? `${v < 0 ? "−" : ""}${fmt(Math.abs(v), d)} €` : "–");
    const se = this._hass && this._hass.states["sensor.s21_heizung_ertrag"];
    const sg = this._hass && this._hass.states["sensor.s21_heizung_gewinn"];
    const a = (se && se.attributes) || {};
    const ve = se ? parseFloat(se.state) : NaN;
    const vg = sg ? parseFloat(sg.state) : NaN;
    this._set("gw-ertrag", Number.isFinite(ve) ? `${eur(ve, 3)}/h` : "–");
    this._set("gw-ertrag-src", Number.isFinite(ve) ? `${fmt(a.sats_h, 0)} sats/h · ${fmt(a.hashrate_ths, 1)} TH/s` : se ? "warte auf Bitcoin-Daten" : "Sensor fehlt – Integration aktualisieren");
    this._set("gw-gewinn", Number.isFinite(vg) ? `${eur(vg, 3)}/h` : "–");
    this.$("gw-gewinn").className = Number.isFinite(vg) ? (vg >= 0 ? "pos" : "neg") : "";
    this._set("gw-gewinn-src", Number.isFinite(a.netzanteil_w) ? `${fmt(a.netzanteil_w)} W aus dem Netz (${eur(a.stromkosten_h, 3)}/h) · ${fmt(a.pv_anteil_w)} W PV` : "");
    this._set("gw-kurs", a.btc_kurs ? `1 BTC = ${fmt(a.btc_kurs)} € · Pool-Gebühr ${fmt(this._settings.pool_gebuehr, 1)} %` : "");
    const g = this._gw;
    const box = this.$("gw-chart");
    if (!g) return;
    const mid = new Date();
    mid.setHours(0, 0, 0, 0);
    const today = g.hours.filter((h) => h.t >= mid.getTime());
    const sumE = today.reduce((x, h) => x + h.e, 0);
    const sumG = today.reduce((x, h) => x + h.g, 0);
    this._set("gw-heute-e", eur(sumE));
    this._set("gw-heute-g", eur(sumG));
    this.$("gw-heute-g").className = sumG >= 0 ? "pos" : "neg";
    const sig = JSON.stringify(g.hours.map((h) => [Math.round(h.e * 1e4), Math.round(h.g * 1e4)]));
    if (sig === this._gwSig) return;
    this._gwSig = sig;
    if (!g.hours.some((h) => h.n)) {
      box.innerHTML = `<p class="dim">Noch keine Stundenwerte – die ersten erscheinen nach etwa einer Stunde Mining.</p>`;
      return;
    }
    const W = Math.round(Math.max(480, Math.min(1200, box.clientWidth || 1200))), H = Math.round(W > 700 ? 220 : 200), P = { l: 52, r: 8, t: 10, b: 24 };
    let lo = 0, hi = 0;
    g.hours.forEach((h) => ((lo = Math.min(lo, h.e, h.g)), (hi = Math.max(hi, h.e, h.g))));
    if (hi - lo < 0.01) hi = lo + 0.01;
    const pad = (hi - lo) * 0.08;
    hi += pad;
    if (lo < 0) lo -= pad;
    const y = (v) => P.t + (H - P.t - P.b) * (1 - (v - lo) / (hi - lo));
    const w = (W - P.l - P.r) / 24;
    let svg = "";
    const step = (hi - lo) / 3;
    for (let k = 0; k <= 3; k++) {
      const v = lo + step * k;
      svg += `<line x1="${P.l}" x2="${W - P.r}" y1="${y(v)}" y2="${y(v)}" class="gl"/><text x="${P.l - 6}" y="${y(v) + 4}" text-anchor="end" class="axis">${fmt(v, 2)} €</text>`;
    }
    svg += `<line x1="${P.l}" x2="${W - P.r}" y1="${y(0)}" y2="${y(0)}" class="zero"/>`;
    g.hours.forEach((h, i) => {
      const x = P.l + i * w;
      const hh = new Date(h.t).getHours();
      const bar = (v, off, cls) => {
        const y0 = y(Math.max(0, v)), y1 = y(Math.min(0, v));
        return `<rect x="${(x + w * off).toFixed(1)}" y="${y0.toFixed(1)}" width="${(w * 0.36).toFixed(1)}" height="${Math.max(0.5, y1 - y0).toFixed(1)}" rx="1.5" class="${cls}"/>`;
      };
      svg += `<g><title>${String(hh).padStart(2, "0")}–${String((hh + 1) % 24).padStart(2, "0")} Uhr: Ertrag ${eur(h.e, 3)}, nach Netzstrom ${eur(h.g, 3)}</title>${bar(h.e, 0.12, "b-e")}${bar(h.g, 0.52, h.g >= 0 ? "b-g" : "b-n")}<rect x="${x}" y="${P.t}" width="${w}" height="${H - P.t - P.b}" fill="transparent"/></g>`;
      if (hh % 4 === 0) svg += `<text x="${x + w / 2}" y="${H - 6}" text-anchor="middle" class="axis">${hh} Uhr</text>`;
    });
    box.innerHTML = `<svg viewBox="0 0 ${W} ${H}" class="gw-svg" role="img" aria-label="Ertrag und Gewinn je Stunde">${svg}</svg>`;
  }

  /* ----- Zuordnung laden/speichern ----- */
  async _loadConfig() {
    this._cfgRequested = true;
    try {
      const r = await this._hass.callWS({ type: "s21_heizung/config" });
      this._cfg = r.entities || {};
      this._roles = r.roles || [];
      this._settings = { ...SETTINGS_DEFAULT, ...(r.settings || {}) };
      if (this._beobBanner) this._beobBanner();
      this._direkt = r.braiins || {};
      this._buildSettingsForm();
      if (this._loFill) this._loFill();
      this._dyFill();
      setTimeout(() => this._wzMaybeAuto(), 600);
      if (!this._fsDirty) this._fsFill();
      this._renderDirekt();
    } catch (e) {
      console.warn("Hauszentrale: Zuordnung konnte nicht geladen werden", e);
      this._roles = [];
      this._edMsg("Zuordnung konnte nicht geladen werden – ist die Integration eingerichtet?", "bad");
    }
    this._buildEditor();
    this._ausSync();
    setTimeout(() => this._whatsNew(), 1500);
    this._histAt = 0;
    this._update();
    this._maybeLoadHistory();
    this._maybeLoadStats();
    this._maybeLoadEvents();
    this._maybeLoadGewinn();
  }

  _edMsg(text, cls = "") {
    const el = this.$ && this.$("ed-msg");
    if (!el) return;
    el.textContent = text;
    el.className = `ed-msg ${cls}`;
  }

  _buildEditor() {
    const box = this.$("editor");
    if (!box || !this._roles) return;
    const groups = {};
    const n = this._minerN();
    this._roles.filter((r) => (r.miner || 1) <= n && this._roleVisible(r.key)).forEach((r) => (groups[r.group] = groups[r.group] || []).push(r));
    const dls = new Set();
    box.innerHTML = Object.entries(groups)
      .map(
        ([g, roles]) => `<h4>${escapeHtml(g)}</h4>` +
          roles
            .map((r) => {
              const dl = `dl-${r.domains.join("-")}`;
              dls.add(dl);
              return `<div class="erow" data-role="${r.key}">
                <label for="in-${r.key}">${escapeHtml(r.label)}<small>${escapeHtml(r.domains.join(", "))}</small></label>
                <input id="in-${r.key}" data-in="${r.key}" list="${dl}" autocomplete="off" spellcheck="false" placeholder="nicht zugeordnet" value="${escapeHtml(this._cfg[r.key] || "")}">
                <span class="eval" data-ev="${r.key}"></span>
              </div>`;
            })
            .join("")
      )
      .join("");
    box.insertAdjacentHTML("beforeend", [...dls].map((id) => `<datalist id="${id}"></datalist>`).join(""));
    this._fillDatalists();
    box.querySelectorAll("input[data-in]").forEach((inp) =>
      inp.addEventListener("input", () => {
        this._dirty = true;
        this._edMsg("Nicht gespeicherte Änderungen", "warn");
        this._updateEditor();
      })
    );
    this._dirty = false;
    this._updateEditor();
    this._autoBanner();
  }

  _fillDatalists() {
    const box = this.$("editor");
    if (!box || !this._hass) return;
    const ids = Object.keys(this._hass.states).sort();
    box.querySelectorAll("datalist").forEach((dl) => {
      const domains = dl.id.slice(3).split("-");
      dl.innerHTML = ids
        .filter((id) => domains.includes(id.split(".")[0]))
        .map((id) => `<option value="${id}">${escapeHtml(this._hass.states[id].attributes.friendly_name || "")}</option>`)
        .join("");
    });
  }

  /* ----- Automatische Sensorsuche ----- */
  _norm(t) {
    return String(t || "")
      .toLowerCase()
      .replace(/ä/g, "ae").replace(/ö/g, "oe").replace(/ü/g, "ue").replace(/ß/g, "ss")
      .replace(/[^a-z0-9%]+/g, "_");
  }

  _autoSuggest(alle = false) {
    if (!this._hass || !this._roles) return {};
    const st = this._hass.states;
    const ids = Object.keys(st);
    const box = this.$("editor");
    const cur = (k) => (box && box.querySelector(`[data-in="${k}"]`) ? box.querySelector(`[data-in="${k}"]`).value.trim() : this._cfg[k] || "");
    const frei = (k) => {
      const v = cur(k);
      return alle || !v || !st[v] || ["unavailable", "unknown"].includes(st[v].state);
    };
    const used = new Set(this._roles.map((r) => cur(r.key)).filter(Boolean));
    const out = {};
    // hass-miner (nur wenn nicht direkt verbunden)
    const direkt = Object.keys(this._direkt || {}).length > 0;
    if (!direkt) {
      const pref = ids.filter((i) => /^switch\.(.+)_active$/.test(i) && st[`number.${i.slice(7, -7)}_power_limit`]).map((i) => i.slice(7, -7));
      if (pref.length) {
        const p = pref[0];
        Object.entries(HASSMINER).forEach(([k, pat]) => {
          if (!frei(k)) return;
          const hit = pat.split("|").map((x) => x.replace("{p}", p)).find((x) => st[x]);
          if (hit) out[k] = { id: hit, why: "hass-miner" };
        });
      }
    }
    // Regeln
    const roleDomains = {};
    this._roles.forEach((r) => (roleDomains[r.key] = r.domains));
    const nameOf = (i) => this._norm(`${i} ${st[i].attributes.friendly_name || ""}`);
    const words = {};
    ids.forEach((i) => (words[i] = `_${nameOf(i)}_`));
    const has = (w, k) => (k.length <= 2 ? w.includes(`_${k}_`) : w.includes(k));
    Object.entries(AUTO_RULES).forEach(([k, r]) => {
      if (!roleDomains[k] || !frei(k) || out[k]) return;
      const doms = r.domains || roleDomains[k];
      let best = null;
      ids.forEach((i) => {
        const dom = i.split(".")[0];
        const a = st[i].attributes;
        const w = words[i];
        let ok = doms.includes(dom) || (r.alsoWeather && dom === "weather");
        if (!ok) return;
        if (dom !== "weather" && r.units && !r.units.includes(a.unit_of_measurement)) return;
        if (r.not && r.not.some((x) => has(w, x))) return;
        if (!r.must.every((grp) => grp.some((x) => has(w, x)))) return;
        if (["unavailable", "unknown"].includes(st[i].state)) return;
        if (i.startsWith("sensor.s21_heizung_") && k !== "leistung") return;
        let score = r.must.length * 10 + (r.plus || []).filter((x) => has(w, x)).length * 3 - i.length / 100;
        if (dom === "weather" && r.alsoWeather) score -= 5;
        if (used.has(i)) score -= 8;
        if (!best || score > best.score) best = { id: i, score };
      });
      if (best) {
        out[k] = { id: best.id, why: st[best.id].attributes.friendly_name || best.id };
        if (!["pumpe2", "zirkpumpe"].includes(k)) used.add(best.id);
      }
    });
    // gleiche Temperatur nicht doppelt (Wasser 1/2, Puffer oben/unten)
    [["wasser1", "wasser2"], ["miner_vl", "miner_rl"], ["wt_vl", "wt_rl"], ["puffer_oben", "puffer_unten"], ["puffer1_oben", "puffer1_unten"], ["kamin_heiss", "kamin_kalt"], ["oel_vorlauf", "oel_ruecklauf"]].forEach(([a, b]) => {
      if (out[a] && out[b] && out[a].id === out[b].id) delete out[b];
    });
    Object.keys(out).forEach((k) => this._roleVisible(k) || delete out[k]);
    return out;
  }

  _autoApply(sug) {
    const box = this.$("editor");
    if (!box) return 0;
    let n = 0;
    Object.entries(sug).forEach(([k, v]) => {
      const inp = box.querySelector(`[data-in="${k}"]`);
      if (!inp) return;
      inp.value = v.id;
      inp.classList.add("sug");
      inp.title = `Automatisch gefunden: ${v.why}`;
      n++;
    });
    if (n) {
      this._dirty = true;
      this._updateEditor();
      this._edMsg(`${n} Sensoren automatisch eingetragen (orange markiert) – bitte prüfen und „Speichern“`, "warn");
      const det = this.$("ed-details");
      if (det) det.open = true;
    } else this._edMsg("Keine weiteren passenden Sensoren gefunden", "");
    this.$("ed-auto").innerHTML = "";
    return n;
  }

  _autoBanner() {
    const el = this.$("ed-auto");
    if (!el || this._autoShown || !this._hass || !this._roles) return;
    this._autoShown = true;
    const sug = this._autoSuggest();
    const n = Object.keys(sug).length;
    if (!n) return;
    el.innerHTML = `<div class="auto-banner"><span>🔎 <b>${n} passende Sensoren gefunden</b> für noch leere Felder.</span><button class="primary small" data-k="ed-auto-ok">Eintragen</button><button class="ghost small" data-k="ed-auto-no">Nein danke</button></div>`;
    el.querySelector('[data-k="ed-auto-ok"]').addEventListener("click", () => this._autoApply(this._autoSuggest()));
    el.querySelector('[data-k="ed-auto-no"]').addEventListener("click", () => (el.innerHTML = ""));
  }

  _updateEditor() {
    const box = this.$("editor");
    if (!box || !this._roles || !this._hass) return;
    let problems = 0;
    let invalid = 0;
    this._roles.forEach((r) => {
      const inp = box.querySelector(`[data-in="${r.key}"]`);
      const out = box.querySelector(`[data-ev="${r.key}"]`);
      if (!inp || !out) return;
      const id = inp.value.trim();
      const s = id ? this._hass.states[id] : undefined;
      let cls = "ok";
      let txt = "";
      if (!id) [cls, txt] = ["none", "–"];
      else if (!/^[a-z0-9_]+\.[a-z0-9_]+$/.test(id)) [cls, txt] = ["bad", "ungültig"];
      else if (!r.domains.includes(id.split(".")[0])) [cls, txt] = ["bad", `muss ${r.domains.join("/")} sein`];
      else if (!s && r.default && id === r.default) [cls, txt] = ["none", "nicht vorhanden"];
      else if (!s) [cls, txt] = ["bad", "nicht gefunden"];
      else {
        txt = `${s.state}${s.attributes.unit_of_measurement ? " " + s.attributes.unit_of_measurement : ""}`;
        if (s.state === "unavailable" || s.state === "unknown") cls = "warn";
      }
      if (cls === "bad" && txt !== "nicht gefunden") invalid++;
      if (cls === "bad" || cls === "warn") problems++;
      out.className = `eval ${cls}`;
      inp.classList.toggle("vorgabe-fehlt", !s && !!r.default && id === r.default);
      if (out.textContent !== txt) out.textContent = txt;
      inp.classList.toggle("bad", cls === "bad");
    });
    this.$("ed-save").disabled = !this._dirty || invalid > 0;
    this.$("ed-reset").disabled = !this._dirty;
    this._set("ed-count", problems ? `${problems} Sensoren fehlen oder sind nicht verfügbar` : "Alle Sensoren gefunden");
    this.$("ed-sum").classList.toggle("bad", problems > 0);
  }

  async _saveEditor() {
    const entities = {};
    this._roles.forEach((r) => {
      const inp = this.$("editor").querySelector(`[data-in="${r.key}"]`);
      entities[r.key] = inp ? inp.value.trim() : "";
    });
    this.$("ed-save").disabled = true;
    try {
      const r = await this._hass.callWS({ type: "s21_heizung/set_entities", entities });
      this._cfg = r.entities;
      this._dirty = false;
      this._hist = null;
      this._histAt = 0;
      this._edMsg("✓ Gespeichert", "ok");
      this._statsAt = 0;
      this._eventsAt = 0;
      this._maybeLoadStats();
      this._maybeLoadEvents();
      this._update();
      this._maybeLoadHistory();
    } catch (e) {
      this._edMsg(`Speichern fehlgeschlagen: ${e.message || e.code || e}`, "bad");
      this._updateEditor();
    }
  }

  connectedCallback() {
    this._tick = setInterval(() => this._hass && this._update(), 30000);
  }

  disconnectedCallback() {
    clearInterval(this._tick);
  }

  /* ----- Zugriff auf Entitäten ----- */
  id(role) {
    if (role === "leistung" && this._minerN() > 1) return "sensor.s21_heizung_miner_leistung";
    if ((role === "puffer_oben" || role === "puffer_unten") && this._settings && !Number(this._settings.hat_puffer ?? 1)) {
      /* ohne Puffer: Heizkreis Vor-/Rücklauf übernehmen (wie in der Regelung) */
      const [a, b] = role === "puffer_oben" ? ["hk_vorlauf", "oel_vorlauf"] : ["hk_ruecklauf", "oel_ruecklauf"];
      return (this._cfg || {})[a] || (this._cfg || {})[b];
    }
    return (this._cfg || {})[role];
  }
  _mainPump() {
    if (this._luft()) return "";
    const k = this.st("betriebsart");
    const kuehl = this._ueb() || (k && k.state === "Kühler");
    return kuehl && this.id("pumpe_kuehler") ? "pumpe_kuehler" : "kuehlpumpe";
  }
  _minerN() {
    return Math.max(1, Math.min(4, Math.round(Number(this._settings && this._settings.miner_anzahl) || 1)));
  }
  st(role) {
    const id = this.id(role);
    return id && this._hass ? this._hass.states[id] : undefined;
  }
  num(role) {
    const s = this.st(role);
    if (!s) return NaN;
    const v = parseFloat(s.state);
    return Number.isFinite(v) ? v : NaN;
  }
  on(role) {
    const s = this.st(role);
    return !!s && s.state === "on";
  }
  avail(role) {
    const s = this.st(role);
    return !!s && s.state !== "unavailable" && s.state !== "unknown";
  }
  unit(role, fallback = "") {
    const s = this.st(role);
    return (s && s.attributes.unit_of_measurement) || fallback;
  }
  call(domain, service, data) {
    return this._hass.callService(domain, service, data);
  }

  /* ----- Aufbau ----- */
  _build() {
    this._built = true;
    const root = this.shadowRoot;
    root.innerHTML = `<style>${STYLE}</style>${TEMPLATE}`;
    this._menu = root.querySelector("ha-menu-button");
    if (this._menu) {
      this._menu.hass = this._hass;
      this._menu.narrow = this._narrow;
    }
    this.$ = (k) => root.querySelector(`[data-k="${k}"]`);

    // Bedienung
    this.$("steu").querySelectorAll("[data-steu]").forEach((b) =>
      b.addEventListener("click", () => {
        const id = this.id("steuerung");
        if (!id || !this._hass.states[id]) return alert("Hand/Automatik gibt es noch nicht – bitte Integration aktualisieren und Home Assistant neu starten.");
        if (this._hass.states[id].state === b.dataset.steu) return;
        if (b.dataset.steu === "Automatik" && !confirm("Auf Automatik umstellen? Die Regelung übernimmt dann Start, Stopp und Leistung.")) return;
        this.call("select", "select_option", { entity_id: id, option: b.dataset.steu });
      })
    );
    this.$("h-start").addEventListener("click", async () => {
      try {
        await this._hass.callService("s21_heizung", "start", {});
      } catch (e) {
        alert(`Start abgelehnt: ${e.message || e}`);
      }
    });
    this.$("h-stop").addEventListener("click", () => {
      if (confirm("Miner stoppen? Die Pumpen laufen danach noch nach.")) this._hass.callService("s21_heizung", "stop", {});
    });
    const modes = this.$("modes");
    modes.innerHTML = MODES.map(
      (m) => `<button class="seg" data-mode="${escapeHtml(m)}"><span>${MODE_ICONS[m]}</span>${escapeHtml(m)}</button>`
    ).join("");
    modes.querySelectorAll("button").forEach((b) =>
      b.addEventListener("click", () => {
        if (this.id("modus"))
          this.call(this.id("modus").split(".")[0], "select_option", { entity_id: this.id("modus"), option: b.dataset.mode });
      })
    );

    // Einstellungen
    const settings = this.$("settings");
    settings.innerHTML = NUMBER_ROLES.map(
      ([role, label]) => `
      <div class="setting ${role === "wasser_max" ? "nur-wasser" : ["min_watt", "max_watt"].includes(role) ? "" : "nur-heizung"}" data-role="${role}">
        <div class="setting-head"><span>${label}</span><b data-v="${role}">–</b></div>
        <input type="range" data-r="${role}">
      </div>`
    ).join("");
    this.shadowRoot.querySelectorAll("input[type=range][data-r]").forEach((inp) => {
      const role = inp.dataset.r;
      const box = inp.closest(".setting");
      inp.addEventListener("input", () => {
        this._dragging[role] = true;
        box.querySelector(`[data-v="${role}"]`).textContent = `${inp.value} ${this.unit(role)}`;
      });
      inp.addEventListener("change", () => {
        this._dragging[role] = false;
        const id = this.id(role);
        if (id) this.call(id.split(".")[0], "set_value", { entity_id: id, value: parseFloat(inp.value) });
      });
    });
    this.$("defaults").addEventListener("click", () => {
      if (!confirm("Alle Regel-Grenzwerte auf Standardwerte zurücksetzen?")) return;
      Object.entries(NUMBER_DEFAULTS).forEach(([k, v]) => {
        const id = this.id(k);
        if (id && this._hass.states[id]) this.call(id.split(".")[0], "set_value", { entity_id: id, value: v });
      });
    });

    // Bilanz
    this.shadowRoot.querySelectorAll("[data-tab]").forEach((b) =>
      b.addEventListener("click", () => {
        this._bilanzTab = b.dataset.tab;
        this._renderBilanz();
      })
    );
    this.$("bz-gear").addEventListener("click", () => this._setView("settings"));
    this.$("bz-save").addEventListener("click", async () => {
      const sig = () => JSON.stringify([this._settings.tarif_art, this._settings.tarif_netto, this._settings.netzladen_aktiv, this._settings.pv_check, this._settings.solar_seite, this._settings.prog_quelle, Number(this._settings.pv_anlagen), [1, 2, 3, 4, 5].map((n) => Number(this._settings[`a${n}_richtungen`]))]);
      const vorher = sig();
      if ((await this._saveSettings()) && vorher !== sig()) {
        this._buildSettingsForm();
        this._buildEditor();
      }
    });
    this.$("bz-body").addEventListener("click", (ev) => {
      const t = ev.target.closest("[data-cal]");
      if (!t) return;
      const a = t.dataset.cal;
      if (a === "prev" || a === "next") {
        this._calMonth = new Date(this._calMonth.getFullYear(), this._calMonth.getMonth() + (a === "prev" ? -1 : 1), 1);
        this._calDay = null;
      } else if (a === "back") this._calDay = null;
      else this._calDay = parseInt(a, 10);
      this._renderBilanz();
    });
    this._buildSettingsForm();

    // Betriebsart Puffer / Kühler
    this.$("betrieb").querySelectorAll("button").forEach((b) =>
      b.addEventListener("click", () => {
        const id = this.id("betriebsart");
        if (!id) return alert("Betriebsart ist nicht zugeordnet.\n\n⚙️ Einstellungen → Sensoren zuordnen → Steuerung → „Betriebsart Puffer/Kühler“: select.s21_heizung_betriebsart eintragen und speichern.");
        if (!this._hass.states[id])
          return alert(`${id} gibt es in Home Assistant noch nicht.\n\nBitte die Integration aktualisieren (HACS) und Home Assistant neu starten.`);
        const cur = this.st("betriebsart") && this.st("betriebsart").state;
        const target = b.dataset.betrieb;
        if (cur === target) return;
        const frage = target === "Kühler"
          ? "Hähne auf KÜHLER umgestellt?\n\nDer Puffer wird dann nicht mehr beheizt, der Miner läuft nur noch mit PV-Überschuss."
          : "Hähne auf PUFFER umgestellt?\n\nDer Miner heizt dann wieder den Puffer.";
        if (confirm(frage)) this.call(id.split(".")[0], "select_option", { entity_id: id, option: target });
      })
    );
    this.$("wartung-btn").addEventListener("click", () => {
      if (confirm("Wartung erledigt? Der Betriebsstundenzähler beginnt dann neu."))
        this._putSettings({ wartung_letzte: Math.round(Date.now() / 1000) });
    });

    // Sensoren zuordnen
    this.$("ed-save").addEventListener("click", () => this._saveEditor());
    this.$("ed-reset").addEventListener("click", () => {
      this._buildEditor();
      this._edMsg("");
    });
    this.$("ed-details").addEventListener("toggle", () => this._fillDatalists());
    this.$("edit-btn").addEventListener("click", () => {
      this._setView("settings");
      this._stab("sensoren");
      const d = this.$("ed-details");
      d.open = true;
      setTimeout(() => d.scrollIntoView({ behavior: "smooth", block: "start" }), 50);
    });

    // Reiter
    this.$("nav").querySelectorAll("[data-view]").forEach((b) => b.addEventListener("click", () => this._setView(b.dataset.view)));
    this.$("range").querySelectorAll("[data-range]").forEach((b) =>
      b.addEventListener("click", () => {
        this._range = b.dataset.range;
        this._drawCharts();
        this._loadRange();
      })
    );
    this.$("m-range").querySelectorAll("[data-mrange]").forEach((b) =>
      b.addEventListener("click", () => {
        this._miningRange = b.dataset.mrange;
        this._renderMining();
      })
    );

    // Wandansicht
    this.$("kiosk-btn").addEventListener("click", () => {
      this.$("kiosk").classList.add("open");
      try {
        if (this.requestFullscreen) this.requestFullscreen().catch(() => {});
      } catch (e) {}
      this._update();
    });
    this.$("kiosk").addEventListener("click", () => {
      this.$("kiosk").classList.remove("open");
      try {
        if (document.fullscreenElement) document.exitFullscreen();
      } catch (e) {}
    });

    // Push-Test, Bericht
    this.$("push-test").addEventListener("click", async () => {
      const ok = await this._saveSettings();
      if (!ok) return;
      const msg = this.$("bz-msg");
      try {
        await this._hass.callWS({ type: "s21_heizung/test_notify" });
        msg.textContent = "✓ Testnachricht gesendet";
        msg.className = "ed-msg ok";
      } catch (e) {
        msg.textContent = `Test fehlgeschlagen: ${e.message || e.code || e}`;
        msg.className = "ed-msg bad";
      }
    });
    this.$("rep-btn").addEventListener("click", () => this._report());
    this.$("bk-export").addEventListener("click", () => this._backupExport());
    this.$("ck-run").addEventListener("click", () => this._renderCheck());
    try {
      this._stabAkt = localStorage.getItem("s21_stab") || "anlage";
      this._bzKat = localStorage.getItem("s21_bzkat") || "";
    } catch (e) {}
    this.$("st-tabs").querySelectorAll("[data-stab-btn]").forEach((b) => b.addEventListener("click", () => this._stab(b.dataset.stabBtn)));
    this._stab();
    ["neu-close", "neu-ok"].forEach((k) => this.$(k).addEventListener("click", () => (this.$("neu-modal").hidden = true)));
    this.$("neu-check").addEventListener("click", () => {
      this.$("neu-modal").hidden = true;
      this._setView("settings");
      this._stab("check");
      this._renderCheck();
      setTimeout(() => this.$("ck-body").scrollIntoView({ behavior: "smooth", block: "center" }), 200);
    });
    this.$("dk-connect").addEventListener("click", () => this._direktConnect());
    this.$("ed-autosearch").addEventListener("click", () => this._autoApply(this._autoSuggest()));
    this.$("dk-scan").addEventListener("click", () => this._direktScan());
    this.$("lb-prof").querySelectorAll("[data-prof]").forEach((b) =>
      b.addEventListener("click", () => {
        const id = this.id("profil") || "select.s21_heizung_profil";
        this._hass.callService("select", "select_option", { entity_id: id, option: b.dataset.prof });
      })
    );
    this.$("et-open").addEventListener("click", () => {
      this.$("et-modal").hidden = false;
      this._etFill();
      this._renderTest(true);
    });
    this.$("lb-et-open").addEventListener("click", () => this.$("et-open").click());
    /* Fahrplan */
    this.$("fp-neu").addEventListener("click", () => this._loadFahrplan(true));
    this.$("fpo-open").addEventListener("click", () => this._setView("fahrplan"));
    this._fsSetup();
    this._wzSetup();
    this.$("wz-open").addEventListener("click", () => this._wzOpen());
    this.$("demo-open").addEventListener("click", () => this._demoStart());
    this.$("demo-stop").addEventListener("click", () => this._demoStop());
    this.$("beob-zeigen").addEventListener("click", () => {
      this._setView("settings");
      const b = this.shadowRoot.querySelector('[data-stab-btn="check"]');
      if (b) b.click();
    });
    this.$("diag-btn").addEventListener("click", () => this._diagnose());
    this.$("pk-neu").addEventListener("click", () => this._protokoll());
    const exp = async (an) => {
      this._settings = { ...this._settings, ...this._settingsEntwurf(), experte: an ? 1 : 0 };
      this._buildSettingsForm();
      await this._putSettings({ experte: an ? 1 : 0 });
    };
    this.$("bz-einfach").addEventListener("click", () => exp(false));
    this.$("bz-alle").addEventListener("click", () => exp(true));
    this.$("warum-btn").addEventListener("click", () => this._warumOeffnen());
    this.$("nb-warum").addEventListener("click", () => this._warumOeffnen());
    this.$("uw-zum").addEventListener("click", () => this._setView("sicherheit"));
    this.shadowRoot.querySelectorAll("[data-gehe]").forEach((b) => b.addEventListener("click", () => this._setView(b.dataset.gehe)));
    this._efInit();
    this._vsInit();
    this.$("warum-neu").addEventListener("click", () => this._warumOeffnen());
    this.$("warum-close").addEventListener("click", () => (this.$("warum-modal").hidden = true));
    this.$("warum-modal").addEventListener("click", (ev) => {
      if (ev.target === this.$("warum-modal")) this.$("warum-modal").hidden = true;
    });
    this.$("rs-open").addEventListener("click", () => {
      this.$("rs-stat").checked = true;
      this.$("rs-lern").checked = false;
      this.$("rs-modal").hidden = false;
    });
    this.$("rs-cancel").addEventListener("click", () => (this.$("rs-modal").hidden = true));
    if (this.$("gl-neu")) {
      const glZeigen = (r) => {
        const l = (r && r.gaeste) || [];
        this.$("gl-liste").innerHTML = l.length ? l.map((g) => {
          const u = `${location.origin}/hauszentrale/gast/${g.token}`;
          return `<div class="ed-actions static" style="margin:4px 0"><b>${escapeHtml(g.name)}</b><span class="dim small">bis ${new Date(g.bis * 1000).toLocaleString("de-DE", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" })}${g.wlan_name ? " · WLAN " + escapeHtml(g.wlan_name) : ""}</span><code style="user-select:all;font-size:11px">${escapeHtml(u)}</code><button class="ghost small" data-glkop="${escapeHtml(u)}">kopieren</button><button class="ghost small" data-glweg="${escapeHtml(g.token)}">✕</button></div>`;
        }).join("") : `<p class="dim small">Keine aktiven Gäste-Links.</p>`;
        this.$("gl-liste").querySelectorAll("[data-glkop]").forEach((b) => b.addEventListener("click", async () => { try { await navigator.clipboard.writeText(b.dataset.glkop); b.textContent = "✓"; } catch (e) {} }));
        this.$("gl-liste").querySelectorAll("[data-glweg]").forEach((b) => b.addEventListener("click", async () => glZeigen(await this._hass.callWS({ type: "s21_heizung/alltag", aktion: "gast_weg", ziel: b.dataset.glweg }))));
      };
      this.$("gl-neu").addEventListener("click", async () => {
        try {
          glZeigen(await this._hass.callWS({ type: "s21_heizung/alltag", aktion: "gast_neu", name: this.$("gl-name").value.trim() || "Gast", tage: Number(this.$("gl-tage").value) || 3, wlan_name: this.$("gl-wlan").value.trim(), wlan_pw: this.$("gl-pw").value }));
          this.$("gl-pw").value = "";
        } catch (e) { alert(e.message || e); }
      });
      this._glLaden = async () => { try { glZeigen(await this._hass.callWS({ type: "s21_heizung/alltag", aktion: "gaeste" })); } catch (e) {} };
    }
    {
      const url = `${location.origin}/hauszentrale`;
      if (this.$("app-url")) this.$("app-url").textContent = url;
      if (this.$("app-oeffnen")) this.$("app-oeffnen").href = url;
      if (this.$("app-kopie")) this.$("app-kopie").addEventListener("click", async () => {
        try {
          await navigator.clipboard.writeText(url);
          this.$("app-kopie").textContent = "kopiert ✓";
        } catch (e) {
          this.$("app-kopie").textContent = url;
        }
      });
    }
    this.$("ns-open").addEventListener("click", () => {
      this.$("ns-ok").value = "";
      this.$("ns-modal").hidden = false;
    });
    this.$("ns-cancel").addEventListener("click", () => (this.$("ns-modal").hidden = true));
    this.$("ns-go").addEventListener("click", async () => {
      if (this.$("ns-ok").value.trim().toUpperCase() !== "NULL") {
        this.$("ns-ok").focus();
        this.$("ns-ok").style.outline = "2px solid #c0392b";
        return;
      }
      const btn = this.$("ns-go");
      btn.disabled = true;
      try {
        const r = await this._hass.callWS({ type: "s21_heizung/nullstart", bestaetigt: "NULL", geraete_behalten: this.$("ns-geraete").checked, push_behalten: this.$("ns-push").checked, ha_verlauf: this.$("ns-verlauf").checked });
        this.$("ns-msg").textContent = `✓ Auf null gesetzt: ${(r.erledigt || []).join(" · ")}. Die Hauszentrale startet neu …`;
        try {
          ["s21_neu_gesehen", "s21_ub"].forEach((k) => localStorage.removeItem(k));
          if (this.$("ns-assi").checked) localStorage.removeItem("s21_wz_skip");
        } catch (e) {
          /* egal */
        }
        this.$("ns-modal").hidden = true;
        setTimeout(() => location.reload(), 6000);
      } catch (e) {
        this.$("ns-msg").textContent = e.message || String(e);
        this.$("ns-modal").hidden = true;
      }
      btn.disabled = false;
    });
    this.$("rs-go").addEventListener("click", async () => {
      const statistik = this.$("rs-stat").checked;
      const gelernt = this.$("rs-lern").checked;
      if (!statistik && !gelernt) return (this.$("rs-modal").hidden = true);
      try {
        await this._hass.callWS({ type: "s21_heizung/zuruecksetzen", statistik, gelernt, bestaetigt: "JA" });
        this.$("rs-msg").textContent = `✓ Zurückgesetzt${gelernt ? " (inkl. Gelerntem)" : ""}`;
        this._statsAt = 0;
        this._histAt = 0;
        this._sg = null;
      } catch (e) {
        this.$("rs-msg").textContent = e.message || String(e);
      }
      this.$("rs-modal").hidden = true;
    });
    this.$("beob-btn").addEventListener("click", async () => {
      const an = !Number((this._settings || {}).beobachten);
      if (an || confirm("„Nur beobachten“ ausschalten? Ab dann schaltet die Hauszentrale wieder selbst.")) {
        await this._putSettings({ beobachten: an ? 1 : 0 });
        this._protokoll();
        this._beobBanner();
      }
    });
    this.$("pk-leer").addEventListener("click", () => this._protokoll(true));
    this.$("pv-neu").addEventListener("click", () => this._renderPool(true));
    this.$("jb-btn").addEventListener("click", () => this._jahresbericht());
    this.$("st-csv").addEventListener("click", () => this._steuerCsv());
    this.$("jb-share").addEventListener("click", () => {
      this.$("sh-modal").hidden = false;
      this._shareDraw(`jahr:${this.$("jb-jahr").value || new Date().getFullYear()}`);
    });
    this._mvSetup();
    this.$("an-seg").querySelectorAll("[data-an]").forEach((b) => b.addEventListener("click", () => this._setAnwendung(b.dataset.an)));
    this.$("kue-seg").querySelectorAll("[data-kue]").forEach((b) => b.addEventListener("click", () => this._setKuehlung(b.dataset.kue)));
    this.$("aus").querySelectorAll("[data-aus]").forEach((b) => b.addEventListener("click", () => this._setAus(b.dataset.aus, b.dataset.val)));
    this.$("a-aus-go").addEventListener("click", () => {
      this._setView("settings");
      this._stab("anlage");
    });
    this.$("lang-sel").value = this._lang || "de";
    if (this._lang !== "de") this._applyLang();
    this.$("lang-sel").addEventListener("change", (ev) => this._setLang(ev.target.value));
    this._infoSetup();
    this.$("rt-an").addEventListener("change", () => (this._rtDirty = true));
    this.$("rt-save").addEventListener("click", async () => {
      const ok = await this._putSettings({ rentabel_steuern: this.$("rt-an").checked ? 1 : 0 });
      this._rtDirty = false;
      const m = this.$("rt-msg");
      m.textContent = ok ? "✓ Gespeichert" : "Fehler";
      m.className = `ed-msg ${ok ? "ok" : "bad"}`;
      if (ok) this._loadFahrplan(true);
    });
    this.$("dy-save").addEventListener("click", async () => {
      const num = (k) => Math.max(0, parseFloat(String(this.$(k).value).replace(",", ".")) || 0);
      const ok = await this._putSettings({ dyn_steuern: this.$("dy-an").checked ? 1 : 0, dyn_billig_ct: num("dy-billig"), dyn_billig_stunden: Math.min(24, Math.round(num("dy-n"))), dyn_teuer_ct: num("dy-teuer") });
      const m = this.$("dy-msg");
      m.textContent = ok ? "✓ Gespeichert – Plan wird neu gerechnet" : "Speichern fehlgeschlagen";
      m.className = `ed-msg ${ok ? "ok" : "bad"}`;
      if (ok) this._loadFahrplan(true);
    });
    /* Braiins direkt: LED, Neustart (Delegation) */
    this.$("lb-bx").addEventListener("click", async (ev) => {
      const b = ev.target.closest("[data-bx]");
      if (!b) return;
      b.disabled = true;
      try {
        await this._hass.callWS({ type: "s21_heizung/braiins_action", nr: Number(b.dataset.nr), action: b.dataset.bx });
        setTimeout(() => this._loadDirektInfo(true), 1500);
      } catch (e) {
        alert(`Fehlgeschlagen: ${e.message || e.code || e}`);
      }
      b.disabled = false;
    });
    /* Solo-Lotto */
    const loFill = () => {
      const st = this._settings || {};
      this.$("lo-adr").value = st.solo_adresse || "";
      this.$("lo-pool").value = st.solo_pool || "";
      this.$("lo-worker").value = st.solo_worker || "";
      this.$("lo-pw").value = st.pool_passwort || "";
      this.$("lo-tag").value = String(Math.round(Number(st.lotto_tag) || 0));
    };
    this._loFill = loFill;
    this.$("lo-set").addEventListener("toggle", () => this.$("lo-set").open && loFill());
    this.$("lo-save").addEventListener("click", async () => {
      const ok = await this._putSettings({
        solo_adresse: this.$("lo-adr").value.trim(),
        solo_pool: this.$("lo-pool").value.trim(),
        solo_worker: this.$("lo-worker").value.trim(),
        pool_passwort: this.$("lo-pw").value,
        lotto_tag: Number(this.$("lo-tag").value),
      });
      this._loMsg(ok ? "✓ Gespeichert" : "Speichern fehlgeschlagen", ok ? "ok" : "bad");
    });
    const loCall = async (aktion) => {
      if (aktion === "an" && !confirm("Miner jetzt auf den Solo-Pool umstellen? Solange läuft kein normaler Pool-Ertrag – es zählt nur ein Blockfund.")) return;
      this._loMsg(aktion === "an" ? "Stelle um …" : "Stelle zurück …");
      try {
        await this._hass.callWS({ type: "s21_heizung/lotto", aktion });
        this._loMsg(aktion === "an" ? "✓ Läuft jetzt solo – viel Glück!" : "✓ Zurück beim normalen Pool", "ok");
        setTimeout(() => this._loadDirektInfo(true), 3000);
      } catch (e) {
        this._loMsg(e.message || e.code || String(e), "bad");
      }
    };
    this.$("lo-an").addEventListener("click", () => loCall("an"));
    this.$("lo-aus").addEventListener("click", () => loCall("aus"));
    /* Teilen-Bild */
    this.$("lb-share").addEventListener("click", () => this._shareOpen());
    this.$("sh-close").addEventListener("click", () => (this.$("sh-modal").hidden = true));
    this.$("sh-modal").addEventListener("click", (ev) => {
      if (ev.target === this.$("sh-modal")) this.$("sh-modal").hidden = true;
    });
    this.$("sh-tabs").querySelectorAll("[data-sh]").forEach((b) => b.addEventListener("click", () => this._shareDraw(b.dataset.sh)));
    this.$("sh-dl").addEventListener("click", () => this._shareSave(false));
    this.$("sh-share").addEventListener("click", () => this._shareSave(true));
    this.$("et-close").addEventListener("click", () => (this.$("et-modal").hidden = true));
    this.$("et-modal").addEventListener("click", (ev) => {
      if (ev.target === this.$("et-modal")) this.$("et-modal").hidden = true;
    });
    this.shadowRoot.querySelectorAll("[data-et]").forEach((i) => i.addEventListener("input", () => this._etDauer()));
    this.$("et-start").addEventListener("click", () => this._testStart());
    this.$("et-stop").addEventListener("click", async () => {
      try {
        await this._hass.callWS({ type: "s21_heizung/test", aktion: "stop" });
      } catch (e) {}
    });
    this.$("et-res").addEventListener("click", async (ev) => {
      const b = ev.target.closest("[data-take]");
      if (!b) return;
      await this._putSettings({ sweet_spot_w: Number(b.dataset.take), effizienz_aktiv: 1 });
      this._buildSettingsForm();
      this.$("et-msg").textContent = `✓ Sweet Spot ${b.dataset.take} W übernommen – die Regelung nutzt ihn jetzt`;
      this.$("et-msg").className = "ed-msg ok";
    });
    this.$("bk-import").addEventListener("click", () => this.$("bk-file").click());
    this.$("bk-file").addEventListener("change", (ev) => {
      const f = ev.target.files && ev.target.files[0];
      ev.target.value = "";
      if (f) this._backupImport(f);
    });
    this.$("a-toggles").querySelectorAll("[data-tog]").forEach((b) =>
      b.addEventListener("click", async () => {
        const k = b.dataset.tog;
        if (await this._putSettings({ [k]: this._settings[k] ? 0 : 1 })) {
          this._buildSettingsForm();
          this._aSig = null;
          this._renderAnlage();
        }
      })
    );

    // Diagramme: Hover für alle
    this.shadowRoot.querySelectorAll(".chart").forEach((wrap) => {
      wrap.addEventListener("pointermove", (ev) => this._hover(wrap, ev));
      wrap.addEventListener("pointerleave", () => this._hover(wrap, null));
    });

    this._setView(this._view, true);
  }

  _setView(v, initial = false) {
    const valid = ["overview", "haus", "sicherheit", "heizopt", "fahrplan", "strategie", "anlage", "hand", "raeume", "zuhause", "haushalt", "solar", "mining", "auswertung", "labor", "display", "geraete", "speicher", "effizienz", "heute", "familie", "logbuch", "hausverstand", "oelwp", "settings"];
    if (!valid.includes(v)) v = "overview";
    this._view = v;
    try {
      localStorage.setItem("s21_view", v);
    } catch (e) {}
    this.shadowRoot.querySelectorAll(".view").forEach((el) => el.classList.toggle("active", el.dataset.view === v));
    this.$("nav").querySelectorAll("[data-view]").forEach((b) => b.classList.toggle("sel", b.dataset.view === v));
    if (!initial) this.shadowRoot.querySelector(".page").scrollIntoView({ block: "start" });
    if (v === "settings") {
      this._fillDatalists();
      this._loadAutoBackups();
    }
    if (this._hass) {
      this._update();
      if (v === "mining") {
        this._loadMining();
        this._zieleInit();
        this._zieleLaden();
      }
      if (v === "anlage") this._loadAnlage();
      this._zentraleZeigen(v);
      if (v === "heizopt") this._hoZeigen();
      if (v === "display") this._dspZeigen();
      if (v === "geraete") this._bxZeigen();
      if (v === "fahrplan") this._epZeigen();
      if (v === "speicher") this._spZeigen();
      if (v === "effizienz") this._efzZeigen();
      if (v === "heute") this._htZeigen();
      if (v === "familie") this._famZeigen();
      if (v === "logbuch") this._lbZeigen();
      if (v === "hausverstand") this._hvZeigen();
      if (v === "oelwp") {
        const box = this.shadowRoot.querySelector('.view[data-view="oelwp"]');
        if (box && !box.querySelector("hauszentrale-oelwp-card")) {
          const c = document.createElement("hauszentrale-oelwp-card");
          c.setConfig({ verlauf: true, werte: true });
          box.appendChild(c);
        }
        const c = box && box.querySelector("hauszentrale-oelwp-card");
        if (c && this._realHass) c.hass = this._realHass;
      }
      if (v === "zuhause") this._renderZuhause();
      if (v === "haushalt") this._renderHaushalt();
      if (v === "strategie") {
        this._sgInit();
        this._sgLaden();
      }
      if (v === "auswertung") {
        this._renderKb();
        this._arZeigen();
      }
      if (v === "haus") this._kalZeigen();
      if (v === "settings") this._espSetup();
      if (v === "solar") {
        this._solarSetup();
        this._loadSolar(true);
      }
    }
  }

  /* ----- Aktualisierung ----- */
  _set(k, text) {
    const el = this.$(k);
    if (el && el.textContent !== text) el.textContent = text;
  }

  _update() {
    if (!this._built || !this._hass) return;
    this._applyAnwendung();
    const saL = ((this.st("status") || {}).attributes) || {};
    if (this.$("leise-chip")) {
      this.$("leise-chip").hidden = !saL.leise;
      this._set("leise-chip", saL.leise ? `🌙 Leise-Modus bis ${String(Math.round(Number((this._settings || {}).leise_bis) || 7)).padStart(2, "0")}:00 – höchstens ${fmt(Number((this._settings || {}).leise_w) || 1500)} W je Miner` : "");
    }
    if (this._ueb() && this._view === "overview") this._renderFlow();
    this._zentraleUpdate();
    try {
      this._designAnwenden();
      this._ubEvents();
      if (this._view === "overview") {
        this._hzwRender();
        if (this._briefZeigen) this._briefZeigen();
        this._ubAnwenden();
      }
    } catch (e) {
      console.warn("Hauszentrale Design", e);
    }

    const oben = this.num("puffer_oben");
    const unten = this.num("puffer_unten");
    const w1 = this.num("wasser1");
    const w2 = this.num("wasser2");
    const heiss = Math.max(w1, w2);
    const kalt = Math.min(w1, w2);
    const leistung = this.num("leistung");
    const pv = this.num("pv");
    const ziel = this.num("power_limit");
    const maxW = Number.isFinite(this.num("max_watt")) ? this.num("max_watt") : 3500;
    const aus = Number.isFinite(this.num("puffer_aus")) ? this.num("puffer_aus") : 58;
    const minerOn = this.on("miner_switch") || leistung > 200;
    this._set("s-mlbl", this._minerN() > 1 ? `${this._minerN()} ANTMINER` : "ANTMINER");
    const mp = this._mainPump();
    const pumpOn = this.on(mp);
    const steuerung = this.st("steuerung") ? this.st("steuerung").state : "";
    const autoOn = steuerung === "Automatik";
    const sa = (this.st("status") && this.st("status").attributes) || {};
    const phase = sa.phase || (minerOn ? "laeuft" : "aus");
    const status = this.st("status") ? this.st("status").state : "";
    const modus = this.st("modus") ? this.st("modus").state : "";
    const bedarf = this.on("heizbedarf");
    const kuehler = this._ueb() || (!!this.st("betriebsart") && this.st("betriebsart").state === "Kühler");

    // Füllgrad: 0 % = oben und unten auf der eingestellten Mindesttemperatur, 100 % = Abschaltgrenze
    const fill = this._pFill(oben, unten, aus);

    /* Kopf */
    const pill = this.$("pill");
    let pillCls = "idle";
    let pillTxt = "Gestoppt";
    if (status.includes("NOTAUS")) [pillCls, pillTxt] = ["alarm", "Notaus"];
    else if (phase === "vorlauf") [pillCls, pillTxt] = ["warn", "Pumpen-Vorlauf"];
    else if (!autoOn && !minerOn) [pillCls, pillTxt] = ["idle", "Hand · aus"];
    else if (minerOn) [pillCls, pillTxt] = ["ok", this._ueb() ? "Mint mit PV" : kuehler ? "Kühlerbetrieb" : "Heizt"];
    pill.className = `pill ${pillCls}`;
    this._set("pill-text", pillTxt);
    this._set("status", status && status !== "unknown" ? status : "Noch kein Status – Regler einschalten");

    /* Alarme */
    const alarms = [];
    if (status.includes("NOTAUS")) alarms.push(status);
    if (mp && this.id(mp) && !this.avail(mp) && leistung > 200)
      alarms.push("Kühlerpumpe nicht erreichbar, obwohl der Miner Strom zieht – sofort prüfen!");
    if (!this._luft() && Number.isFinite(heiss) && Number.isFinite(this.num("wasser_max")) && heiss >= this.num("wasser_max") - 3)
      alarms.push(`Wasser ${fmt(heiss, 1)} °C – nahe an der Notaus-Grenze (${fmt(this.num("wasser_max"))} °C)`);
    {
      const handA = (((this.st("status") || {}).attributes || {}).hand) || {};
      const nH = Object.keys(handA).length;
      const vw = (((this.st("status") || {}).attributes || {}).ventil_warnung);
      if (vw && this._view !== "hand") alarms.push(vw);
      for (const w of ((((this.st("status") || {}).attributes || {}).waechter || {}).meldungen || [])) alarms.push(`${w.titel.replace(/^⚠️\s*/, "")} – ${w.text}`);
      for (const f of (((this.st("status") || {}).attributes || {}).fuehler || [])) alarms.push(`Fühler-Check: ${f.name} – ${f.text}`);
      if (nH && this._view !== "hand") alarms.push(`Handbetrieb: ${nH} ${nH === 1 ? "Pumpe/Ventil wird" : "Pumpen/Ventile werden"} nicht von der Regelung geschaltet (🖐️ Handbetrieb).`);
    }
    const alarmEl = this.$("alarms");
    const alarmHtml = alarms.map((a) => `<div class="alarm">⚠️ ${escapeHtml(a)}</div>`).join("");
    if (alarmEl.innerHTML !== alarmHtml) alarmEl.innerHTML = alarmHtml;
    this._nbBanner();

    /* Schema */
    const root = this.shadowRoot;
    root.querySelector("#g-top").setAttribute("stop-color", tempColor(oben));
    root.querySelector("#g-bot").setAttribute("stop-color", tempColor(unten));
    const ohnePuffer = !Number((this._settings || {}).hat_puffer ?? 1) && !this._ueb();
    this._set("s-fill", ohnePuffer ? (Number.isFinite(oben) && Number.isFinite(unten) ? `${fmt(oben - unten, 1)} K` : "–") : Number.isFinite(fill) ? `${fmt(fill)} %` : "–");
    this._set("s-fill-lbl", ohnePuffer ? "Heizkreis Spreizung" : "Füllung");
    {
      const m0 = this._pMin();
      this._set("s-oben", `${Number.isFinite(oben) && oben < m0.o ? "↓ " : ""}${fmt(oben, 1)} °C`);
      this._set("s-unten", `${Number.isFinite(unten) && unten < m0.u ? "↓ " : ""}${fmt(unten, 1)} °C`);
    }
    {
      const m = this._pMin();
      const so = this.$("s-oben");
      const su = this.$("s-unten");
      if (so) so.classList.toggle("unter-min", Number.isFinite(oben) && oben < m.o);
      if (su) su.classList.toggle("unter-min", Number.isFinite(unten) && unten < m.u);
    }
    this._set("s-pv", Number.isFinite(pv) ? `${fmt(pv)} W` : "–");
    this._set("s-leistung", `${fmt(leistung)} W`);
    this._set("s-hash", this.avail("hashrate") ? `${fmt(this.num("hashrate"), 1)} ${this.unit("hashrate", "TH/s")}` : "–");
    this._set("s-heiss", `${fmt(heiss, 1)} °C`);
    this._set("s-kalt", `${fmt(kalt, 1)} °C`);
    this._set("s-spreiz", Number.isFinite(heiss - kalt) ? `Δ ${fmt(heiss - kalt, 1)} K` : "");
    root.querySelector("#pipe-hot").style.stroke = tempColor(heiss);
    root.querySelector("#pipe-cold").style.stroke = tempColor(kalt);
    const flowing = minerOn && pumpOn;
    root.querySelector("svg.schema").classList.toggle("flow", flowing);
    root.querySelector("svg.schema").classList.toggle("kuehler", kuehler);
    this.$("betrieb").querySelectorAll("button").forEach((b) =>
      b.classList.toggle("sel", !!this.st("betriebsart") && b.dataset.betrieb === this.st("betriebsart").state)
    );
    root.querySelector("#pump").classList.toggle("spin", pumpOn);
    root.querySelector("#pump").classList.toggle("dead", !!this.id(mp) && !this.avail(mp));
    root.querySelector("#miner-box").classList.toggle("active", minerOn);
    root.querySelector("#sun").classList.toggle("bright", pv > 300);
    this._set("s-pumpe", !this.id(mp) ? "" : !this.avail(mp) ? "offline" : `${mp === "pumpe_kuehler" ? "Notkühler" : "Miner"} ${pumpOn ? "an" : "aus"}`);

    /* Wärme */
    const heat = this._heatNow(leistung, heiss, kalt);
    this._set("s-kw", heat && minerOn ? `≈ ${fmt(heat.kw, 1)} kW` : "");
    this._set("w-in-lbl", kuehler ? "In den Kühler (Abwärme)" : "In den Puffer");
    this._set("w-in", heat ? `${fmt(heat.kw, 1)} kW` : "–");
    this._set("w-in-src", heat ? (heat.src === "gemessen" ? "gemessen (Durchfluss × Spreizung)" : `geschätzt (${fmt(this._settings.wasseranteil)} % der Miner-Leistung)`) : "Miner-Leistung fehlt");
    const trend = this._bufferTrend();
    const V = this._settings.puffer_liter;
    if (trend) {
      this._set("w-net", `${trend.kw >= 0 ? "+" : "−"}${fmt(Math.abs(trend.kw), 1)} kW`);
      this._set("w-net-src", trend.kw > 0.1 ? "Puffer lädt (Temperaturanstieg 30 min)" : trend.kw < -0.1 ? "Puffer entlädt (Temperaturabfall 30 min)" : "Puffer stabil (30 min)");
      this.$("w-net").className = trend.kw > 0.1 ? "pos" : trend.kw < -0.1 ? "neg" : "";
    } else {
      this._set("w-net", "–");
      this._set("w-net-src", "Verlauf wird geladen …");
    }
    const mean = (oben + unten) / 2;
    const stored = this._pKwh(V, oben, unten);
    this._set("w-stored", Number.isFinite(stored) ? `${fmt(stored, 1)} kWh` : "–");
    this._set("w-stored-src", `${fmt(V)} l, nutzbar über ${fmt(this._pMin().o)} °C oben / ${fmt(this._pMin().u)} °C unten`);
    let full = "–";
    let fullSrc = "bei aktuellem Tempo";
    if (Number.isFinite(mean) && mean >= aus) [full, fullSrc] = ["voll", "Abschaltgrenze erreicht"];
    else if (trend && trend.kw > 0.2 && Number.isFinite(mean)) {
      const h = (V * WH_PER_L_K * (aus - mean)) / 1000 / trend.kw;
      full = h > 48 ? "> 2 Tage" : `${Math.floor(h)} h ${String(Math.round((h % 1) * 60)).padStart(2, "0")} min`;
      const at = new Date(Date.now() + h * 3600e3);
      fullSrc = `ca. ${at.toLocaleTimeString(LOCALE, { hour: "2-digit", minute: "2-digit" })} Uhr (bis ${fmt(aus)} °C)`;
    } else if (trend) fullSrc = "Puffer lädt gerade nicht";
    // Reichweite: bis „Puffer leer“ (Mindesttemperatur) – gelernte Abkühlung, sonst aktueller Trend
    let reicht = "–";
    let reichtSrc = "";
    const nutz = this._settings.puffer_min_nutz;
    const stA = (this.st("status") || {}).attributes || {};
    const lernH = Number(stA.reicht_h);
    const gelernt = Number(stA.abkuehlung_messungen) >= 2 && Number.isFinite(lernH) && stA.reicht_h !== null;
    let hReicht = NaN;
    if (trend && trend.kw > 0.1) [reicht, reichtSrc] = ["lädt", "Puffer wird gerade beheizt"];
    else if (gelernt && Number.isFinite(mean)) {
      hReicht = lernH;
      const aussen = Number(stA.abkuehlung_aussen);
      reichtSrc = `gelernt: ${fmt(Number(stA.abkuehlung_k_h), 1)} K/h${Number.isFinite(aussen) ? ` bei ${fmt(aussen)} °C außen` : ""}, ${stA.abkuehlung_messungen} Messungen`;
    } else if (trend && trend.kw < -0.1 && Number.isFinite(mean)) {
      hReicht = (V * WH_PER_L_K * Math.max(0, mean - nutz)) / 1000 / -trend.kw;
      reichtSrc = `bei ${fmt(-trend.kw, 1)} kW Entnahme, bis ${fmt(nutz)} °C · lernt noch`;
    } else if (trend) [reicht, reichtSrc] = ["stabil", "kaum Entnahme · lernt noch"];
    if (Number.isFinite(hReicht)) {
      const at = new Date(Date.now() + hReicht * 3600e3);
      reicht = hReicht > 48 ? "> 2 Tage" : `${at.toLocaleTimeString(LOCALE, { hour: "2-digit", minute: "2-digit" })} Uhr`;
      if (at.toDateString() !== new Date().toDateString() && hReicht <= 48) reichtSrc = `morgen, ${reichtSrc}`;
      const kH2 = this.num("kamin_heiss");
      const kK2 = this.num("kamin_kalt");
      const kaminLaeuft = this._onOff("kamin_pumpe") === true || (Number.isFinite(kH2) && Number.isFinite(kK2) && kH2 > kK2 + 3 && kH2 > 40);
      const hr = new Date().getHours();
      if (this._settings.kamin_aktiv && !kaminLaeuft && hReicht < 8 && hr >= 14 && hr < 22) reichtSrc = "🔥 Heute Abend Kamin anheizen lohnt sich";
    }
    const ka = sa.kamin_assist || {};
    if (this._settings.kamin_aktiv && ka.phase && ka.phase !== "aus") {
      const pl = Number.isFinite(Number(ka.platz_kwh)) ? `, Platz für ca. ${fmt(Number(ka.platz_kwh))} kWh` : "";
      reichtSrc = ka.empfehlung === "voll" ? "🛑 Kamin: Puffer fast voll – nicht mehr nachlegen"
        : ka.empfehlung === "nachlegen" ? `🔥 Kamin brennt aus – jetzt nachlegen${pl}`
        : `🔥 Kamin ${ka.phase === "anheizen" ? "heizt an" : "brennt"}${Number.isFinite(Number(ka.temp)) ? ` (${fmt(Number(ka.temp))} °C)` : ""}${ka.nachgelegt ? ` · ${ka.nachgelegt}× nachgelegt` : ""}`;
    }
    this._set("w-reicht", reicht);
    this._set("w-reicht-src", reichtSrc);
    this.$("w-reicht-src").classList.toggle("hint", reichtSrc.startsWith("🔥") || reichtSrc.startsWith("🛑"));
    this._full = full;
    this._set("w-full", full);
    this._set("w-full-src", fullSrc);

    /* Steuerung */
    this.$("steu").querySelectorAll("[data-steu]").forEach((b) => b.classList.toggle("sel", b.dataset.steu === steuerung));
    this.$("hand").classList.toggle("show", steuerung === "Hand");
    this.$("h-start").disabled = phase === "vorlauf" || (minerOn && phase === "laeuft");
    this.$("h-stop").disabled = !minerOn && phase !== "vorlauf";
    const phaseTxt = {
      vorlauf: `⏳ Pumpen laufen vor – Miner startet gleich (${fmt(this._settings.pumpen_vorlauf_s)} s)`,
      laeuft: "⛏️ Miner läuft",
      nachlauf: `💧 Pumpen-Nachlauf (${fmt(this._settings.pumpen_nachlauf_s)} s)`,
      aus: "⏸️ Miner aus",
      notaus: `⛔ Notaus – ${sa.notaus || ""}`,
    }[phase] || "";
    const nxt = sa.naechste_pruefung_s;
    this._set("phase", phaseTxt + (autoOn && Number.isFinite(nxt) && phase !== "notaus" ? ` · nächste Prüfung in ${Math.max(1, Math.ceil(nxt / 60))} min` : ""));
    this._set("vorheiz", sa.vorheizen ? `🌡️ Vorheizen aktiv: ${sa.vorheizen_grund || ""}` : "");
    this.$("modes").querySelectorAll("button").forEach((b) => b.classList.toggle("sel", b.dataset.mode === modus));
    this._set("bedarf", (kuehler ? "❄️ Kühlerbetrieb – Puffer abgetrennt" : this.st("heizbedarf") ? (bedarf ? "🔥 Heizbedarf" : "✅ Puffer warm") : "–") + (sa.warmwasser_laden ? " · 🚿 Warmwasser lädt" : ""));

    /* Warmwasser im Schema */
    const wwT = this.num("ww_temp");
    const svgS = root.querySelector("svg.schema");
    svgS.classList.toggle("no-ww", !this.id("ww_temp") || !Number((this._settings || {}).ww_vorhanden ?? 1));
    root.querySelector("#wwgt").setAttribute("stop-color", tempColor(wwT));
    root.querySelector("#wwgb").setAttribute("stop-color", tempColor(wwT - 8));
    this._set("s-ww", Number.isFinite(wwT) ? `${fmt(wwT, 1)} °C` : "–");
    this._set("s-ww-st", sa.warmwasser_laden ? "⚡ lädt" : this._settings.ww_aktiv ? `Soll ${fmt(this.num("ww_soll"))} °C` : "Vorrang aus");
    root.querySelector("#ww-grp").classList.toggle("active", !!sa.warmwasser_laden);

    // Leistungsring
    const frac = Number.isFinite(leistung) ? Math.min(1, Math.max(0, leistung / maxW)) : 0;
    const C = 2 * Math.PI * 70;
    const arc = root.querySelector("#ring-val");
    arc.setAttribute("stroke-dasharray", `${(C * 0.75 * frac).toFixed(1)} ${C}`);
    const zf = Number.isFinite(ziel) ? Math.min(1, Math.max(0, ziel / maxW)) : NaN;
    const marker = root.querySelector("#ring-target");
    if (Number.isFinite(zf)) {
      const ang = (135 + 270 * zf) * (Math.PI / 180);
      marker.setAttribute("cx", (90 + 70 * Math.cos(ang)).toFixed(1));
      marker.setAttribute("cy", (90 + 70 * Math.sin(ang)).toFixed(1));
      marker.style.display = "";
    } else marker.style.display = "none";
    this._set("ring-w", fmt(leistung));
    this._set("ring-ziel", Number.isFinite(ziel) ? `Ziel ${fmt(ziel)} W` : "Ziel –");

    /* Kennzahlen */
    this._set("k-leistung", `${fmt(leistung)} W`);
    this._set("k-pv", Number.isFinite(pv) ? `${fmt(pv)} W` : "–");
    this._set("k-hash", this.avail("hashrate") ? `${fmt(this.num("hashrate"), 1)} ${this.unit("hashrate", "TH/s")}` : "–");
    this._set("k-eff", this.avail("efficiency") ? `${fmt(this.num("efficiency"), 1)} ${this.unit("efficiency", "J/TH")}` : "–");
    this._set("k-spreiz", Number.isFinite(heiss - kalt) ? `${fmt(heiss - kalt, 1)} K` : "–");

    /* Hashboards */
    const boards = [1, 2, 3].map((n) => ({
      n,
      t: this.num(`board${n}_temp`),
      h: this.num(`board${n}_hash`),
      hu: this.unit(`board${n}_hash`, "TH/s"),
    }));
    const bHtml = boards
      .map(
        (b) => `
      <div class="board">
        <div class="board-head"><span>Board ${b.n}</span><b>${fmt(b.h, 1)} ${escapeHtml(b.hu)}</b></div>
        <div class="bar"><div style="width:${Number.isFinite(b.t) ? Math.min(100, (b.t / 90) * 100) : 0}%;background:${tempColor(b.t)}"></div></div>
        <div class="board-foot">${fmt(b.t, 0)} °C</div>
      </div>`
      )
      .join("");
    const boardsEl = this.$("boards");
    if (boardsEl.innerHTML !== bHtml) boardsEl.innerHTML = bHtml;
    this._set("m-avg", this.avail("avg_temp") ? `${fmt(this.num("avg_temp"), 1)} °C` : "–");
    this._set("m-fluid", this.avail("fluid_temp") ? `${fmt(this.num("fluid_temp"), 1)} °C` : "–");
    this._set("m-chips", this.avail("chips") ? fmt(this.num("chips")) : "–");
    this._set("m-soll", this.avail("expected_hashrate") ? `${fmt(this.num("expected_hashrate"), 1)} ${this.unit("expected_hashrate", "TH/s")}` : "–");
    this._set("m-pool", this.st("pool") ? this.st("pool").state : "–");
    const acc = this.num("accepted");
    const rej = this.num("rejected");
    this._set("m-shares", `${fmt(acc)} / ${fmt(rej)}`);
    this._set("m-reject", Number.isFinite(acc + rej) && acc + rej > 0 ? `${fmt((rej / (acc + rej)) * 100, 2)} % abgelehnt` : "");
    this._set("m-uptime", this._uptime());

    /* Einstellungen */
    this.shadowRoot.querySelectorAll(".setting[data-role]").forEach((box) => {
      const role = box.dataset.role;
      const s = this.st(role);
      box.classList.toggle("missing", !s);
      if (!s || this._dragging[role]) return;
      const inp = box.querySelector("input");
      const a = s.attributes;
      if (inp.min != a.min) inp.min = a.min;
      let mx = a.max;
      if (role === "hand_watt" || role === "vorrang_watt") {
        const per = this.num("max_watt");
        if (Number.isFinite(per)) mx = Math.min(a.max, per * this._minerN());
      }
      if (inp.max != mx) inp.max = mx;
      if (inp.step != a.step) inp.step = a.step;
      if (inp.value != s.state) inp.value = s.state;
      box.querySelector(`[data-v="${role}"]`).textContent = `${fmt(parseFloat(s.state))} ${a.unit_of_measurement || ""}`;
    });

    /* Sensoren zuordnen */
    this._updateEditor();

    /* Reiter */
    this._renderKiosk({ oben, unten, fill, leistung, pv, heat, full, status, minerOn });
    if (this._view === "anlage") {
      this._renderAnlage();
      this._renderLernen();
    }
    if (this._view === "solar") {
      this._renderSolar();
      this._renderEnergie();
      this._akkuZeigen();
    }
    if (this._view === "mining") this._renderMiningLive();
    if (this._view === "mining") this._renderKm();
    if (this._view === "hand") this._renderHand();
    this._ansichtAnwenden();
    try {
      this._renderExtras();
    } catch (e) {
      /* Extras dürfen die Seite nicht blockieren */
    }
    if (this._view === "raeume") this._renderRaeume();
    if (this._view === "haushalt") this._renderHaushalt();
    if (this._view === "strategie") this._renderStrategie();
    if (this._view === "overview" && (this._efModus || "live") === "live") this._renderFluss();
    if (this._view === "overview") {
      this._renderWoche();
      this._renderHeizkreis();
    }
    if (this._view === "mining") this._ladeSpardose();
    if (this._view === "mining") {
      this._renderPool();
      this._renderMv();
    }
    if (this._view === "auswertung") {
      this._jbFill();
      this._renderAuswertung();
      if (this._ueb()) this._renderUebAuswertung();
    }
    if (this._view === "labor") {
      this._renderLabor();
      this._loadDirektInfo();
    }
    if (this._view === "overview" || this._view === "fahrplan") this._maybeFahrplan();
    if (this._view === "fahrplan") {
      this._renderPreisBadge();
      this._fsStatus();
    }

    /* Bilanz, Prognose, Gesundheit, Zeitleiste */
    this._renderBilanz();
    this._renderGewinn();
    this._renderTest();
    this._renderPrognose({ oben, unten, aus, kuehler });
    this._renderHealth({ minerOn, pumpOn, heiss, kalt });
    const sig = ["status", "miner_switch", "kuehlpumpe", "pumpe_kuehler", "pumpe2", "steuerung", "modus", "heizbedarf", "ww_ventil", "betriebsart"]
      .map((r) => (this.st(r) ? this.st(r).state : ""))
      .join("|");
    if (this._eventsSig && sig !== this._eventsSig) {
      clearTimeout(this._evTimer);
      this._evTimer = setTimeout(() => {
        this._eventsAt = 0;
        this._maybeLoadEvents();
      }, 3000);
    }
    this._eventsSig = sig;

    if (this._hist) this._drawCharts();
  }

  _uptime() {
    const s = this.st("uptime");
    if (!s) return "–";
    const v = parseFloat(s.state);
    if (!Number.isFinite(v)) return s.state;
    const unit = s.attributes.unit_of_measurement || "s";
    const sec = unit === "s" ? v : unit === "min" ? v * 60 : unit === "h" ? v * 3600 : unit === "d" ? v * 86400 : v;
    const d = Math.floor(sec / 86400);
    const h = Math.floor((sec % 86400) / 3600);
    const m = Math.floor((sec % 3600) / 60);
    return d ? `${d} d ${h} h` : `${h} h ${m} min`;
  }

  /* ----- Wärme ----- */
  _heatNow(leistung, heiss, kalt) {
    const f = this.num("durchfluss");
    if (this.id("durchfluss") && Number.isFinite(f) && Number.isFinite(heiss - kalt)) {
      const u = this.unit("durchfluss", "l/min").toLowerCase();
      let lmin = f;
      if (u.includes("/h")) lmin = u.startsWith("m") ? (f * 1000) / 60 : f / 60;
      // l/s × 4,12 kJ/(l·K) × K = kW (Wasser bei ca. 50 °C)
      return { kw: Math.max(0, (lmin / 60) * 4.12 * (heiss - kalt)), src: "gemessen" };
    }
    if (Number.isFinite(leistung)) return { kw: (Math.max(0, leistung) / 1000) * (this._settings.wasseranteil / 100), src: "geschätzt" };
    return null;
  }

  _valueAt(pts, t) {
    let v = NaN;
    for (const [pt, pv] of pts) {
      if (pt <= t) v = pv;
      else break;
    }
    return v;
  }

  _bufferTrend() {
    if (!this._hist) return null;
    const o = this.id("puffer_oben") && this._hist[this.id("puffer_oben")];
    const u = this.id("puffer_unten") && this._hist[this.id("puffer_unten")];
    if (!o || !u) return null;
    const now = Date.now();
    const po = o.concat([[now, this.num("puffer_oben")]]).filter(([, v]) => Number.isFinite(v));
    const pu = u.concat([[now, this.num("puffer_unten")]]).filter(([, v]) => Number.isFinite(v));
    const xs = [];
    const ys = [];
    for (let m = 30; m >= 0; m--) {
      const t = now - m * 60000;
      const v = (this._valueAt(po, t) + this._valueAt(pu, t)) / 2;
      if (Number.isFinite(v)) {
        xs.push(-m / 60);
        ys.push(v);
      }
    }
    if (xs.length < 10) return null;
    const n = xs.length;
    const mx = xs.reduce((a, b) => a + b, 0) / n;
    const my = ys.reduce((a, b) => a + b, 0) / n;
    let sxy = 0;
    let sxx = 0;
    for (let i = 0; i < n; i++) {
      sxy += (xs[i] - mx) * (ys[i] - my);
      sxx += (xs[i] - mx) ** 2;
    }
    const kPerH = sxx ? sxy / sxx : 0;
    return { kPerH, kw: (this._settings.puffer_liter * WH_PER_L_K * kPerH) / 1000 };
  }

  /* ----- Bilanz ----- */
  async _loadModeHist(start) {
    const id = this.id("betriebsart");
    this._modeHist = null;
    if (!id) return;
    const res = await this._hass.callWS({
      type: "history/history_during_period",
      start_time: start.toISOString(),
      entity_ids: [id],
      minimal_response: true,
      no_attributes: true,
    });
    this._modeHist = ((res && res[id]) || []).map((p) => [((p.lu ?? p.lc) || 0) * 1000, p.s]);
    this._modeHistAt = Date.now();
    const wid = this.id("ww_ventil");
    this._wwHist = null;
    if (wid) {
      const r2 = await this._hass.callWS({ type: "history/history_during_period", start_time: start.toISOString(), entity_ids: [wid], minimal_response: true, no_attributes: true });
      this._wwHist = ((r2 && r2[wid]) || []).map((p) => [((p.lu ?? p.lc) || 0) * 1000, p.s]);
    }
  }

  _wwAt(t) {
    if (!this._wwHist) return false;
    if (t >= this._modeHistAt) return this.on("ww_ventil");
    return this._valueAt(this._wwHist, t) === "on";
  }

  _kuehlerAt(t) {
    if (this._modeHist && t < this._modeHistAt) return this._valueAt(this._modeHist, t) === "Kühler";
    const s = this.st("betriebsart");
    return !!s && s.state === "Kühler";
  }

  async _maybeLoadStats() {
    if (this._statsLoading || !this._roles || Date.now() - this._statsAt < STATS_REFRESH_MS) return;
    const lid = this.id("leistung");
    if (!lid) return;
    const pid = this.id("pv");
    this._statsLoading = true;
    try {
      const now = new Date();
      const midnight = new Date(now);
      midnight.setHours(0, 0, 0, 0);
      const ids = [lid, pid].filter(Boolean);
      const q = (start, period) =>
        this._hass.callWS({
          type: "recorder/statistics_during_period",
          start_time: start.toISOString(),
          statistic_ids: ids,
          period,
          types: ["mean"],
        });
      const needYear = !this._recAll || Date.now() - this._yearAt > YEAR_REFRESH_MS;
      this._yearStart = new Date(now.getFullYear(), now.getMonth() - 11, 1);
      // Gesamtzeitraum: ab Inbetriebnahme (höchstens 3 Jahre), mindestens 12 Monate
      let allStart = this._yearStart;
      const ib = this._settings.inbetriebnahme > 0 ? new Date(this._settings.inbetriebnahme * 1000) : null;
      if (ib && ib < allStart) {
        const cap = new Date(now.getTime() - 3 * 365 * 864e5);
        const st = ib < cap ? cap : ib;
        allStart = new Date(st.getFullYear(), st.getMonth(), 1);
      }
      this._allStart = allStart;
      const jobs = [q(midnight, "5minute")];
      if (needYear) jobs.push(q(allStart, "hour"), this._loadModeHist(allStart));
      const [d, y] = await Promise.all(jobs);
      this._recToday = this._records(d[lid], pid && d[pid], 5 / 60);
      this._recStamp = (this._recStamp || 0) + 1;
      if (needYear) {
        this._recAll = this._records(y[lid], pid && y[pid], 1) || [];
        this._yearAt = Date.now();
      }
      this._statsAt = Date.now();
    } catch (e) {
      console.warn("Hauszentrale: Statistik konnte nicht geladen werden", e);
      this._statsAt = Date.now() - STATS_REFRESH_MS + 60000;
    } finally {
      this._statsLoading = false;
      this._update();
    }
  }

  _ts(v) {
    return typeof v === "number" ? v : Date.parse(v);
  }

  _records(mArr, pArr, h) {
    if (!mArr || !mArr.length) return null;
    const pv = new Map((pArr || []).map((p) => [this._ts(p.start), p.mean]));
    return mArr.map((p) => {
      const t = this._ts(p.start);
      return { t, h, M: p.mean, X: pv.get(t), k: this._kuehlerAt(t), w: this._wwAt(t) };
    });
  }

  // Pro Intervall: Miner-Mittel M, Netz-Überschuss X (positiv = Einspeisung).
  // Netzanteil = min(M, Netzbezug), Rest = PV (inkl. Speicher).
  _split(M, X, h, acc, k) {
    M = Math.max(0, M || 0);
    const kwh = (M * h) / 1000;
    acc.total += kwh;
    if (k) acc.kuehler += kwh;
    if (M > 300) acc.hours += h;
    if (!Number.isFinite(X)) acc.unknown += kwh;
    else {
      const g = Math.min(M, Math.max(0, -X));
      acc.grid += (g * h) / 1000;
      acc.pv += ((M - g) * h) / 1000;
    }
  }

  _agg(recs, from = -Infinity, to = Infinity) {
    if (!recs) return null;
    const acc = { total: 0, grid: 0, pv: 0, unknown: 0, kuehler: 0, ww: 0, hours: 0, n: 0 };
    recs.forEach((r) => {
      if (r.t >= from && r.t < to) {
        this._split(r.M, r.X, r.h, acc, r.k);
        if (r.w && !r.k) acc.ww += (Math.max(0, r.M || 0) * r.h) / 1000;
        acc.n++;
      }
    });
    return acc;
  }

  _energyFromHist(start) {
    if (!this._hist || !this.id("leistung") || !this._hist[this.id("leistung")]) return null;
    const lp = this._hist[this.id("leistung")];
    const pp = (this.id("pv") && this._hist[this.id("pv")]) || null;
    const acc = { total: 0, grid: 0, pv: 0, unknown: 0, kuehler: 0, ww: 0, hours: 0, n: 1 };
    for (let t = start; t < Date.now(); t += 60000)
      this._split(this._valueAt(lp, t), pp ? this._valueAt(pp, t) : NaN, 1 / 60, acc, this._kuehlerAt(t));
    return acc;
  }

  async _maybeLoadBtc() {
    if (Date.now() - this._btcAt < 3600e3) return;
    this._btcAt = Date.now();
    try {
      const [pr, hr, rs] = await Promise.all([
        fetch("https://mempool.space/api/v1/prices").then((r) => r.json()),
        fetch("https://mempool.space/api/v1/mining/hashrate/3d").then((r) => r.json()),
        fetch("https://mempool.space/api/v1/mining/reward-stats/144").then((r) => r.json()).catch(() => null),
      ]);
      const eur = Number(pr.EUR);
      const diff = Number(hr.currentDifficulty);
      const net = Number(hr.currentHashrate);
      const reward = rs && Number(rs.totalReward) > 0 ? Number(rs.totalReward) / 144 / 1e8 : BLOCK_REWARD;
      if (eur > 0 && diff > 0) this._btc = { eur, diff, net, reward };
      this._renderBilanz();
    } catch (e) {
      console.info("Hauszentrale: Bitcoin-Daten nicht erreichbar", e);
      this._btcAt = Date.now() - 3600e3 + 600e3;
    }
  }

  _bilanz(e) {
    const s = this._settings;
    const waerme = Math.max(0, e.total - e.kuehler) * (s.wasseranteil / 100);
    const netz = e.grid * s.strompreis;
    const einsp = e.pv * s.einspeiseverguetung;
    const K = this._k();
    const oelL = K.menge(waerme);
    const oelEur = waerme * K.eurKwh;
    let btc = NaN;
    let btcEur = NaN;
    const eff = this.num("efficiency");
    if (this._btc && Number.isFinite(eff) && eff > 0) {
      btc = ((((e.total * 3.6e6) / eff) * 1e12) * BLOCK_REWARD) / (this._btc.diff * 2 ** 32);
      btcEur = btc * this._btc.eur;
    }
    const vorteil = oelEur - netz - einsp + (Number.isFinite(btcEur) ? btcEur : 0);
    return { waerme, netz, einsp, oelL, oelEur, btc, btcEur, vorteil };
  }

  _dayStart(t) {
    const d = new Date(t);
    d.setHours(0, 0, 0, 0);
    return d.getTime();
  }

  _period() {
    const tab = this._bilanzTab;
    const today = this._dayStart(Date.now());
    if (tab === "today") return this._recToday ? this._agg(this._recToday) : this._energyFromHist(today);
    if (tab === "year") return this._recAll ? this._agg(this._recAll, this._yearStart.getTime()) : null;
    if (this._calDay != null) {
      if (this._calDay === today) return this._recToday ? this._agg(this._recToday) : this._agg(this._recAll, today, today + 864e5);
      const end = new Date(this._calDay);
      end.setDate(end.getDate() + 1);
      return this._agg(this._recAll, this._calDay, end.getTime());
    }
    const m0 = this._calMonth.getTime();
    const m1 = new Date(this._calMonth.getFullYear(), this._calMonth.getMonth() + 1, 1).getTime();
    return this._recAll ? this._agg(this._recAll, m0, m1) : null;
  }

  _calendarHtml() {
    const y = this._calMonth.getFullYear();
    const m = this._calMonth.getMonth();
    const days = new Date(y, m + 1, 0).getDate();
    const first = (new Date(y, m, 1).getDay() + 6) % 7; // Montag = 0
    const today = this._dayStart(Date.now());
    const wa = this._settings.wasseranteil / 100;
    const vals = [];
    for (let d = 1; d <= days; d++) {
      const t0 = new Date(y, m, d).getTime();
      const t1 = new Date(y, m, d + 1).getTime();
      const e = t0 === today && this._recToday ? this._agg(this._recToday) : this._agg(this._recAll, t0, t1);
      vals.push({ d, t0, heat: e && e.n ? Math.max(0, e.total - e.kuehler) * wa : NaN, cool: e ? e.kuehler : 0, future: t0 > today });
    }
    const max = Math.max(1, ...vals.map((v) => (Number.isFinite(v.heat) ? v.heat : 0)));
    const canPrev = this._allStart && new Date(y, m, 1) > this._allStart;
    const canNext = new Date(y, m + 1, 1).getTime() <= today;
    const cells = vals
      .map((v) => {
        const f = Number.isFinite(v.heat) ? v.heat / max : 0;
        const bg = Number.isFinite(v.heat) && v.heat > 0.05 ? `background: rgba(240,138,36,${(0.15 + 0.85 * f).toFixed(2)}); color: ${f > 0.55 ? "#fff" : "inherit"}` : "";
        const cls = ["cal-d", v.future ? "future" : "", v.t0 === today ? "today" : "", v.t0 === this._calDay ? "sel" : "", v.cool > 0.05 ? "cool" : ""].join(" ");
        return `<button class="${cls}" style="${bg}" ${v.future ? "disabled" : `data-cal="${v.t0}"`} title="${Number.isFinite(v.heat) ? fmt(v.heat, 1) + " kWh Wärme" : "keine Daten"}"><span>${v.d}</span>${Number.isFinite(v.heat) && v.heat > 0.05 ? `<small>${fmt(v.heat, v.heat < 10 ? 1 : 0)}</small>` : ""}</button>`;
      })
      .join("");
    return `
      <div class="cal-head">
        <button class="cal-nav" data-cal="prev" ${canPrev ? "" : "disabled"}>‹</button>
        <b>${MONTHS[m]} ${y}</b>
        <button class="cal-nav" data-cal="next" ${canNext ? "" : "disabled"}>›</button>
      </div>
      <div class="cal">
        ${["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"].map((w) => `<span class="cal-w">${w}</span>`).join("")}
        ${'<span></span>'.repeat(first)}${cells}
      </div>
      <div class="cal-legend dim">kWh Wärme pro Tag · ❄ = Kühlerbetrieb · Tag antippen für Details</div>`;
  }

  _renderBilanz() {
    const box = this.$ && this.$("bz-body");
    if (!box) return;
    const sig = [this._bilanzTab, +this._calMonth, this._calDay, this._recStamp, JSON.stringify(this._settings), this._btc && this._btc.eur, Math.round(this.num("efficiency") * 10), this._hist ? this._histAt : 0].join("|");
    if (sig === this._bzSig) return;
    this._bzSig = sig;
    this.shadowRoot.querySelectorAll("[data-tab]").forEach((b) => b.classList.toggle("sel", b.dataset.tab === this._bilanzTab));
    let html = "";
    if (this._bilanzTab === "month") html += this._recAll ? this._calendarHtml() : "";
    if (this._bilanzTab === "month" && this._calDay != null) {
      const d = new Date(this._calDay);
      html += `<div class="day-head"><b>${d.toLocaleDateString(LOCALE, { weekday: "long", day: "numeric", month: "long" })}</b><button class="ghost small" data-cal="back">Ganzer Monat</button></div>`;
    }
    if (this._bilanzTab === "year" && this._yearStart)
      html += `<div class="day-head"><b>Seit ${this._yearStart.toLocaleDateString(LOCALE, { month: "long", year: "numeric" })}</b></div>`;
    const e = this._period();
    if (!this._recToday && !this._recAll && !e) html += `<p class="dim">Wird berechnet …</p>`;
    else if (!e || !e.n)
      html += `<p class="dim">Keine Daten für diesen Zeitraum. Der Leistungssensor braucht Statistiken (<code>state_class: measurement</code>).</p>`;
    else {
      const b = this._bilanz(e);
      const pct = (v) => (e.total > 0 ? (v / e.total) * 100 : 0);
      html += `
        <div class="bz-hero"><span>Wärme erzeugt</span><b>${fmt(b.waerme, 1)} kWh</b><small>aus ${fmt(e.total, 1)} kWh Strom · ${fmt(e.hours, 0)} Betriebsstunden</small></div>
        <div class="split"><div class="pv" style="width:${pct(e.pv)}%"></div><div class="grid-part" style="width:${pct(e.grid)}%"></div><div class="unk" style="width:${pct(e.unknown)}%"></div></div>
        <div class="split-legend"><span><i class="pv"></i>PV ${fmt(e.pv, 1)} kWh</span><span><i class="grid-part"></i>Netz ${fmt(e.grid, 1)} kWh</span>${e.unknown > 0.05 ? `<span><i class="unk"></i>ohne PV-Daten ${fmt(e.unknown, 1)} kWh</span>` : ""}</div>
        <div class="rows">
          ${e.kuehler > 0.05 ? `<div><span>❄ Kühlerbetrieb (ohne Wärmenutzung)</span><b>${fmt(e.kuehler, 1)} kWh</b></div>` : ""}
          ${e.ww > 0.05 ? `<div><span>🚿 davon Warmwasser</span><b>${fmt(e.ww * (this._settings.wasseranteil / 100), 1)} kWh Wärme</b></div>` : ""}
          <div><span>Stromkosten Netz</span><b>${fmt(b.netz, 2)} €</b></div>
          <div><span>Entgangene Einspeisung</span><b>${fmt(b.einsp, 2)} €</b></div>
          <div><span>Gleiche Wärme mit ${this._k().name}</span><b>${fmt(b.oelL, 1)} ${this._k().unit} · ${fmt(b.oelEur, 2)} €</b></div>
          <div><span>Bitcoin-Ertrag (geschätzt)</span><b>${Number.isFinite(b.btc) ? `${fmt(b.btc * 1e8)} sats · ${fmt(b.btcEur, 2)} €` : "–"}</b></div>
        </div>
        <div class="bz-result ${b.vorteil >= 0 ? "pos" : "neg"}"><span>Vorteil gegenüber ${this._k().name}</span><b>${b.vorteil >= 0 ? "+" : "−"}${fmt(Math.abs(b.vorteil), 2)} €</b></div>`;
    }
    if (box.innerHTML !== html) box.innerHTML = html;
  }

  /* ----- Prognose ----- */
  /* eigene PV-Prognose der Integration (Status-Attribut pv_prognose) */
  _progAttr() {
    return (((this.st("status") || {}).attributes || {}).pv_prognose) || {};
  }

  _progWert(art) {
    const p = this._progAttr();
    const eigen = p.eigen !== false;
    if (!eigen) {
      const v = this.num(`pv_prognose_${art}`);
      if (Number.isFinite(v)) return art === "jetzt" && this.unit(`pv_prognose_${art}`, "W").toLowerCase() === "kw" ? v * 1000 : v;
    }
    return Number.isFinite(p[art]) ? p[art] : NaN;
  }

  _kwh(role) {
    if (role.startsWith("pv_prognose_")) {
      const own = this._progWert(role.slice(12));
      if (Number.isFinite(own)) return own;
    }
    const v = this.num(role);
    if (!Number.isFinite(v)) return NaN;
    const u = this.unit(role, "kWh").toLowerCase();
    return u === "wh" ? v / 1000 : u === "mwh" ? v * 1000 : v;
  }

  _renderPrognose({ oben, unten, aus, kuehler }) {
    const box = this.$("prog");
    if (!box) return;
    const s = this._settings;
    const rest = this._kwh("pv_prognose_rest");
    const morgen = this._kwh("pv_prognose_morgen");
    let html;
    if (!Number.isFinite(rest)) {
      html = `<p class="dim">Noch keine PV-Prognose. Die Integration rechnet sie selbst – trage unter ⚙ Einstellungen › PV-Prognose Leistung, Neigung und Ausrichtung deiner Module ein.${this._progAttr().fehler ? ` <span class="bad-line">⚠ ${escapeHtml(this._progAttr().fehler)}</span>` : ""}</p>`;
    } else {
      const sun = this._hass.states["sun.sun"];
      let hSun = 0;
      if (sun && sun.state === "above_horizon" && sun.attributes.next_setting)
        hSun = Math.max(0, (Date.parse(sun.attributes.next_setting) - Date.now()) / 3600e3);
      const haus = (s.grundlast_w * hSun) / 1000;
      const soc = this._socGesamt();
      const kap = this._akkuList().reduce((x, a) => x + a.kwh, 0) || s.speicher_kwh;
      const speicher = Number.isFinite(soc) ? ((100 - Math.min(100, Math.max(0, soc))) / 100) * kap : 0;
      const frei = Math.max(0, rest - haus - speicher);
      const hausA = Math.min(rest, haus);
      const spA = Math.min(rest - hausA, speicher);
      const pct = (v) => (rest > 0 ? (v / rest) * 100 : 0);
      const mean = (oben + unten) / 2;
      const need = Number.isFinite(mean) ? (s.puffer_liter * WH_PER_L_K * Math.max(0, aus - mean)) / 1000 : NaN;
      const heat = frei * (s.wasseranteil / 100);
      let reicht = "";
      if (this._ueb()) reicht = `☀️ Ca. ${fmt(frei, 1)} kWh Überschuss für Mining erwartet`;
      else if (kuehler) reicht = `❄ Kühlerbetrieb: ca. ${fmt(frei, 1)} kWh für Mining verfügbar`;
      else if (Number.isFinite(need) && need < 0.5) reicht = "✅ Puffer ist schon voll";
      else if (Number.isFinite(need)) {
        const p = Math.min(100, (heat / need) * 100);
        reicht = p >= 100 ? `☀️ Reicht, um den Puffer voll zu machen (braucht ${fmt(need, 1)} kWh)` : `☀️ Reicht für ca. ${fmt(p)} % der Pufferladung (${fmt(heat, 1)} von ${fmt(need, 1)} kWh)`;
      }
      const schw = this.num("prognose_schwelle");
      let vorrang = "";
      if (!kuehler && Number.isFinite(schw))
        vorrang = schw > 0 && rest >= schw
          ? `Wärmevorrang mit Netzstrom ist <b>ausgesetzt</b> – genug Sonne erwartet (ab ${fmt(schw)} kWh).`
          : `Wärmevorrang mit Netzstrom ist <b>aktiv</b>${schw > 0 ? ` (Prognose unter ${fmt(schw)} kWh)` : ""}.`;
      html = `
        <div class="bz-hero"><span>Heute noch erwartet</span><b>${fmt(rest, 1)} kWh</b><small>PV-Erzeugung${hSun > 0 ? `, Sonne noch ${fmt(hSun, 1)} h` : ""}</small></div>
        <div class="split"><div class="grid-part" style="width:${pct(hausA)}%"></div><div class="bat" style="width:${pct(spA)}%"></div><div class="pv" style="width:${pct(frei)}%"></div></div>
        <div class="split-legend"><span><i class="grid-part"></i>Haus ${fmt(hausA, 1)} kWh</span><span><i class="bat"></i>Speicher ${Number.isFinite(soc) ? `${fmt(spA, 1)} kWh (${fmt(soc)} %)` : "– (kein Sensor)"}</span><span><i class="pv"></i>Miner ${fmt(frei, 1)} kWh</span></div>
        <div class="prog-line">${reicht}</div>
        ${vorrang ? `<div class="prog-line dim">${vorrang}</div>` : ""}
        <div class="rows"><div><span>Morgen erwartet</span><b>${Number.isFinite(morgen) ? fmt(morgen, 1) + " kWh" : "–"}</b></div></div>`;
    }
    if (box.innerHTML !== html) box.innerHTML = html;
  }

  /* ----- Gesundheit ----- */
  _renderHealth({ minerOn, pumpOn, heiss, kalt }) {
    const box = this.$("health");
    if (!box) return;
    const s = this._settings;
    const items = [];
    const add = (st, title, detail) => items.push({ st, title, detail });

    const hr = this.num("hashrate");
    const exp = this.num("expected_hashrate");
    if (!minerOn) add("na", "Hashrate", "Miner läuft nicht");
    else if (Number.isFinite(hr) && Number.isFinite(exp) && exp > 0) {
      const p = (hr / exp) * 100;
      add(p >= 90 ? "ok" : p >= 75 ? "warn" : "bad", "Hashrate", `${fmt(hr, 1)} von ${fmt(exp, 1)} ${this.unit("hashrate", "TH/s")} (${fmt(p)} %)`);
    } else add("na", "Hashrate", "keine Daten");

    const bh = [1, 2, 3].map((n) => this.num(`board${n}_hash`));
    const okB = bh.filter(Number.isFinite);
    if (minerOn && okB.length >= 2) {
      const avg = okB.reduce((a, b) => a + b, 0) / okB.length;
      const weak = bh.map((v, i) => (Number.isFinite(v) && v < avg * 0.85 ? i + 1 : 0)).filter(Boolean);
      add(weak.length ? "warn" : "ok", "Hashboards", weak.length ? `Board ${weak.join(", ")} liefert deutlich weniger` : `alle ${okB.length} gleichmäßig`);
    } else add("na", "Hashboards", minerOn ? "keine Daten" : "Miner läuft nicht");

    const temps = [1, 2, 3].map((n) => this.num(`board${n}_temp`)).concat([this.num("avg_temp")]).filter(Number.isFinite);
    if (temps.length) {
      const t = Math.max(...temps);
      add(t < s.chip_max - 5 ? "ok" : t < s.chip_max ? "warn" : "bad", "Temperatur", `höchstens ${fmt(t)} °C (Grenze ${fmt(s.chip_max)} °C)`);
    } else add("na", "Temperatur", "keine Daten");

    const acc = this.num("accepted");
    const rej = this.num("rejected");
    if (Number.isFinite(acc) && Number.isFinite(rej) && acc + rej > 0) {
      const q = (rej / (acc + rej)) * 100;
      add(q <= 1 ? "ok" : q <= 3 ? "warn" : "bad", "Abgelehnte Shares", `${fmt(q, 2)} %`);
    } else add("na", "Abgelehnte Shares", "keine Daten");

    const mpk = this._mainPump();
    const mpn = mpk === "pumpe_kuehler" ? "Notkühler-Pumpe" : "Kühlerpumpe";
    const mpOn = this.on(mpk);
    if (!mpk) add("ok", "Kühlung", "luftgekühlt – keine Pumpe");
    else if (!this.id(mpk)) add("na", mpn, "nicht zugeordnet");
    else if (!this.avail(mpk)) add("bad", mpn, "nicht erreichbar");
    else if (minerOn && !mpOn) add("bad", mpn, "aus, obwohl der Miner läuft");
    else add("ok", mpn, mpOn ? "läuft" : "aus (Miner steht)");

    if (this._luft()) {
      /* luftgekühlt: keine Spreizung */
    } else if (minerOn && Number.isFinite(heiss - kalt)) {
      const d = heiss - kalt;
      add(d <= s.spreizung_max ? "ok" : "warn", "Spreizung", d <= s.spreizung_max ? `${fmt(d, 1)} K` : `${fmt(d, 1)} K – Durchfluss zu gering?`);
    } else add("na", "Spreizung", minerOn ? "keine Daten" : "Miner läuft nicht");
    if (this._luft()) {
      const bt = this.num("avg_temp");
      const g = Number(s.luft_max_temp) || 85;
      add(!Number.isFinite(bt) ? "na" : bt < g - 5 ? "ok" : bt < g ? "warn" : "bad", "Board-Temperatur", Number.isFinite(bt) ? `${fmt(bt)} °C (Notaus ab ${fmt(g)} °C)` : "keine Daten");
    }

    // Wartung: Betriebsstunden (Stunden mit > 300 W) seit der letzten Wartung
    let hours = NaN;
    if (this._recAll) {
      const since = s.wartung_letzte > 0 ? s.wartung_letzte * 1000 : -Infinity;
      const a = this._agg(this._recAll, since);
      const lastHour = this._recAll.length ? this._recAll[this._recAll.length - 1].t + 3600e3 : 0;
      const b = this._recToday ? this._agg(this._recToday, Math.max(since, lastHour)) : null;
      hours = a.hours + (b ? b.hours : 0);
    }
    const iv = s.wartung_intervall_h;
    if (!(s.wartung_letzte > 0)) {
      add("na", "Wartung", "Zähler noch nicht gestartet");
      hours = NaN;
    } else if (Number.isFinite(hours)) {
      const left = iv - hours;
      add(left > iv * 0.1 ? "ok" : left > 0 ? "warn" : "bad", "Wartung", left > 0 ? `in ${fmt(left)} Betriebsstunden fällig` : `seit ${fmt(-left)} h überfällig`);
    } else add("na", "Wartung", "wird berechnet …");
    const pctW = Number.isFinite(hours) ? Math.min(100, (hours / iv) * 100) : 0;
    this.$("wartung-bar").style.width = `${pctW}%`;
    this.$("wartung-bar").className = pctW >= 100 ? "bad" : pctW >= 90 ? "warn" : "";
    this._set("wartung-txt", !(s.wartung_letzte > 0) ? "Nach der nächsten Wartung „Wartung erledigt“ tippen – dann zählt der Zähler die Betriebsstunden." : Number.isFinite(hours) ? `${fmt(hours)} / ${fmt(iv)} h · letzte Wartung ${new Date(s.wartung_letzte * 1000).toLocaleDateString(LOCALE)}` : "");

    const bad = items.filter((i) => i.st === "bad").length;
    const warn = items.filter((i) => i.st === "warn").length;
    const badge = this.$("health-badge");
    badge.className = `badge ${bad ? "bad" : warn ? "warn" : "ok"}`;
    this._set("health-badge", bad ? `${bad} Problem${bad > 1 ? "e" : ""}` : warn ? `${warn} Hinweis${warn > 1 ? "e" : ""}` : "Alles in Ordnung");
    const icon = { ok: "✓", warn: "!", bad: "✕", na: "–" };
    const html = items
      .map((i) => `<div class="hi ${i.st}"><span class="hi-ic">${icon[i.st]}</span><span class="hi-t">${i.title}</span><span class="hi-d">${escapeHtml(i.detail)}</span></div>`)
      .join("");
    if (box.innerHTML !== html) box.innerHTML = html;
  }

  /* ----- Einstellungen (Bilanz, Prognose, Gesundheit) ----- */
  /* Puffer-Mindesttemperaturen: 0 % = oben/unten auf Minimum, 100 % = Abschaltgrenze */
  _pMin() {
    const s = this._settings || {};
    const o = Number(s.puffer_min_nutz);
    const u = Number(s.puffer_min_unten);
    return { o: Number.isFinite(o) ? o : 35, u: Number.isFinite(u) ? u : 25 };
  }

  _pFill(o, u, aus) {
    if (!Number.isFinite(o) || !Number.isFinite(u)) return NaN;
    const m = this._pMin();
    const teil = (t, min) => Math.max(0, Math.min(1, (t - min) / Math.max(1, aus - min)));
    return ((teil(o, m.o) + teil(u, m.u)) / 2) * 100;
  }

  /* nutzbare Wärme über den Mindesttemperaturen (kWh) */
  _pKwh(liter, o, u) {
    if (!Number.isFinite(o) || !Number.isFinite(u)) return NaN;
    const m = this._pMin();
    return ((liter / 2) * WH_PER_L_K * (Math.max(0, o - m.o) + Math.max(0, u - m.u))) / 1000;
  }

  /* Welche Sensoren und Einstellungen passen zur Anlage? */
  _ctx() {
    const s = this._settings || {};
    const ueb = this._ueb();
    const kessel = ueb ? "keiner" : s.kessel || (Number(s.oel_aktiv) ? "oel" : "keiner");
    const puffer = !ueb && !!Number(s.hat_puffer ?? 1);
    return { dyn: s.tarif_art === "dynamisch", solar: !!Number(s.solar_seite), ueb, heiz: !ueb, puffer, ohnePuffer: !ueb && !puffer, hydro: !this._luft(), kamin: !ueb && !!Number(s.kamin_aktiv), kessel, ww: !ueb && !!Number(s.ww_vorhanden), speicher: !!Number(s.hat_speicher) };
  }

  /* Speicher N in den Einstellungen zeigen: bis zur gewählten Anzahl; automatisch = 1–3 und alle schon zugeordneten */
  _spNSichtbar(n) {
    const a = Number((this._settings || {}).speicher_anzahl) || 0;
    if (a > 0) return n <= a;
    return n <= 3 || !!(this._cfg || {})[`speicher${n}_soc`] || !!(this._cfg || {})[`speicher${n}_leistung`];
  }

  _roleVisible(key) {
    const c = this._ctx();
    if (key.startsWith("kamin_")) return c.kamin;
    if (key.startsWith("ww_")) return c.ww;
    {
      const spn = key.match(/^speicher([2-5])_(soc|leistung)$/);
      if (spn) return c.speicher && this._spNSichtbar(Number(spn[1]));
    }
    if (key.startsWith("speicher")) return c.speicher;
    if (key.startsWith("pv_prognose_")) return (this._settings || {}).prog_quelle === "extern";
    {
      const pvn = key.match(/^pv([2-5])_erzeugung$/);
      if (pvn) return Number((this._settings || {}).pv_anlagen || 1) >= Number(pvn[1]) || !!(this._cfg || {})[key];
    }
    if (key === "haus_verbrauch") return c.solar;
    if (key === "strompreis_dyn") return c.dyn && ((this._settings || {}).tarif_quelle || "sensor") === "sensor";
    {
      const st = this._settings || {};
      if (key.startsWith("wp_sg")) return c.heiz && (!!Number(st.wp_sg_aktiv) || c.kessel === "wp" || (!!Number(st.ep_aktiv) && !!Number(st.ep_wp)));
      if (["wp_leistung", "wp_betrieb"].includes(key)) return c.heiz && (!!Number(st.wp_sg_aktiv) || !!Number(st.wp_puffer) || c.kessel === "wp");
      if (["wp_vorlauf", "wp_ruecklauf", "wp_waerme", "wp_durchfluss", "wp_strom_kwh", "wp_waerme_kwh"].includes(key)) return c.heiz && !!Number(st.wp_puffer);
      if (["wp_soll", "wp_ww_laden", "wp_legionellen"].includes(key)) return c.heiz && !!Number(st.wp_puffer) && c.kessel !== "wp";
      if (key === "wp_freigabe") return c.heiz && !!Number(st.wp_puffer) && (st.wp_steuerung || "sg") === "schalter";
      if (key.startsWith("st_")) return c.heiz && !!Number(st.st_aktiv);
      const hk = key.match(/^hk([23])_/);
      if (hk) return c.heiz && Number(st.hk_anzahl || 1) >= Number(hk[1]);
      if (key.startsWith("puffer3_")) return c.puffer && Number(st.puffer_anzahl || 2) >= 3;
    }
    {
      const st = this._settings || {};
      const art = st.ep_akku_art || "keine";
      const ep = !!Number(st.ep_aktiv);
      if (key === "netzladen_schalter") return c.speicher && ((c.dyn && !!Number(st.netzladen_aktiv)) || (ep && ["schalter", "reserve"].includes(art)));
      if (key === "akku_entladesperre") return c.speicher && ep && art === "schalter";
      if (key === "akku_modus") return c.speicher && ep && art === "select";
      if (key === "akku_reserve") return c.speicher && ep && art === "reserve";
      if (key.startsWith("akku_skript_")) return c.speicher && ep && art === "skripte";
    }
    const brenner = ["oel", "gas", "wp", "pellets"].includes(c.kessel);
    const R = {
      puffer_oben: c.puffer, puffer_unten: c.puffer, puffer1_oben: c.puffer, puffer1_unten: c.puffer,
      hk_vorlauf: c.ohnePuffer, hk_ruecklauf: c.ohnePuffer,
      heiz_vorlauf: c.heiz, heiz_ruecklauf: c.heiz, puffer_heiz_vorlauf: c.puffer, heiz_durchfluss: c.heiz,
      oel_fuellstand: c.kessel === "oel" || !!Number((this._settings || {}).oel_tank_l),
      oel_abstand: c.kessel === "oel" || !!Number((this._settings || {}).oel_tank_l),
      wasser1: c.hydro, wasser2: c.hydro, durchfluss: c.hydro, fluid_temp: c.hydro, miner_vl: c.hydro, miner_rl: c.hydro, wt_vl: c.puffer, wt_rl: c.puffer,
      kuehlpumpe: c.hydro, pumpe2: c.puffer, pumpe_kuehler: c.hydro,
      oel_vorlauf: c.puffer && c.kessel !== "keiner", oel_ruecklauf: c.puffer && c.kessel !== "keiner", oel_leistung: brenner, oel_brenner: brenner,
      gas_zaehler: c.kessel === "gas",
      ventil: c.puffer, zirkpumpe: c.heiz, aussentemp: c.heiz, wetter: c.heiz,
      betriebsart: c.heiz, heizbedarf: c.heiz,
      p14a_signal: !!Number((this._settings || {}).p14a_aktiv),
    };
    return R[key] ?? true;
  }

  /* Einfache Oberfläche (nur Mining & Solar): Heizungsseiten ausblenden */
  _einfach() {
    const a = (this._settings || {}).ansicht || "auto";
    if (a === "mining") return true;
    if (a === "voll") return false;
    const an = this._hass && this._hass.states["select.s21_heizung_anwendung"];
    return !!an && an.state === "Überschuss-Mining";
  }

  _ansichtAnwenden() {
    const e = this._einfach();
    const s = this._settings || {};
    const aus = (v) => Number(s[`f_${v}`] ?? 1) === 0;
    const weg = { anlage: e || aus("anlage"), hand: (e && !Number(s.hand_immer)) || aus("hand"), raeume: (e && !Number(s.raeume_aktiv)) || aus("raeume") };
    ["haus", "sicherheit", "heizopt", "fahrplan", "zuhause", "haushalt", "solar", "mining", "auswertung", "labor"].forEach((v) => (weg[v] = aus(v)));
    const ohneMiner = Number(s.hat_miner ?? 1) === 0;
    this.classList.toggle("ohne-miner", ohneMiner);
    if (ohneMiner) ["mining", "labor"].forEach((v) => (weg[v] = true));
    weg.strategie = !Number(s.wp_puffer) || s.kessel === "wp" || this._ueb() || ohneMiner;
    (this._navStandard ? this._navStandard() : []).forEach((v) => {
      if (!(v in weg)) weg[v] = false;
    });
    (s.nav_aus || []).forEach((v) => {
      if (!["settings", "display", "geraete"].includes(v)) weg[v] = true;
    });
    weg.geraete = !(this._hass && this._hass.user && this._hass.user.is_admin);
    weg.speicher = !(Number(s.hat_speicher) || (this._cfg || {}).speicher_soc || (s.geraete || []).some((g) => g.art === "speicher") || (s.ep_akku_art && s.ep_akku_art !== "keine"));
    if (this._boxAnwenden) this._boxAnwenden();
    const sig = JSON.stringify([weg, s.nav_reihe || []]);
    if (sig === this._ansichtSig) return;
    if (this._navOrdnen) this._navOrdnen();
    this._ansichtSig = sig;
    Object.entries(weg).forEach(([v, aus]) => {
      const b = this.shadowRoot.querySelector(`.nav [data-view="${v}"]`);
      if (b) b.hidden = aus;
    });
    if (weg[this._view]) this._setView("overview");
  }

  _fieldVisible(key) {
    const c = this._ctx();
    const k = c.kessel;
    if (["oelpreis", "oel_kwh_liter", "kesselwirkungsgrad"].includes(key)) return k === "oel" || (c.heiz && k === "keiner" && !c.kamin);
    if (key === "oel_duese_lh") return k === "oel";
    if (["gaspreis", "gas_wirkungsgrad", "gas_kwh_m3"].includes(key)) return k === "gas";
    if (key === "wp_jaz") return k === "wp" || !!Number((this._settings || {}).wp_sg_aktiv);
    if (key === "wp_strompreis") return k === "wp";
    if (["pelletpreis", "pellet_kwh_kg", "pellet_wirkungsgrad"].includes(key)) return k === "pellets";
    if (key === "fw_preis") return k === "fernwaerme";
    if (key === "gas_leistung_kw") return ["gas", "wp", "pellets"].includes(k);
    if (["oel_watt_an", "oel_watt_aus"].includes(key)) return ["oel", "gas", "wp", "pellets"].includes(k);
    if (["holzpreis_rm", "holz_kwh_rm", "kamin_wirkungsgrad"].includes(key) || key.startsWith("kamin_")) return c.kamin;
    if (key.startsWith("ww_")) return c.ww;
    {
      const spn = key.match(/^speicher([2-5])_(kwh|vorzeichen)$/);
      if (spn) return c.speicher && (!!(this._cfg || {})[`speicher${spn[1]}_soc`] || this._spNSichtbar(Number(spn[1])));
    }
    if (key === "speicher_anzahl") return c.speicher;
    if (key === "pv_anlagen") return true;
    if (key.startsWith("speicher_")) return c.speicher;
    if (key === "tarif_netto") return c.dyn;
    if (key === "tarif_aufschlag_ct") return c.dyn && !!Number((this._settings || {}).tarif_netto);
    if (key === "prog_quelle") return true;
    {
      const st = this._settings || {};
      const eigen = st.prog_quelle !== "extern";
      const m = key.match(/^a([1-5])_(richtungen|kwp|neigung|ausrichtung|wr_max_kw)([12])?$/);
      if (m) {
        const n = Number(m[1]);
        if (!eigen || n > Number(st.pv_anlagen || 1)) return false;
        if (m[3] === "2") return Number(st[`a${n}_richtungen`] || 1) >= 2;
        return true;
      }
      if (["prog_modell", "pv_verlust", "prog_lernen"].includes(key)) return eigen;
    }
    if (["pv_kosten", "pv_seit", "co2_g_kwh", "solar_tipp", "solar_tipp_w", "pv_check", "pv_check_grenze"].includes(key)) return c.solar;
    if (key === "speicher_max_w") return c.speicher && c.solar;
    if (key === "netzladen_aktiv") return c.dyn && c.speicher && c.solar && !Number((this._settings || {}).ep_aktiv);
    if (key.startsWith("netzladen_")) return c.dyn && c.speicher && c.solar && !!Number((this._settings || {}).netzladen_aktiv) && !Number((this._settings || {}).ep_aktiv);
    if (key.startsWith("ep_")) {
      const st = this._settings || {};
      const wp = c.heiz && (c.kessel === "wp" || !!Number(st.wp_puffer) || !!Number(st.wp_sg_aktiv));
      if (key === "ep_aktiv") return c.speicher || wp;
      if (!Number(st.ep_aktiv)) return false;
      const art = st.ep_akku_art || "keine";
      if (key.startsWith("ep_sel_")) return c.speicher && art === "select";
      if (key === "ep_reserve_normal") return c.speicher && art === "reserve";
      if (key === "ep_wirkungsgrad_auto" || key.startsWith("notstrom_")) return c.speicher;
      if (["ep_akku_art", "ep_netzladen", "ep_ziel_soc", "ep_min_soc", "ep_lade_w", "ep_entlade_w", "ep_wirkungsgrad", "ep_verschleiss_ct"].includes(key)) return c.speicher;
      if (key === "ep_wp") return wp;
      if (key === "ep_wp_sperren") return wp && !!Number(st.ep_wp) && !!((this._cfg || {}).wp_sg1 || (this._cfg || {}).wp_sg2);
      if (key.startsWith("ep_wp_")) return wp && !!Number(st.ep_wp);
      if (key === "ep_raeume") return wp && !!Number(st.raeume_aktiv);
      if (key.startsWith("ep_raum_")) return wp && !!Number(st.raeume_aktiv) && !!Number(st.ep_raeume);
      return true;
    }
    if (["puffer_liter", "puffer_min_nutz", "puffer_min_unten", "ventil_invert", "push_haehne"].includes(key)) return c.puffer;
    if (key.startsWith("vorheiz_")) return c.heiz;
    const st = this._settings || {};
    if (key === "ueb_probe_w") return (st.einspeise_art || (Number(st.einspeise_limit_w) > 0 ? "watt" : "keine")) !== "keine";
    if (key === "einspeise_pct") return st.einspeise_art === "prozent";
    if (key === "einspeise_limit_w") return st.einspeise_art === "watt" || (!st.einspeise_art && Number(st.einspeise_limit_w) > 0);
    if (key === "einspeise_art") return true;
    if (key.startsWith("f_")) return true;
    if (["neg_schwelle_ct", "neg_push"].includes(key)) return c.dyn && !!Number(st.neg_aktiv ?? 1);
    if (key === "neg_aktiv") return c.dyn;
    if (key.startsWith("aufstell_")) return !!(this._cfg || {}).aufstell_temp;
    if (key === "klappe_aktiv") return !!(this._cfg || {}).abluft_klappe;
    if (key.startsWith("klappe_")) return !!(this._cfg || {}).abluft_klappe && !!Number(st.klappe_aktiv);
    if (["heizgrenze", "saison_sommer"].includes(key)) return !!Number(st.saison_auto);
    if (key === "ziel_sats_woche") return !!Number(st.abzeichen_aktiv ?? 1);
    if (["bericht_uhr", "bericht_min"].includes(key)) return !!Number(st.bericht_aktiv);
    if (key.startsWith("fuehler_") && key !== "fuehler_check") return !!Number(st.fuehler_check ?? 1);
    if (key.startsWith("ueb_") || key === "einspeise_limit_w") return c.ueb;
    if (key === "luft_max_temp") return c.ueb && !c.hydro;
    if (key === "spreizung_max" || key === "push_pumpe") return c.hydro;
    if (["hand_zurueck_h", "pumpe_wartung_h", "pumpe_takt_max"].includes(key)) return !this._luft();
    {
      const st = this._settings || {};
      const m = key.match(/^hk([123])_art$/);
      if (m) return c.heiz && Number(m[1]) <= Number(st.hk_anzahl || 1);
      if (key === "puffer_anzahl" || key === "hk_anzahl" || key === "st_aktiv") return c.heiz;
      if (key.startsWith("st_")) return c.heiz && !!Number(st.st_aktiv);
      if (key === "wp_puffer") return c.heiz && c.puffer;
      if (key === "wp_puffer_nr" || key === "wp_puffer_liter") return c.heiz && c.puffer && !!Number(st.wp_puffer) && Number(st.puffer_anzahl || 2) > 1 && (key !== "wp_puffer_nr" || true);
      if (key.startsWith("strat_") || ["wp_steuerung", "wp_nenn_kw", "wp_cop_a2", "wp_cop_a7", "wp_vl_puffer", "wp_el_min_kw", "wp_el_max_kw", "wp_grenze_aussen", "wp_anlauf_min", "wp_netz_unter", "wp_ueberladen", "wp_ueberladen_max", "wp_ww_beste", "wp_ww_unter", "wp_legio_tag", "wp_takt_max", "wp_takt_kurz_min", "wp_vl_auto", "kv_aktiv", "kv_grenze", "kv_sturz", "kv_ziel", "wp_abtau_max", "wp_spreizung_max"].includes(key)) {
        if (!c.heiz || !Number(st.wp_puffer) || c.kessel === "wp") return false;
        if (key === "strat_schwelle_kwh") return (st.strat_modus || "auto") === "schwelle";
        if (key === "wp_netz_unter") return (st.wp_steuerung || "sg") === "schalter";
        if (key === "wp_ueberladen_max") return !!Number(st.wp_ueberladen);
        if (key === "wp_ww_unter") return !!Number(st.wp_ww_beste);
        if (key === "wp_takt_kurz_min") return Number(st.wp_takt_max) > 0;
        if (["kv_grenze", "kv_sturz", "kv_ziel"].includes(key)) return !!Number(st.kv_aktiv);
        return true;
      }
      if (key.startsWith("wp_sg") || ["wp_vorrang", "wp_puffer_max", "wp_halte_min"].includes(key)) return c.heiz && (key === "wp_sg_aktiv" || !!Number(st.wp_sg_aktiv));
      if (key.startsWith("frost_")) return !this._luft() && (key === "frost_aktiv" || !!Number(st.frost_aktiv));
      if (key.startsWith("r_spar_") && key !== "r_spar_aktiv") return !!Number(st.r_spar_aktiv);
      if (key.startsWith("r_voll_") && key !== "r_voll_aktiv") return !!Number(st.r_voll_aktiv);
      if (key.startsWith("waechter_") && key !== "waechter_aktiv") return !!Number(st.waechter_aktiv ?? 1);
      if (["pv_platz_ab", "pv_platz_max_k"].includes(key)) return !!Number(st.pv_platz_aktiv);
      if (key.startsWith("ww_hyg_") && key !== "ww_hyg_aktiv") return !!Number(st.ww_hyg_aktiv);
      if (key === "oel_warn_pct" || key === "oel_bestell_tage" || key === "oel_bestell_l") return !!Number(st.oel_tank_l);
      if (key === "oel_mess_stunde") return !!Number(st.oel_tank_l) && !!((this._cfg || {}).oel_fuellstand || (this._cfg || {}).oel_abstand);
      if (key === "oel_sensor_offset_cm") return !!((this._cfg || {}).oel_abstand);
      if (key === "holz_kwh_ster") return !!Number(st.holz_aktiv);
    }
    if (key.startsWith("drossel_")) return c.hydro && (key !== "drossel_quelle" || c.heiz);
    if (key.startsWith("p14a_") && key !== "p14a_aktiv") return !!Number((this._settings || {}).p14a_aktiv);
    return true;
  }

  _stab(t) {
    const v = this.shadowRoot.querySelector('.view[data-view="settings"]');
    if (!v) return;
    this._stabAkt = t || this._stabAkt || "anlage";
    try {
      localStorage.setItem("s21_stab", this._stabAkt);
    } catch (e) {}
    if (this._stabAkt === "check" && this._glLaden) this._glLaden();
    v.querySelectorAll("section[data-stab]").forEach((sec) => (sec.hidden = sec.dataset.stab !== this._stabAkt));
    v.querySelectorAll("[data-stab-btn]").forEach((b) => b.classList.toggle("sel", b.dataset.stabBtn === this._stabAkt));
    if (this._stabAkt === "check" && this._hass) this._protokoll();
  }

  _buildSettingsForm() {
    const form = this.$ && this.$("bz-fields");
    if (!form) return;
    let html = "";
    let sec = "";
    const notifyServices = this._hass && this._hass.services && this._hass.services.notify ? Object.keys(this._hass.services.notify).sort() : [];
    const reihe = [...new Set(SETTINGS_FIELDS.map((f) => f[0]))];
    const katVon = (sec) => (BZ_KATEGORIEN.find(([, , teile]) => teile.some((t) => sec === t || sec.startsWith(t + " – "))) || BZ_KATEGORIEN[BZ_KATEGORIEN.length - 1])[0];
    const katReihe = BZ_KATEGORIEN.map((k) => k[0]);
    const felder = [...SETTINGS_FIELDS].sort((a, b) => katReihe.indexOf(katVon(a[0])) - katReihe.indexOf(katVon(b[0])) || reihe.indexOf(a[0]) - reihe.indexOf(b[0]));
    let kat = "";
    const katDa = new Set();
    const einfach = this._einfach();
    const experte = !!Number((this._settings || {}).experte);
    let versteckt = 0;
    felder.forEach(([section, k, label, unit, step, type, selOpts]) => {
      if (!this._fieldVisible(k)) return;
      if (!experte && !BASIS.has(k) && !(type === "bool" && /(_aktiv$|^f_)/.test(k))) {
        versteckt++;
        return;
      }
      const kk = katVon(section);
      if (einfach && kk === "heizung") return;
      const MOD = { Räume: "raeume", Raumklima: "raeume", Haushalt: "haushalt", Urlaub: "haushalt", "Wetter & Müll": "zuhause", "Sats-Spardose": "mining", "Kleine Miner (Lotto / Solo)": "mining", "Abzeichen & Ziele": "mining", "Miner-Labor": "labor", "Handbetrieb & Pumpen": "hand" };
      if (MOD[section] && Number((this._settings || {})[`f_${MOD[section]}`] ?? 1) === 0) return;
      if (kk !== kat) {
        html += `${sec ? "</div></div>" : ""}${kat ? "</div>" : ""}<div class="bz-kat" data-kat="${kk}">`;
        kat = kk;
        sec = "";
        katDa.add(kk);
      }
      if (section !== sec) {
        const titel = section.replace(/^PV-Prognose – /, "");
        html += `${sec ? "</div></div>" : ""}<div class="bz-group bz-win"><div class="bz-sec">${titel}</div><div class="bz-win-body">`;
        sec = section;
      }
      const v = this._settings[k];
      if (type === "bool")
        html += `<label class="chk"><input type="checkbox" data-set="${k}" data-type="bool" ${v ? "checked" : ""}> ${label}</label>`;
      else if (type === "date") {
        const d = v > 0 ? new Date(v * 1000).toISOString().slice(0, 10) : "";
        html += `<label>${label}<span><input type="date" data-set="${k}" data-type="date" value="${d}"></span></label>`;
      } else if (type === "notify") {
        const opts = notifyServices
          .filter((n) => n !== "notify" && n !== "send_message" && n !== "persistent_notification")
          .map((n) => `<option value="${escapeHtml(n)}" ${n === v ? "selected" : ""}>${escapeHtml(n)}</option>`)
          .join("");
        const extra = v && !notifyServices.includes(v) ? `<option value="${escapeHtml(v)}" selected>${escapeHtml(v)}</option>` : "";
        html += `<label class="wide">${label}<span><select data-set="${k}" data-type="text"><option value="">– aus –</option>${extra}${opts}</select></span></label>`;
      } else if (type === "sel") {
        const opts = (selOpts || []).map(([ov, ot]) => `<option value="${ov}" ${String(v) === ov ? "selected" : ""}>${ot}</option>`).join("");
        const breit = (selOpts || []).some(([, ot]) => ot.length > 26);
        html += `<label class="${breit ? "wide" : ""}">${label}<span><select data-set="${k}" data-type="text">${opts}</select></span></label>`;
      } else if (type === "text")
        html += `<label class="wide">${label}<span><input type="text" data-set="${k}" data-type="text" value="${escapeHtml(v || "")}" spellcheck="false"></span></label>`;
      else
        html += `<label>${label}<span><input type="number" ${["wp_grenze_aussen", "kv_grenze"].includes(k) ? "" : `min="0"`} step="${step}" data-set="${k}" value="${v}"> ${unit}</span></label>`;
    });
    html += (sec ? "</div></div>" : "") + (kat ? "</div>" : "");
    const aktiv = katDa.has(this._bzKat) ? this._bzKat : [...katDa][0];
    this._bzKat = aktiv;
    const tabs = `<div class="bz-tabs">${BZ_KATEGORIEN.filter(([k]) => katDa.has(k)).map(([k, t]) => `<button data-bzkat="${k}" class="${k === aktiv ? "sel" : ""}">${t}</button>`).join("")}</div>`;
    form.innerHTML = tabs + html;
    const ba = this.$("bz-anzahl");
    if (ba) ba.textContent = experte ? "" : versteckt ? `${versteckt} Feineinstellungen ausgeblendet` : "";
    if (this.$("bz-einfach")) {
      this.$("bz-einfach").classList.toggle("sel", !experte);
      this.$("bz-alle").classList.toggle("sel", experte);
    }
    if (this._infoAnbringen) this._infoAnbringen(form);
    form.querySelectorAll(".bz-kat").forEach((d) => (d.hidden = d.dataset.kat !== aktiv));
    form.querySelectorAll('[data-set="pv_anlagen"], [data-set="speicher_anzahl"], [data-set$="_richtungen"], [data-set="prog_quelle"], [data-set="tarif_art"], [data-set="tarif_netto"], [data-set="ansicht"], [data-set="klappe_aktiv"], [data-set="saison_auto"], [data-set="neg_aktiv"], [data-set="abzeichen_aktiv"], [data-set="f_raeume"], [data-set="f_haushalt"], [data-set="f_zuhause"], [data-set="f_mining"], [data-set="f_hand"], [data-set="f_anlage"], [data-set="einspeise_art"], [data-set="bericht_aktiv"], [data-set="fuehler_check"], [data-set="hk_anzahl"], [data-set="st_aktiv"], [data-set="wp_sg_aktiv"], [data-set="wp_puffer"], [data-set="strat_modus"], [data-set="wp_steuerung"], [data-set="wp_ueberladen"], [data-set="wp_ww_beste"], [data-set="wp_takt_max"], [data-set="kv_aktiv"], [data-set="frost_aktiv"], [data-set="r_spar_aktiv"], [data-set="r_voll_aktiv"], [data-set="pv_platz_aktiv"], [data-set="waechter_aktiv"], [data-set="ww_hyg_aktiv"], [data-set="oel_tank_l"], [data-set="holz_aktiv"]').forEach((sel) =>
      sel.addEventListener("change", () => {
        this._settings = { ...this._settings, ...this._settingsEntwurf() };
        this._buildSettingsForm();
      })
    );
    form.querySelectorAll("[data-bzkat]").forEach((b) =>
      b.addEventListener("click", () => {
        this._bzKat = b.dataset.bzkat;
        try {
          localStorage.setItem("s21_bzkat", this._bzKat);
        } catch (e) {}
        form.querySelectorAll("[data-bzkat]").forEach((x) => x.classList.toggle("sel", x === b));
        form.querySelectorAll(".bz-kat").forEach((d) => (d.hidden = d.dataset.kat !== this._bzKat));
      })
    );
  }

  async _putSettings(settings) {
    const msg = this.$("bz-msg");
    try {
      const r = await this._hass.callWS({ type: "s21_heizung/set_settings", settings });
      const ibChanged = "inbetriebnahme" in settings && settings.inbetriebnahme !== this._settings.inbetriebnahme;
      const nChanged = "miner_anzahl" in settings && Number(settings.miner_anzahl) !== Number(this._settings.miner_anzahl);
      this._settings = { ...SETTINGS_DEFAULT, ...r.settings };
      if (this._beobBanner) this._beobBanner();
      if (nChanged) {
        this._buildEditor();
        this._buildSettingsForm();
        this._histAt = 0;
        this._statsAt = 0;
        this._rangeData = {};
        this._mining = null;
        this._maybeLoadHistory();
        this._maybeLoadStats();
      }
      if (ibChanged) {
        this._yearAt = 0;
        this._statsAt = 0;
        this._maybeLoadStats();
      }
      msg.textContent = "✓ Gespeichert";
      msg.className = "ed-msg ok";
      this._update();
      return true;
    } catch (e) {
      msg.textContent = `Speichern fehlgeschlagen: ${e.message || e.code || e}`;
      msg.className = "ed-msg bad";
      alert(msg.textContent);
      return false;
    }
  }

  _settingsEntwurf() {
    const settings = {};
    this.shadowRoot.querySelectorAll("[data-set]").forEach((inp) => {
      const k = inp.dataset.set;
      const type = inp.dataset.type;
      if (type === "bool") settings[k] = inp.checked ? 1 : 0;
      else if (type === "date") settings[k] = inp.value ? Math.round(new Date(inp.value + "T00:00:00").getTime() / 1000) : 0;
      else if (type === "text") settings[k] = inp.value;
      else {
        const v = parseFloat(String(inp.value).replace(",", "."));
        if (Number.isFinite(v)) settings[k] = v;
      }
    });
    return settings;
  }

  _saveSettings() {
    const settings = {};
    this.shadowRoot.querySelectorAll("[data-set]").forEach((inp) => {
      const k = inp.dataset.set;
      const type = inp.dataset.type;
      if (type === "bool") settings[k] = inp.checked ? 1 : 0;
      else if (type === "date") settings[k] = inp.value ? Math.round(new Date(inp.value + "T00:00:00").getTime() / 1000) : 0;
      else if (type === "text") settings[k] = inp.value;
      else {
        const v = parseFloat(String(inp.value).replace(",", "."));
        if (Number.isFinite(v)) settings[k] = v;
      }
    });
    return this._putSettings(settings);
  }

  /* ----- Effizienztest ----- */
  _etFill() {
    this.shadowRoot.querySelectorAll("[data-et]").forEach((i) => (i.value = this._settings[i.dataset.et]));
    this._etDauer();
  }
  _etVals() {
    const v = {};
    this.shadowRoot.querySelectorAll("[data-et]").forEach((i) => (v[i.dataset.et] = parseFloat(i.value)));
    return v;
  }
  _etDauer() {
    const v = this._etVals();
    const lo = Math.min(v.test_min_w, v.test_max_w), hi = Math.max(v.test_min_w, v.test_max_w);
    const n = Math.floor((hi - lo) / Math.max(50, v.test_schritt_w)) + 1 + ((hi - lo) % Math.max(50, v.test_schritt_w) ? 1 : 0);
    const st = n * (v.test_durchgaenge >= 2 ? 2 : 1);
    const h = (st * Math.max(4, v.test_minuten)) / 60;
    this.$("et-dauer").innerHTML = Number.isFinite(h) ? `<b>${st} Stufen</b> · Dauer ca. <b>${fmt(h, 1)} Stunden</b>` : "";
  }
  async _testStart() {
    const m = this.$("et-msg");
    const v = this._etVals();
    if (!Object.values(v).every(Number.isFinite)) {
      m.textContent = "Bitte alle Felder ausfüllen";
      m.className = "ed-msg bad";
      return;
    }
    if (!(await this._putSettings(v))) return;
    try {
      await this._hass.callWS({ type: "s21_heizung/test", aktion: "start" });
      m.textContent = "✓ Test gestartet";
      m.className = "ed-msg ok";
    } catch (e) {
      m.textContent = e.message || String(e);
      m.className = "ed-msg bad";
    }
  }
  _renderTest(force = false) {
    const modal = this.$("et-modal");
    if (!modal || modal.hidden) return;
    const sa = (this.st("status") || {}).attributes || {};
    const e = sa.effizienztest || {};
    const sig = JSON.stringify(e) + this._settings.sweet_spot_w;
    if (!force && sig === this._etSig) return;
    this._etSig = sig;
    this.$("et-start").disabled = !!e.laeuft;
    this.$("et-stop").disabled = !e.laeuft;
    let prog = "";
    if (e.laeuft) {
      const p = ((e.stufe - 1) / Math.max(1, e.stufen)) * 100;
      const rest = e.rest_s != null ? `${Math.floor(e.rest_s / 3600)} h ${String(Math.round((e.rest_s % 3600) / 60)).padStart(2, "0")} min` : "–";
      prog = `<div class="et-bar"><div style="width:${p}%"></div></div><div class="dim">Stufe ${e.stufe} von ${e.stufen} · gerade <b>${fmt(e.ziel_w)} W</b> · noch ca. ${rest}</div>`;
    } else if (e.grund) prog = `<div class="dim">Letzter Test${e.gestartet ? ` (${escapeHtml(e.gestartet)}${e.beendet ? " – " + escapeHtml(e.beendet) : ""})` : ""}: ${escapeHtml(e.grund)}</div>`;
    this.$("et-prog").innerHTML = prog;
    const pts = e.punkte || [];
    if (!pts.length) {
      this.$("et-res").innerHTML = e.laeuft ? `<p class="dim">Die ersten Messwerte erscheinen nach der ersten Stufe.</p>` : "";
      return;
    }
    const W = 640, H = 230, P = { l: 50, r: 14, t: 14, b: 30 };
    const xs = pts.map((p) => p.ziel), ys = pts.map((p) => p.jth);
    const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys) * 0.97, y1 = Math.max(...ys) * 1.03;
    const X = (v) => P.l + ((W - P.l - P.r) * (v - x0)) / Math.max(1, x1 - x0), Y = (v) => P.t + ((H - P.t - P.b) * (1 - (v - y0) / Math.max(0.01, y1 - y0)));
    let g = "";
    for (let k = 0; k <= 3; k++) {
      const v = y0 + ((y1 - y0) * k) / 3;
      g += `<line class="gl" x1="${P.l}" x2="${W - P.r}" y1="${Y(v)}" y2="${Y(v)}"/><text class="axis" x="${P.l - 6}" y="${Y(v) + 4}" text-anchor="end">${fmt(v, 1)}</text>`;
    }
    pts.forEach((p) => (g += `<text class="axis" x="${X(p.ziel)}" y="${H - 8}" text-anchor="middle">${fmt(p.ziel)}</text>`));
    g += `<polyline fill="none" stroke="var(--s21-orange)" stroke-width="2.5" points="${pts.map((p) => `${X(p.ziel)},${Y(p.jth)}`).join(" ")}"/>`;
    pts.forEach((p) => (g += `<circle cx="${X(p.ziel)}" cy="${Y(p.jth)}" r="${p.ziel === e.sweet_w ? 8 : 4.5}" fill="${p.ziel === e.sweet_w ? "var(--s21-ok)" : "var(--s21-orange)"}"/>`));
    const rows = pts
      .map((p) => `<tr class="${p.ziel === e.sweet_w ? "best" : ""}"><td>${fmt(p.ziel)} W</td><td>${fmt(p.w)} W</td><td>${fmt(p.ths, 1)} TH/s</td><td>${fmt(p.jth, 2)} J/TH</td><td>${p.temp != null ? fmt(p.temp, 0) + " °C" : "–"}</td></tr>`)
      .join("");
    const take = e.sweet_w && !e.laeuft ? `<div class="et-best">Sweet Spot: <b>${fmt(e.sweet_w)} W</b> · ${fmt(e.sweet_jth, 2)} J/TH · ${fmt(e.sweet_ths, 1)} TH/s ${Number(this._settings.sweet_spot_w) === e.sweet_w ? `<span class="badge ok">übernommen</span>` : `<button class="primary" data-take="${e.sweet_w}">Als Sweet Spot übernehmen</button>`}</div>` : "";
    this.$("et-res").innerHTML = `${take}<svg viewBox="0 0 ${W} ${H}" class="et-svg"><text class="axis" x="${P.l}" y="10">J/TH (kleiner = besser)</text>${g}</svg><div class="table-wrap"><table class="btable"><tr><th>Stufe</th><th>gemessen</th><th>Hashrate</th><th>Effizienz</th><th>Ø Temp.</th></tr>${rows}</table></div>`;
  }

  /* ----- Miner-Labor ----- */
  _renderLabor() {
    if (!this.$("lb-prof")) return;
    const sa = (this.st("status") || {}).attributes || {};
    const lab = sa.labor || {};
    const set = (k, html) => {
      const el = this.$(k);
      if (el && el.innerHTML !== html) el.innerHTML = html;
    };
    /* Profil */
    const prof = (this.st("profil") && this.st("profil").state) || sa.profil || "Normal";
    const akt = sa.profil_aktiv || prof;
    this.$("lb-prof").querySelectorAll("[data-prof]").forEach((b) => b.classList.toggle("sel", b.dataset.prof === prof));
    this._set("lb-prof-badge", prof === "Auto" ? `Auto → ${akt}` : prof);
    const txt = {
      Eco: "Eco: höchstens die effizienteste Leistung (Sweet Spot oder eigener Wert) – weniger Strom je TH.",
      Normal: "Normal: Regelung wie eingestellt, Handbetrieb mit der Handleistung.",
      Turbo: "Turbo: volle Leistung erlaubt, Wärmevorrang mit Maximalleistung, keine Sweet-Spot-Bremse.",
      Auto: "Auto: Turbo bei kaltem Puffer und viel PV, Eco nachts (22–6 Uhr) und im Kühlerbetrieb, sonst Normal.",
    }[prof];
    this._set("lb-prof-txt", `${txt} Höchstleistung gerade: ${fmt(Number(sa.profil_max_w))} W je Miner.`);
    /* Wächter */
    const wa = lab.wache || {};
    const wz = wa.zustand || "–";
    const wb = this.$("lb-wa-badge");
    wb.textContent = { ok: "alles gut", beobachtet: "beobachtet", eingriff: "greift ein", aus: "aus" }[wz] || wz;
    wb.className = `badge ${wz === "ok" ? "ok" : wz === "aus" ? "" : "warn"}`;
    const ns = (wa.neustarts || []).slice().reverse();
    set(
      "lb-wa",
      `<p class="dim small">Zieht ein Miner Strom, liefert aber keine Hashrate, meldet der Wächter das ${this._settings.wache_neustart ? "und startet ihn neu – erst über den Schalter, danach per IP" : "per Push (automatischer Neustart ist aus)"}. Frist: ${fmt(this._settings.wache_min)} min.</p>` +
        (ns.length ? `<table class="btable"><tr><th>Wann</th><th>Miner</th><th>Aktion</th></tr>${ns.map((n) => `<tr><td>${escapeHtml(n.wann)}</td><td>${escapeHtml(n.miner)}</td><td>${escapeHtml(n.art)}</td></tr>`).join("")}</table>` : `<p class="dim">Noch kein Eingriff nötig.</p>`)
    );
    /* Effizienztest */
    const et = sa.effizienztest || {};
    const sw = Number(this._settings.sweet_spot_w) || 0;
    const eb = this.$("lb-et-badge");
    eb.textContent = et.laeuft ? `läuft · Stufe ${et.stufe}/${et.stufen}` : sw ? `Sweet Spot ${fmt(sw)} W` : et.sweet_w ? "gefunden – im Test übernehmen" : "noch nicht ermittelt";
    eb.className = `badge ${et.laeuft || (!sw && et.sweet_w) ? "warn" : sw ? "ok" : ""}`;
    let etHtml;
    if (et.laeuft) {
      const p = ((et.stufe - 1) / Math.max(1, et.stufen)) * 100;
      etHtml = `<p>Gerade: <b>${fmt(et.ziel_w)} W</b> · noch ca. <b>${fmt((et.rest_s || 0) / 3600, 1)} h</b></p><div class="et-bar"><div style="width:${p}%"></div></div>`;
    } else {
      const pts = et.punkte || [];
      const best = pts.find((x) => x.ziel === et.sweet_w);
      const lo = pts.length ? Math.min(...pts.map((q) => q.jth)) : 0;
      const hi = pts.length ? Math.max(...pts.map((q) => q.jth)) : 1;
      etHtml = pts.length
        ? `<p>Letzter Test ${escapeHtml(et.gestartet || "")}${et.beendet ? ` – ${escapeHtml(et.beendet)}` : ""}: ${escapeHtml(et.grund || "")}. ${best ? `Beste Effizienz bei <b>${fmt(best.ziel)} W</b> mit <b>${fmt(best.jth, 2)} J/TH</b> (${fmt(best.ths, 1)} TH/s).` : ""}</p>
           <div class="et-mini">${pts.map((x) => `<div class="${x.ziel === et.sweet_w ? "best" : ""}" title="${fmt(x.ziel)} W: ${fmt(x.jth, 2)} J/TH"><i style="height:${20 + 80 * (hi > lo ? (hi - x.jth) / (hi - lo) : 1)}%"></i><span>${fmt(x.ziel)}</span></div>`).join("")}</div>
           <p class="dim small">Balken je Leistungsstufe in W – je höher, desto effizienter. Grün = Sweet Spot. Ihn nutzen das Eco-Profil und – wenn eingeschaltet – die Begrenzung des Netzstrom-Anteils.</p>`
        : `<p class="dim">Der Test fährt den Miner über etwa 5–6 Stunden durch alle Leistungsstufen – erst aufwärts, dann abwärts – und findet die Leistung mit der besten Effizienz (J/TH). Das Ergebnis nutzt das Eco-Profil.</p>`;
    }
    set("lb-et", etHtml);
    /* Hashboards */
    const boards = [1, 2, 3].map((n) => ({ n, t: this.num(`board${n}_temp`), h: this.num(`board${n}_hash`), f: this.num(`board${n}_freq`), v: this.num(`board${n}_volt`), c: this.num(`board${n}_chips`) }));
    const hs = boards.map((b) => b.h).filter(Number.isFinite);
    const avg = hs.length ? hs.reduce((a, b) => a + b, 0) / hs.length : NaN;
    const maxC = Math.max(...boards.map((b) => (Number.isFinite(b.c) ? b.c : 0)));
    const weak = (lab.board || {}).schwach;
    const hb = this.$("lb-hb-badge");
    hb.textContent = weak ? `Board ${weak} schwächelt` : hs.length ? "alle Boards gleichmäßig" : "keine Daten";
    hb.className = `badge ${weak ? "warn" : hs.length ? "ok" : ""}`;
    const onM = this.on("miner_switch") || this.num("leistung") > 200;
    const cols = 18;
    const hbHtml = boards
      .map((b) => {
        const rows = Math.ceil((Number.isFinite(b.c) && maxC ? maxC : 108) / cols);
        const total = rows * cols;
        const working = Number.isFinite(b.c) && maxC ? Math.round((b.c / maxC) * total) : total;
        const col = tempColor(b.t);
        let cells = "";
        for (let i = 0; i < total; i++) {
          const x = (i % cols) * 14 + 2;
          const y = Math.floor(i / cols) * 14 + 2;
          const dead = i >= working;
          cells += `<rect x="${x}" y="${y}" width="11" height="11" rx="2" fill="${dead ? "#3a3d45" : col}" class="${dead ? "" : "chip"}" style="animation-delay:${((i * 37) % 23) / 10}s"/>`;
        }
        const dev = Number.isFinite(b.h) && Number.isFinite(avg) && avg > 0 ? ((b.h - avg) / avg) * 100 : NaN;
        return `<div class="hb ${weak === b.n ? "weak" : ""}">
          <div class="hb-head"><b>Board ${b.n}</b><span>${Number.isFinite(dev) ? `${dev >= 0 ? "+" : "−"}${fmt(Math.abs(dev), 1)} %` : ""}</span></div>
          <svg viewBox="0 0 ${cols * 14 + 2} ${rows * 14 + 2}" class="hb-svg ${onM ? "on" : ""}" style="--speed:${Number.isFinite(b.h) && b.h > 0 ? Math.max(0.6, 3 - b.h / 30) : 0}s">${cells}</svg>
          <div class="hb-facts"><span>${fmt(b.t)} °C</span><span>${fmt(b.h, 1)} ${this.unit(`board${b.n}_hash`, "TH/s")}</span><span>${fmt(b.f)} MHz</span><span>${fmt(b.v, 1)} V</span><span>${fmt(b.c)} Chips</span></div>
        </div>`;
      })
      .join("");
    set("lb-hb", hbHtml + `<p class="dim small">Farbe = Board-Temperatur, Flimmern = Hashrate. Graue Felder: weniger aktive Chips als beim besten Board. Werte je Board, nicht je Chip.</p>`);
    /* Solo-Lotto */
    const b = this._btc;
    let ths = 0;
    for (let k = 1; k <= this._minerN(); k++) {
      const r = k === 1 ? "hashrate" : `m${k}_hashrate`;
      if (this.avail(r)) ths += this.num(r) * ({ "gh/s": 1e-3, "ph/s": 1e3 }[(this.unit(r, "TH/s") || "").toLowerCase()] || 1);
    }
    if (b && b.diff > 0 && ths > 0) {
      const H = ths * 1e12;
      const sPerBlock = (b.diff * 2 ** 32) / H;
      const pDay = 1 - Math.exp(-86400 / sPerBlock);
      const pYear = 1 - Math.exp(-31557600 / sPerBlock);
      const years = sPerBlock / 31557600;
      const share = b.net > 0 ? H / b.net : NaN;
      const prize = b.reward * b.eur;
      this._set("lb-lo-src", `Netz: ${fmt(b.net / 1e18, 0)} EH/s · Belohnung ${fmt(b.reward, 3)} BTC`);
      set(
        "lb-lo",
        `<div class="lo-grid">
          <div><span>Dein Anteil am Netz</span><b>${Number.isFinite(share) ? fmt(share * 1e6, 3) : "–"}</b><small>ppm (Millionstel)</small></div>
          <div><span>Chance pro Tag</span><b>1 : ${fmt(1 / pDay, 0)}</b><small>${fmt(pDay * 100, 4)} %</small></div>
          <div><span>Chance pro Jahr</span><b>${fmt(pYear * 100, 2)} %</b><small>1 : ${fmt(1 / pYear, 0)}</small></div>
          <div><span>Im Schnitt ein Block alle</span><b>${years >= 1000 ? fmt(years / 1000, 1) + " Tsd." : fmt(years, 0)} Jahre</b><small>bei ${fmt(ths, 1)} TH/s</small></div>
          <div class="prize"><span>Hauptgewinn</span><b>${fmt(prize, 0)} €</b><small>${fmt(b.reward, 3)} BTC inkl. Gebühren</small></div>
        </div>
        <p class="dim small">Beim Solo-Mining bekommst du alles oder nichts: Findet dein Miner einen Block, gehört dir die ganze Belohnung – sonst gibt es nichts. Mit „Auf Solo umstellen“ wechselt dein Miner per Klick auf den Solo-Pool – und genauso zurück. Zahlen gerechnet aus Netz-Schwierigkeit und deiner aktuellen Hashrate.</p>`
      );
    } else set("lb-lo", `<p class="dim">${b ? "Warte auf Hashrate – der Miner muss laufen." : "Bitcoin-Netzdaten werden geladen …"}</p>`);
    this._renderLotto();
    this._renderBraiinsLabor();
    /* Erfolge */
    const er = lab.erfolge || [];
    const done = er.filter((e) => e.am).length;
    this._set("lb-er-badge", `${done} / ${er.length}`);
    const unitFmt = (v, u) => (u === "€" ? `${fmt(v, 2)} €` : u === "sats" ? `${fmt(v)} sats` : `${fmt(v, u === "kWh" || u === "h" ? 0 : 0)} ${u}`);
    set(
      "lb-er",
      er.length
        ? er
            .map((e) => {
              const p = Math.max(0, Math.min(1, e.stand / e.ziel));
              return `<div class="bdg ${e.am ? "got" : ""}"><div class="bdg-ic">${e.am ? "🏆" : "🔒"}</div><div class="bdg-t">${escapeHtml(e.titel)}</div><div class="bdg-s">${e.am ? `seit ${escapeHtml(e.am)}` : `${unitFmt(e.stand, e.einheit)} von ${unitFmt(e.ziel, e.einheit)}`}</div><div class="bar"><div style="width:${p * 100}%"></div></div></div>`;
            })
            .join("")
        : `<p class="dim">Wird nach dem Update gesammelt.</p>`
    );
    /* Rekorde */
    const re = lab.rekorde || {};
    const RE = [["max_hashrate", "Höchste Hashrate", "TH/s", 1], ["max_leistung", "Höchste Leistung", "W", 0], ["max_puffer", "Wärmster Puffer oben", "°C", 1], ["bester_tag_eur", "Bester Tag (Ertrag)", "€", 2], ["bester_tag_kwh", "Meiste Wärme an einem Tag", "kWh", 1], ["laengste_laufzeit_h", "Längste Laufzeit am Stück", "h", 1]];
    set("lb-re", `<table class="btable">${RE.map(([k, t, u, d]) => `<tr><td>${t}</td><td><b>${re[k] ? `${fmt(Number(re[k].wert), d)} ${u}` : "–"}</b>${re[k] ? `<br><small class="dim">${escapeHtml(re[k].wann)}</small>` : ""}</td></tr>`).join("")}</table>`);
    const z = lab.zaehler || {};
    const h = lab.heute || {};
    set(
      "lb-ge",
      `<table class="btable">
        <tr><td>Bitcoin erheizt</td><td><b>${fmt(z.sats || 0)} sats</b></td></tr>
        <tr><td>Bitcoin-Ertrag</td><td><b>${fmt(z.ertrag_eur || 0, 2)} €</b></td></tr>
        <tr><td>Gewinn nach Netzstrom</td><td><b>${fmt(z.gewinn_eur || 0, 2)} €</b></td></tr>
        <tr><td>Wärme in den Puffer</td><td><b>${fmt(z.waerme_kwh || 0, 0)} kWh</b></td></tr>
        <tr><td>Strom verbraucht</td><td><b>${fmt(z.strom_kwh || 0, 0)} kWh</b></td></tr>
        <tr><td>Betriebsstunden</td><td><b>${fmt(z.stunden || 0, 0)} h</b></td></tr>
        ${this._settings.oel_aktiv ? `<tr><td>Tage ohne Brenner (am Stück)</td><td><b>${fmt(z.oelfrei_tage || 0)}</b></td></tr>` : ""}
        <tr><td>Heute</td><td><b>${fmt(h.eur || 0, 2)} € · ${fmt(h.kwh || 0, 1)} kWh</b></td></tr>
      </table><p class="dim small">Gezählt ab Version 1.3.</p>`
    );
  }

  /* ----- Solo-Lotto & Braiins direkt (Labor) ----- */
  _loMsg(text, cls = "") {
    const el = this.$("lo-msg");
    if (!el) return;
    el.textContent = text;
    el.className = `ed-msg ${cls}`;
  }

  async _loadDirektInfo(force = false) {
    if (!this._hass || this._dkInfoBusy) return;
    if (!force && Date.now() - (this._dkInfoAt || 0) < 20000) return;
    this._dkInfoBusy = true;
    this._dkInfoAt = Date.now();
    try {
      this._direkt = await this._hass.callWS({ type: "s21_heizung/braiins_info" });
    } catch (e) {
      /* ältere Version oder nicht eingerichtet */
    }
    this._dkInfoBusy = false;
    this._renderBraiinsLabor();
  }

  _renderBraiinsLabor() {
    const box = this.$("lb-bx");
    if (!box) return;
    const d = this._direkt || {};
    const nrs = Object.keys(d).sort();
    const badge = this.$("lb-bx-badge");
    if (!nrs.length) {
      badge.textContent = "nicht verbunden";
      badge.className = "badge";
      const html = `<p class="dim">Verbinde deinen Miner unter Einstellungen → „Miner verbinden“ (Verbindung „Braiins OS+ API“). Dann siehst du hier Tuner-Status, Fehler in Klartext und kannst die Such-LED einschalten.</p>`;
      if (box.innerHTML !== html) box.innerHTML = html;
      return;
    }
    let fehlerN = 0;
    const tunerCls = (t) => ({ stabil: "ok", tunt: "warn", Vorheizen: "warn", Fehler: "bad", aus: "" })[t] ?? "";
    const tunerTxt = (t) =>
      ({
        stabil: "Autotuning fertig – der Miner läuft mit den eingelernten Frequenzen.",
        tunt: "Autotuning läuft – Hashrate und Effizienz schwanken noch, das ist normal (kann einige Stunden dauern).",
        Vorheizen: "Der Miner heizt die Chips vor, bevor er tunt.",
        Fehler: "Das Autotuning meldet einen Fehler – Miner neu starten, sonst Leistungsziel ändern.",
        aus: "Autotuning ist ausgeschaltet.",
      })[t] || "Kein Tuner-Status (nur mit der Verbindung „Braiins OS+ API“).";
    const html = nrs
      .map((nr) => {
        const m = d[nr];
        const fl = m.fehler_liste || [];
        fehlerN += fl.length;
        const led = !!m.locate;
        const braiins = m.art === "braiins";
        const pools = (m.pools || []).map((p) => `<li class="${p.aktiv ? "akt" : ""}">${p.aktiv ? "▶" : p.alive === false ? "✕" : "·"} ${escapeHtml(p.url || "")}${p.user ? ` <span class="dim">(${escapeHtml(String(p.user).slice(0, 28))})</span>` : ""}${p.best ? ` <span class="dim">· bester Share ${escapeHtml(String(p.best))}</span>` : ""}</li>`).join("");
        const fehler = fl.length
          ? `<ul class="bx-err">${fl
              .map(
                (e) =>
                  `<li><b>${escapeHtml(e.art || "Meldung")}</b>${e.teile && e.teile.length ? ` · ${escapeHtml(e.teile.join(", "))}` : ""}<br><span>${escapeHtml(e.text || "")}</span>${e.rat ? `<br><small class="dim">👉 ${escapeHtml(e.rat)}</small>` : ""}${e.hinweis ? `<br><small class="dim">Miner: ${escapeHtml(e.hinweis)}</small>` : ""}${e.wann ? `<br><small class="dim">${escapeHtml(new Date(e.wann).toLocaleString(LOCALE))}</small>` : ""}</li>`
              )
              .join("")}</ul>`
          : `<p class="ok-line">✓ Keine Fehler gemeldet</p>`;
        return `<div class="bx">
          <div class="bx-head"><b>Miner ${nr}</b><span class="dim">${escapeHtml(m.modell || "")} ${m.version ? "· " + escapeHtml(m.version) : ""} · ${escapeHtml(m.ip || "")}</span>
            <span class="badge ${m.verbunden ? "ok" : "bad"}">${m.verbunden ? escapeHtml(m.status || "verbunden") : "offline"}</span></div>
          <div class="bx-grid">
            <div><span>Autotuning</span><b class="${tunerCls(m.tuner)}">${escapeHtml(m.tuner || "–")}</b><small class="dim">${tunerTxt(m.tuner)}</small></div>
            <div><span>Such-LED</span><b>${led ? "💡 blinkt" : "aus"}</b><small class="dim">Lässt die LED am Miner blinken, damit du ihn findest.</small>
              <button class="${led ? "ghost" : "primary"} small" data-bx="${led ? "led_aus" : "led_an"}" data-nr="${nr}" ${braiins || m.verbunden ? "" : "disabled"}>${led ? "LED aus" : "🔦 LED blinken"}</button></div>
          </div>
          ${pools ? `<div class="bx-pools"><span class="dim small">Pools</span><ul>${pools}</ul></div>` : ""}
          <div class="bx-fehler"><span class="dim small">Fehler in Klartext</span>${fehler}</div>
        </div>`;
      })
      .join("");
    badge.textContent = fehlerN ? `${fehlerN} Meldung${fehlerN > 1 ? "en" : ""}` : "alles gut";
    badge.className = `badge ${fehlerN ? "warn" : "ok"}`;
    if (box.innerHTML !== html) box.innerHTML = html;
  }

  _renderLotto() {
    const sa = (this.st("status") || {}).attributes || {};
    const lo = sa.lotto || {};
    const akt = lo.aktiv || {};
    const n = Object.keys(akt).length;
    const b = this.$("lo-badge");
    if (!b) return;
    b.textContent = n ? "🎰 läuft solo" : lo.tag ? `Lotto-Tag: ${lo.tag}` : "normaler Pool";
    b.className = `badge ${n ? "warn" : ""}`;
    this.$("lo-an").disabled = n > 0;
    this.$("lo-aus").disabled = n === 0;
    const adr = (this._settings || {}).solo_adresse;
    let html = "";
    if (n) {
      const seit = Object.values(akt)[0].seit;
      const h = seit ? (Date.now() - new Date(seit).getTime()) / 3600e3 : NaN;
      html += `<p>Solo seit <b>${seit ? new Date(seit).toLocaleString(LOCALE, { weekday: "short", hour: "2-digit", minute: "2-digit" }) : "–"}</b>${Number.isFinite(h) ? ` (${fmt(h, 1)} h)` : ""} auf <b>${escapeHtml(Object.values(akt)[0].pool || "")}</b>${Object.values(akt)[0].auto ? " · Lotto-Tag" : ""}.</p>`;
    } else if (!adr) html += `<p class="dim">Trage unten deine Bitcoin-Adresse ein – dann geht es mit einem Klick los.</p>`;
    if (lo.fehler) html += `<p class="bad-line">⚠ ${escapeHtml(lo.fehler)}</p>`;
    const v = lo.verlauf || [];
    if (v.length) html += `<p class="dim small">Zuletzt: ${v.slice().reverse().map((x) => `${escapeHtml(x.wann)} ${escapeHtml(x.was)}`).join(" · ")}</p>`;
    if (this.$("lo-state").innerHTML !== html) this.$("lo-state").innerHTML = html;
  }

  /* ----- Fahrplan heute & morgen ----- */
  _maybeFahrplan() {
    if (!this._fpAt || Date.now() - this._fpAt > 15 * 60e3) this._loadFahrplan(false);
  }

  async _loadFahrplan(neu) {
    if (!this._hass || this._fpBusy) return;
    this._fpBusy = true;
    this._fpAt = Date.now();
    try {
      this._fp = await this._hass.callWS({ type: "s21_heizung/fahrplan", neu: !!neu });
    } catch (e) {
      this._fp = { ok: false, grund: e.message || "nicht verfügbar" };
    }
    this._fpBusy = false;
    this._renderFahrplan();
  }

  _renderFahrplan() {
    const fp = this._fp;
    if (!fp) return;
    const badge = this.$("fp-badge");
    const obadge = this.$("fpo-badge");
    const box = this.$("fp-chart");
    if (!fp.ok || !(fp.stunden || []).length) {
      const t = `<p class="dim">${escapeHtml(fp.grund || "Noch kein Fahrplan.")}</p>`;
      if (box) box.innerHTML = t;
      this.$("fpo-sum").innerHTML = t;
      badge.textContent = obadge.textContent = "–";
      return;
    }
    const st = fp.stunden;
    const wd = (iso) => new Date(iso).toLocaleDateString(LOCALE, { weekday: "short" });
    const hm = (iso) => new Date(iso).toLocaleTimeString(LOCALE, { hour: "2-digit", minute: "2-digit" });
    const heuteKey = new Date(st[0].t).toDateString();
    const wann = (iso) => (new Date(iso).toDateString() === heuteKey ? `heute ${hm(iso)}` : `${wd(iso)} ${hm(iso)}`);
    const ueb = fp.anwendung === "ueberschuss";
    const tageX = fp.tage || {};
    const kx = Object.keys(tageX).sort();
    const bt = ueb ? `${fmt((tageX[kx[0]] || {}).stunden || 0, 1)} h Mining heute` : fp.kamin_ab ? `Kamin ab ${wann(fp.kamin_ab)}` : fp.voll_um ? `Puffer voll ${wann(fp.voll_um)}` : "Wärme reicht";
    badge.textContent = obadge.textContent = bt;
    badge.className = obadge.className = `badge ${!ueb && fp.kamin_ab ? "warn" : "ok"}`;
    /* Zusammenfassung (Übersicht + Seite) */
    const tage = fp.tage || {};
    const keys = Object.keys(tage).sort();
    const tile = (lbl, k) => {
      const t = tage[k] || {};
      return `<div class="gw-stat"><span>${lbl}</span><b>${fmt(t.stunden || 0, 1)} h</b><small>${fmt(t.miner_kwh || 0, 1)} kWh Miner${t.netz_kwh > 0.05 ? ` · ${fmt(t.netz_kwh, 1)} kWh Netz ≈ ${fmt(t.netz_eur != null ? t.netz_eur : t.netz_kwh * (Number(this._settings.strompreis) || 0), 2)} €` : " · nur PV"}</small></div>`;
    };
    const satsKwh = Number(((fp.rentabel || {}).sats_kwh)) || 0;
    const einsCt = Number(fp.einspeise_ct) || 0;
    const mkwh = keys.reduce((a, k) => a + ((tage[k] || {}).miner_kwh || 0) - ((tage[k] || {}).netz_kwh || 0), 0);
    const sum = ueb
      ? (keys[0] ? tile("Heute noch", keys[0]) : "") +
        (keys[1] ? tile("Morgen", keys[1]) : "") +
        `<div class="gw-stat"><span>Erwartete sats</span><b>${satsKwh ? fmt(keys.reduce((a, k) => a + ((tage[k] || {}).miner_kwh || 0), 0) * satsKwh) : "–"}</b><small>heute und morgen</small></div>` +
        `<div class="gw-stat"><span>Einspeisung stattdessen</span><b>${fmt((mkwh * einsCt) / 100, 2)} €</b><small>${fmt(mkwh, 1)} kWh PV × ${fmt(einsCt, 1)} ct</small></div>`
      : (keys[0] ? tile("Heute noch", keys[0]) : "") +
      (keys[1] ? tile("Morgen", keys[1]) : "") +
      `<div class="gw-stat"><span>Puffer voll</span><b>${fp.voll_um ? wann(fp.voll_um) : "–"}</b><small>${fp.voll_um ? "Miner regelt dann ab" : "wird bis morgen nicht voll"}</small></div>` +
      `<div class="gw-stat"><span>Kamin / Kessel nötig</span><b>${fp.kamin_ab ? wann(fp.kamin_ab) : "nicht nötig"}</b><small>${fp.kamin_ab ? `Puffer oben unter ${fmt(this._settings.puffer_min_nutz)} °C` : "bis Mitternacht morgen"}</small></div>`;
    ["fp-sum", "fpo-sum"].forEach((k) => {
      const el = this.$(k);
      if (el && el.innerHTML !== sum) el.innerHTML = sum;
    });
    if (!box) return;
    /* Diagramm */
    const hatPreis = st.some((x) => x.preis != null);
    const W = 760, L = 34, R = 34, T = 12, B = 24, PH = hatPreis ? 64 : 0;
    const H = 220 + PH;
    const yb = H - B - PH - (hatPreis ? 14 : 0); /* Grundlinie Leistung */
    const n = st.length;
    const bw = (W - L - R) / n;
    const maxW = Math.max(1000, ...st.map((x) => Math.max(x.w, x.pv)));
    const y = (w) => T + (yb - T) * (1 - w / maxW);
    const temps = st.map((x) => x.oben);
    const tMin = Math.floor(Math.min(20, ...temps) / 5) * 5;
    const tMax = Math.ceil(Math.max(70, ...temps) / 5) * 5;
    const yt = (t) => T + (yb - T) * (1 - (t - tMin) / (tMax - tMin));
    let svg = "";
    for (let g = 0; g <= 4; g++) {
      const yy = T + ((yb - T) * g) / 4;
      svg += `<line x1="${L}" x2="${W - R}" y1="${yy}" y2="${yy}" class="grid"/>`;
      svg += `<text x="${L - 4}" y="${yy + 4}" text-anchor="end" class="axis">${fmt((maxW * (4 - g)) / 4 / 1000, 1)}</text>`;
      if (!ueb) svg += `<text x="${W - R + 4}" y="${yy + 4}" class="axis">${fmt(tMax - ((tMax - tMin) * g) / 4)}°</text>`;
    }
    svg += `<text x="${L - 4}" y="${yb + 14}" text-anchor="end" class="axis">kW</text>`;
    /* Preis-Klassen als Hintergrund */
    st.forEach((x, k) => {
      if (x.klasse) svg += `<rect x="${L + k * bw}" y="${T}" width="${bw}" height="${yb - T}" class="fp-k-${x.klasse}"/>`;
    });
    let pvPath = `M${L},${y(0)}`;
    st.forEach((x, k) => (pvPath += ` L${L + k * bw + bw / 2},${y(x.pv)}`));
    pvPath += ` L${L + (n - 1) * bw + bw / 2},${y(0)} Z`;
    svg += `<path d="${pvPath}" class="fp-pv"/>`;
    const tip = (x) => `${wann(x.t)}: ${x.w ? `${fmt(x.w)} W${x.netz ? ` (davon ${fmt(x.netz)} W Netz)` : ""}` : "Miner aus"} · PV ${fmt(x.pv)} W${x.preis != null ? ` · ${fmt(x.preis, 1)} ct/kWh` : ""} · Puffer oben ${fmt(x.oben, 1)} °C${x.aussen != null ? ` · außen ${fmt(x.aussen)} °C` : ""} · ${x.grund}`;
    st.forEach((x, k) => {
      const x0 = L + k * bw + 1;
      const d = new Date(x.t);
      if (x.w > 0) {
        const pvTeil = Math.max(0, x.w - x.netz);
        svg += `<rect x="${x0}" y="${y(pvTeil)}" width="${Math.max(1, bw - 2)}" height="${y(0) - y(pvTeil)}" class="fp-b"/>`;
        if (x.netz) svg += `<rect x="${x0}" y="${y(x.w)}" width="${Math.max(1, bw - 2)}" height="${y(pvTeil) - y(x.w)}" class="fp-bn"/>`;
      }
      if (d.getHours() === 0 && d.getMinutes() === 0 && k > 0) svg += `<line x1="${L + k * bw}" x2="${L + k * bw}" y1="${T}" y2="${H - B}" class="fp-mid"/><text x="${L + k * bw + 4}" y="${T + 10}" class="axis">morgen</text>`;
      if (d.getHours() % 3 === 0 && d.getMinutes() === 0) svg += `<text x="${L + k * bw}" y="${H - 8}" text-anchor="middle" class="axis">${d.getHours()}</text>`;
    });
    if (!ueb) svg += `<polyline points="${st.map((x, k) => `${L + k * bw + bw / 2},${yt(x.oben)}`).join(" ")}" class="fp-t"/>`;
    if (st.some((x) => x.soll != null)) {
      let d = "";
      st.forEach((x, k) => {
        if (x.soll == null) return;
        const yy = yt(Math.max(tMin, Math.min(tMax, x.soll)));
        d += `${d && st[k - 1] && st[k - 1].soll != null ? "L" : "M"}${L + k * bw},${yy} L${L + (k + 1) * bw},${yy} `;
      });
      svg += `<path d="${d}" class="fp-soll"/>`;
    }
    const leer = Number(this._settings.puffer_min_nutz) || 35;
    if (!ueb && leer >= tMin && leer <= tMax) svg += `<line x1="${L}" x2="${W - R}" y1="${yt(leer)}" y2="${yt(leer)}" class="fp-leer"/>`;
    const mark = (iso, txt, cls) => {
      const k = st.findIndex((x) => x.t === iso);
      if (k < 0) return "";
      const xx = L + k * bw + bw / 2;
      return `<line x1="${xx}" x2="${xx}" y1="${T}" y2="${yb}" class="${cls}"/><text x="${xx + 3}" y="${T + 22}" class="axis ${cls}">${txt}</text>`;
    };
    if (fp.voll_um) svg += mark(fp.voll_um, "voll", "fp-mv");
    if (fp.kamin_ab) svg += mark(fp.kamin_ab, "Kamin", "fp-mk");
    /* Preis-Streifen */
    if (hatPreis) {
      const ps = st.map((x) => x.preis).filter((p) => p != null);
      const pMax = Math.max(1, ...ps);
      const pMin = Math.min(0, ...ps);
      const p0 = H - B - 4;
      const yp = (p) => p0 - (PH - 6) * ((p - pMin) / (pMax - pMin));
      svg += `<text x="${L - 4}" y="${p0}" text-anchor="end" class="axis">${fmt(pMin)}</text><text x="${L - 4}" y="${p0 - PH + 18}" text-anchor="end" class="axis">${fmt(pMax)}</text><text x="${W - R + 4}" y="${p0 - PH + 18}" class="axis">ct</text>`;
      st.forEach((x, k) => {
        if (x.preis == null) return;
        const top = yp(Math.max(x.preis, pMin));
        svg += `<rect x="${L + k * bw + 1}" y="${Math.min(top, yp(0))}" width="${Math.max(1, bw - 2)}" height="${Math.max(1, Math.abs(yp(0) - top))}" class="fp-p ${x.klasse ? "fp-p-" + x.klasse : ""}"/>`;
      });
    }
    /* Hover-Flächen zuletzt, damit sie oben liegen */
    st.forEach((x, k) => (svg += `<rect x="${L + k * bw}" y="${T}" width="${bw}" height="${H - B - T}" class="fp-hit"><title>${escapeHtml(tip(x))}</title></rect>`));
    box.innerHTML = `<svg viewBox="0 0 ${W} ${H}" class="gw-svg fp-svg" role="img" aria-label="Fahrplan heute und morgen">${svg}</svg>`;
    this.$("fp-leg-p").hidden = !hatPreis;
    const notes = [];
    if (!fp.gelernt) notes.push("Abkühlung noch nicht gelernt – gerechnet mit 0,8 K/h");
    if (fp.pv_fehlt) notes.push("keine PV-Prognose zugeordnet – ohne Sonne gerechnet");
    if (fp.modus && fp.modus !== "Automatik") notes.push(`Steuerung steht auf „${fp.modus}“ – der Plan zeigt, was die Automatik täte`);
    notes.push(`gerechnet ${hm(fp.berechnet)} aus PV-Prognose, Wettervorhersage, Pufferstand${fp.dyn ? ", Strompreisen" : ""} und gelernter Abkühlung`);
    this._set("fp-note", notes.join(" · ") + ".");
    /* Strompreis-Karte */
    this._renderPreis(fp, wann);
    this._renderRentabel(fp);
    this._renderHaus(fp);
    /* Stundentabelle */
    const rows = st
      .map((x) => {
        const d = new Date(x.t);
        const neuerTag = d.getHours() === 0 && d.getMinutes() === 0;
        return `${neuerTag ? `<tr class="fp-day"><td colspan="${ueb ? 7 : 8}">${d.toLocaleDateString(LOCALE, { weekday: "long", day: "2-digit", month: "2-digit" })}</td></tr>` : ""}<tr class="${x.w ? "on" : ""}">
          <td>${hm(x.t)}</td><td><b>${x.w ? fmt(x.w) + " W" : "–"}</b></td><td>${fmt(x.pv)} W</td><td class="${x.netz ? "netz" : ""}">${x.netz ? fmt(x.netz) + " W" : "–"}</td>
          <td class="${x.klasse ? "pk-" + x.klasse : ""}">${x.preis != null ? fmt(x.preis, 1) : "–"}</td>${ueb ? "" : `<td>${fmt(x.oben, 1)} °C</td>`}<td>${x.aussen != null ? fmt(x.aussen) + " °C" : "–"}</td><td class="dim">${escapeHtml(x.grund)}</td></tr>`;
      })
      .join("");
    const tab = `<table class="btable fp-tab"><tr><th>Zeit</th><th>Miner</th><th>PV</th><th>Netz</th><th>ct/kWh</th>${ueb ? "" : "<th>Puffer oben</th>"}<th>Außen</th><th>Warum</th></tr>${rows}</table>`;
    const tb = this.$("fp-tab");
    if (tb && tb.innerHTML !== tab) tb.innerHTML = tab;
  }

  _dyFill() {
    const st = this._settings || {};
    if (!this.$("dy-an")) return;
    this.$("dy-an").checked = !!Number(st.dyn_steuern);
    this.$("dy-billig").value = Number(st.dyn_billig_ct) || 0;
    this.$("dy-n").value = Number(st.dyn_billig_stunden) || 0;
    this.$("dy-teuer").value = Number(st.dyn_teuer_ct) || 0;
  }

  _renderPreisBadge() {
    const sa = (this.st("status") || {}).attributes || {};
    const b = this.$("fp-pr-badge");
    if (!b) return;
    const p = Number(sa.strompreis_jetzt);
    const k = sa.strompreis_klasse || "";
    b.textContent = Number.isFinite(p) ? `${fmt(p * 100, 1)} ct${k === "billig" ? " · günstig" : k === "teuer" ? " · teuer" : ""}${sa.strompreis_dyn ? "" : " · fest"}` : "–";
    b.className = `badge ${k === "billig" ? "ok" : k === "teuer" ? "warn" : ""}`;
  }

  _renderHeizVgl(fp) {
    const box = this.$("hk-body");
    if (!box || box.contains(this.shadowRoot.activeElement)) return;
    const hv = fp.heizvgl || ((fp.rentabel || {}).heizvgl) || {};
    const q = hv.jetzt || [];
    const b = this.$("hk-badge");
    const ct = (v) => (v == null ? "–" : `${fmt(v, 1)} ct`);
    const st = this._settings || {};
    const gew = new Set(hv.gewaehlt || []);
    const auto = !gew.size;
    const aus = new Set(hv.auswahl || []);
    const chips = (hv.alle || []).map(([id, ic, nm]) => `<button class="hk-chip ${aus.has(id) ? "an" : ""}" data-hkq="${id}" title="${auto ? "automatisch gewählt – antippen zum Ändern" : ""}">${ic} ${escapeHtml(nm)}</button>`).join("");
    if (!q.length) {
      b.textContent = "–";
      box.innerHTML = `<p class="dim">Wähle aus, welche Heizungen verglichen werden sollen:</p><div class="hk-chips">${chips}</div>`;
      return;
    }
    const best = q.find((x) => x.guenstigste) || q[0];
    b.textContent = `${best.icon} ${best.name} am günstigsten`;
    b.className = "badge ok";
    const max = Math.max(...q.filter((x) => x.ct != null).map((x) => x.ct), 1);
    const zeilen = q.map((x) => `<div class="hk-z ${x.guenstigste ? "best" : ""}">
        <div class="hk-n"><span class="hk-ic">${x.icon}</span><div><b>${escapeHtml(x.name)}</b><small>${escapeHtml(x.detail || "")}</small></div></div>
        <div class="hk-bar"><i style="width:${x.ct == null ? 0 : Math.max(3, Math.min(100, (Math.max(0, x.ct) / max) * 100))}%"></i></div>
        <div class="hk-ct">${ct(x.ct)}<small>je kWh Wärme</small></div>
        ${x.fehlt ? `<p class="hk-fehlt">💡 ${escapeHtml(x.fehlt)}</p>` : ""}</div>`).join("");
    const wp = q.find((x) => x.id === "wp");
    let andere = q.filter((x) => x.id !== "wp" && x.id !== "miner" && x.ct != null);
    andere = andere.filter((x) => x.id !== "holz").length ? andere.filter((x) => x.id !== "holz") : andere;
    let wpTxt = "";
    if (wp && wp.ct != null && wp.cop && andere.length) {
      const a = andere[0];
      const grenze = a.ct * wp.cop;
      wpTxt = `<p class="small">♨️ Bei ${fmt(hv.aussen, 1)} °C schafft die Wärmepumpe COP ${fmt(wp.cop, 1)} – ${wp.ct <= a.ct ? `sie ist günstiger als ${escapeHtml(a.name)}, solange ihr Strom unter <b>${fmt(grenze, 1)} ct</b> kostet` : `sie wird erst günstiger als ${escapeHtml(a.name)}, wenn ihr Strom unter <b>${fmt(grenze, 1)} ct</b> kostet`}.</p>`;
    }
    const tage = (hv.tage || []).map((t) => {
      const bt = (t.quellen || []).find((x) => x.guenstigste);
      const w = (t.quellen || []).find((x) => x.id === "wp");
      return `<div class="hk-tag"><span>${t.tag === "heute" ? "Heute" : "Morgen"} · Ø ${fmt(t.aussen, 1)} °C</span><b>${bt ? `${bt.icon} ${escapeHtml(bt.name)} ${ct(bt.ct)}` : "–"}</b>${w ? `<small>Wärmepumpe COP ${fmt(w.cop, 1)} → ${ct(w.ct)}</small>` : ""}</div>`;
    }).join("");
    const wpArt = st.wp_preis_art || "";
    const html = `<div class="hk-liste">${zeilen}</div>${wpTxt}
      ${tage ? `<div class="hk-tage">${tage}</div>` : ""}
      <details class="hk-wahl"><summary>Vergleichen: ${auto ? "alle eingerichteten Heizungen" : `${gew.size} gewählt`}</summary>
        <div class="hk-chips">${chips}${!auto ? `<button class="hk-chip reset" data-hkq="__auto">↺ automatisch</button>` : ""}</div>
        ${wp ? `<div class="hk-opt">Strom der Wärmepumpe: ${[["", "automatisch"], ["tarif", "eigener WP-Tarif"], ["haus", "Hausstrom / Börse"]].map(([v, t]) => `<button class="hk-chip ${wpArt === v ? "an" : ""}" data-hkwp="${v}">${t}</button>`).join("")}</div>` : ""}
        <p class="dim small">Gerechnet wird je kWh Wärme: Preis ÷ Wirkungsgrad bzw. COP. Den COP lernt die Hauszentrale aus Strom- und Wärmezähler der Wärmepumpe je Außentemperatur; bis dahin gelten die Datenblatt-Werte (⚙ Einstellungen › Wärmepumpe: COP A2/W35 und A7/W35, Vorlauf). Preise für Öl, Gas, Holz … unter ⚙ Einstellungen › Preise.</p>
      </details>`;
    if (box.innerHTML !== html) box.innerHTML = html;
    if (!box._hkEv) {
      box._hkEv = true;
      box.addEventListener("click", async (ev) => {
        const c = ev.target.closest("[data-hkq],[data-hkwp]");
        if (!c) return;
        const hv2 = this._hkLetzt || {};
        if (c.dataset.hkwp !== undefined) {
          await this._putSettings({ wp_preis_art: c.dataset.hkwp });
        } else if (c.dataset.hkq === "__auto") {
          await this._putSettings({ hk_vergleich: [] });
        } else {
          const cur = new Set(hv2.auswahl || []);
          cur.has(c.dataset.hkq) ? cur.delete(c.dataset.hkq) : cur.add(c.dataset.hkq);
          await this._putSettings({ hk_vergleich: [...cur] });
        }
        box.querySelector("details") && (this._hkOffen = true);
        setTimeout(() => this._loadFahrplan(true), 800);
      });
    }
    this._hkLetzt = hv;
    if (this._hkOffen) {
      const d = box.querySelector("details");
      if (d) d.open = true;
    }
  }

  _renderRentabel(fp) {
    try {
      this._renderHeizVgl(fp);
    } catch (e) {
      console.warn("Heizkosten", e);
    }
    const box = this.$("rt-body");
    if (!box) return;
    const r = fp.rentabel || {};
    const b = this.$("rt-badge");
    if (!r.grenze_ct) {
      box.innerHTML = `<p class="dim">Bitcoin-Netzdaten werden geladen …</p>`;
      b.textContent = "–";
      return;
    }
    const j = r.jetzt_ct;
    b.textContent = r.lohnt_immer ? "lohnt sich immer" : r.lohnt_heizen ? "lohnt sich zum Heizen" : `${r.ersatz} ist günstiger`;
    b.className = `badge ${r.lohnt_heizen ? "ok" : "warn"}`;
    const max = Math.max(r.grenze_ct * 1.4, j * 1.15, 10);
    const pos = (v) => `${Math.max(0, Math.min(100, (v / max) * 100))}%`;
    if (fp.anwendung === "ueberschuss") {
      const e = Number(fp.einspeise_ct) || 0;
      const besser = r.mining_ct > e;
      b.textContent = besser ? "Mining lohnt mehr" : "Einspeisen lohnt mehr";
      b.className = `badge ${besser ? "ok" : "warn"}`;
      const h2 = `<p class="rt-verdict ${besser ? "ok" : "bad"}">${besser ? `✅ Jede kWh PV bringt im Miner ${fmt(r.mining_ct, 1)} ct – ${fmt(r.mining_ct - e, 1)} ct mehr als die Einspeisung.` : `⚠️ Einspeisen bringt gerade ${fmt(e, 1)} ct je kWh – mehr als Mining (${fmt(r.mining_ct, 1)} ct).`}</p>
        <div class="gw-stats">
          <div class="gw-stat"><span>Bitcoin je kWh</span><b>${fmt(r.mining_ct, 1)} ct</b><small>${fmt(r.sats_kwh)} sats · bei ${fmt(r.jth, 1)} J/TH</small></div>
          <div class="gw-stat"><span>Einspeisevergütung</span><b>${fmt(e, 1)} ct</b><small>aus den Einstellungen</small></div>
          <div class="gw-stat"><span>Netzstrom lohnt unter</span><b>${fmt(r.grenze_kuehler_ct, 1)} ct</b><small>nur Mining, ohne Wärme</small></div>
          <div class="gw-stat"><span>Hashprice</span><b>${fmt(r.hashprice_eur * 100, 2)} ct</b><small>je TH/s und Tag</small></div>
        </div>`;
      if (box.innerHTML !== h2) box.innerHTML = h2;
      return;
    }
    const dyn = r.preis_art === "dynamisch";
    const pa = Number(r.pv_anteil) || 0;
    const mi = Number.isFinite(Number(r.misch_ct)) ? Number(r.misch_ct) : j;
    const quelle = dyn ? `Börsenpreis vom Preis-Sensor${r.netto ? " + Aufschlag" : ""}` : "Festpreis aus den Einstellungen";
    let warn = "";
    if (dyn && j < 8 && !r.netto) warn = `<p class="rt-warn">⚠️ Der Preis-Sensor liefert ${fmt(j, 1)} ct/kWh – das sieht nach dem reinen Börsenpreis ohne Netzentgelt und Steuern aus. Hast du einen Festpreis, stell unter ⚙ Einstellungen › Preise den <b>Stromtarif auf „Festpreis“</b>. Sonst dort „Preis-Sensor liefert reinen Börsenpreis“ anhaken.</p>`;
    else if (!dyn && (j < 5 || j > 100)) warn = `<p class="rt-warn">⚠️ Gerechnet wird mit ${fmt(j, 1)} ct/kWh – das wirkt unplausibel. Bitte unter ⚙ Einstellungen › Preise › „Strompreis Netz“ in €/kWh eintragen, z. B. 0,30 für 30 ct.</p>`;
    const lohnt = pa > 0 ? mi < r.grenze_ct : r.lohnt_heizen;
    const immer = pa > 0 ? mi < r.grenze_kuehler_ct : r.lohnt_immer;
    const verdict = immer ? (pa >= 0.99 ? "✅ Der Miner läuft gerade mit Sonnenstrom – Mining lohnt sich auch ohne Wärmebedarf." : "✅ Strom ist so billig, dass sich Mining sogar ohne Wärmebedarf lohnt.")
      : lohnt ? `✅ Heizen mit dem Miner ist gerade günstiger als mit ${r.ersatz}${pa > 0 ? " (dank Sonne)" : ""}.`
      : `⚠️ Mit Netzstrom ist ${r.ersatz} gerade günstiger – Miner am besten nur mit PV.`;
    b.textContent = immer ? "lohnt sich immer" : lohnt ? (pa > 0.01 ? "lohnt sich (mit Sonne)" : "lohnt sich zum Heizen") : `${r.ersatz} ist günstiger`;
    b.className = `badge ${lohnt ? "ok" : "warn"}`;
    const lbl = (v) => { const q = (v / max) * 100; return q < 12 ? "transform:none;left:0" : q > 88 ? "transform:none;left:auto;right:0" : ""; };
    const tagName = { heute: "Heute (Rest)", morgen: "Morgen" };
    const tage = (r.tage || []).map((t) => {
      if (t.fehlt) return `<div class="rt-tag"><b>${tagName[t.tag] || t.tag}</b><p class="dim small">Keine Wettervorhersage – unter ⛅ Wetter & Müll einen Ort wählen oder einen Außentemperatur-/Wetter-Sensor zuordnen.</p></div>`;
      const ok = t.empfehlung === "alles";
      const pvq = t.strom_kwh > 0 ? Math.round((t.pv_miner_kwh / t.strom_kwh) * 100) : 0;
      return `<div class="rt-tag ${ok ? "ok" : "warn"}">
        <div class="rt-tag-k"><b>${tagName[t.tag] || t.tag}</b><span class="badge ${ok ? "ok" : "warn"}">${ok ? (t.netz_kwh > 0.05 ? "Heizen mit Strom lohnt" : "nur Sonne nötig") : "nur mit Sonne heizen"}</span></div>
        <div class="rt-tag-g">
          <span>Außen Ø</span><b>${fmt(t.aussen, 1)} °C</b>
          <span>Wärmebedarf</span><b>${fmt(t.waerme_kwh, 1)} kWh <small>${t.quelle}</small></b>
          <span>PV-Prognose</span><b>${t.pv_kwh == null ? "–" : `${fmt(t.pv_kwh, 1)} kWh`}</b>
          <span>Miner-Strom</span><b>${fmt(t.strom_kwh, 1)} kWh</b>
          <span>davon Sonne</span><b>☀️ ${fmt(t.pv_miner_kwh, 1)} kWh (${pvq} %)</b>
          <span>davon Netz</span><b>🔌 ${fmt(t.netz_kwh, 1)} kWh à ${fmt(t.preis_ct, 1)} ct <small>${t.preis_quelle}</small></b>
          <span>Mischpreis</span><b>${t.misch_ct == null ? "–" : `${fmt(t.misch_ct, 1)} ct`} <small>Grenze ${fmt(r.grenze_ct, 1)} ct</small></b>
          <span>Bitcoin-Ertrag</span><b>${fmt(t.ertrag_eur, 2)} €</b>
          <span>Ersparnis ggü. ${escapeHtml(r.ersatz)}</span><b class="${t.ersparnis_eur >= 0 ? "pos" : "neg"}">${t.ersparnis_eur >= 0 ? "+" : ""}${fmt(t.ersparnis_eur, 2)} €</b>
        </div>
        <p class="small dim">${ok ? (t.netz_kwh > 0.05 ? `Netzstrom (${fmt(t.preis_ct, 1)} ct) liegt unter der Grenze – der Miner darf die ganze Wärme liefern.` : "Die Sonne reicht für den Wärmebedarf.") : `Netzstrom (${fmt(t.preis_ct, 1)} ct) liegt über der Grenze von ${fmt(r.grenze_ct, 1)} ct. Am günstigsten: Miner mit ${fmt(t.pv_miner_kwh, 1)} kWh Sonne, die übrige Wärme liefert ${escapeHtml(r.ersatz)}.`}</p>
      </div>`;
    }).join("");
    const vs = r.vorschau || {};
    const vz = [];
    if (vs.anpassung) {
      const a = vs.anpassung;
      const pl0 = a.aenderung_pct >= 0 ? "+" : "";
      vz.push(`<div class="gw-stat"><span>Nächste Difficulty-Anpassung</span><b>${pl0}${fmt(a.aenderung_pct, 1)} %</b><small>in ca. ${fmt(a.tage, 1)} Tagen (geschätzt) → Bitcoin je kWh ${fmt(a.mining_ct, 1)} ct, Grenze ${fmt(a.grenze_ct, 1)} ct</small></div>`);
    }
    if (vs.halving) {
      const h = vs.halving;
      vz.push(`<div class="gw-stat"><span>Nächstes Halving</span><b>in ca. ${fmt(h.tage)} Tagen</b><small>Block ${fmt(h.block)} (noch ${fmt(h.bloecke)}) → Belohnung ${String(h.subsidy_btc).replace(".", ",")} BTC, Bitcoin je kWh ${fmt(h.mining_ct, 1)} ct, Grenze ${fmt(h.grenze_ct, 1)} ct</small></div>`);
    }
    const ausblick = vz.length ? `<div class="rt-tage-h">Ausblick</div><div class="gw-stats rt-ausblick">${vz.join("")}</div>` : "";
    const pl = ((this.st("status") || {}).attributes || {}).pv_platz || {};
    const st0 = this._settings || {};
    const planTxt = pl.k ? `<p class="rt-plan">🌙 Tagesplan: Der Puffer wird ${fmt(pl.k, 1)} K weniger geladen – Platz für ca. ${fmt(pl.pv_kwh, 1)} kWh Sonnenstrom ${pl.tag === "morgen" ? "morgen" : "heute Vormittag"}.</p>`
      : Number(st0.pv_platz_aktiv) ? "" : (r.tage || []).some((t) => t.empfehlung === "nur_pv" && t.pv_miner_kwh >= 2) ? `<p class="dim small">💡 Tipp: Unter ⚙ Einstellungen › „Tagesplan aus der Prognose“ lässt der Miner abends Platz im Puffer für die Sonne von morgen.</p>` : "";
    const html = `
      ${warn || `<p class="dim small">Netzstrom: ${fmt(j, 1)} ct/kWh (${quelle}) · Sonnenstrom: ${fmt(r.einspeise_ct, 1)} ct/kWh (entgangene Einspeisevergütung)</p>`}
      <p class="rt-verdict ${lohnt ? "ok" : "bad"}">${verdict}</p>
      <div class="rt-scale${pa > 0.01 ? " mit-sonne" : ""}">
        <div class="rt-zone z1" style="width:${pos(r.grenze_kuehler_ct)}"></div>
        <div class="rt-zone z2" style="left:${pos(r.grenze_kuehler_ct)};width:calc(${pos(r.grenze_ct)} - ${pos(r.grenze_kuehler_ct)})"></div>
        <div class="rt-zone z3" style="left:${pos(r.grenze_ct)};right:0"></div>
        <div class="rt-mark" style="left:${pos(j)}"><span style="${lbl(j)}">🔌 Netz ${fmt(j, 1)} ct</span></div>
        ${pa > 0.01 ? `<div class="rt-mark sonne" style="left:${pos(mi)}"><span style="${lbl(mi)}">☀️ jetzt ${fmt(mi, 1)} ct</span></div>` : ""}
      </div>
      <div class="rt-leg"><span><i class="z1"></i>lohnt immer (unter ${fmt(r.grenze_kuehler_ct, 1)} ct)</span><span><i class="z2"></i>lohnt zum Heizen (bis ${fmt(r.grenze_ct, 1)} ct)</span><span><i class="z3"></i>${escapeHtml(r.ersatz)} günstiger</span></div>
      <div class="gw-stats">
        <div class="gw-stat"><span>Bitcoin je kWh</span><b>${fmt(r.mining_ct, 1)} ct</b><small>${fmt(r.sats_kwh)} sats · bei ${fmt(r.jth, 1)} J/TH</small></div>
        <div class="gw-stat"><span>Wärme je kWh</span><b>${fmt(r.waerme_ct, 1)} ct</b><small>ersetzt ${escapeHtml(r.ersatz)}</small></div>
        <div class="gw-stat"><span>Grenze mit Wärmebedarf</span><b>${fmt(r.grenze_ct, 1)} ct</b><small>Ertrag + Wärme</small></div>
        <div class="gw-stat"><span>Sonnenanteil jetzt</span><b>${Math.round(pa * 100)} %</b><small>Mischpreis ${fmt(mi, 1)} ct</small></div>
      </div>
      ${ausblick}
      ${tage ? `<div class="rt-tage-h">Prognose: lohnt sich Heizen mit Strom?</div>${planTxt}<div class="rt-tage">${tage}</div>` : ""}`;
    if (box.innerHTML !== html) box.innerHTML = html;
    const cb = this.$("rt-an");
    if (document.activeElement !== cb && !this._rtDirty) cb.checked = !!fp.rentabel_steuern;
  }

  _renderHaus(fp) {
    const box = this.$("hw-body");
    if (!box) return;
    const h = fp.haus || {};
    const m = h.modell;
    const pts = h.punkte || [];
    const est = (h.aus_abkuehlung || []).filter((p) => p[1] != null);
    const b = this.$("hw-badge");
    b.textContent = m ? `${pts.length} Tage gelernt` : `${pts.length} von ${h.min_punkte || 5} Tagen`;
    b.className = `badge ${m ? "ok" : ""}`;
    const kwhAt = (t) => (m ? Math.max(0, m.a + m.b * t) : null);
    const W = 520, H = 220, L = 40, R = 12, T = 12, B = 28;
    const xs = [-15, 20];
    const ys = [0, Math.max(20, ...pts.map((p) => p[1]), ...est.map((p) => p[1]), m ? kwhAt(-15) : 0) * 1.1];
    const X = (t) => L + ((t - xs[0]) / (xs[1] - xs[0])) * (W - L - R);
    const Y = (k) => T + (1 - (k - ys[0]) / (ys[1] - ys[0])) * (H - T - B);
    let svg = "";
    for (let g = 0; g <= 4; g++) {
      const v = (ys[1] * g) / 4;
      svg += `<line x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" class="grid"/><text x="${L - 4}" y="${Y(v) + 4}" text-anchor="end" class="axis">${fmt(v)}</text>`;
    }
    for (let t = -15; t <= 20; t += 5) svg += `<text x="${X(t)}" y="${H - 8}" text-anchor="middle" class="axis">${t}°</text>`;
    if (est.length > 1) svg += `<polyline points="${est.map((p) => `${X(p[0])},${Y(p[1])}`).join(" ")}" class="hw-est"/>`;
    if (m) svg += `<line x1="${X(-15)}" y1="${Y(kwhAt(-15))}" x2="${X(Math.min(20, m.heizgrenze))}" y2="${Y(kwhAt(Math.min(20, m.heizgrenze)))}" class="hw-fit"/>`;
    const minerTag = h.miner_kwh_tag || 0;
    if (minerTag > 0 && minerTag < ys[1]) svg += `<line x1="${L}" x2="${W - R}" y1="${Y(minerTag)}" y2="${Y(minerTag)}" class="hw-miner"/><text x="${W - R - 4}" y="${Y(minerTag) - 4}" text-anchor="end" class="axis hw-miner-t">Miner max. ${fmt(minerTag)} kWh/Tag</text>`;
    pts.forEach((p) => (svg += `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="4" class="hw-pt"><title>${escapeHtml(p[2] || "")}: ${fmt(p[0], 1)} °C · ${fmt(p[1], 1)} kWh</title></circle>`));
    const vh = (h.vorhersage || []).filter((v) => v.kwh != null);
    const bei = (t) => (m ? kwhAt(t) : (est.find((p) => p[0] === t) || [])[1]);
    const b5 = bei(-5);
    const html = `<svg viewBox="0 0 ${W} ${H}" class="gw-svg hw-svg" role="img" aria-label="Wärmebedarf je Außentemperatur">${svg}</svg>
      <div class="gw-legend"><span><i class="hw-p"></i>gemessene Tage</span><span><i class="hw-f"></i>gelernter Bedarf</span><span><i class="hw-e"></i>Schätzung aus der Abkühlung</span></div>
      <div class="gw-stats">
        <div class="gw-stat"><span>Heizgrenze</span><b>${m ? fmt(m.heizgrenze, 1) + " °C" : "–"}</b><small>darüber kein Heizbedarf</small></div>
        <div class="gw-stat"><span>Bei −5 °C</span><b>${b5 != null ? fmt(b5) + " kWh" : "–"}</b><small>${b5 && minerTag ? `Miner deckt bis ${fmt(Math.min(100, (minerTag / b5) * 100))} %` : "pro Tag"}</small></div>
        ${vh.map((v, i) => `<div class="gw-stat"><span>${i === 0 ? "Heute" : i === 1 ? "Morgen" : new Date(v.datum).toLocaleDateString(LOCALE, { weekday: "long" })}</span><b>${fmt(v.kwh)} kWh</b><small>Ø ${fmt(v.aussen, 1)} °C außen</small></div>`).join("")}
      </div>
      <p class="dim small">${m ? `Gelernt aus ${m.n} Tagen (Bestimmtheit ${fmt(m.r2 * 100)} %). ` : `Gelernt wird jeden Tag aus der Bilanz: Wärme vom Miner, Kamin (mit Wärmemengenzähler) und Kessel minus Änderung im Puffer. Tage mit Kamin ohne Zähler zählen nicht. Bis genug Tage da sind, schätzt die Heizung aus der gelernten Abkühlung. `}Der Fahrplan nutzt den Bedarf, solange die Abkühlung für eine Temperatur noch nicht gelernt ist.</p>`;
    if (box.innerHTML !== html) box.innerHTML = html;
  }

  _renderPreis(fp, wann) {
    const box = this.$("fp-preis");
    if (!box) return;
    const st = fp.stunden || [];
    const hat = st.some((x) => x.preis != null);
    const jetzt = Number(fp.preis_jetzt);
    let html;
    if (this._settings.tarif_art !== "dynamisch") {
      html = `<p>Festpreis: <b>${fmt(festEur(this._settings.strompreis) * 100, 1)} ct/kWh</b> – damit rechnet die Integration Kosten, Gewinn und „Lohnt sich das?“.</p><p class="dim small">Wechselst du zu einem Börsenstrom-Tarif (Tibber, aWATTar, Nord Pool …), stelle unter ⚙ Einstellungen › Strom & Speicher › Preise den Stromtarif auf „Dynamisch“ – dann erscheinen Strombörse, Preisgrenzen und Speicher-Netzladen.</p>`;
    } else if (!this._cfg || !this._cfg.strompreis_dyn) {
      html = `<p>Kein dynamischer Tarif zugeordnet – gerechnet wird mit dem festen Strompreis von <b>${fmt(festEur(this._settings.strompreis) * 100, 1)} ct/kWh</b>.</p>
        <p class="dim small">Hast du Tibber, aWATTar, Nord Pool, EPEX Spot oder einen anderen Börsenstrom-Tarif? Ordne unter Einstellungen → Sensoren zuordnen „Dynamischer Strompreis“ den Preis-Sensor zu. Unterstützt werden Sensoren mit Preisliste in den Attributen (Nord Pool, EPEX Spot, Energi Data Service, aWATTar u. a.) und Tibber über dessen Dienst.</p>`;
    } else if (!hat) {
      html = `<p>Tarif-Sensor <b>${escapeHtml(this._cfg.strompreis_dyn)}</b> ist zugeordnet, aber er liefert keine Preisliste für die nächsten Stunden. Jetzt: <b>${Number.isFinite(jetzt) ? fmt(jetzt * 100, 1) + " ct/kWh" : "–"}</b>.</p><p class="dim small">Die Integration braucht die Preise je Stunde in den Attributen (z. B. raw_today/raw_tomorrow, data, prices). Bei Tibber muss die offizielle Tibber-Integration installiert sein.</p>`;
    } else {
      const mit = st.filter((x) => x.preis != null);
      const tagOf = (x) => new Date(x.t).toDateString();
      const tage = [...new Set(mit.map(tagOf))];
      const zeilen = tage
        .map((t, i) => {
          const a = mit.filter((x) => tagOf(x) === t);
          const min = a.reduce((m, x) => (x.preis < m.preis ? x : m), a[0]);
          const max = a.reduce((m, x) => (x.preis > m.preis ? x : m), a[0]);
          const avg = a.reduce((s, x) => s + x.preis, 0) / a.length;
          return `<tr><td>${i === 0 ? "Heute (ab jetzt)" : "Morgen"}</td><td><b class="pk-billig">${fmt(min.preis, 1)}</b> <small class="dim">${wann(min.t)}</small></td><td><b class="pk-teuer">${fmt(max.preis, 1)}</b> <small class="dim">${wann(max.t)}</small></td><td>${fmt(avg, 1)}</td></tr>`;
        })
        .join("");
      const morgenFehlt = tage.length < 2 ? `<p class="dim small">Die Preise für morgen kommen meist ab etwa 13 Uhr – bis dahin rechnet der Plan für morgen mit dem festen Preis.</p>` : "";
      html = `<div class="gw-stats"><div class="gw-stat"><span>Jetzt</span><b>${fmt(jetzt * 100, 1)} ct</b><small>${escapeHtml(fp.preis_quelle || "")} · ${escapeHtml(this._cfg.strompreis_dyn)}</small></div>
        <div class="gw-stat"><span>Steuerung nach Preis</span><b>${fp.dyn_steuern ? "an" : "aus"}</b><small>${fp.dyn_steuern ? "grün = Puffer günstig laden, rot = nur PV" : "Preise werden nur für Kosten und Gewinn genutzt"}</small></div></div>
        <table class="btable"><tr><th></th><th>günstigste Stunde (ct)</th><th>teuerste Stunde (ct)</th><th>Ø ct</th></tr>${zeilen}</table>${morgenFehlt}`;
    }
    if (box.innerHTML !== html) box.innerHTML = html;
  }

  /* ----- Fahrplan-Steuerung ----- */
  _fsFill() {
    const st = this._settings || {};
    if (!this.$("fs-seg")) return;
    this._fsStrat = st.fp_strategie || "regelung";
    this._fsZeiten = JSON.parse(JSON.stringify(Array.isArray(st.fp_zeiten) ? st.fp_zeiten : []));
    this.$("fs-tag").value = st.fp_soll_tag ?? 45;
    this.$("fs-nacht").value = st.fp_soll_nacht ?? 40;
    this.$("fs-von").value = st.fp_tag_von ?? 6;
    this.$("fs-bis").value = st.fp_tag_bis ?? 22;
    this.$("fs-hyst").value = st.fp_hyst ?? 5;
    this.$("fs-aussen").value = st.fp_ausserhalb || "regelung";
    this._fsDirty = false;
    this._fsRender();
  }

  _fsRender() {
    const dyn = (this._settings || {}).tarif_art === "dynamisch";
    if (!dyn && this._fsStrat === "boerse") this._fsStrat = "regelung";
    const bb = this.$("fs-seg").querySelector('[data-fs="boerse"]');
    if (bb) bb.hidden = !dyn;
    this.$("fs-seg").classList.toggle("ohne-boerse", !dyn && !this._ueb());
    const dc = this.$("dy-card");
    if (dc) dc.hidden = !dyn;
    const s = this._fsStrat || "regelung";
    this.$("fs-seg").querySelectorAll("[data-fs]").forEach((b) => b.classList.toggle("sel", b.dataset.fs === s));
    const TXT = {
      regelung: "Die Automatik regelt wie bisher nach PV-Überschuss, Wärmevorrang und deinen Grenzwerten. Der Plan zeigt nur, was passieren wird.",
      pv: "Der Miner läuft nur mit PV-Überschuss und lädt den Puffer bis zur Abschalttemperatur. Kein Netzstrom – auch nicht bei kaltem Puffer.",
      boerse: "PV-Überschuss wird immer genutzt. Netzstrom kauft die Heizung nur in den günstigsten Stunden – genau so viel, dass Puffer oben nie unter die Soll-Temperatur fällt. Ohne dynamischen Tarif wird so spät wie möglich nachgeladen.",
      waerme: "Puffer oben wird auf der Soll-Temperatur gehalten (Tag/Nacht): fällt er um die Hysterese darunter, lädt der Miner, bis Puffer unten das Soll erreicht. PV-Überschuss lädt zusätzlich bis zur Abschalttemperatur.",
      manuell: "Du legst Zeitfenster fest: Miner an mit fester Leistung, aus, oder Puffer auf eine Temperatur bringen. Außerhalb der Fenster gilt, was du unten wählst.",
    };
    const TXT_UEB = {
      regelung: "Die Miner laufen mit dem PV-Überschuss – Hausspeicher zuerst, gestuft, mit Glättung gegen Wolken.",
      pv: "Die Miner laufen mit dem PV-Überschuss – Hausspeicher zuerst, gestuft, mit Glättung gegen Wolken.",
      boerse: "PV-Überschuss wird immer genutzt. Zusätzlich minen die Miner mit Netzstrom in Stunden, in denen der Strom billiger ist als der Bitcoin-Ertrag je kWh (z. B. bei negativen Preisen).",
      manuell: TXT.manuell,
    };
    this._set("fs-txt", this._ueb() ? TXT_UEB[s] || TXT_UEB.regelung : TXT[s]);
    this.$("fs-soll").hidden = this._ueb() || !["boerse", "waerme"].includes(s);
    this.$("fs-man").hidden = s !== "manuell";
    this.$("fs-dirty").hidden = !this._fsDirty;
    if (s === "manuell") this._fsRows();
  }

  _fsRows() {
    const box = this.$("fs-rows");
    const z = this._fsZeiten || [];
    const T = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"];
    box.innerHTML = z.length
      ? z
          .map(
            (r, i) => `<div class="fs-row" data-i="${i}">
        <div class="fs-days">${T.map((t, d) => `<button class="${(r.tage || []).includes(d) ? "sel" : ""}" data-day="${d}">${t}</button>`).join("")}</div>
        <label>von<input type="time" data-f="von" value="${escapeHtml(r.von || "")}"></label>
        <label>bis<input type="time" data-f="bis" value="${escapeHtml(r.bis || "")}"></label>
        <label>Aktion<select data-f="art"><option value="an" ${r.art === "an" ? "selected" : ""}>Miner an</option><option value="aus" ${r.art === "aus" ? "selected" : ""}>Miner aus</option><option value="temp" ${r.art === "temp" ? "selected" : ""}>Puffer auf Temperatur</option></select></label>
        <label ${r.art === "aus" ? "hidden" : ""}>${r.art === "temp" ? "Soll °C" : "Leistung W"}<input type="number" min="0" step="${r.art === "temp" ? 1 : 100}" data-f="${r.art === "temp" ? "soll" : "watt"}" value="${r.art === "temp" ? r.soll ?? 50 : r.watt ?? ""}" placeholder="${r.art === "temp" ? "" : "max"}"></label>
        <button class="ghost small fs-del" data-del="${i}" title="Löschen">✕</button>
      </div>`
          )
          .join("")
      : `<p class="dim">Noch keine Zeitfenster – lege eins mit „+ Zeitfenster“ an.</p>`;
  }

  _fsSetup() {
    this.$("fs-seg").querySelectorAll("[data-fs]").forEach((b) =>
      b.addEventListener("click", () => {
        this._fsStrat = b.dataset.fs;
        this._fsDirty = true;
        this._fsRender();
      })
    );
    ["fs-tag", "fs-nacht", "fs-von", "fs-bis", "fs-hyst", "fs-aussen"].forEach((k) =>
      this.$(k).addEventListener("input", () => {
        this._fsDirty = true;
        this.$("fs-dirty").hidden = false;
      })
    );
    this.$("fs-add").addEventListener("click", () => {
      (this._fsZeiten = this._fsZeiten || []).push({ tage: [0, 1, 2, 3, 4], von: "06:00", bis: "08:00", art: "temp", soll: 50 });
      this._fsDirty = true;
      this._fsRender();
    });
    const rows = this.$("fs-rows");
    rows.addEventListener("click", (ev) => {
      const row = ev.target.closest(".fs-row");
      if (!row) return;
      const r = this._fsZeiten[Number(row.dataset.i)];
      const day = ev.target.closest("[data-day]");
      if (day) {
        const d = Number(day.dataset.day);
        r.tage = r.tage.includes(d) ? r.tage.filter((x) => x !== d) : [...r.tage, d].sort();
        day.classList.toggle("sel");
      } else if (ev.target.closest("[data-del]")) {
        this._fsZeiten.splice(Number(row.dataset.i), 1);
        this._fsRows();
      } else return;
      this._fsDirty = true;
      this.$("fs-dirty").hidden = false;
    });
    rows.addEventListener("change", (ev) => {
      const row = ev.target.closest(".fs-row");
      const f = ev.target.dataset.f;
      if (!row || !f) return;
      const r = this._fsZeiten[Number(row.dataset.i)];
      r[f] = ["watt", "soll"].includes(f) ? Number(ev.target.value) || 0 : ev.target.value;
      if (f === "art") this._fsRows();
      this._fsDirty = true;
      this.$("fs-dirty").hidden = false;
    });
    this.$("fs-save").addEventListener("click", async () => {
      const n = (k) => parseFloat(String(this.$(k).value).replace(",", "."));
      const settings = { fp_strategie: this._fsStrat || "regelung", fp_soll_tag: n("fs-tag"), fp_soll_nacht: n("fs-nacht"), fp_tag_von: n("fs-von"), fp_tag_bis: n("fs-bis"), fp_hyst: n("fs-hyst"), fp_ausserhalb: this.$("fs-aussen").value, fp_zeiten: this._fsZeiten || [] };
      const m = this.$("fs-msg");
      m.textContent = "Speichere …";
      m.className = "ed-msg";
      try {
        const r = await this._hass.callWS({ type: "s21_heizung/set_settings", settings });
        this._settings = { ...SETTINGS_DEFAULT, ...r.settings };
        if (this._beobBanner) this._beobBanner();
        this._fsDirty = false;
        this._fsRender();
        m.textContent = "✓ Übernommen – Plan wird neu gerechnet";
        m.className = "ed-msg ok";
        this._loadFahrplan(true);
      } catch (e) {
        m.textContent = e.message || e.code || String(e);
        m.className = "ed-msg bad";
      }
    });
    this.$("fs-auto").addEventListener("click", () => {
      const id = this.id("steuerung") || "select.s21_heizung_steuerung";
      this._hass.callService("select", "select_option", { entity_id: id, option: "Automatik" });
    });
  }

  _fsStatus() {
    const sa = (this.st("status") || {}).attributes || {};
    const strat = sa.fahrplan_strategie || (this._settings || {}).fp_strategie || "regelung";
    const name = { regelung: "Regelung", pv: "PV-Überschuss", boerse: "Strombörse", waerme: "Wärmebedarf", manuell: "Manuell" }[strat] || strat;
    const hand = (sa.steuerung || (this.st("steuerung") || {}).state) !== "Automatik";
    const b = this.$("fs-badge");
    if (!b) return;
    b.textContent = hand && strat !== "regelung" ? `${name} · wartet auf Automatik` : name;
    b.className = `badge ${hand && strat !== "regelung" ? "warn" : strat === "regelung" ? "" : "ok"}`;
    this.$("fs-hand").hidden = !(hand && strat !== "regelung");
    this._set("fs-jetzt", strat === "regelung" ? "" : sa.fahrplan_vorgabe ? `Jetzt: ${sa.fahrplan_vorgabe}` : "");
  }

  /* ----- Einrichtungs-Assistent ----- */
  _wzSteps() {
    const w = this._wz || {};
    if (w.anw === "ueberschuss") {
      const steps = [
        { id: "start", t: "Willkommen" },
        { id: "miner", t: "Miner" },
        { id: "strom", t: "Strom & PV", roles: [["netz", 1], ["pv_erzeugung", 0], ["speicher_soc", 0], ["speicher_leistung", 0], ["strompreis_dyn", 0]], set: [["netz_negativ", "bool", "Mein Netzsensor meldet Einspeisung negativ"], ["speicher_prio", "bool", "Hausspeicher zuerst laden"], ["einspeiseverguetung", "num", "Einspeisevergütung", "€/kWh", 0.001], ["strompreis", "num", "Strompreis aus dem Netz", "€/kWh", 0.01], ["miner_anzahl", "num", "Anzahl Miner", "", 1]], txt: "Der Netz-Sensor ist Pflicht – daraus berechnet die Integration den Überschuss. Mit Hausspeicher-Sensoren lädt der Akku zuerst. PV-Erzeugung ist optional und zeigt den Energiefluss und die Eigenverbrauchsquote." },
      ];
      if (w.kue !== "luft") steps.push({ id: "pumpen", t: "Wasser & Pumpen", roles: [["wasser1", 1], ["wasser2", 1], ["pumpe_kuehler", 0], ["kuehlpumpe", 0]], txt: "Hydro-Miner brauchen Wasserfühler (Vorlauf/Rücklauf) und eine Pumpe zum Kühler – ohne laufende Pumpe startet der Miner nie. Die Notkühler-Pumpe hat Vorrang, sonst wird die Miner-Pumpe genutzt." });
      steps.push({ id: "fertig", t: "Fertig" });
      return steps;
    }
    const ohne = !Number(w.set && w.set.hat_puffer !== undefined ? w.set.hat_puffer : 1);
    return [
      { id: "start", t: "Willkommen" },
      { id: "miner", t: "Miner" },
      { id: "ausstattung", t: "Deine Heizung", set: [["kessel", "sel", "Zusatzheizung (Kessel)", [["keiner", "Keine"], ["oel", "🛢️ Ölkessel"], ["gas", "🔥 Gaskessel"], ["wp", "♨️ Wärmepumpe"], ["pellets", "🪵 Pelletkessel"], ["fernwaerme", "🏭 Fernwärme"]]], ["hat_puffer", "bool", "Pufferspeicher vorhanden (sonst direkt in den Heizkreis)"], ["hat_miner", "bool", "⛏️ Bitcoin-Miner vorhanden (sonst nur Heizung & Hauszentrale)"], ["kamin_aktiv", "bool", "Kamin / Holzofen vorhanden"], ["ww_vorhanden", "bool", "Warmwasser wird über den Puffer bereitet"], ["hat_speicher", "bool", "Hausspeicher (Batterie) vorhanden"], ["solar_seite", "bool", "PV-Anlage vorhanden – Solar-Seite anzeigen"], ["wp_puffer", "bool", "♨️ Wärmepumpe lädt den Puffer (zusätzlich zum Miner)"], ["f_raeume", "bool", "🌡️ Räume / Heizkörper-Thermostate steuern"]], txt: "Was gehört zu deiner Anlage? Danach zeigt die Heizung nur noch die passenden Sensoren, Einstellungen und Auswertungen. Alles lässt sich später unter ⚙ Einstellungen › Anwendung ändern." },
      ohne
        ? { id: "puffer", t: "Heizkreis & Wasser", roles: [["hk_vorlauf", 1], ["hk_ruecklauf", 1], ["zirkpumpe", 0], ["wasser1", 1], ["wasser2", 0]], txt: "Ohne Puffer regelt die Heizung über den Heizkreis: abgeschaltet wird, wenn der Rücklauf die Grenze „Aus bei Puffer unten“ erreicht. Die Heizkreispumpe sollte zugeordnet sein – steht sie, stoppt der Miner sofort." }
        : { id: "puffer", t: "Puffer & Wasser", roles: [["puffer_oben", 1], ["puffer_unten", 1], ["wasser1", 1], ["wasser2", 0]], set: [["puffer_liter", "num", "Puffer gesamt", "l", 50], ["puffer_min_nutz", "num", "Puffer oben mindestens", "°C", 1], ["puffer_min_unten", "num", "Puffer unten mindestens", "°C", 1]], txt: "Temperaturfühler im Pufferspeicher (oben und unten) und im Wasserkreis des Miners (Vorlauf/Rücklauf). Damit regelt die Heizung und schaltet bei zu heißem Wasser sofort ab." },
      { id: "strom", t: "Strom & PV", roles: [["netz", 1], ["leistung", 0], ["pv_erzeugung", 0], ...(Number(w.set && w.set.hat_speicher) ? [["speicher_soc", 0], ["speicher_leistung", 0]] : []), ["strompreis_dyn", 0]], set: [["netz_negativ", "bool", "Mein Netzsensor meldet Einspeisung negativ"], ["strompreis", "num", "Strompreis aus dem Netz", "€/kWh", 0.01], ["einspeiseverguetung", "num", "Einspeisevergütung", "€/kWh", 0.001]], txt: "Der Netz-Sensor (Bezug/Einspeisung am Hausanschluss) ist Pflicht – daraus berechnet die Heizung den PV-Überschuss. PV-Erzeugung (W) braucht die Prognose, die Strategie und der „Was wäre, wenn“-Rechner. Alles andere ist optional." },
      ...(Number(w.set && w.set.wp_puffer)
        ? [{ id: "wp", t: "Wärmepumpe", roles: [["wp_leistung", 1], ["aussentemp", 1], ["wp_vorlauf", 0], ["wp_ruecklauf", 0], ["wp_durchfluss", 0], ["wp_waerme", 0], ["wp_sg1", 0], ["wp_sg2", 0]], set: [["wp_nenn_kw", "num", "Heizleistung bei A2/W35 (Datenblatt)", "kW", 0.5], ["wp_cop_a2", "num", "COP bei A2/W35", "", 0.1], ["wp_cop_a7", "num", "COP bei A7/W35", "", 0.1], ["wp_vl_puffer", "num", "Vorlauf in den Puffer", "°C", 1], ["wp_el_min_kw", "num", "Stromaufnahme kleinste Stufe", "kW", 0.1], ["wp_el_max_kw", "num", "Stromaufnahme größte Stufe", "kW", 0.1]], txt: "Für die Strategie „Miner oder Wärmepumpe“: Stromaufnahme und Außentemperatur sind nötig. Mit Vor-/Rücklauf und Durchfluss (oder Wärmeleistung) wird der COP selbst gemessen. Mit SG-Ready-Kontakten kann die Hauszentrale die Wärmepumpe anschieben. Die Datenblatt-Werte findest du im Typenschild/Datenblatt (EN 14511)." }]
        : []),
      { id: "pumpen", t: "Pumpen & Ventil", roles: [["kuehlpumpe", 1], ...(ohne ? [] : [["pumpe2", 0]]), ["pumpe_kuehler", 0], ...(ohne ? [] : [["ventil", 0]])], txt: "Ohne laufende Miner-Pumpe startet der Miner nie – fällt sie aus, schaltet die Heizung sofort ab (Notaus)." },
      { id: "heizung", t: "Heizung & Wetter", roles: [["aussentemp", 0], ["wetter", 0], ["kamin_temp", 0], ["oel_leistung", 0], ["oel_brenner", 0], ["ww_temp", 0]], txt: "Optional – damit werden Vorheizen, Fahrplan, Wärmebedarf und die Kosten-Vergleiche genauer." },
      { id: "fertig", t: "Fertig" },
    ];
  }

  _wzOpen() {
    const sug = this._autoSuggest ? this._autoSuggest() : {};
    const map = {};
    (this._roles || []).forEach((r) => (map[r.key] = (this._cfg || {})[r.key] || (sug[r.key] && sug[r.key].id) || ""));
    this._wz = { i: 0, map, sug, set: { ...this._settings }, anw: this._ueb() ? "ueberschuss" : "heizung", kue: (this._settings || {}).kuehlung || "hydro" };
    let erstes = true;
    try {
      erstes = localStorage.getItem("s21_wz_skip") !== "1";
    } catch (e) {}
    if (erstes) this._wz.set.beobachten = 1;
    this.$("wz-modal").hidden = false;
    this._wzRender();
  }

  _wzRole(key, pflicht) {
    const r = (this._roles || []).find((x) => x.key === key);
    if (!r) return "";
    const v = this._wz.map[key] || "";
    const s = v && this._hass.states[v];
    const val = s ? `${s.state}${s.attributes.unit_of_measurement ? " " + s.attributes.unit_of_measurement : ""} · ${s.attributes.friendly_name || ""}` : v ? "⚠ nicht gefunden" : pflicht ? "Pflichtfeld" : "optional";
    const vorschlag = this._wz.sug[key] && this._wz.sug[key].id === v && !(this._cfg || {})[key];
    const opts = Object.keys(this._hass.states)
      .filter((id) => r.domains.includes(id.split(".")[0]))
      .sort()
      .map((id) => `<option value="${id}">${escapeHtml(this._hass.states[id].attributes.friendly_name || "")}</option>`)
      .join("");
    return `<label class="wz-f ${pflicht && !s ? "need" : ""} ${vorschlag ? "sug" : ""}"><span>${escapeHtml(r.label)}${pflicht ? " *" : ""}</span>
      <input type="text" list="wz-dl-${key}" data-wz="${key}" value="${escapeHtml(v)}" spellcheck="false" placeholder="${r.domains.join(", ")}.…">
      <datalist id="wz-dl-${key}">${opts}</datalist><small>${vorschlag ? "Vorschlag · " : ""}${escapeHtml(val)}</small></label>`;
  }

  _wzRender() {
    const steps = this._wzSteps();
    const w = this._wz;
    const st = steps[w.i];
    this.$("wz-steps").innerHTML = steps.map((s, i) => `<span class="${i === w.i ? "cur" : i < w.i ? "done" : ""}">${i + 1}. ${s.t}</span>`).join("");
    let html = "";
    if (st.id === "start") {
      html = `<h2>Hauszentrale einrichten</h2>
        <p>In wenigen kurzen Schritten verbindest du Miner, Strom und – je nach Anwendung – Puffer und Pumpen. Passende Sensoren schlägt der Assistent selbst vor (orange markiert) – du musst sie nur prüfen.</p>
        <h3 class="wz-q">Wofür nutzt du deine Miner?</h3>
        <div class="wz-pick">
          <button class="${w.anw === "heizung" ? "sel" : ""}" data-wzan="heizung"><span>🔥</span><b>Heizung</b><small>Der Miner heizt einen Pufferspeicher – mit PV, Kamin, Öl/Gas und Warmwasser.</small></button>
          <button class="${w.anw === "ueberschuss" ? "sel" : ""}" data-wzan="ueberschuss"><span>☀️</span><b>Überschuss-Mining</b><small>Die Miner nutzen nur PV-Strom, der sonst eingespeist würde – ohne Heizung.</small></button>
        </div>
        ${w.anw === "ueberschuss" ? `<div class="wz-pick small">
          <button class="${w.kue !== "luft" ? "sel" : ""}" data-wzkue="hydro"><span>💧</span><b>Hydro</b><small>Wasserkreis mit Pumpe und Kühler</small></button>
          <button class="${w.kue === "luft" ? "sel" : ""}" data-wzkue="luft"><span>🌀</span><b>Luftgekühlt</b><small>keine Pumpen, kein Wasser</small></button>
        </div>` : ""}
        <p class="dim small">Du kannst das später jederzeit unter Einstellungen → Anwendung umstellen.</p>
        <div class="wz-lang"><span>Sprache / Language:</span><button class="${this._lang === "de" ? "sel" : ""}" data-lang="de">🇩🇪 Deutsch</button><button class="${this._lang === "en" ? "sel" : ""}" data-lang="en">🇬🇧 English</button><button class="${this._lang === "fr" ? "sel" : ""}" data-lang="fr">🇫🇷 Français</button><button class="${this._lang === "nl" ? "sel" : ""}" data-lang="nl">🇳🇱 Nederlands</button><button class="${this._lang === "es" ? "sel" : ""}" data-lang="es">🇪🇸 Español</button></div>
        <div class="wz-big"><button class="primary" data-wzgo="1">Los geht's →</button><button class="ghost" data-wzdemo>🎬 Erst die Demo ansehen</button></div>
        <p class="dim small">Nichts wird geschaltet, bevor du am Ende auf „Speichern“ drückst. Den Assistenten findest du jederzeit unter Einstellungen → Hilfe.</p>`;
    } else if (st.id === "miner") {
      const d = this._direkt || {};
      const verb = Object.entries(d).map(([nr, m]) => `<li>✓ Miner ${nr}: ${escapeHtml(m.modell || m.ip || "")} ${m.verbunden ? "" : "(offline)"}</li>`).join("");
      html = `<h2>Miner verbinden</h2>
        ${verb ? `<ul class="wz-ok">${verb}</ul><p class="dim">Weitere Miner kannst du später unter Einstellungen → Miner verbinden hinzufügen.</p>` : `
        <p>Am einfachsten: direkt per IP-Adresse verbinden – Antminer (Bitmain, Braiins OS, VNish, LuxOS), WhatsMiner, Avalon und weitere. Danach werden Schalter, Leistung, Hashrate und Temperaturen automatisch zugeordnet.</p>
        <div class="wz-row"><input type="text" data-k="wz-ip" placeholder="IP-Adresse, z. B. 192.168.1.50"><select data-k="wz-art"><option value="pyasic">Automatisch (pyasic)</option><option value="braiins">Braiins OS+ API</option></select><button class="primary" data-wzconnect>Verbinden</button><button class="ghost" data-wzscan>Im Netz suchen</button></div>
        <div data-k="wz-found"></div><p class="ed-msg" data-k="wz-msg"></p>
        <details><summary>Ich nutze hass-miner oder eigene Entitäten</summary>${this._wzRole("miner_switch", 0)}${this._wzRole("power_limit", 0)}${this._wzRole("hashrate", 0)}</details>`}`;
    } else if (st.id === "fertig") {
      const req = w.anw === "ueberschuss" ? (w.kue === "luft" ? ["netz"] : ["netz", "wasser1", "wasser2"]) : (!Number(w.set && w.set.hat_puffer !== undefined ? w.set.hat_puffer : 1) ? ["hk_vorlauf", "hk_ruecklauf", "wasser1", "netz", "kuehlpumpe"] : ["puffer_oben", "puffer_unten", "wasser1", "netz", "kuehlpumpe"]);
      const minerOk = Object.keys(this._direkt || {}).length || w.map.miner_switch;
      const rows = [...req.map((k) => [((this._roles || []).find((r) => r.key === k) || {}).label || k, !!(w.map[k] && this._hass.states[w.map[k]])]), ["Miner", !!minerOk]];
      if (w.anw === "ueberschuss" && w.kue !== "luft") rows.push(["Pumpe (Notkühler oder Miner)", !!((w.map.pumpe_kuehler && this._hass.states[w.map.pumpe_kuehler]) || (w.map.kuehlpumpe && this._hass.states[w.map.kuehlpumpe]))]);
      const ok = rows.every((r) => r[1]);
      html = `<h2>${ok ? "Alles bereit 🎉" : "Fast fertig"}</h2>
        <ul class="wz-check">${rows.map(([l, v]) => `<li class="${v ? "ok" : "bad"}">${v ? "✓" : "✗"} ${escapeHtml(l)}</li>`).join("")}</ul>
        ${ok ? `<p>Speichern übernimmt die Zuordnung. Danach kannst du direkt auf Automatik schalten – oder erst in Ruhe im Handbetrieb testen.</p>` : `<p class="bad-line">Ohne die rot markierten Sensoren kann die Automatik nicht sicher laufen. Du kannst trotzdem speichern und später ergänzen.</p>`}
        <label class="chk"><input type="checkbox" data-wzs="beobachten" ${Number(w.set.beobachten ?? 1) ? "checked" : ""}> 👁️ <b>Erst nur beobachten</b> (empfohlen) – die ersten Tage rechnet alles, aber nichts wird geschaltet. Unter ⚙ › Check &amp; Hilfe siehst du, was sie getan hätte.</label>
        <div data-k="wz-test"></div>
        <div class="wz-big"><button class="primary" data-wzsave="auto" ${ok ? "" : "disabled"}>Speichern &amp; Automatik einschalten</button><button class="ghost" data-wzsave="hand">Speichern (Handbetrieb)</button></div>
        <p class="ed-msg" data-k="wz-msg"></p>`;
    } else {
      const sichtbar = (k) => {
        if (k.startsWith("kamin_")) return !!Number(w.set.kamin_aktiv);
        if (k.startsWith("oel_")) return (w.set.kessel || "keiner") !== "keiner";
        if (k.startsWith("ww_")) return !!Number(w.set.ww_vorhanden);
        return true;
      };
      html = `<h2>${st.t}</h2><p class="dim">${st.txt || ""}</p><div class="wz-fields">${(st.roles || []).filter(([k]) => w.anw === "ueberschuss" || sichtbar(k)).map(([k, p]) => this._wzRole(k, p)).join("")}</div>`;
      if (st.set)
        html += `<div class="wz-fields">${st.set
          .map(([k, typ, l, u, step]) =>
            typ === "bool"
              ? `<label class="chk"><input type="checkbox" data-wzs="${k}" ${Number(w.set[k]) ? "checked" : ""}> ${l}</label>`
              : typ === "sel"
              ? `<label class="wz-f"><span>${l}</span><span class="u"><select data-wzs="${k}" data-sel="1">${u.map(([v, t]) => `<option value="${v}" ${(w.set[k] || "keiner") === v ? "selected" : ""}>${t}</option>`).join("")}</select></span></label>`
              : `<label class="wz-f"><span>${l}</span><span class="u"><input type="number" step="${step}" min="0" data-wzs="${k}" value="${w.set[k] ?? ""}"> ${u}</span></label>`
          )
          .join("")}</div>`;
    }
    this.$("wz-body").innerHTML = html;
    if (st.id === "fertig" && this._hass && !this._demo) {
      this._hass
        .callWS({ type: "s21_heizung/selbsttest" })
        .then((r) => {
          const box = this.$("wz-test");
          const p = (r.punkte || []).filter((x) => x.stufe !== "hinweis");
          if (box && p.length) box.innerHTML = `<p class="dim small">Selbsttest mit den aktuell gespeicherten Sensoren:</p><ul class="wz-check">${p.slice(0, 6).map((x) => `<li class="${x.stufe === "fehler" ? "bad" : ""}">${x.stufe === "fehler" ? "✗" : "⚠"} ${escapeHtml(x.text)}${x.hilfe ? ` <small>${escapeHtml(x.hilfe)}</small>` : ""}</li>`).join("")}</ul>`;
        })
        .catch(() => {});
    }
    this.$("wz-back").hidden = w.i === 0;
    this.$("wz-next").hidden = st.id === "start" || st.id === "fertig";
  }

  _wzCollect() {
    const w = this._wz;
    this.$("wz-body").querySelectorAll("[data-wz]").forEach((i) => (w.map[i.dataset.wz] = i.value.trim()));
    this.$("wz-body").querySelectorAll("[data-wzs]").forEach((i) => (w.set[i.dataset.wzs] = i.dataset.sel ? i.value : i.type === "checkbox" ? (i.checked ? 1 : 0) : parseFloat(String(i.value).replace(",", ".")) || 0));
  }

  _wzSetup() {
    const body = this.$("wz-body");
    this.$("wz-close").addEventListener("click", () => {
      this.$("wz-modal").hidden = true;
      try {
        localStorage.setItem("s21_wz_skip", "1");
      } catch (e) {}
    });
    this.$("wz-back").addEventListener("click", () => {
      this._wzCollect();
      this._wz.i = Math.max(0, this._wz.i - 1);
      this._wzRender();
    });
    this.$("wz-next").addEventListener("click", () => {
      this._wzCollect();
      this._wz.i = Math.min(this._wzSteps().length - 1, this._wz.i + 1);
      this._wzRender();
    });
    body.addEventListener("input", (ev) => {
      const k = ev.target.dataset && ev.target.dataset.wz;
      if (!k) return;
      this._wz.map[k] = ev.target.value.trim();
      const s = this._hass.states[this._wz.map[k]];
      const small = ev.target.parentElement.querySelector("small");
      if (small) small.textContent = s ? `${s.state}${s.attributes.unit_of_measurement ? " " + s.attributes.unit_of_measurement : ""} · ${s.attributes.friendly_name || ""}` : this._wz.map[k] ? "⚠ nicht gefunden" : "";
      ev.target.parentElement.classList.toggle("need", false);
    });
    body.addEventListener("click", async (ev) => {
      const t = ev.target.closest("button");
      if (!t) return;
      const msg = (x, c = "") => {
        const m = this.$("wz-msg");
        if (m) {
          m.textContent = x;
          m.className = `ed-msg ${c}`;
        }
      };
      if (t.dataset.wzan) {
        this._wz.anw = t.dataset.wzan;
        this._wzRender();
      } else if (t.dataset.wzkue) {
        this._wz.kue = t.dataset.wzkue;
        this._wzRender();
      } else if (t.dataset.lang) {
        this._setLang(t.dataset.lang);
        this._wzRender();
      } else if (t.dataset.wzgo) {
        this._wz.i = 1;
        this._wzRender();
      } else if (t.hasAttribute("data-wzdemo")) {
        this.$("wz-modal").hidden = true;
        this._demoStart();
      } else if (t.hasAttribute("data-wzconnect") || t.dataset.wzip) {
        const ip = t.dataset.wzip || this.$("wz-ip").value.trim();
        if (!ip) return msg("Bitte IP-Adresse eingeben.", "bad");
        t.disabled = true;
        msg("Verbinde … (beim ersten Mal wird pyasic installiert, bis zu einer Minute)");
        try {
          const r = await this._hass.callWS({ type: "s21_heizung/braiins_connect", nr: 1, ip, art: this.$("wz-art") ? this.$("wz-art").value : "pyasic" });
          msg(`✓ ${r.modell || "Miner"} verbunden – ${r.zugeordnet} Sensoren zugeordnet.`, "ok");
          setTimeout(async () => {
            await this._loadConfig();
            Object.assign(this._wz.map, Object.fromEntries(Object.entries(this._cfg).filter(([, v]) => v)));
            this._wzRender();
          }, 5000);
        } catch (e) {
          msg(`Verbinden fehlgeschlagen: ${e.message || e.code || e}`, "bad");
        }
        t.disabled = false;
      } else if (t.hasAttribute("data-wzscan")) {
        t.disabled = true;
        msg("Suche Miner im Netzwerk … (bis zu 2 Minuten)");
        try {
          const r = await this._hass.callWS({ type: "s21_heizung/miner_suchen" });
          const list = r.miner || [];
          this.$("wz-found").innerHTML = list.map((m) => `<button class="ghost small" data-wzip="${escapeHtml(m.ip)}">${escapeHtml(m.ip)} · ${escapeHtml(m.modell || "")} verbinden</button>`).join(" ");
          msg(list.length ? `✓ ${list.length} gefunden` : "Kein Miner gefunden – IP von Hand eintragen", list.length ? "ok" : "bad");
        } catch (e) {
          msg(`Suche fehlgeschlagen: ${e.message || e}`, "bad");
        }
        t.disabled = false;
      } else if (t.dataset.wzsave) {
        this._wzCollect();
        t.disabled = true;
        try {
          const entities = {};
          (this._roles || []).forEach((r) => {
            const v = this._wz.map[r.key];
            if (v !== undefined && v !== ((this._cfg || {})[r.key] || "")) entities[r.key] = v;
          });
          if (Object.keys(entities).length) {
            const r = await this._hass.callWS({ type: "s21_heizung/set_entities", entities });
            this._cfg = r.entities || this._cfg;
          }
          const keys = ["beobachten", "hat_miner", "wp_puffer", "f_raeume", "wp_nenn_kw", "wp_cop_a2", "wp_cop_a7", "wp_vl_puffer", "wp_el_min_kw", "wp_el_max_kw", "netz_negativ", "strompreis", "puffer_liter", "puffer_min_nutz", "puffer_min_unten", "hat_puffer", "kamin_aktiv", "kessel", "ww_vorhanden", "hat_speicher", "solar_seite", "einspeiseverguetung", "speicher_prio", "miner_anzahl"];
          if (this._wz.map.speicher_soc || this._wz.map.speicher_leistung) this._wz.set.hat_speicher = 1;
          if (this._wz.anw === "ueberschuss") delete this._wz.set.kessel;
          await this._putSettings({ ...Object.fromEntries(keys.filter((k) => this._wz.set[k] !== undefined).map((k) => [k, this._wz.set[k]])), kuehlung: this._wz.kue || "hydro", ...(this._wzExtra ? this._wzExtra() : {}) });
          await this._hass.callService("select", "select_option", { entity_id: "select.s21_heizung_anwendung", option: this._wz.anw === "ueberschuss" ? "Überschuss-Mining" : "Heizung" });
          this._lastUeb = null;
          if (t.dataset.wzsave === "auto") {
            const id = this.id("steuerung") || "select.s21_heizung_steuerung";
            await this._hass.callService("select", "select_option", { entity_id: id, option: "Automatik" });
          }
          try {
            localStorage.setItem("s21_wz_skip", "1");
          } catch (e) {}
          msg("✓ Gespeichert", "ok");
          setTimeout(() => {
            this.$("wz-modal").hidden = true;
            this._loadConfig();
            this._setView("overview");
          }, 900);
        } catch (e) {
          msg(`Speichern fehlgeschlagen: ${e.message || e.code || e}`, "bad");
          t.disabled = false;
        }
      }
    });
  }

  _wzMaybeAuto() {
    if (this._demo || !this._roles || !this._roles.length) return;
    let skip = false;
    try {
      skip = localStorage.getItem("s21_wz_skip") === "1";
    } catch (e) {}
    const c = this._cfg || {};
    const keinMiner = !c.miner_switch && !Object.keys(this._direkt || {}).length;
    const ohneMiner = Number((this._settings || {}).hat_miner ?? 1) === 0;
    const fehlt = ohneMiner ? !c.netz : this._ueb() ? !c.netz || keinMiner : ["puffer_oben", "kuehlpumpe"].some((k) => !c[k]) || keinMiner;
    if (fehlt && !skip && this.$("wz-modal").hidden) this._wzOpen();
  }

  /* ----- Demo ----- */
  async _demoStart() {
    try {
      const mod = await import(new URL(`./s21-heizung-demo.js?v=${PANEL_VERSION}`, import.meta.url).href);
      this._demoBack = { cfg: this._cfg, settings: this._settings, direkt: this._direkt, view: this._view };
      this._demo = mod.demoHass(this._roles, (h) => this._setHass(h));
      this._resetCaches();
      this.$("demo-bar").hidden = false;
      this._setHass(this._demo.hass);
      this._setView("overview");
    } catch (e) {
      alert(`Demo konnte nicht geladen werden: ${e.message || e}`);
    }
  }

  _demoStop() {
    this._demo = null;
    this.$("demo-bar").hidden = true;
    this._resetCaches();
    this._setHass(this._realHass);
  }

  _resetCaches() {
    this._cfgRequested = false;
    this._hist = null;
    this._histAt = 0;
    this._statsAt = 0;
    this._eventsAt = 0;
    this._yearAt = 0;
    this._rangeData = {};
    this._mining = null;
    this._fp = null;
    this._fpAt = 0;
    this._dkInfoAt = 0;
    this._direkt = {};
  }

  /* ----- Sprache ----- */
  _setLang(l) {
    const vorher = this._lang;
    this._lang = ["en", "fr", "nl", "es"].includes(l) ? l : "de";
    if (vorher && vorher !== "de" && this._lang !== "de" && vorher !== this._lang && this._enLang) {
      try {
        localStorage.setItem("s21_lang", this._lang);
      } catch (e) {}
      location.reload();
      return;
    }
    try {
      localStorage.setItem("s21_lang", this._lang);
    } catch (e) {}
    if (this._applyLang) this._applyLang();
  }

  /* ----- Diagnose ----- */
  async _diagnose() {
    try {
      const data = await this._hass.callWS({ type: "s21_heizung/diagnose" });
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `energiezentrale-diagnose-${new Date().toISOString().slice(0, 16).replace(":", "")}.json`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(a.href), 5000);
    } catch (e) {
      alert(`Diagnose fehlgeschlagen: ${e.message || e.code || e}`);
    }
  }

  async _protokoll(leeren = false) {
    const box = this.$("pk-liste");
    if (!box) return;
    try {
      const r = await this._hass.callWS({ type: "s21_heizung/protokoll", leeren });
      const l = r.eintraege || [];
      box.innerHTML = l.length
        ? `<div class="pk">${l
            .map((e) => `<div class="pk-e ${e.stufe === "WARNING" ? "w" : "e"}"><span class="pk-z">${new Date(e.zeit * 1000).toLocaleString("de-DE", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" })}</span> <b>${e.stufe === "WARNING" ? "⚠ Warnung" : "⛔ Fehler"}</b> <span class="dim">${escapeHtml(e.quelle)}</span>${e.anzahl > 1 ? ` <span class="pill">${e.anzahl}×</span>` : ""}<div>${escapeHtml(e.text)}</div></div>`)
            .join("")}</div>`
        : `<p class="dim">✅ Keine Warnungen oder Fehler seit dem letzten Start.</p>`;
      const bl = this.$("beob-liste");
      const an = !!Number((this._settings || {}).beobachten);
      const bb = this.$("beob-btn");
      if (bb) {
        bb.textContent = an ? "an" : "aus";
        bb.classList.toggle("on", an);
      }
      if (bl) {
        const b = r.beobachtet || [];
        const bz = r.beob_bilanz || {};
        const bilanz = bz.tage_n
          ? `<div class="efz-hin" style="margin-bottom:8px">🧮 <b>Hättest du sie machen lassen:</b> rund <b>${fmt(bz.summe, 2)} €</b> in ${bz.tage_n} Tag${bz.tage_n === 1 ? "" : "en"} (im Schnitt ${fmt(bz.summe / bz.tage_n, 2)} € am Tag), ${fmt(bz.aktionen)} Schaltvorgänge.<br><span class="dim small">Schätzung aus dem Energieplan (Speicher, Wärmepumpe, Auto nach Preis und Sonne) gegenüber „nichts tun“ – Mittel der stündlich gerechneten Pläne. Miner-Heizen und Räume sind nicht eingerechnet.</span></div>`
          : an ? `<p class="dim small">🧮 Die Schätzung „Hättest du sie machen lassen …“ erscheint nach der ersten Stunde mit Energieplan.</p>` : "";
        bl.innerHTML = bilanz + (an || b.length
          ? b.length
            ? `<div class="pk">${b.map((e) => `<div class="pk-e w"><span class="pk-z">${new Date(e.zeit * 1000).toLocaleString("de-DE", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" })}</span> <b>hätte:</b>${e.anzahl > 1 ? ` <span class="pill">${e.anzahl}×</span>` : ""}<div>${escapeHtml(e.text)}</div></div>`).join("")}</div>`
            : `<p class="dim">Bisher hätte sie nichts geschaltet.</p>`
          : "");
      }
    } catch (e) {
      box.innerHTML = `<p class="dim">${escapeHtml(e.message || String(e))}</p>`;
    }
  }

  _renderFluss() {
    const box = this.$ && this.$("ef-svg");
    if (!box) return;
    const st = this.st && this.st("status");
    const d = (st && st.attributes && st.attributes.fluss) || null;
    const k = JSON.stringify(d);
    if (k === this._efKey) return;
    this._efKey = k;
    box.innerHTML = d && Object.keys(d).length ? flussSvg(d) : `<p class="dim">Noch keine Daten.</p>`;
  }

  _beobBanner() {
    const b = this.$ && this.$("beob-bar");
    if (b) b.hidden = !Number((this._settings || {}).beobachten) || !!this._demo;
  }

  /* ----- Übersetzung (Englisch) ----- */
  async _applyLang() {
    const en = this._lang !== "de";
    if (en && this._enLang !== this._lang) {
      try {
        const mod = await import(new URL(`./s21-heizung-en.js?v=${PANEL_VERSION}`, import.meta.url).href);
        let dict = mod.EN || {};
        if (this._lang !== "en") {
          /* Französisch, Niederländisch, Spanisch: was fehlt, bleibt Englisch */
          const m2 = await import(new URL(`./s21-heizung-${this._lang}.js?v=${PANEL_VERSION}`, import.meta.url).href);
          dict = { ...dict, ...(m2.T || {}) };
        }
        this._en = dict;
        this._enLang = this._lang;
      } catch (e) {
        console.warn("Hauszentrale: translation not loaded", e);
        return;
      }
    }
    LOCALE = { en: "en-GB", fr: "fr-FR", nl: "nl-NL", es: "es-ES" }[this._lang] || "de-DE";
    if (this.$("lang-sel")) this.$("lang-sel").value = this._lang;
    if (!this._trDone || this._trDone.size > 20000) this._trDone = new Set();
    if (en) {
      if (!this._mo) {
        this._mo = new MutationObserver((muts) => {
          for (const m of muts) {
            if (m.type === "characterData") this._trNode(m.target);
            else m.addedNodes.forEach((n) => this._trTree(n));
          }
        });
        this._mo.observe(this.shadowRoot, { subtree: true, childList: true, characterData: true });
      }
      this._trTree(this.shadowRoot);
      this._update();
    } else if (this._mo) {
      this._mo.disconnect();
      this._mo = null;
      location.reload();
    }
  }

  _tr(t, depth = 0) {
    const dict = this._en;
    if (!dict || !t) return null;
    const trim = t.trim();
    if (!trim || !/[A-Za-zÄÖÜäöüß]/.test(trim)) return null;
    if (dict[trim] !== undefined) return t.replace(trim, dict[trim]);
    const nums = [];
    const key = trim.replace(NUM_RE, (m) => {
      nums.push(m);
      return "#";
    });
    const tpl = dict[key];
    if (tpl === undefined) {
      if (depth > 0) return null;
      const pre = trim.match(/^([^\p{L}\d#„“"(]+ )(.+)$/u);
      if (pre) {
        const r = this._tr(pre[2], 1);
        if (r !== null) return t.replace(trim, pre[1] + r);
      }
      /* Zusammengesetzte Texte: Teile einzeln übersetzen (·, –, Klammern, Doppelpunkt) */
      const parts = trim.split(/( · | – |: |, | \(|\)$|\) \()/);
      if (parts.length < 2) return null;
      let hit = false;
      const out = parts
        .map((p) => {
          if (!p || /^( · | – |: |, | \(|\)|\) \()$/.test(p)) return p;
          const r = this._tr(p, 1);
          if (r !== null) hit = true;
          return r !== null ? r : p;
        })
        .join("");
      return hit ? t.replace(trim, out) : null;
    }
    let i = 0;
    const out = tpl.replace(/#/g, () => enNum(nums[i++] ?? ""));
    return t.replace(trim, out);
  }

  _trNode(n) {
    if (n.nodeType !== 3) return;
    const p = n.parentNode && n.parentNode.nodeName;
    if (p === "STYLE" || p === "SCRIPT") return;
    if (this._trDone.has(n.data)) return;
    const r = this._tr(n.data);
    if (r !== null && r !== n.data) {
      this._trDone.add(r);
      n.data = r;
    }
  }

  _trTree(root) {
    if (!root) return;
    if (root.nodeType === 3) return this._trNode(root);
    const tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT | NodeFilter.SHOW_ELEMENT);
    let n = tw.currentNode;
    while (n) {
      if (n.nodeType === 3) this._trNode(n);
      else if (n.getAttribute) {
        for (const a of ["title", "placeholder", "aria-label"]) {
          const v = n.getAttribute(a);
          if (v && !this._trDone.has(v)) {
            const r = this._tr(v);
            if (r !== null && r !== v) {
              this._trDone.add(r);
              n.setAttribute(a, r);
            }
          }
        }
      }
      n = tw.nextNode();
    }
  }

  /* ----- Überschuss-Mining ----- */
  _ueb() {
    const sa = ((this.st("status") || {}).attributes) || {};
    if (sa.anwendung) return sa.anwendung === "ueberschuss";
    const a = this._hass && this._hass.states["select.s21_heizung_anwendung"];
    return !!a && a.state === "Überschuss-Mining";
  }

  _luft() {
    return this._ueb() && ((this._settings || {}).kuehlung || "hydro") === "luft";
  }

  _applyAnwendung() {
    const ueb = this._ueb();
    const luft = this._luft();
    if (this._lastUeb === `${ueb}${luft}`) return;
    this._lastUeb = `${ueb}${luft}`;
    this.classList.toggle("ueb", ueb);
    this.classList.toggle("luft", luft);
    if (ueb && this._view === "anlage") this._setView("overview");
    this.$("an-seg") && this.$("an-seg").querySelectorAll("[data-an]").forEach((b) => b.classList.toggle("sel", b.dataset.an === (ueb ? "ueberschuss" : "heizung")));
    this.$("kue-seg") && this.$("kue-seg").querySelectorAll("[data-kue]").forEach((b) => b.classList.toggle("sel", b.dataset.kue === ((this._settings || {}).kuehlung || "hydro")));
    if (this._roles) this._ausRebuild();
  }

  async _setAnwendung(an) {
    await this._hass.callService("select", "select_option", { entity_id: "select.s21_heizung_anwendung", option: an === "ueberschuss" ? "Überschuss-Mining" : "Heizung" });
    this._lastUeb = null;
    this._fpAt = 0;
    setTimeout(() => {
      this._applyAnwendung();
      this._update();
      this._loadFahrplan(true);
    }, 600);
  }

  _ausSync() {
    const s = this._settings || {};
    this.classList.toggle("solar", !!Number(s.solar_seite));
    if (!Number(s.solar_seite) && this._view === "solar") this._setView("overview");
    const c = this._ctx();
    const cur = { kamin_aktiv: Number(s.kamin_aktiv) ? "1" : "0", kessel: c.kessel, ww_vorhanden: Number(s.ww_vorhanden) ? "1" : "0", hat_speicher: Number(s.hat_speicher) ? "1" : "0", hat_puffer: Number(s.hat_puffer ?? 1) ? "1" : "0", wp_puffer: Number(s.wp_puffer) ? "1" : "0", solar_seite: Number(s.solar_seite) ? "1" : "0" };
    if (!c.ueb) cur.kessel = s.kessel || "keiner";
    const box = this.$("aus");
    if (box) box.querySelectorAll("[data-aus]").forEach((b) => b.classList.toggle("on", cur[b.dataset.aus] === b.dataset.val));
    const t = this.$("a-aus-txt");
    if (t) {
      const kn = { keiner: "kein Kessel", oel: "Ölkessel", gas: "Gaskessel", wp: "Wärmepumpe", pellets: "Pelletkessel", fernwaerme: "Fernwärme" }[s.kessel || "keiner"];
      const txt = `Ausstattung: ${[Number(s.hat_puffer ?? 1) ? "Puffer" : "ohne Puffer", Number(s.kamin_aktiv) ? "Kamin" : "kein Kamin", kn, ...(Number(s.wp_puffer) && s.kessel !== "wp" ? ["Wärmepumpe am Puffer"] : []), Number(s.ww_vorhanden) ? "Warmwasser" : "kein Warmwasser"].join(" · ")}`;
      if (t.textContent !== txt) t.textContent = txt;
    }
  }

  _ausRebuild() {
    this._buildEditor();
    this._buildSettingsForm();
    this._aSig = null;
    this._ausSync();
  }

  async _setAus(k, v) {
    const val = k === "kessel" ? v : Number(v);
    const extra = k === "ww_vorhanden" && !val ? { ww_aktiv: 0 } : {};
    if (await this._putSettings({ [k]: val, ...extra })) {
      this._ausRebuild();
      this._update();
    }
  }

  async _setKuehlung(k) {
    await this._putSettings({ kuehlung: k });
    this._lastUeb = null;
    this._applyAnwendung();
    this._update();
  }

  _netzImport() {
    const s = this.st("netz");
    let v = s ? parseFloat(s.state) : NaN;
    if (!Number.isFinite(v)) return NaN;
    const u = String((s.attributes || {}).unit_of_measurement || "").toLowerCase();
    if (u === "kw") v *= 1000;
    return Number((this._settings || {}).netz_negativ) ? v : -v; /* positiv = Bezug, negativ = Einspeisung */
  }

  _renderFlow() {
    const ml = this._hass.states["sensor.s21_heizung_miner_leistung"];
    const miner = ml && Number.isFinite(parseFloat(ml.state)) ? parseFloat(ml.state) : this.num("leistung");
    const netz = this._netzImport();
    const pvGen = this._pvW();
    const akku = this._akkuW();
    const soc = this._socGesamt();
    const imp = Number.isFinite(netz) ? Math.max(0, netz) : NaN;
    const exp = Number.isFinite(netz) ? Math.max(0, -netz) : NaN;
    const haus = Number.isFinite(pvGen) && Number.isFinite(netz) ? pvGen + netz - (Number.isFinite(miner) ? miner : 0) - (Number.isFinite(akku) ? akku : 0) : NaN;
    const kw = (w) => (!Number.isFinite(w) ? "–" : Math.abs(w) >= 1000 ? `${fmt(w / 1000, 1)} kW` : `${fmt(w)} W`);
    this._set("fl-pv", kw(pvGen));
    this._set("fl-haus", kw(haus));
    this._set("fl-miner", kw(miner));
    this._set("fl-netz", !Number.isFinite(netz) ? "–" : exp > 30 ? kw(exp) : kw(imp));
    this._set("fl-netz-l", !Number.isFinite(netz) ? "Netz" : exp > 30 ? "Einspeisung" : "Netzbezug");
    this._set("fl-akku", Number.isFinite(soc) ? `${fmt(soc)} %` : kw(akku));
    this._set("fl-akku-l", !Number.isFinite(akku) ? "Akku" : akku > 30 ? "Akku lädt" : akku < -30 ? "Akku entlädt" : "Akku");
    this._set("fl-hash", Number.isFinite(this.num("hashrate")) ? `${fmt(this.num("hashrate"), 1)} TH/s` : "");
    const card = this.$("flow-card");
    if (card) {
      card.classList.toggle("akku", Number.isFinite(akku) || Number.isFinite(soc));
      const on = (k, b) => card.querySelector(`[data-fl="${k}"]`) && card.querySelector(`[data-fl="${k}"]`).classList.toggle("on", !!b);
      on("pv", pvGen > 30 || (!Number.isFinite(pvGen) && miner > 200 && !(imp > 30)));
      on("miner", miner > 30);
      on("haus", haus > 30 || !Number.isFinite(haus));
      on("netz", Number.isFinite(netz) && Math.abs(netz) > 30);
      card.querySelector('[data-fl="netz"]') && card.querySelector('[data-fl="netz"]').classList.toggle("rev", imp > 30);
      on("akku", Number.isFinite(akku) && Math.abs(akku) > 30);
      card.querySelector('[data-fl="akku"]') && card.querySelector('[data-fl="akku"]').classList.toggle("rev", akku < -30);
    }
    /* Kennzahlen unter dem Bild */
    const sa = ((this.st("status") || {}).attributes) || {};
    const r = sa.rentabel || {};
    const eins = Number((this._settings || {}).einspeiseverguetung) * 100;
    this._set("k-mct", Number.isFinite(r.mining_ct) ? `${fmt(r.mining_ct, 1)} ct/kWh` : "–");
    this._set("ub-mct", Number.isFinite(r.mining_ct) ? `${fmt(r.mining_ct, 1)} ct` : "–");
    this._set("ub-mct-src", Number.isFinite(r.sats_kwh) ? `${fmt(r.sats_kwh)} sats je kWh` : "");
    this._set("ub-eins", Number.isFinite(eins) ? `${fmt(eins, 1)} ct` : "–");
    this._set("ub-eins-src", sa.einspeise_lohnt ? "⚠ Einspeisen lohnt gerade mehr" : Number.isFinite(r.mining_ct) && r.mining_ct > eins ? `✓ Mining bringt ${fmt(r.mining_ct - eins, 1)} ct mehr` : "");
    const lab = sa.labor || {};
    const m = (lab.monate || {})[new Date().toISOString().slice(0, 7)] || {};
    this._set("ub-pv", `${fmt(m.pv_kwh || 0, 1)} kWh`);
    this._set("ub-pv-src", `${fmt(m.sats || 0)} sats diesen Monat`);
    const quote = m.strom_kwh > 0 ? (m.pv_kwh / m.strom_kwh) * 100 : NaN;
    this._set("ub-quote", Number.isFinite(quote) ? `${fmt(quote)} %` : "–");
    this._set("ub-quote-src", m.netz_kwh > 0.05 ? `${fmt(m.netz_kwh, 1)} kWh aus dem Netz` : "nur Sonnenstrom");
    const mehr = (m.ertrag_eur || 0) - (m.pv_kwh || 0) * (eins / 100) - (m.netz_kwh || 0) * (Number((this._settings || {}).strompreis) || 0);
    this._set("ub-mehr", `${mehr >= 0 ? "+" : ""}${fmt(mehr, 2)} €`);
    const el = this.$("ub-mehr");
    if (el) el.className = mehr >= 0 ? "pos" : "verlust";
  }

  async _renderUebAuswertung() {
    const box = this.$("ua-body");
    if (!box) return;
    const sa = ((this.st("status") || {}).attributes) || {};
    const mon = (sa.labor || {}).monate || {};
    const st = this._settings || {};
    const eins = Number(st.einspeiseverguetung) || 0;
    const preis = Number(st.strompreis) || 0;
    /* PV-Erzeugung je Monat aus der Statistik (für die Eigenverbrauchsquote) */
    const pvId = (this._cfg || {}).pv_erzeugung;
    if (pvId && (!this._uaPvAt || Date.now() - this._uaPvAt > 3600e3)) {
      this._uaPvAt = Date.now();
      try {
        const start = new Date();
        start.setMonth(start.getMonth() - 12, 1);
        start.setHours(0, 0, 0, 0);
        const s = await this._statSeries([pvId], start, "month", "mean");
        const u = String(((this._hass.states[pvId] || {}).attributes || {}).unit_of_measurement || "W").toLowerCase();
        this._uaPv = {};
        (s[pvId] || []).forEach(([t, v]) => {
          const d = new Date(t);
          const tage = new Date(d.getFullYear(), d.getMonth() + 1, 0).getDate();
          this._uaPv[`${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}`] = (v * (u === "kw" ? 1000 : 1) * 24 * tage) / 1000;
        });
      } catch (e) {
        this._uaPv = {};
      }
    }
    const keys = Object.keys(mon).sort().reverse().slice(0, 12);
    if (!keys.length) {
      box.innerHTML = `<p class="dim">Noch keine Monatswerte – sie werden ab jetzt gezählt.</p>`;
      return;
    }
    let sum = { pv: 0, netz: 0, sats: 0, eur: 0, alt: 0, mehr: 0 };
    const rows = keys
      .map((k) => {
        const m = mon[k];
        const pv = m.pv_kwh || 0;
        const netz = m.netz_kwh || 0;
        const alt = pv * eins;
        const mehr = (m.ertrag_eur || 0) - alt - netz * preis;
        const gen = (this._uaPv || {})[k];
        const quote = gen > 0 && pv <= gen * 1.05 ? (pv / gen) * 100 : NaN;
        sum = { pv: sum.pv + pv, netz: sum.netz + netz, sats: sum.sats + (m.sats || 0), eur: sum.eur + (m.ertrag_eur || 0), alt: sum.alt + alt, mehr: sum.mehr + mehr };
        const name = new Date(`${k}-01T12:00:00`).toLocaleDateString(LOCALE, { month: "short", year: "numeric" });
        return `<tr><td>${name}</td><td>${fmt(pv, 1)}</td><td>${Number.isFinite(quote) ? fmt(quote) + " %" : "–"}</td><td>${fmt(netz, 1)}</td><td>${fmt(m.sats || 0)}</td><td>${pv > 0 ? fmt((m.sats || 0) / Math.max(0.01, pv + netz)) : "–"}</td><td>${fmt(m.ertrag_eur || 0, 2)} €</td><td>${fmt(alt, 2)} €</td><td class="${mehr >= 0 ? "pos" : "neg"}">${mehr >= 0 ? "+" : ""}${fmt(mehr, 2)} €</td></tr>`;
      })
      .join("");
    const html = `<div class="gw-stats">
        <div class="gw-stat"><span>PV selbst genutzt</span><b>${fmt(sum.pv, 0)} kWh</b><small>statt eingespeist</small></div>
        <div class="gw-stat"><span>Bitcoin erminet</span><b>${fmt(sum.sats)} sats</b><small>${fmt(sum.eur, 2)} € Ertrag</small></div>
        <div class="gw-stat"><span>Einspeisung hätte gebracht</span><b>${fmt(sum.alt, 2)} €</b><small>${fmt(eins * 100, 1)} ct/kWh</small></div>
        <div class="gw-stat"><span>Mehrerlös durch Mining</span><b class="${sum.mehr >= 0 ? "pos" : "neg"}">${sum.mehr >= 0 ? "+" : ""}${fmt(sum.mehr, 2)} €</b><small>nach Netzstrom</small></div>
      </div>
      <div class="table-wrap"><table class="btable"><tr><th>Monat</th><th>PV → Miner kWh</th><th>Eigenverbrauch durch Mining</th><th>Netz kWh</th><th>sats</th><th>sats je kWh</th><th>Ertrag</th><th>Einspeisung stattdessen</th><th>Mehrerlös</th></tr>${rows}</table></div>
      <p class="dim small">Mehrerlös = Bitcoin-Ertrag − entgangene Einspeisevergütung − Netzstrom. „Eigenverbrauch durch Mining“ = Anteil deiner PV-Erzeugung, den die Miner genutzt haben${pvId ? "" : " (dafür unter Sensoren „PV-Erzeugung“ zuordnen)"}. Monatswerte werden ab Version 2.1 gezählt.</p>`;
    if (box.innerHTML !== html) box.innerHTML = html;
  }

  /* ----- 2.2: Erträge, Pool-Vergleich, Steuer-Liste, Jahresbericht, Miner-Vergleich ----- */
  async _loadErtraege(poolNeu = false) {
    if (!this._hass || this._erBusy) return this._er;
    if (!poolNeu && this._er && Date.now() - this._erAt < 10 * 60e3) return this._er;
    this._erBusy = true;
    try {
      this._er = await this._hass.callWS({ type: "s21_heizung/ertraege", pool_neu: !!poolNeu });
      this._erAt = Date.now();
    } catch (e) {
      this._er = this._er || { tage: [], pool: {} };
    }
    this._erBusy = false;
    return this._er;
  }

  async _renderPool(poolNeu = false) {
    const box = this.$("pv-body");
    if (!box) return;
    const er = await this._loadErtraege(poolNeu);
    const b = this.$("pv-badge");
    const mp = (er.miner_pools || []).filter(Boolean);
    const fremd = mp.length && !mp.some((u) => /braiins|slushpool/i.test(u));
    const fremdTxt = fremd ? `<p class="bad-line">⚠ Dein Miner ist mit <code>${escapeHtml(mp[0])}</code> verbunden – das ist nicht Braiins Pool. Der Vergleich funktioniert nur mit Braiins Pool; andere Pools haben keine einheitliche Schnittstelle. Die Bitcoin-Werte bleiben dann eine Schätzung aus der Hashrate.</p>` : "";
    if (!er.pool_token) {
      b.textContent = "kein Token";
      b.className = "badge";
      box.innerHTML = `${fremdTxt}<p>Vergleicht, was dein Miner laut Hashrate verdienen müsste, mit dem, was <b>Braiins Pool</b> wirklich gutschreibt.</p>
        <p class="dim small">So geht's: In Braiins Pool unter Einstellungen → „Access Profiles“ ein Profil mit Leserechten anlegen, den Token kopieren und unten in den Einstellungen bei „Braiins-Pool-Zugangstoken“ eintragen und speichern. Danach erscheinen hier sofort Pool-Hashrate, heutige Gutschrift und Guthaben; der Tagesvergleich folgt mit den täglichen Gutschriften.</p>`;
      return;
    }
    const P = er.pool_profil || {};
    const hatProfil = P.ths_24h != null || P.heute_sats != null || P.guthaben_sats != null;
    const fehlerHtml = er.pool_fehler ? `<p class="bad-line">⚠ ${escapeHtml(er.pool_fehler)}</p>` : "";
    if (!hatProfil && !Object.keys(er.pool || {}).length) {
      b.textContent = er.pool_fehler ? "Fehler" : "wartet";
      b.className = `badge ${er.pool_fehler ? "warn" : ""}`;
      box.innerHTML = `${fremdTxt}${fehlerHtml || `<p class="dim">Noch keine Antwort von Braiins Pool. Mit „Neu laden“ wird sofort abgefragt.</p>`}
        <p class="dim small">Prüfen: Token aus „Access Profiles“ (Leserechte), Miner mit <code>stratum+tcp://eu.stratum.braiins.com:3333</code> und deinem Benutzernamen verbunden, Home Assistant hat Internet.</p>`;
      return;
    }
    const minerTh = this.num("hashrate");
    const poolTh = P.ths_24h != null ? P.ths_24h : P.ths_60m;
    const hq = Number.isFinite(minerTh) && minerTh > 0 && poolTh != null ? (poolTh / minerTh) * 100 : NaN;
    const btcSats = (v) => (v == null ? "–" : `${fmt(v)} sats`);
    const profilHtml = hatProfil
      ? `<div class="gw-stats">
        <div class="gw-stat"><span>Hashrate laut Pool (24 h)</span><b>${poolTh != null ? fmt(poolTh, 1) + " TH/s" : "–"}</b><small>${Number.isFinite(minerTh) ? `Miner meldet ${fmt(minerTh, 1)} TH/s${Number.isFinite(hq) ? ` · ${fmt(hq)} %` : ""}` : ""}</small></div>
        <div class="gw-stat"><span>Heute gutgeschrieben</span><b>${btcSats(P.heute_sats)}</b><small>${P.geschaetzt_sats != null ? `Pool erwartet ${fmt(P.geschaetzt_sats)} sats` : ""}</small></div>
        <div class="gw-stat"><span>Guthaben im Pool</span><b>${btcSats(P.guthaben_sats)}</b><small>${P.gesamt_sats != null ? `insgesamt ${fmt(P.gesamt_sats)} sats` : ""}</small></div>
        <div class="gw-stat"><span>Worker</span><b>${P.worker_ok != null ? fmt(P.worker_ok) + " online" : "–"}</b><small>${P.worker_aus ? `${fmt(P.worker_aus)} offline` : P.user ? escapeHtml(P.user) : ""}</small></div>
      </div>`
      : "";
    const geschaetzt = Object.fromEntries((er.tage || []).map((x) => [x.d, x.sats]));
    const heute = new Date().toISOString().slice(0, 10);
    const poolTage = Object.keys(er.pool || {}).filter((d) => d < heute).sort().slice(-30);
    const tage = poolTage.filter((d) => geschaetzt[d] > 0);
    let vergleich = "";
    if (tage.length) {
      const sumP = tage.reduce((a, d) => a + er.pool[d], 0);
      const sumE = tage.reduce((a, d) => a + geschaetzt[d], 0);
      const q = sumE > 0 ? (sumP / sumE) * 100 : NaN;
      b.textContent = `${fmt(q)} % der Erwartung`;
      b.className = `badge ${q >= 95 ? "ok" : q >= 85 ? "" : "warn"}`;
      vergleich = `<div class="gw-stats">
        <div class="gw-stat"><span>Pool hat gutgeschrieben</span><b>${fmt(sumP)} sats</b><small>${tage.length} Tage</small></div>
        <div class="gw-stat"><span>Laut Hashrate erwartet</span><b>${fmt(sumE)} sats</b><small>Schätzung der Integration</small></div>
        <div class="gw-stat"><span>Verhältnis</span><b class="${q >= 95 ? "pos" : q < 85 ? "verlust" : ""}">${fmt(q, 1)} %</b><small>${q >= 95 ? "passt" : q >= 85 ? "etwas weniger – Pool-Gebühr, Ausfälle?" : "deutlich weniger – prüfen"}</small></div>
      </div>`;
    } else {
      b.textContent = Number.isFinite(hq) ? `Hashrate ${fmt(hq)} %` : "verbunden";
      b.className = `badge ${Number.isFinite(hq) && hq < 85 ? "warn" : "ok"}`;
    }
    const zeigTage = tage.length ? tage : poolTage;
    const max = Math.max(1, ...zeigTage.map((d) => Math.max(er.pool[d], geschaetzt[d] || 0)));
    const bars = zeigTage.length
      ? `<div class="pv-bars">${zeigTage
          .map((d) => `<div class="pv-day" title="${d}: Pool ${fmt(er.pool[d])} sats${geschaetzt[d] ? ` · erwartet ${fmt(geschaetzt[d])} sats` : ""}"><i class="e" style="height:${((geschaetzt[d] || 0) / max) * 100}%"></i><i class="p" style="height:${(er.pool[d] / max) * 100}%"></i></div>`)
          .join("")}</div>
      <div class="gw-legend"><span><i class="pv-e"></i>erwartet</span><span><i class="pv-p"></i>Pool (Tagesgutschrift)</span></div>`
      : "";
    const hinweis = tage.length
      ? `Braiins Pool zahlt nach FPPS – die Gutschrift sollte nahe an der Erwartung liegen. Größere Abweichungen deuten auf abgelehnte Shares, Verbindungsabbrüche, falsche Pool-Gebühr in den Einstellungen oder einen falschen Worker hin.`
      : `Der Tagesvergleich „Pool gegen Erwartung“ braucht abgeschlossene Tage mit beiden Werten: Die Erwartung speichert die Integration seit Version 2.2 je Tag, Gutschriften bucht Braiins Pool täglich gegen 9 Uhr UTC. Bis dahin siehst du oben die Live-Werte des Pools.`;
    const html = `${fremdTxt}${fehlerHtml}${profilHtml}${vergleich}${bars}<p class="dim small">${hinweis} Stand: ${er.pool_stand ? new Date(er.pool_stand).toLocaleString(LOCALE) : "–"}.</p>`;
    if (box.innerHTML !== html) box.innerHTML = html;
  }

  async _steuerCsv() {
    const er = await this._loadErtraege(true);
    const jahr = Number(this.$("jb-jahr").value) || new Date().getFullYear();
    const log = Object.fromEntries((er.tage || []).map((x) => [x.d, x]));
    const pool = er.pool || {};
    const tage = [...new Set([...Object.keys(log), ...Object.keys(pool)])].filter((d) => d.startsWith(`${jahr}-`)).sort();
    if (!tage.length) return alert(`Für ${jahr} gibt es noch keine Tageswerte (gezählt ab Version 2.2).`);
    const kursFallback = Number((((this.st("status") || {}).attributes || {}).ertrag || {}).kurs) || NaN;
    const de = (v, d = 2) => (Number.isFinite(v) ? v.toFixed(d).replace(".", ",") : "");
    const zeilen = [["Datum", "Quelle", "sats", "BTC", "Kurs EUR/BTC", "Wert EUR", "Strom kWh", "davon Sonne kWh", "davon Netz kWh", "Stromkosten Netz EUR", "entgangene Einspeisung EUR", "Ergebnis EUR"].join(";")];
    let summe = 0;
    let sNetz = 0;
    let sPv = 0;
    tage.forEach((d) => {
      const l = log[d] || {};
      const istPool = pool[d] !== undefined;
      const sats = istPool ? pool[d] : l.sats || 0;
      const kurs = l.kurs || kursFallback;
      const eur = (sats / 1e8) * kurs;
      if (Number.isFinite(eur)) summe += eur;
      const pv = Number(l.pv) || 0;
      const kosten = Number(l.netz_eur) || 0;
      const pvEur = Number(l.pv_eur) || 0;
      sNetz += kosten;
      sPv += pvEur;
      zeilen.push([d.split("-").reverse().join("."), istPool ? "Braiins Pool (Gutschrift)" : "geschätzt (Hashrate)", sats, de(sats / 1e8, 8), de(kurs, 0), de(eur, 2), de(l.kwh || 0, 2), de(pv, 2), de(Math.max(0, (l.kwh || 0) - pv), 2), de(kosten, 2), de(pvEur, 2), de((Number.isFinite(eur) ? eur : 0) - kosten - pvEur, 2)].join(";"));
    });
    zeilen.push(["Summe", "", "", "", "", de(summe, 2), "", "", "", de(sNetz, 2), de(sPv, 2), de(summe - sNetz - sPv, 2)].join(";"));
    const text =
      "﻿" +
      zeilen.join("\r\n") +
      "\r\n\r\nHinweis: Aufstellung aus der Hauszentrale, keine Steuerberatung. Stromkosten Netz = Netzanteil des Miners × Strompreis; entgangene Einspeisung = Sonnenstrom des Miners × Einspeisevergütung (beides ab Version 3.5 je Tag erfasst). Wert EUR = sats × Tagesdurchschnittskurs aus den Live-Kursdaten. Für die Steuer zählen die tatsächlichen Gutschriften deines Pools – Tage ohne Pool-Daten sind Schätzungen aus der Hashrate.\r\n";
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([text], { type: "text/csv;charset=utf-8" }));
    a.download = `Mining-Ertraege-${jahr}.csv`;
    document.body.appendChild(a);
    a.click();
    a.remove();
  }

  _jahrWerte(jahr) {
    const mon = ((((this.st("status") || {}).attributes || {}).labor || {}).monate) || {};
    const out = { monate: [] };
    for (let m = 1; m <= 12; m++) {
      const k = `${jahr}-${String(m).padStart(2, "0")}`;
      const v = mon[k] || {};
      out.monate.push({ k, ...v });
      Object.entries(v).forEach(([a, b]) => (out[a] = (out[a] || 0) + b));
    }
    return out;
  }

  _jahresbericht() {
    const jahr = Number(this.$("jb-jahr").value) || new Date().getFullYear();
    const j = this._jahrWerte(jahr);
    const s = this._settings || {};
    const ueb = this._ueb();
    const oelKwh = this._k().eurKwh;
    const maxS = Math.max(1, ...j.monate.map((m) => m.sats || 0));
    const bars = j.monate
      .map((m, i) => `<rect x="${12 + i * 58}" y="${180 - ((m.sats || 0) / maxS) * 160}" width="40" height="${((m.sats || 0) / maxS) * 160}" rx="4" fill="#f08a24"/><text x="${32 + i * 58}" y="198" font-size="11" text-anchor="middle" fill="#666">${MONTHS[i].slice(0, 3)}</text>`)
      .join("");
    const row = (k, v) => `<tr><td>${k}</td><td style="text-align:right"><b>${v}</b></td></tr>`;
    const zeilen = j.monate
      .filter((m) => m.sats || m.strom_kwh)
      .map((m, i) => `<tr><td>${MONTHS[Number(m.k.slice(5)) - 1]}</td><td style="text-align:right">${fmt(m.sats || 0)}</td><td style="text-align:right">${fmt(m.ertrag_eur || 0, 2)} €</td><td style="text-align:right">${fmt(m.strom_kwh || 0, 0)}</td><td style="text-align:right">${fmt(m.pv_kwh || 0, 0)}</td><td style="text-align:right">${fmt(m.waerme_kwh || 0, 0)}</td><td style="text-align:right">${fmt(m.stunden || 0, 0)}</td></tr>`)
      .join("");
    const html = `<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>Hauszentrale – Jahresbericht ${jahr}</title>
<style>body{font-family:system-ui,Roboto,sans-serif;color:#222;max-width:800px;margin:30px auto;padding:0 20px}h1{margin:0;color:#e5534b}h2{font-size:15px;text-transform:uppercase;letter-spacing:.5px;color:#666;margin-top:28px}table{width:100%;border-collapse:collapse}td,th{padding:6px 4px;border-bottom:1px solid #eee;font-size:13px}th{text-align:right;color:#666}th:first-child{text-align:left}.hero{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:18px}.hero div{background:#fff4ea;border-radius:12px;padding:12px 14px}.hero span{font-size:12px;color:#666;display:block}.hero b{font-size:22px}.small{font-size:11px;color:#888}@media print{body{margin:0}}</style></head><body>
<h1>📊 Mein Mining-Jahr ${jahr}</h1><div>Hauszentrale · ${ueb ? "Überschuss-Mining" : "Heizung"}</div>
<div class="hero"><div><span>Bitcoin</span><b>${fmt(j.sats || 0)} sats</b></div><div><span>Ertrag</span><b>${fmt(j.ertrag_eur || 0, 2)} €</b></div><div><span>${ueb ? "PV selbst genutzt" : "Wärme"}</span><b>${fmt(ueb ? j.pv_kwh || 0 : j.waerme_kwh || 0, 0)} kWh</b></div><div><span>Betriebsstunden</span><b>${fmt(j.stunden || 0, 0)}</b></div></div>
<h2>sats je Monat</h2><svg viewBox="0 0 710 205" width="100%">${bars}</svg>
<h2>Monate</h2><table><tr><th>Monat</th><th>sats</th><th>Ertrag</th><th>Strom kWh</th><th>davon PV</th><th>Wärme kWh</th><th>Stunden</th></tr>${zeilen}</table>
<h2>Jahr</h2><table>${row("Strom gesamt", `${fmt(j.strom_kwh || 0, 0)} kWh`)}${row("davon PV", `${fmt(j.pv_kwh || 0, 0)} kWh`)}${row("davon Netz", `${fmt(j.netz_kwh || 0, 0)} kWh`)}
${ueb ? row("Einspeisung hätte gebracht", `${fmt((j.pv_kwh || 0) * (Number(s.einspeiseverguetung) || 0), 2)} €`) : row(`${this._k().name} gespart (Wärme × ${this._k().name}preis)`, `${fmt((j.waerme_kwh || 0) * oelKwh, 2)} €`)}
${row("Gewinn nach Netzstrom", `${fmt(j.gewinn_eur || 0, 2)} €`)}${Number(s.p14a_aktiv) && this._p14aEur(j.netz_kwh || 0) > 0 ? row("§14a Netzentgelt-Rabatt (geschätzt)", `${fmt(this._p14aEur(j.netz_kwh || 0), 2)} €`) : ""}${!ueb && j.oelfrei ? row("Tage ohne Brenner", fmt(j.oelfrei)) : ""}</table>
<p class="small">Erstellt am ${new Date().toLocaleString(LOCALE)} mit Hauszentrale v${PANEL_VERSION}. Monatswerte werden seit Version 1.5 (PV/Netz seit 2.1) gezählt. Bitcoin-Ertrag geschätzt aus Hashrate und Netzwerk-Schwierigkeit.</p>
<script>window.onload=()=>setTimeout(()=>window.print(),300)<\/script></body></html>`;
    const w = window.open("", "_blank");
    if (w) {
      w.document.open();
      w.document.write(html);
      w.document.close();
    }
  }

  /* §14a: Netzentgelt-Rabatt je Jahr (Modul 1 Pauschale + Modul 2 je kWh Netzstrom) */
  _p14aEur(netzKwh) {
    const s = this._settings || {};
    if (!Number(s.p14a_aktiv)) return 0;
    return (Number(s.p14a_pauschale) || 0) + (Number(netzKwh) || 0) * ((Number(s.p14a_rabatt_ct) || 0) / 100);
  }

  _jbFill() {
    const sel = this.$("jb-jahr");
    if (!sel || sel.options.length) return;
    const mon = ((((this.st("status") || {}).attributes || {}).labor || {}).monate) || {};
    const jahre = [...new Set([new Date().getFullYear(), ...Object.keys(mon).map((k) => Number(k.slice(0, 4)))])].sort((a, b) => b - a);
    sel.innerHTML = jahre.map((y) => `<option value="${y}">${y}</option>`).join("");
    if (new Date().getMonth() === 0 && jahre.includes(new Date().getFullYear() - 1)) sel.value = new Date().getFullYear() - 1;
  }

  /* Miner-Vergleich */
  _mvSetup() {
    const P = [
      ["Antminer S21 XP Hydro", 473, 5676],
      ["Antminer S21+ Hydro", 395, 5925],
      ["Antminer S21 Hydro", 335, 5360],
      ["Antminer S21 XP", 270, 3645],
      ["Antminer S21 Pro", 234, 3510],
      ["Antminer S21", 200, 3500],
      ["Antminer S19 XP Hydro", 255, 5304],
      ["Antminer S19j Pro", 104, 3068],
    ];
    this._mvPresets = P;
    const sel = this.$("mv-modell");
    sel.innerHTML = P.map((p, i) => `<option value="${i}">${p[0]}</option>`).join("") + `<option value="eigen">Eigene Werte</option>`;
    const fill = () => {
      const p = P[Number(sel.value)];
      if (p) {
        this.$("mv-ths").value = p[1];
        this.$("mv-w").value = p[2];
      }
      this._renderMv();
    };
    sel.addEventListener("change", fill);
    ["mv-ths", "mv-w", "mv-preis"].forEach((k) => this.$(k).addEventListener("input", () => this._renderMv()));
    fill();
  }

  _renderMv() {
    const box = this.$("mv-body");
    if (!box) return;
    const sa = ((this.st("status") || {}).attributes) || {};
    const mon = (sa.labor || {}).monate || {};
    const keys = Object.keys(mon).sort().slice(-12);
    const s = this._settings || {};
    const ths = Number(this.$("mv-ths").value) || 0;
    const w = Number(this.$("mv-w").value) || 0;
    const preis = Number(this.$("mv-preis").value) || 0;
    const jthNeu = ths > 0 ? w / ths : NaN;
    const jthAlt = Number((sa.rentabel || {}).jth) || this.num("efficiency");
    if (!keys.length || !Number.isFinite(jthNeu) || !Number.isFinite(jthAlt)) {
      box.innerHTML = `<p class="dim">Es braucht mindestens einen Monat mit gezählten Werten und die Effizienz deines Miners (J/TH).</p>`;
      return;
    }
    const sum = (a) => keys.reduce((x, k) => x + (mon[k][a] || 0), 0);
    const f = 12 / keys.length;
    const ertragAlt = sum("ertrag_eur") * f;
    const ertragNeu = ertragAlt * (jthAlt / jthNeu);
    const kwh = sum("strom_kwh") * f;
    const pv = sum("pv_kwh") * f;
    const netz = sum("netz_kwh") * f;
    const ueb = this._ueb();
    const oelKwh = this._k().eurKwh;
    const nebenwert = ueb ? -(pv * (Number(s.einspeiseverguetung) || 0)) : sum("waerme_kwh") * f * oelKwh;
    const kosten = netz * (Number(s.strompreis) || 0) - this._p14aEur(netz);
    const gesamtNeu = ertragNeu + nebenwert - kosten;
    const mehr = ertragNeu - ertragAlt;
    const amEr = mehr > 0 && preis > 0 ? preis / mehr : NaN;
    const amNeu = gesamtNeu > 0 && preis > 0 ? preis / gesamtNeu : NaN;
    const jahre = (x) => (!Number.isFinite(x) ? "nie (bei diesen Werten)" : x > 15 ? "über 15 Jahre" : `ca. ${fmt(x, 1)} Jahre`);
    const html = `<div class="gw-stats">
        <div class="gw-stat"><span>Effizienz</span><b>${fmt(jthNeu, 1)} J/TH</b><small>deiner: ${fmt(jthAlt, 1)} J/TH</small></div>
        <div class="gw-stat"><span>Bitcoin-Ertrag pro Jahr</span><b>${fmt(ertragNeu, 0)} €</b><small>deiner: ${fmt(ertragAlt, 0)} € · ${mehr >= 0 ? "+" : ""}${fmt(mehr, 0)} €</small></div>
        <div class="gw-stat"><span>Als Ersatz amortisiert</span><b>${jahre(amEr)}</b><small>nur über den Mehrertrag</small></div>
        <div class="gw-stat"><span>Als Erstkauf amortisiert</span><b>${jahre(amNeu)}</b><small>${ueb ? "Ertrag − Einspeisung − Netzstrom" : `Ertrag + ${this._k().name} gespart − Netzstrom`}</small></div>
      </div>
      <p class="dim small">Gerechnet mit deiner echten Energie der letzten ${keys.length} Monate (${fmt(kwh, 0)} kWh/Jahr, davon ${fmt(pv, 0)} kWh PV) – der neue Miner bekommt also gleich viel Strom wie deiner, nur effizienter umgesetzt. Kurs und Schwierigkeit wie in diesem Zeitraum; künftig sinkt der Ertrag meist (steigende Schwierigkeit, Halving). Leistungsdaten der Modelle sind ca.-Herstellerangaben – bitte vor dem Kauf prüfen.</p>`;
    if (box.innerHTML !== html) box.innerHTML = html;
  }

  /* ----- Teilen-Bild ----- */
  _shareOpen() {
    this.$("sh-modal").hidden = false;
    const lab = ((this.st("status") || {}).attributes || {}).labor || {};
    const mk = new Date().toISOString().slice(0, 7);
    this._shareDraw((lab.monate || {})[mk] ? "monat" : "gesamt");
  }

  _shareWerte(mode) {
    const lab = ((this.st("status") || {}).attributes || {}).labor || {};
    const mon = lab.monate || {};
    const now = new Date();
    const key = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}`;
    let v, titel;
    if (String(mode).startsWith("jahr")) {
      const y = Number(String(mode).split(":")[1]) || now.getFullYear();
      const jw = this._jahrWerte(y);
      v = { ...jw };
      delete v.monate;
      titel = `Mein Mining-Jahr ${y}`;
    } else if (mode === "gesamt") {
      v = lab.zaehler || {};
      titel = "Seit Inbetriebnahme";
      v = { ...v, oelfrei: v.oelfrei_tage };
    } else {
      const d = mode === "vormonat" ? new Date(now.getFullYear(), now.getMonth() - 1, 1) : now;
      v = mon[key(d)] || {};
      titel = d.toLocaleDateString(LOCALE, { month: "long", year: "numeric" });
    }
    const st = this._settings || {};
    const oelKwh = this._k().eurKwh;
    return {
      titel,
      leer: !Object.keys(v).length,
      waerme: v.waerme_kwh || 0,
      sats: v.sats || 0,
      ertrag: v.ertrag_eur || 0,
      gewinn: v.gewinn_eur || 0,
      stunden: v.stunden || 0,
      strom: v.strom_kwh || 0,
      oel_eur: (v.waerme_kwh || 0) * oelKwh,
      oelfrei: v.oelfrei,
      pv: v.pv_kwh || 0,
      mehr: (v.ertrag_eur || 0) - (v.pv_kwh || 0) * (Number(st.einspeiseverguetung) || 0) - (v.netz_kwh || 0) * (Number(st.strompreis) || 0),
    };
  }

  _shareDraw(mode) {
    this._shareMode = mode;
    this.$("sh-tabs").querySelectorAll("[data-sh]").forEach((b) => b.classList.toggle("sel", b.dataset.sh === mode));
    const w = this._shareWerte(mode);
    const S = 1080, Hh = 1350;
    const cv = document.createElement("canvas");
    cv.width = S;
    cv.height = Hh;
    const c = cv.getContext("2d");
    const F = (wt, px) => `${wt} ${px}px Inter, "Segoe UI", Roboto, Helvetica, Arial, sans-serif`;
    const OR = "#F08A24";
    c.fillStyle = "#111318";
    c.fillRect(0, 0, S, Hh);
    let g = c.createRadialGradient(S - 120, 120, 20, S - 120, 120, 700);
    g.addColorStop(0, "rgba(240,138,36,.35)");
    g.addColorStop(1, "rgba(240,138,36,0)");
    c.fillStyle = g;
    c.fillRect(0, 0, S, Hh);
    g = c.createRadialGradient(80, Hh - 80, 10, 80, Hh - 80, 600);
    g.addColorStop(0, "rgba(64,140,255,.16)");
    g.addColorStop(1, "rgba(64,140,255,0)");
    c.fillStyle = g;
    c.fillRect(0, 0, S, Hh);
    const P = 84;
    c.textBaseline = "alphabetic";
    c.fillStyle = OR;
    c.font = F(800, 30);
    c.fillText("A N T M I N E R   H E I Z U N G", P, 120);
    c.fillStyle = "#fff";
    c.font = F(900, 92);
    const uebB = this._ueb();
    c.fillText(uebB ? "Mein Miner mint." : "Mein Miner heizt.", P, 230);
    c.fillStyle = "#9aa3b2";
    c.font = F(600, 40);
    c.fillText(w.titel, P, 292);
    /* Held: Wärme */
    const rr = (x, y, ww, hh, r, fill, stroke) => {
      c.beginPath();
      c.moveTo(x + r, y);
      c.arcTo(x + ww, y, x + ww, y + hh, r);
      c.arcTo(x + ww, y + hh, x, y + hh, r);
      c.arcTo(x, y + hh, x, y, r);
      c.arcTo(x, y, x + ww, y, r);
      c.closePath();
      c.fillStyle = fill;
      c.fill();
      if (stroke) {
        c.strokeStyle = stroke;
        c.lineWidth = 3;
        c.stroke();
      }
    };
    rr(P, 350, S - 2 * P, 300, 36, "rgba(240,138,36,.10)", "rgba(240,138,36,.55)");
    c.fillStyle = "#c9cfda";
    c.font = F(700, 36);
    c.fillText(uebB ? "☀️  Sonnenstrom selbst genutzt" : "🔥  Wärme in den Puffer", P + 44, 420);
    c.fillStyle = OR;
    c.font = F(900, 150);
    const wk = fmt(uebB ? w.pv : w.waerme, 0);
    c.fillText(wk, P + 40, 590);
    const wkW = c.measureText(wk).width;
    c.fillStyle = "#fff";
    c.font = F(800, 64);
    c.fillText("kWh", P + 60 + wkW, 590);
    /* Kacheln */
    const tiles = [
      ["₿", uebB ? "ermint" : "erheizt", `${fmt(w.sats)} sats`],
      uebB ? ["⚡", "mehr als Einspeisen", `${w.mehr >= 0 ? "+" : ""}${fmt(w.mehr, 0)} €`] : [this._k().icon, `${this._k().name} gespart`, `${fmt(w.oel_eur, 0)} €`],
      ["💶", "Bitcoin-Ertrag", `${fmt(w.ertrag, 2)} €`],
      ["⏱", "Laufzeit", `${fmt(w.stunden, 0)} h`],
      ["⚡", uebB ? "Strom gesamt" : "Strom → Wärme", `${fmt(w.strom, 0)} kWh`],
      !uebB && w.oelfrei != null && this._settings.oel_aktiv ? ["🌿", `Tage ohne ${this._k().name}`, `${fmt(w.oelfrei)}`] : ["📈", "nach Netzstrom", `${fmt(w.gewinn, 2)} €`],
    ];
    const tw = (S - 2 * P - 30) / 2, th = 150;
    tiles.forEach(([ic, lbl, val], k) => {
      const x = P + (k % 2) * (tw + 30);
      const yy = 690 + Math.floor(k / 2) * (th + 26);
      rr(x, yy, tw, th, 28, "#1b1f27");
      c.fillStyle = "#9aa3b2";
      c.font = F(700, 30);
      c.fillText(`${ic}  ${lbl}`, x + 32, yy + 56);
      c.fillStyle = "#fff";
      let px = 54;
      c.font = F(900, px);
      while (c.measureText(val).width > tw - 60 && px > 24) c.font = F(900, (px -= 4));
      c.fillText(val, x + 32, yy + 122);
    });
    /* Fuß */
    c.fillStyle = "#6f7889";
    c.font = F(600, 28);
    c.fillText("Heizen mit Bitcoin-Mining · Home Assistant", P, Hh - 86);
    c.fillStyle = OR;
    c.font = F(800, 30);
    c.fillText("Hauszentrale – kostenlos auf GitHub", P, Hh - 42);
    this._shareCanvas = cv;
    this.$("sh-img").src = cv.toDataURL("image/png");
    this._set("sh-note", w.leer ? (mode === "gesamt" ? "Noch keine Werte gezählt." : "Für diesen Monat gibt es noch keine Werte – Monatswerte zählt die Heizung ab Version 1.5.") : `Echte Zahlen deiner Anlage. ${this._k().name} gespart = Wärme × ${this._k().name}preis ÷ (Heizwert × Kesselwirkungsgrad).`);
  }

  _shareSave(teilen) {
    const cv = this._shareCanvas;
    if (!cv) return;
    const name = `Antminer-Heizung-${this._shareMode === "gesamt" ? "gesamt" : String(this._shareMode).startsWith("jahr") ? `jahr-${String(this._shareMode).split(":")[1]}` : new Date().toISOString().slice(0, 7)}.png`;
    cv.toBlob(async (blob) => {
      if (!blob) return;
      const file = new File([blob], name, { type: "image/png" });
      if (teilen && navigator.canShare && navigator.canShare({ files: [file] })) {
        try {
          await navigator.share({ files: [file], title: "Mein Miner heizt", text: "Meine Heizung mit Bitcoin-Miner 🔥₿" });
          return;
        } catch (e) {
          if (e && e.name === "AbortError") return;
        }
      }
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = name;
      document.body.appendChild(a);
      a.click();
      setTimeout(() => {
        URL.revokeObjectURL(a.href);
        a.remove();
      }, 2000);
      if (teilen) this._set("sh-note", "Teilen geht in diesem Browser nicht direkt – das Bild wurde heruntergeladen. Du kannst es jetzt in WhatsApp oder Instagram auswählen.");
    }, "image/png");
  }

  /* ----- Miner direkt verbinden ----- */
  _dkMsg(text, cls = "") {
    const el = this.$("dk-msg");
    el.textContent = text;
    el.className = `ed-msg ${cls}`;
  }

  _renderDirekt() {
    const box = this.$("dk-list");
    if (!box) return;
    const d = this._direkt || {};
    const nrs = Object.keys(d).sort();
    const badge = this.$("dk-badge");
    const ok = nrs.filter((n) => d[n].verbunden).length;
    badge.textContent = nrs.length ? `${ok} von ${nrs.length} verbunden` : "nicht verbunden";
    badge.className = `badge ${nrs.length && ok === nrs.length ? "ok" : nrs.length ? "warn" : ""}`;
    box.innerHTML = nrs.length
      ? `<table class="btable dk-tab"><tr><th>Miner</th><th>Gerät</th><th>Status</th><th></th></tr>${nrs
          .map((n) => {
            const m = d[n];
            const geraet = [m.modell, m.hostname].filter(Boolean).map(escapeHtml).join(" · ") || "–";
            const hf = [m.hersteller && m.hersteller !== "unbekannt" ? m.hersteller : "", m.firmware && m.firmware !== "Stock" ? m.firmware : ""].filter(Boolean).join(" · ");
            const st = m.verbunden ? `🟢 ${escapeHtml(m.status || "verbunden")}` : `🔴 ${escapeHtml(m.fehler || "nicht erreichbar")}`;
            return `<tr><td><b>Miner ${n}</b><br><small class="dim">${escapeHtml(m.ip || "")} · ${m.art === "braiins" ? "Braiins-API" : "pyasic"}</small></td><td>${geraet}${m.version || hf ? `<br><small class="dim">${escapeHtml([hf, m.version].filter(Boolean).join(" · "))}</small>` : ""}${m.hinweis ? `<br><small class="dk-hinweis">ℹ️ ${escapeHtml(m.hinweis)}</small>` : ""}</td><td>${st}</td><td class="dk-act"><button class="ghost small" data-dk-edit="${n}">Ändern</button><button class="ghost small" data-dk-act="restart" data-nr="${n}">Neustart</button><button class="ghost small danger" data-dk-del="${n}">Trennen</button></td></tr>`;
          })
          .join("")}</table>`
      : "";
    box.querySelectorAll("[data-dk-edit]").forEach((b) =>
      b.addEventListener("click", () => {
        const m = d[b.dataset.dkEdit];
        this.$("dk-nr").value = b.dataset.dkEdit;
        this.$("dk-ip").value = m.ip || "";
        this.$("dk-art").value = m.art || "pyasic";
        this.$("dk-user").value = m.user || "";
        this.$("dk-pw").value = "";
        this.$("dk-pw").placeholder = "unverändert";
        this.$("dk-ip").focus();
      })
    );
    box.querySelectorAll("[data-dk-act]").forEach((b) =>
      b.addEventListener("click", async () => {
        if (!confirm(`Mining-Software von Miner ${b.dataset.nr} neu starten?`)) return;
        try {
          await this._hass.callWS({ type: "s21_heizung/braiins_action", nr: Number(b.dataset.nr), action: "restart" });
          this._dkMsg(`✓ Miner ${b.dataset.nr} startet neu`, "ok");
        } catch (e) {
          this._dkMsg(`Neustart fehlgeschlagen: ${e.message || e.code}`, "bad");
        }
      })
    );
    box.querySelectorAll("[data-dk-del]").forEach((b) =>
      b.addEventListener("click", async () => {
        if (!confirm(`Verbindung zu Miner ${b.dataset.dkDel} trennen? Die automatisch zugeordneten Sensoren werden dabei geleert.`)) return;
        try {
          await this._hass.callWS({ type: "s21_heizung/braiins_disconnect", nr: Number(b.dataset.dkDel) });
          this._dkMsg("✓ Getrennt – die Seite lädt gleich neu", "ok");
          setTimeout(() => this._loadConfig(), 4000);
        } catch (e) {
          this._dkMsg(`Trennen fehlgeschlagen: ${e.message || e.code}`, "bad");
        }
      })
    );
  }

  async _direktConnect() {
    const ip = this.$("dk-ip").value.trim();
    if (!ip) {
      this._dkMsg("Bitte die IP-Adresse des Miners eingeben.", "bad");
      return;
    }
    const nr = Number(this.$("dk-nr").value);
    const btn = this.$("dk-connect");
    btn.disabled = true;
    this._dkMsg("Verbinde … (beim ersten Mal wird pyasic installiert)");
    try {
      const r = await this._hass.callWS({ type: "s21_heizung/braiins_connect", nr, ip, user: this.$("dk-user").value.trim(), password: this.$("dk-pw").value, rpc_pw: this.$("dk-rpc").value, art: this.$("dk-art").value });
      this._dkMsg(`✓ ${[r.modell, r.hostname].filter(Boolean).join(" · ") || "Miner"} verbunden – ${r.zugeordnet} Sensoren zugeordnet. Die Seite lädt gleich neu.`, "ok");
      this.$("dk-pw").value = "";
      setTimeout(() => this._loadConfig(), 5000);
    } catch (e) {
      const why = e.code === "auth" ? "Benutzer oder Passwort falsch" : e.message || e.code || e;
      this._dkMsg(`Verbinden fehlgeschlagen: ${why}`, "bad");
    }
    btn.disabled = false;
  }

  async _direktScan() {
    const btn = this.$("dk-scan");
    btn.disabled = true;
    this._dkMsg("Suche Miner im Netzwerk … (bis zu 2 Minuten)");
    this.$("dk-found").innerHTML = "";
    try {
      const r = await this._hass.callWS({ type: "s21_heizung/miner_suchen" });
      const list = r.miner || [];
      this._dkMsg(list.length ? `✓ ${list.length} Miner in ${r.subnetz} gefunden` : `Kein Miner in ${r.subnetz} gefunden`, list.length ? "ok" : "bad");
      this.$("dk-found").innerHTML = list
        .map((m) => `<div class="dk-hit"><span><b>${escapeHtml(m.ip)}</b> ${escapeHtml(m.modell || "")}</span><button class="ghost small" data-ip="${escapeHtml(m.ip)}">Übernehmen</button></div>`)
        .join("");
      this.$("dk-found").querySelectorAll("[data-ip]").forEach((b) => b.addEventListener("click", () => (this.$("dk-ip").value = b.dataset.ip)));
    } catch (e) {
      this._dkMsg(`Suche fehlgeschlagen: ${e.message || e.code}`, "bad");
    }
    btn.disabled = false;
  }

  /* ----- Sicherung ----- */
  _bkMsg(text, cls = "") {
    const el = this.$("bk-msg");
    el.textContent = text;
    el.className = `ed-msg ${cls}`;
  }

  async _backupExport() {
    try {
      const data = await this._hass.callWS({ type: "s21_heizung/export", gelernt: !!(this.$("bk-gelernt") || {}).checked, ohne_passwoerter: !!(this.$("bk-ohne") || {}).checked });
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `hauszentrale-sicherung-${new Date().toISOString().slice(0, 10)}.json`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(a.href), 5000);
      this._bkMsg("✓ Sicherung heruntergeladen", "ok");
    } catch (e) {
      this._bkMsg(`Sicherung fehlgeschlagen: ${e.message || e.code || e}`, "bad");
    }
  }

  async _backupImport(file) {
    let data;
    try {
      data = JSON.parse(await file.text());
    } catch (e) {
      this._bkMsg("Die Datei ist keine gültige Sicherung (kein JSON).", "bad");
      return;
    }
    return this._backupImportData(data);
  }

  async _backupImportData(data) {
    if (!data || data.typ !== "antminer_heizung_sicherung") {
      this._bkMsg("Das ist keine Sicherung der Hauszentrale.", "bad");
      return;
    }
    const wann = data.erstellt ? new Date(data.erstellt).toLocaleString(LOCALE) : "unbekannt";
    if (!confirm(`Sicherung vom ${wann} (Version ${data.version || "?"}) einspielen?\n\nDie aktuellen Einstellungen und Zuordnungen werden überschrieben.${data.gelernt ? "\nAuch alles Gelernte wird zurückgesetzt auf den Stand der Sicherung." : ""}${JSON.stringify(data).includes('"passwort":""') ? "\n\nHinweis: Passwörter sind leer – danach bei den Geräten neu eintragen." : ""}`)) return;
    try {
      const r = await this._hass.callWS({ type: "s21_heizung/import", data });
      this._bkMsg(`✓ Eingespielt: ${r.zuordnungen} Zuordnungen, ${r.einstellungen} Einstellungen, ${r.grenzwerte} Grenzwerte${r.gelernt ? " und alles Gelernte – die Hauszentrale startet kurz neu" : ""}`, "ok");
      this._cfgRequested = false;
      await this._loadConfig();
    } catch (e) {
      this._bkMsg(`Einspielen fehlgeschlagen: ${e.message || e.code || e}`, "bad");
    }
  }

  /* ----- Automatische Sicherungen (vor Updates) ----- */
  async _loadAutoBackups() {
    const box = this.$("bk-auto");
    if (!box || this._bkAutoAt > Date.now() - 60e3) return;
    this._bkAutoAt = Date.now();
    let liste = [];
    try {
      liste = (await this._hass.callWS({ type: "s21_heizung/sicherungen" })).liste || [];
    } catch (e) {
      return;
    }
    const html = liste.length
      ? `<p class="dim small">Automatische Sicherungen – jede Nacht um 3:17 Uhr mit allem Gelernten (die letzten 14) und vor jedem Update (die letzten 10). Ordner <code>s21_heizung_sicherungen</code> im Home-Assistant-Konfigurationsordner. <button class="ghost small" data-bkjetzt>💾 Jetzt sichern</button></p><div class="bk-list">${liste
          .map((b) => {
            const m = b.name.match(/^sicherung_(.+?)_vor_(.+?)_(\d{4}-\d{2}-\d{2})_(\d{2})-(\d{2})\.json$/);
            const n = b.name.match(/^sicherung_nacht_(\d{4}-\d{2}-\d{2})_(\d{2})-(\d{2})\.json$/);
            const txt = n ? `🌙 ${n[1].split("-").reverse().join(".")} ${n[2]}:${n[3]} · mit Gelerntem` : m ? `⬆ Stand ${m[1]} · vor Update auf ${m[2]} · ${m[3].split("-").reverse().join(".")} ${m[4]}:${m[5]}` : b.name;
            return `<div class="bk-row"><span>${escapeHtml(txt)}</span><button class="ghost small" data-bkdl="${escapeHtml(b.name)}">⬇</button><button class="ghost small" data-bkin="${escapeHtml(b.name)}">Einspielen</button></div>`;
          })
          .join("")}</div>`
      : `<p class="dim small">Automatische Sicherungen vor Updates: noch keine. Beim ersten Start nach einem Update wird der vorherige Stand hier abgelegt.</p>`;
    box.innerHTML = html;
    const laden = async (name) => (await this._hass.callWS({ type: "s21_heizung/sicherungen", laden: name })).daten;
    box.querySelectorAll("[data-bkin]").forEach((b) => b.addEventListener("click", async () => this._backupImportData(await laden(b.dataset.bkin))));
    const jb = box.querySelector("[data-bkjetzt]");
    if (jb) jb.addEventListener("click", async () => {
      try {
        await this._hass.callWS({ type: "s21_heizung/sicherungen", jetzt: true });
        this._bkAutoAt = 0;
        await this._loadAutoBackups();
      } catch (e) {
        jb.textContent = "✗ " + (e.message || e);
      }
    });
    box.querySelectorAll("[data-bkdl]").forEach((b) =>
      b.addEventListener("click", async () => {
        const blob = new Blob([JSON.stringify(await laden(b.dataset.bkdl), null, 2)], { type: "application/json" });
        const a = document.createElement("a");
        a.href = URL.createObjectURL(blob);
        a.download = b.dataset.bkdl;
        document.body.appendChild(a);
        a.click();
        a.remove();
      })
    );
  }

  /* ----- Was ist neu ----- */
  _whatsNew() {
    if (this._demo || this._neuDone) return;
    this._neuDone = true;
    let gesehen = null;
    try {
      gesehen = localStorage.getItem("s21_neu_gesehen");
      localStorage.setItem("s21_neu_gesehen", PANEL_VERSION);
    } catch (e) {
      return;
    }
    if (gesehen === PANEL_VERSION) return;
    const eingerichtet = this._cfg && (this._cfg.puffer_oben || this._cfg.netz || this._cfg.miner_switch);
    if (!eingerichtet) return; /* Neuinstallation: dafür gibt es den Assistenten */
    const vers = (v) => String(v || "0").split(".").map(Number);
    const neuer = (a, b) => { const x = vers(a), y = vers(b); for (let i = 0; i < 3; i++) if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) > (y[i] || 0); return false; };
    const eintraege = CHANGELOG.filter(([v]) => !gesehen || neuer(v, gesehen)).slice(0, 3);
    if (!eintraege.length) return;
    this._set("neu-titel", `Was ist neu in ${PANEL_VERSION}`);
    this.$("neu-body").innerHTML = eintraege
      .map(([v, punkte]) => `<h4>Version ${v}</h4><ul class="neu-list">${punkte.map((p) => `<li data-notr>${p[this._lang !== "de" ? 1 : 0]}</li>`).join("")}</ul>`)
      .join("") + `<p class="dim small">Deine Einstellungen wurden vor dem Update automatisch gesichert (⚙ Einstellungen › Sicherung).</p>`;
    this.$("neu-modal").hidden = false;
  }

  /* ----- Anlagen-Check ----- */
  _check() {
    const out = [];
    const add = (st, t, h = "", d = "") => out.push({ st, t, h, d });
    const s = this._settings || {};
    const c = this._ctx();
    const states = (this._hass && this._hass.states) || {};
    const lbl = (k) => ((this._roles || []).find((r) => r.key === k) || {}).label || k;
    const cfg = this._cfg || {};
    // 1. Pflichtsensoren
    const pflicht = ["netz"];
    if (c.puffer) pflicht.push("puffer_oben", "puffer_unten");
    if (c.ohnePuffer) pflicht.push(cfg.hk_ruecklauf ? "hk_ruecklauf" : "oel_ruecklauf");
    if (c.hydro) pflicht.push("wasser1", this._mainPump() || "kuehlpumpe");
    const fehlt = pflicht.filter((k) => !cfg[k]);
    const minerDa = cfg.miner_switch || Object.keys(this._direkt || {}).length;
    if (!minerDa) fehlt.push("miner_switch");
    if (fehlt.length) add("bad", "Pflicht-Sensoren fehlen:", "Unter „Sensoren zuordnen“ eintragen oder den Einrichtungs-Assistenten nutzen.", fehlt.map(lbl).join(", "));
    else add("ok", "Alle Pflicht-Sensoren sind zugeordnet");
    // 2. zugeordnete Sensoren erreichbar
    const sichtbar = (this._roles || []).filter((r) => (r.miner || 1) <= this._minerN() && this._roleVisible(r.key) && cfg[r.key]);
    const weg = sichtbar.filter((r) => !states[cfg[r.key]]);
    const off = sichtbar.filter((r) => states[cfg[r.key]] && ["unavailable", "unknown"].includes(states[cfg[r.key]].state));
    if (weg.length) add("bad", `${weg.length} zugeordnete Entitäten gibt es nicht:`, "Wurde ein Gerät umbenannt? Entity-ID unter „Sensoren zuordnen“ korrigieren.", weg.map((r) => lbl(r.key)).slice(0, 6).join(", "));
    if (off.length) add("warn", `${off.length} Sensoren sind gerade nicht erreichbar:`, "Gerät, WLAN oder Integration prüfen.", off.map((r) => lbl(r.key)).slice(0, 6).join(", "));
    if (!weg.length && !off.length) add("ok", `${sichtbar.length} zugeordnete Sensoren sind erreichbar`);
    // 3. Einheiten
    const einheit = (k) => (states[cfg[k]] && states[cfg[k]].attributes.unit_of_measurement) || "";
    const tempRollen = ["puffer_oben", "puffer_unten", "puffer1_oben", "puffer1_unten", "wasser1", "wasser2", "miner_vl", "miner_rl", "wt_vl", "wt_rl", "kamin_temp", "kamin_heiss", "kamin_kalt", "oel_vorlauf", "oel_ruecklauf", "ww_temp", "hk_vorlauf", "hk_ruecklauf"];
    const falschT = tempRollen.filter((k) => this._roleVisible(k) && cfg[k] && states[cfg[k]] && einheit(k) && einheit(k) !== "°C");
    if (falschT.length) add("bad", "Temperatur nicht in °C:", "Die Regelung rechnet in °C. In Home Assistant die Einheit des Sensors auf °C stellen.", falschT.map((k) => `${lbl(k)} (${einheit(k)})`).join(", "));
    const wRollen = ["leistung", "oel_leistung", "pv_erzeugung", "speicher_leistung"];
    const kw = wRollen.filter((k) => this._roleVisible(k) && cfg[k] && ["kW", "kw"].includes(einheit(k)));
    if (kw.length) add("warn", "Leistung in kW statt W:", "Diese Sensoren werden in Watt erwartet. In den Sensor-Einstellungen von Home Assistant die Anzeige-Einheit auf W stellen.", kw.map(lbl).join(", "));
    const hu = einheit("hashrate");
    if (cfg.hashrate && hu && !/th/i.test(hu)) add("warn", `Hashrate in ${hu} statt TH/s`, "Effizienz und Ertrag werden mit TH/s gerechnet.");
    if (!falschT.length && !kw.length) add("ok", "Einheiten passen");
    // 4. vertauschte Fühler
    const o = this.num("puffer_oben"), u = this.num("puffer_unten");
    if (c.puffer && Number.isFinite(o) && Number.isFinite(u)) {
      if (o < u - 3) add("warn", `Puffer oben (${fmt(o, 1)} °C) ist deutlich kälter als unten (${fmt(u, 1)} °C)`, "Warmes Wasser steigt nach oben – die beiden Fühler sind vermutlich vertauscht.");
      else add("ok", `Puffer-Schichtung plausibel (oben ${fmt(o, 1)} °C, unten ${fmt(u, 1)} °C)`);
    }
    const leistung = this.num("leistung");
    const laeuft = Number.isFinite(leistung) && leistung > 500;
    const w1 = this.num("wasser1"), w2 = this.num("wasser2");
    if (c.hydro && Number.isFinite(w1) && Number.isFinite(w2)) {
      if (!laeuft) add("info", "Wasserfühler: Prüfung nur bei laufendem Miner möglich");
      else if (w1 < w2 - 2) add("warn", `„${lbl("wasser1")}“ (${fmt(w1, 1)} °C) ist kälter als „${lbl("wasser2")}“ (${fmt(w2, 1)} °C)`, "Wasser 1 sollte der warme Ausgang des Miners sein – Fühler vermutlich vertauscht.");
      else if (Math.abs(w1 - w2) > (Number(s.spreizung_max) || 10)) add("warn", `Spreizung ${fmt(Math.abs(w1 - w2), 1)} K ist sehr groß`, "Zu wenig Durchfluss? Pumpe, Filter und Luft im Kreis prüfen.");
      else add("ok", `Wasserkreis plausibel (Spreizung ${fmt(Math.abs(w1 - w2), 1)} K)`);
    }
    // 5. Vorzeichen Netz
    const netz = this._netzImport();
    const pvW = this.num("pv_erzeugung");
    if (Number.isFinite(netz)) {
      if (Number.isFinite(pvW) && pvW > 1500 && !laeuft && netz > pvW * 0.6) add("bad", `Netzsensor zeigt ${fmt(netz)} W Bezug, obwohl die PV ${fmt(pvW)} W erzeugt`, "Vermutlich ist das Vorzeichen falsch: unter Einstellungen › Anlage „Netzsensor: Überschuss/Einspeisung ist negativ“ umschalten.");
      else if (Number.isFinite(pvW) && pvW < 30 && netz < -300) add("bad", `Netzsensor zeigt ${fmt(-netz)} W Einspeisung, obwohl keine PV läuft`, "Vorzeichen vermutlich falsch – Schalter „Netzsensor: Überschuss/Einspeisung ist negativ“ umstellen.");
      else if (Number.isFinite(pvW)) add("ok", "Vorzeichen des Netzsensors plausibel");
      else add("info", "Vorzeichen des Netzsensors: mit PV-Erzeugungs-Sensor prüfbar", "Optional „PV-Erzeugung“ zuordnen, dann prüft der Check das automatisch.");
      const nu = einheit("netz");
      if (nu && !["W", "kW", "w", "kw"].includes(nu)) add("warn", `Netzsensor in ${nu}`, "Erwartet wird Leistung in W oder kW, nicht Energie (kWh).");
    }
    // 6. Pumpe
    if (c.hydro) {
      const mp = this._mainPump();
      const ps = this.st(mp);
      if (cfg[mp] && ps) {
        if (laeuft && ps.state !== "on") add("bad", "Miner läuft, aber die Pumpe ist aus", "Sofort prüfen! Ohne Durchfluss überhitzt der Miner – die Notaus-Grenze greift erst bei der Wassertemperatur.");
        else add("ok", `Pumpe erreichbar (${ps.state === "on" ? "an" : "aus"})`);
      }
    }
    // 7. Miner-Leistung vs. Ziel
    const lim = this.num("power_limit");
    if (laeuft && Number.isFinite(lim) && lim > 0 && Math.abs(leistung - lim) / lim > 0.4) add("warn", `Miner zieht ${fmt(leistung)} W bei Leistungsziel ${fmt(lim)} W`, "Messwert und Leistungsziel weichen stark ab – Leistungssensor (W/kW) oder Firmware-Tuning prüfen.");
    // 8. Grenzwerte
    const aus = this.num("puffer_aus"), ein = this.num("puffer_ein"), wmax = this.num("wasser_max");
    if (Number.isFinite(aus) && Number.isFinite(ein) && ein >= aus) add("bad", `„Wieder ein“ (${fmt(ein)} °C) liegt nicht unter „Aus“ (${fmt(aus)} °C)`, "Sonst taktet der Miner ständig. „Wieder ein“ mindestens 3–5 K tiefer einstellen.");
    if (c.hydro && Number.isFinite(aus) && Number.isFinite(wmax) && wmax < aus + 5) add("warn", `Notaus-Wassertemperatur (${fmt(wmax)} °C) liegt nur knapp über „Aus“ (${fmt(aus)} °C)`, "Das Wasser am Miner ist wärmer als der Puffer – mindestens 6–8 K Abstand lassen, sonst kommt es zu Notaus-Abschaltungen.");
    if (Number(s.drossel_aktiv) && Number.isFinite(wmax) && s.drossel_quelle !== "puffer" && Number(s.drossel_bis) > wmax) add("warn", "Drosselung endet erst über der Notaus-Grenze", `„Nur noch Mindestleistung bei“ (${fmt(s.drossel_bis)} °C) unter ${fmt(wmax)} °C setzen.`);
    if (c.puffer && Number(s.puffer_min_nutz) >= (Number.isFinite(aus) ? aus : 99)) add("warn", "Puffer-Mindesttemperatur oben liegt über der Abschaltgrenze", "Füllgrad und Reichweite stimmen sonst nicht.");
    // 9. Ausstattung
    if (c.kamin && !cfg.kamin_temp && !cfg.kamin_pumpe) add("warn", "Kamin ist gewählt, aber kein Kamin-Sensor zugeordnet", "Kesseltemperatur oder Pumpe des Kamins zuordnen – sonst bleiben Kamin-Erkennung und -Tipp ohne Wirkung.");
    if (["oel", "gas", "wp", "pellets"].includes(c.kessel) && !cfg.oel_leistung && !cfg.oel_brenner) add("info", `${this._k().kessel}: kein Laufzeit-Sensor`, "Mit Stromaufnahme (Shelly) oder Brenner-Sensor zählt die Anlage Laufzeit, Verbrauch und Kosten.");
    if (c.ww && !cfg.ww_temp) add("warn", "Warmwasser gewählt, aber kein Warmwasser-Fühler zugeordnet");
    if (c.speicher && !cfg.speicher_soc) add("warn", "Hausspeicher gewählt, aber kein Ladestand-Sensor zugeordnet");
    if (c.ohnePuffer && !cfg.zirkpumpe) add("bad", "Ohne Puffer ist keine Heizkreispumpe zugeordnet", "Steht die Pumpe, hat der Miner keine Wärmeabnahme. Mit zugeordneter Pumpe stoppt die Regelung sofort.");
    if (Number(s.p14a_aktiv) && !cfg.p14a_signal) add("warn", "§14a ist eingeschaltet, aber kein Steuersignal zugeordnet");
    if (Number(s.p14a_aktiv) && cfg.p14a_signal) {
      const sa = (this.st("status") || {}).attributes || {};
      add(sa.p14a_gedimmt ? "warn" : "ok", sa.p14a_gedimmt ? `§14a: gerade gedimmt auf ${fmt(s.p14a_limit_w)} W` : "§14a: Signal frei");
    }
    // 10. Push und Integration
    if (!s.notify_dienst) add("info", "Keine Push-Nachrichten eingerichtet", "Unter Einstellungen › Push-Nachrichten dein Handy wählen – dann kommen Notaus, Pumpenausfall und Tipps aufs Handy.");
    if (!states["select.s21_heizung_steuerung"]) add("bad", "Steuerung der Integration nicht gefunden", "Integration neu laden (Einstellungen › Geräte & Dienste › Hauszentrale).");
    return out;
  }

  async _renderCheck() {
    const box = this.$("ck-body");
    if (!box) return;
    const res = this._check();
    try {
      const st = await this._hass.callWS({ type: "s21_heizung/selbsttest" });
      const MAP = { fehler: "bad", warnung: "warn", hinweis: "info" };
      const schon = new Set(res.map((r) => r.t));
      (st.punkte || []).forEach((p) => {
        if (!schon.has(p.text)) res.push({ st: MAP[p.stufe] || "info", t: p.text, d: p.bereich, h: p.hilfe, fix: p.fix });
      });
      this._ckNote = st;
    } catch (e) {}
    const icon = { ok: "✅", warn: "⚠️", bad: "❌", info: "ℹ️" };
    const n = (k) => res.filter((r) => r.st === k).length;
    const note = Math.max(0, 100 - 15 * n("bad") - 5 * n("warn"));
    const ampel = note >= 90 ? ["#2e9d57", "Alles bereit"] : note >= 60 ? ["#f0a020", "Fast fertig – ein paar Punkte prüfen"] : ["#d0453c", "Bitte zuerst die Fehler beheben"];
    const fixHtml = (f) => (f ? `<button class="ghost small ck-fix" data-ckfix='${escapeHtml(JSON.stringify(f))}'>🔧 Jetzt beheben</button>` : "");
    box.innerHTML = `<div class="ck-ampel" style="display:flex;align-items:center;gap:14px;margin-bottom:10px"><div style="width:58px;height:58px;border-radius:50%;background:conic-gradient(${ampel[0]} ${note * 3.6}deg, rgba(127,127,127,.18) 0);display:flex;align-items:center;justify-content:center"><div style="width:44px;height:44px;border-radius:50%;background:var(--ha-card-background,var(--card-background-color,#fff));display:flex;align-items:center;justify-content:center;font-weight:800">${note}</div></div><div><b style="color:${ampel[0]}">${ampel[1]}</b><br><span class="dim small">Einrichtung zu ${note} % in Ordnung (−15 je Fehler, −5 je Hinweis)</span></div><button class="ghost small" data-cktest style="margin-left:auto">📲 Test-Push senden</button></div>
      <p class="ck-sum"><b>${n("bad") ? `${n("bad")} Fehler` : "Keine Fehler"}</b>${n("warn") ? ` · ${n("warn")} Hinweise` : ""} · ${n("ok")} in Ordnung · geprüft ${new Date().toLocaleTimeString(LOCALE, { hour: "2-digit", minute: "2-digit" })}</p>
      <ul class="ck-list">${res
        .sort((a, b) => ["bad", "warn", "info", "ok"].indexOf(a.st) - ["bad", "warn", "info", "ok"].indexOf(b.st))
        .map((r) => `<li class="ck-${r.st}"><span>${icon[r.st]}</span><div><b>${escapeHtml(r.t)}</b>${r.d ? ` <span class="ck-d">${escapeHtml(r.d)}</span>` : ""}${r.h ? `<small>${escapeHtml(r.h)}</small>` : ""}${r.st !== "ok" ? fixHtml(r.fix) : ""}</div></li>`)
        .join("")}</ul>`;
    box.querySelectorAll("[data-ckfix]").forEach((b) => b.addEventListener("click", () => this._ckBeheben(JSON.parse(b.dataset.ckfix))));
    const tb = box.querySelector("[data-cktest]");
    if (tb) tb.addEventListener("click", async () => {
      try {
        await this._hass.callWS({ type: "s21_heizung/push_test" });
        tb.textContent = "✓ gesendet – angekommen?";
      } catch (e) {
        tb.textContent = "✗ " + (e.message || e);
      }
    });
  }

  /* „Jetzt beheben“: an die richtige Stelle springen und das Feld hervorheben */
  _ckBeheben(f) {
    if (!f) return;
    if (f.aktion === "assistent") {
      return this._wzOpen();
    }
    this._setView(f.view || "settings");
    if ((f.view || "settings") === "settings" && f.tab) this._stab(f.tab);
    setTimeout(() => {
      const el = f.rolle ? this.shadowRoot.querySelector(`[data-role="${f.rolle}"]`) : f.einstellung ? this.shadowRoot.querySelector(`[data-set="${f.einstellung}"]`) : null;
      if (!el) return;
      const d = el.closest("details");
      if (d) d.open = true;
      const z = el.closest("label") || el;
      z.scrollIntoView({ behavior: "smooth", block: "center" });
      z.style.transition = "box-shadow .3s";
      z.style.boxShadow = "0 0 0 3px #f0a020";
      setTimeout(() => (z.style.boxShadow = ""), 3500);
      const inp = el.matches("input,select") ? el : el.querySelector("input,select");
      if (inp) inp.focus({ preventScroll: true });
    }, 250);
  }

  /* ----- Zeitleiste ----- */
  async _maybeLoadEvents() {
    if (this._eventsLoading || !this._roles || Date.now() - this._eventsAt < EVENTS_REFRESH_MS) return;
    const roles = ["status", "miner_switch", "kuehlpumpe", "pumpe_kuehler", "pumpe2", "steuerung", "modus", "heizbedarf", "ww_ventil", "betriebsart"];
    const byId = {};
    roles.forEach((r) => {
      const id = this.id(r);
      if (id && this._hass.states[id]) byId[id] = r;
    });
    if (!Object.keys(byId).length) return;
    this._eventsLoading = true;
    try {
      const res = await this._hass.callWS({
        type: "history/history_during_period",
        start_time: new Date(Date.now() - 24 * 3600e3).toISOString(),
        entity_ids: Object.keys(byId),
        minimal_response: true,
        no_attributes: true,
        significant_changes_only: false,
      });
      const ev = [];
      for (const [id, arr] of Object.entries(res || {})) {
        const role = byId[id];
        let prev = null;
        let prevKey = null;
        arr.forEach((p, i) => {
          const t = ((p.lu ?? p.lc) || 0) * 1000;
          const st = p.s;
          if (role === "status") {
            const key = String(st).replace(/\s*\(\d{1,2}:\d{2}\)\s*$/, "");
            if (i > 0 && key !== prevKey && st !== "unknown" && st !== "unavailable") ev.push(this._statusEvent(t, key));
            prevKey = key;
          } else if (i > 0 && st !== prev) {
            const e = this._stateEvent(role, t, st);
            if (e) ev.push(e);
          }
          prev = st;
        });
      }
      ev.sort((a, b) => b.t - a.t);
      this._events = ev.slice(0, 40);
      this._eventsAt = Date.now();
    } catch (e) {
      console.warn("Hauszentrale: Zeitleiste konnte nicht geladen werden", e);
      this._eventsAt = Date.now() - EVENTS_REFRESH_MS + 60000;
    } finally {
      this._eventsLoading = false;
      this._renderEvents();
    }
  }

  _statusEvent(t, key) {
    if (key.includes("NOTAUS")) return { t, icon: "⛔", cls: "alarm", text: key };
    if (key.startsWith("Hand:")) return { t, icon: "✋", cls: "", text: key };
    const m = key.match(/^(\d+)\s*W\s*[–-]\s*(.+)$/);
    if (!m) return { t, icon: "ℹ️", cls: "", text: key };
    const w = parseInt(m[1], 10);
    return w > 0
      ? { t, icon: "⚡", cls: "ok", text: `Regelung: ${fmt(w)} W`, sub: m[2] }
      : { t, icon: "⏸️", cls: "idle", text: "Regelung: aus", sub: m[2] };
  }

  _stateEvent(role, t, st) {
    const off = st === "unavailable" || st === "unknown";
    switch (role) {
      case "miner_switch":
        return off ? { t, icon: "⚠️", cls: "warn", text: "Miner nicht erreichbar" } : st === "on" ? { t, icon: "⛏️", cls: "ok", text: "Miner gestartet" } : { t, icon: "⏹️", cls: "idle", text: "Miner gestoppt" };
      case "kuehlpumpe":
      case "pumpe_kuehler":
      case "pumpe2": {
        const n = { kuehlpumpe: "Miner-Pumpe", pumpe_kuehler: "Notkühler-Pumpe", pumpe2: "Wärmetauscher-Pumpe" }[role];
        return off ? { t, icon: "🚨", cls: role === this._mainPump() ? "alarm" : "warn", text: `${n} nicht erreichbar` } : { t, icon: "💧", cls: st === "on" ? "ok" : "idle", text: `${n} ${st === "on" ? "an" : "aus"}` };
      }
      case "steuerung":
        return off ? null : { t, icon: st === "Automatik" ? "🤖" : "✋", cls: "", text: st === "Automatik" ? "Automatik übernimmt" : "Handbetrieb" };
      case "ww_ventil":
        return off ? null : { t, icon: "🚿", cls: st === "on" ? "ok" : "", text: `Warmwasser-Ladung ${st === "on" ? "an" : "aus"}` };
      case "betriebsart":
        return off ? null : { t, icon: st === "Kühler" ? "❄️" : "🛢️", cls: "", text: `Betriebsart: ${st}` };
      case "modus":
        return off ? null : { t, icon: MODE_ICONS[st] || "🔀", cls: "", text: `Modus: ${st}` };
      case "heizbedarf":
        return off ? null : st === "on" ? { t, icon: "🔥", cls: "", text: "Heizbedarf – Puffer kühlt ab" } : { t, icon: "✅", cls: "", text: "Puffer voll" };
      default:
        return null;
    }
  }

  _renderEvents() {
    const box = this.$ && this.$("events");
    if (!box) return;
    let html;
    if (!this._events) html = `<p class="dim">Wird geladen …</p>`;
    else if (!this._events.length) html = `<p class="dim">Keine Ereignisse in den letzten 24 Stunden.</p>`;
    else {
      const today = new Date().toDateString();
      html = this._events
        .map((e) => {
          const d = new Date(e.t);
          const time = d.toLocaleTimeString(LOCALE, { hour: "2-digit", minute: "2-digit" });
          const day = d.toDateString() === today ? "" : "gestern ";
          return `<div class="ev ${e.cls ? "lv-" + e.cls : ""}"><span class="ev-time">${day}${time}</span><span class="ev-dot">${e.icon}</span><span class="ev-text">${escapeHtml(e.text)}${e.sub ? `<small>${escapeHtml(e.sub)}</small>` : ""}</span></div>`;
        })
        .join("");
    }
    if (box.innerHTML !== html) box.innerHTML = html;
  }

  /* ----- Verlauf ----- */
  async _maybeLoadHistory() {
    if (this._histLoading || Date.now() - this._histAt < HIST_REFRESH_MS) return;
    const roles = ["leistung", "pv", "power_limit", "puffer_oben", "puffer_unten", "wasser1", "wasser2"];
    const ids = roles.map((r) => this.id(r)).filter((id) => id && this._hass.states[id]);
    if (!ids.length) return;
    this._histLoading = true;
    try {
      const start = new Date(Date.now() - HIST_HOURS * 3600 * 1000);
      const res = await this._hass.callWS({
        type: "history/history_during_period",
        start_time: start.toISOString(),
        entity_ids: ids,
        minimal_response: true,
        no_attributes: true,
        significant_changes_only: false,
      });
      const hist = {};
      for (const [id, arr] of Object.entries(res || {})) {
        hist[id] = arr
          .map((p) => [((p.lu ?? p.lc) || 0) * 1000, parseFloat(p.s)])
          .filter(([t, v]) => t > 0 && Number.isFinite(v));
      }
      this._hist = hist;
      this._histStart = start.getTime();
      this._histAt = Date.now();
      this._update();
      if (this._stats && !this._stats.today) this._statsAt = 0;
      this._maybeLoadStats();
    } catch (e) {
      console.warn("Hauszentrale: Verlauf konnte nicht geladen werden", e);
      this._histAt = Date.now() - HIST_REFRESH_MS + 60000; // in 1 min erneut
    } finally {
      this._histLoading = false;
    }
  }

  _seriesFrom(src, defs, appendNow = true) {
    const now = Date.now();
    return defs
      .filter(([role]) => this.id(role) && src && src[this.id(role)] && src[this.id(role)].length)
      .map(([role, name, color, dash, fn]) => {
        let pts = src[this.id(role)].slice();
        const cur = this.num(role);
        if (appendNow && Number.isFinite(cur)) pts.push([now, cur]);
        if (fn) pts = pts.map(([t, v]) => [t, fn(v)]);
        return { name, color, dash, pts };
      });
  }

  _series(defs) {
    return this._seriesFrom(this._hist, defs);
  }

  async _statSeries(ids, start, period = "hour", type = "mean") {
    ids = ids.filter(Boolean);
    if (!ids.length) return {};
    const res = await this._hass.callWS({
      type: "recorder/statistics_during_period",
      start_time: start.toISOString(),
      statistic_ids: ids,
      period,
      types: [type],
    });
    const out = {};
    for (const [id, arr] of Object.entries(res || {}))
      out[id] = arr.map((p) => [this._ts(p.start), p[type]]).filter(([t, v]) => Number.isFinite(t) && Number.isFinite(v));
    return out;
  }

  async _histSeries(ids, hours) {
    ids = ids.filter((id) => id && this._hass.states[id]);
    if (!ids.length) return {};
    const res = await this._hass.callWS({
      type: "history/history_during_period",
      start_time: new Date(Date.now() - hours * 3600e3).toISOString(),
      entity_ids: ids,
      minimal_response: true,
      no_attributes: true,
      significant_changes_only: false,
    });
    const out = {};
    for (const [id, arr] of Object.entries(res || {}))
      out[id] = arr.map((p) => [((p.lu ?? p.lc) || 0) * 1000, parseFloat(p.s)]).filter(([t, v]) => t > 0 && Number.isFinite(v));
    return out;
  }

  async _loadRange() {
    const r = this._range;
    if (r === "24h") return;
    const cached = this._rangeData[r];
    if (cached && Date.now() - cached.at < YEAR_REFRESH_MS) return;
    const days = r === "7d" ? 7 : 30;
    const t0 = Date.now() - days * 864e5;
    try {
      const ids = ["leistung", "pv", "power_limit", "puffer_oben", "puffer_unten", "wasser1", "wasser2"].map((k) => this.id(k));
      const data = await this._statSeries(ids, new Date(t0), "hour");
      this._rangeData[r] = { at: Date.now(), t0, data };
    } catch (e) {
      console.warn("Hauszentrale: Statistik für Zeitraum nicht verfügbar", e);
      this._rangeData[r] = { at: Date.now(), t0, data: {} };
    }
    if (this._range === r) this._drawCharts();
  }

  _drawCharts() {
    const r = this._range;
    if (this.$) {
      this.$("range").querySelectorAll("[data-range]").forEach((b) => b.classList.toggle("sel", b.dataset.range === r));
      this._set("range-lbl", { "24h": "24 h", "7d": "7 Tage", "30d": "30 Tage" }[r]);
    }
    let src;
    let opt;
    if (r === "24h") {
      if (!this._hist) return;
      src = this._hist;
      opt = { t0: this._histStart };
    } else {
      const d = this._rangeData[r];
      if (!d) return;
      src = d.data;
      opt = { t0: d.t0, line: true };
    }
    this._chart(
      "chart-power",
      this._seriesFrom(src, [
        ["leistung", "Miner", "var(--s21-orange)"],
        ["power_limit", "Ziel", "var(--s21-orange)", "4 4"],
        ["pv", "PV-Überschuss", "var(--s21-yellow)"],
      ], r === "24h"),
      "W",
      0,
      opt
    );
    this._chart(
      "chart-temp",
      this._seriesFrom(src, [
        ["puffer_oben", "Puffer oben", "#e5534b"],
        ["puffer_unten", "Puffer unten", "#4a90e2"],
        ["wasser1", "Wasser 1", "#c678dd"],
        ["wasser2", "Wasser 2", "#2fb7a5"],
      ], r === "24h"),
      "°C",
      1,
      opt
    );
  }

  /* ----- Wandansicht ----- */
  _renderKiosk({ oben, unten, fill, leistung, pv, heat, full, status, minerOn }) {
    const k = this.$("kiosk");
    if (!k || !k.classList.contains("open")) return;
    const root = this.shadowRoot;
    root.querySelector("#kgt").setAttribute("stop-color", tempColor(oben));
    root.querySelector("#kgb").setAttribute("stop-color", tempColor(unten));
    this._set("ki-oben", `${fmt(oben, 1)} °C`);
    this._set("ki-unten", `${fmt(unten, 1)} °C`);
    this._set("ki-fill", Number.isFinite(fill) ? `${fmt(fill)} %` : "–");
    this._set("ki-w", minerOn ? `${fmt(leistung)} W` : "aus");
    this._set("ki-kw", heat && minerOn ? `${fmt(heat.kw, 1)} kW` : "–");
    this._set("ki-pv", Number.isFinite(pv) ? `${fmt(pv)} W` : "–");
    this._set("ki-full", full || "–");
    this._set("ki-status", status && status !== "unknown" ? status : "");
    this._set("ki-clock", new Date().toLocaleTimeString(LOCALE, { hour: "2-digit", minute: "2-digit" }));
    k.classList.toggle("alarm", (status || "").includes("NOTAUS"));
  }

  /* ----- Anlage ----- */
  _pufferImSystem() {
    const s = this.st("ventil");
    if (!s || s.state === "unavailable" || s.state === "unknown") return null;
    const dom = this.id("ventil").split(".")[0];
    let drin = dom === "cover" ? s.state === "closed" : s.state === "on";
    if (this._settings.ventil_invert) drin = !drin;
    return drin;
  }

  _onOff(role) {
    const s = this.st(role);
    if (!s || s.state === "unavailable" || s.state === "unknown") return null;
    const v = parseFloat(s.state);
    if (Number.isFinite(v)) return v > 0;
    return ["on", "open", "heat", "true"].includes(s.state);
  }

  _temp(role) {
    const s = this.st(role);
    if (!s) return NaN;
    if (this.id(role).startsWith("weather.")) return parseFloat(s.attributes.temperature);
    return this.num(role);
  }

  async _loadAnlage() {
    if (this._anlageLoading || (this._anlage && Date.now() - this._anlage.at < HIST_REFRESH_MS)) return;
    this._anlageLoading = true;
    try {
      const ids = ["kamin_heiss", "kamin_kalt", "kamin_temp", "oel_vorlauf", "oel_ruecklauf", "puffer1_oben", "puffer_oben", "aussentemp"]
        .map((k) => this.id(k))
        .filter((id) => id && !id.startsWith("weather."));
      const hist = await this._histSeries(ids, 24);
      let kaminHeute = NaN;
      let kaminMonat = NaN;
      if (this.id("kamin_waerme")) {
        const now = new Date();
        const m0 = new Date(now.getFullYear(), now.getMonth(), 1);
        const ch = await this._statSeries([this.id("kamin_waerme")], m0, "day", "change");
        const arr = ch[this.id("kamin_waerme")] || [];
        const d0 = this._dayStart(Date.now());
        kaminMonat = arr.reduce((a, [, v]) => a + v, 0);
        kaminHeute = arr.filter(([t]) => t >= d0).reduce((a, [, v]) => a + v, 0);
        const u = this.unit("kamin_waerme", "kWh").toLowerCase();
        const f = u === "wh" ? 1 / 1000 : u === "mwh" ? 1000 : 1;
        kaminHeute *= f;
        kaminMonat *= f;
      }
      // Ölbrenner: Stromaufnahme (Shelly) als Statistik, sonst An/Aus-Verlauf von heute
      let oelToday = null;
      let oelMonth = null;
      let oelOnOffToday = null;
      const oid = this.id("oel_leistung");
      if (oid) {
        const now = new Date();
        const d0 = new Date(now);
        d0.setHours(0, 0, 0, 0);
        const [t, m] = await Promise.all([
          this._statSeries([oid], d0, "5minute"),
          this._statSeries([oid], new Date(now.getFullYear(), now.getMonth(), 1), "hour"),
        ]);
        oelToday = t[oid] || [];
        oelMonth = m[oid] || [];
      } else if (this.id("oel_brenner")) {
        const d0 = this._dayStart(Date.now());
        const res = await this._hass.callWS({
          type: "history/history_during_period",
          start_time: new Date(d0).toISOString(),
          entity_ids: [this.id("oel_brenner")],
          minimal_response: true,
          no_attributes: true,
        });
        oelOnOffToday = ((res && res[this.id("oel_brenner")]) || []).map((p) => [((p.lu ?? p.lc) || 0) * 1000, p.s]);
      }
      this._anlage = { at: Date.now(), hist, kaminHeute, kaminMonat, oelToday, oelMonth, oelOnOffToday };
    } catch (e) {
      console.warn("Hauszentrale: Anlagendaten nicht verfügbar", e);
      this._anlage = { at: Date.now(), hist: {}, kaminHeute: NaN, kaminMonat: NaN };
    } finally {
      this._anlageLoading = false;
      this._aSig = null;
      this._renderAnlage();
    }
  }

  _oelAn() {
    const s = this._settings;
    if (this.id("oel_leistung")) {
      const w = this.num("oel_leistung");
      if (!Number.isFinite(w)) return null;
      return w > (s.oel_watt_an + s.oel_watt_aus) / 2;
    }
    return this._onOff("oel_brenner");
  }

  // Brennerlaufzeit in Stunden aus Mittelwerten der Stromaufnahme (Anteil zwischen Stillstand und Betrieb)
  _oelHours(arr, h) {
    if (!arr) return NaN;
    const s = this._settings;
    const span = Math.max(1, s.oel_watt_an - s.oel_watt_aus);
    return arr.reduce((a, [, w]) => a + Math.max(0, Math.min(1, (w - s.oel_watt_aus) / span)) * h, 0);
  }

  _oelOnOffHours(pts) {
    if (!pts || !pts.length) return NaN;
    let hrs = 0;
    for (let i = 0; i < pts.length; i++) {
      const [t, st] = pts[i];
      const t1 = i + 1 < pts.length ? pts[i + 1][0] : Date.now();
      if (["on", "true", "heat"].includes(st) || parseFloat(st) > 0) hrs += (t1 - Math.max(t, this._dayStart(Date.now()))) / 3600e3;
    }
    return Math.max(0, hrs);
  }

  /* Vergleichs-Wärme: Öl, Gas, Wärmepumpe, Pellets oder Fernwärme (ohne Zusatzheizung: Öl als Maßstab) */
  _k() {
    const s = this._settings || {};
    const n = (k, d) => (Number(s[k]) > 0 ? Number(s[k]) : d);
    const art = ["gas", "wp", "pellets", "fernwaerme"].includes(s.kessel) ? s.kessel : "oel";
    const K = {
      oel: { name: "Öl", voll: "Heizöl", icon: "🛢️", unit: "l", lauf: "Ölbrenner", kessel: "Ölkessel", hw: n("oel_kwh_liter", 10), wg: n("kesselwirkungsgrad", 85) / 100, preis: Number(s.oelpreis) || 0 },
      gas: { name: "Gas", voll: "Erdgas", icon: "🔥", unit: "m³", lauf: "Gasbrenner", kessel: "Gaskessel", hw: n("gas_kwh_m3", 10.5), wg: n("gas_wirkungsgrad", 95) / 100, preis: Number(s.gaspreis) || 0, jeKwh: true },
      wp: { name: "Wärmepumpe", voll: "Wärmepumpe", icon: "♨️", unit: "kWh Strom", lauf: "Wärmepumpe", kessel: "Wärmepumpe", hw: 1, wg: n("wp_jaz", 3.5), preis: Number(s.wp_strompreis) || 0, jeKwh: true },
      pellets: { name: "Pellets", voll: "Pellets", icon: "🪵", unit: "kg", lauf: "Pelletbrenner", kessel: "Pelletkessel", hw: n("pellet_kwh_kg", 4.8), wg: n("pellet_wirkungsgrad", 90) / 100, preis: Number(s.pelletpreis) || 0 },
      fernwaerme: { name: "Fernwärme", voll: "Fernwärme", icon: "🏭", unit: "kWh", lauf: "Fernwärme", kessel: "Fernwärme", hw: 1, wg: 1, preis: Number(s.fw_preis) || 0, jeKwh: true },
    }[art];
    return {
      art,
      gas: art === "gas",
      name: K.name,
      voll: K.voll,
      icon: K.icon,
      unit: K.unit,
      lauf: K.lauf,
      kessel: K.kessel,
      /* € je kWh Wärme */
      eurKwh: K.jeKwh ? K.preis / K.wg : K.preis / (K.hw * K.wg),
      /* Menge Brennstoff/Strom für kWh Wärme */
      menge: (kwh) => kwh / (K.hw * K.wg),
      mengeTxt: (x) => `${fmt(x, 0)} ${{ oel: "l Öl", gas: "m³ Gas", wp: "kWh WP-Strom", pellets: "kg Pellets", fernwaerme: "kWh Fernwärme" }[art]}`,
      preisTxt: art === "oel" ? `${fmt(K.preis, 2)} €/l` : art === "pellets" ? `${fmt(K.preis, 2)} €/kg` : `${fmt(K.preis * 100, 1)} ct/kWh`,
      formel:
        art === "wp" ? `Wärmepumpe mit JAZ ${fmt(K.wg, 1)}`
        : art === "fernwaerme" ? `Fernwärme mit ${fmt(K.preis * 100, 1)} ct/kWh`
        : art === "gas" ? `Gas mit ${fmt(K.hw, 1)} kWh/m³ und ${fmt(K.wg * 100)} % Kesselwirkungsgrad`
        : art === "pellets" ? `Pellets mit ${fmt(K.hw, 1)} kWh/kg und ${fmt(K.wg * 100)} % Kesselwirkungsgrad`
        : `Öl mit ${fmt(K.hw, 1)} kWh/l und ${fmt(K.wg * 100)} % Kesselwirkungsgrad`,
    };
  }

  _oelFromHours(h) {
    const s = this._settings;
    if (s.kessel && s.kessel !== "oel" && s.kessel !== "keiner") {
      const kwh = h * (Number(s.gas_leistung_kw) || 15);
      const k = this._k();
      return { h, l: k.menge(kwh), eur: kwh * k.eurKwh, kwh };
    }
    const l = h * s.oel_duese_lh;
    return { h, l, eur: l * s.oelpreis, kwh: l * s.oel_kwh_liter * (s.kesselwirkungsgrad / 100) };
  }

  _renderAnlage() {
    if (!this.$) return;
    this._loadAnlage();
    const root = this.shadowRoot;
    const s = this._settings;
    const p2o = this.num("puffer_oben");
    const p2u = this.num("puffer_unten");
    const hasP1 = Number.isFinite(this.num("puffer1_oben")) || Number.isFinite(this.num("puffer1_unten"));
    const p1o = hasP1 ? this.num("puffer1_oben") : p2o;
    const p1u = hasP1 ? this.num("puffer1_unten") : p2u;
    const aus = Number.isFinite(this.num("puffer_aus")) ? this.num("puffer_aus") : 58;
    const fillOf = (o, u) => this._pFill(o, u, aus);
    root.querySelector("#p2t").setAttribute("stop-color", tempColor(p2o));
    root.querySelector("#p2b").setAttribute("stop-color", tempColor(p2u));
    root.querySelector("#p1t").setAttribute("stop-color", tempColor(p1o));
    root.querySelector("#p1b").setAttribute("stop-color", tempColor(p1u));
    this.$("a-p1-rect").style.opacity = hasP1 ? 1 : 0.55;
    const pm = this._pMin();
    this._set("a-p2-o", `${Number.isFinite(p2o) && p2o < pm.o ? "↓ " : ""}${fmt(p2o, 1)} °C`);
    this._set("a-p2-u", `${Number.isFinite(p2u) && p2u < pm.u ? "↓ " : ""}${fmt(p2u, 1)} °C`);
    this.$("a-p2-o").classList.toggle("unter-min", Number.isFinite(p2o) && p2o < pm.o);
    this.$("a-p2-u").classList.toggle("unter-min", Number.isFinite(p2u) && p2u < pm.u);
    this._set("a-p2-f", Number.isFinite(fillOf(p2o, p2u)) ? `${fmt(fillOf(p2o, p2u))} %` : "–");
    this._set("a-p1-o", hasP1 ? `${Number.isFinite(p1o) && p1o < pm.o ? "↓ " : ""}${fmt(p1o, 1)} °C` : "");
    this.$("a-p1-o").classList.toggle("unter-min", hasP1 && Number.isFinite(p1o) && p1o < pm.o);
    // 0 % heißt: kälter als die eingestellte Mindesttemperatur – das dazuschreiben, sonst wirkt es wie ein Fehler
    const leerTxt = `nutzbar ab ${fmt(pm.o)} °C`;
    ["a-p2-flbl", "a-p1-flbl"].forEach((k, i) => {
      const f = i === 0 ? fillOf(p2o, p2u) : hasP1 ? fillOf(p1o, p1u) : NaN;
      this._set(k, Number.isFinite(f) && f < 0.5 ? leerTxt : Number.isFinite(f) ? "nutzbar" : "");
    });
    this._set("a-p1-u", hasP1 ? `${fmt(p1u, 1)} °C` : "keine Fühler");
    this._set("a-p1-f", hasP1 && Number.isFinite(fillOf(p1o, p1u)) ? `${fmt(fillOf(p1o, p1u))} %` : hasP1 ? "–" : "≈");

    // Kamin
    const kT = this.num("kamin_temp");
    const kH = this.num("kamin_heiss");
    const kK = this.num("kamin_kalt");
    const kP = this._onOff("kamin_pumpe");
    const kaminAktiv = kP === true || (Number.isFinite(kH) && Number.isFinite(kK) && kH > kK + 3 && kH > 40);
    const kaminDa = this.id("kamin_temp") || this.id("kamin_heiss") || this.id("kamin_pumpe");
    const kaminSel = !!s.kamin_aktiv;
    const oelSel = !!s.oel_aktiv;
    this._set("a-kessel-lbl", `${this._k().icon} ${this._k().art === "oel" ? "Öl" : this._k().kessel}`);
    const svgA = this.$("a-svg");
    svgA.classList.toggle("no-kamin", !kaminSel);
    svgA.classList.toggle("no-oel", !oelSel);
    this.$("a-toggles").querySelectorAll("[data-tog]").forEach((b) => b.classList.toggle("on", !!s[b.dataset.tog]));
    this._set("a-k-temp", Number.isFinite(kT) ? `${fmt(kT)} °C` : Number.isFinite(kH) ? `${fmt(kH)} °C` : kaminDa ? "–" : "");
    this._set("a-k-sub", !kaminDa ? "nicht zugeordnet" : kaminAktiv ? "liefert Wärme" : "aus");
    this._set("a-k-pumpe", kP === null ? "" : `Pumpe ${kP ? "an" : "aus"}`);
    this._set("a-k-hot-t", Number.isFinite(kH) ? `${fmt(kH, 1)} °C` : "");
    this._set("a-k-cold-t", Number.isFinite(kK) ? `${fmt(kK, 1)} °C` : "");
    root.querySelector("#a-k-hot").style.stroke = vlColor(kH);
    root.querySelector("#a-k-cold").style.stroke = rlColor(kK);
    root.querySelector("#a-kamin").classList.toggle("active", kaminAktiv);

    // Miner
    const leistung = this.num("leistung");
    const kuehler = this._ueb() || (!!this.st("betriebsart") && this.st("betriebsart").state === "Kühler");
    const minerOn = this.on("miner_switch") || leistung > 200;
    const w1 = this.num("wasser1");
    const w2 = this.num("wasser2");
    const heat = this._heatNow(leistung, Math.max(w1, w2), Math.min(w1, w2));
    this._set("a-m-w", minerOn ? `${fmt(leistung)} W` : "aus");
    this._set("a-m-sub", minerOn && heat ? `≈ ${fmt(heat.kw, 1)} kW Wärme` : "");
    this._set("a-m-mode", kuehler ? "❄ Kühlerbetrieb" : "");
    // Mit Wärmetauscher: Miner-Seite = eigene Fühler „Miner Vorlauf/Rücklauf“, Puffer-Seite = „Wasser Miner 1/2“ (wie bisher)
    // bzw. eigene Fühler „Wärmetauscher → Puffer“. Ohne Wärmetauscher: Wasser Miner 1/2 an der Leitung Miner → Puffer.
    const wtDa = !!(this.id("pumpe2") || this.id("miner_vl") || this.id("miner_rl") || this.id("wt_vl") || this.id("wt_rl"));
    const wMax = Math.max(w1, w2);
    const wMin = Math.min(w1, w2);
    const mVL = Number.isFinite(this.num("miner_vl")) ? this.num("miner_vl") : wtDa ? NaN : wMax;
    const mRL = Number.isFinite(this.num("miner_rl")) ? this.num("miner_rl") : wtDa ? NaN : wMin;
    const wVL = Number.isFinite(this.num("wt_vl")) ? this.num("wt_vl") : wMax;
    const wRL = Number.isFinite(this.num("wt_rl")) ? this.num("wt_rl") : wMin;
    svgA.classList.toggle("no-wt", !wtDa);
    this._set("a-m-hot-t", Number.isFinite(mVL) ? `${fmt(mVL, 1)} °C` : "");
    this._set("a-m-cold-t", Number.isFinite(mRL) ? `${fmt(mRL, 1)} °C` : "");
    const mVLc = vlColor(Number.isFinite(mVL) ? mVL : Number.isFinite(wVL) ? wVL + 2 : minerOn ? 40 : NaN);
    const mRLc = rlColor(Number.isFinite(mRL) ? mRL : Number.isFinite(wRL) ? wRL + 2 : NaN);
    root.querySelector("#a-m-hot").style.stroke = mVLc;
    root.querySelector("#a-m-cold").style.stroke = mRLc;
    this.$("a-m-hot-br").style.stroke = mVLc;
    this.$("a-m-cold-br").style.stroke = mRLc;
    // Puffer-Seite des Wärmetauschers
    this._set("a-wt-hot-t", Number.isFinite(wVL) ? `${fmt(wVL, 1)} °C` : "");
    this._set("a-wt-cold-t", Number.isFinite(wRL) ? `${fmt(wRL, 1)} °C` : "");
    root.querySelector("#a-wt-hot").style.stroke = wtDa ? vlColor(Number.isFinite(wVL) ? wVL : Number.isFinite(mVL) ? mVL - 2 : NaN) : mVLc;
    root.querySelector("#a-wt-cold").style.stroke = wtDa ? rlColor(Number.isFinite(wRL) ? wRL : p2u) : mRLc;
    if (!wtDa) {
      this._set("a-wt-hot-t", "");
      this._set("a-wt-cold-t", "");
    }
    root.querySelector("#a-miner").classList.toggle("active", minerOn && !kuehler);

    // Wärmepumpe am Puffer
    const wpDa = !!Number(s.wp_puffer) && (s.kessel || "keiner") !== "wp" && this._ctx().puffer !== false;
    svgA.classList.toggle("no-wp", !wpDa);
    svgA.setAttribute("viewBox", wpDa ? "0 0 900 560" : "0 0 900 450");
    const wpG = this.$("a-wp-g");
    if (wpG) wpG.setAttribute("transform", Number(s.wp_puffer_nr) === 2 && Number(s.puffer_anzahl || 2) > 1 ? "translate(-150,0)" : "");
    let wpAn = null;
    let wpKw = NaN;
    if (wpDa) {
      const wpW = this.num("wp_leistung");
      const wpB = this._onOff("wp_betrieb");
      wpAn = wpB !== null ? wpB : Number.isFinite(wpW) ? wpW > 150 : null;
      const vl = this.num("wp_vorlauf");
      const rl = this.num("wp_ruecklauf");
      const jaz = Number(s.wp_jaz) || 3.5;
      wpKw = wpAn && Number.isFinite(wpW) ? (wpW * jaz) / 1000 : NaN;
      const sg = ((this.st("status") && this.st("status").attributes) || {}).wp || {};
      const sgTxt = Number.isFinite(sg.sg) ? `SG ${sg.sg}${sg.grund ? ` – ${sg.grund}` : ""}` : "";
      this._set("a-wp-st", wpAn === true ? (Number.isFinite(wpKw) ? `≈ ${fmt(wpKw, 1)} kW` : "läuft") : wpAn === false ? "aus" : this.id("wp_leistung") || this.id("wp_betrieb") ? "–" : "nicht zugeordnet");
      this._set("a-wp-sub", [Number.isFinite(wpW) && wpAn ? `${fmt(wpW)} W Strom` : "", sgTxt].filter(Boolean).join(" · ") || (this.id("wp_leistung") || this.id("wp_betrieb") ? "" : "Sensoren unter ⚙ zuordnen"));
      this._set("a-wp-vl", Number.isFinite(vl) ? `${fmt(vl, 1)} °C` : "");
      this._set("a-wp-rl", Number.isFinite(rl) ? `${fmt(rl, 1)} °C` : "");
      root.querySelector("#a-wp-hot").style.stroke = vlColor(Number.isFinite(vl) ? vl : wpAn ? 45 : NaN);
      root.querySelector("#a-wp-cold").style.stroke = rlColor(rl);
      root.querySelector("#a-wp").classList.toggle("active", wpAn === true);
    }

    // Heizkreis / Öl / Ventil
    const zirk = this._onOff("zirkpumpe");
    const drin = this._pufferImSystem();
    const oVL = this.num("oel_vorlauf");
    const oRL = this.num("oel_ruecklauf");
    const brenner = oelSel ? this._oelAn() : null;
    const oW = this.num("oel_leistung");
    this._set("a-o-st", !oelSel ? "abgewählt" : brenner === true ? "Brenner an" : brenner === false ? "Brenner aus" : drin ? "Reserve" : drin === false ? "Regulär" : "–");
    this._set("a-o-sub", !oelSel ? "" : Number.isFinite(oW) ? `${fmt(oW)} W Strom` : drin === true ? "Puffer im System" : drin === false ? "Puffer getrennt" : "");
    this._set("a-o-vl", Number.isFinite(oVL) ? `${fmt(oVL, 1)} °C` : "");
    this._set("a-o-rl", Number.isFinite(oRL) ? `${fmt(oRL, 1)} °C` : "");
    this._set("a-v-txt", drin === true ? "→ Puffer" : drin === false ? "→ Kessel" : "");
    root.querySelectorAll("[data-aport]").forEach((p) => p.classList.toggle("auf", p.dataset.aport === "aus" || (p.dataset.aport === "puffer" && drin === true) || (p.dataset.aport === "kessel" && drin === false)));
    root.querySelector("#a-p-oel").style.stroke = vlColor(oVL);
    root.querySelector("#a-rad-v").style.stroke = rlColor(oRL);
    root.querySelector("#a-v-p").style.stroke = rlColor(oRL);
    root.querySelector("#a-oel-rad").style.stroke = vlColor(Number.isFinite(oVL) ? oVL : p1o);
    root.querySelector("#a-zirk").classList.toggle("spin", zirk === true);
    root.querySelector("#a-oel").classList.toggle("active", brenner === true);
    const at = this._temp("aussentemp");
    this._set("a-aussen", Number.isFinite(at) ? `🌡 außen ${fmt(at, 1)} °C` : "");
    const circ = (name, on, dim = false) => {
      const g = root.querySelector(`[data-circ="${name}"]`);
      g.classList.toggle("on", !!on);
      g.classList.toggle("dim", !!dim);
    };
    circ("kamin", kaminSel && kaminAktiv, !kaminDa);
    circ("wp", wpAn === true, wpDa && wpAn === null);
    svgA.classList.toggle("no-ww", !this.id("ww_temp") || !Number(s.ww_vorhanden ?? 1));
    this._set("a-ww-t", Number.isFinite(this.num("ww_temp")) ? `${fmt(this.num("ww_temp"), 0)} °C` : "–");
    root.querySelector("#awwgt").setAttribute("stop-color", tempColor(this.num("ww_temp")));
    root.querySelector("#awwgb").setAttribute("stop-color", tempColor(this.num("ww_temp") - 8));
    // Direkter Heizkreis ohne Ölheizung
    const vlT = Number.isFinite(oVL) ? oVL : p1o;
    root.querySelector("#a-uwp").classList.toggle("spin", zirk === true);
    this._set("a-uwp-st", zirk === null ? "" : zirk ? "an" : "aus");
    this._set("a-d-vl-t", Number.isFinite(vlT) ? `${fmt(vlT, 1)} °C` : "");
    this._set("a-d-rl-t", Number.isFinite(oRL) ? `${fmt(oRL, 1)} °C` : "");
    root.querySelector("#a-d-vl").style.stroke = vlColor(vlT);
    root.querySelector("#a-d-rl").style.stroke = rlColor(oRL);
    circ("direkt-vl", !oelSel && zirk === true);
    circ("direkt-rl", !oelSel && zirk === true);
    circ("miner", minerOn && this.on(this._mainPump()) && !kuehler, kuehler);
    {
      const sek = this.id("pumpe2") ? this.on("pumpe2") : minerOn && this.on(this._mainPump());
      circ("wt", wtDa ? sek && !kuehler : minerOn && this.on(this._mainPump()) && !kuehler, kuehler);
    }
    circ("heiz", zirk === true);
    circ("v-puffer", zirk === true && drin === true, drin === false);
    circ("puffer-oel", zirk === true && drin === true, drin === false);
    circ("v-oel", zirk === true && drin === false, drin === true);

    // Quellen-Kacheln, Preise, heute (nur bei Änderung neu)
    const V = s.puffer_liter;
    const mean2 = (p2o + p2u) / 2;
    const mean1 = (p1o + p1u) / 2;
    const stored = Number.isFinite(mean2) ? this._pKwh(V / 2, p2o, p2u) + (hasP1 && Number.isFinite(mean1) ? this._pKwh(V / 2, p1o, p1u) : this._pKwh(V / 2, p2o, p2u)) : NaN;
    const tile = (icon, name, val, sub, on) => `<div class="src ${on ? "on" : ""}"><div class="src-h"><span>${icon}</span>${name}</div><b>${val}</b><small>${sub}</small></div>`;
    const tiles = [
      kaminSel && tile("🔥", "Kamin", !kaminDa ? "–" : kaminAktiv ? "liefert" : "aus", Number.isFinite(kH) && Number.isFinite(kK) ? `${fmt(kH, 1)} → ${fmt(kK, 1)} °C` : kaminDa ? "" : "unter ⚙ zuordnen", kaminAktiv),
      wpDa && tile("♨️", "Wärmepumpe", wpAn === true ? (Number.isFinite(wpKw) ? `${fmt(wpKw, 1)} kW` : "läuft") : wpAn === false ? "aus" : "–", wpAn ? "lädt den Puffer" : this.id("wp_leistung") || this.id("wp_betrieb") ? "" : "unter ⚙ zuordnen", wpAn === true),
      tile("⛏️", "Miner", minerOn ? (heat ? `${fmt(heat.kw, 1)} kW` : `${fmt(leistung)} W`) : "aus", kuehler ? "Kühlerbetrieb – keine Wärme" : minerOn ? "heizt Puffer 2" : "", minerOn && !kuehler),
      oelSel && tile(this._k().icon, this._k().art === "oel" ? "Öl" : this._k().kessel, brenner === true ? (this._k().art === "wp" ? "läuft" : "Brenner an") : brenner === false ? (this._k().art === "wp" ? "aus" : "Brenner aus") : drin === true ? "Reserve" : drin === false ? "regulär" : "–", [Number.isFinite(oW) ? `${fmt(oW)} W` : "", drin === true ? "Heizkreis aus dem Puffer" : drin === false ? "Puffer getrennt" : ""].filter(Boolean).join(" · "), brenner === true),
      !oelSel && tile("🔄", "Heizkreis", zirk === null ? "–" : zirk ? "Pumpe an" : "Pumpe aus", [Number.isFinite(vlT) ? `Vorlauf ${fmt(vlT, 1)} °C` : "", Number.isFinite(oRL) ? `Rücklauf ${fmt(oRL, 1)} °C` : ""].filter(Boolean).join(" · ") || "direkt aus dem Puffer", zirk === true),
      tile("🔋", "Puffer gesamt", Number.isFinite(stored) ? `${fmt(stored, 1)} kWh` : "–", hasP1 ? `${fmt(V)} l, nutzbar über Minimum` : `${fmt(V)} l, Puffer 1 geschätzt`, false),
    ].filter(Boolean);
    const tilesHtml = tiles.join("");
    this.$("a-sources").style.setProperty("--n", tiles.length);
    const srcEl = this.$("a-sources");
    if (srcEl.innerHTML !== tilesHtml) srcEl.innerHTML = tilesHtml;

    const sig = [this._recStamp, JSON.stringify(s), this._anlage && this._anlage.at, this._btc && this._btc.eur].join("|");
    if (sig !== this._aSig) {
      this._aSig = sig;
      // Wärmepreis je kWh
      const holz = s.holzpreis_rm / (s.holz_kwh_rm * (s.kamin_wirkungsgrad / 100));
      const oel = this._k().eurKwh;
      const netzDirekt = s.strompreis;
      const pvOnly = s.einspeiseverguetung / (s.wasseranteil / 100);
      let minerHeute = NaN;
      const e = this._recToday ? this._agg(this._recToday) : null;
      const e30 = this._recAll ? this._agg(this._recAll, Date.now() - 30 * 864e5) : null;
      const perKwh = (agg) => {
        if (!agg || agg.total - agg.kuehler < 0.5) return NaN;
        const b = this._bilanz(agg);
        return (b.netz + b.einsp - (Number.isFinite(b.btcEur) ? b.btcEur : 0)) / b.waerme;
      };
      minerHeute = perKwh(e);
      const miner30 = perKwh(e30);
      const rows = [
        kaminSel && ["🪵 Holz (Kamin)", holz],
        oelSel && [`${this._k().icon} ${this._k().voll}`, oel],
        ["⛏️ Miner, letzte 30 Tage", miner30, "nach Bitcoin-Ertrag"],
        ["⛏️ Miner, heute", minerHeute, "nach Bitcoin-Ertrag"],
        ["☀️ Miner nur mit PV, ohne Bitcoin", pvOnly, "entgangene Einspeisung"],
        ["⚡ Netzstrom direkt", netzDirekt],
      ].filter((r) => r && Number.isFinite(r[1]));
      const max = Math.max(0.01, ...rows.map((r) => Math.abs(r[1])));
      const priceHtml = rows
        .map(([n, v, sub]) => `<div class="pr"><span>${n}${sub ? `<small>${sub}</small>` : ""}</span><div class="pr-bar"><div class="${v < 0 ? "neg" : ""}" style="width:${Math.min(100, (Math.abs(v) / max) * 100)}%"></div></div><b>${v < 0 ? "−" : ""}${fmt(Math.abs(v) * 100, 1)} ct</b></div>`)
        .join("") + `<p class="dim small">Negativ heißt: Der Bitcoin-Ertrag ist höher als die Stromkosten, die Wärme ist also mehr als gratis.</p>`;
      this.$("a-price").innerHTML = priceHtml;

      // Heute erzeugt
      const wa = s.wasseranteil / 100;
      const mH = e ? Math.max(0, e.total - e.kuehler) * wa : NaN;
      const kHt = this._anlage ? this._anlage.kaminHeute : NaN;
      const kMo = this._anlage ? this._anlage.kaminMonat : NaN;
      const mMo = this._recAll ? (() => { const n = new Date(); const a = this._agg(this._recAll, new Date(n.getFullYear(), n.getMonth(), 1).getTime()); return Math.max(0, a.total - a.kuehler) * wa; })() : NaN;
      const A = this._anlage || {};
      let oT = null;
      let oM = null;
      if (oelSel && this._k().art !== "fernwaerme") {
        if (A.oelToday) oT = this._oelFromHours(this._oelHours(A.oelToday, 5 / 60));
        else if (A.oelOnOffToday) oT = this._oelFromHours(this._oelOnOffHours(A.oelOnOffToday));
        if (A.oelMonth) oM = this._oelFromHours(this._oelHours(A.oelMonth, 1));
      }
      const hm = (h) => { const m = Math.round(h * 60); return `${Math.floor(m / 60)} h ${String(m % 60).padStart(2, "0")} min`; };
      const oRow = (lbl, o) => (o && Number.isFinite(o.h) ? `<div><span>${lbl}</span><b>${hm(o.h)} · ${fmt(o.l, 1)} ${this._k().unit} · ${fmt(o.eur, 2)} € · ≈ ${fmt(o.kwh, 0)} kWh</b></div>` : "");
      this.$("a-today").innerHTML = `
        <div class="rows">
          <div><span>⛏️ Miner heute</span><b>${fmt(mH, 1)} kWh</b></div>
          ${kaminSel ? `<div><span>🔥 Kamin heute</span><b>${Number.isFinite(kHt) ? fmt(kHt, 1) + " kWh" : "–"}</b></div>` : ""}
          ${oRow(`${this._k().icon} ${this._k().lauf} heute`, oT)}
          <div><span>⛏️ Miner diesen Monat</span><b>${fmt(mMo, 0)} kWh</b></div>
          ${kaminSel ? `<div><span>🔥 Kamin diesen Monat</span><b>${Number.isFinite(kMo) ? fmt(kMo, 0) + " kWh" : "–"}</b></div>` : ""}
          ${kaminSel && Number.isFinite(kMo) ? `<div><span>🪵 Holz diesen Monat (geschätzt)</span><b>${fmt(kMo / (s.holz_kwh_rm * (s.kamin_wirkungsgrad / 100)), 2)} rm · ${fmt(kMo * holz, 2)} €</b></div>` : ""}
          ${oRow(`${this._k().icon} ${this._k().lauf} diesen Monat`, oM)}
        </div>
        ${kaminSel && !this.id("kamin_waerme") ? `<p class="dim small">Für die Kamin-Wärme einen Wärmemengen-Sensor (kWh) unter ⚙ zuordnen, z. B. vom Resol-Regler.</p>` : ""}
        ${oelSel && !this.id("oel_leistung") && !this.id("oel_brenner") ? `<p class="dim small">Für den Verbrauch der Zusatzheizung (${this._k().kessel}) die Stromaufnahme (Shelly) oder einen Brenner-Sensor unter ⚙ zuordnen. Die Seite schätzt daraus Laufzeit, Menge, Kosten und Wärme.</p>` : ""}
        ${oelSel && (oT || oM) ? `<p class="dim small">${this._k().name} geschätzt: ${this._k().art === "wp" ? "Verdichter" : "Brenner"} läuft ab ${fmt((s.oel_watt_an + s.oel_watt_aus) / 2)} W, ${this._k().art !== "oel" ? `Wärmeleistung ${fmt(s.gas_leistung_kw, 1)} kW` : `Düse ${fmt(s.oel_duese_lh, 2)} l/h`} – anpassbar unter ⚙ Einstellungen.</p>` : ""}`;

      // Verlauf
      if (this._anlage) {
        const h = this._anlage.hist;
        this._chart("a-chart", this._seriesFrom(h, [
          ["kamin_heiss", "Kamin heiß", "#e5534b"],
          ["kamin_kalt", "Kamin kalt", "#f0a020"],
          ["kamin_temp", "Kamin Kessel", "#c678dd"],
          ["oel_vorlauf", "Puffer → Kessel", "#2fb7a5"],
          ["oel_ruecklauf", "Heizkörper → Puffer", "#4a90e2"],
          ["puffer1_oben", "Puffer 1 oben", "#ff8a65"],
          ["aussentemp", "Außen", "#8a8f98"],
        ].filter(([k]) => this._roleVisible(k))), "°C", 1, { t0: Date.now() - 24 * 3600e3 });
      }
    }
  }

  /* ----- Mining ----- */
  async _loadMining() {
    if (this._miningLoading || (this._mining && Date.now() - this._mining.at < YEAR_REFRESH_MS)) return;
    this._miningLoading = true;
    try {
      const keys = ["hashrate", "expected_hashrate", "leistung", "efficiency", "board1_temp", "board2_temp", "board3_temp", "avg_temp"];
      const data = await this._statSeries(keys.map((k) => this.id(k)), new Date(Date.now() - 30 * 864e5), "hour");
      this._mining = { at: Date.now(), data };
    } catch (e) {
      console.warn("Hauszentrale: Mining-Statistik nicht verfügbar", e);
      this._mining = { at: Date.now(), data: {} };
    } finally {
      this._miningLoading = false;
      this._renderMining();
    }
  }

  _renderMining() {
    if (!this.$) return;
    const r = this._miningRange;
    this.$("m-range").querySelectorAll("[data-mrange]").forEach((b) => b.classList.toggle("sel", b.dataset.mrange === r));
    if (!this._mining) return;
    const t0 = Date.now() - (r === "7d" ? 7 : 30) * 864e5;
    const d = {};
    for (const [id, pts] of Object.entries(this._mining.data)) d[id] = pts.filter(([t]) => t >= t0);
    const opt = { t0, line: true };
    const hu = this.unit("hashrate", "TH/s");
    this._chart("m-chart-hash", this._seriesFrom(d, [["hashrate", "Hashrate", "var(--s21-orange)"], ["expected_hashrate", "Soll", "#8a8f98", "4 4"]], false), hu, 1, opt);
    // Effizienz: Sensor, sonst aus Leistung / Hashrate
    let effSeries = this._seriesFrom(d, [["efficiency", "Effizienz", "#2fb7a5"]], false);
    const lp = d[this.id("leistung")] || [];
    const hp = d[this.id("hashrate")] || [];
    if (!effSeries.length && lp.length && hp.length) {
      const hm = new Map(hp.map(([t, v]) => [t, v]));
      effSeries = [{ name: "Effizienz (berechnet)", color: "#2fb7a5", pts: lp.filter(([t, v]) => v > 300 && hm.get(t) > 1).map(([t, v]) => [t, v / hm.get(t)]) }];
    }
    this._chart("m-chart-eff", effSeries, this.unit("efficiency", "J/TH"), 1, opt);
    this._chart("m-chart-power", this._seriesFrom(d, [["leistung", "Leistung", "var(--s21-orange)"]], false), "W", 0, opt);
    this._chart("m-chart-temp", this._seriesFrom(d, [
      ["board1_temp", "Board 1", "#e5534b"],
      ["board2_temp", "Board 2", "#f0a020"],
      ["board3_temp", "Board 3", "#c678dd"],
      ["avg_temp", "Ø", "#8a8f98", "4 4"],
    ], false), "°C", 0, opt);

    // Effizienzkurve aus 30 Tagen
    const all = this._mining.data;
    const L = all[this.id("leistung")] || [];
    const E = new Map((all[this.id("efficiency")] || []).map(([t, v]) => [t, v]));
    const Hh = new Map((all[this.id("hashrate")] || []).map(([t, v]) => [t, v]));
    const pts = L.map(([t, w]) => [w, E.has(t) ? E.get(t) : Hh.get(t) > 1 ? w / Hh.get(t) : NaN]).filter(([w, e]) => w > 300 && Number.isFinite(e) && e > 5 && e < 60);
    this._scatter(pts);
  }

  _scatter(pts) {
    const box = this.$("m-scatter");
    if (!pts.length) {
      box.innerHTML = `<p class="dim">Noch zu wenig Daten. Die Kurve entsteht aus den Stundenwerten von Leistung und Effizienz der letzten 30 Tage.</p>`;
      this._set("m-sweet", "");
      return;
    }
    const W = 1200;
    const H = 320;
    const P = { l: 50, r: 40, t: 16, b: 30 };
    const xs = pts.map((p) => p[0]);
    const ys = pts.map((p) => p[1]);
    const x0 = Math.floor(Math.min(...xs) / 250) * 250;
    const x1 = Math.ceil(Math.max(...xs) / 250) * 250 || x0 + 250;
    const yLo = Math.min(...ys) * 0.97;
    const yHi = Math.max(...ys) * 1.03;
    const X = (v) => P.l + ((v - x0) / (x1 - x0 || 1)) * (W - P.l - P.r);
    const Y = (v) => H - P.b - ((v - yLo) / (yHi - yLo || 1)) * (H - P.t - P.b);
    // Median je 100 W
    const bins = {};
    pts.forEach(([w, e]) => (bins[Math.round(w / 100) * 100] = bins[Math.round(w / 100) * 100] || []).push(e));
    const med = Object.entries(bins)
      .map(([w, arr]) => {
        arr.sort((a, b) => a - b);
        return [Number(w), arr[Math.floor(arr.length / 2)], arr.length];
      })
      .sort((a, b) => a[0] - b[0]);
    const good = med.filter((m) => m[2] >= 3);
    let g = "";
    for (let i = 0; i <= 4; i++) {
      const v = yLo + ((yHi - yLo) * i) / 4;
      g += `<line x1="${P.l}" x2="${W - P.r}" y1="${Y(v)}" y2="${Y(v)}" class="gl"/><text x="${P.l - 6}" y="${Y(v) + 4}" text-anchor="end" class="axis">${fmt(v, 1)}</text>`;
    }
    for (let w = x0; w <= x1; w += 500) g += `<text x="${X(w)}" y="${H - 8}" text-anchor="middle" class="axis">${fmt(w)} W</text>`;
    const dots = pts.map(([w, e]) => `<circle cx="${X(w).toFixed(1)}" cy="${Y(e).toFixed(1)}" r="3" class="dot"/>`).join("");
    const line = med.length > 1 ? `<path d="${med.map(([w, e], i) => `${i ? "L" : "M"}${X(w).toFixed(1)},${Y(e).toFixed(1)}`).join("")}" class="medline"/>` : "";
    let best = null;
    if (good.length) best = good.reduce((a, b) => (b[1] < a[1] ? b : a));
    const bestMark = best ? `<circle cx="${X(best[0])}" cy="${Y(best[1])}" r="8" class="best"/>` : "";
    box.innerHTML = `<svg viewBox="0 0 ${W} ${H}" class="chart-svg">${g}${dots}${line}${bestMark}<text x="${W - P.r}" y="${P.t + 10}" text-anchor="end" class="axis">${escapeHtml(this.unit("efficiency", "J/TH"))} (weniger ist besser)</text></svg>`;
    if (best) {
      const top = good[good.length - 1];
      const diff = ((top[1] - best[1]) / best[1]) * 100;
      this._set("m-sweet", `🎯 Bestes Verhältnis bei ca. ${fmt(best[0])} W: ${fmt(best[1], 1)} J/TH.` + (top[0] > best[0] ? ` Bei ${fmt(top[0])} W: ${fmt(top[1], 1)} J/TH (${diff >= 0 ? "+" : ""}${fmt(diff, 0)} %). Fürs Heizen zählt die Wärme, fürs Mining der Sweet Spot.` : ""));
    } else this._set("m-sweet", "Für einen Sweet Spot braucht es mindestens 3 Stunden je Leistungsstufe.");
  }

  _renderLernen() {
    const box = this.$("lern");
    if (!box) return;
    const sa = (this.st("status") || {}).attributes || {};
    const kurve = sa.abkuehlung_kurve || {};
    const keys = Object.keys(kurve).sort((a, b) => (a === "x" ? 1 : b === "x" ? -1 : Number(a) - Number(b)));
    const voll = this.num("puffer_aus");
    const leer = this._settings.puffer_min_nutz;
    const info = `<p class="dim small">Gemessen wird jede Stunde, in der weder Miner, Kamin noch Kessel den Puffer heizen – getrennt nach Außentemperatur. Ab zwei Messungen je Bereich rechnet „Reicht bis“ mit diesen Werten.${this.id("aussentemp") ? "" : " Tipp: Mit einem Außentemperatur-Sensor (Einstellungen › Sensoren zuordnen) wird die Vorhersage genauer."}</p>`;
    let html;
    if (!keys.length) html = `<p class="dim">Noch keine Messungen. Die erste kommt nach einer Stunde ohne Wärmezufuhr.</p>${info}`;
    else {
      const rows = keys
        .map((k) => {
          const [rate, n] = kurve[k];
          const lbl = k === "x" ? "ohne Außenfühler" : `${k} bis ${Number(k) + 5} °C`;
          const h = Number.isFinite(voll) && rate > 0.05 ? (voll - leer) / rate : NaN;
          return `<tr><td>${lbl}</td><td>${fmt(rate, 2)} K/h</td><td>${Number.isFinite(h) ? (h > 72 ? "> 3 Tage" : `${fmt(h, 0)} h`) : "–"}</td><td>${n}${n < 2 ? " · lernt noch" : ""}</td></tr>`;
        })
        .join("");
      html = `<div class="table-wrap"><table class="btable"><tr><th>Außen</th><th>Abkühlung</th><th>Voll → leer</th><th>Messungen</th></tr>${rows}</table></div>${info}`;
    }
    if (box.innerHTML !== html) box.innerHTML = html;
  }

  _renderAllMiners() {
    const card = this.$("m-all-card");
    const n = this._minerN();
    card.hidden = n < 2;
    if (n < 2) return;
    const sa = (this.st("status") || {}).attributes || {};
    const info = {};
    (sa.miner || []).forEach((m) => (info[m.nr] = m));
    const roles = (k) =>
      k === 1
        ? { sw: "miner_switch", hr: "hashrate", t: "avg_temp", eff: "efficiency", ch: "chips" }
        : { sw: `m${k}_switch`, hr: `m${k}_hashrate`, t: `m${k}_avg_temp`, eff: `m${k}_efficiency`, ch: `m${k}_chips` };
    const val = (r, d = 0, u = "") => (this.avail(r) ? `${fmt(this.num(r), d)}${u ? " " + u : ""}` : "–");
    let rows = "";
    for (let k = 1; k <= n; k++) {
      const r = roles(k);
      const m = info[String(k)];
      if (k > 1 && !this.id(r.sw)) {
        rows += `<tr><td>Miner ${k}</td><td colspan="6" class="dim" style="text-align:left">nicht zugeordnet – unter Einstellungen › Sensoren zuordnen</td></tr>`;
        continue;
      }
      const an = this.on(r.sw);
      rows += `<tr><td>Miner ${k}</td><td>${an ? "🟢 an" : this.avail(r.sw) ? "⚪ aus" : "🔴 offline"}</td><td>${m ? fmt(m.leistung) + " W" : "–"}</td><td>${m && Number.isFinite(m.ziel) ? fmt(m.ziel) + " W" : "–"}</td><td>${val(r.hr, 1, this.unit(r.hr, "TH/s"))}</td><td>${val(r.t, 0, "°C")}</td><td>${val(r.eff, 1, this.unit(r.eff, "J/TH"))}</td></tr>`;
    }
    const html = `<tr><th>Miner</th><th>Status</th><th>Leistung</th><th>Ziel</th><th>Hashrate</th><th>Ø Temp.</th><th>Effizienz</th></tr>${rows}<tr><td><b>Gesamt</b></td><td></td><td><b>${fmt(Number(sa.miner_leistung))} W</b></td><td></td><td></td><td></td><td></td></tr>`;
    const tb = this.$("m-all");
    if (tb.innerHTML !== html) tb.innerHTML = html;
  }

  _renderMiningLive() {
    if (!this.$) return;
    if (!this._mining) this._loadMining();
    this._renderAllMiners();
    const hu = this.unit("hashrate", "TH/s");
    const kpi = (n, v) => `<div class="kpi"><span>${n}</span><b>${v}</b></div>`;
    const acc = this.num("accepted");
    const rej = this.num("rejected");
    const k = [
      this._minerN() > 1
        ? kpi("Hashrate gesamt", `${fmt([1, 2, 3, 4].slice(0, this._minerN()).reduce((x, k) => x + (this.avail(k === 1 ? "hashrate" : `m${k}_hashrate`) ? this.num(k === 1 ? "hashrate" : `m${k}_hashrate`) : 0), 0), 1)} ${hu}`)
        : kpi("Hashrate", this.avail("hashrate") ? `${fmt(this.num("hashrate"), 1)} ${hu}` : "–"),
      kpi("Soll", this.avail("expected_hashrate") ? `${fmt(this.num("expected_hashrate"), 1)} ${hu}` : "–"),
      kpi("Effizienz", this.avail("efficiency") ? `${fmt(this.num("efficiency"), 1)} ${this.unit("efficiency", "J/TH")}` : "–"),
      kpi("Leistung", `${fmt(this.num("leistung"))} W`),
      kpi("Abgelehnt", Number.isFinite(acc + rej) && acc + rej > 0 ? `${fmt((rej / (acc + rej)) * 100, 2)} %` : "–"),
    ].join("");
    if (this.$("m-kpis").innerHTML !== k) this.$("m-kpis").innerHTML = k;
    const cell = (role, d = 0, unitFb = "") => (this.avail(role) ? `${fmt(this.num(role), d)} ${escapeHtml(this.unit(role, unitFb))}` : "–");
    const rows = [
      ["Hashrate", (n) => cell(`board${n}_hash`, 1, "TH/s")],
      ["Temperatur", (n) => cell(`board${n}_temp`, 0, "°C")],
      ["Frequenz", (n) => cell(`board${n}_freq`, 0, "MHz")],
      ["Spannung", (n) => cell(`board${n}_volt`, 2, "V")],
      ["Aktive Chips", (n) => cell(`board${n}_chips`, 0, "")],
    ];
    const t = `<tr><th></th><th>Board 1</th><th>Board 2</th><th>Board 3</th></tr>` + rows.map(([n, f]) => `<tr><td>${n}</td>${[1, 2, 3].map((b) => `<td>${f(b)}</td>`).join("")}</tr>`).join("");
    if (this.$("m-boards").innerHTML !== t) this.$("m-boards").innerHTML = t;
    const fans = [1, 2, 3, 4]
      .filter((n) => this.id(`fan${n}`))
      .map((n) => {
        const v = this.num(`fan${n}`);
        return `<div class="fan-c"><svg viewBox="-20 -20 40 40" class="fan-ic ${v > 0 ? "spin" : ""}"><circle r="17" class="fan-ring"/><path d="M0,-13 L4,0 L0,13 L-4,0Z M-13,0 L0,4 L13,0 L0,-4Z" class="fan-blade"/></svg><span>Lüfter ${n}</span><b>${Number.isFinite(v) ? fmt(v) + " U/min" : "–"}</b></div>`;
      })
      .join("");
    if (this.$("m-fans").innerHTML !== fans) this.$("m-fans").innerHTML = fans;
  }

  /* ----- Auswertung ----- */
  _invest() {
    return INVEST_KEYS.reduce((a, k) => a + (Number(this._settings[k]) || 0), 0);
  }

  _monthAgg(y, m) {
    return this._agg(this._recAll, new Date(y, m, 1).getTime(), new Date(y, m + 1, 1).getTime());
  }

  _renderAuswertung() {
    if (!this.$) return;
    const sig = [this._recStamp, JSON.stringify(this._settings), this._btc && this._btc.eur, Math.round(this.num("efficiency") * 10)].join("|");
    if (sig === this._auSig) return;
    if (!this._recAll) {
      this.$("am-body").innerHTML = `<p class="dim">Wird berechnet …</p>`;
      return;
    }
    this._auSig = sig;
    const s = this._settings;
    const inv = this._invest();
    const first = this._recAll.find((r) => r.M > 50);
    const start = s.inbetriebnahme > 0 ? s.inbetriebnahme * 1000 : first ? first.t : Date.now();
    const total = this._agg(this._recAll, start);
    const b = this._bilanz(total);
    const saved = b.vorteil;
    const days = Math.max(1, (Date.now() - start) / 864e5);
    const last30 = this._bilanz(this._agg(this._recAll, Date.now() - 30 * 864e5)).vorteil / Math.min(30, days);
    const avg = saved / days;
    const pct = inv > 0 ? Math.max(0, Math.min(100, (saved / inv) * 100)) : 0;
    const when = (rate) => {
      if (saved >= inv) return "erreicht 🎉";
      if (!(rate > 0)) return "– (aktuell kein Gewinn)";
      const d = new Date(Date.now() + ((inv - saved) / rate) * 864e5);
      return d.toLocaleDateString(LOCALE, { month: "long", year: "numeric" });
    };
    const badge = this.$("am-badge");
    badge.className = `badge ${saved >= inv ? "ok" : "warn"}`;
    badge.textContent = `${fmt(pct)} % amortisiert`;
    this.$("am-body").innerHTML = `
      <div class="am-top">
        <div><span>Investiert</span><b>${fmt(inv, 0)} €</b></div>
        <div><span>Bisher Vorteil ggü. ${this._k().name}</span><b class="${saved >= 0 ? "pos" : "neg"}">${saved >= 0 ? "+" : "−"}${fmt(Math.abs(saved), 2)} €</b></div>
        <div><span>Noch offen</span><b>${fmt(Math.max(0, inv - saved), 0)} €</b></div>
      </div>
      <div class="am-bar"><div style="width:${pct}%"></div></div>
      <div class="rows">
        <div><span>Seit</span><b>${new Date(start).toLocaleDateString(LOCALE)} (${fmt(days)} Tage)</b></div>
        <div><span>Wärme erzeugt</span><b>${fmt(b.waerme, 0)} kWh · ersetzt ${this._k().mengeTxt(b.oelL)}</b></div>
        <div><span>Bitcoin-Ertrag (geschätzt)</span><b>${Number.isFinite(b.btc) ? `${fmt(b.btc * 1e8)} sats · ${fmt(b.btcEur, 2)} €` : "–"}</b></div>
        <div><span>Amortisiert bei aktuellem Tempo (30 Tage: ${fmt(last30, 2)} €/Tag)</span><b>${when(last30)}</b></div>
        <div><span>Amortisiert im Schnitt seit Start (${fmt(avg, 2)} €/Tag)</span><b>${when(avg)}</b></div>
      </div>
      <p class="dim small">Die Rechnung schwankt mit der Jahreszeit: Im Winter ersetzt der Miner mehr Heizwärme, im Sommer läuft er öfter im Kühlerbetrieb. Investition und Inbetriebnahme stellst du unter ⚙ Einstellungen ein.</p>`;

    // Monatsbalken (12 Monate)
    const now = new Date();
    const wa = s.wasseranteil / 100;
    const months = [];
    for (let i = 11; i >= 0; i--) {
      const y = now.getFullYear();
      const m = now.getMonth() - i;
      const d = new Date(y, m, 1);
      const a = this._monthAgg(d.getFullYear(), d.getMonth());
      const bb = this._bilanz(a);
      months.push({ d, a, b: bb, heatPv: a.pv * wa * (a.total ? (a.total - a.kuehler) / a.total : 0), heatGrid: a.grid * wa * (a.total ? (a.total - a.kuehler) / a.total : 0), cool: a.kuehler });
    }
    const maxV = Math.max(1, ...months.map((m) => m.heatPv + m.heatGrid + m.cool + m.a.unknown * wa));
    const W = 1200;
    const H = 300;
    const P = { l: 10, r: 10, t: 34, b: 28 };
    const bw = (W - P.l - P.r) / 12;
    let svg = "";
    months.forEach((m, i) => {
      const x = P.l + i * bw + 6;
      const w = bw - 12;
      const sc = (v) => (v / maxV) * (H - P.t - P.b);
      let y = H - P.b;
      const seg = (v, cls) => {
        const h = sc(v);
        if (h <= 0) return "";
        y -= h;
        return `<rect x="${x}" y="${y}" width="${w}" height="${h}" class="${cls}" rx="2"/>`;
      };
      svg += seg(m.heatPv, "b-pv") + seg(m.heatGrid, "b-grid") + seg(m.a.unknown * wa, "b-unk") + seg(m.cool, "b-cool");
      const tot = m.heatPv + m.heatGrid + m.a.unknown * wa;
      if (m.a.n) svg += `<text x="${x + w / 2}" y="${y - 12}" text-anchor="middle" class="axis">${fmt(tot)}</text><text x="${x + w / 2}" y="${y - 2}" text-anchor="middle" class="axis ${m.b.vorteil >= 0 ? "pos" : "neg"}">${m.b.vorteil >= 0 ? "+" : "−"}${fmt(Math.abs(m.b.vorteil))}€</text>`;
      svg += `<text x="${x + w / 2}" y="${H - 10}" text-anchor="middle" class="axis">${MONTHS[m.d.getMonth()].slice(0, 3)}</text>`;
    });
    this.$("au-bars").innerHTML = `<svg viewBox="0 0 ${W} ${H}" class="chart-svg">${svg}</svg>
      <div class="split-legend"><span><i class="pv"></i>Wärme aus PV</span><span><i class="grid-part"></i>Wärme aus Netz</span><span><i class="unk"></i>ohne PV-Daten</span><span><i class="cool-i"></i>Kühlerbetrieb (Strom)</span><span>Zahlen: kWh Wärme · Vorteil ggü. ${this._k().name}</span></div>`;

    // Heizperioden Juli–Juni
    const seasons = [];
    const startY = new Date(this._allStart || start).getFullYear() - 1;
    for (let y = startY; y <= now.getFullYear(); y++) {
      const t0 = new Date(y, 6, 1).getTime();
      const t1 = new Date(y + 1, 6, 1).getTime();
      const a = this._agg(this._recAll, t0, t1);
      if (a && a.n) seasons.push({ y, a, b: this._bilanz(a) });
    }
    this.$("au-seasons").innerHTML = seasons.length
      ? `<tr><th>Heizperiode</th><th>Wärme</th><th>Strom</th><th>davon Netz</th><th>ersetzt ${this._k().name}</th><th>Bitcoin</th><th>Vorteil</th></tr>` +
        seasons
          .map(({ y, a, b }) => `<tr><td>${y}/${String((y + 1) % 100).padStart(2, "0")}</td><td>${fmt(b.waerme, 0)} kWh</td><td>${fmt(a.total, 0)} kWh</td><td>${a.total ? fmt((a.grid / a.total) * 100, 0) : "–"} %</td><td>${fmt(b.oelL, 0)} ${this._k().unit}</td><td>${Number.isFinite(b.btcEur) ? fmt(b.btcEur, 0) + " €" : "–"}</td><td class="${b.vorteil >= 0 ? "pos" : "neg"}">${b.vorteil >= 0 ? "+" : "−"}${fmt(Math.abs(b.vorteil), 0)} €</td></tr>`)
          .join("")
      : `<tr><td class="dim">Noch keine Daten.</td></tr>`;

    // Berichtsmonate
    const sel = this.$("rep-month");
    const cur = sel.value;
    sel.innerHTML = months
      .slice()
      .reverse()
      .filter((m) => m.a.n)
      .map((m) => `<option value="${m.d.getTime()}">${MONTHS[m.d.getMonth()]} ${m.d.getFullYear()}</option>`)
      .join("");
    if (cur) sel.value = cur;
  }

  _report() {
    if (!this._recAll) return alert("Daten werden noch geladen …");
    const sel = this.$("rep-month");
    const d0 = new Date(Number(sel.value) || new Date(new Date().getFullYear(), new Date().getMonth(), 1).getTime());
    const y = d0.getFullYear();
    const m = d0.getMonth();
    const s = this._settings;
    const wa = s.wasseranteil / 100;
    const a = this._monthAgg(y, m);
    const b = this._bilanz(a);
    const days = new Date(y, m + 1, 0).getDate();
    const daily = [];
    for (let d = 1; d <= days; d++) {
      const e = this._agg(this._recAll, new Date(y, m, d).getTime(), new Date(y, m, d + 1).getTime());
      daily.push(Math.max(0, e.total - e.kuehler) * wa);
    }
    const maxD = Math.max(1, ...daily);
    const bars = daily.map((v, i) => `<rect x="${10 + i * 22}" y="${190 - (v / maxD) * 170}" width="16" height="${(v / maxD) * 170}" fill="#f08a24" rx="2"/><text x="${18 + i * 22}" y="205" font-size="9" text-anchor="middle" fill="#666">${i + 1}</text>`).join("");
    const inv = this._invest();
    const first = this._recAll.find((r) => r.M > 50);
    const start = s.inbetriebnahme > 0 ? s.inbetriebnahme * 1000 : first ? first.t : Date.now();
    const saved = this._bilanz(this._agg(this._recAll, start)).vorteil;
    const row = (k, v) => `<tr><td>${k}</td><td style="text-align:right"><b>${v}</b></td></tr>`;
    const html = `<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>Hauszentrale – ${MONTHS[m]} ${y}</title>
<style>body{font-family:system-ui,Roboto,sans-serif;color:#222;max-width:760px;margin:30px auto;padding:0 20px}h1{margin:0;color:#e5534b}h2{font-size:15px;text-transform:uppercase;letter-spacing:.5px;color:#666;margin-top:28px}table{width:100%;border-collapse:collapse}td{padding:6px 4px;border-bottom:1px solid #eee}.hero{display:flex;gap:20px;margin-top:18px}.hero div{flex:1;background:#fff4ea;border-radius:12px;padding:12px 14px}.hero span{font-size:12px;color:#666;display:block}.hero b{font-size:24px}.small{font-size:11px;color:#888}@media print{body{margin:0}}</style></head><body>
<h1>🔥 Hauszentrale</h1><div>Monatsbericht ${MONTHS[m]} ${y}</div>
<div class="hero"><div><span>Wärme erzeugt</span><b>${fmt(b.waerme, 0)} kWh</b></div><div><span>ersetzt ${this._k().voll}</span><b>${fmt(b.oelL, 0)} ${this._k().unit}</b></div><div><span>Vorteil ggü. ${this._k().name}</span><b>${b.vorteil >= 0 ? "+" : "−"}${fmt(Math.abs(b.vorteil), 2)} €</b></div></div>
<h2>Wärme pro Tag (kWh)</h2><svg viewBox="0 0 ${20 + days * 22} 210" width="100%">${bars}</svg>
<h2>Energie und Kosten</h2><table>
${row("Strom Miner", `${fmt(a.total, 1)} kWh`)}${row("davon PV (inkl. Speicher)", `${fmt(a.pv, 1)} kWh`)}${row("davon Netz", `${fmt(a.grid, 1)} kWh`)}${a.unknown > 0.05 ? row("ohne PV-Daten", `${fmt(a.unknown, 1)} kWh`) : ""}${a.kuehler > 0.05 ? row("Kühlerbetrieb (ohne Wärmenutzung)", `${fmt(a.kuehler, 1)} kWh`) : ""}
${row("Betriebsstunden", fmt(a.hours, 0))}${row(`Stromkosten Netz (${fmt(s.strompreis, 2)} €/kWh)`, `${fmt(b.netz, 2)} €`)}${row(`Entgangene Einspeisung (${fmt(s.einspeiseverguetung, 2)} €/kWh)`, `${fmt(b.einsp, 2)} €`)}
${row(`Gleiche Wärme mit ${this._k().name} (${this._k().preisTxt})`, `${fmt(b.oelL, 1)} ${this._k().unit} · ${fmt(b.oelEur, 2)} €`)}${row("Bitcoin-Ertrag (geschätzt)", Number.isFinite(b.btc) ? `${fmt(b.btc * 1e8)} sats · ${fmt(b.btcEur, 2)} €` : "–")}${row(`Vorteil gegenüber ${this._k().name}`, `${b.vorteil >= 0 ? "+" : "−"}${fmt(Math.abs(b.vorteil), 2)} €`)}
</table>
<h2>Amortisation</h2><table>${row("Investiert", `${fmt(inv, 0)} €`)}${row("Vorteil seit Inbetriebnahme", `${fmt(saved, 2)} €`)}${row("Amortisiert", `${fmt(inv > 0 ? Math.min(100, (saved / inv) * 100) : 0)} %`)}</table>
<p class="small">Erstellt am ${new Date().toLocaleString(LOCALE)} mit Hauszentrale v${PANEL_VERSION}. Wärme geschätzt mit ${fmt(s.wasseranteil)} % der Miner-Leistung; ${this._k().formel}; Bitcoin-Ertrag aus Energie, Effizienz und Netzwerk-Schwierigkeit ohne Transaktionsgebühren.</p>
<script>window.onload=()=>setTimeout(()=>window.print(),300)<\/script></body></html>`;
    const w = window.open("", "_blank");
    if (w) {
      w.document.open();
      w.document.write(html);
      w.document.close();
    } else {
      const blob = new Blob([html], { type: "text/html" });
      const a2 = document.createElement("a");
      a2.href = URL.createObjectURL(blob);
      a2.download = `Antminer-Heizung-Bericht-${y}-${String(m + 1).padStart(2, "0")}.html`;
      a2.click();
    }
  }

  _chart(key, series, unit, dec, opt = {}) {
    const wrap = this.$(key);
    if (!wrap) return;
    const vb = (wrap.querySelector(".chart-svg").getAttribute("viewBox") || "0 0 600 220").split(/\s+/).map(Number);
    const W = vb[2] || 600;
    const H = vb[3] || 220;
    const P = { l: 44, r: 10, t: 10, b: 24 };
    const t0 = opt.t0 ?? this._histStart;
    const t1 = opt.t1 ?? Date.now();
    const span = t1 - t0;
    let lo = Infinity;
    let hi = -Infinity;
    series.forEach((s) => s.pts.forEach(([, v]) => ((lo = Math.min(lo, v)), (hi = Math.max(hi, v)))));
    if (!Number.isFinite(lo)) {
      wrap.querySelector(".chart-svg").innerHTML = `<text x="${W / 2}" y="${H / 2}" text-anchor="middle" class="axis">Keine Daten</text>`;
      wrap._meta = null;
      return;
    }
    if (unit === "W") lo = Math.min(0, lo);
    const pad = (hi - lo) * 0.08 || 1;
    const zeroBased = lo >= 0 && lo <= (hi - lo) * 0.3;
    lo = zeroBased ? 0 : lo - pad;
    hi += pad;
    const nice = (r) => {
      const e = Math.pow(10, Math.floor(Math.log10(r)));
      const f = r / e;
      return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 2.5 ? 2.5 : f <= 5 ? 5 : 10) * e;
    };
    const step = nice((hi - lo) / 4 || 1);
    lo = Math.floor(lo / step) * step;
    hi = Math.ceil(hi / step) * step;
    const axDec = step < 0.1 ? 2 : step < 1 ? 1 : 0;
    const x = (t) => P.l + ((t - t0) / (t1 - t0)) * (W - P.l - P.r);
    const y = (v) => H - P.b - ((v - lo) / (hi - lo)) * (H - P.t - P.b);

    let g = "";
    for (let v = lo; v <= hi + step / 1000; v += step) {
      g += `<line x1="${P.l}" x2="${W - P.r}" y1="${y(v)}" y2="${y(v)}" class="gl"/>`;
      g += `<text x="${P.l - 6}" y="${y(v) + 4}" text-anchor="end" class="axis">${fmt(v, axDec)}</text>`;
    }
    if (span <= 36 * 3600e3) {
      for (let h = 0; h <= 24; h += 6) {
        const t = t1 - (24 - h) * 3600e3;
        if (t < t0) continue;
        const d = new Date(t);
        g += `<text x="${x(t)}" y="${H - 6}" text-anchor="middle" class="axis">${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}</text>`;
      }
    } else {
      const stepD = span > 15 * 864e5 ? 5 : 1;
      const d0 = new Date(t0);
      d0.setHours(0, 0, 0, 0);
      for (let t = d0.getTime() + 864e5; t < t1; t += stepD * 864e5) {
        const d = new Date(t);
        g += `<text x="${x(t)}" y="${H - 6}" text-anchor="middle" class="axis">${d.getDate()}.${d.getMonth() + 1}.</text>`;
      }
    }
    const paths = series
      .map((s) => {
        // Stufenlinie: Wert gilt bis zur nächsten Änderung
        let d = "";
        s.pts.forEach(([t, v], i) => {
          const tx = x(Math.max(t, t0));
          if (i === 0) d += `M${tx.toFixed(1)},${y(v).toFixed(1)}`;
          else if (opt.line) d += `L${tx.toFixed(1)},${y(v).toFixed(1)}`;
          else d += `H${tx.toFixed(1)}V${y(v).toFixed(1)}`;
        });
        return `<path d="${d}" fill="none" stroke="${s.color}" stroke-width="2" ${s.dash ? `stroke-dasharray="${s.dash}"` : ""} stroke-linejoin="round"/>`;
      })
      .join("");
    wrap.querySelector(".chart-svg").innerHTML = g + paths + `<line class="cursor" y1="${P.t}" y2="${H - P.b}" x1="-10" x2="-10"/>`;
    wrap.querySelector(".legend").innerHTML = series
      .map((s) => `<span><i style="background:${s.color}"></i>${escapeHtml(s.name)}</span>`)
      .join("");
    wrap._meta = { series, x, t0, t1, P, W, unit, dec, span };
  }

  _hover(wrap, ev) {
    const tip = wrap.querySelector(".tip");
    const cursor = wrap.querySelector(".cursor");
    const m = wrap._meta;
    if (!ev || !m || !cursor) {
      tip.style.display = "none";
      if (cursor) cursor.setAttribute("x1", -10), cursor.setAttribute("x2", -10);
      return;
    }
    const svg = wrap.querySelector(".chart-svg");
    const r = svg.getBoundingClientRect();
    const sx = ((ev.clientX - r.left) / r.width) * m.W;
    if (sx < m.P.l || sx > m.W - m.P.r) return this._hover(wrap, null);
    const t = m.t0 + ((sx - m.P.l) / (m.W - m.P.l - m.P.r)) * (m.t1 - m.t0);
    cursor.setAttribute("x1", sx);
    cursor.setAttribute("x2", sx);
    const d = new Date(t);
    const rows = m.series
      .map((s) => {
        let val = NaN;
        for (const [pt, pv] of s.pts) {
          if (pt <= t) val = pv;
          else break;
        }
        return `<div><i style="background:${s.color}"></i>${escapeHtml(s.name)} <b>${fmt(val, m.dec)} ${m.unit}</b></div>`;
      })
      .join("");
    const tl = m.span > 36 * 3600e3
      ? d.toLocaleString(LOCALE, { weekday: "short", day: "numeric", month: "numeric", hour: "2-digit", minute: "2-digit" })
      : d.toLocaleTimeString(LOCALE, { hour: "2-digit", minute: "2-digit" });
    tip.innerHTML = `<div class="tip-time">${tl}</div>${rows}`;
    tip.style.display = "block";
    const px = ev.clientX - wrap.getBoundingClientRect().left;
    tip.style.left = `${Math.min(px + 12, wrap.clientWidth - 190)}px`;
  }
}

/* ---------- Vorlage ---------- */
const TEMPLATE = `
<div class="topbar">
  <ha-menu-button></ha-menu-button>
  <div class="title">
    <div class="h1">Hauszentrale</div>
    <div class="sub" data-k="status">–</div>
  </div>
  <button class="edit-btn warum-btn" data-k="warum-btn" title="Warum läuft was? – jede Entscheidung in Klartext">❓</button>
  <button class="edit-btn" data-k="kiosk-btn" title="Wandansicht">⛶</button>
  <button class="edit-btn" data-k="edit-btn" title="Sensoren zuordnen">✎</button>
  <div class="pill idle" data-k="pill"><span class="dot"></span><span data-k="pill-text">–</span></div>
</div>
<nav class="nav" data-k="nav">
  <button data-view="overview">🔥 Übersicht</button>
  ${HEUTE_NAV}
  ${ZENTRALE_NAV}
  <button data-view="fahrplan">📅 Fahrplan</button>
  ${STRAT_NAV}
  <button data-view="anlage" class="nur-heizung">🏠 Anlage</button>
  ${HAND_NAV}
  ${HAUS_NAV}
  ${HO_NAV}
  ${HH_NAV}
  ${SOLAR_NAV}
  ${SP_NAV}
  ${EFZ_NAV}
  <button data-view="mining">⛏️ Mining</button>
  <button data-view="auswertung">📊 Auswertung</button>
  <button data-view="labor">🧪 Miner-Labor</button>
  ${DSP_NAV}
  ${BOX_NAV}
  ${HAUSVERSTAND_NAV}
  <button data-view="oelwp">🔥 Öl & WP</button>
  ${LOGBUCH_NAV}
  <button data-view="settings">⚙️ Einstellungen</button>
</nav>

<div class="page">
  ${NB_HTML}
  <div class="demo-bar nb-bar" data-k="uw-globalalarm" hidden>🚨 <b>Alarm</b> – <span></span> <button class="primary small" data-k="uw-zum">Zu den Kameras</button></div>
  <div class="demo-bar beob-bar" data-k="beob-bar" hidden>👁️ <b>Nur beobachten</b> – die Hauszentrale schaltet nichts, sie zeigt nur, was sie tun würde. <button class="ghost small" data-k="beob-zeigen">Ansehen</button></div>
  <div class="demo-bar" data-k="demo-bar" hidden>🎬 <b>Demo</b> – Beispieldaten, es wird nichts geschaltet. <button class="primary small" data-k="demo-stop">Demo beenden</button></div>
  <div data-k="alarms"></div>
  <div class="view" data-view="overview">
  ${UB_HTML}
  ${UPDATE_HTML}
  ${BRIEF_HTML}

  <section class="card nur-heizung ef-card" data-k="ef-card">
    <div class="card-head"><h3>⚡ Energiefluss</h3><div class="ef-kopf-r"><div class="tabs ef-tabs" data-k="ef-tabs"><button data-ef="live" class="sel">Live</button><button data-ef="tag">Tag</button><button data-ef="woche">Woche</button><button data-ef="monat">Monat</button><button data-ef="jahr">Jahr</button></div></div></div>
    <div data-k="ef-svg"></div>
    <div data-k="ef-sankey" hidden></div>
    <p class="dim small">Live auch als Dashboard-Karte <code>custom:energiezentrale-fluss-card</code>.</p>
  </section>
  ${HZW_HTML}

  <section class="card ohne-miner-karte">
    <div class="card-head"><h3>🔥 Heizung & Haus</h3></div>
    <p>Ohne Miner kümmert sich die Hauszentrale um Heizung, Räume und Haus. Hier geht's weiter:</p>
    <div class="knoepfe" style="display:flex;flex-wrap:wrap;gap:8px"><button class="primary" data-gehe="heizopt">🔧 Heizung optimieren</button><button class="ghost" data-gehe="raeume">🌡️ Räume</button><button class="ghost" data-gehe="haus">🛋️ Zuhause</button><button class="ghost" data-gehe="sicherheit">📹 Überwachung</button></div>
  </section>
  <div class="grid top nur-miner">
    <section class="card schema-card flow-card nur-ueb" data-k="flow-card">
      <svg class="flow" viewBox="0 0 720 330" preserveAspectRatio="xMidYMid meet">
        <path data-fl="pv" class="fl-line" d="M360 92 L360 160"/>
        <path data-fl="haus" class="fl-line" d="M360 160 L150 160"/>
        <path data-fl="miner" class="fl-line" d="M360 160 L360 222"/>
        <path data-fl="netz" class="fl-line" d="M360 160 L570 160"/>
        <path data-fl="akku" class="fl-line fl-akku" d="M360 160 L560 62"/>
        <circle cx="360" cy="160" r="7" class="fl-hub"/>
        <g class="fl-node"><circle cx="360" cy="52" r="40" class="fl-sun"/><text x="360" y="60" text-anchor="middle" class="fl-ico">☀️</text><text x="420" y="44" class="fl-lbl">PV</text><text x="420" y="70" class="fl-val" data-k="fl-pv">–</text></g>
        <g class="fl-node"><rect x="40" y="120" width="110" height="80" rx="18" class="fl-box"/><text x="95" y="157" text-anchor="middle" class="fl-ico">🏠</text><text x="95" y="188" text-anchor="middle" class="fl-val sm" data-k="fl-haus">–</text><text x="95" y="226" text-anchor="middle" class="fl-lbl">Haus</text></g>
        <g class="fl-node"><rect x="270" y="222" width="180" height="92" rx="20" class="fl-box miner"/><text x="300" y="258" class="fl-lbl">⛏️ Miner</text><text x="300" y="292" class="fl-val big" data-k="fl-miner">–</text><text x="440" y="258" text-anchor="end" class="fl-lbl sm" data-k="fl-hash"></text></g>
        <g class="fl-node"><rect x="570" y="120" width="110" height="80" rx="18" class="fl-box"/><text x="625" y="157" text-anchor="middle" class="fl-ico">⚡</text><text x="625" y="188" text-anchor="middle" class="fl-val sm" data-k="fl-netz">–</text><text x="625" y="226" text-anchor="middle" class="fl-lbl" data-k="fl-netz-l">Netz</text></g>
        <g class="fl-node fl-akku"><rect x="560" y="22" width="110" height="64" rx="16" class="fl-box"/><text x="590" y="62" text-anchor="middle" class="fl-ico">🔋</text><text x="640" y="61" text-anchor="middle" class="fl-val sm" data-k="fl-akku">–</text><text x="615" y="106" text-anchor="middle" class="fl-lbl sm" data-k="fl-akku-l">Akku</text></g>
      </svg>
    </section>
    <section class="card schema-card nur-heizung">
      <svg class="schema" viewBox="20 0 720 330" preserveAspectRatio="xMidYMid meet">
        <defs>
          <linearGradient id="tank" x1="0" y1="0" x2="0" y2="1">
            <stop id="g-top" offset="0%" stop-color="#e5534b"/>
            <stop id="g-bot" offset="100%" stop-color="#4a90e2"/>
          </linearGradient>
          <filter id="glow"><feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
        </defs>

        <!-- PV -->
        <g id="sun" transform="translate(140,52)">
          <circle r="20" class="sun-core"/>
          ${Array.from({ length: 8 }, (_, i) => `<line class="ray" x1="0" y1="-28" x2="0" y2="-36" transform="rotate(${i * 45})"/>`).join("")}
          <text x="34" y="6" class="lbl-big" data-k="s-pv">–</text>
          <text x="34" y="-14" class="lbl">PV-Überschuss</text>
        </g>
        <path d="M140,92 V140" class="wire"/>

        <!-- Miner -->
        <g id="miner-box">
          <rect x="40" y="140" width="200" height="150" rx="18" class="box"/>
          <text x="60" y="170" class="lbl" data-k="s-mlbl">ANTMINER</text>
          <text x="60" y="212" class="lbl-huge" data-k="s-leistung">–</text>
          <text x="60" y="240" class="lbl" data-k="s-hash">–</text>
          <g class="fan" transform="translate(205,258)"><circle r="16" class="fan-ring"/><path d="M0,-12 L4,0 L0,12 L-4,0Z M-12,0 L0,4 L12,0 L0,-4Z" class="fan-blade"/></g>
        </g>

        <!-- Leitungen -->
        <path id="pipe-hot" d="M240,175 H470" class="pipe"/>
        <path d="M240,175 H470" class="flowline"/>
        <path id="pipe-cold" d="M470,270 H240" class="pipe"/>
        <path d="M470,270 H240" class="flowline"/>
        <text x="300" y="163" class="lbl" data-k="s-heiss">–</text>
        <text x="300" y="255" class="lbl" data-k="s-kalt">–</text>
        <text x="410" y="163" class="lbl dim" data-k="s-spreiz"></text>
        <text x="355" y="205" text-anchor="middle" class="lbl-kw" data-k="s-kw"></text>

        <!-- Kühlerpumpe -->
        <g id="pump" transform="translate(395,270)">
          <circle r="17" class="pump-body"/>
          <g class="impeller"><path d="M0,-11 L3,0 L0,11 L-3,0Z M-11,0 L0,3 L11,0 L0,-3Z"/></g>
        </g>
        <text x="395" y="310" text-anchor="middle" class="lbl dim">Pumpe <tspan data-k="s-pumpe"></tspan></text>

        <!-- Warmwasser -->
        <defs><linearGradient id="wwg" x1="0" y1="0" x2="0" y2="1"><stop id="wwgt" offset="0%" stop-color="#e5534b"/><stop id="wwgb" offset="100%" stop-color="#f0a020"/></linearGradient></defs>
        <g id="ww-grp" class="ww-part">
          <path d="M610,110 H645" class="pipe thin"/>
          <rect x="645" y="50" width="80" height="130" rx="18" fill="url(#wwg)" class="tank ww-tank"/>
          <text x="685" y="38" text-anchor="middle" class="lbl dim">🚿 Warmwasser</text>
          <text x="685" y="122" text-anchor="middle" class="lbl on-tank" data-k="s-ww">–</text>
          <text x="685" y="205" text-anchor="middle" class="lbl small" data-k="s-ww-st"></text>
        </g>

        <!-- Notkühler -->
        <g id="cooler">
          <rect x="470" y="110" width="140" height="190" rx="18" class="cooler-box"/>
          ${Array.from({ length: 11 }, (_, i) => `<line x1="${484 + i * 11}" y1="122" x2="${484 + i * 11}" y2="288" class="fin"/>`).join("")}
          <g class="cfan" transform="translate(540,165)"><circle r="26" class="cfan-ring"/><path class="cfan-blade" d="M0,-20 L6,0 L0,20 L-6,0Z M-20,0 L0,6 L20,0 L0,-6Z"/></g>
          <g class="cfan" transform="translate(540,245)"><circle r="26" class="cfan-ring"/><path class="cfan-blade" d="M0,-20 L6,0 L0,20 L-6,0Z M-20,0 L0,6 L20,0 L0,-6Z"/></g>
          <text x="540" y="98" text-anchor="middle" class="lbl">❄ Notkühler</text>
          <text x="540" y="322" text-anchor="middle" class="lbl dim">Puffer abgetrennt</text>
        </g>

        <!-- Puffer -->
        <g class="tankgrp">
        <rect x="470" y="30" width="140" height="280" rx="28" fill="url(#tank)" class="tank"/>
        <rect x="470" y="30" width="140" height="280" rx="28" class="tank-glass"/>
        <text x="540" y="168" text-anchor="middle" class="lbl-huge on-tank" data-k="s-fill">–</text>
        <text x="540" y="192" text-anchor="middle" class="lbl on-tank" data-k="s-fill-lbl">Füllung</text>
        <text x="540" y="60" text-anchor="middle" class="lbl on-tank" data-k="s-oben">–</text>
        <text x="540" y="292" text-anchor="middle" class="lbl on-tank" data-k="s-unten">–</text>
        <text x="540" y="22" text-anchor="middle" class="lbl dim">Puffer 2 × 500 l</text>
        </g>

      </svg>
    </section>

    <section class="card control">
      <div class="ring-wrap">
        <svg viewBox="0 0 180 180" class="ring">
          <circle cx="90" cy="90" r="70" class="ring-bg" stroke-dasharray="${(2 * Math.PI * 70 * 0.75).toFixed(1)} 999" transform="rotate(135 90 90)"/>
          <circle id="ring-val" cx="90" cy="90" r="70" class="ring-fg" stroke-dasharray="0 999" transform="rotate(135 90 90)"/>
          <circle id="ring-target" r="6" class="ring-target"/>
          <text x="90" y="92" text-anchor="middle" class="ring-num" data-k="ring-w">–</text>
          <text x="90" y="114" text-anchor="middle" class="ring-unit">Watt</text>
          <text x="90" y="150" text-anchor="middle" class="ring-unit" data-k="ring-ziel">–</text>
        </svg>
      </div>
      <div class="bedarf nur-heizung" data-k="bedarf">–</div>
      <div class="seg-group two" data-k="steu">
        <button class="seg" data-steu="Automatik"><span>🤖</span>Automatik</button>
        <button class="seg" data-steu="Hand"><span>✋</span>Hand</button>
      </div>
      <div class="hand" data-k="hand">
        <div class="hand-row">
          <button class="big go" data-k="h-start">▶ Starten</button>
          <button class="big halt" data-k="h-stop">■ Stoppen</button>
        </div>
        <div class="setting" data-role="hand_watt">
          <div class="setting-head"><span>Leistung im Handbetrieb</span><b data-v="hand_watt">–</b></div>
          <input type="range" data-r="hand_watt">
        </div>
      </div>
      <div class="phase" data-k="phase"></div>
      <div class="leise-chip" data-k="leise-chip" hidden>🌙 Leise-Modus</div>
      <div class="vorheiz nur-heizung" data-k="vorheiz"></div>
      <div class="seg-group two nur-heizung" data-k="betrieb">
        <button class="seg" data-betrieb="Puffer"><span>🛢️</span>Puffer</button>
        <button class="seg" data-betrieb="Kühler"><span>❄️</span>Kühler</button>
      </div>
      <div class="seg-group nur-heizung" data-k="modes"></div>
    </section>
  </div>

  <div class="kpis nur-miner">
    <div class="kpi"><span>Leistung</span><b data-k="k-leistung">–</b></div>
    <div class="kpi"><span>PV-Überschuss</span><b data-k="k-pv">–</b></div>
    <div class="kpi"><span>Hashrate</span><b data-k="k-hash">–</b></div>
    <div class="kpi"><span>Effizienz</span><b data-k="k-eff">–</b></div>
    <div class="kpi nur-heizung"><span>Spreizung</span><b data-k="k-spreiz">–</b></div>
    <div class="kpi nur-ueb"><span>Mining je kWh</span><b data-k="k-mct">–</b></div>
  </div>

  <section class="card heat nur-ueb">
    <div class="heat-stat"><span>Mining bringt je kWh</span><b data-k="ub-mct">–</b><small data-k="ub-mct-src"></small></div>
    <div class="heat-stat"><span>Einspeisevergütung</span><b data-k="ub-eins">–</b><small data-k="ub-eins-src"></small></div>
    <div class="heat-stat"><span>PV → Miner</span><b data-k="ub-pv">–</b><small data-k="ub-pv-src"></small></div>
    <div class="heat-stat"><span>Sonnenstrom-Anteil</span><b data-k="ub-quote">–</b><small data-k="ub-quote-src"></small></div>
    <div class="heat-stat"><span>Mehrerlös diesen Monat</span><b data-k="ub-mehr">–</b><small>ggü. Einspeisung, nach Netzstrom</small></div>
  </section>

  <section class="card heat nur-heizung nur-miner">
    <div class="heat-stat"><span data-k="w-in-lbl">In den Puffer</span><b data-k="w-in">–</b><small data-k="w-in-src"></small></div>
    <div class="heat-stat"><span>Puffer netto</span><b data-k="w-net">–</b><small data-k="w-net-src"></small></div>
    <div class="heat-stat"><span>Voll in</span><b data-k="w-full">–</b><small data-k="w-full-src"></small></div>
    <div class="heat-stat"><span>Gespeichert</span><b data-k="w-stored">–</b><small data-k="w-stored-src"></small></div>
    <div class="heat-stat"><span>Reicht bis</span><b data-k="w-reicht">–</b><small data-k="w-reicht-src"></small></div>
  </section>

  <section class="card gewinn nur-miner">
    <div class="card-head"><h3>Gewinn pro Stunde</h3><span class="dim small" data-k="gw-kurs"></span></div>
    <div class="gw-stats">
      <div class="gw-stat"><span>Mining-Ertrag</span><b data-k="gw-ertrag">–</b><small data-k="gw-ertrag-src"></small></div>
      <div class="gw-stat"><span>Nach Netzstrom</span><b data-k="gw-gewinn">–</b><small data-k="gw-gewinn-src"></small></div>
      <div class="gw-stat"><span>Heute Ertrag</span><b data-k="gw-heute-e">–</b><small>seit 0 Uhr</small></div>
      <div class="gw-stat"><span>Heute nach Netzstrom</span><b data-k="gw-heute-g">–</b><small>PV-Überschuss zählt kostenlos</small></div>
    </div>
    <div class="gw-chart" data-k="gw-chart"></div>
    <div class="gw-legend"><span><i class="e"></i>Ertrag</span><span><i class="g"></i>nach Netzstrom</span><span class="dim">je Stunde · letzte 24 h</span></div>
  </section>

  ${WOCHE_HTML}
  <section class="card fahrplan-mini nur-miner">
    <div class="card-head"><h3>Fahrplan · heute &amp; morgen</h3><span class="badge" data-k="fpo-badge">–</span><button class="primary small" data-k="fpo-open">📅 Fahrplan öffnen</button></div>
    <div class="fp-sum" data-k="fpo-sum"><p class="dim">Wird gerechnet …</p></div>
  </section>

  <div class="grid two">
    <section class="card nur-heizung">
      <div class="card-head">
        <h3>Bilanz</h3>
        <div class="tabs"><button data-tab="today">Heute</button><button data-tab="month">Monat</button><button data-tab="year">12 Monate</button></div>
        <button class="gear" data-k="bz-gear" title="Preise und Anlage">⚙</button>
      </div>
      <div data-k="bz-body"></div>
    </section>
    <section class="card">
      <h3>Zeitleiste · 24 h</h3>
      <div class="events" data-k="events"><p class="dim">Wird geladen …</p></div>
    </section>
  </div>

  <div class="grid two">
    <section class="card">
      <h3>PV-Prognose</h3>
      <div data-k="prog"></div>
    </section>
    <section class="card nur-miner">
      <div class="card-head"><h3>Miner-Gesundheit</h3><span class="badge" data-k="health-badge">–</span></div>
      <div class="health" data-k="health"></div>
      <div class="wartung">
        <div class="wartung-head"><span>Wartung</span><span class="dim" data-k="wartung-txt"></span></div>
        <div class="bar"><div data-k="wartung-bar"></div></div>
        <button class="ghost small" data-k="wartung-btn">Wartung erledigt</button>
      </div>
    </section>
  </div>

  <div class="grid two">
    <section class="card">
      <div class="card-head"><h3>Leistung</h3><div class="tabs" data-k="range"><button data-range="24h">24 h</button><button data-range="7d">7 Tage</button><button data-range="30d">30 Tage</button></div></div>
      <div class="chart" data-k="chart-power"><svg class="chart-svg" viewBox="0 0 600 220"></svg><div class="legend"></div><div class="tip"></div></div>
    </section>
    <section class="card nur-wasser">
      <h3>Temperaturen · <span data-k="range-lbl">24 h</span></h3>
      <div class="chart" data-k="chart-temp"><svg class="chart-svg" viewBox="0 0 600 220"></svg><div class="legend"></div><div class="tip"></div></div>
    </section>
  </div>

  </div>

  <!-- ===================== FAHRPLAN ===================== -->
  <div class="view" data-view="fahrplan">
${EP_HTML}
    <section class="card fs-card nur-miner">
      <div class="card-head"><h3>Fahrplan-Steuerung</h3><span class="badge" data-k="fs-badge">–</span></div>
      <div class="seg-group five" data-k="fs-seg">
        <button class="seg" data-fs="regelung"><span>⚙️</span>Regelung</button>
        <button class="seg" data-fs="pv"><span>☀️</span>PV</button>
        <button class="seg" data-fs="boerse"><span>💶</span>Strombörse</button>
        <button class="seg nur-heizung" data-fs="waerme"><span>🔥</span>Wärmebedarf</button>
        <button class="seg" data-fs="manuell"><span>✋</span>Manuell</button>
      </div>
      <p class="dim" data-k="fs-txt"></p>
      <div class="fs-soll" data-k="fs-soll" hidden>
        <div class="lo-form fs-grid">
          <label>Puffer oben tagsüber<span class="u"><input type="number" min="20" max="80" step="1" data-k="fs-tag"> °C</span></label>
          <label>Puffer oben nachts<span class="u"><input type="number" min="20" max="80" step="1" data-k="fs-nacht"> °C</span></label>
          <label>Tag von<span class="u"><input type="number" min="0" max="23" step="1" data-k="fs-von"> Uhr</span></label>
          <label>Tag bis<span class="u"><input type="number" min="0" max="24" step="1" data-k="fs-bis"> Uhr</span></label>
          <label>Hysterese<span class="u"><input type="number" min="1" max="15" step="1" data-k="fs-hyst"> K</span></label>
        </div>
      </div>
      <div class="fs-man" data-k="fs-man" hidden>
        <div data-k="fs-rows"></div>
        <div class="fs-man-foot">
          <button class="ghost small" data-k="fs-add">+ Zeitfenster</button>
          <label>Außerhalb der Zeitfenster<select data-k="fs-aussen"><option value="regelung">normale Regelung</option><option value="pv">nur PV-Überschuss</option><option value="aus">Miner aus</option></select></label>
        </div>
        <p class="dim small">„Miner an“ läuft mit der eingetragenen Leistung (leer = Höchstleistung) – auch mit Netzstrom. „Puffer auf Temperatur“ lädt, bis Puffer unten das Soll erreicht, und lädt nach, wenn Puffer oben um die Hysterese darunter fällt. Fenster über Mitternacht (z. B. 22:00–06:00) zählen ab dem Start-Tag.</p>
      </div>
      <div class="ed-actions static"><button class="primary" data-k="fs-save">Übernehmen</button><span class="dim small" data-k="fs-dirty" hidden>nicht gespeichert</span><span class="ed-msg" data-k="fs-msg"></span></div>
      <p class="fs-jetzt" data-k="fs-jetzt"></p>
      <p class="bad-line" data-k="fs-hand" hidden>Die Steuerung steht auf Hand – der Fahrplan greift nur in Automatik. <button class="primary small" data-k="fs-auto">Automatik einschalten</button></p>
      <p class="dim small">Sicherheit geht immer vor: Notaus, Wasser-Höchsttemperatur, Pumpenüberwachung, Kamin-Stopp und Netzbezug-Grenze gelten in jeder Strategie.</p>
    </section>
  <section class="card fahrplan nur-miner">
    <div class="card-head"><h3>Fahrplan · heute &amp; morgen</h3><span class="badge" data-k="fp-badge">–</span><button class="ghost small" data-k="fp-neu" title="Neu rechnen">↻</button></div>
    <div class="fp-sum" data-k="fp-sum"></div>
    <div class="fp-chart" data-k="fp-chart"><p class="dim">Wird gerechnet …</p></div>
    <div class="gw-legend"><span><i class="e"></i>Miner aus PV</span><span><i class="fp-n"></i>Miner aus dem Netz</span><span><i class="fp-pv"></i>PV erwartet</span><span class="nur-heizung"><i class="fp-t"></i>Puffer oben</span><span class="nur-heizung"><i class="fp-s"></i>Soll</span><span data-k="fp-leg-p" hidden><i class="fp-pb"></i>Strompreis · <i class="fp-pg"></i>günstig · <i class="fp-pr"></i>teuer</span></div>
    <p class="dim small" data-k="fp-note"></p>
  </section>

    <div class="grid two">
      <section class="card">
        <div class="card-head"><h3>Strompreis</h3><span class="badge" data-k="fp-pr-badge">–</span></div>
        <div data-k="fp-preis"></div>
      </section>
      <section class="card nur-heizung nur-miner" data-k="dy-card">
        <h3>Preisgrenzen (Strategie Regelung)</h3>
        <div class="lo-form fp-form">
          <label class="chk wide"><input type="checkbox" data-k="dy-an"> Miner nach Strompreis steuern (Automatik)</label>
          <label>Günstig unter<span class="u"><input type="number" min="0" step="0.5" data-k="dy-billig"> ct/kWh</span></label>
          <label>oder die günstigsten<span class="u"><input type="number" min="0" max="24" step="1" data-k="dy-n"> Stunden/Tag</span></label>
          <label>Teuer ab<span class="u"><input type="number" min="0" step="0.5" data-k="dy-teuer"> ct/kWh</span></label>
          <div class="lo-save"><button class="primary small" data-k="dy-save">Speichern</button><span class="ed-msg" data-k="dy-msg"></span></div>
        </div>
        <p class="dim small">In der Strategie „Strombörse“ gilt nur „Günstig unter“: darunter wird immer geladen. <b>Günstig:</b> Der Miner lädt den Puffer mit Netzstrom bis kurz unter die Abschalttemperatur – auch wenn er noch nicht kalt ist. <b>Teuer:</b> kein Netzstrom, nur PV-Überschuss; der Wärmevorrang pausiert (Kamin und Kessel bleiben die Reserve). 0 = aus. Alle Sicherheitsgrenzen, Kamin-Stopp und Netzbezug-Grenze gelten weiter.</p>
      </section>
    </div>
    <section class="card hk-card">
      <div class="card-head"><h3>🌡️ Was kostet die Wärme gerade?</h3><span class="badge" data-k="hk-badge">–</span></div>
      <div data-k="hk-body"><p class="dim small">wird berechnet …</p></div>
    </section>
    <div class="grid two">
      <section class="card nur-miner">
        <div class="card-head"><h3>Lohnt sich das?</h3><span class="badge" data-k="rt-badge">–</span></div>
        <div data-k="rt-body"></div>
        <div class="ed-actions static"><label class="chk"><input type="checkbox" data-k="rt-an"> Netzstrom nur nutzen, wenn es sich lohnt</label><button class="primary small" data-k="rt-save">Speichern</button><span class="ed-msg" data-k="rt-msg"></span></div>
        <p class="dim small nur-ueb">Eingeschaltet: Ist der Strompreis niedriger als der Bitcoin-Ertrag je kWh, minen die Miner auch mit Netzstrom (z. B. bei negativen Börsenpreisen).</p>
        <p class="dim small nur-heizung">Eingeschaltet: Über der Grenze „mit Wärmebedarf“ nimmt der Miner keinen Netzstrom (Kessel bzw. Holz heizt dann günstiger); unter der Grenze „lohnt immer“ lädt er den Puffer auch ohne Wärmebedarf. Gilt in den Strategien Regelung und Strombörse, mit festem und dynamischem Tarif.</p>
      </section>
      <section class="card nur-heizung">
        <div class="card-head"><h3>Wärmebedarf deines Hauses</h3><span class="badge" data-k="hw-badge">–</span></div>
        <div data-k="hw-body"></div>
      </section>
    </div>
    <section class="card nur-miner">
      <h3>Stunde für Stunde</h3>
      <div class="fp-tab-wrap" data-k="fp-tab"></div>
    </section>
  </div>

  <!-- ===================== ANLAGE ===================== -->
  <div class="view" data-view="anlage">
    <div class="sel-row" data-k="a-toggles">
      <span class="dim" data-k="a-aus-txt"></span>
      <button data-k="a-aus-go">⚙️ Ausstattung ändern</button>
    </div>
    <section class="card schema-card">
      <svg class="schema anlage-svg" data-k="a-svg" viewBox="0 0 900 450" preserveAspectRatio="xMidYMid meet">
        <defs>
          <linearGradient id="p1g" x1="0" y1="0" x2="0" y2="1"><stop id="p1t" offset="0%" stop-color="#888"/><stop id="p1b" offset="100%" stop-color="#888"/></linearGradient>
          <linearGradient id="p2g" x1="0" y1="0" x2="0" y2="1"><stop id="p2t" offset="0%" stop-color="#888"/><stop id="p2b" offset="100%" stop-color="#888"/></linearGradient>
        </defs>
        <!-- Leitungen -->
        <g class="circ kamin-part" data-circ="kamin">
          <path id="a-k-hot" d="M210,80 H300" class="pipe"/><path d="M210,80 H300" class="flowline"/>
          <path id="a-k-cold" d="M300,160 H210" class="pipe"/><path d="M300,160 H210" class="flowline"/>
        </g>
        <g class="circ" data-circ="miner">
          <path id="a-m-hot" d="M170,300 H225" class="pipe"/><path d="M170,300 H225" class="flowline"/>
          <path id="a-m-cold" d="M225,395 H170" class="pipe"/><path d="M225,395 H170" class="flowline"/>
          <path d="M225,300 H255" class="pipe nowt-part" data-k="a-m-hot-br"/><path d="M225,300 H255" class="flowline nowt-part"/>
          <path d="M255,395 H225" class="pipe nowt-part" data-k="a-m-cold-br"/><path d="M255,395 H225" class="flowline nowt-part"/>
        </g>
        <g class="circ" data-circ="wt">
          <path id="a-wt-hot" d="M255,300 H300" class="pipe"/><path d="M255,300 H300" class="flowline"/>
          <path id="a-wt-cold" d="M300,395 H255" class="pipe"/><path d="M300,395 H255" class="flowline"/>
        </g>
        <path d="M410,90 H450 M410,390 H450" class="pipe thin"/>
        <g class="circ oel-part" data-circ="puffer-oel">
          <path id="a-p-oel" d="M560,75 H640" class="pipe"/><path d="M560,75 H640" class="flowline"/>
        </g>
        <g class="circ oel-part" data-circ="heiz">
          <path id="a-oel-rad" d="M780,90 H845 V120" class="pipe"/><path d="M780,90 H845 V120" class="flowline"/>
          <path id="a-rad-v" d="M845,330 V380 H710 V345" class="pipe"/><path d="M845,330 V380 H710 V345" class="flowline"/>
        </g>
        <g class="circ oel-part" data-circ="v-puffer">
          <path id="a-v-p" d="M695,330 H600 V400 H560" class="pipe"/><path d="M695,330 H600 V400 H560" class="flowline"/>
        </g>
        <g class="circ oel-part" data-circ="v-oel">
          <path id="a-v-oel" d="M710,315 V160" class="pipe"/><path d="M710,315 V160" class="flowline"/>
        </g>
        <!-- Kamin -->
        <g id="a-kamin" class="dev kamin-part">
          <rect x="40" y="40" width="170" height="150" rx="18" class="box"/>
          <text x="58" y="68" class="lbl">🔥 Kamin</text>
          <text x="58" y="112" class="lbl-huge" data-k="a-k-temp">–</text>
          <text x="58" y="140" class="lbl dim" data-k="a-k-sub"></text>
          <text x="58" y="172" class="lbl dim" data-k="a-k-pumpe"></text>
        </g>
        <text x="255" y="70" text-anchor="middle" class="lbl small kamin-part" data-k="a-k-hot-t"></text>
        <text x="255" y="182" text-anchor="middle" class="lbl small kamin-part" data-k="a-k-cold-t"></text>
        <!-- Miner -->
        <g id="a-miner" class="dev">
          <rect x="20" y="260" width="150" height="160" rx="18" class="box"/>
          <text x="34" y="288" class="lbl">⛏️ Miner</text>
          <text x="34" y="332" class="lbl-huge" data-k="a-m-w">–</text>
          <text x="34" y="360" class="lbl dim" data-k="a-m-sub"></text>
          <text x="34" y="392" class="lbl dim" data-k="a-m-mode"></text>
        </g>
        <!-- Wärmetauscher zwischen Miner und Puffer -->
        <g class="wt-part" data-k="a-wt">
          <rect x="225" y="282" width="30" height="132" rx="8" class="box wt-box"/>
          <path d="M231,296 L249,310 L231,324 L249,338 L231,352 L249,366 L231,380 L249,394" class="wt-zz"/>
          <text x="240" y="432" text-anchor="middle" class="lbl small dim">WT</text>
        </g>
        <text x="197" y="290" text-anchor="middle" class="lbl small" data-k="a-m-hot-t"></text>
        <text x="197" y="417" text-anchor="middle" class="lbl small" data-k="a-m-cold-t"></text>
        <text x="278" y="290" text-anchor="middle" class="lbl small wt-part" style="font-size:11px" data-k="a-wt-hot-t"></text>
        <text x="278" y="417" text-anchor="middle" class="lbl small wt-part" style="font-size:11px" data-k="a-wt-cold-t"></text>
        <!-- Puffer -->
        <rect x="300" y="40" width="110" height="390" rx="26" fill="url(#p2g)" class="tank"/>
        <rect x="450" y="40" width="110" height="390" rx="26" fill="url(#p1g)" class="tank" data-k="a-p1-rect"/>
        <text x="355" y="30" text-anchor="middle" class="lbl dim">Puffer 2</text>
        <text x="505" y="30" text-anchor="middle" class="lbl dim">Puffer 1</text>
        <text x="355" y="70" text-anchor="middle" class="lbl on-tank" data-k="a-p2-o">–</text>
        <text x="355" y="238" text-anchor="middle" class="lbl-big on-tank" data-k="a-p2-f">–</text>
        <text x="355" y="262" text-anchor="middle" class="lbl on-tank" style="font-size:12px" data-k="a-p2-flbl"></text>
        <text x="355" y="415" text-anchor="middle" class="lbl on-tank" data-k="a-p2-u">–</text>
        <text x="505" y="70" text-anchor="middle" class="lbl on-tank" data-k="a-p1-o">–</text>
        <text x="505" y="238" text-anchor="middle" class="lbl-big on-tank" data-k="a-p1-f">–</text>
        <text x="505" y="262" text-anchor="middle" class="lbl on-tank" style="font-size:12px" data-k="a-p1-flbl"></text>
        <text x="505" y="415" text-anchor="middle" class="lbl on-tank" data-k="a-p1-u">–</text>
        <text x="430" y="445" text-anchor="middle" class="lbl small dim">parallel</text>
        <!-- Wärmepumpe (eigene Einheit am Puffer) -->
        <g data-k="a-wp-g">
        <g class="circ wp-part" data-circ="wp">
          <path id="a-wp-hot" d="M480,476 V430" class="pipe"/><path d="M480,476 V430" class="flowline"/>
          <path id="a-wp-cold" d="M535,430 V476" class="pipe"/><path d="M535,430 V476" class="flowline"/>
        </g>
        <g id="a-wp" class="dev wp-part">
          <rect x="390" y="476" width="250" height="78" rx="16" class="box"/>
          <text x="406" y="498" class="lbl">♨️ Wärmepumpe</text>
          <text x="406" y="526" class="lbl-big" data-k="a-wp-st">–</text>
          <text x="406" y="546" class="lbl small dim" data-k="a-wp-sub"></text>
        </g>
        <text x="474" y="462" text-anchor="end" class="lbl small wp-part" data-k="a-wp-vl"></text>
        <text x="541" y="462" class="lbl small wp-part" data-k="a-wp-rl"></text>
        </g>
        <g class="ww-part" data-k="a-ww">
          <defs><linearGradient id="awwg" x1="0" y1="0" x2="0" y2="1"><stop id="awwgt" offset="0%" stop-color="#e5534b"/><stop id="awwgb" offset="100%" stop-color="#f0a020"/></linearGradient></defs>
          <path d="M560,235 H580" class="pipe thin"/>
          <rect x="580" y="185" width="56" height="100" rx="14" fill="url(#awwg)" class="tank ww-tank"/>
          <text x="608" y="177" text-anchor="middle" class="lbl small dim">🚿 WW</text>
          <text x="608" y="240" text-anchor="middle" class="lbl small on-tank" data-k="a-ww-t">–</text>
        </g>
        <!-- Öl -->
        <g id="a-oel" class="dev oel-part">
          <rect x="640" y="40" width="140" height="120" rx="18" class="box"/>
          <text x="656" y="66" class="lbl" data-k="a-kessel-lbl">🛢️ Öl</text>
          <text x="656" y="104" class="lbl-big" data-k="a-o-st">–</text>
          <text x="656" y="134" class="lbl dim" data-k="a-o-sub"></text>
        </g>
        <text x="600" y="66" text-anchor="middle" class="lbl small oel-part" data-k="a-o-vl"></text>
        <!-- Heizkörper -->
        <g id="a-rad" class="dev">
          <rect x="800" y="120" width="90" height="210" rx="14" class="box"/>
          ${Array.from({ length: 6 }, (_, i) => `<rect x="${812 + i * 12}" y="140" width="7" height="170" rx="3" class="rib"/>`).join("")}
          <text x="845" y="350" text-anchor="middle" class="lbl small dim">Heizkörper</text>
        </g>
        <g id="a-zirk" class="oel-part" transform="translate(812,90)"><circle r="13" class="pump-body"/><g class="impeller"><path d="M0,-9 L2.5,0 L0,9 L-2.5,0Z M-9,0 L0,2.5 L9,0 L0,-2.5Z"/></g></g>
        <text x="845" y="400" text-anchor="middle" class="lbl small oel-part" data-k="a-o-rl"></text>
        <!-- Ventil -->
        <g id="a-ventil" class="oel-part" transform="translate(710,330)"><path d="M-14,-10 L0,0 L-14,10Z" class="valve vport-a" data-aport="puffer"/><path d="M-10,14 L0,0 L10,14Z" class="valve vport-a auf" data-aport="aus"/><path d="M-10,-14 L0,0 L10,-14Z" class="valve vport-a" data-aport="kessel"/><circle r="4" class="valve-c"/></g>
        <text x="710" y="300" text-anchor="end" class="lbl small oel-part" data-k="a-v-txt" transform="translate(-14,0)"></text>
        <!-- Ohne Ölheizung: Puffer -> Umwälzpumpe -> Heizkörper -> Puffer -->
        <g class="noel-part">
          <g class="circ" data-circ="direkt-vl"><path id="a-d-vl" d="M560,75 H845 V120" class="pipe"/><path d="M560,75 H845 V120" class="flowline"/></g>
          <g class="circ" data-circ="direkt-rl"><path id="a-d-rl" d="M845,330 V400 H560" class="pipe"/><path d="M845,330 V400 H560" class="flowline"/></g>
          <g id="a-uwp" transform="translate(700,75)"><circle r="18" class="pump-body"/><g class="impeller"><path d="M0,-12 L3,0 L0,12 L-3,0Z M-12,0 L0,3 L12,0 L0,-3Z"/></g></g>
          <text x="700" y="118" text-anchor="middle" class="lbl small">Umwälzpumpe <tspan data-k="a-uwp-st"></tspan></text>
          <text x="615" y="62" text-anchor="middle" class="lbl small" data-k="a-d-vl-t"></text>
          <text x="700" y="422" text-anchor="middle" class="lbl small" data-k="a-d-rl-t"></text>
        </g>
        <text x="880" y="30" text-anchor="end" class="lbl" data-k="a-aussen"></text>
      </svg>
    </section>

    <div class="src-grid" data-k="a-sources"></div>

    <div class="grid two">
      <section class="card">
        <h3>Wärmepreis je kWh</h3>
        <div data-k="a-price"></div>
      </section>
      <section class="card">
        <h3>Heute erzeugt</h3>
        <div data-k="a-today"></div>
      </section>
    </div>

    <section class="card">
      <h3>Temperaturen Heizsystem · 24 h</h3>
      <div class="chart" data-k="a-chart"><svg class="chart-svg" viewBox="0 0 1200 260"></svg><div class="legend"></div><div class="tip"></div></div>
    </section>
    <section class="card">
      <h3>Gelernte Abkühlung des Puffers</h3>
      <div data-k="lern"></div>
    </section>
  </div>

${HAND_HTML}
${HAUS_HTML}
${HH_HTML}
${STRAT_HTML}
${ZENTRALE_HTML}
${HO_HTML}
${DSP_HTML}
${BOX_HTML}
${SP_HTML}
${EFZ_HTML}
${HEUTE_HTML}
${LOGBUCH_HTML}
${HAUSVERSTAND_HTML}
  <div class="view" data-view="oelwp"></div>

  <!-- ===================== MINING ===================== -->
${SOLAR_HTML.replace("<!--EM-->", EM_HTML).replace("<!--EXTRA-->", EXTRA_HTML)}

  <div class="view" data-view="mining">
    <div class="card-head page-head">
      <h3>Mining</h3>
      <div class="tabs" data-k="m-range"><button data-mrange="7d">7 Tage</button><button data-mrange="30d">30 Tage</button></div>
    </div>
    <div class="kpis" data-k="m-kpis"></div>
${ZIEL_HTML}
    <section class="card" data-k="m-all-card" hidden>
      <h3>Alle Miner</h3>
      <div class="table-wrap"><table class="btable" data-k="m-all"></table></div>
      <p class="dim small">Die Regelung verteilt die Gesamtleistung: so wenige Miner wie nötig, alle gleich stark. Diagramme und Hashboards unten zeigen Miner 1.</p>
    </section>
${KM_HTML}
${SPAR_HTML}
${ABZ_HTML}
    <div class="grid two">
      <section class="card"><h3>Hashrate</h3><div class="chart" data-k="m-chart-hash"><svg class="chart-svg" viewBox="0 0 600 220"></svg><div class="legend"></div><div class="tip"></div></div></section>
      <section class="card"><h3>Effizienz</h3><div class="chart" data-k="m-chart-eff"><svg class="chart-svg" viewBox="0 0 600 220"></svg><div class="legend"></div><div class="tip"></div></div></section>
    </div>
    <div class="grid two">
      <section class="card"><h3>Leistung</h3><div class="chart" data-k="m-chart-power"><svg class="chart-svg" viewBox="0 0 600 220"></svg><div class="legend"></div><div class="tip"></div></div></section>
      <section class="card"><h3>Temperaturen Hashboards</h3><div class="chart" data-k="m-chart-temp"><svg class="chart-svg" viewBox="0 0 600 220"></svg><div class="legend"></div><div class="tip"></div></div></section>
    </div>
    <section class="card">
      <div class="card-head"><h3>Effizienzkurve · Sweet Spot</h3><button class="ghost small" data-k="et-open">⏱ Effizienztest …</button></div>
      <div class="scatter" data-k="m-scatter"></div>
      <div class="prog-line" data-k="m-sweet"></div>
    </section>
    <section class="card">
      <h3>Hashboards im Detail</h3>
      <div class="table-wrap"><table class="btable" data-k="m-boards"></table></div>
      <div class="fans" data-k="m-fans"></div>
    </section>
  <div class="grid two">
    <section class="card">
      <h3>Hashboards</h3>
      <div class="boards" data-k="boards"></div>
      <div class="facts">
        <div><span>Ø Temperatur</span><b data-k="m-avg">–</b></div>
        <div><span>Kühlmittel</span><b data-k="m-fluid">–</b></div>
        <div><span>Aktive Chips</span><b data-k="m-chips">–</b></div>
        <div><span>Soll-Hashrate</span><b data-k="m-soll">–</b></div>
      </div>
    </section>
    <section class="card">
      <h3>Pool</h3>
      <div class="facts">
        <div class="wide"><span>Pool</span><b data-k="m-pool">–</b></div>
        <div><span>Shares ok / abgelehnt</span><b data-k="m-shares">–</b></div>
        <div><span>Quote</span><b data-k="m-reject">–</b></div>
        <div><span>Laufzeit</span><b data-k="m-uptime">–</b></div>
      </div>
    </section>
  </div>

  <div class="grid two">
    <section class="card">
      <div class="card-head"><h3>Pool-Vergleich</h3><span class="badge" data-k="pv-badge">–</span><button class="ghost small" data-k="pv-neu" title="Jetzt abrufen">↻</button></div>
      <div data-k="pv-body"><p class="dim">Wird geladen …</p></div>
    </section>
    <section class="card">
      <div class="card-head"><h3>Miner-Vergleich</h3></div>
      <div class="mv-form">
        <label>Modell<select data-k="mv-modell"></select></label>
        <label>Hashrate<span class="u"><input type="number" min="1" data-k="mv-ths"> TH/s</span></label>
        <label>Leistung<span class="u"><input type="number" min="100" step="10" data-k="mv-w"> W</span></label>
        <label>Kaufpreis<span class="u"><input type="number" min="0" step="50" data-k="mv-preis" placeholder="z. B. 4500"> €</span></label>
      </div>
      <div class="mv-body" data-k="mv-body"></div>
    </section>
  </div>

  </div>

  <!-- ===================== AUSWERTUNG ===================== -->
  <div class="view" data-view="auswertung">
${KB_HTML}
${ARCHIV_HTML}
    <section class="card nur-ueb">
      <div class="card-head"><h3>Überschuss-Mining · Bilanz</h3></div>
      <div data-k="ua-body"><p class="dim">Wird berechnet …</p></div>
    </section>
    <section class="card">
      <div class="card-head"><h3>Jahresbericht &amp; Steuer-Liste</h3></div>
      <div class="report-row">
        <select data-k="jb-jahr"></select>
        <button class="primary" data-k="jb-btn">📊 Jahresbericht als PDF</button>
        <button class="ghost" data-k="jb-share">📸 Jahres-Teilen-Bild</button>
        <button class="ghost" data-k="st-csv">🧾 Steuer-Liste (CSV)</button>
      </div>
      <p class="dim small">Die Steuer-Liste enthält jeden Tag mit sats, Tageskurs und Euro-Wert bei Zufluss – mit Braiins-Pool-Token die echten Gutschriften, sonst Schätzungen aus der Hashrate. Sie ist eine Aufstellung für dich oder deinen Steuerberater, keine Steuerberatung. Tageswerte werden ab Version 2.2 gespeichert.</p>
    </section>
    <section class="card amort nur-heizung">
      <div class="card-head"><h3>Amortisation</h3><span class="badge" data-k="am-badge">–</span></div>
      <div data-k="am-body"><p class="dim">Wird berechnet …</p></div>
    </section>
    <section class="card nur-heizung">
      <h3>Monate</h3>
      <div class="bars" data-k="au-bars"></div>
    </section>
    <section class="card nur-heizung">
      <h3>Heizperioden (Juli – Juni)</h3>
      <div class="table-wrap"><table class="btable" data-k="au-seasons"></table></div>
    </section>
    <section class="card nur-heizung">
      <h3>Bericht</h3>
      <div class="report-row">
        <select data-k="rep-month"></select>
        <button class="primary" data-k="rep-btn">📄 Bericht als PDF</button>
      </div>
      <p class="dim">Öffnet den Monatsbericht zum Drucken. Im Druckdialog „Als PDF speichern“ wählen.</p>
    </section>
  </div>

  <!-- ===================== EINSTELLUNGEN ===================== -->
  <div class="view" data-view="labor">
    <div class="grid two">
      <section class="card">
        <div class="card-head"><h3>Profil</h3><span class="badge" data-k="lb-prof-badge">–</span></div>
        <div class="seg-group four" data-k="lb-prof">
          <button class="seg" data-prof="Eco"><span>🌱</span>Eco</button>
          <button class="seg" data-prof="Normal"><span>⚖️</span>Normal</button>
          <button class="seg" data-prof="Turbo"><span>🚀</span>Turbo</button>
          <button class="seg" data-prof="Auto"><span>🤖</span>Auto</button>
        </div>
        <p class="dim small" data-k="lb-prof-txt"></p>
      </section>
      <section class="card">
        <div class="card-head"><h3>Wächter</h3><span class="badge" data-k="lb-wa-badge">–</span></div>
        <div data-k="lb-wa"></div>
      </section>
    </div>
    <section class="card">
      <div class="card-head"><h3>Miner direkt · Braiins</h3><span class="badge" data-k="lb-bx-badge">–</span></div>
      <div data-k="lb-bx"><p class="dim">Wird geladen …</p></div>
    </section>
    <section class="card">
      <div class="card-head"><h3>Effizienztest · Sweet Spot</h3><span class="badge" data-k="lb-et-badge">–</span><button class="primary small" data-k="lb-et-open">⏱ Test öffnen</button></div>
      <div data-k="lb-et"></div>
    </section>
    <section class="card">
      <div class="card-head"><h3>Hashboard-Wärmebild</h3><span class="badge" data-k="lb-hb-badge">–</span></div>
      <div class="hb-wrap" data-k="lb-hb"></div>
    </section>
    <section class="card lotto">
      <div class="card-head"><h3>Solo-Lotto</h3><span class="badge" data-k="lo-badge">–</span><span class="dim small" data-k="lb-lo-src"></span></div>
      <div data-k="lb-lo"></div>
      <div class="lo-ctl">
        <div class="lo-state" data-k="lo-state"></div>
        <div class="lo-btns"><button class="primary" data-k="lo-an">🎰 Auf Solo umstellen</button><button class="ghost" data-k="lo-aus">↩ Zurück zum normalen Pool</button><span class="ed-msg" data-k="lo-msg"></span></div>
        <details class="lo-set" data-k="lo-set"><summary>Solo-Pool &amp; Lotto-Tag einstellen</summary>
          <div class="lo-form">
            <label class="wide">Deine Bitcoin-Adresse (der Gewinn geht direkt dorthin)<input type="text" data-k="lo-adr" placeholder="bc1q…" spellcheck="false"></label>
            <label class="wide">Solo-Pool<input type="text" data-k="lo-pool" placeholder="stratum+tcp://solo.ckpool.org:3333" spellcheck="false"></label>
            <label>Worker-Name<input type="text" data-k="lo-worker" spellcheck="false"></label>
            <label>Lotto-Tag (automatisch)<select data-k="lo-tag"><option value="0">aus</option><option value="1">jeden Montag</option><option value="2">jeden Dienstag</option><option value="3">jeden Mittwoch</option><option value="4">jeden Donnerstag</option><option value="5">jeden Freitag</option><option value="6">jeden Samstag</option><option value="7">jeden Sonntag</option></select></label>
            <label>Passwort deiner normalen Pools<input type="text" data-k="lo-pw" spellcheck="false"></label>
            <div class="lo-save"><button class="primary small" data-k="lo-save">Speichern</button></div>
          </div>
          <p class="dim small">Beim Umstellen merkt sich die Heizung deine bisherigen Pools und stellt sie beim Zurückschalten wieder her. Die Braiins API gibt Pool-Passwörter nicht heraus – deshalb wird beim Zurückstellen das Passwort von oben benutzt (bei Braiins Pool und den meisten Pools egal, Standard „x“). Am Lotto-Tag schaltet die Heizung um 0 Uhr auf Solo und am nächsten Tag zurück. Geht nur mit der Verbindung „Braiins OS+ API“.</p>
        </details>
      </div>
    </section>
    <section class="card">
      <div class="card-head"><h3>Erfolge</h3><span class="badge" data-k="lb-er-badge">–</span></div>
      <div class="badges" data-k="lb-er"></div>
    </section>
    <div class="grid two">
      <section class="card"><h3>Rekorde</h3><div data-k="lb-re"></div></section>
      <section class="card"><div class="card-head"><h3>Gesamt seit Beginn</h3><button class="primary small" data-k="lb-share">📸 Teilen-Bild</button></div><div data-k="lb-ge"></div></section>
    </div>
  </div>

  <div class="view" data-view="settings">
  <div class="st-tabs" data-k="st-tabs"><button data-stab-btn="anlage">🏠 Anlage & Regelung</button><button data-stab-btn="sensoren">🔌 Sensoren & Miner</button><button data-stab-btn="werte">⚙️ Einstellungen</button><button data-stab-btn="check">🩺 Check, Sicherung & Hilfe</button></div>
  <section data-stab="anlage" class="card an-card">
    <div class="card-head"><h3>Anwendung</h3></div>
    <div class="seg-group two" data-k="an-seg">
      <button class="seg" data-an="heizung"><span>🔥</span>Heizung</button>
      <button class="seg" data-an="ueberschuss"><span>☀️</span>Überschuss-Mining</button>
    </div>
    <div class="seg-group two nur-ueb" data-k="kue-seg">
      <button class="seg" data-kue="hydro"><span>💧</span>Hydro (Wasserkreis mit Pumpen)</button>
      <button class="seg" data-kue="luft"><span>🌀</span>Luftgekühlt (keine Pumpen)</button>
    </div>
    <div class="aus" data-k="aus">
      <div class="aus-row nur-heizung"><span>Kamin / Holzofen</span><div class="chips"><button data-aus="kamin_aktiv" data-val="1">Ja</button><button data-aus="kamin_aktiv" data-val="0">Nein</button></div></div>
      <div class="aus-row nur-heizung"><span>Zusatzheizung (Kessel)</span><div class="chips"><button data-aus="kessel" data-val="keiner">Keine</button><button data-aus="kessel" data-val="oel">🛢️ Öl</button><button data-aus="kessel" data-val="gas">🔥 Gas</button><button data-aus="kessel" data-val="wp">♨️ Wärmepumpe</button><button data-aus="kessel" data-val="pellets">🪵 Pellets</button><button data-aus="kessel" data-val="fernwaerme">🏭 Fernwärme</button></div></div>
      <div class="aus-row nur-heizung"><span>Wärmepumpe lädt den Puffer</span><div class="chips"><button data-aus="wp_puffer" data-val="1">♨️ Ja</button><button data-aus="wp_puffer" data-val="0">Nein</button></div></div>
      <div class="aus-row nur-heizung"><span>Pufferspeicher</span><div class="chips"><button data-aus="hat_puffer" data-val="1">Ja</button><button data-aus="hat_puffer" data-val="0">Nein – direkt in den Heizkreis</button></div></div>
      <div class="aus-row nur-heizung"><span>Warmwasser über den Puffer</span><div class="chips"><button data-aus="ww_vorhanden" data-val="1">Ja</button><button data-aus="ww_vorhanden" data-val="0">Nein</button></div></div>
      <div class="aus-row"><span>PV-Anlage – Solar-Seite anzeigen</span><div class="chips"><button data-aus="solar_seite" data-val="1">Ja</button><button data-aus="solar_seite" data-val="0">Nein</button></div></div>
      <div class="aus-row"><span>Hausspeicher (Batterie)</span><div class="chips"><button data-aus="hat_speicher" data-val="1">Ja</button><button data-aus="hat_speicher" data-val="0">Nein</button></div></div>
    </div>
    <p class="dim small">Es werden nur die Sensoren, Einstellungen und Auswertungen angezeigt, die zu deiner Ausstattung passen.</p>
    <p class="dim small nur-heizung">Heizung: Der Miner heizt den Pufferspeicher – mit PV, Wärmevorrang und je nach Ausstattung Kamin, Öl-/Gaskessel und Warmwasser.</p>
    <p class="dim small nur-ueb">Überschuss-Mining: Die Miner nutzen nur, was deine PV sonst einspeisen würde – kein Puffer nötig. Hausspeicher zuerst, mehrere Miner werden gestuft, und auf Wunsch wird nur gemint, wenn Bitcoin je kWh mehr bringt als die Einspeisevergütung. Umschalten jederzeit möglich (z. B. Winter Heizung, Sommer Überschuss) – auch per Automation über <code>select.s21_heizung_anwendung</code>.</p>
  </section>

  <section data-stab="anlage" class="card" data-k="settings-card">
    <h3>Einstellungen · Regelung</h3>
    <div class="settings" data-k="settings"></div>
    <button class="ghost" data-k="defaults">Standardwerte setzen</button>
  </section>

  <section data-stab="werte" class="card">
    <h3>Einstellungen</h3>
    <div class="bz-modus"><span class="dim">Zeigen:</span><button class="ghost" data-k="bz-einfach">🙂 Wichtige</button><button class="ghost" data-k="bz-alle">🔧 Alle (Experte)</button><span class="dim small" data-k="bz-anzahl"></span></div>
    <div class="bz-fields" data-k="bz-fields"></div>
    <div class="vs-box" data-k="bz-vorschau" hidden></div>
    <div class="ed-actions static">
      <button class="primary" data-k="bz-save">Speichern</button>
      <button class="ghost" data-k="push-test">Testnachricht senden</button>
      <span class="ed-msg" data-k="bz-msg"></span>
    </div>
  </section>

  <section data-stab="sensoren" class="card">
    <div class="card-head"><h3>Miner verbinden</h3><span class="badge" data-k="dk-badge">–</span></div>
    <p class="dim">Die Seite verbindet sich direkt mit deinem Miner – dieselbe Technik wie hass-miner (pyasic), für Antminer (Bitmain, Braiins OS, VNish, LuxOS), WhatsMiner, Avalon (Nano/Mini/Q), IceRiver und weitere. Nach dem Verbinden werden Schalter, Leistungsziel, Hashrate, Temperaturen und Hashboards automatisch zugeordnet. hass-miner brauchst du danach nicht mehr.</p>
    <div data-k="dk-list"></div>
    <div class="dk-form">
      <label>Miner<span><select data-k="dk-nr"><option value="1">Miner 1</option><option value="2">Miner 2</option><option value="3">Miner 3</option><option value="4">Miner 4</option></select></span></label>
      <label>IP-Adresse<span><input type="text" data-k="dk-ip" placeholder="z. B. 192.168.1.50" spellcheck="false"></span></label>
      <label>Verbindung<span><select data-k="dk-art"><option value="pyasic">Automatisch (pyasic)</option><option value="braiins">Braiins OS+ API</option></select></span></label>
      <label>Benutzer<span><input type="text" data-k="dk-user" placeholder="Standard der Firmware" spellcheck="false" autocomplete="off"></span></label>
      <label>Passwort<span><input type="password" data-k="dk-pw" placeholder="Standard der Firmware" autocomplete="new-password"></span></label>
      <label>API-/RPC-Passwort<span><input type="password" data-k="dk-rpc" placeholder="nur WhatsMiner (Standard: admin)" autocomplete="new-password"></span></label>
    </div>
    <div class="ed-actions static">
      <button class="primary" data-k="dk-connect">Verbinden</button>
      <button class="ghost" data-k="dk-scan">Im Netzwerk suchen</button>
      <span class="ed-msg" data-k="dk-msg"></span>
    </div>
    <div data-k="dk-found"></div>
    <p class="dim small">Benutzer und Passwort nur ausfüllen, wenn du sie in der Weboberfläche des Miners geändert hast. Beim ersten Verbinden lädt Home Assistant die Bibliothek pyasic nach – das kann eine Minute dauern.</p>
  </section>

  <section data-stab="check" class="card">
    <h3>Hilfe &amp; Diagnose</h3>
    <div class="ed-actions static">
      <button class="primary" data-k="wz-open">🧭 Einrichtungs-Assistent</button>
      <button class="ghost" data-k="demo-open">🎬 Demo ansehen</button>
      <button class="ghost" data-k="diag-btn">🩺 Diagnose herunterladen</button>
      <label class="lang-sel">Sprache / Language <select data-k="lang-sel"><option value="de">Deutsch</option><option value="en">English</option><option value="fr">Français</option><option value="nl">Nederlands</option><option value="es">Español</option></select></label>
    </div>
    <p class="dim small">Bei Problemen die Diagnose-Datei mitschicken. Passwörter, Bitcoin-Adressen, IP-Adressen, Benutzernamen, E-Mails und Standort sind darin unkenntlich gemacht.</p>
  </section>

  <section data-stab="check" class="card">
    <div class="card-head"><h3>Fehlerprotokoll</h3><div class="chips"><button class="ghost" data-k="pk-neu">↻ Aktualisieren</button><button class="ghost" data-k="pk-leer">Leeren</button></div></div>
    <div data-k="pk-liste"><p class="dim">Lädt …</p></div>
    <p class="dim small">Die letzten 50 Warnungen und Fehler der Hauszentrale – ohne in die Home-Assistant-Logs zu müssen. Gleiche Meldungen werden zusammengefasst. Nach einem Neustart von Home Assistant beginnt die Liste neu.</p>
  </section>

  <section data-stab="check" class="card">
    <h3>📱 Eigene App &amp; Fernzugriff</h3>
    <p class="dim">Die Hauszentrale gibt es auch als eigene App – ohne die Oberfläche von Home Assistant. Einmal mit dem Home-Assistant-Zugang anmelden, dann „Zum Startbildschirm hinzufügen“. Familienmitglieder bekommen in Home Assistant einen eigenen Benutzer <b>ohne Admin-Rechte</b>: sie sehen alles, können aber nichts verstellen.</p>
    <div class="ed-actions static"><code data-k="app-url" style="padding:6px 10px;border-radius:8px;background:rgba(127,127,127,.12);user-select:all">…/hauszentrale</code><button class="ghost small" data-k="app-kopie">Adresse kopieren</button><a class="ghost small" data-k="app-oeffnen" target="_blank" rel="noopener" style="text-decoration:none">App öffnen ↗</a></div>
    <details style="margin-top:10px"><summary><b>Von unterwegs: Tailscale</b> (kostenlos, ohne Portfreigabe)</summary>
      <ol class="small" style="line-height:1.6">
        <li>In Home Assistant: Einstellungen › Add-ons › Add-on-Store › <b>Tailscale</b> installieren und starten, im Add-on auf „Web-UI öffnen“ und mit deinem Tailscale-Konto verbinden.</li>
        <li>Im Add-on unter Konfiguration <b>„share_homeassistant: serve“</b> (heißt je nach Version „Tailscale Serve“) einschalten – dann ist Home Assistant mit gültigem HTTPS-Zertifikat erreichbar. In der Tailscale-Verwaltung dafür einmal „MagicDNS“ und „HTTPS“ aktivieren.</li>
        <li>Auf dem Handy die Tailscale-App installieren und mit demselben Konto anmelden.</li>
        <li>Die App öffnen über <code>https://&lt;name-von-home-assistant&gt;.&lt;dein-tailnet&gt;.ts.net/hauszentrale</code> – Name und Tailnet stehen in der Tailscale-App. Mit HTTPS lässt sie sich als App installieren.</li>
      </ol>
      <p class="dim small">Ohne HTTPS (z. B. <code>http://192.168.…:8123/hauszentrale</code> zu Hause) läuft die App auch, lässt sich aber auf vielen Handys nur als Lesezeichen ablegen. Der Datenverkehr bleibt bei Tailscale verschlüsselt zwischen deinen Geräten – kein Dienst dazwischen sieht deine Werte.</p>
    </details>
  </section>
  <section data-stab="check" class="card">
    <div class="card-head"><h3>🎟️ Gäste-Links</h3></div>
    <p class="dim">Ein Link für Besuch – ohne Anmeldung, nur zum Anschauen: Ampel „Sonnenstrom“, warmes Wasser, Außentemperatur und – wenn du es einträgst – WLAN mit QR-Code. Läuft nach der gewählten Zeit von selbst ab.</p>
    <div class="ed-actions static"><input data-k="gl-name" placeholder="Name, z. B. Oma" style="width:140px"><input type="number" data-k="gl-tage" value="3" min="0.5" max="60" step="0.5" style="width:70px" title="Tage gültig"><span class="small">Tage</span><input data-k="gl-wlan" placeholder="WLAN-Name (optional)" style="width:150px"><input data-k="gl-pw" placeholder="WLAN-Passwort" style="width:140px"><button class="primary small" data-k="gl-neu">Link erstellen</button></div>
    <div data-k="gl-liste" style="margin-top:8px"></div>
  </section>
  <section data-stab="check" class="card">
    <div class="card-head"><h3>👁️ Nur beobachten</h3><button class="ghost sg-schalt" data-k="beob-btn">aus</button></div>
    <p class="dim">Die Hauszentrale rechnet und entscheidet wie immer, <b>schaltet aber nichts</b> – keine Miner, Pumpen, Wärmepumpe, Wallbox. Hier steht, was sie getan hätte. Ideal für die ersten Tage. Sicherheitsabschaltungen (Übertemperatur, Hausanschluss, §14a) gelten trotzdem.</p>
    <div data-k="beob-liste"></div>
  </section>

  <section data-stab="check" class="card">
    <h3>🔄 Statistiken zurücksetzen</h3>
    <p class="dim">Fängt bei null an: Auswertung, Zähler (kWh, Sats), Rekorde, Abzeichen, Rückblick, Bericht. Einstellungen und Sensor-Zuordnung bleiben.</p>
    <div class="ed-actions static"><button class="ghost danger" data-k="rs-open">Statistiken zurücksetzen …</button><span class="ed-msg" data-k="rs-msg"></span></div>
  </section>
  <section data-stab="check" class="card">
    <h3>🧹 Neu starten bei null</h3>
    <p class="dim">Für den echten Start: alle Einstellungen, Statistiken, Zähler, Verläufe und alles Gelernte der Hauszentrale werden gelöscht. <b>Die Sensor-Zuordnung bleibt.</b> Ab dem Moment zählt alles neu – keine alten Werte mehr. Vorher wird automatisch eine Sicherung angelegt.</p>
    <div class="ed-actions static"><button class="ghost danger" data-k="ns-open">Alles auf null …</button><span class="ed-msg" data-k="ns-msg"></span></div>
  </section>
  <div class="modal" data-k="ns-modal" hidden>
    <div class="modal-box">
      <h3>🧹 Wirklich alles auf null?</h3>
      <p class="small">Gelöscht werden: alle Einstellungen (Werkszustand), Grenzwerte, Statistiken, kWh-/Sats-Zähler, Rekorde, Rückblick, Energiefluss-Bilanz, Auto-/Speicher-Zähler, Wärmetauscher-Messungen, gelernte Abkühlung, Verbrauch, COP, PV-Korrektur.</p>
      <p class="small"><b>Bleibt:</b> die Zuordnung deiner Sensoren und Schalter.</p>
      <label class="chk"><input type="checkbox" data-k="ns-geraete" checked> Geräte behalten (Speicher, Wallbox, Wärmepumpe … mit Zugangsdaten)</label>
      <label class="chk"><input type="checkbox" data-k="ns-push" checked> Push-Dienst behalten</label>
      <label class="chk"><input type="checkbox" data-k="ns-verlauf" checked> Auch den Verlauf der Hauszentrale-Entitäten in Home Assistant löschen (Statistik-Grafiken beginnen heute) – deine eigenen Sensoren bleiben unberührt</label>
      <label class="chk"><input type="checkbox" data-k="ns-assi" checked> Danach den Einrichtungs-Assistenten öffnen</label>
      <p class="small">Zum Bestätigen <b>NULL</b> eintippen: <input type="text" data-k="ns-ok" style="width:90px" autocomplete="off"></p>
      <div class="ed-actions static"><button class="primary danger" data-k="ns-go">Alles auf null setzen</button><button class="ghost" data-k="ns-cancel">Abbrechen</button></div>
    </div>
  </div>
  <div class="modal" data-k="rs-modal" hidden>
    <div class="modal-box">
      <h3>Wirklich zurücksetzen?</h3>
      <label class="chk"><input type="checkbox" data-k="rs-stat" checked> <b>Statistiken &amp; Zähler</b> – Auswertung, kWh- und Sats-Zähler, Rekorde, Abzeichen, Rückblick, Monatsberichte, Profil-Vergleich</label>
      <label class="chk"><input type="checkbox" data-k="rs-lern"> <b>Auch Gelerntes</b> – Abkühlung des Puffers, Wärmebedarf des Hauses, COP der Wärmepumpe, Heizkurve, PV-Prognose-Korrektur, J/TH der Miner <span class="dim">(dauert danach wieder ein paar Tage, bis alles gelernt ist)</span></label>
      <p class="small">⚠️ Das lässt sich <b>nicht rückgängig</b> machen. Tipp: Vorher unter „Sicherung“ eine Datei herunterladen.</p>
      <div class="ed-actions static"><button class="primary danger" data-k="rs-go">Ja, endgültig zurücksetzen</button><button class="ghost" data-k="rs-cancel">Abbrechen</button></div>
    </div>
  </div>

  <section data-stab="check" class="card">
    <h3>Sicherung</h3>
    <p class="dim">Alle Einstellungen, Sensor-Zuordnungen, Grenzwerte und die gelernte Abkühlung als Datei speichern – und nach einer Neuinstallation oder auf einem zweiten System wieder einspielen.</p>
    <div class="ed-actions static">
      <label class="chk" style="width:auto"><input type="checkbox" data-k="bk-gelernt" checked> mit allem Gelernten (Verbrauch, Abkühlung, Zähler, Wärmetauscher …)</label>
      <label class="chk" style="width:auto"><input type="checkbox" data-k="bk-ohne"> ohne Passwörter (zum Weitergeben)</label>
      <button class="primary" data-k="bk-export">Sicherung herunterladen</button>
      <button class="ghost" data-k="bk-import">Sicherung einspielen …</button>
      <input type="file" accept="application/json,.json" data-k="bk-file" hidden>
      <span class="ed-msg" data-k="bk-msg"></span>
    </div>
    <div data-k="bk-auto"></div>
  </section>

  <section data-stab="check" class="card">
    <div class="card-head"><h3>Anlagen-Check</h3><button class="primary small" data-k="ck-run">🩺 Jetzt prüfen</button></div>
    <p class="dim">Prüft typische Einrichtungsfehler: fehlende oder offline Sensoren, falsche Einheiten, vertauschte Fühler, Vorzeichen am Netzsensor, Pumpe, Grenzwerte und Ausstattung.</p>
    <div data-k="ck-body"></div>
  </section>
${ESP_HTML}
${CHECK_HTML}

  <section data-stab="sensoren" class="card">
    <details data-k="ed-details" open>
      <summary data-k="ed-sum"><span>Sensoren zuordnen</span><span class="dim"> · </span><span data-k="ed-count">–</span></summary>
      <p class="dim">Entity-ID eintippen oder aus der Liste wählen. Rechts siehst du sofort den aktuellen Wert. Danach „Speichern“.</p>
      <div data-k="ed-auto"></div>
      <div data-k="editor"></div>
      <div class="ed-actions">
        <button class="primary" data-k="ed-save" disabled>Speichern</button>
        <button class="ghost" data-k="ed-autosearch">🔎 Automatisch suchen</button>
        <button class="ghost" data-k="ed-reset" disabled>Verwerfen</button>
        <span class="ed-msg" data-k="ed-msg"></span>
      </div>
    </details>
  </section>

  </div>

  <div class="foot">Hauszentrale v${PANEL_VERSION}</div>
</div>

<!-- ===================== EFFIZIENZTEST ===================== -->
<div class="modal" data-k="wz-modal" hidden>
  <div class="modal-box wz-box">
    <div class="card-head"><div class="wz-steps" data-k="wz-steps"></div><button class="ghost small" data-k="wz-close" title="Schließen">✕</button></div>
    <div data-k="wz-body"></div>
    <div class="ed-actions static wz-nav"><button class="ghost" data-k="wz-back">← Zurück</button><button class="primary" data-k="wz-next">Weiter →</button></div>
  </div>
</div>

${WARUM_HTML}

<div class="modal" data-k="neu-modal" hidden>
  <div class="modal-box">
    <div class="card-head"><h3 data-k="neu-titel">Was ist neu</h3><button class="ghost small" data-k="neu-close">✕</button></div>
    <div data-k="neu-body"></div>
    <div class="ed-actions static"><button class="primary" data-k="neu-ok">Alles klar</button><button class="ghost" data-k="neu-check">🩺 Anlagen-Check starten</button></div>
  </div>
</div>

<div class="modal" data-k="sh-modal" hidden>
  <div class="modal-box sh-box">
    <div class="card-head"><h3>Teilen-Bild</h3><div class="tabs" data-k="sh-tabs"><button data-sh="monat">Dieser Monat</button><button data-sh="vormonat">Letzter Monat</button><button data-sh="gesamt">Gesamt</button></div><button class="ghost small" data-k="sh-close">✕</button></div>
    <div class="sh-prev"><img data-k="sh-img" alt="Vorschau Teilen-Bild"></div>
    <p class="dim small" data-k="sh-note"></p>
    <div class="ed-actions static"><button class="primary" data-k="sh-share">📤 Teilen</button><button class="ghost" data-k="sh-dl">⬇ Herunterladen</button></div>
  </div>
</div>

<div class="modal" data-k="et-modal" hidden>
  <div class="modal-box">
    <div class="card-head"><h3>Effizienztest · Sweet Spot finden</h3><button class="ghost small" data-k="et-close">✕</button></div>
    <div data-k="et-body">
      <p class="dim">Der Miner läuft nacheinander verschiedene Leistungsstufen – erst aufwärts, dann abwärts. Jede Stufe schwingt zuerst ein (40 % der Zeit), danach wird alle 30 Sekunden gemessen. Pro Stufe zählt der Median. Effizienz = Leistung ÷ Hashrate (J/TH). Sweet Spot ist die Stufe mit der besten Effizienz; liegen Stufen innerhalb 1 % gleichauf, gewinnt die höhere Leistung.</p>
      <div class="et-form">
        <label>Von<span><input type="number" step="50" data-et="test_min_w"> W</span></label>
        <label>Bis<span><input type="number" step="50" data-et="test_max_w"> W</span></label>
        <label>Schritt<span><input type="number" step="50" data-et="test_schritt_w"> W</span></label>
        <label>Je Stufe<span><input type="number" step="1" data-et="test_minuten"> min</span></label>
        <label>Durchgänge<span><select data-et="test_durchgaenge"><option value="1">nur aufwärts</option><option value="2">auf- und abwärts</option></select></span></label>
      </div>
      <div class="et-dauer" data-k="et-dauer"></div>
      <p class="dim small">Der Puffer muss die Wärme aufnehmen können – am besten im Kühlerbetrieb oder bei kaltem Puffer starten. Notaus, Netzbezug-Grenze und „Puffer voll“ brechen den Test sicher ab. Während des Tests pausiert die Automatik.</p>
      <div class="ed-actions static">
        <button class="primary" data-k="et-start">Test starten</button>
        <button class="ghost" data-k="et-stop">Abbrechen</button>
        <span class="ed-msg" data-k="et-msg"></span>
      </div>
      <div class="et-prog" data-k="et-prog"></div>
      <div class="et-res" data-k="et-res"></div>
    </div>
  </div>
</div>

<!-- ===================== WANDANSICHT ===================== -->
<div class="kiosk" data-k="kiosk">
  <div class="k-top"><span class="k-clock" data-k="ki-clock">–</span><span class="k-status" data-k="ki-status">–</span></div>
  <div class="k-main">
    <svg class="k-tank" viewBox="0 0 200 360">
      <defs><linearGradient id="kg" x1="0" y1="0" x2="0" y2="1"><stop id="kgt" offset="0%" stop-color="#e5534b"/><stop id="kgb" offset="100%" stop-color="#4a90e2"/></linearGradient></defs>
      <rect x="10" y="10" width="180" height="340" rx="40" fill="url(#kg)"/>
      <text x="100" y="60" text-anchor="middle" class="k-t" data-k="ki-oben">–</text>
      <text x="100" y="195" text-anchor="middle" class="k-fill" data-k="ki-fill">–</text>
      <text x="100" y="330" text-anchor="middle" class="k-t" data-k="ki-unten">–</text>
    </svg>
    <div class="k-stats">
      <div><span>Miner</span><b data-k="ki-w">–</b></div>
      <div><span>In den Puffer</span><b data-k="ki-kw">–</b></div>
      <div><span>PV-Überschuss</span><b data-k="ki-pv">–</b></div>
      <div><span>Voll in</span><b data-k="ki-full">–</b></div>
    </div>
  </div>
  <div class="k-hint">Tippen zum Schließen</div>
</div>
`;

/* ---------- Stil ---------- */
const STYLE = `
:host(:not(.ueb)) .nur-ueb { display: none !important; }
:host(.ueb) .nur-heizung { display: none !important; }
:host(:not(.solar)) .nur-solar { display: none !important; }
${SOLAR_CSS}
${ENERGIE_CSS}
${HAND_CSS}
${HAUS_CSS}
${HH_CSS}
${STRAT_CSS}
${ZIEL_CSS}
${ZENTRALE_CSS}
${HO_CSS}
${DSP_CSS}
${BOX_CSS}
${EP_CSS}
${START_CSS}
${DX_CSS}
${SP_CSS}
${DESIGN_CSS}
${EFZ_CSS}
${HEUTE_CSS}
${LOGBUCH_CSS}
${HAUSVERSTAND_CSS}
${MEHR_CSS}
${BERICHTE_CSS}
${FLUSS_CSS}
.ef-card { margin-bottom: 16px; } .ef-card [data-k="ef-svg"] { max-width: 820px; margin: 0 auto; }
.nav button[hidden] { display: none !important; }
:host(.luft) .nur-wasser { display: none !important; }
.bz-tabs { display: flex; flex-wrap: wrap; gap: 6px; margin: 0 0 14px; }
.bz-tabs button, .st-tabs button { padding: 8px 14px; border-radius: 999px; border: 1px solid var(--divider-color, #ccc); background: transparent; color: var(--primary-text-color); font: inherit; font-size: 14px; cursor: pointer; }
.bz-tabs button.sel, .st-tabs button.sel { background: var(--s21-orange); border-color: var(--s21-orange); color: #fff; font-weight: 600; }
.bz-kat { display: grid; grid-template-columns: repeat(auto-fill, minmax(360px, 1fr)); gap: 14px; align-items: start; }
.bz-kat[hidden] { display: none; }
section[data-stab][hidden] { display: none !important; }
[hidden] { display: none !important; }
.bz-win { display: block; border: 1px solid var(--divider-color, rgba(127,127,127,.25)); border-radius: 14px; padding: 12px 14px; background: var(--secondary-background-color, rgba(127,127,127,.05)); }
.bz-win .bz-sec { margin: 0 0 10px; }
.bz-win-body { display: grid; gap: 10px; }
.bz-fields label > span { white-space: nowrap; flex-shrink: 0; display: flex; align-items: center; gap: 4px; }
.st-tabs { display: flex; flex-wrap: wrap; gap: 6px; margin: 0 0 14px; }
@media (max-width: 500px) { .bz-kat { grid-template-columns: 1fr; } }
.heat-stat b.verlust { color: #d84336; }
.flow-card { display: flex; align-items: center; justify-content: center; }
svg.flow { width: 100%; height: auto; max-height: 420px; }
.fl-line { stroke: var(--divider-color, rgba(127,127,127,.3)); stroke-width: 6; fill: none; stroke-linecap: round; }
.fl-line.on { stroke: var(--s21-orange); stroke-dasharray: 10 12; animation: fl 1.1s linear infinite; }
.fl-line.on.rev { animation-direction: reverse; stroke: #3b82f6; }
@keyframes fl { to { stroke-dashoffset: -22; } }
.fl-hub { fill: var(--s21-orange); }
.fl-sun { fill: rgba(250,204,21,.25); stroke: #facc15; stroke-width: 3; }
.fl-box { fill: var(--card-background-color, #fff); stroke: var(--divider-color, rgba(127,127,127,.35)); stroke-width: 2.5; }
.fl-box.miner { stroke: var(--s21-orange); stroke-width: 3; }
.fl-ico { font-size: 28px; }
.fl-lbl { font-size: 16px; fill: var(--secondary-text-color); font-weight: 600; } .fl-lbl.sm { font-size: 13px; }
.fl-val { font-size: 24px; font-weight: 800; fill: var(--primary-text-color); } .fl-val.sm { font-size: 17px; } .fl-val.big { font-size: 32px; }
.flow-card:not(.akku) .fl-akku { display: none; }
b.pos, td.pos { color: #2e7d32; } b.neg, td.neg { color: #d84336; }
.an-card .seg-group { margin-bottom: 10px; }
:host {
  --s21-orange: #f08a24;
  --s21-yellow: #f5c518;
  --s21-ok: #2fb76b;
  --s21-warn: #f0a020;
  --s21-alarm: #e5534b;
  --s21-radius: 20px;
  display: block;
  min-height: 100vh;
  background: var(--primary-background-color);
  color: var(--primary-text-color);
  font-family: var(--paper-font-body1_-_font-family, Roboto, system-ui, sans-serif);
}
* { box-sizing: border-box; }
.topbar {
  position: sticky; top: 0; z-index: 3; min-height: 56px;
  display: flex; align-items: center; gap: 12px;
  padding: 10px 20px;
  background: linear-gradient(120deg, #f08a24, #e5534b);
  color: #fff;
  box-shadow: 0 4px 20px rgba(0,0,0,.15);
}
.title { flex: 1; min-width: 0; }
input.vorgabe-fehlt { color: var(--secondary-text-color) !important; opacity: .55; border-color: var(--divider-color, #ccc) !important; }
.h1 { font-size: 22px; font-weight: 700; letter-spacing: .2px; }
.sub { font-size: 13px; opacity: .92; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.beob-bar { background: rgba(31,136,229,.12) !important; color: inherit; }
.modal { position: fixed; inset: 0; background: rgba(0,0,0,.45); display: flex; align-items: center; justify-content: center; z-index: 50; padding: 16px; }
.modal[hidden] { display: none; }
.modal-box { background: var(--card-background-color, #fff); border-radius: 16px; padding: 20px 22px; max-width: 520px; width: 100%; display: flex; flex-direction: column; gap: 12px; box-shadow: 0 10px 40px rgba(0,0,0,.3); }
.modal-box h3 { margin: 0; }
.modal-box label.chk { display: block; line-height: 1.4; }
button.danger { border-color: #c2554d; color: #c2554d; } button.primary.danger { background: #c2554d; color: #fff; }
.sg-schalt { padding: 3px 10px; font-size: 12px; border-radius: 999px; } .sg-schalt.on { background: #2e9d57; color: #fff; border-color: transparent; }
.bz-modus { display: flex; gap: 6px; align-items: center; margin-bottom: 10px; flex-wrap: wrap; font-size: 13px; }
.bz-modus button.sel { background: var(--primary-color, #f08a24); color: #fff; border-color: transparent; }
.dk-hinweis { color: var(--secondary-text-color); display: inline-block; max-width: 420px; white-space: normal; }
.pk { display: flex; flex-direction: column; gap: 6px; max-height: 420px; overflow: auto; }
.pk-e { padding: 6px 10px; border-radius: 8px; font-size: 13px; border-left: 4px solid #e5534b; background: rgba(229,83,75,.08); }
.pk-e.w { border-left-color: #d29922; background: rgba(210,153,34,.08); }
.pk-e .pk-z { font-variant-numeric: tabular-nums; color: var(--secondary-text-color); }
.pk-e .pill { display: inline; padding: 0 6px; font-size: 11px; background: rgba(127,127,127,.2); }
.pill { display: flex; align-items: center; gap: 8px; padding: 6px 14px; border-radius: 999px; background: rgba(255,255,255,.18); font-weight: 600; font-size: 14px; backdrop-filter: blur(6px); }
.pill .dot { width: 10px; height: 10px; border-radius: 50%; background: #ccc; }
.pill.ok .dot { background: #7dffb0; box-shadow: 0 0 10px #7dffb0; animation: pulse 2s infinite; }
.pill.warn .dot { background: #ffe08a; }
.pill.alarm { background: #fff; color: var(--s21-alarm); }
.pill.alarm .dot { background: var(--s21-alarm); animation: pulse .8s infinite; }
@keyframes pulse { 50% { opacity: .35; } }

.page { max-width: 1400px; margin: 0 auto; padding: 20px; display: flex; flex-direction: column; gap: 18px; }
.grid { display: grid; gap: 18px; }
.grid.top { grid-template-columns: minmax(0, 2.2fr) minmax(280px, 1fr); }
.grid.two { grid-template-columns: repeat(2, minmax(0, 1fr)); }
@media (max-width: 980px) { .grid.top, .grid.two { grid-template-columns: 1fr; } }

.card {
  background: var(--card-background-color, #fff);
  border-radius: var(--s21-radius);
  padding: 18px 20px;
  box-shadow: 0 1px 2px rgba(0,0,0,.06), 0 8px 24px rgba(0,0,0,.06);
  border: 1px solid var(--divider-color, rgba(0,0,0,.06));
}
h3 { margin: 0 0 12px; font-size: 15px; font-weight: 600; color: var(--secondary-text-color); text-transform: uppercase; letter-spacing: .6px; }
.dim { color: var(--secondary-text-color); fill: var(--secondary-text-color); }

.alarm { background: var(--s21-alarm); color: #fff; padding: 14px 18px; border-radius: 14px; font-weight: 600; margin-bottom: 10px; animation: pulse 2s infinite; }

/* Schema */
.schema-card { padding: 10px; }
svg.schema { width: 100%; height: auto; display: block; }
.lbl { font-size: 14px; fill: var(--primary-text-color); }
.lbl-big { font-size: 22px; font-weight: 700; fill: var(--primary-text-color); }
.lbl-huge { font-size: 34px; font-weight: 800; fill: var(--primary-text-color); }
.on-tank { fill: #fff; paint-order: stroke; stroke: rgba(0,0,0,.25); stroke-width: 3px; }
.on-tank.unter-min { fill: #bfe3ff; stroke: rgba(0,40,90,.55); }
.box { fill: var(--secondary-background-color, #f3f3f3); stroke: var(--divider-color, #ddd); stroke-width: 2; transition: all .4s; }
#miner-box.active .box { stroke: var(--s21-orange); filter: url(#glow); }
.fan-ring { fill: none; stroke: var(--secondary-text-color); stroke-width: 2; opacity: .5; }
.fan-blade { fill: var(--secondary-text-color); opacity: .6; transform-origin: 0 0; }
#miner-box.active .fan-blade { animation: spin 1s linear infinite; }
.pipe { fill: none; stroke-width: 12; stroke-linecap: round; stroke: #8a8f98; transition: stroke 1s; }
.pipe.heat { stroke: var(--divider-color, #ccc); stroke-width: 8; }
.flowline { fill: none; stroke: rgba(255,255,255,.75); stroke-width: 3; stroke-dasharray: 2 18; stroke-linecap: round; opacity: 0; }
svg.flow .flowline { opacity: 1; animation: flow 1s linear infinite; }
@keyframes flow { to { stroke-dashoffset: -20; } }
.pump-body { fill: var(--card-background-color, #fff); stroke: var(--secondary-text-color); stroke-width: 2.5; }
.impeller path { fill: var(--secondary-text-color); }
#pump.spin .impeller, #zirk.spin .impeller { animation: spin .9s linear infinite; }
#pump.spin .pump-body, #zirk.spin .pump-body { stroke: #4a90e2; }
#pump.dead .pump-body { stroke: var(--s21-alarm); stroke-dasharray: 4 3; }
@keyframes spin { to { transform: rotate(360deg); } }
.tank { transition: all 1s; }
.tank-glass { fill: url(#tank); fill-opacity: 0; stroke: rgba(0,0,0,.15); stroke-width: 2; }
.sun-core { fill: #c9c9c9; transition: fill .6s; }
.ray { stroke: #c9c9c9; stroke-width: 3; stroke-linecap: round; }
#sun.bright .sun-core { fill: var(--s21-yellow); filter: url(#glow); }
#sun.bright .ray { stroke: var(--s21-yellow); }
.wire { stroke: var(--divider-color, #ccc); stroke-width: 2; stroke-dasharray: 4 4; fill: none; }

/* Steuerung */
.control { display: flex; flex-direction: column; align-items: stretch; gap: 14px; }
.ring-wrap { display: flex; justify-content: center; }
.ring { width: 220px; max-width: 100%; }
.ring-bg { fill: none; stroke: var(--divider-color, #e5e5e5); stroke-width: 14; stroke-linecap: round; }
.ring-fg { fill: none; stroke: var(--s21-orange); stroke-width: 14; stroke-linecap: round; transition: stroke-dasharray 1s; }
.ring-target { fill: var(--card-background-color, #fff); stroke: var(--primary-text-color); stroke-width: 3; }
.ring-num { font-size: 36px; font-weight: 800; fill: var(--primary-text-color); }
.ring-unit { font-size: 13px; fill: var(--secondary-text-color); }
.bedarf { text-align: center; font-weight: 600; }
.toggles { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
button { font: inherit; cursor: pointer; }
.toggle {
  display: flex; align-items: center; gap: 10px; padding: 12px 14px; border-radius: 14px;
  border: 1px solid var(--divider-color, #ddd); background: var(--secondary-background-color, #f5f5f5); color: var(--primary-text-color);
  transition: all .25s; text-align: left; font-weight: 600; font-size: 14px;
}
.toggle .knob { flex: none; width: 34px; height: 20px; border-radius: 10px; background: #bbb; position: relative; transition: background .25s; }
.toggle .knob::after { content: ""; position: absolute; top: 2px; left: 2px; width: 16px; height: 16px; border-radius: 50%; background: #fff; transition: left .25s; }
.toggle.on { border-color: var(--s21-ok); }
.toggle.on .knob { background: var(--s21-ok); }
.toggle.on .knob::after { left: 16px; }
.seg-group { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; background: var(--secondary-background-color, #f2f2f2); padding: 5px; border-radius: 14px; }
.seg { border: none; background: transparent; color: var(--secondary-text-color); padding: 10px 6px; border-radius: 10px; font-size: 12px; font-weight: 600; display: flex; flex-direction: column; align-items: center; gap: 4px; transition: all .25s; }
.seg span { font-size: 18px; }
.seg.sel { background: var(--card-background-color, #fff); color: var(--primary-text-color); box-shadow: 0 2px 8px rgba(0,0,0,.12); }

/* Kennzahlen */
.kpis { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 12px; }
@media (max-width: 1100px) { .kpis { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
@media (max-width: 560px) { .kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
.kpi { background: var(--card-background-color, #fff); border-radius: 16px; padding: 14px 16px; border: 1px solid var(--divider-color, rgba(0,0,0,.06)); display: flex; flex-direction: column; gap: 4px; }
.kpi span { font-size: 12px; color: var(--secondary-text-color); text-transform: uppercase; letter-spacing: .5px; }
.kpi b { font-size: 22px; font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

/* Diagramme */
.chart { position: relative; }
.chart-svg { width: 100%; height: auto; display: block; touch-action: pan-y; }
line.gl { stroke: var(--divider-color, #e5e5e5); stroke-width: 1; }
.axis { font-size: 11px; fill: var(--secondary-text-color); }
.cursor { stroke: var(--secondary-text-color); stroke-width: 1; stroke-dasharray: 3 3; }
.legend { display: flex; flex-wrap: wrap; gap: 14px; font-size: 12px; color: var(--secondary-text-color); margin-top: 6px; }
.legend i, .tip i { display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: 5px; vertical-align: middle; }
.tip { display: none; position: absolute; top: 6px; width: 180px; pointer-events: none; background: var(--card-background-color, #fff); border: 1px solid var(--divider-color, #ddd); border-radius: 10px; padding: 8px 10px; font-size: 12px; box-shadow: 0 6px 20px rgba(0,0,0,.15); }
.tip-time { font-weight: 700; margin-bottom: 4px; }

/* Miner */
.boards { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 14px; }
.board { background: var(--secondary-background-color, #f5f5f5); border-radius: 14px; padding: 12px; }
.board-head { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 2px 6px; font-size: 13px; margin-bottom: 8px; }
.board-head b { white-space: nowrap; }
.bar { height: 8px; border-radius: 4px; background: var(--divider-color, #ddd); overflow: hidden; }
.bar div { height: 100%; border-radius: 4px; transition: width 1s; }
.board-foot { font-size: 20px; font-weight: 700; margin-top: 6px; }
.facts { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px 18px; }
.facts div { display: flex; flex-direction: column; gap: 2px; min-width: 0; }
.facts .wide { grid-column: 1 / -1; }
.facts span { font-size: 12px; color: var(--secondary-text-color); }
.facts b { font-size: 16px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }

/* Einstellungen */
.settings { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 16px 28px; margin-bottom: 14px; }
.setting-head { display: flex; justify-content: space-between; font-size: 14px; margin-bottom: 6px; }
.setting.missing { opacity: .4; pointer-events: none; }
input[type=range] { width: 100%; accent-color: var(--s21-orange); }
.ghost { border: 1px solid var(--divider-color, #ccc); background: transparent; color: var(--primary-text-color); padding: 8px 16px; border-radius: 10px; }

/* Wärme */
.lbl-kw { font-size: 18px; font-weight: 700; fill: var(--s21-orange); }
.heat { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 18px; background: linear-gradient(135deg, rgba(240,138,36,.12), rgba(229,83,75,.06)), var(--card-background-color, #fff); }
@media (max-width: 1100px) { .heat { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
@media (max-width: 700px) { .heat { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
.heat-stat { display: flex; flex-direction: column; gap: 4px; min-width: 0; }
.heat-stat span { font-size: 12px; color: var(--secondary-text-color); text-transform: uppercase; letter-spacing: .5px; }
.heat-stat b { font-size: 30px; font-weight: 800; white-space: nowrap; }
.heat-stat b.pos { color: var(--s21-ok); }
.heat-stat b.neg { color: #4a90e2; }
.heat-stat small { font-size: 12px; color: var(--secondary-text-color); }

/* Effizienztest-Fenster */
.modal { position: fixed; inset: 0; z-index: 50; background: rgba(0,0,0,.45); display: flex; align-items: flex-start; justify-content: center; padding: 40px 16px; overflow: auto; }
.modal[hidden] { display: none; }
.modal-box { width: min(760px, 100%); background: var(--card-background-color, #fff); color: var(--primary-text-color); border-radius: 20px; padding: 22px 24px; box-shadow: 0 30px 80px rgba(0,0,0,.35); }
.et-form { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 12px; margin: 14px 0; }
@media (max-width: 700px) { .et-form { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
.et-form label { display: flex; flex-direction: column; gap: 6px; font-size: 13px; color: var(--secondary-text-color); }
.et-form input, .et-form select { width: 100%; box-sizing: border-box; padding: 8px 10px; border-radius: 10px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: var(--primary-text-color); }
.et-form span { display: flex; align-items: center; gap: 6px; color: var(--primary-text-color); }
.et-dauer { margin-bottom: 6px; }
.et-bar { height: 10px; border-radius: 5px; background: var(--secondary-background-color, #eee); overflow: hidden; margin: 14px 0 8px; }
.et-bar > div { height: 100%; background: var(--s21-orange); }
.et-best { display: flex; flex-wrap: wrap; gap: 12px; align-items: center; margin: 16px 0 8px; font-size: 16px; }
.et-svg { width: 100%; height: auto; display: block; margin: 8px 0; }
.btable tr.best td { color: var(--s21-ok); font-weight: 700; }

/* Automatische Sensorsuche */
.auto-banner { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; padding: 12px 14px; margin: 8px 0 14px; border-radius: 12px; background: rgba(240,138,36,.12); border: 1px solid rgba(240,138,36,.45); }
.auto-banner span { flex: 1; min-width: 200px; }
input.sug { outline: 2px solid var(--s21-orange); outline-offset: -1px; }

/* Miner direkt verbinden */
.dk-form { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 12px; margin: 14px 0 6px; }
.dk-form label { display: flex; flex-direction: column; gap: 6px; font-size: 13px; color: var(--secondary-text-color); }
.dk-form input, .dk-form select { width: 100%; box-sizing: border-box; padding: 9px 10px; border-radius: 10px; border: 1px solid var(--divider-color, #ddd); background: var(--card-background-color, #fff); color: var(--primary-text-color); font-size: 14px; }
.dk-tab td, .dk-tab th { text-align: left; white-space: normal; }
.dk-tab td.dk-act { white-space: nowrap; text-align: right; }
.dk-act button { margin-left: 4px; }
.dk-hit { display: flex; justify-content: space-between; align-items: center; padding: 8px 0; border-bottom: 1px solid var(--divider-color, #eee); }
button.danger { color: var(--s21-alarm); }
@media (max-width: 700px) {
  .dk-tab, .dk-tab tbody, .dk-tab tr, .dk-tab td { display: block; width: 100%; box-sizing: border-box; text-align: left !important; }
  .dk-tab tr:first-child { display: none; }
  .dk-tab tr { padding: 10px 0; border-bottom: 1px solid var(--divider-color, #eee); }
  .dk-tab td { border: none !important; padding: 2px 0 !important; }
  .dk-act { white-space: normal; text-align: left; }
  .dk-act button { margin: 6px 6px 0 0; }
}

/* Miner-Labor */
.seg-group.four { grid-template-columns: repeat(4, 1fr); }
.et-mini { display: flex; gap: 6px; align-items: flex-end; height: 130px; margin: 10px 0; }
.et-mini > div { flex: 1; height: 100%; display: flex; flex-direction: column; justify-content: flex-end; align-items: center; gap: 4px; min-width: 0; }
.et-mini i { display: block; width: 100%; border-radius: 6px 6px 2px 2px; background: rgba(240,138,36,.45); }
.et-mini > div.best i { background: var(--s21-ok); }
.et-mini span { font-size: 11px; color: var(--secondary-text-color); white-space: nowrap; }
.et-bar { height: 8px; border-radius: 4px; background: var(--secondary-background-color, #eee); overflow: hidden; margin-top: 8px; }
.et-bar > div { height: 100%; background: var(--s21-orange); }
.card-head .primary.small { padding: 6px 12px; font-size: 13px; }
.hb-wrap { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 18px; }
@media (max-width: 900px) { .hb-wrap { grid-template-columns: 1fr; } }
.hb-wrap > p { grid-column: 1 / -1; margin: 0; }
.hb { border: 2px solid var(--divider-color, #e5e5e5); border-radius: 16px; padding: 14px; background: #15171c; color: #e6e6e6; }
.hb.weak { border-color: var(--s21-warn); box-shadow: 0 0 0 3px rgba(240,160,32,.25); }
.hb-head { display: flex; justify-content: space-between; margin-bottom: 10px; font-size: 14px; }
.hb-svg { width: 100%; height: auto; display: block; }
.hb-svg.on .chip { animation: chip var(--speed, 2s) ease-in-out infinite alternate; }
@keyframes chip { from { opacity: 1; } to { opacity: .55; } }
.hb-facts { display: flex; flex-wrap: wrap; gap: 6px 14px; margin-top: 10px; font-size: 13px; color: #b9b4ac; }
.lo-grid { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 16px; margin-bottom: 12px; }
@media (max-width: 1000px) { .lo-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
.lo-grid > div { display: flex; flex-direction: column; gap: 4px; }
.lo-grid span { font-size: 12px; color: var(--secondary-text-color); text-transform: uppercase; letter-spacing: .5px; }
.lo-grid b { font-size: 24px; font-weight: 800; }
.lo-grid small { font-size: 12px; color: var(--secondary-text-color); }
.lo-grid .prize b { color: var(--s21-orange); }
.lo-ctl { border-top: 1px solid var(--divider-color, rgba(127,127,127,.2)); margin-top: 8px; padding-top: 12px; display: flex; flex-direction: column; gap: 10px; }
.lo-btns { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }
.lo-btns button[disabled] { opacity: .45; cursor: default; }
.lo-set summary { cursor: pointer; font-weight: 600; }
.lo-form { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px 14px; margin: 12px 0 6px; }
.lo-form label { display: flex; flex-direction: column; gap: 4px; font-size: 13px; color: var(--secondary-text-color); }
.lo-form label.wide { grid-column: span 3; }
.lo-form input, .lo-form select { font: inherit; padding: 8px 10px; border-radius: 10px; border: 1px solid var(--divider-color, rgba(127,127,127,.35)); background: var(--secondary-background-color, transparent); color: var(--primary-text-color); min-width: 0; }
.lo-save { display: flex; align-items: flex-end; }
@media (max-width: 700px) { .lo-form { grid-template-columns: 1fr; } .lo-form label.wide { grid-column: auto; } }
.bad-line { color: var(--error-color, #db4437); }
.ok-line { color: var(--success-color, #43a047); margin: 6px 0; }
.bx + .bx { border-top: 1px solid var(--divider-color, rgba(127,127,127,.2)); margin-top: 14px; padding-top: 14px; }
.bx-head { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 10px; }
.bx-head .badge { margin-left: auto; }
.bx-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }
.bx-grid > div { display: flex; flex-direction: column; gap: 4px; align-items: flex-start; }
.bx-grid span { font-size: 12px; color: var(--secondary-text-color); text-transform: uppercase; letter-spacing: .5px; }
.bx-grid b { font-size: 20px; }
.bx-grid b.ok { color: var(--success-color, #43a047); } .bx-grid b.warn { color: var(--s21-orange); } .bx-grid b.bad { color: var(--error-color, #db4437); }
.bx-grid button { margin-top: 4px; }
@media (max-width: 700px) { .bx-grid { grid-template-columns: 1fr; } }
.bx-pools ul, .bx-err { list-style: none; padding: 0; margin: 6px 0 0; display: flex; flex-direction: column; gap: 6px; word-break: break-all; }
.bx-pools li.akt { font-weight: 700; }
.bx-pools, .bx-fehler { margin-top: 12px; }
.bx-err li { padding: 8px 10px; border-radius: 10px; background: rgba(240,138,36,.10); word-break: normal; }
.fp-sum { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 16px; margin-bottom: 10px; }
@media (max-width: 900px) { .fp-sum { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
.fp-svg .fp-k-billig { fill: rgba(67,160,71,.10); } .fp-svg .fp-k-teuer { fill: rgba(226,87,76,.08); }
.fp-svg .fp-p { fill: #8b93a3; opacity: .75; } .fp-svg .fp-p-billig { fill: #43a047; opacity: 1; } .fp-svg .fp-p-teuer { fill: #e2574c; opacity: 1; }
.gw-legend i.fp-pb { background: #8b93a3; } .gw-legend i.fp-pg { background: #43a047; } .gw-legend i.fp-pr { background: #e2574c; }
.pk-billig { color: #2e7d32; font-weight: 700; } .pk-teuer { color: #d84336; font-weight: 700; }
.fp-tab-wrap { overflow-x: auto; }
.fp-tab td, .fp-tab th { white-space: nowrap; font-size: 13px; }
.fp-tab td:last-child, .fp-tab th:last-child { white-space: normal; min-width: 180px; text-align: left; }
.fp-tab tr.fp-day td { font-weight: 700; padding-top: 14px; border-bottom: 2px solid var(--divider-color, rgba(127,127,127,.3)); }
.fp-tab tr.on td:nth-child(2) { color: var(--s21-orange); }
.fp-tab td.netz { color: #d84336; }
.fp-form .u { display: flex; align-items: center; gap: 6px; } .fp-form .u input { width: 90px; }
.fp-form label.chk { flex-direction: row; align-items: center; gap: 8px; color: var(--primary-text-color); font-weight: 600; }
.fp-form { grid-template-columns: repeat(2, minmax(0, 1fr)); } .fp-form label.wide { grid-column: span 2; }
@media (max-width: 700px) { .fp-form { grid-template-columns: 1fr; } .fp-form label.wide { grid-column: auto; } }
.fahrplan-mini .card-head button { margin-left: 8px; }
.seg-group.five { grid-template-columns: repeat(5, minmax(0, 1fr)); }
.seg-group.five.ohne-boerse { grid-template-columns: repeat(4, minmax(0, 1fr)); }
@media (max-width: 700px) { .seg-group.five, .seg-group.five.ohne-boerse { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
.fs-grid { grid-template-columns: repeat(5, minmax(0, 1fr)); }
@media (max-width: 900px) { .fs-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
.fs-row { display: flex; flex-wrap: wrap; gap: 10px 14px; align-items: flex-end; padding: 10px 12px; border-radius: 12px; background: var(--secondary-background-color, rgba(127,127,127,.08)); margin-bottom: 8px; }
.fs-row label { display: flex; flex-direction: column; gap: 3px; font-size: 12px; color: var(--secondary-text-color); }
.fs-row label[hidden] { display: none; }
.fs-row input, .fs-row select, .fs-man-foot select { font: inherit; padding: 7px 9px; border-radius: 9px; border: 1px solid var(--divider-color, rgba(127,127,127,.35)); background: var(--card-background-color, #fff); color: var(--primary-text-color); }
.fs-row input[type=number] { width: 90px; }
.fs-days { display: flex; gap: 4px; }
.fs-days button { border: 1px solid var(--divider-color, rgba(127,127,127,.35)); background: transparent; color: var(--secondary-text-color); border-radius: 8px; padding: 6px 7px; font-weight: 700; font-size: 12px; cursor: pointer; min-width: 32px; }
.fs-days button.sel { background: var(--s21-orange); border-color: var(--s21-orange); color: #fff; }
.fs-del { margin-left: auto; }
.fs-man-foot { display: flex; flex-wrap: wrap; gap: 14px; align-items: flex-end; margin: 6px 0; }
.fs-man-foot label { display: flex; flex-direction: column; gap: 3px; font-size: 12px; color: var(--secondary-text-color); }
.fs-jetzt { font-weight: 600; margin: 8px 0 0; }
.fp-svg .fp-soll { fill: none; stroke: var(--s21-orange); stroke-width: 2; stroke-dasharray: 6 4; }
.gw-legend i.fp-s { background: var(--s21-orange); height: 3px; }
.rt-warn { background: rgba(216,67,54,.15); border: 1px solid #d84336; border-radius: 10px; padding: 8px 12px; color: inherit; margin: 0 0 10px; }
.rt-scale.mit-sonne { margin-bottom: 30px; } .rt-mark.sonne { background: #f9a825; } .rt-mark.sonne span { bottom: auto; top: 100%; margin: 2px 0 0; color: #f9a825; }
.rt-tage-h { font-weight: 700; margin: 18px 0 8px; }
.hk-liste { display: grid; gap: 8px; margin-bottom: 10px; }
.hk-z { display: grid; grid-template-columns: minmax(150px, 1.3fr) 2fr auto; gap: 12px; align-items: center; padding: 10px 12px; border-radius: 14px; background: var(--hz-flaeche, rgba(127,127,127,.06)); border: 1px solid transparent; }
.hk-z.best { border-color: var(--hz-akzent, #14b8a6); background: color-mix(in srgb, var(--hz-akzent, #14b8a6) 10%, transparent); }
.hk-n { display: flex; gap: 10px; align-items: center; min-width: 0; }
.hk-n small { display: block; color: var(--secondary-text-color); font-size: 12px; line-height: 1.3; }
.hk-ic { font-size: 22px; width: 36px; height: 36px; display: grid; place-items: center; border-radius: 10px; background: rgba(127,127,127,.12); flex: none; }
.hk-bar { height: 10px; border-radius: 6px; background: rgba(127,127,127,.15); overflow: hidden; }
.hk-bar i { display: block; height: 100%; border-radius: 6px; background: linear-gradient(90deg, var(--hz-akzent, #14b8a6), var(--hz-akzent2, #6366f1)); }
.hk-z:not(.best) .hk-bar i { background: rgba(127,127,127,.45); }
.hk-ct { font-size: 20px; font-weight: 700; text-align: right; font-variant-numeric: tabular-nums; }
.hk-ct small { display: block; font-size: 11px; font-weight: 400; color: var(--secondary-text-color); }
.hk-fehlt { grid-column: 1/-1; margin: 0; font-size: 12.5px; color: var(--secondary-text-color); }
.hk-tage { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 8px; margin: 10px 0; }
.hk-tag { padding: 10px 12px; border-radius: 12px; background: rgba(127,127,127,.06); display: flex; flex-direction: column; gap: 2px; font-size: 13px; }
.hk-tag span, .hk-tag small { color: var(--secondary-text-color); }
.hk-chips, .hk-opt { display: flex; flex-wrap: wrap; gap: 6px; margin: 8px 0; align-items: center; font-size: 13px; }
.hk-chip { border: 1px solid var(--divider-color, rgba(127,127,127,.3)); background: transparent; color: inherit; border-radius: 999px; padding: 6px 12px; font: inherit; font-size: 13px; cursor: pointer; }
.hk-chip.an { background: var(--hz-akzent, #14b8a6); border-color: transparent; color: #fff; }
.hk-wahl summary { cursor: pointer; font-weight: 600; font-size: 13.5px; }
@media (max-width: 600px) { .hk-z { grid-template-columns: 1fr auto; } .hk-bar { grid-column: 1/-1; order: 3; } }
.gw-stats.rt-ausblick { grid-template-columns: repeat(2, minmax(0, 1fr)); } .rt-ausblick .gw-stat b { font-size: 22px; } .rt-ausblick small { line-height: 1.35; }
.rt-plan { background: rgba(30,136,229,.1); border: 1px solid rgba(30,136,229,.3); border-radius: 10px; padding: 8px 12px; font-size: 13px; }
.rt-tage { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }
@media (max-width: 760px) { .rt-tage { grid-template-columns: 1fr; } }
.rt-tag { border: 1px solid var(--divider-color, #444); border-radius: 12px; padding: 12px; border-left: 4px solid #43a047; }
.rt-tag.warn { border-left-color: #e57373; }
.rt-tag-k { display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 8px; }
.rt-tag-g { display: grid; grid-template-columns: auto 1fr; gap: 4px 12px; font-size: 13px; }
.rt-tag-g span { color: var(--secondary-text-color); } .rt-tag-g b { text-align: right; } .rt-tag-g small { font-weight: 400; color: var(--secondary-text-color); }
.rt-tag-g b.pos { color: #43a047; } .rt-tag-g b.neg { color: #e57373; }
.rt-verdict { font-weight: 700; font-size: 16px; margin: 4px 0 14px; } .rt-verdict.ok { color: #2e7d32; } .rt-verdict.bad { color: #d84336; }
.rt-scale { position: relative; height: 18px; border-radius: 9px; overflow: visible; background: var(--secondary-background-color, #eee); margin: 30px 0 8px; }
.rt-zone { position: absolute; top: 0; bottom: 0; } .rt-zone.z1 { left: 0; background: #43a047; border-radius: 9px 0 0 9px; } .rt-zone.z2 { background: #9ccc65; } .rt-zone.z3 { background: #e57373; border-radius: 0 9px 9px 0; }
.rt-mark { position: absolute; top: -6px; bottom: -6px; width: 3px; background: var(--primary-text-color); transform: translateX(-1px); }
.rt-mark span { position: absolute; bottom: 100%; left: 50%; transform: translateX(-50%); white-space: nowrap; font-size: 12px; font-weight: 700; margin-bottom: 2px; }
.rt-leg { display: flex; flex-wrap: wrap; gap: 12px; font-size: 12px; color: var(--secondary-text-color); margin-bottom: 12px; }
.rt-leg i, .gw-legend i.hw-p, .gw-legend i.hw-f, .gw-legend i.hw-e { display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: 5px; vertical-align: middle; }
.rt-leg i.z1 { background: #43a047; } .rt-leg i.z2 { background: #9ccc65; } .rt-leg i.z3 { background: #e57373; }
.hw-svg .hw-pt { fill: var(--s21-orange); stroke: #fff; stroke-width: 1.5; } .hw-svg .hw-fit { stroke: #3b82f6; stroke-width: 2.5; }
.hw-svg .hw-est { fill: none; stroke: #8b93a3; stroke-width: 2; stroke-dasharray: 5 4; } .hw-svg .hw-miner { stroke: #43a047; stroke-dasharray: 3 3; } .hw-svg .hw-miner-t { fill: #43a047; }
.gw-legend i.hw-p { background: var(--s21-orange); border-radius: 50%; } .gw-legend i.hw-f { background: #3b82f6; height: 3px; } .gw-legend i.hw-e { background: #8b93a3; height: 3px; }
label.chk { display: inline-flex; align-items: center; gap: 8px; font-weight: 600; }
.demo-bar { position: relative; z-index: 2; background: #6d28d9; color: #fff; padding: 10px 16px; border-radius: 12px; margin-bottom: 12px; display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }
.demo-bar[hidden] { display: none; }
.wz-box { width: min(720px, 100%); }
.wz-steps { display: flex; flex-wrap: wrap; gap: 6px; font-size: 12px; }
.wz-steps span { padding: 4px 9px; border-radius: 99px; background: var(--secondary-background-color, #eee); color: var(--secondary-text-color); }
.wz-steps span.cur { background: var(--s21-orange); color: #fff; font-weight: 700; } .wz-steps span.done { color: #2e7d32; }
.wz-box h2 { margin: 14px 0 6px; }
.wz-fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px 16px; margin: 12px 0; }
@media (max-width: 700px) { .wz-fields { grid-template-columns: 1fr; } }
.wz-f { display: flex; flex-direction: column; gap: 4px; font-size: 13px; }
.wz-f > span:first-child { font-weight: 600; }
.wz-f input, .wz-row input, .wz-row select { font: inherit; padding: 9px 10px; border-radius: 10px; border: 1px solid var(--divider-color, rgba(127,127,127,.35)); background: var(--secondary-background-color, transparent); color: var(--primary-text-color); min-width: 0; }
.wz-f small { color: var(--secondary-text-color); }
.wz-f.need input { border-color: #e2574c; } .wz-f.sug input { border-color: var(--s21-orange); background: rgba(240,138,36,.08); }
.wz-row { display: flex; flex-wrap: wrap; gap: 8px; margin: 10px 0; } .wz-row input { flex: 1 1 200px; }
.wz-big { display: flex; flex-wrap: wrap; gap: 10px; margin: 16px 0; }
.wz-q { margin: 18px 0 8px; font-size: 17px; }
.wz-pick { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 10px; }
.wz-pick button { text-align: left; border: 2px solid var(--divider-color, rgba(127,127,127,.3)); background: transparent; color: var(--primary-text-color); border-radius: 16px; padding: 14px 16px; cursor: pointer; display: grid; grid-template-columns: 40px 1fr; grid-template-rows: auto auto; column-gap: 8px; font: inherit; }
.wz-pick button span { grid-row: span 2; font-size: 30px; align-self: center; } .wz-pick button b { font-size: 16px; } .wz-pick button small { color: var(--secondary-text-color); }
.wz-pick button.sel { border-color: var(--s21-orange); background: rgba(240,138,36,.08); }
.wz-pick.small button { padding: 10px 14px; } .wz-pick.small button span { font-size: 22px; }
@media (max-width: 600px) { .wz-pick { grid-template-columns: 1fr; } }
.wz-lang { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; margin: 12px 0; }
.wz-lang button { border: 1px solid var(--divider-color, rgba(127,127,127,.35)); background: transparent; color: var(--primary-text-color); padding: 6px 12px; border-radius: 10px; cursor: pointer; }
.wz-lang button.sel { border-color: var(--s21-orange); background: rgba(240,138,36,.12); font-weight: 700; }
.wz-check { list-style: none; padding: 0; display: grid; gap: 6px; } .wz-check li.ok { color: #2e7d32; } .wz-check li.bad { color: #d84336; font-weight: 600; }
.wz-ok { list-style: none; padding: 0; color: #2e7d32; font-weight: 600; }
.wz-nav { justify-content: space-between; }
.lang-sel { display: inline-flex; align-items: center; gap: 8px; font-size: 13px; margin-left: auto; }
.lang-sel select { font: inherit; padding: 6px 8px; border-radius: 8px; }
.leise-chip { margin: 8px auto 0; padding: 6px 12px; border-radius: 99px; background: rgba(109,40,217,.12); color: #6d28d9; font-size: 13px; font-weight: 600; text-align: center; width: fit-content; }
.leise-chip[hidden] { display: none; }
.pv-bars { display: flex; gap: 3px; height: 90px; align-items: flex-end; margin: 14px 0 6px; }
.pv-day { flex: 1; height: 100%; position: relative; }
.pv-day i { position: absolute; bottom: 0; border-radius: 2px; } .pv-day i.e { left: 0; right: 50%; background: #8b93a3; } .pv-day i.p { left: 50%; right: 0; background: var(--s21-orange); }
.gw-legend i.pv-e { background: #8b93a3; } .gw-legend i.pv-p { background: var(--s21-orange); }
.mv-form { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px 14px; margin-bottom: 14px; }
.mv-form label { display: flex; flex-direction: column; gap: 4px; font-size: 12px; color: var(--secondary-text-color); }
.mv-form input, .mv-form select { font: inherit; padding: 7px 9px; border-radius: 9px; border: 1px solid var(--divider-color, rgba(127,127,127,.35)); background: var(--secondary-background-color, transparent); color: var(--primary-text-color); min-width: 0; width: 100%; box-sizing: border-box; }
.mv-body .gw-stat b { font-size: 20px; white-space: normal; }
.mv-form .u { display: flex; align-items: center; gap: 6px; }
@media (max-width: 900px) { .mv-form { grid-template-columns: 1fr 1fr; } }
.fp-chart { overflow-x: auto; -webkit-overflow-scrolling: touch; }
@media (max-width: 700px) { .fp-svg { min-width: 680px; } }
.fp-svg .fp-b { fill: var(--s21-orange); } .fp-svg .fp-bn { fill: #e2574c; }
.fp-svg .fp-pv { fill: rgba(255,200,40,.22); stroke: rgba(230,180,20,.8); stroke-width: 1.5; }
.fp-svg .fp-t { fill: none; stroke: #3b82f6; stroke-width: 2.5; stroke-linejoin: round; }
.fp-svg .fp-leer { stroke: #3b82f6; stroke-dasharray: 3 4; opacity: .5; }
.fp-svg .fp-mid { stroke: var(--secondary-text-color); stroke-dasharray: 4 4; opacity: .6; }
.fp-svg .fp-hit { fill: transparent; }
.fp-svg line.fp-mv { stroke: #43a047; stroke-width: 1.5; } .fp-svg text.fp-mv { fill: #43a047; }
.fp-svg line.fp-mk { stroke: #e2574c; stroke-width: 1.5; } .fp-svg text.fp-mk { fill: #e2574c; }
.gw-legend i.fp-n { background: #e2574c; } .gw-legend i.fp-pv { background: rgba(255,200,40,.6); } .gw-legend i.fp-t { background: #3b82f6; height: 3px; }
.sh-box { width: min(560px, 100%); }
.sh-box .card-head { flex-wrap: wrap; }
.sh-prev img { width: 100%; border-radius: 14px; display: block; background: #111318; aspect-ratio: 4 / 5; }
.badges { display: grid; grid-template-columns: repeat(auto-fill, minmax(170px, 1fr)); gap: 12px; }
.bdg { border: 1px solid var(--divider-color, #e5e5e5); border-radius: 14px; padding: 12px; display: flex; flex-direction: column; gap: 6px; opacity: .65; }
.bdg.got { opacity: 1; border-color: rgba(240,138,36,.6); background: linear-gradient(135deg, rgba(240,138,36,.12), transparent); }
.bdg-ic { font-size: 24px; }
.bdg-t { font-weight: 700; font-size: 14px; }
.bdg-s { font-size: 12px; color: var(--secondary-text-color); }
.bdg .bar { height: 6px; border-radius: 3px; background: var(--secondary-background-color, #eee); overflow: hidden; }
.bdg .bar > div { height: 100%; background: var(--s21-orange); }

/* Gewinn pro Stunde */
.gw-stats { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 18px; margin-bottom: 14px; }
@media (max-width: 900px) { .gw-stats { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
.gw-stat { display: flex; flex-direction: column; gap: 4px; min-width: 0; }
.gw-stat span { font-size: 12px; color: var(--secondary-text-color); text-transform: uppercase; letter-spacing: .5px; }
.gw-stat b { font-size: 26px; font-weight: 800; white-space: nowrap; }
.gw-stat b.pos { color: var(--s21-ok); }
.gw-stat b.neg { color: var(--s21-alarm); }
.gw-stat small { font-size: 12px; color: var(--secondary-text-color); }
.gw-svg { width: 100%; height: auto; display: block; }
.gw-svg .b-e { fill: var(--s21-orange); }
.gw-svg .b-g { fill: var(--s21-ok); }
.gw-svg .b-n { fill: var(--s21-alarm); }
.gw-svg line.zero { stroke: var(--secondary-text-color); stroke-width: 1; opacity: .6; }
.gw-svg g:hover rect:not([fill]) { opacity: .8; }
.gw-legend { display: flex; flex-wrap: wrap; gap: 14px; font-size: 12px; color: var(--secondary-text-color); margin-top: 6px; }
.gw-legend i { display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: 5px; vertical-align: middle; }
.gw-legend i.e { background: var(--s21-orange); }
.gw-legend i.g { background: var(--s21-ok); }

/* Bilanz */
.card-head { display: flex; align-items: center; gap: 12px; margin-bottom: 12px; }
.card-head h3 { margin: 0; flex: 1; }
.tabs { display: flex; background: var(--secondary-background-color, #f2f2f2); padding: 3px; border-radius: 10px; }
.tabs button { border: none; background: transparent; color: var(--secondary-text-color); padding: 6px 14px; border-radius: 8px; font-weight: 600; font-size: 13px; }
.tabs button.sel { background: var(--card-background-color, #fff); color: var(--primary-text-color); box-shadow: 0 1px 4px rgba(0,0,0,.12); }
.gear { border: none; background: transparent; color: var(--secondary-text-color); font-size: 20px; width: 34px; height: 34px; border-radius: 50%; }
.gear:hover { background: var(--secondary-background-color, #f2f2f2); }
.bz-form { display: none; background: var(--secondary-background-color, #f6f6f6); border-radius: 14px; padding: 12px 14px; margin-bottom: 14px; }
.bz-form.open { display: block; }
.bz-form .ed-actions { position: static; background: transparent; padding: 0; }
.bz-fields { display: block; }
.bz-fields label { display: flex; justify-content: space-between; align-items: center; gap: 8px; font-size: 13px; }
.bz-fields input { width: 80px; padding: 6px 8px; border-radius: 8px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: var(--primary-text-color); font: inherit; text-align: right; }
.bz-hero { display: flex; align-items: baseline; gap: 10px; flex-wrap: wrap; margin-bottom: 10px; }
.bz-hero span { color: var(--secondary-text-color); font-size: 13px; }
.bz-hero b { font-size: 30px; font-weight: 800; }
.bz-hero small { color: var(--secondary-text-color); }
.split { display: flex; height: 12px; border-radius: 6px; overflow: hidden; background: var(--divider-color, #e5e5e5); }
.split div { height: 100%; transition: width 1s; }
.pv { background: var(--s21-yellow); }
.grid-part { background: #8a8f98; }
.unk { background: repeating-linear-gradient(45deg, #c9c9c9 0 4px, transparent 4px 8px); }
.split-legend { display: flex; flex-wrap: wrap; gap: 14px; font-size: 12px; color: var(--secondary-text-color); margin: 6px 0 12px; }
.split-legend i { display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: 5px; vertical-align: middle; }
.rows div { display: flex; justify-content: space-between; gap: 10px; padding: 7px 0; border-bottom: 1px solid var(--divider-color, #eee); font-size: 14px; }
.rows span { color: var(--secondary-text-color); }
.bz-result { display: flex; justify-content: space-between; align-items: baseline; margin-top: 12px; padding: 12px 14px; border-radius: 14px; }
.bz-result.pos { background: rgba(47,183,107,.12); color: var(--s21-ok); }
.bz-result.neg { background: rgba(229,83,75,.12); color: var(--s21-alarm); }
.bz-result b { font-size: 24px; }

/* Zeitleiste */
.events { max-height: 430px; overflow-y: auto; position: relative; }
.ev { display: grid; grid-template-columns: 82px 30px 1fr; align-items: start; gap: 6px; padding: 7px 0; position: relative; }
.ev::before { content: ""; position: absolute; left: 96px; top: 0; bottom: 0; width: 2px; background: var(--divider-color, #e5e5e5); }
.ev:first-child::before { top: 50%; }
.ev:last-child::before { bottom: 50%; }
.ev-time { font-size: 12px; color: var(--secondary-text-color); text-align: right; padding-top: 3px; white-space: nowrap; }
.ev-dot { position: relative; z-index: 1; text-align: center; font-size: 15px; background: var(--card-background-color, #fff); border-radius: 50%; }
.ev-text { font-size: 14px; display: flex; flex-direction: column; }
.ev-text small { font-size: 12px; color: var(--secondary-text-color); }
.ev.lv-alarm .ev-text { color: var(--s21-alarm); font-weight: 700; }
.ev.lv-warn .ev-text { color: var(--s21-warn); font-weight: 600; }

/* Kühler im Schema */
#cooler { display: none; }
svg.kuehler #cooler { display: block; }
svg.kuehler .tankgrp { display: none; }
.cooler-box { fill: var(--secondary-background-color, #eef3f8); stroke: #4a90e2; stroke-width: 2.5; }
.fin { stroke: #4a90e2; stroke-width: 2; opacity: .35; }
.cfan-ring { fill: var(--card-background-color, #fff); stroke: #4a90e2; stroke-width: 2.5; }
.cfan-blade { fill: #4a90e2; transform-origin: 0 0; }
svg.kuehler.flow .cfan-blade { animation: spin .8s linear infinite; }
.seg-group.two { grid-template-columns: repeat(2, 1fr); }
.seg-group.two .seg { flex-direction: row; justify-content: center; gap: 8px; font-size: 14px; }
.seg-group.two .seg.sel[data-betrieb="Kühler"] { color: #4a90e2; }

/* Kalender */
.cal-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px; }
.cal-nav { border: none; background: var(--secondary-background-color, #f2f2f2); color: var(--primary-text-color); width: 32px; height: 32px; border-radius: 50%; font-size: 18px; }
.cal { display: grid; grid-template-columns: repeat(7, 1fr); gap: 4px; }
.cal-w { font-size: 11px; color: var(--secondary-text-color); text-align: center; padding-bottom: 2px; }
.cal-d { border: 1px solid var(--divider-color, #eee); background: var(--secondary-background-color, #f6f6f6); color: var(--primary-text-color); border-radius: 10px; aspect-ratio: 1 / .8; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 2px; position: relative; font-size: 13px; }
.cal-d small { font-size: 10px; font-weight: 700; }
.cal-d.future { opacity: .35; }
.cal-d.today { outline: 2px solid var(--s21-orange); outline-offset: -2px; }
.cal-d.sel { outline: 2px solid var(--primary-text-color); outline-offset: -2px; }
.cal-d.cool::after { content: "❄"; position: absolute; top: 1px; right: 3px; font-size: 9px; }
.cal-legend { font-size: 11px; margin: 6px 0 12px; }
.day-head { display: flex; align-items: center; justify-content: space-between; gap: 10px; margin: 4px 0 10px; }
.ghost.small { padding: 5px 12px; font-size: 13px; }
.bat { background: #2fb7a5; }

/* Prognose */
.prog-line { font-size: 14px; margin: 4px 0 8px; }

/* Gesundheit */
.badge { font-size: 12px; font-weight: 700; padding: 4px 10px; border-radius: 999px; background: var(--secondary-background-color, #eee); }
.badge.ok { background: rgba(47,183,107,.15); color: var(--s21-ok); }
.badge.warn { background: rgba(240,160,32,.18); color: var(--s21-warn); }
.badge.bad { background: rgba(229,83,75,.15); color: var(--s21-alarm); }
.hi { display: grid; grid-template-columns: 26px 140px 1fr; align-items: center; gap: 8px; padding: 7px 0; border-bottom: 1px solid var(--divider-color, #eee); font-size: 14px; }
.hi-ic { width: 22px; height: 22px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 12px; font-weight: 800; background: var(--secondary-background-color, #eee); color: var(--secondary-text-color); }
.hi.ok .hi-ic { background: var(--s21-ok); color: #fff; }
.hi.warn .hi-ic { background: var(--s21-warn); color: #fff; }
.hi.bad .hi-ic { background: var(--s21-alarm); color: #fff; }
.hi.bad .hi-d { color: var(--s21-alarm); font-weight: 600; }
.hi.warn .hi-d { color: var(--s21-warn); font-weight: 600; }
.hi-d { color: var(--secondary-text-color); text-align: right; }
.hi.na { opacity: .6; }
@media (max-width: 560px) { .hi { grid-template-columns: 26px 1fr; } .hi-d { grid-column: 2; text-align: left; } }
.wartung { margin-top: 14px; display: flex; flex-direction: column; gap: 8px; align-items: flex-start; }
.wartung-head { display: flex; justify-content: space-between; width: 100%; font-size: 14px; gap: 10px; flex-wrap: wrap; }
.wartung .bar { width: 100%; }
.wartung .bar div { background: var(--s21-ok); }
.wartung .bar div.warn { background: var(--s21-warn); }
.wartung .bar div.bad { background: var(--s21-alarm); }

/* Einstellungen */
.h3-gap { margin-top: 26px; }
.bz-sec { grid-column: 1 / -1; font-size: 12px; font-weight: 700; color: var(--secondary-text-color); text-transform: uppercase; letter-spacing: .5px; margin-top: 6px; }
.ed-actions.static { position: static; }

/* Reiter */
.nav { position: sticky; top: 56px; z-index: 2; display: flex; gap: 4px; padding: 8px 20px; overflow-x: auto; background: var(--primary-background-color); border-bottom: 1px solid var(--divider-color, #e5e5e5); scrollbar-width: none; }
.nav::-webkit-scrollbar { display: none; }
.nav button { flex: none; border: none; background: transparent; color: var(--secondary-text-color); padding: 8px 14px; border-radius: 999px; font-weight: 600; font-size: 14px; white-space: nowrap; }
.nav button.sel { background: var(--card-background-color, #fff); color: var(--primary-text-color); box-shadow: 0 1px 6px rgba(0,0,0,.12); }
.view { display: none; flex-direction: column; gap: 18px; }
.view.active { display: flex; }
.page-head { margin: 0; }
.small { font-size: 12px; }
.lbl.small { font-size: 12px; }

/* Anlage */
.anlage-svg .box { transition: all .4s; }
.dev.active .box { stroke: var(--s21-orange); filter: url(#glow); }
#a-kamin.active .box { stroke: #e5534b; }
.pipe.thin { stroke-width: 6; stroke: var(--divider-color, #ccc); }
.circ .flowline { opacity: 0; }
.circ.on .flowline { opacity: 1; animation: flow 1s linear infinite; }
.circ.dim { opacity: .25; }
.rib { fill: var(--divider-color, #ddd); }
.valve { fill: var(--secondary-text-color); }
.seg[hidden], .card[hidden] { display: none !important; }
.valve.vport-a { stroke: var(--card-background-color, #fff); stroke-width: 1.5; }
.valve.vport-a.auf { fill: #2da44e; }
.valve-c { fill: var(--card-background-color, #fff); stroke: var(--secondary-text-color); stroke-width: 2; }
.src-grid { display: grid; grid-template-columns: repeat(var(--n, 4), minmax(0, 1fr)); gap: 12px; }
@media (max-width: 900px) { .src-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
.src { background: var(--card-background-color, #fff); border: 1px solid var(--divider-color, rgba(0,0,0,.06)); border-radius: 16px; padding: 14px 16px; display: flex; flex-direction: column; gap: 4px; }
.src.on { border-color: var(--s21-orange); box-shadow: 0 0 0 1px var(--s21-orange) inset; }
.src-h { font-size: 12px; color: var(--secondary-text-color); text-transform: uppercase; letter-spacing: .5px; display: flex; gap: 6px; }
.src b { font-size: 22px; }
.src small { font-size: 12px; color: var(--secondary-text-color); }
.pr { display: grid; grid-template-columns: minmax(0, 1.3fr) minmax(0, 1fr) 70px; gap: 10px; align-items: center; padding: 7px 0; border-bottom: 1px solid var(--divider-color, #eee); font-size: 14px; }
.pr span { display: flex; flex-direction: column; }
.pr small { font-size: 11px; color: var(--secondary-text-color); }
.pr b { text-align: right; }
.pr-bar { height: 10px; background: var(--divider-color, #eee); border-radius: 5px; overflow: hidden; }
.pr-bar div { height: 100%; background: var(--s21-orange); border-radius: 5px; }
.pr-bar div.neg { background: var(--s21-ok); }

.anlage-svg.no-kamin .kamin-part { display: none; }
.anlage-svg.no-oel .oel-part { display: none; }
.anlage-svg.no-wp .wp-part { display: none; }
.anlage-svg.no-wt .wt-part { display: none; }
.anlage-svg:not(.no-wt) .nowt-part { display: none; }
.anlage-svg .wt-box { fill: rgba(127,127,127,.12); }
.anlage-svg .wt-zz { fill: none; stroke: currentColor; stroke-width: 2; opacity: .45; stroke-linejoin: round; }
.anlage-svg:not(.no-oel) .noel-part { display: none; }
g.spin > .impeller { animation: spin .9s linear infinite; }
g.spin > .pump-body { stroke: #4a90e2; }
.sel-row { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.sel-row button { border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: var(--secondary-text-color); padding: 7px 16px; border-radius: 999px; font-weight: 600; font-size: 14px; text-decoration: line-through; opacity: .7; }
.sel-row button.on { border-color: var(--s21-orange); color: var(--primary-text-color); text-decoration: none; opacity: 1; box-shadow: 0 0 0 1px var(--s21-orange) inset; }

/* Hand / Automatik */
.hand { display: none; flex-direction: column; gap: 10px; background: var(--secondary-background-color, #f5f5f5); border-radius: 14px; padding: 12px; }
.hand.show { display: flex; }
.hand-row { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.big { border: none; border-radius: 12px; padding: 14px 10px; font-size: 16px; font-weight: 700; color: #fff; }
.big.go { background: var(--s21-ok); }
.big.halt { background: var(--s21-alarm); }
.phase { text-align: center; font-size: 14px; color: var(--secondary-text-color); min-height: 18px; }
.vorheiz { text-align: center; font-size: 13px; font-weight: 600; color: #4a90e2; }
.vorheiz:empty { display: none; }
svg.no-ww .ww-part { display: none; }
#ww-grp.active .ww-tank { filter: url(#glow); stroke: var(--s21-orange); stroke-width: 3; }
.heat { grid-template-columns: repeat(5, minmax(0, 1fr)); }
@media (max-width: 1100px) { .heat { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
@media (max-width: 700px) { .heat { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
.heat-stat small.hint { color: #e5534b; font-weight: 700; }

/* Mining */
.scatter .dot { fill: var(--s21-orange); opacity: .35; }
.scatter .medline { fill: none; stroke: var(--primary-text-color); stroke-width: 2; }
.scatter .best { fill: none; stroke: var(--s21-ok); stroke-width: 3; }
.table-wrap { overflow-x: auto; }
.btable { width: 100%; border-collapse: collapse; font-size: 14px; }
.btable th { text-align: right; font-size: 12px; color: var(--secondary-text-color); font-weight: 600; padding: 6px 8px; border-bottom: 1px solid var(--divider-color, #eee); }
.btable th:first-child, .btable td:first-child { text-align: left; color: var(--secondary-text-color); }
.btable td { text-align: right; padding: 7px 8px; border-bottom: 1px solid var(--divider-color, #eee); white-space: nowrap; }
.btable td.pos { color: var(--s21-ok); font-weight: 700; }
.btable td.neg { color: var(--s21-alarm); font-weight: 700; }
.fans { display: grid; grid-template-columns: repeat(auto-fill, minmax(140px, 1fr)); gap: 10px; margin-top: 14px; }
.fan-c { display: flex; flex-direction: column; align-items: center; gap: 2px; background: var(--secondary-background-color, #f5f5f5); border-radius: 14px; padding: 10px; font-size: 13px; }
.fan-ic { width: 40px; height: 40px; }
.fan-ic.spin .fan-blade { animation: spin 1s linear infinite; }

/* Auswertung */
.am-top { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; margin-bottom: 12px; }
.am-top div { display: flex; flex-direction: column; gap: 4px; }
.am-top span { font-size: 12px; color: var(--secondary-text-color); text-transform: uppercase; letter-spacing: .5px; }
.am-top b { font-size: 26px; font-weight: 800; }
.am-top b.pos { color: var(--s21-ok); }
.am-top b.neg { color: var(--s21-alarm); }
@media (max-width: 560px) { .am-top { grid-template-columns: 1fr; } }
.am-bar { height: 16px; border-radius: 8px; background: var(--divider-color, #e5e5e5); overflow: hidden; margin-bottom: 12px; }
.am-bar div { height: 100%; background: linear-gradient(90deg, var(--s21-orange), var(--s21-ok)); border-radius: 8px; transition: width 1s; }
.b-pv { fill: var(--s21-yellow); }
.b-grid { fill: #8a8f98; }
.b-unk { fill: #c9c9c9; }
.b-cool { fill: #4a90e2; opacity: .6; }
.cool-i { background: #4a90e2; opacity: .6; }
.axis.pos { fill: var(--s21-ok); font-weight: 700; }
.axis.neg { fill: var(--s21-alarm); font-weight: 700; }
.report-row { display: flex; gap: 10px; flex-wrap: wrap; align-items: center; }
.report-row select, .bz-fields select { padding: 8px 10px; border-radius: 10px; border: 1px solid var(--divider-color, #ccc); background: var(--card-background-color, #fff); color: var(--primary-text-color); font: inherit; }

/* Einstellungen */
.ck-sum { margin: 4px 0 10px; }
.ck-list { list-style: none; margin: 0; padding: 0; display: grid; gap: 6px; }
.ck-list li { display: flex; gap: 10px; align-items: flex-start; padding: 8px 12px; border-radius: 12px; background: var(--secondary-background-color, rgba(127,127,127,.08)); }
.ck-list li b { display: block; font-weight: 600; font-size: 14px; }
.ck-list li small { display: block; color: var(--secondary-text-color); font-size: 12.5px; margin-top: 2px; }
.ck-list li.ck-bad { background: rgba(229,83,75,.12); }
.ck-list li.ck-warn { background: rgba(240,160,32,.14); }
.bk-list { display: grid; gap: 4px; }
.bk-row { display: flex; align-items: center; gap: 8px; font-size: 13px; }
.bk-row span { flex: 1; }
.neu-list { margin: 4px 0 12px; padding-left: 20px; line-height: 1.55; }
.aus { display: grid; gap: 8px; margin: 12px 0 4px; }
.aus-row { display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap; font-size: 14px; }
.aus .chips { display: flex; gap: 6px; flex-wrap: wrap; }
.aus .chips button { padding: 6px 14px; border-radius: 999px; border: 1px solid var(--divider-color, #ccc); background: transparent; color: var(--primary-text-color); font: inherit; font-size: 13px; cursor: pointer; }
.aus .chips button.on { background: var(--s21-orange); border-color: var(--s21-orange); color: #fff; font-weight: 600; }
.bz-fields label.chk { justify-content: flex-start; gap: 10px; cursor: pointer; }
.bz-fields label.chk input { width: 18px; height: 18px; accent-color: var(--s21-orange); }
.bz-fields label.wide { flex-wrap: wrap; }
.bz-fields label.wide > span:has(input[type=text]) { flex: 1 1 100%; }
.bz-fields label.wide input[type=text] { width: 100%; text-align: left; box-sizing: border-box; }
.bz-fields input[type=date] { width: 150px; text-align: left; }
.bz-fields select { min-width: 0; max-width: 230px; }

/* Wandansicht */
.kiosk { display: none; position: fixed; inset: 0; z-index: 10; background: radial-gradient(circle at 30% 20%, #2a1d14, #0d0f13 70%); color: #fff; padding: 3vh 4vw; flex-direction: column; cursor: pointer; }
.kiosk.open { display: flex; }
.kiosk.alarm { background: radial-gradient(circle at 30% 20%, #5a1414, #1a0606 70%); }
.k-top { display: flex; justify-content: space-between; align-items: baseline; gap: 20px; }
.k-clock { font-size: 8vh; font-weight: 300; }
.k-status { font-size: 2.6vh; opacity: .8; text-align: right; }
.k-main { flex: 1; display: flex; align-items: center; justify-content: center; gap: 6vw; }
.k-tank { height: 62vh; }
.k-tank .k-t { font-size: 20px; fill: #fff; font-weight: 600; }
.k-tank .k-fill { font-size: 46px; fill: #fff; font-weight: 800; }
.k-stats { display: grid; grid-template-columns: 1fr 1fr; gap: 4vh 4vw; }
.k-stats span { display: block; font-size: 2.2vh; opacity: .7; text-transform: uppercase; letter-spacing: 1px; }
.k-stats b { font-size: 7vh; font-weight: 800; }
.k-hint { text-align: center; opacity: .4; font-size: 1.8vh; }
@media (orientation: portrait) { .k-main { flex-direction: column; } .k-tank { height: 38vh; } .k-stats b { font-size: 5vh; } }

/* Sensoren zuordnen */
.edit-btn { border: none; background: rgba(255,255,255,.18); color: #fff; width: 36px; height: 36px; border-radius: 50%; font-size: 18px; }
.edit-btn:hover { background: rgba(255,255,255,.3); }
.erow { display: grid; grid-template-columns: 230px minmax(0, 1fr) 170px; gap: 10px; align-items: center; padding: 6px 0; border-bottom: 1px solid var(--divider-color, #eee); }
.erow label { font-size: 14px; display: flex; flex-direction: column; }
.erow label small { font-size: 11px; color: var(--secondary-text-color); }
.erow input { width: 100%; font: 13px/1.2 ui-monospace, SFMono-Regular, Menlo, monospace; padding: 9px 10px; border-radius: 10px; border: 1px solid var(--divider-color, #ccc); background: var(--secondary-background-color, #f6f6f6); color: var(--primary-text-color); }
.erow input:focus { outline: 2px solid var(--s21-orange); outline-offset: 0; }
.erow input.bad { border-color: var(--s21-alarm); }
.eval { font-size: 13px; text-align: right; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.eval.ok { color: var(--s21-ok); }
.eval.warn { color: var(--s21-warn); font-weight: 600; }
.eval.bad { color: var(--s21-alarm); font-weight: 600; }
.eval.none { color: var(--secondary-text-color); }
@media (max-width: 700px) { .erow { grid-template-columns: 1fr; gap: 4px; } .eval { text-align: left; } }
.ed-actions { display: flex; gap: 10px; align-items: center; margin-top: 14px; flex-wrap: wrap; position: sticky; bottom: 0; background: var(--card-background-color, #fff); padding: 10px 0; }
.primary { border: none; background: var(--s21-orange); color: #fff; padding: 9px 20px; border-radius: 10px; font-weight: 600; }
button:disabled { opacity: .45; cursor: default; }
.ed-msg { font-size: 13px; }
.ed-msg.ok { color: var(--s21-ok); } .ed-msg.warn { color: var(--s21-warn); } .ed-msg.bad { color: var(--s21-alarm); }
summary { cursor: pointer; font-weight: 600; }
summary.bad > span:first-child { color: var(--s21-alarm); }
table { width: 100%; border-collapse: collapse; font-size: 13px; margin-bottom: 10px; }
td { padding: 5px 8px; border-bottom: 1px solid var(--divider-color, #eee); }
td:first-child { width: 160px; color: var(--secondary-text-color); }
tr.bad td:last-child { color: var(--s21-alarm); font-weight: 600; }
tr.warn td:last-child { color: var(--s21-warn); font-weight: 600; }
tr.none td { opacity: .5; }
h4 { margin: 12px 0 4px; }
code { font-size: 12px; }
.foot { text-align: center; font-size: 12px; color: var(--secondary-text-color); padding-bottom: 10px; }
`;

installSolar(S21HeizungPanel, { fmt, escapeHtml, locale: () => LOCALE });
installEnergie(S21HeizungPanel, { fmt, escapeHtml, locale: () => LOCALE });
installHand(S21HeizungPanel, { fmt, escapeHtml, locale: () => LOCALE, tempColor });
installHaus(S21HeizungPanel, { fmt, escapeHtml, locale: () => LOCALE, tempColor });
installHaushalt(S21HeizungPanel, { fmt, escapeHtml, locale: () => LOCALE });
installStrategie(S21HeizungPanel, { fmt, escapeHtml, locale: () => LOCALE });
installZiele(S21HeizungPanel, { fmt, escapeHtml });
installZentrale(S21HeizungPanel, { fmt, escapeHtml });
installHeizopt(S21HeizungPanel, { fmt, escapeHtml });
installDisplay(S21HeizungPanel, { fmt, escapeHtml });
installBox(S21HeizungPanel, { fmt, escapeHtml });
installEplan(S21HeizungPanel, { fmt, escapeHtml });
installStart(S21HeizungPanel, { fmt, escapeHtml });
installDirekt(S21HeizungPanel, { fmt, escapeHtml });
installSpeicher(S21HeizungPanel, { fmt, escapeHtml });
installDesign(S21HeizungPanel, { fmt, escapeHtml });
installEffizienz(S21HeizungPanel, { fmt, escapeHtml });
installHeute(S21HeizungPanel, { fmt, escapeHtml });
installLogbuch(S21HeizungPanel, { fmt, escapeHtml });
installHausverstand(S21HeizungPanel, { fmt, escapeHtml });
S21HeizungPanel.prototype._hvIstBool = function (k) {
  const f = SETTINGS_FIELDS.find((x) => x[1] === k);
  return !!f && f[5] === "bool";
};
S21HeizungPanel.prototype._hvLabel = function (k) {
  const f = SETTINGS_FIELDS.find((x) => x[1] === k);
  return f ? `${f[0]} › ${f[2]}` : k;
};
installMehr(S21HeizungPanel, { fmt, escapeHtml });
installBerichte(S21HeizungPanel, { fmt, escapeHtml });
if (!customElements.get("s21-heizung-panel")) customElements.define("s21-heizung-panel", S21HeizungPanel);
