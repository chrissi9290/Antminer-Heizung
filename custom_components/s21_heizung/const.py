"""Konstanten für die Antminer-Heizung-Integration (Domain bleibt s21_heizung für bestehende Installationen)."""

from typing import Any

DOMAIN = "s21_heizung"
VERSION = "8.1.0"

PANEL_URL = "s21-heizung"
PANEL_COMPONENT = "s21-heizung-panel"
PANEL_TITLE = "Hauszentrale"
PANEL_ICON = "mdi:home-lightning-bolt"
STATIC_URL = "/s21_heizung_static"

ANY_ONOFF = ["switch", "binary_sensor", "input_boolean", "sensor"]

# Rollen je Gruppe: (Schlüssel, Vorgabe-Entity, erlaubte Domains, Label DE, Label EN)
GROUPS: dict[str, list[tuple[str, str, list[str], str, str]]] = {
    "anlage": [
        ("puffer_oben", "sensor.shelly1pmg4_e4b063786bc0_temperatur_2", ["sensor"], "Puffer 2 oben (Miner-Puffer)", "Buffer 2 top"),
        ("puffer_unten", "sensor.shelly1pmg4_e4b063786bc0_temperatur_3", ["sensor"], "Puffer 2 unten (Miner-Puffer)", "Buffer 2 bottom"),
        ("wasser1", "sensor.shelly1pmg4_e4b063786bc0_temperatur_4", ["sensor"], "Wasser Miner 1", "Miner water 1"),
        ("wasser2", "sensor.shelly1pmg4_e4b063786bc0_temperatur_5", ["sensor"], "Wasser Miner 2", "Miner water 2"),
        ("miner_vl", "", ["sensor"], "Miner Vorlauf → Wärmetauscher (warm, optional)", "Miner flow to heat exchanger (hot)"),
        ("miner_rl", "", ["sensor"], "Miner Rücklauf ← Wärmetauscher (kalt, optional)", "Miner return from heat exchanger (cold)"),
        ("wt_vl", "", ["sensor"], "Wärmetauscher → Puffer Vorlauf (optional)", "Heat exchanger to buffer flow"),
        ("wt_rl", "", ["sensor"], "Puffer → Wärmetauscher Rücklauf (optional)", "Buffer to heat exchanger return"),
        ("leistung", "sensor.miner_zyber_leistung", ["sensor"], "Miner-Leistung (gemessen)", "Miner power (measured)"),
        ("netz", "", ["sensor"], "Netz-/PV-Sensor (Rohwert in W oder kW)", "Grid/PV sensor (raw, W or kW)"),
        ("netz_bezug_kwh", "", ["sensor"], "Stromzähler Bezug (kWh-Zählerstand, z. B. Lesekopf – optional)", "Grid meter import (kWh)"),
        ("netz_einsp_kwh", "", ["sensor"], "Stromzähler Einspeisung (kWh-Zählerstand, optional)", "Grid meter export (kWh)"),
        ("pv", "sensor.s21_heizung_pv_ueberschuss", ["sensor"], "PV-Überschuss (positiv, von der Integration berechnet)", "PV surplus (positive, computed)"),
        ("durchfluss", "", ["sensor"], "Durchfluss Miner-Kreis (optional, l/min oder l/h)", "Flow miner loop (optional)"),
        ("kuehlpumpe", "switch.shelly1pm_e89f6d866c0e", ["switch"], "Umwälzpumpe Miner (läuft im Pufferbetrieb)", "Cooler pump"),
        ("aufstell_temp", "", ["sensor"], "Temperatur im Aufstellraum des Miners (optional)", "Miner room temperature (optional)"),
        ("abluft_klappe", "", ["switch", "input_boolean"], "Abluft-Klappe/-Lüfter: an = Abwärme ins Haus (optional)", "Exhaust flap: on = heat into the house"),
        ("abluft_raum", "", ["sensor"], "Raumtemperatur für die Abluft-Klappe (optional)", "Room temperature for the exhaust flap"),
    ],
    "heizung": [
        ("puffer1_oben", "", ["sensor"], "Puffer 1 oben (optional)", "Buffer 1 top (optional)"),
        ("puffer1_unten", "", ["sensor"], "Puffer 1 unten (optional)", "Buffer 1 bottom (optional)"),
        ("puffer1_mitte", "", ["sensor"], "Puffer 1 Mitte (optional – für Öl/Wärmepumpe)", "Buffer 1 middle (optional)"),
        ("puffer_mitte", "", ["sensor"], "Puffer 2 Mitte (optional – für Öl/Wärmepumpe)", "Buffer 2 middle (optional)"),
        ("oel_freigabe", "", ["switch", "input_boolean"], "Öl-Freigabe (Shelly in T2: EIN = Öl frei, AUS = gesperrt)", "Oil boiler enable (relay: on = enabled)"),
        ("kamin_temp", "", ["sensor"], "Kamin Kesseltemperatur (z. B. Resol VBus über ESPHome)", "Stove boiler temperature"),
        ("kamin_heiss", "", ["sensor"], "Kamin Wasser heiß (zum Puffer)", "Stove hot water (to buffer)"),
        ("kamin_kalt", "", ["sensor"], "Kamin Wasser kalt (vom Puffer)", "Stove cold water (from buffer)"),
        ("kamin_pumpe", "", ANY_ONOFF, "Kamin Pumpe / Relais (an/aus oder Drehzahl % vom Resol)", "Stove pump / relay"),
        ("kamin_waerme", "", ["sensor"], "Kamin Wärmemenge gesamt (kWh, optional)", "Stove heat quantity (kWh, optional)"),
        ("oel_vorlauf", "", ["sensor"], "Kessel: Puffer → Kessel (Vorlauf)", "Boiler: buffer → boiler"),
        ("oel_ruecklauf", "", ["sensor"], "Kessel: Heizkörper → Puffer (Rücklauf)", "Boiler: radiators → buffer"),
        ("oel_leistung", "", ["sensor"], "Kessel Stromaufnahme (Shelly, W)", "Boiler power draw (W)"),
        ("oel_brenner", "", ANY_ONOFF, "Brenner läuft (optional, statt Stromaufnahme)", "Burner running (optional)"),
        ("gas_zaehler", "", ["sensor"], "Gaszähler (m³ oder kWh, optional)", "Gas meter (m³ or kWh, optional)"),
        ("ventil", "cover.ventil_heizung", ["cover", "switch", "binary_sensor", "input_boolean"], "Dreiwegeventil Puffer/Regulär", "3-way valve"),
        ("zirkpumpe", "switch.shellyplugmg3_70af09e48ebc", ["switch", "binary_sensor"], "Zirkulationspumpe Heizkreis", "Heating circulation pump"),
        ("aussentemp", "", ["sensor", "weather"], "Außentemperatur (optional)", "Outdoor temperature (optional)"),
        ("heiz_vorlauf", "", ["sensor"], "Heizung Vorlauf (zu den Heizkörpern)", "Heating flow (to radiators)"),
        ("heiz_ruecklauf", "", ["sensor"], "Heizung Rücklauf (von den Heizkörpern)", "Heating return (from radiators)"),
        ("puffer_heiz_vorlauf", "", ["sensor"], "Puffer → Heizung (Vorlauf aus dem Puffer)", "Buffer → heating (flow from buffer)"),
        ("heiz_durchfluss", "", ["sensor"], "Durchfluss Heizkreis (optional, l/h oder l/min)", "Heating circuit flow (optional)"),
        ("oel_fuellstand", "", ["sensor"], "Öltank Füllstand (optional, Liter oder %)", "Oil tank level (optional, l or %)"),
        ("oel_abstand", "", ["sensor"], "Öltank Ultraschall-Abstand (cm von oben – die Hauszentrale rechnet mit der Tankform in Liter)", "Oil tank ultrasonic distance (cm)"),
        ("hk_vorlauf", "", ["sensor"], "Heizkreis Vorlauf (ohne Puffer: Miner → Heizkörper)", "Heating flow (no buffer)"),
        ("hk_ruecklauf", "", ["sensor"], "Heizkreis Rücklauf (ohne Puffer: Heizkörper → Miner)", "Heating return (no buffer)"),
    ],
    "prognose": [
        ("pv_prognose_rest", "sensor.energy_production_today_remaining", ["sensor"], "PV-Prognose heute noch (kWh)", "PV forecast remaining today (kWh)"),
        ("pv_prognose_morgen", "sensor.energy_production_tomorrow", ["sensor"], "PV-Prognose morgen (kWh)", "PV forecast tomorrow (kWh)"),
        ("strompreis_dyn", "", ["sensor"], "Dynamischer Strompreis (optional – Tibber, Nord Pool, EPEX Spot, aWATTar …)", "Dynamic electricity price (optional)"),
    ],
    "solar": [
        ("pv_erzeugung", "", ["sensor"], "PV-Erzeugung Solaranlage 1 (W)", "PV production (W, optional)"),
        ("pv2_erzeugung", "", ["sensor"], "PV-Erzeugung Solaranlage 2 (W)", "PV production 2 (W, optional)"),
        ("pv3_erzeugung", "", ["sensor"], "PV-Erzeugung Solaranlage 3 (W)", "PV production 3 (W, optional)"),
        ("pv4_erzeugung", "", ["sensor"], "PV-Erzeugung Solaranlage 4 (W)", "PV production 4 (W, optional)"),
        ("pv5_erzeugung", "", ["sensor"], "PV-Erzeugung Solaranlage 5 (W)", "PV production 5 (W, optional)"),
        ("haus_verbrauch", "", ["sensor"], "Hausverbrauch gesamt (W, optional – sonst berechnet)", "House consumption (W, optional)"),
        ("pv_prognose_heute", "sensor.energy_production_today", ["sensor"], "PV-Prognose heute gesamt (kWh, optional)", "PV forecast today total (kWh)"),
        ("pv_prognose_jetzt", "sensor.power_production_now", ["sensor"], "PV-Prognose Leistung jetzt (W, optional)", "PV forecast power now (W)"),
        ("speicher_soc", "", ["sensor"], "Speicher 1 Ladestand (%)", "Battery 1 SOC (%)"),
        ("speicher_leistung", "", ["sensor"], "Speicher 1 Leistung (W – Vorzeichen unter Einstellungen › Hausspeicher)", "Battery 1 power (W, charge positive)"),
        ("speicher2_soc", "", ["sensor"], "Speicher 2 Ladestand (%, optional)", "Battery 2 SOC (%)"),
        ("speicher2_leistung", "", ["sensor"], "Speicher 2 Leistung (W – Vorzeichen unter Einstellungen › Hausspeicher)", "Battery 2 power (W)"),
        ("speicher3_soc", "", ["sensor"], "Speicher 3 Ladestand (%, optional)", "Battery 3 SOC (%)"),
        ("speicher3_leistung", "", ["sensor"], "Speicher 3 Leistung (W – Vorzeichen unter Einstellungen › Hausspeicher)", "Battery 3 power (W)"),
        ("netz_ausfall", "", ANY_ONOFF, "Netz ausgefallen / Inselbetrieb (an = Stromausfall, optional)", "Grid outage / island mode"),
        ("netz_spannung", "", ["sensor"], "Netzspannung (V, optional – unter der Grenze = Stromausfall)", "Grid voltage (V)"),
        ("speicher4_soc", "", ["sensor"], "Speicher 4 Ladestand (%, optional)", "Battery 4 SOC (%)"),
        ("speicher4_leistung", "", ["sensor"], "Speicher 4 Leistung (W – Vorzeichen unter Einstellungen › Hausspeicher)", "Battery 4 power (W)"),
        ("speicher5_soc", "", ["sensor"], "Speicher 5 Ladestand (%, optional)", "Battery 5 SOC (%)"),
        ("speicher5_leistung", "", ["sensor"], "Speicher 5 Leistung (W – Vorzeichen unter Einstellungen › Hausspeicher)", "Battery 5 power (W)"),
        ("netzladen_schalter", "", ["switch", "input_boolean", "script"], "Speicher aus dem Netz laden (Schalter, optional)", "Charge battery from grid (switch)"),
        ("akku_entladesperre", "", ["switch", "input_boolean"], "Speicher: Entladen sperren (Schalter, an = nicht entladen)", "Battery: block discharge (switch)"),
        ("akku_modus", "", ["select", "input_select"], "Speicher: Betriebsart (Auswahl-Entität des Wechselrichters)", "Battery: operating mode (select)"),
        ("akku_reserve", "", ["number", "input_number"], "Speicher: Reserve / Mindest-Ladestand (%)", "Battery: reserve / minimum SOC (%)"),
        ("akku_skript_normal", "", ["script"], "Speicher: Skript „Normal“ (Eigenverbrauch)", "Battery: script normal"),
        ("akku_skript_halten", "", ["script"], "Speicher: Skript „Halten“ (nicht entladen)", "Battery: script hold"),
        ("akku_skript_laden", "", ["script"], "Speicher: Skript „Aus dem Netz laden“", "Battery: script charge from grid"),
    ],
    "miner": [
        ("miner_switch", "switch.s21_active", ["switch"], "Miner 1 an/aus", "Miner on/off"),
        ("power_limit", "number.s21_power_limit", ["number"], "Leistungsziel (Power Limit)", "Power limit"),
        ("hashrate", "sensor.s21_hashrate", ["sensor"], "Hashrate", "Hashrate"),
        ("expected_hashrate", "sensor.s21_expected_hashrate", ["sensor"], "Soll-Hashrate", "Expected hashrate"),
        ("efficiency", "sensor.s21_efficiency", ["sensor"], "Effizienz", "Efficiency"),
        ("avg_temp", "sensor.s21_average_temperature", ["sensor"], "Ø Temperatur", "Average temperature"),
        ("fluid_temp", "sensor.s21_fluid_temperature", ["sensor"], "Kühlmittel laut Miner", "Fluid temperature"),
        ("chips", "sensor.s21_total_active_chips", ["sensor"], "Aktive Chips gesamt", "Active chips"),
        ("pool", "sensor.s21_active_pool", ["sensor"], "Pool", "Pool"),
        ("accepted", "sensor.s21_pool_accepted_shares", ["sensor"], "Shares angenommen", "Accepted shares"),
        ("rejected", "sensor.s21_pool_rejected_shares", ["sensor"], "Shares abgelehnt", "Rejected shares"),
        ("uptime", "sensor.s21_uptime", ["sensor"], "Laufzeit", "Uptime"),
        ("btc_kurs", "", ["sensor"], "Bitcoin-Kurs in € (optional, sonst live von mempool.space)", "Bitcoin price EUR (optional)"),
    ],
    "boards": [
        *[
            (f"board{n}_{key}", f"sensor.s21_board_{n - 1}_{suffix}", ["sensor"], f"Board {n} {de}", f"Board {n} {en}")
            for n in (1, 2, 3)
            for key, suffix, de, en in (
                ("temp", "temperature", "Temperatur", "temperature"),
                ("hash", "hashrate", "Hashrate", "hashrate"),
                ("freq", "frequency", "Frequenz", "frequency"),
                ("volt", "voltage", "Spannung", "voltage"),
                ("chips", "working_chips", "aktive Chips", "working chips"),
            )
        ],
        *[(f"fan{n}", f"sensor.s21_fan_{n - 1}_rpm", ["sensor"], f"Lüfter {n}", f"Fan {n}") for n in (1, 2, 3, 4)],
    ],
    **{
        f"miner{k}": [
            (f"m{k}_switch", "", ["switch"], f"Miner {k} an/aus", f"Miner {k} on/off"),
            (f"m{k}_power_limit", "", ["number"], f"Miner {k} Leistungsziel (Power Limit)", f"Miner {k} power limit"),
            (f"m{k}_leistung", "", ["sensor"], f"Miner {k} Leistung gemessen (optional)", f"Miner {k} power"),
            (f"m{k}_hashrate", "", ["sensor"], f"Miner {k} Hashrate", f"Miner {k} hashrate"),
            (f"m{k}_avg_temp", "", ["sensor"], f"Miner {k} Ø Temperatur", f"Miner {k} avg temperature"),
            (f"m{k}_efficiency", "", ["sensor"], f"Miner {k} Effizienz", f"Miner {k} efficiency"),
            (f"m{k}_chips", "", ["sensor"], f"Miner {k} aktive Chips", f"Miner {k} active chips"),
            (f"m{k}_wasser", "", ["sensor"], f"Miner {k} Wassertemperatur (optional, für Notaus)", f"Miner {k} water temp"),
        ]
        for k in (2, 3, 4)
    },
    "waermequellen": [
        ("wp_sg1", "", ["switch", "input_boolean"], "Wärmepumpe SG-Ready Kontakt 1 (optional)", "Heat pump SG-Ready contact 1"),
        ("wp_sg2", "", ["switch", "input_boolean"], "Wärmepumpe SG-Ready Kontakt 2 (optional)", "Heat pump SG-Ready contact 2"),
        ("wp_leistung", "", ["sensor"], "Wärmepumpe Leistung (W, optional)", "Heat pump power (W)"),
        ("wp_betrieb", "", ANY_ONOFF, "Wärmepumpe läuft (optional, z. B. Verdichter/Betriebsmeldung)", "Heat pump running"),
        ("wp_vorlauf", "", ["sensor"], "Wärmepumpe Vorlauf in den Puffer (optional)", "Heat pump flow to buffer"),
        ("wp_ruecklauf", "", ["sensor"], "Wärmepumpe Rücklauf aus dem Puffer (optional)", "Heat pump return from buffer"),
        ("wp_waerme", "", ["sensor"], "Wärmepumpe Wärmeleistung (W/kW, optional – sonst aus Durchfluss × Spreizung)", "Heat pump thermal power"),
        ("wp_durchfluss", "", ["sensor"], "Wärmepumpe Durchfluss (l/min, l/h oder m³/h, optional)", "Heat pump flow rate"),
        ("wp_strom_kwh", "", ["sensor"], "Wärmepumpe Stromzähler (kWh, optional – für genaue JAZ)", "Heat pump electricity meter"),
        ("wp_waerme_kwh", "", ["sensor"], "Wärmepumpe Wärmemengenzähler (kWh, optional)", "Heat pump heat meter"),
        ("wp_freigabe", "", ["switch", "input_boolean", "climate"], "Wärmepumpe Ein/Aus (Schalter oder climate, z. B. ha-foxair climate.foxair)", "Heat pump enable switch"),
        ("wp_soll", "", ["number", "input_number", "climate", "water_heater"], "Wärmepumpe Solltemperatur (optional – zum Überladen des Puffers)", "Heat pump set temperature"),
        ("wp_ww_laden", "", ["switch", "input_boolean", "button", "input_button", "script"], "Wärmepumpe Warmwasser einmal laden (optional)", "Heat pump one-time hot water"),
        ("wp_legionellen", "", ["switch", "input_boolean", "button", "input_button", "script"], "Wärmepumpe Legionellenschaltung starten (optional)", "Heat pump legionella run"),
        ("st_kollektor", "", ["sensor"], "Solarthermie Kollektortemperatur (optional)", "Solar thermal collector temperature"),
        ("st_pumpe", "", ANY_ONOFF, "Solarthermie Pumpe (optional)", "Solar thermal pump"),
        ("hk2_pumpe", "", ["switch", "binary_sensor", "input_boolean"], "Heizkreis 2 Pumpe (optional, z. B. Fußbodenheizung)", "Heating circuit 2 pump"),
        ("hk2_vorlauf", "", ["sensor"], "Heizkreis 2 Vorlauf (optional)", "Heating circuit 2 flow"),
        ("hk3_pumpe", "", ["switch", "binary_sensor", "input_boolean"], "Heizkreis 3 Pumpe (optional)", "Heating circuit 3 pump"),
        ("hk3_vorlauf", "", ["sensor"], "Heizkreis 3 Vorlauf (optional)", "Heating circuit 3 flow"),
        ("puffer3_oben", "", ["sensor"], "Puffer 3 oben (optional)", "Buffer 3 top"),
        ("puffer3_unten", "", ["sensor"], "Puffer 3 unten (optional)", "Buffer 3 bottom"),
    ],
    "warmwasser": [
        ("ww_temp", "", ["sensor"], "Warmwasser Temperatur", "Hot water temperature"),
        ("ww_ventil", "", ["switch", "input_boolean"], "Warmwasser Ladeventil / -pumpe (Miner → Warmwasser)", "Hot water charging valve/pump"),
    ],
    "pumpen": [
        ("pumpe2", "switch.shellyplugmg3_70af09e48ebc", ["switch", "input_boolean"], "Pumpe Wärmetauscher → Puffer (läuft im Pufferbetrieb)", "Heat exchanger pump to buffer"),
        ("pumpe_kuehler", "", ["switch", "input_boolean"], "Umwälzpumpe Notkühler (läuft im Kühlerbetrieb, statt der beiden anderen)", "Emergency cooler pump"),
        ("wetter", "", ["weather"], "Wetter (für Vorheizen)", "Weather (for pre-heating)"),
    ],
    "steuerung": [
        ("steuerung", "select.s21_heizung_steuerung", ["select"], "Hand / Automatik (von der Integration)", "Manual / automatic"),
        ("modus", "select.s21_heizung_modus", ["select", "input_select"], "Modus (von der Integration)", "Mode"),
        ("betriebsart", "select.s21_heizung_betriebsart", ["select", "input_select"], "Betriebsart Puffer/Kühler (von der Integration)", "Operating mode"),
        ("profil", "select.s21_heizung_profil", ["select"], "Profil Eco/Normal/Turbo/Auto (von der Integration)", "Profile"),
        ("status", "sensor.s21_heizung_status", ["sensor", "input_text"], "Status (von der Integration)", "Status"),
        ("heizbedarf", "binary_sensor.s21_heizung_heizbedarf", ["binary_sensor"], "Heizbedarf (von der Integration)", "Heat demand"),
        ("p14a_signal", "", ANY_ONOFF, "§14a-Steuersignal des Netzbetreibers (an = gedimmt, optional)", "§14a grid operator signal (on = dimmed)"),
    ],
}

STEP_TITLES = {
    "warmwasser": ("Warmwasser", "Hot water"),
    "waermequellen": ("Wärmepumpe, Solarthermie & weitere Kreise", "Heat pump, solar thermal & more circuits"),
    "pumpen": ("Pumpen & Wetter", "Pumps & weather"),
    "anlage": ("Miner-Kreis & Puffer 2", "Miner loop & buffer 2"),
    "heizung": ("Heizsystem (Kamin, Kessel, Heizkreis)", "Heating system"),
    "prognose": ("PV-Prognose & Strompreis", "PV forecast & price"),
    "solar": ("Solar & Speicher", "Solar & batteries"),
    "miner": ("Miner 1", "Miner 1"),
    "miner2": ("Miner 2", "Miner 2"),
    "miner3": ("Miner 3", "Miner 3"),
    "miner4": ("Miner 4", "Miner 4"),
    "boards": ("Miner 1: Hashboards & Lüfter", "Hashboards & fans"),
    "steuerung": ("Steuerung (von der Integration)", "Control"),
}

# Einstellungen (auf der Seite änderbar). Zahlen, außer den Schlüsseln in SETTINGS_TEXT.
SETTINGS: dict[str, Any] = {
    # Preise
    "strompreis": 0.26,  # €/kWh Netzbezug
    "einspeiseverguetung": 0.08,  # €/kWh
    "oelpreis": 1.60,  # €/l
    "oel_kwh_liter": 10.0,  # kWh/l
    "kesselwirkungsgrad": 85.0,  # %
    "holzpreis_rm": 80.0,  # € pro Raummeter
    "holz_kwh_rm": 2100.0,  # kWh pro Raummeter (Buche, lufttrocken)
    "kamin_wirkungsgrad": 75.0,  # %
    # Anlage
    "puffer_liter": 1000.0,
    "wasseranteil": 90.0,
    "speicher_kwh": 16.0,
    "speicher2_kwh": 10.0,
    "speicher3_kwh": 10.0,
    "speicher4_kwh": 10.0,
    "speicher5_kwh": 10.0,
    "speicher_anzahl": 0.0,  # wie viele Hausspeicher (1–5), 0 = alle eingerichteten
    # 7.1: Mittagsspitze abfangen (Speicher erst mit der PV-Spitze laden)
    "pv_spitze_aktiv": 0.0,
    "pv_spitze_grenze_w": 0.0,  # W Einspeisung, ab der geladen wird (0 = automatisch: Einspeisegrenze − 300 W bzw. 50 % der Anlage)
    "pv_spitze_von": 8.0,
    "pv_spitze_bis": 13.0,
    # 6.9: Stromausfall-Ablauf
    "ausfall_aktiv": 0.0,
    "ausfall_v": 180.0,  # V – darunter (10 s) gilt das Netz als weg
    "ausfall_wp_sperren": 1.0,  # Wärmepumpe während des Ausfalls sperren (SG-Ready 1)
    "ausfall_abwerfen": "",  # Schalter, die bei Ausfall ausgehen (Komma-getrennt) – danach wieder an
    "ausfall_min_soc": 5.0,  # % Rest im Speicher (für die Restlaufzeit, wenn nicht je Gerät eingestellt)
    # 6.9: Wärmetauscher-Check
    "wt_check": 1.0,
    "wt_warn_k": 3.0,  # K mehr Temperaturabstand als im Neuzustand → Hinweis
    "wt_cp": 4.18,  # kJ/(kg·K) – Wasser 4,18; mit Glykol etwa 3,8
    # 2.5: Solar-Seite
    "solar_seite": 0.0,  # Solar-Seite anzeigen
    "pv_kwp": 10.0,  # alt (bis 2.8) – wird in Solaranlagen übernommen
    # 2.9: bis zu 5 Solaranlagen mit je bis zu 2 Dachrichtungen
    "pv_anlagen": 1.0,
    **{
        k: v
        for n in range(1, 6)
        for k, v in {
            f"a{n}_richtungen": 1.0,
            f"a{n}_kwp1": 10.0 if n == 1 else 5.0,
            f"a{n}_neigung1": 30.0,
            f"a{n}_ausrichtung1": 0.0,
            f"a{n}_kwp2": 5.0,
            f"a{n}_neigung2": 30.0,
            f"a{n}_ausrichtung2": 90.0,
            f"a{n}_wr_max_kw": 0.0,
        }.items()
    },
    "pv_kosten": 0.0,  # € Anschaffung PV (+ Speicher) für die Amortisation
    "pv_seit": 0.0,  # Inbetriebnahme der PV (Unix-Sekunden, wie „inbetriebnahme“)
    "co2_g_kwh": 380.0,  # g CO2 je kWh Netzstrom (Strommix)
    "solar_tipp": 1.0,  # Hinweis „Jetzt Großverbraucher einschalten“
    "solar_tipp_w": 1500.0,  # ab so viel Einspeisung
    # 2.6: Energiemanager (Rangfolge für den Überschuss, Wallbox, Heizstab …)
    "em_aktiv": 0.0,
    "em": {"liste": [], "rang": ["speicher", "miner", "kleinminer"]},
    "speicher_max_w": 5000.0,
    # 2.10: kleine Miner (Lotto/Solo) und Handbetrieb
    "km": {"liste": []},
    "km_rang": 0.0,  # 0 = nach dem großen Miner (nur Rest), 1 = vor dem großen Miner
    "km_start_s": 120.0,
    "km_stopp_s": 300.0,
    "km_reserve_w": 30.0,
    "km_max_temp": 75.0,
    "km_drosseln": 0.0,  # Bitaxe bei wenig Überschuss im Takt drosseln statt ausschalten
    "hand_zurueck_h": 0.0,
    # 3.0: Räume & Thermostate
    "raeume": {"liste": []},
    "haushalt": {"geraete": [], "zaehler": [], "wartung": []},
    "woche_anzeige": "beides",
    "km_tune_ziel": "effizienz",  # effizienz / hashrate
    "km_tune_min": 10.0,  # Messdauer je Stufe
    "km_tune_temp": 65.0,  # Chip max. beim Tunen/Turbo
    "km_tune_vr": 80.0,  # Spannungsregler max.
    "km_tune_min_pct": 94.0,  # stabil, wenn ≥ … % der erwarteten Hashrate
    "km_auto_profil": 0.0,  # Profil folgt dem Überschuss (Turbo bei viel, Eco bei wenig)
    "km_turbo_rest": 40.0,  # Turbo erst ab so viel freiem Überschuss je Miner
    "km_nacht_aktiv": 0.0,  # Zeitplan: nachts ein anderes Profil
    "km_nacht_von": 22.0,
    "km_nacht_bis": 7.0,
    "km_nacht_profil": "eco",
    "km_pool_still_min": 30.0,  # Pool-Wächter: Alarm, wenn so lange keine Shares (0 = aus)
    "km_pool_neustart": 1.0,  # dann automatisch neu starten
    "km_ersatz_pool": "stratum+tcp://public-pool.io:21496",
    "km_fw_hinweis": 1.0,  # Hinweis auf neue AxeOS-Version
    "neg_aktiv": 1.0,  # negative Strompreise ausnutzen
    "neg_schwelle_ct": 0.0,
    "neg_push": 1.0,
    "neg_netz_laden": 1.0,  # 7.5: bei negativem Preis Speicher aus dem Netz voll laden
    "neg_abregeln": "",  # 7.5: number/switch/button zum Abregeln der Einspeisung bei negativem Preis
    # 7.5: Briefe, Duschen, Sensor-Wächter
    "brief_woche": 1.0,
    "brief_monat": 1.0,
    "dusche_liter": 40.0,
    "dusche_min_t": 42.0,
    "dusche_push_unter": 0.0,
    "ww_liter": 0.0,
    "sw_aktiv": 1.0,
    "sw_strom_h": 2.0,
    "sw_temp_min": 45.0,
    "sw_stop": 1.0,
    # 8.0: Hausverstand
    "hv_aktiv": 1.0,  # gemeinsamen 48-h-Plan rechnen (zum Vergleich)
    "hv_steuern": 0.0,  # … und damit Speicher und Miner steuern
    "hv_mining": 0.0,  # Mining-Ertrag als Einnahme mitrechnen
    "hv_jth_nenn": 16.0,
    "ow_aktiv": 0.0,  # 8.1: Öl & Wärmepumpe nach Puffer Mitte regeln
    "ow_aussen_kalt": -5.0,  # darunter hält die Wärmepumpe den Puffer nicht allein
    "ow_fall_k": 1.0,  # Puffer Mitte fällt um so viel K in 30 min trotz laufender Wärmepumpe → Öl hilft  # Herstellerangabe der Miner (Vergleich)
    "wohnflaeche": 0.0,  # m² – für den Heizwärme-Vergleich
    "klappe_aktiv": 0.0,
    "klappe_raum_soll": 21.0,
    "klappe_aussen_max": 16.0,
    "klappe_min_min": 10.0,
    "aufstell_aktiv": 1.0,
    "aufstell_ab": 32.0,
    "aufstell_bis": 40.0,
    "aufstell_frost": 3.0,
    "saison_auto": 0.0,
    "heizgrenze": 15.0,
    "saison_sommer": "kuehler",  # kuehler / ueberschuss
    "abzeichen_aktiv": 1.0,
    "ziel_sats_woche": 0.0,
    "f_fahrplan": 1.0,  # Funktionen / Seiten
    "f_anlage": 1.0,
    "f_hand": 1.0,
    "f_raeume": 1.0,
    "f_haus": 1.0,  # Hauszentrale: Räume, Licht, Anwesenheit
    "f_heizopt": 1.0,  # Heizung optimieren
    "f_sicherheit": 1.0,  # Überwachungszentrale
    "f_zuhause": 1.0,
    "f_haushalt": 1.0,
    "f_solar": 1.0,
    "f_mining": 1.0,
    "f_auswertung": 1.0,
    "f_labor": 1.0,
    "ansicht": "auto",  # auto / voll / mining – „auto“: bei Überschuss-Mining vereinfachte Oberfläche
    "fuehler_check": 1.0,
    "fuehler_push": 1.0,
    "fuehler_weg_min": 15.0,
    "fuehler_frier_h": 12.0,
    "update_check": 1.0,
    "stromfresser_aktiv": 1.0,
    "stromfresser_push": 1.0,
    "bericht_aktiv": 0.0,  # Tagesbericht am Abend
    "bericht_uhr": 20.0,
    "bericht_min": 0.0,
    "urlaub_ww": 0.0,  # Warmwasser im Urlaub (0 = aus)
    "urlaub_lichter": "",  # Anwesenheit simulieren
    "urlaub_sim_bis": 23.0,
    "urlaub_bericht": 1.0,  # aus / solar / beides
    "heiz_durchfluss_lh": 0.0,  # l/h Nenn-Durchfluss Heizkreis (ohne Sensor), 0 = aus
    "oel_tank_l": 0.0,  # 0 = Öltank nicht verwalten
    "oel_warn_pct": 20.0,
    "oel_mess_stunde": 4.0,  # Füllstand-Sensor: Tageswert um diese Uhrzeit (Median der letzten Stunde)
    "oel_sensor_offset_cm": 0.0,  # Ultraschall: Sensor sitzt so viel über der Tankoberkante
    "oel_bestell_tage": 21.0,  # Bestell-Erinnerung: so viele Tage vor Erreichen der Reserve (Lieferzeit)
    "oel_bestell_l": 0.0,  # Reserve in Litern (0 = Warngrenze in %)
    "holz_aktiv": 0.0,
    "holz_kwh_ster": 1400.0,  # nutzbare Wärme je Ster (Buche ≈ 1.900 kWh × Wirkungsgrad)
    "wartung_push": 1.0,
    "ww_hyg_aktiv": 0.0,  # Warmwasser-Hygiene (Legionellen)
    "ww_hyg_temp": 60.0,
    "ww_hyg_tage": 7.0,
    "ww_hyg_min": 15.0,  # so lange halten
    "ww_hyg_ab": 10.0,
    "ww_hyg_bis": 18.0,
    "ww_hyg_nur_sonne": 0.0,
    "klima_push": 1.0,  # Raumklima: Lüften / Schimmel
    "klima_rh_max": 65.0,
    "klima_co2_max": 1200.0,
    "klima_frsi": 0.7,
    "raeume_aktiv": 0.0,
    "r_spar_aktiv": 0.0,  # Puffer zu kalt → alle Räume auf Spartemperatur
    "r_spar_unter": 35.0,
    "r_spar_hyst": 3.0,
    "r_spar_temp": 18.0,
    "r_voll_aktiv": 0.0,  # Puffer voll → alle Räume wärmer
    "r_voll_pct": 90.0,
    "r_voll_hyst": 10.0,
    "r_voll_temp": 22.0,
    "r_voll_nur_tag": 1.0,
    "r_abwesend_temp": 16.0,
    "r_frost_temp": 7.0,
    "r_fenster_temp": 10.0,  # Fenster offen → Thermostate auf diese Temperatur
    "r_fenster_verz_s": 30.0,  # erst nach so vielen Sekunden offen reagieren
    "r_vorheizen": 1.0,
    "r_vorheiz_max_h": 2.0,
    "r_korrektur": 1.0,
    "r_boost_temp": 24.0,
    "r_boost_min": 60.0,
    "hk_auto": 0.0,  # Puffer-Soll im Fahrplan nach gelernter Heizkurve
    # 3.0: Wetter, Müll, Spardose
    "wetter_ort": "",
    "wetter_lat": 0.0,
    "wetter_lon": 0.0,
    "wetter_push": 1.0,
    "wetter_aktion_ab": "moderate",  # ab welcher Warnstufe Tipps/Aktionen (minor, moderate, severe, extreme)
    "wetter_sturm_hoch": "",  # cover.… – bei Sturm hochfahren (Raffstores, Jalousien, Markisen-Rollos)
    "wetter_hitze_zu": "",  # cover.… – bei Hitze tagsüber schließen
    "muell_kalender": "",
    "muell_ical": "",
    "muell_push": 1.0,
    "muell_push_uhr": 18.0,
    "spar_adressen": "",
    "spar_ziel_sats": 0.0,
    "spar_push": 1.0,
    # 3.0: Wärmepumpe SG-Ready, Solarthermie, Frostschutz, Baukasten
    "beobachten": 0.0,  # Nur beobachten: alles rechnen, nichts schalten
    "ki_lernen": 1.0,  # Strategie lernt selbst nach (Überschuss-Korrektur, Vorliebe WP/Miner)
    "hashmarkt": 1.0,  # Hashrate-Verkauf (NiceHash) mit dem eigenen Mining vergleichen
    "hashmarkt_push_pct": 15.0,
    "hashmarkt_th": 0.0,  # eigene Hashrate für € je Tag (0 = aus den Minern)
    "hashmarkt_jth": 0.0,  # Effizienz für ct je kWh (0 = gemessen)
    "hashmarkt_gebuehr": 2.0,  # NiceHash-Gebühr für Verkäufer in %
    "hashmarkt_btc_ph": 0.0,
    "notbetrieb": 1.0,
    "haus": {},  # Hauszentrale (Räume, Licht, Szenen, Anwesenheit) – siehe haus.py
    "wache": {},  # Überwachungszentrale – siehe ueberwachung.py
    "notfall": {},  # Notfall-Abläufe & Melder – siehe notfall.py
    "heizopt": {},  # Heizungs-Optimierer – siehe heizopt.py
    "sparen": {},  # Lernen & Sparen – siehe sparen.py
    "displays": {},
    "kalender": {},
    "oeltank": {},
    "esp_sensoren": {},  # ESP-Sensor-Baukasten – siehe display.py
    "notfallmappe": {},  # Notfall-Mappe fürs Haus  # Öltank-Form und Maße für die Messung per Zollstock – siehe oeltank.py  # Kalender-Regeln – siehe kalender.py
    "archiv": {},  # eigenes Datenarchiv – siehe archiv.py
    "tarif_wp_ct": 26.0,  # Wärmepumpen-Tarif: Arbeitspreis brutto
    "tarif_wp_grund": 8.0,  # Wärmepumpen-Tarif: Grundpreis + Zähler €/Monat  # ESP-Displays (Baukasten) – siehe display.py
    "nav_reihe": [],  # Reihenfolge der Menüpunkte
    "nav_aus": [],  # ausgeblendete Menüpunkte
    # Energieplan („eigene KI“) – siehe energieplan.py
    "ep_aktiv": 0.0,
    "ep_akku_art": "keine",  # keine (nur Plan) | schalter | select | reserve | skripte
    "ep_netzladen": 1.0,  # Laden aus dem Netz erlaubt
    "ep_ziel_soc": 90.0,
    "ep_min_soc": 10.0,
    "ep_lade_w": 3000.0,
    "ep_entlade_w": 5000.0,
    "ep_wirkungsgrad": 90.0,  # Laden + Entladen zusammen
    "ep_verschleiss_ct": 2.0,  # Abnutzung je kWh aus dem Speicher
    "ep_sel_normal": "",
    "ep_sel_halten": "",
    "ep_sel_laden": "",
    "ep_reserve_normal": 10.0,
    "ep_wp": 0.0,  # Wärmepumpe nach Plan
    "ep_wp_verschieben": 30.0,  # % des Tagesverbrauchs verschiebbar
    "ep_wp_sperren": 0.0,  # in teuren Stunden SG-Ready-Sperre
    "ep_wp_spread_ct": 4.0,
    "ep_wp_boost_kw": 1.5,
    "ep_wp_kwh_0grad": 20.0,  # bis gelernt: Verbrauch bei 0 °C
    "ep_wp_heizgrenze": 15.0,
    "ep_wp_ww_kwh": 2.0,
    "ep_raeume": 0.0,  # Räume folgen dem Plan
    "ep_raeume_liste": [],  # leer = alle Räume
    "ep_raum_plus": 1.0,
    "ep_raum_minus": 0.5,
    "ep_raum_vorlauf_h": 3.0,
    "ep_fenster": [],  # feste Zeitfenster für Speicher und Wärmepumpe
    "ep_lasten": [],  # E-Auto, Warmwasser, Heizstab … mit Frist – siehe energieplan.py
    "ep_wirkungsgrad_auto": 1.0,  # gemessenen Speicher-Wirkungsgrad verwenden
    "notstrom_aktiv": 0.0,  # Notstrom-Reserve bei Unwetter (DWD-Warnung) – siehe notstrom.py
    "notstrom_soc": 50.0,
    "notstrom_stufe": "severe",  # minor | moderate | severe | extreme
    "notstrom_vorlauf_h": 6.0,
    "geraete": [],  # direkt angebundene Geräte (Speicher, Shelly, Tasmota, ESPHome) – siehe geraete/
    "box_modus": 0.0,  # 1 = Hauszentrale-Box: Seitenleiste von Home Assistant aus, Hauszentrale ist Startseite
    "hat_miner": 1.0,  # 0 = kein Miner: nur Heizung, Räume und Hauszentrale
    "wache_kritisch": 0.0,  # Alarm-Push als kritische Mitteilung (iOS, durchbricht „Nicht stören“)  # Ersatzregel bei Sensor-Ausfall
    "ziel_sats": 0.0,  # Sats-Ziel (0 = aus)
    "ziel_sats_bis": "",
    "ziel_sats_ab": "",
    "ziel_netz_eur": 0.0,  # Netzstrom-Budget der Miner je Monat (0 = aus)
    "ziel_autopilot": 0.0,
    "ziel_max_ct": 15.0,  # Aufholen mit Netzstrom nur unter diesem Preis  # eigener Preis in BTC je PH/s und Tag (0 = NiceHash-Markt)
    "saison_assistent": 1.0,
    "experte": 0.0,  # alle Einstellungen zeigen
    "wp_puffer": 0.0,  # Wärmepumpe lädt den Puffer (eigene Einheit in der Anlage)
    "wp_puffer_nr": 1.0,  # welchen Puffer (1, 2 = Miner-Puffer, 3)
    "wp_puffer_liter": 0.0,  # Liter dieses Puffers (0 = Gesamt ÷ Anzahl)
    "strat_aktiv": 0.0,  # Strategie steuert Miner und Wärmepumpe (sonst nur Empfehlung)
    "strat_modus": "auto",  # auto | schwelle | wp | miner
    "strat_schwelle_kwh": 12.0,  # ab dieser PV-Prognose (kWh/Tag) bekommt der Miner den Vorrang
    "wp_steuerung": "sg",  # sg | schalter | keine
    "wp_nenn_kw": 8.0,  # Heizleistung bei A2/W35
    "wp_el_min_kw": 0.6,
    "wp_el_max_kw": 2.5,
    "wp_cop_a2": 3.8,  # COP bei A2/W35 (Datenblatt)
    "wp_cop_a7": 4.6,  # COP bei A7/W35
    "wp_vl_puffer": 45.0,  # Vorlauf der Wärmepumpe in den Puffer
    "wp_grenze_aussen": -20.0,  # Einsatzgrenze
    "wp_anlauf_min": 10.0,  # so lange auf den Start warten, dann bekommt der Miner den Überschuss
    "wp_netz_unter": 40.0,  # Freigabe-Schalter: Netzbetrieb erlaubt, wenn Puffer oben darunter
    "strat_netz_billig": 0.0,  # Rest-Wärme in den günstigsten Stunden mit der Wärmepumpe vorladen (dyn. Tarif)
    "wp_ueberladen": 0.0,  # Puffer bei Sonne als Speicher überladen
    "wp_ueberladen_max": 60.0,
    "wp_ww_beste": 0.0,  # Warmwasser der Wärmepumpe zur sonnigsten Stunde
    "wp_ww_unter": 45.0,
    "wp_legio_tag": 7.0,  # 0 = Montag … 6 = Sonntag, 7 = aus
    "wp_takt_max": 3.0,  # Starts je Stunde, darüber Push (0 = aus)
    "wp_takt_kurz_min": 10.0,
    "em_ziel_billig": 1.0,
    "wp_vl_auto": 0.0,  # Puffer nur so warm laden, wie die Heizkurve braucht (Solltemperatur-Entität)
    "kv_aktiv": 0.0,  # Kälte-Vorsorge
    "kv_grenze": -5.0,
    "kv_sturz": 8.0,
    "kv_ziel": 60.0,
    "wp_abtau_max": 3.0,  # Abtauungen je Stunde, darüber Push
    "wp_spreizung_max": 10.0,  # Wallbox „Ziel“: in den günstigsten Stunden laden (dyn. Tarif)
    "wp_sg_aktiv": 0.0,
    "wp_vorrang": "auto",
    "wp_sg_ab_w": 1500.0,
    "wp_puffer_max": 55.0,
    "wp_halte_min": 15.0,
    "wp_sg_p14a": 0.0,
    "st_aktiv": 0.0,
    "st_platz_k": 5.0,
    "pv_platz_aktiv": 0.0,  # Tagesplan: abends Platz im Puffer für den Sonnenstrom von morgen
    "pv_platz_max_k": 10.0,
    "pv_platz_ab": 16.0,
    "st_platz_bis": 12.0,
    "st_prognose_kwh": 15.0,
    "frost_aktiv": 0.0,
    "frost_temp": 3.0,
    "frost_intervall_min": 60.0,
    "frost_lauf_min": 3.0,
    "puffer_anzahl": 2.0,
    "hk_anzahl": 1.0,
    "hk1_art": "heizkoerper",
    "hk2_art": "fussboden",
    "hk3_art": "heizkoerper",
    "pumpe_wartung_h": 0.0,  # Wartungshinweis je Pumpe nach … Betriebsstunden (0 = aus)
    "pumpe_takt_max": 0.0,  # Push, wenn eine Pumpe öfter als … mal am Tag anspringt (0 = aus)  # Handbetrieb nach … Stunden automatisch beenden (0 = nie)  # größte Ladeleistung aller Speicher zusammen
    # 2.7: eigene PV-Prognose
    "prog_quelle": "eigen",  # eigen = Integration rechnet selbst, extern = Sensoren (Forecast.Solar, Solcast …)
    "prog_modell": "openmeteo",  # openmeteo (Einstrahlung von Open-Meteo) oder wetter (Wetter-Entität + Sonnenmodell)
    "pv_neigung": 30.0,  # ° Dachneigung Fläche 1
    "pv_ausrichtung": 0.0,  # ° 0 = Süd, −90 = Ost, +90 = West
    "pv2_kwp": 0.0,  # zweite Dachfläche (z. B. Ost/West), 0 = keine
    "pv2_neigung": 30.0,
    "pv2_ausrichtung": 0.0,
    "pv3_kwp": 0.0,
    "pv3_neigung": 30.0,
    "pv3_ausrichtung": 0.0,
    "pv4_kwp": 0.0,
    "pv4_neigung": 30.0,
    "pv4_ausrichtung": 0.0,
    # zu welchem Wechselrichter/welcher Anlage gehört die Dachfläche (1–4) – für die Leistungsgrenze je Wechselrichter
    "pv1_wr": 1.0,
    "pv2_wr": 1.0,
    "pv3_wr": 2.0,
    "pv4_wr": 2.0,
    "wr2_max_kw": 0.0,
    "wr3_max_kw": 0.0,
    "wr4_max_kw": 0.0,
    "pv_verlust": 14.0,  # % Systemverluste (Kabel, Wechselrichter, Verschmutzung)
    "pv_wr_max_kw": 0.0,  # Grenze Wechselrichter 1, 0 = keine
    "prog_lernen": 1.0,  # mit echter Erzeugung nachkalibrieren
    # 2.6: PV-Fehlererkennung
    "pv_check": 1.0,
    "pv_check_grenze": 65.0,  # % vom Üblichen – darunter an 3 Tagen am Stück: Hinweis
    # 2.6: Speicher günstig aus dem Netz laden (dynamischer Tarif)
    "netzladen_aktiv": 0.0,
    "netzladen_ziel_soc": 80.0,
    "netzladen_leistung_w": 3000.0,
    "netzladen_max_ct": 25.0,
    "netzladen_spread_ct": 6.0,  # mindestens so viel billiger als die teuren Stunden danach
    "netzladen_wirkungsgrad": 85.0,
    "netzladen_pv_grenze": 12.0,  # kWh PV morgen – darüber kein Netzladen
    "netzladen_bis_uhr": 7.0,
    # 2.6: Tarif-Rechner
    "tarif_zone": "DE-LU",
    "tarif_quelle": "sensor",  # sensor (Preis-Sensor aus HA) | boerse (energy-charts) | awattar | tibber
    "tarif_anbieter": "",
    "tarif_mwst_pct": 19.0,
    "tibber_token": "",
    "netz_m3": {},  # § 14a Modul 3: Netzentgelt nach Uhrzeit – siehe tarife.py
    "tarif_art": "",  # fest oder dynamisch (Strombörse); leer = aus der Zuordnung ableiten
    "tarif_netto": 0.0,  # Preis-Sensor liefert reinen Börsenpreis → Aufschlag dazurechnen
    "tarif_aufschlag_ct": 19.0,  # brutto je kWh zusätzlich zum Börsenpreis (Netzentgelt, Abgaben, Marge)
    "tarif_grund_dyn": 12.0,  # €/Monat
    "tarif_grund_fest": 12.0,  # €/Monat
    "grundlast_w": 400.0,
    "ventil_invert": 0.0,  # 1 = Ventil "auf/an" bedeutet Puffer im System
    "netz_negativ": 1.0,  # 1 = Netzsensor meldet Überschuss/Einspeisung negativ
    "kamin_aktiv": 1.0,  # Kamin anzeigen/auswerten
    "oel_aktiv": 1.0,  # Ölheizung anzeigen/auswerten
    "oel_watt_an": 180.0,  # W Stromaufnahme, wenn der Brenner läuft
    "oel_watt_aus": 10.0,  # W Stromaufnahme im Stillstand
    "oel_duese_lh": 2.0,  # l/h Öldurchsatz der Düse
    # Gesundheit
    "chip_max": 75.0,
    "spreizung_max": 10.0,
    "wartung_intervall_h": 500.0,
    "wartung_letzte": 0.0,
    # Investition
    "invest_s21": 1250.0,
    "invest_kuehler": 500.0,
    "invest_rohre": 150.0,
    "invest_steuerung": 70.0,
    "invest_display": 20.0,
    "invest_sonstiges": 0.0,
    "inbetriebnahme": 0.0,  # Unix-Sekunden, 0 = ab erstem Messwert
    # Miner
    "miner_anzahl": 1.0,  # 1–4 Miner im selben Kühlkreis
    "miner_abstand_s": 10.0,  # s zwischen dem Start mehrerer Miner
    "pool_gebuehr": 2.0,  # % Pool-Gebühr
    # Hausspeicher
    "speicher_prio": 0.0,  # Hausspeicher zuerst laden
    "speicher_min_soc": 80.0,  # % – darunter kein Miner aus PV
    "speicher_hyst": 5.0,  # % Hysterese
    "speicher_umleiten": 1.0,  # Ladeleistung über Mindest-SOC darf an den Miner
    "speicher_vorzeichen": 0.0,  # Speicher 1: 1 = Sensor meldet Laden negativ (positiv = Abgabe ins Haus)
    "speicher2_vorzeichen": 0.0,  # Speicher 2
    "speicher3_vorzeichen": 0.0,  # Speicher 3
    "speicher4_vorzeichen": 0.0,
    "speicher5_vorzeichen": 0.0,
    # Netzbezug
    "netz_max_w": 0.0,  # W – höchster Netzbezug des Hauses, 0 = aus
    # Kamin
    "kamin_stoppt_miner": 0.0,  # Miner aus, solange der Kamin läuft (Automatik)
    "kamin_an_temp": 45.0,
    "waechter_aktiv": 1.0,  # Miner-Wächter
    "waechter_push": 1.0,
    "waechter_pct": 80.0,  # Hashrate unter … % der erwarteten
    "waechter_min": 15.0,  # … Minuten lang
    "waechter_shares_min": 30.0,  # kleine Miner: so lange ohne neuen Share
    "kamin_assist": 1.0,  # Kamin-Assistent: Abbrand erkennen
    "kamin_assist_push": 1.0,
    "kamin_nachlegen_k": 8.0,  # so weit unter der Spitze = Abbrand
    "kamin_voll_pct": 85.0,  # ab diesem Puffer-Füllstand nicht mehr nachlegen  # °C Kesseltemperatur, ab der der Kamin als „an“ gilt
    # Sweet Spot / Effizienztest
    "sweet_spot_w": 0.0,  # W, 0 = noch nicht ermittelt
    "effizienz_aktiv": 0.0,  # Netzstrom-Anteil auf den Sweet Spot begrenzen
    "test_min_w": 1000.0,
    "test_max_w": 3000.0,
    "test_schritt_w": 250.0,
    "test_minuten": 18.0,  # je Stufe (davon 40 % Einschwingen)
    "test_durchgaenge": 2.0,  # 1 = nur aufwärts, 2 = auf- und abwärts
    # Miner-Labor
    "eco_w": 0.0,  # W je Miner im Eco-Profil, 0 = Sweet Spot bzw. Mitte
    "wache_aktiv": 1.0,  # Wächter: Strom ohne Hashrate erkennen
    "wache_min": 10.0,  # min bis zum Eingreifen
    "wache_neustart": 0.0,  # 1 = automatisch neu starten
    "miner_ips": "",  # IP-Adressen der Miner (Komma-getrennt) für miner.reboot
    "push_board": 1.0,  # Push, wenn ein Hashboard schwächelt
    "push_erfolge": 1.0,  # Push bei neuen Erfolgen
    # Anlagen-Ausstattung (steuert, welche Sensoren und Einstellungen sichtbar sind)
    "kessel": "",  # "" = aus den alten Einstellungen ableiten, sonst keiner, oel oder gas
    "ww_vorhanden": 1.0,  # Warmwasserspeicher am Miner
    "hat_speicher": 0.0,  # Hausspeicher vorhanden
    "gaspreis": 0.12,  # €/kWh Gas
    "gas_wirkungsgrad": 95.0,  # %
    "gas_kwh_m3": 10.5,  # Brennwert kWh je m³
    "gas_leistung_kw": 15.0,  # Wärmeleistung des Kessels/der Wärmepumpe, wenn er läuft (alles außer Öl)
    # 2.4: weitere Zusatzheizungen
    "wp_strompreis": 0.28,  # €/kWh Wärmepumpen-Tarif
    "wp_jaz": 3.5,  # Jahresarbeitszahl
    "hk_vergleich": [],  # „Lohnt sich das?“: welche Heizungen verglichen werden (leer = alle eingerichteten)
    "wp_preis_art": "",  # "tarif" = eigener WP-Tarif, "haus" = Hausstrom (auch dynamisch); leer = automatisch
    "uebersicht_aus": [],  # in der Übersicht ausgeblendete Karten
    "uebersicht_reihe": [],  # Reihenfolge der Karten in der Übersicht
    "autarkie_ziel": 0.0,
    "tarif_vergleich": [],  # Tarife zum Vergleich: [{name, art fest|dynamisch, ct, aufschlag_ct, grund_eur_monat}]
    "briefing_push": 0.0,  # Morgen-Briefing als Push
    "briefing_uhr": 7.0,  # Autarkie-Ziel in % (0 = aus) – Seite Effizienz
    "ww_sonne_aktiv": 0.0,  # Warmwasser mittags mit PV-Überschuss höher laden
    "ww_sonne_ziel": 55.0,
    "ww_sonne_ab_w": 1500.0,
    "ww_sonne_von": 10.0,
    "ww_sonne_bis": 16.0,
    "ww_sonne_leistung_w": 2000.0,  # Leistung des Heizstabs (für die Überschuss-Rechnung)
    "ww_sonne_schalter": "",  # switch.… des Heizstabs (leer = Wärmepumpe über „Warmwasser einmal laden“)
    "design": "modern",  # modern | klassisch (orange)
    "akzent": "teal",  # Akzentfarbe des modernen Designs
    "pelletpreis": 0.35,  # €/kg
    "pellet_kwh_kg": 4.8,  # kWh/kg
    "pellet_wirkungsgrad": 90.0,  # %
    "fw_preis": 0.14,  # €/kWh Fernwärme (Arbeitspreis)
    # 2.4: Heizung ohne Puffer
    "hat_puffer": 1.0,  # 0 = Miner speist direkt in den Heizkreis
    # 2.4: §14a EnWG
    "p14a_aktiv": 0.0,
    "p14a_limit_w": 4200.0,  # W gesamt, solange gedimmt
    "p14a_invert": 0.0,  # 1 = Signal „aus“ bedeutet gedimmt
    "p14a_pauschale": 0.0,  # € je Jahr (Modul 1)
    "p14a_rabatt_ct": 0.0,  # ct je kWh Netzstrom (Modul 2)
    # 2.4: Kamin-Tipp, Leistung nach Temperatur, Backup
    "kamin_tipp": 1.0,  # Push, wenn der Puffer heute Abend leer wird und Kamin lohnt
    "kamin_tipp_uhr": 15.0,  # Uhrzeit der Prüfung
    "kamin_tipp_bis": 22.0,  # Puffer leer vor dieser Uhrzeit -> Tipp
    "drossel_aktiv": 0.0,  # Leistung vor der Abschaltgrenze stufenlos zurücknehmen
    "drossel_quelle": "wasser",  # wasser (Miner-Wasser) oder puffer (Puffer unten)
    "drossel_ab": 60.0,  # °C – ab hier wird gedrosselt
    "drossel_bis": 66.0,  # °C – hier nur noch Mindestleistung
    "backup_auto": 1.0,  # vor jedem Update automatisch sichern
    "backup_nacht": 1.0,  # jede Nacht sichern (die letzten 14 bleiben)
    # Fahrplan-Steuerung
    "fp_strategie": "regelung",  # regelung, pv, boerse, waerme, manuell
    "fp_ausserhalb": "regelung",  # manuell außerhalb der Zeitfenster: regelung, aus, pv
    "fp_zeiten": [],  # Zeitfenster für „manuell“
    "fp_soll_tag": 45.0,  # °C Puffer oben tagsüber (Börse, Wärme)
    "fp_soll_nacht": 40.0,  # °C nachts
    "fp_tag_von": 6.0,  # Uhr
    "fp_tag_bis": 22.0,  # Uhr
    "fp_hyst": 5.0,  # K Hysterese beim Temperatur halten
    # Anwendung Überschuss-Mining
    "kuehlung": "hydro",  # hydro (Wasserkreis mit Pumpen) oder luft (luftgekühlte Miner, keine Pumpen)
    "ueb_mittel_min": 3.0,  # PV-Überschuss über so viele Minuten mitteln (gegen Wolken-Flackern)
    "ueb_intervall_min": 1.0,  # Leistung anpassen alle … min
    "ueb_pause_min": 5.0,  # nach einem Stopp frühestens wieder starten nach … min
    "ueb_stufe_hyst_w": 300.0,  # W Reserve, bevor ein Miner abgestuft wird
    "ueb_vergleich": 1.0,  # nur minen, wenn Bitcoin je kWh mehr bringt als die Einspeisevergütung
    "luft_max_temp": 85.0,  # °C – luftgekühlte Miner: Notaus über dieser Board-Temperatur
    # 2.2: Überschuss-Extras, Leise, Pool
    "ueb_akku_prognose": 1.0,  # Akku später laden, wenn die PV-Prognose ihn sicher noch füllt
    "ueb_wolken": 1.0,  # bei Wolken stabile niedrige Leistung statt Hoch und Runter
    "einspeise_art": "",  # keine / watt / prozent / null (leer = aus „einspeise_limit_w“ abgeleitet)
    "einspeise_pct": 70.0,
    "einspeise_limit_w": 0.0,  # W – Einspeisegrenze der Anlage (0 = keine), abgeregelter Strom geht an den Miner
    "ueb_probe_w": 300.0,  # W je Minute – so schnell tastet sich der Miner an der Grenze heran
    "rang_effizienz": 1.0,  # effizientesten Miner zuerst starten
    "leise_aktiv": 0.0,
    "leise_von": 22.0,
    "leise_bis": 7.0,
    "leise_w": 1500.0,  # W je Miner im Leise-Modus
    "pool_token": "",  # Braiins-Pool-Zugangstoken (nur Lesen)
    "jahresbericht_push": 1.0,
    # Rentabilität
    "rentabel_steuern": 0.0,  # Netzstrom nur, wenn Mining + Wärme mehr wert sind als der Strom
    # Dynamischer Strompreis
    "dyn_steuern": 0.0,  # Miner nach Strompreis steuern
    "dyn_billig_ct": 0.0,  # ct/kWh – darunter Puffer mit Netzstrom laden, 0 = aus
    "dyn_billig_stunden": 0.0,  # die N günstigsten Stunden je Tag laden, 0 = aus
    "dyn_teuer_ct": 0.0,  # ct/kWh – ab hier kein Netzstrom (nur PV), 0 = aus
    # Solo-Lotto
    "solo_pool": "stratum+tcp://solo.ckpool.org:3333",
    "solo_adresse": "",  # eigene Bitcoin-Adresse für den Blockfund
    "solo_worker": "antminer",
    "pool_passwort": "x",  # Passwort der normalen Pools beim Zurückstellen
    "lotto_tag": 0.0,  # 0 = aus, 1 = Montag … 7 = Sonntag
    # Regelung und Ablauf
    "regel_intervall_min": 10.0,  # Minuten zwischen Leistungsänderungen (Automatik)
    "pumpe2_mit": 1.0,  # Wärmetauscher-Pumpe im Pufferbetrieb mit dem Miner starten
    "pumpe2_aus": 1.0,  # Wärmetauscher-Pumpe nach dem Nachlauf wieder ausschalten
    "pumpen_gleichzeitig": 1.0,  # beide Pumpen gleichzeitig (sonst nacheinander)
    "pumpen_abstand_s": 10.0,  # s zwischen den Pumpen, wenn nacheinander
    "pumpen_vorlauf_s": 30.0,  # s Pumpen laufen, bevor der Miner startet
    "pumpen_nachlauf_s": 180.0,  # s Pumpen laufen nach dem Stopp weiter
    # Warmwasser
    "ww_aktiv": 0.0,
    "ww_hyst": 5.0,  # K unter Soll -> Ladung startet
    "ww_max": 65.0,  # °C Sicherheitsgrenze Warmwasser
    "ww_liter": 200.0,
    # Vorheizen nach Wetter
    "vorheiz_aktiv": 1.0,
    "vorheiz_temp": 0.0,  # °C: kälteste Stunde der nächsten 18 h darunter -> vorheizen
    "vorheiz_pv": 5.0,  # kWh: PV-Prognose morgen darunter -> vorheizen
    "vorheiz_plus": 5.0,  # K: Abschaltgrenze so weit anheben
    "puffer_min_nutz": 35.0,  # °C: darunter gilt der Puffer als leer (Reichweite)
    "puffer_min_unten": 25.0,  # °C: Mindesttemperatur Puffer unten (Anzeige Füllgrad / nutzbare Wärme)
    # Push-Nachrichten
    "push_haehne": 1.0,  # Vorschlag Hähne umstellen
    "notify_dienst": "",  # z. B. mobile_app_pixel_8
    "push_notaus": 1.0,
    "push_pumpe": 1.0,
    "push_offline": 1.0,
}
SETTINGS_LIST = {"fp_zeiten"}
SETTINGS_TEXT = {"neg_abregeln", "wetter_aktion_ab", "wetter_sturm_hoch", "wetter_hitze_zu", "ausfall_abwerfen", "ww_sonne_schalter", "wp_preis_art", "design", "akzent", "notstrom_stufe", "tarif_quelle", "tarif_anbieter", "tibber_token", "ep_akku_art", "ep_sel_normal", "ep_sel_halten", "ep_sel_laden", "strat_modus", "wp_steuerung", "km_tune_ziel", "km_nacht_profil", "km_ersatz_pool", "saison_sommer", "ansicht", "urlaub_lichter", "einspeise_art", "woche_anzeige", "wetter_ort", "muell_kalender", "muell_ical", "spar_adressen", "wp_vorrang", "hk1_art", "hk2_art", "hk3_art", "tarif_art", "kessel", "drossel_quelle", "tarif_zone", "prog_quelle", "prog_modell", "pool_token", "kuehlung", "fp_strategie", "fp_ausserhalb", "notify_dienst", "miner_ips", "solo_pool", "solo_adresse", "solo_worker", "pool_passwort", "ziel_sats_bis", "ziel_sats_ab"}

PV_SENSOR_ENTITY_ID = "sensor.s21_heizung_pv_ueberschuss"
OLD_PV_TEMPLATE_IDS = {"sensor.s21_pv_uberschuss", "sensor.s21_pv_ueberschuss"}
BETRIEBSART_ENTITY_ID = "select.s21_heizung_betriebsart"
ANWENDUNG_ENTITY_ID = "select.s21_heizung_anwendung"
OELWP_ENTITY_ID = "select.s21_heizung_oel_wp"  # Öl & Wärmepumpe: Automatik / Hand
ANWENDUNG_OPTIONS = ["Heizung", "Überschuss-Mining"]
BETRIEBSART_OPTIONS = ["Puffer", "Kühler"]
OLD_BETRIEBSART_IDS = ["input_select.s21_betriebsart"]

# Eigene Entitäten der Integration
STEUERUNG_OPTIONS = ["Automatik", "Hand"]
MODUS_OPTIONS = ["Nur PV-Überschuss", "PV + Wärmevorrang", "Nur Wärme"]
# Zahlen-Entitäten: Schlüssel -> (Name, Vorgabe, min, max, Schritt, Einheit, alter Paket-Helfer)
NUMBERS = {
    "min_watt": ("Mindestleistung je Miner", 1000, 500, 3500, 100, "W", "input_number.s21_min_watt"),
    "max_watt": ("Maximalleistung je Miner", 3000, 500, 3500, 100, "W", "input_number.s21_max_watt"),
    "hand_watt": ("Leistung im Handbetrieb (gesamt)", 2500, 500, 14000, 100, "W", None),
    "puffer_aus": ("Aus bei Puffer unten", 58, 30, 75, 1, "°C", "input_number.s21_puffer_aus"),
    "puffer_ein": ("Wieder ein bei Puffer unten", 50, 20, 70, 1, "°C", "input_number.s21_puffer_ein"),
    "vorrang_unter": ("Wärmevorrang unter (Puffer oben)", 45, 20, 70, 1, "°C", "input_number.s21_vorrang_unter"),
    "vorrang_watt": ("Leistung bei Wärmevorrang (gesamt)", 2000, 500, 14000, 100, "W", "input_number.s21_vorrang_watt"),
    "wasser_max": ("Notaus Wassertemperatur", 68, 40, 80, 1, "°C", "input_number.s21_wasser_max"),
    "prognose_schwelle": ("Wärmevorrang aussetzen ab PV-Prognose", 10, 0, 40, 1, "kWh", "input_number.s21_prognose_schwelle"),
    "ww_soll": ("Warmwasser Soll", 50, 30, 70, 1, "°C", None),
    # Öl & Wärmepumpe (Version 8.1) – im Dashboard von Hand einstellen
    "ow_wp_soll": ("Wärmepumpe Puffer-Soll", 50, 30, 60, 0.5, "°C", None),
    "ow_wp_ein": ("Wärmepumpe Wiedereinschalten unter", 45, 25, 58, 0.5, "°C", None),
    "ow_wp_sperre": ("Wärmepumpe Sperre über Puffer Mitte", 55, 30, 60, 0.5, "°C", None),
    "ow_wp_max_unten": ("Wärmepumpe Sperre über Puffer unten/Rücklauf", 55, 30, 60, 0.5, "°C", None),
    "ow_oel_ein": ("Öl freigeben unter Puffer Mitte", 45, 20, 70, 0.5, "°C", None),
    "ow_oel_aus": ("Öl sperren über Puffer Mitte", 50, 20, 75, 0.5, "°C", None),
    "ow_frost": ("Frostschutz: Öl immer frei unter Puffer Mitte", 35, 5, 50, 0.5, "°C", None),
    "ow_wp_min": ("Mindestlaufzeit Wärmepumpe", 20, 0, 120, 1, "min", None),
    "ow_oel_min": ("Mindestzeit Öl-Freigabe", 30, 0, 240, 1, "min", None),
    "ow_heiss": ("Meldung Puffer heiß über", 75, 50, 95, 1, "°C", None),
}
NUMBER_ENTITY = "number.s21_heizung_{}"
STATUS_ENTITY_ID = "sensor.s21_heizung_status"
HEIZBEDARF_ENTITY_ID = "binary_sensor.s21_heizung_heizbedarf"
STEUERUNG_ENTITY_ID = "select.s21_heizung_steuerung"
MODUS_ENTITY_ID = "select.s21_heizung_modus"
SIGNAL_UPDATE = "s21_heizung_update"
OLD_AUTOMATIONS = ["automation.s21_regelung", "automation.s21_sicherheit", "automation.s21_kuhlerpumpe", "automation.s21_kuehlerpumpe"]

MINER_LEISTUNG_ENTITY_ID = "sensor.s21_heizung_miner_leistung"
ERTRAG_ENTITY_ID = "sensor.s21_heizung_ertrag"
GEWINN_ENTITY_ID = "sensor.s21_heizung_gewinn"
STORE_KEY = "s21_heizung.lernen"
BACKUP_TYPE = "antminer_heizung_sicherung"
MAX_MINER = 4
PROFIL_ENTITY_ID = "select.s21_heizung_profil"
WAERME_ENTITY_ID = "sensor.s21_heizung_waerme"


# Braiins OS+ direkt (ohne Fremd-Integration)
BRAIINS_KEY = "_braiins"  # in den Optionen: {"1": {"ip":…, "user":…, "password":…}, …}
BRAIINS_INTERVAL_S = 10


def braiins_eid(platform: str, nr: int | str, key: str) -> str:
    return f"{platform}.s21_heizung_miner{nr}_{key}"


def braiins_rollen(nr: int | str, boards: int = 3) -> dict[str, str]:
    """Welche Rollen beim Verbinden automatisch auf die eigenen Miner-Entitäten zeigen."""
    n = int(nr)
    e = lambda p, k: braiins_eid(p, n, k)  # noqa: E731
    if n == 1:
        r = {
            "miner_switch": e("switch", "mining"),
            "power_limit": e("number", "leistungsziel"),
            "leistung": e("sensor", "leistung"),
            "hashrate": e("sensor", "hashrate"),
            "efficiency": e("sensor", "effizienz"),
            "avg_temp": e("sensor", "boardtemp"),
            "fluid_temp": e("sensor", "auslass"),
            "chips": e("sensor", "chips"),
            "pool": e("sensor", "pool"),
            "uptime": e("sensor", "laufzeit"),
            "expected_hashrate": e("sensor", "soll_hashrate"),
            "accepted": e("sensor", "shares_ok"),
            "rejected": e("sensor", "shares_abgelehnt"),
            "fan1": e("sensor", "luefter1"),
            "fan2": e("sensor", "luefter2"),
            "fan3": e("sensor", "luefter3"),
            "fan4": e("sensor", "luefter4"),
        }
        for b in range(1, min(3, boards) + 1):
            r[f"board{b}_temp"] = e("sensor", f"board{b}_temp")
            r[f"board{b}_hash"] = e("sensor", f"board{b}_hashrate")
            r[f"board{b}_chips"] = e("sensor", f"board{b}_chips")
            r[f"board{b}_freq"] = e("sensor", f"board{b}_freq")
            r[f"board{b}_volt"] = e("sensor", f"board{b}_volt")
        return r
    return {
        f"m{n}_switch": e("switch", "mining"),
        f"m{n}_power_limit": e("number", "leistungsziel"),
        f"m{n}_leistung": e("sensor", "leistung"),
        f"m{n}_hashrate": e("sensor", "hashrate"),
        f"m{n}_avg_temp": e("sensor", "boardtemp"),
        f"m{n}_efficiency": e("sensor", "effizienz"),
        f"m{n}_chips": e("sensor", "chips"),
    }
