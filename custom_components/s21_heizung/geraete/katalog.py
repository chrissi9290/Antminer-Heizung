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
     "hinweis": "Am Wechselrichter Modbus TCP einschalten (Benutzeroberfläche › Geräteparameter › Kommunikation). Im SMA-Portal „Prognosebasiertes Laden“ ausschalten, sonst steuern zwei."},
    {"id": "sma_storage", "hersteller": "SMA", "name": "Sunny Boy Storage 2.5 / 3.7 – 6.0", "treiber": "sma_storage", "verbindung": "modbus", "port": 502, "unit": 3,
     "hinweis": "Modbus TCP am Speicher-Wechselrichter einschalten. Die Hauszentrale gibt die Leistung vor und regelt selbst nach."},
    {"id": "huawei", "hersteller": "Huawei", "name": "SUN2000 mit LUNA2000", "treiber": "huawei", "verbindung": "modbus", "port": 502, "unit": 1,
     "hinweis": "Im SDongle „Modbus TCP: uneingeschränkt“ freigeben (FusionSolar-App, Installateur-Zugang). Direkt am Wechselrichter-WLAN: Port 6607, Unit 0. Huawei verträgt nur einen Modbus-Client – andere Modbus-Anbindungen abschalten."},
    {"id": "sungrow", "hersteller": "Sungrow", "name": "SH…RT / SH…RS Hybrid", "treiber": "sungrow", "verbindung": "modbus", "port": 502, "unit": 1,
     "hinweis": "Über den WiNet-S-Dongle (aktuelle Firmware) im Heimnetz. Höchste Lade-/Entladeleistung nicht zu hoch einstellen."},
    {"id": "fox_h3", "hersteller": "Fox ESS", "name": "H3 / AIO-H3", "treiber": "fox_h3", "verbindung": "modbus", "port": 502, "unit": 247,
     "hinweis": "LAN-Kabel am Wechselrichter, Modbus TCP aktiv. Über Modbus gehen Normal und Halten – Laden aus dem Netz nicht.", "nur": ["normal", "halten"]},
    {"id": "marstek_gen3", "hersteller": "Marstek", "name": "Venus A / D / E 3.0", "treiber": "marstek", "variante": "gen3", "verbindung": "modbus", "port": 502, "unit": 1,
     "hinweis": "LAN-Anschluss (Venus E 3.0, A, D) oder RS485-WLAN-Wandler (z. B. Elfin EW11, „Modbus TCP Gateway“). „Normal“ gibt dem Speicher seinen Eigenverbrauchs-Modus zurück."},
    {"id": "marstek_gen2", "hersteller": "Marstek", "name": "Venus C / E (Gen 1/2)", "treiber": "marstek", "variante": "gen2", "verbindung": "modbus", "port": 502, "unit": 1,
     "hinweis": "RS485-WLAN-Wandler (z. B. Elfin EW11) am RS485-Port, Modbus TCP Gateway, 115200 Baud 8N1."},
    {"id": "victron", "hersteller": "Victron", "name": "GX-Gerät (Cerbo, Venus OS) mit ESS", "treiber": "victron", "verbindung": "modbus", "port": 502, "unit": 100,
     "hinweis": "Am GX: Einstellungen › Dienste › Modbus TCP an. ESS-Modus „Optimiert“. Halten und Laden laufen über den Mindest-Ladestand."},
    {"id": "fronius_gen24", "hersteller": "Fronius", "name": "Symo / Primo GEN24 Plus mit BYD oder Fronius Reserva", "treiber": "sunspec124", "verbindung": "modbus", "port": 502, "unit": 1,
     "hinweis": "Fronius Web › Kommunikation › Modbus: „Slave als Modbus TCP“, „Wechselrichter-Steuerung über Modbus“ erlauben, SunSpec Model Type „int + SF“. In Solar.web den Energie-Kosten-Assistenten ausschalten."},
    {"id": "sunspec", "hersteller": "SunSpec", "name": "anderer Speicher nach SunSpec (Modell 124)", "treiber": "sunspec124", "verbindung": "modbus", "port": 502, "unit": 1,
     "hinweis": "Für Wechselrichter, die das SunSpec-Speichermodell 124 anbieten."},
    {"id": "zendure", "hersteller": "Zendure", "name": "SolarFlow 800 / 800 Pro / 1600 AC+ / 2400 AC, Hyper 2000", "treiber": "zendure", "verbindung": "http", "port": 80,
     "felder": ["host", "sn"],
     "hinweis": "In der Zendure-App „HEMS“ hinzufügen und wieder verlassen – damit ist die lokale Schnittstelle an. Seriennummer steht in der App (wird beim Test auch ausgelesen). Die Hauszentrale regelt die Nulleinspeisung selbst – dafür muss ein Netz-Zähler zugeordnet sein."},
    {"id": "hoymiles_msa2", "hersteller": "Hoymiles", "name": "MS-A2 (Balkonspeicher)", "treiber": "hoymiles_msa2", "verbindung": "mqtt",
     "felder": ["sn"],
     "hinweis": "Firmware ab V01.05, S-Miles-App ab 2.1: in der App MQTT auf deinen Broker stellen (z. B. Mosquitto in Home Assistant). Geräte-ID = „MSA-…“ (steht im MQTT-Thema). Beim ersten Mal den Probelauf machen – er prüft das Vorzeichen."},
    {"id": "eigen", "hersteller": "Eigene", "name": "anderes Modbus-Gerät – Register selbst eintragen", "treiber": "eigen", "verbindung": "modbus", "port": 502, "unit": 1,
     "hinweis": "Register aus der Modbus-Anleitung des Herstellers: Ladestand, Leistung und je Betriebsart eine Schreibfolge."},
    # ---------------------------------------------------------------- über Home Assistant
    *[
        {"id": f"ha_{k}", "hersteller": h, "name": n, "treiber": None, "verbindung": "ha", "hinweis": t}
        for k, h, n, t in [
            ("hoymiles", "Hoymiles", "HiBattery, HYT, MS-A2 über die Cloud", "Mit der Hoymiles-Anbindung in Home Assistant oder (MS-A2) direkt per MQTT – siehe oben."),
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

WAERMEPUMPEN: list[dict[str, Any]] = [
    {"id": h.lower().replace(" ", "_").replace("/", "_"), "hersteller": h, "sg": sg, "werte": w, "hinweis": t}
    for h, sg, w, t in [
        ("Viessmann", True, "ViCare (Cloud) in Home Assistant", "Vitocal: SG-Ready-Eingang am Regler; Werte über ViCare."),
        ("Vaillant", True, "myVAILLANT (Cloud) oder eBUS-Adapter (lokal)", "aroTHERM: SG-Ready-Kontakte laut Installationsanleitung; lokal auch über einen eBUS-Adapter."),
        ("Bosch / Buderus / Junkers", True, "EMS-ESP (lokal) oder Bosch-Cloud", "SG-Ready-Eingang an der Inneneinheit; EMS-ESP liest fast alle Werte lokal."),
        ("Stiebel Eltron", True, "ISG web (lokal, Modbus) – in Home Assistant enthalten", "SG-Ready über die ISG oder den Regler-Eingang."),
        ("NIBE", True, "NIBE Modbus (lokal) oder myUplink", "SG-Ready-Eingang (AUX) am Regler; S-Serie mit Modbus TCP."),
        ("Daikin", True, "Onecta (Cloud) oder ESPAltherma (lokal)", "Altherma: SG-Ready über die optionale Digital-I/O-Platine."),
        ("Panasonic", True, "HeishaMon (lokal, MQTT) oder Aquarea Smart Cloud", "Aquarea: SG-Ready über die optionale Zusatzplatine; HeishaMon liest und steuert lokal."),
        ("Mitsubishi Electric", True, "MELCloud in Home Assistant", "Ecodan: SG-Ready über zwei Eingänge am FTC-Regler (siehe Anleitung)."),
        ("Samsung", True, "Modbus-Schnittstelle (lokal, Zubehör)", "EHS: SG-Ready laut Installationsanleitung."),
        ("LG", True, "Modbus (lokal)", "Therma V: SG-Ready laut Installationsanleitung."),
        ("Wolf", True, "Wolf Smartset (Cloud) / ISM7 (lokal)", "CHA: SG-Ready über den Regler."),
        ("Alpha Innotec / Novelan", True, "Luxtronik (lokal)", "SG-Ready über die EVU-Sperre und einen Zusatzeingang."),
        ("Lambda", True, "Modbus TCP (lokal)", "kann zusätzlich den PV-Überschuss direkt bekommen."),
        ("iDM", True, "Modbus TCP (lokal)", "kann zusätzlich den PV-Überschuss direkt bekommen."),
        ("Kermi", True, "x-center Modbus (lokal)", ""),
        ("Waterkotte", True, "EcoTouch (lokal)", ""),
        ("Ochsner", True, "OTE (lokal)", ""),
        ("Weishaupt", True, "WCM / eBUS", ""),
        ("Heliotherm", True, "Modbus (lokal)", ""),
        ("Remeha / Hoval / Dimplex / andere", True, "je nach Hersteller", "SG-Ready ist bei fast allen Wärmepumpen seit 2013 Pflicht für das Label."),
    ]
]


def katalog() -> dict[str, Any]:
    return {"speicher": SPEICHER, "waermepumpen": WAERMEPUMPEN}
