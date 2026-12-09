"""Gerätekatalog für den Einrichtungs-Assistenten: Speicher und Wärmepumpen der bekanntesten Hersteller.

„treiber“ = direkte Anbindung durch die Hauszentrale (siehe speicher.py). Ohne Treiber: über die Anbindung des
Herstellers in Home Assistant (Seite „Geräte & System“) und die passende Steuerungsart (Betriebsart, Reserve, Schalter,
Skripte) – oder mit „Eigene Register“.
"""

from __future__ import annotations

from typing import Any

MODBUS_FELDER = ["host", "port", "unit"]

SPEICHER: list[dict[str, Any]] = [
    # ---------------------------------------------------------------- direkt
    {"id": "sma_hybrid", "hersteller": "SMA", "name": "Sunny Tripower / Sunny Boy Smart Energy, Tripower X mit Speicher", "treiber": "sma_hybrid", "verbindung": "modbus", "port": 502, "unit": 3,
     "anleitung": ["Am Wechselrichter anmelden (Browser, IP des Wechselrichters) › Gerät konfigurieren › Kommunikation › Modbus: „TCP-Server“ einschalten, Port 502.", "Im Sunny Portal „Prognosebasiertes Laden“ und eigene Batterie-Steuerungen ausschalten.", "Hier die IP eintragen (Unit 3 ist vorgegeben), „Verbindung testen“, speichern, „Steuern“ an, Probelauf."], "hinweis": "Am Wechselrichter Modbus TCP einschalten (Benutzeroberfläche › Geräteparameter › Kommunikation). Im SMA-Portal „Prognosebasiertes Laden“ ausschalten, sonst steuern zwei."},
    {"id": "sma_storage", "hersteller": "SMA", "name": "Sunny Boy Storage 2.5 / 3.7 – 6.0", "treiber": "sma_storage", "verbindung": "modbus", "port": 502, "unit": 3,
     "hinweis": "Modbus TCP am Speicher-Wechselrichter einschalten. Die Hauszentrale gibt die Leistung vor und regelt selbst nach."},
    {"id": "huawei", "hersteller": "Huawei", "name": "SUN2000 mit LUNA2000", "treiber": "huawei", "verbindung": "modbus", "port": 502, "unit": 1,
     "anleitung": ["In der FusionSolar-App mit dem Installateur-Zugang › Inbetriebnahme › Kommunikation › Modbus TCP: „uneingeschränkt aktivieren“.", "Nur EIN Programm darf per Modbus verbunden sein – andere Huawei-Anbindungen ausschalten.", "IP des SDongle (Port 502, Unit 1) eintragen – oder direkt WLAN des Wechselrichters: Port 6607, Unit 0. Testen, speichern, Steuern an."], "hinweis": "Im SDongle „Modbus TCP: uneingeschränkt“ freigeben (FusionSolar-App, Installateur-Zugang). Direkt am Wechselrichter-WLAN: Port 6607, Unit 0. Huawei verträgt nur einen Modbus-Client – andere Modbus-Anbindungen abschalten."},
    {"id": "sungrow", "hersteller": "Sungrow", "name": "SH…RT / SH…RS Hybrid", "treiber": "sungrow", "verbindung": "modbus", "port": 502, "unit": 1,
     "hinweis": "Über den WiNet-S-Dongle (aktuelle Firmware) im Heimnetz. Höchste Lade-/Entladeleistung nicht zu hoch einstellen."},
    {"id": "fox_h3", "hersteller": "Fox ESS", "name": "H3 / AIO-H3", "treiber": "fox_h3", "verbindung": "modbus", "port": 502, "unit": 247,
     "hinweis": "LAN-Kabel am Wechselrichter, Modbus TCP aktiv. Über Modbus gehen Normal und Halten – Laden aus dem Netz nicht.", "nur": ["normal", "halten"]},
    {"id": "marstek_gen3", "hersteller": "Marstek", "name": "Venus A / D / E 3.0", "treiber": "marstek", "variante": "gen3", "verbindung": "modbus", "port": 502, "unit": 1,
     "anleitung": ["Venus E 3.0 / A / D: LAN-Kabel anschließen, in der Marstek-App „Modbus“ bzw. „Lokale API“ einschalten.", "IP eintragen (Port 502, Unit 1). Testen, speichern, Steuern an, Probelauf."], "hinweis": "LAN-Anschluss (Venus E 3.0, A, D) oder RS485-WLAN-Wandler (z. B. Elfin EW11, „Modbus TCP Gateway“). „Normal“ gibt dem Speicher seinen Eigenverbrauchs-Modus zurück."},
    {"id": "marstek_gen2", "hersteller": "Marstek", "name": "Venus C / E (Gen 1/2)", "treiber": "marstek", "variante": "gen2", "verbindung": "modbus", "port": 502, "unit": 1,
     "hinweis": "RS485-WLAN-Wandler (z. B. Elfin EW11) am RS485-Port, Modbus TCP Gateway, 115200 Baud 8N1."},
    {"id": "victron", "hersteller": "Victron", "name": "GX-Gerät (Cerbo, Venus OS) mit ESS", "treiber": "victron", "verbindung": "modbus", "port": 502, "unit": 100,
     "anleitung": ["Am GX-Gerät: Einstellungen › Dienste › Modbus TCP an.", "ESS-Modus „Optimiert (ohne BatteryLife)“.", "IP eintragen (Unit 100), testen, speichern, Steuern an."], "hinweis": "Am GX: Einstellungen › Dienste › Modbus TCP an. ESS-Modus „Optimiert“. Halten und Laden laufen über den Mindest-Ladestand."},
    {"id": "fronius_gen24", "hersteller": "Fronius", "name": "Symo / Primo GEN24 Plus mit BYD oder Fronius Reserva", "treiber": "sunspec124", "verbindung": "modbus", "port": 502, "unit": 1,
     "anleitung": ["Fronius Web (IP des Wechselrichters) › Kommunikation › Modbus: „Slave als Modbus TCP“, Port 502, SunSpec „int + SF“, „Wechselrichter-Steuerung über Modbus“ an.", "In Solar.web den Energie-Kosten-Assistenten / Batteriesteuerung ausschalten.", "IP eintragen, testen, speichern, Steuern an."], "hinweis": "Fronius Web › Kommunikation › Modbus: „Slave als Modbus TCP“, „Wechselrichter-Steuerung über Modbus“ erlauben, SunSpec Model Type „int + SF“. In Solar.web den Energie-Kosten-Assistenten ausschalten."},
    {"id": "sunspec", "hersteller": "SunSpec", "name": "anderer Speicher nach SunSpec (Modell 124)", "treiber": "sunspec124", "verbindung": "modbus", "port": 502, "unit": 1,
     "hinweis": "Für Wechselrichter, die das SunSpec-Speichermodell 124 anbieten."},
    {"id": "zendure", "hersteller": "Zendure", "name": "SolarFlow 800 / 800 Pro / 1600 AC+ / 2400 AC, Hyper 2000", "treiber": "zendure", "verbindung": "http", "port": 80,
     "felder": ["host", "sn"],
     "anleitung": ["In der Zendure-App das Gerät einmal zu „HEMS“ hinzufügen und wieder entfernen – das schaltet die lokale Schnittstelle frei.", "IP-Adresse des SolarFlow eintragen (im Router nachsehen) – die Seriennummer liest der Test selbst aus.", "Einen Netz-Zähler (Hauszentrale › Zuordnung „Netz-/PV-Sensor“) zuordnen – die Hauszentrale regelt die Nulleinspeisung.", "Speichern, Steuern an, Probelauf."], "hinweis": "In der Zendure-App „HEMS“ hinzufügen und wieder verlassen – damit ist die lokale Schnittstelle an. Seriennummer steht in der App (wird beim Test auch ausgelesen). Die Hauszentrale regelt die Nulleinspeisung selbst – dafür muss ein Netz-Zähler zugeordnet sein."},
    {"id": "hoymiles_msa2", "hersteller": "Hoymiles", "name": "MS-A2 (Balkonspeicher)", "treiber": "hoymiles_msa2", "verbindung": "mqtt",
     "felder": ["sn"],
     "anleitung": ["Firmware MS-A2 ab V01.05, S-Miles-App ab 2.1.", "In der App: Gerät › Einstellungen › MQTT: deinen Broker eintragen (z. B. Mosquitto in Home Assistant, IP, Port 1883, Benutzer).", "Die Geräte-ID steht im MQTT-Thema (homeassistant/sensor/MSA-…/…) – hier eintragen.", "Testen, speichern, Steuern an, Probelauf (prüft das Vorzeichen)."], "hinweis": "Firmware ab V01.05, S-Miles-App ab 2.1: in der App MQTT auf deinen Broker stellen (z. B. Mosquitto in Home Assistant). Geräte-ID = „MSA-…“ (steht im MQTT-Thema). Beim ersten Mal den Probelauf machen – er prüft das Vorzeichen."},
    {"id": "hoymiles_hybrid", "hersteller": "Hoymiles", "name": "HYS-LV / HAS-LV / HYT-HV Hybrid-Wechselrichter (auch HiBattery)", "treiber": "hoymiles_cloud", "verbindung": "cloud",
     "felder": ["benutzer", "passwort", "sn", "lokal_host", "lokal_steuern"],
     "hinweis": "Steuern über die S-Miles Cloud – wie in der S-Miles-App. Werte wahlweise lokal vom DTU-Stick (IP eintragen: alle 35 s statt alle 5 min aus der Cloud). Mit „Lokal umschalten“ wird die Betriebsart direkt am Stick gesetzt (schneller, ohne Internet), die Cloud springt ein, wenn das nicht klappt. Wichtig: Dein Konto braucht das Recht, die Batterie-Betriebsart zu ändern.",
     "anleitung": [
         "Prüfe in der S-Miles-App (bzw. S-Miles Home): Anlage öffnen › Einstellungen › Batterie. Kannst du dort die Betriebsart (Eigenverbrauch, Wirtschaftlich …) selbst umstellen? Nur dann kann es die Hauszentrale auch.",
         "Geht das nicht oder siehst du nur Werte: Die Anlage liegt meist im Konto deines Installateurs. Bitte ihn, sie dir in S-Miles Installer zu übertragen bzw. dich als Eigentümer mit Bedienrechten einzutragen.",
         "Achte darauf, dass der DTU-Stick am Wechselrichter online ist (in der App aktuelle Werte, nicht „offline“) und die Firmware aktuell ist.",
         "Hier E-Mail und Passwort deines S-Miles-Kontos eintragen. Die Anlagen-Nummer kannst du leer lassen – der Test trägt sie ein.",
         "Schnellere Werte: die IP-Adresse des DTU-Sticks (siehe Router) bei „DTU-Stick lokal“ eintragen. Dann kommen Ladestand und Leistung alle 35 s direkt vom Stick; die Cloud wird nur noch zum Umschalten gebraucht. Nicht schneller als 35 s – sonst kann der Stick die Verbindung zur Cloud verlieren.",
         "„Verbindung testen“: Es müssen Ladestand und Leistung kommen und „Betriebsart änderbar: ja“. Steht dort „nein“, ist es Schritt 2.",
         "Speichern, „Steuern“ an, dann den Probelauf machen. Umschalten dauert über die Cloud 10–30 Sekunden – die Hauszentrale schaltet deshalb nur, wenn sich wirklich etwas ändert.",
     ],
     "nur_info": "Normal = Eigenverbrauch mit deinem Mindest-Ladestand · Halten = Eigenverbrauch mit Reserve auf dem aktuellen Ladestand · Laden = Zwangsladen bis zum Ziel (falls die Anlage es anbietet, sonst Notstrom-Modus)."},
    {"id": "eigen", "hersteller": "Eigene", "name": "anderes Modbus-Gerät – Register selbst eintragen", "treiber": "eigen", "verbindung": "modbus", "port": 502, "unit": 1,
     "hinweis": "Register aus der Modbus-Anleitung des Herstellers: Ladestand, Leistung und je Betriebsart eine Schreibfolge."},
    # ---------------------------------------------------------------- über Home Assistant
    *[
        {"id": f"ha_{k}", "hersteller": h, "name": n, "treiber": None, "verbindung": "ha", "hinweis": t}
        for k, h, n, t in [
            ("hoymiles", "Hoymiles", "andere Hoymiles-Geräte", "HYS/HAS/HYT und MS-A2 gehen direkt (siehe oben); sonst über eine Hoymiles-Anbindung in Home Assistant."),
            ("anker", "Anker", "Solix Solarbank", "Über die Anker-Solix-Anbindung in Home Assistant (Cloud); Steuerung meist über eine Leistungs-Zahl → „Eigene Skripte“."),
            ("ecoflow", "EcoFlow", "PowerStream, Stream, PowerOcean", "Über die EcoFlow-Anbindung in Home Assistant (Cloud oder lokal)."),
            ("sonnen", "sonnen", "sonnenBatterie", "Über die sonnenBatterie-Anbindung in Home Assistant; Steuerung über Betriebsart und Ladeleistung → „Eigene Skripte“."),
            ("e3dc", "E3/DC", "S10 / S10 X / Mini", "Über die E3/DC-Anbindung (RSCP) in Home Assistant; dort gibt es Lade-/Entladesperren → Steuerungsart „Schalter“."),
            ("byd", "BYD", "Battery-Box (am Wechselrichter)", "Gesteuert wird über den Wechselrichter (SMA, Fronius, Kostal, GoodWe …) – diesen auswählen."),
            ("kostal", "Kostal", "Plenticore / Plenticore G3", "Über Modbus TCP (Register selbst) oder die Kostal-Anbindung in Home Assistant."),
            ("goodwe", "GoodWe", "ET / EH / BT / BH", "Über die GoodWe-Anbindung in Home Assistant (lokal); Betriebsart-Auswahl → Steuerungsart „Betriebsart“."),
            ("solaredge", "SolarEdge", "StorEdge / Home Battery", "Über SolarEdge Modbus in Home Assistant; Speichersteuerung über die Betriebsart."),
            ("tesla", "Tesla", "Powerwall", "Über die Tesla-Powerwall-Anbindung in Home Assistant; Reserve-% → Steuerungsart „Reserve“."),
            ("senec", "SENEC", "SENEC.Home", "Über die SENEC-Anbindung in Home Assistant."),
            ("varta", "VARTA", "pulse / element", "Über die VARTA-Anbindung bzw. Modbus TCP."),
            ("growatt", "Growatt", "SPH / MIN / NOAH", "Über die Growatt-Anbindung in Home Assistant."),
            ("deye", "Deye / Sunsynk", "SUN-…-SG Hybrid", "Über Solarman bzw. die Deye-Anbindung in Home Assistant; Ladeprogramm → „Eigene Skripte“."),
            ("solax", "SolaX", "X1 / X3 Hybrid", "Über die SolaX-Modbus-Anbindung in Home Assistant."),
            ("alpha", "Alpha ESS", "SMILE", "Über die Alpha-ESS-Anbindung in Home Assistant."),
            ("sigenergy", "Sigenergy", "SigenStor", "Über Modbus TCP (Register selbst) oder die Sigenergy-Anbindung."),
            ("solarwatt", "Solarwatt", "Battery flex / MyReserve", "Über die Solarwatt-Anbindung in Home Assistant."),
            ("rct", "RCT Power", "Power Storage", "Über die RCT-Power-Anbindung in Home Assistant."),
            ("zendure_cloud", "Zendure", "ältere SolarFlow / Hub 1200 / 2000", "Über die Zendure-Anbindung in Home Assistant (Cloud/MQTT)."),
        ]
    ],
]

WALLBOXEN: list[dict[str, Any]] = [
    {"id": "goe", "hersteller": "go-e", "name": "Charger HOMEfix / HOME+ / Gemini (ab Hardware V3)", "treiber": "goe", "felder": ["host"], "phasen": True,
     "anleitung": ["In der go-e-App: Internet › Erweiterte Einstellungen › „HTTP API v2 aktivieren“ einschalten.", "IP der Wallbox eintragen, testen, speichern.", "Steuern an und Lademodus wählen (PV, Min+PV, Schnell)."]},
    {"id": "keba", "hersteller": "KEBA", "name": "KeContact P30 c-series / x-series", "treiber": "keba", "felder": ["host"], "phasen": False,
     "anleitung": ["Im Gerät den DIP-Schalter für die UDP-Schnittstelle („SmartHome“, DSW1.3) einschalten (Elektrofachkraft, genaue Schalterstellung laut KEBA-Anleitung).", "IP eintragen, testen, speichern. Port 7090 (UDP) darf von keinem anderen Programm belegt sein."]},
    {"id": "alfen", "hersteller": "Alfen", "name": "Eve Single / Double Pro-line", "treiber": "alfen", "felder": ["host", "unit"], "port": 502, "unit": 1, "phasen": True,
     "anleitung": ["Im ACE Service Installer: Load Balancing › „Active Load Balancing“ an, Datenquelle „Energy Management System“, Protokoll „Modbus TCP/IP“ (Lizenz „Active Load Balancing“ nötig).", "Unter „Max. connection timeout“ z. B. 60 s – ohne neuen Befehl fällt die Box auf den Sicherheitsstrom zurück.", "IP eintragen (Unit 1 = Ladepunkt 1), testen, speichern."]},
    {"id": "openwb2", "hersteller": "openWB", "name": "openWB series2 / Pro / Duo (Software 2.x)", "treiber": "openwb2", "felder": ["host", "ladepunkt"], "port": 1502, "unit": 1, "phasen": True,
     "anleitung": ["In der openWB (Software 2.x) die Modbus-Schnittstelle für externe Steuerung (Port 1502) einschalten – Menü je nach Version unter Einstellungen/System. In der openWB selbst kein PV-Laden einstellen, sonst regeln zwei.", "IP und Ladepunkt (1 oder 2) eintragen, testen, speichern."]},
    {"id": "easee", "hersteller": "Easee", "name": "Home / Charge (Cloud)", "treiber": "easee", "felder": ["benutzer", "passwort", "sn"], "phasen": False,
     "anleitung": ["Easee hat keine lokale Schnittstelle – es geht über die Easee-Cloud mit deinem App-Zugang (Telefonnummer oder E-Mail und Passwort).", "Seriennummer der Wallbox (EH……, steht in der App) eintragen, testen, speichern.", "Die Cloud reagiert langsamer: die Hauszentrale ändert den Strom höchstens alle paar Sekunden."]},
    {"id": "ocpp", "hersteller": "OCPP", "name": "andere Wallbox mit OCPP 1.6 (noch nicht direkt)", "treiber": None,
     "anleitung": ["Direkte OCPP-Anbindung ist noch in Arbeit. Bis dahin: Wallbox über ihre Home-Assistant-Anbindung einbinden und als Verbraucher mit Frist (Energieplan) steuern."]},
]

# Bidirektionale Wallboxen (V2H / V2G). Stand Dezember 2026 – die meisten Boxen werden noch über die Hersteller-App bzw.
# das Energiemanagement des Herstellers gesteuert. Offen ansprechbar sind sie über eigene Register (Modbus), MQTT oder HTTP.
BIDI_ANL_ALLG = "Ohne „steuern“ liest die Hauszentrale nur mit; die Box bleibt in ihrer eigenen Automatik."
BIDI: list[dict[str, Any]] = [
    {"id": "bidi_register", "hersteller": "Eigene Register", "name": "jede Box mit Modbus TCP (Register aus der Hersteller-Unterlage)", "treiber": "bidi_register", "felder": ["host", "port", "unit"], "port": 502, "unit": 1,
     "anleitung": ["In der Box (bzw. ihrem Installateur-Menü) den Modbus-TCP-Server einschalten – oft ab Werk aus.", "Aus der Modbus-Unterlage des Herstellers eintragen: Register für Leistung, Auto-Ladestand, „Auto steckt“ und die Leistungs-Vorgabe (Vorzeichen beachten: + laden / − entladen, sonst „laden_positiv“: false).", "Falls die Box eine Freigabe oder ein Lebenszeichen braucht: unter „start“ als [Register, Typ, Wert] eintragen; „stopp“ wird bei 0 W gesendet.", "Testen, speichern – erst nur lesen lassen, dann „steuern“ einschalten.", BIDI_ANL_ALLG]},
    {"id": "bidi_mqtt", "hersteller": "MQTT", "name": "Box oder Brücke mit MQTT (z. B. eigene OCPP-Brücke, Node-RED, ESP)", "treiber": "bidi_mqtt", "felder": [],
     "anleitung": ["MQTT in Home Assistant eingerichtet haben (Mosquitto).", "Themen eintragen: Leistung (W), Ladestand (%), steckt (1/0) – und das Thema, auf das die Hauszentrale die Vorgabe in W schickt (+ laden / − entladen).", "Kommen die Werte als JSON, das Feld unter „json_feld“ angeben.", BIDI_ANL_ALLG]},
    {"id": "bidi_http", "hersteller": "HTTP", "name": "Box mit lokaler REST-Schnittstelle (JSON)", "treiber": "bidi_http", "felder": [],
     "anleitung": ["Adresse zum Lesen (liefert JSON) und Pfade zu den Werten eintragen, z. B. „data.power“ oder „nrg.11“.", "Adresse für die Vorgabe mit {w} als Platzhalter, z. B. http://192.168.1.50/api/set?power={w}.", BIDI_ANL_ALLG]},
    {"id": "kathrein_kwb", "hersteller": "Kathrein", "name": "KWB (AC, ISO 15118-20) – Modbus-Server", "treiber": "bidi_register", "felder": ["host", "port", "unit"], "port": 502, "unit": 1,
     "hinweis": "Die KWB hat einen Modbus-TCP-Server (ab Werk aus, nur Holding-Register). Die Register stehen im „Kathrein ModBus-Server Register-Mapping“ – ob dort eine Entlade-Vorgabe freigegeben ist, hängt von der Firmware ab.",
     "anleitung": ["Im Web-Menü der KWB den Modbus-Server einschalten (Port 502).", "Register aus dem Kathrein-Mapping in die Vorlage übernehmen.", "Erst nur lesen (steuern aus), Werte prüfen, dann steuern."]},
    {"id": "quasar2", "hersteller": "Wallbox", "name": "Quasar 2 (DC, CCS)", "treiber": None,
     "hinweis": "V2H wird bisher über die Wallbox-App mit einem passenden Zähler eingeschaltet; eine offene Schnittstelle für eine Entlade-Vorgabe ist nicht veröffentlicht. Laut Hersteller läuft V2H nicht gleichzeitig mit „Solar Charging“.",
     "nur_info": "Bis es eine offene Schnittstelle gibt: Quasar in der eigenen Automatik lassen. Liefert eine Brücke die Werte per MQTT, „MQTT“ wählen – die Hauszentrale rechnet das Auto dann im Plan mit."},
    {"id": "bmw_pro", "hersteller": "BMW", "name": "Wallbox Professional (DC, BMW Neue Klasse)", "treiber": None,
     "hinweis": "Gesteuert über BMW bzw. das Energiemanagement des Partners (z. B. E.ON, SOLARWATT). Keine offene lokale Schnittstelle bekannt.",
     "nur_info": "Box in der Hersteller-Steuerung lassen. Sobald Werte per Modbus/MQTT lesbar sind, eine der offenen Varianten wählen."},
    {"id": "e3dc_edisn", "hersteller": "E3/DC", "name": "EDISN (DC)", "treiber": None,
     "hinweis": "Läuft im E3/DC-Energiemanagement zusammen mit dem Hauskraftwerk.", "nur_info": "Das E3/DC-System regelt selbst. Den Hausspeicher bindest du wie gewohnt an; die Box bleibt beim E3/DC-System."},
    {"id": "ambicharge", "hersteller": "Ambibox", "name": "ambiCHARGE (DC)", "treiber": None,
     "hinweis": "Steuerung über die Ambibox-Plattform. Ob eine lokale Schnittstelle (z. B. Modbus/EEBUS) freigeschaltet ist, beim Hersteller erfragen.", "nur_info": "Gibt es Modbus-Register: „Eigene Register“ wählen."},
    {"id": "salia_bidi", "hersteller": "SALIA / Mobilize", "name": "bidirektionale AC-Box (z. B. Mobilize PowerBox Verso)", "treiber": None,
     "hinweis": "AC-bidirektional, an bestimmte Fahrzeuge gebunden (z. B. VW ID. ab Software 3.5, Renault 5).", "nur_info": "Steuerung über das Hersteller-System. Mit offenen Registern: „Eigene Register“."},
]

WAERMEPUMPEN_MODBUS: list[dict[str, Any]] = [
    {"id": "lambda", "hersteller": "Lambda / Zewotherm", "name": "EU-L-Serie – bekommt den PV-Überschuss", "treiber": "lambda", "port": 502, "unit": 1,
     "anleitung": ["Am Display: Einstellungen › Modbus TCP an (ggf. vom Lambda-Service freischalten lassen).", "E-Manager: Kommunikationsart „ModBus Client“, Messpunkt „E-Eintrag“ (Überschuss positiv).", "IP eintragen, testen, speichern, Steuern an. Die Hauszentrale meldet laufend den Überschuss – auch 0, sonst zeigt die Lambda „E-Manager ungültiger Wert“."]},
    {"id": "idm", "hersteller": "iDM", "name": "Navigator 2.0 – bekommt den PV-Überschuss", "treiber": "idm", "port": 502, "unit": 1,
     "anleitung": ["Navigator: Modbus TCP aktivieren (Fachmann-Ebene, feste IP).", "PV-Signal auf „Gebäudeleittechnik/Smartfox“ stellen.", "IP eintragen, testen, speichern, Steuern an."]},
    {"id": "stiebel_sg", "hersteller": "Stiebel Eltron", "name": "WPM mit ISG (plus/Connect, Modbus) – SG-Ready über Modbus", "treiber": "stiebel_sg", "port": 502, "unit": 1,
     "anleitung": ["Im ISG die Modbus-Erweiterung installiert haben (ggf. Stiebel-Service fragen).", "ISG › Einstellungen › Energiemanagement: SG Ready „EIN“, Eingang „Modbus“.", "Die Wärmepumpe im Automatik-/Programmbetrieb lassen – im Komfort-Betrieb ignoriert sie SG Ready.", "IP des ISG eintragen, testen, speichern, Steuern an."]},
    {"id": "nibe_sg", "hersteller": "NIBE", "name": "S-Serie (S1155/S1255/S2125 + SMO S40 …) – SG-Ready über Modbus", "treiber": "nibe_sg", "port": 502, "unit": 1,
     "anleitung": ["Firmware 4.13 oder neuer.", "Menü 7.5.9: Modbus TCP/IP an.", "Menü 4.2.3: „SG-Ready über API aktivieren“ an; in Menü 7.4 „SG-Ready A/B“ NICHT belegen.", "IP eintragen, testen, speichern, Steuern an."]},
]

WAERMEPUMPEN: list[dict[str, Any]] = [
    {"id": h.lower().replace(" ", "_").replace("/", "_"), "hersteller": h, "sg": sg, "werte": w, "hinweis": t}
    for h, sg, w, t in [
        ("Viessmann", True, "ViCare (Cloud) in Home Assistant", "Vitocal: SG-Ready-Eingang am Regler; Werte über ViCare."),
        ("Vaillant", True, "myVAILLANT (Cloud) oder eBUS-Adapter (lokal)", "aroTHERM: SG-Ready-Kontakte laut Installationsanleitung; lokal auch über einen eBUS-Adapter."),
        ("Bosch / Buderus / Junkers", True, "EMS-ESP (lokal) oder Bosch-Cloud", "SG-Ready-Eingang an der Inneneinheit; EMS-ESP liest fast alle Werte lokal."),
        ("Stiebel Eltron", True, "ISG (lokal, Modbus) – direkt anbindbar", "SG-Ready direkt über Modbus (Geräte › Wärmepumpe direkt) oder über den Regler-Eingang."),
        ("NIBE", True, "S-Serie: Modbus TCP – direkt anbindbar", "S-Serie: SG-Ready direkt über Modbus (Geräte › Wärmepumpe direkt); F-Serie: SG-Ready-Eingang (AUX)."),
        ("Daikin", True, "Onecta (Cloud) oder ESPAltherma (lokal)", "Altherma: SG-Ready über die optionale Digital-I/O-Platine."),
        ("Panasonic", True, "HeishaMon (lokal, MQTT) oder Aquarea Smart Cloud", "Aquarea: SG-Ready über die optionale Zusatzplatine; HeishaMon liest und steuert lokal."),
        ("Mitsubishi Electric", True, "MELCloud in Home Assistant", "Ecodan: SG-Ready über zwei Eingänge am FTC-Regler (siehe Anleitung)."),
        ("Samsung", True, "Modbus-Schnittstelle (lokal, Zubehör)", "EHS: SG-Ready laut Installationsanleitung."),
        ("LG", True, "Modbus (lokal)", "Therma V: SG-Ready laut Installationsanleitung."),
        ("Wolf", True, "Wolf Smartset (Cloud) / ISM7 (lokal)", "CHA: SG-Ready über den Regler."),
        ("Alpha Innotec / Novelan", True, "Luxtronik (lokal)", "SG-Ready über die EVU-Sperre und einen Zusatzeingang."),
        ("Lambda", True, "Modbus TCP – direkt anbindbar", "bekommt den PV-Überschuss direkt (Geräte › Wärmepumpe direkt)."),
        ("iDM", True, "Modbus TCP – direkt anbindbar", "bekommt den PV-Überschuss direkt (Geräte › Wärmepumpe direkt)."),
        ("Kermi", True, "x-center Modbus (lokal)", ""),
        ("Waterkotte", True, "EcoTouch (lokal)", ""),
        ("Ochsner", True, "OTE (lokal)", ""),
        ("Weishaupt", True, "WCM / eBUS", ""),
        ("Heliotherm", True, "Modbus (lokal)", ""),
        ("Remeha / Hoval / Dimplex / andere", True, "je nach Hersteller", "SG-Ready ist bei fast allen Wärmepumpen seit 2013 Pflicht für das Label."),
    ]
]


def katalog() -> dict[str, Any]:
    from .bidi import v2g_hinweis

    return {"speicher": SPEICHER, "waermepumpen": WAERMEPUMPEN, "wallboxen": WALLBOXEN, "wp_modbus": WAERMEPUMPEN_MODBUS, "bidi": BIDI, "v2g_hinweis": v2g_hinweis()}
