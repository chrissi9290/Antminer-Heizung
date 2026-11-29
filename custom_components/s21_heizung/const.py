"""Konstanten für die S21-Heizung-Integration."""

DOMAIN = "s21_heizung"
VERSION = "1.0.0"

PANEL_URL = "s21-heizung"
PANEL_COMPONENT = "s21-heizung-panel"
PANEL_TITLE = "S21 Heizung"
PANEL_ICON = "mdi:fire-circle"
STATIC_URL = "/s21_heizung_static"

ANY_ONOFF = ["switch", "binary_sensor", "input_boolean", "sensor"]

# Rollen je Gruppe: (Schlüssel, Vorgabe-Entity, erlaubte Domains, Label DE, Label EN)
GROUPS: dict[str, list[tuple[str, str, list[str], str, str]]] = {
    "anlage": [
        ("puffer_oben", "sensor.shelly1pmg4_e4b063786bc0_temperatur_2", ["sensor"], "Puffer 2 oben (Miner-Puffer)", "Buffer 2 top"),
        ("puffer_unten", "sensor.shelly1pmg4_e4b063786bc0_temperatur_3", ["sensor"], "Puffer 2 unten (Miner-Puffer)", "Buffer 2 bottom"),
        ("wasser1", "sensor.shelly1pmg4_e4b063786bc0_temperatur_4", ["sensor"], "Wasser Miner 1", "Miner water 1"),
        ("wasser2", "sensor.shelly1pmg4_e4b063786bc0_temperatur_5", ["sensor"], "Wasser Miner 2", "Miner water 2"),
        ("leistung", "sensor.miner_zyber_leistung", ["sensor"], "Miner-Leistung (gemessen)", "Miner power (measured)"),
        ("netz", "", ["sensor"], "Netz-/PV-Sensor (Rohwert in W oder kW)", "Grid/PV sensor (raw, W or kW)"),
        ("pv", "sensor.s21_heizung_pv_ueberschuss", ["sensor"], "PV-Überschuss (positiv, von der Integration berechnet)", "PV surplus (positive, computed)"),
        ("durchfluss", "", ["sensor"], "Durchfluss Miner-Kreis (optional, l/min oder l/h)", "Flow miner loop (optional)"),
        ("kuehlpumpe", "switch.shelly1pm_e89f6d866c0e", ["switch"], "Kühlerpumpe", "Cooler pump"),
    ],
    "heizung": [
        ("puffer1_oben", "", ["sensor"], "Puffer 1 oben (optional)", "Buffer 1 top (optional)"),
        ("puffer1_unten", "", ["sensor"], "Puffer 1 unten (optional)", "Buffer 1 bottom (optional)"),
        ("kamin_temp", "", ["sensor"], "Kamin Kesseltemperatur", "Stove boiler temperature"),
        ("kamin_heiss", "", ["sensor"], "Kamin Wasser heiß (zum Puffer)", "Stove hot water (to buffer)"),
        ("kamin_kalt", "", ["sensor"], "Kamin Wasser kalt (vom Puffer)", "Stove cold water (from buffer)"),
        ("kamin_pumpe", "", ANY_ONOFF, "Kamin Pumpe / Relais", "Stove pump / relay"),
        ("kamin_waerme", "", ["sensor"], "Kamin Wärmemenge gesamt (kWh, optional)", "Stove heat quantity (kWh, optional)"),
        ("oel_vorlauf", "", ["sensor"], "Ölheizung: Puffer → Ölheizung", "Oil: buffer → boiler"),
        ("oel_ruecklauf", "", ["sensor"], "Ölheizung: Heizkörper → Puffer", "Oil: radiators → buffer"),
        ("oel_leistung", "", ["sensor"], "Ölheizung Stromaufnahme (Shelly, W)", "Oil boiler power draw (W)"),
        ("oel_brenner", "", ANY_ONOFF, "Ölbrenner läuft (optional, statt Stromaufnahme)", "Oil burner running (optional)"),
        ("ventil", "cover.ventil_heizung", ["cover", "switch", "binary_sensor", "input_boolean"], "Dreiwegeventil Puffer/Regulär", "3-way valve"),
        ("zirkpumpe", "switch.shellyplugmg3_70af09e48ebc", ["switch", "binary_sensor"], "Zirkulationspumpe Heizkreis", "Heating circulation pump"),
        ("aussentemp", "", ["sensor", "weather"], "Außentemperatur (optional)", "Outdoor temperature (optional)"),
    ],
    "prognose": [
        ("pv_prognose_rest", "sensor.energy_production_today_remaining", ["sensor"], "PV-Prognose heute noch (kWh)", "PV forecast remaining today (kWh)"),
        ("pv_prognose_morgen", "sensor.energy_production_tomorrow", ["sensor"], "PV-Prognose morgen (kWh)", "PV forecast tomorrow (kWh)"),
        ("speicher_soc", "", ["sensor"], "Hausspeicher Ladestand (%, optional)", "Home battery SOC (%, optional)"),
    ],
    "miner": [
        ("miner_switch", "switch.s21_active", ["switch"], "Miner an/aus", "Miner on/off"),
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
    "warmwasser": [
        ("ww_temp", "", ["sensor"], "Warmwasser Temperatur", "Hot water temperature"),
        ("ww_ventil", "", ["switch", "input_boolean"], "Warmwasser Ladeventil / -pumpe (Miner → Warmwasser)", "Hot water charging valve/pump"),
    ],
    "pumpen": [
        ("pumpe2", "switch.shellyplugmg3_70af09e48ebc", ["switch", "input_boolean"], "2. Umwälzpumpe (startet mit dem Miner)", "2nd circulation pump"),
        ("wetter", "", ["weather"], "Wetter (für Vorheizen)", "Weather (for pre-heating)"),
    ],
    "steuerung": [
        ("steuerung", "select.s21_heizung_steuerung", ["select"], "Hand / Automatik (von der Integration)", "Manual / automatic"),
        ("modus", "select.s21_heizung_modus", ["select", "input_select"], "Modus (von der Integration)", "Mode"),
        ("betriebsart", "select.s21_heizung_betriebsart", ["select", "input_select"], "Betriebsart Puffer/Kühler (von der Integration)", "Operating mode"),
        ("status", "sensor.s21_heizung_status", ["sensor", "input_text"], "Status (von der Integration)", "Status"),
        ("heizbedarf", "binary_sensor.s21_heizung_heizbedarf", ["binary_sensor"], "Heizbedarf (von der Integration)", "Heat demand"),
    ],
}

STEP_TITLES = {
    "warmwasser": ("Warmwasser", "Hot water"),
    "pumpen": ("Pumpen & Wetter", "Pumps & weather"),
    "anlage": ("Miner-Kreis & Puffer 2", "Miner loop & buffer 2"),
    "heizung": ("Heizsystem (Kamin, Öl, Heizkreis)", "Heating system"),
    "prognose": ("PV-Prognose & Speicher", "PV forecast & battery"),
    "miner": ("Miner (hass-miner)", "Miner (hass-miner)"),
    "boards": ("Hashboards & Lüfter (hass-miner)", "Hashboards & fans"),
    "steuerung": ("Steuerung (Paket s21_heizung.yaml)", "Control (package)"),
}

# Einstellungen (auf der Seite änderbar). Zahlen, außer den Schlüsseln in SETTINGS_TEXT.
SETTINGS: dict[str, float | str] = {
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
    # Regelung und Ablauf
    "regel_intervall_min": 10.0,  # Minuten zwischen Leistungsänderungen (Automatik)
    "pumpe2_mit": 1.0,  # 2. Umwälzpumpe mit dem Miner starten
    "pumpe2_aus": 1.0,  # 2. Umwälzpumpe nach dem Miner wieder ausschalten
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
    # Push-Nachrichten
    "push_haehne": 1.0,  # Vorschlag Hähne umstellen
    "notify_dienst": "",  # z. B. mobile_app_pixel_8
    "push_notaus": 1.0,
    "push_pumpe": 1.0,
    "push_offline": 1.0,
}
SETTINGS_TEXT = {"notify_dienst"}

PV_SENSOR_ENTITY_ID = "sensor.s21_heizung_pv_ueberschuss"
OLD_PV_TEMPLATE_IDS = {"sensor.s21_pv_uberschuss", "sensor.s21_pv_ueberschuss"}
BETRIEBSART_ENTITY_ID = "select.s21_heizung_betriebsart"
BETRIEBSART_OPTIONS = ["Puffer", "Kühler"]
OLD_BETRIEBSART_IDS = ["input_select.s21_betriebsart"]

# Eigene Entitäten der Integration
STEUERUNG_OPTIONS = ["Automatik", "Hand"]
MODUS_OPTIONS = ["Nur PV-Überschuss", "PV + Wärmevorrang", "Nur Wärme"]
# Zahlen-Entitäten: Schlüssel -> (Name, Vorgabe, min, max, Schritt, Einheit, alter Paket-Helfer)
NUMBERS = {
    "min_watt": ("Mindestleistung", 1000, 500, 3500, 100, "W", "input_number.s21_min_watt"),
    "max_watt": ("Maximalleistung", 3000, 500, 3500, 100, "W", "input_number.s21_max_watt"),
    "hand_watt": ("Leistung im Handbetrieb", 2500, 500, 3500, 100, "W", None),
    "puffer_aus": ("Aus bei Puffer unten", 58, 30, 75, 1, "°C", "input_number.s21_puffer_aus"),
    "puffer_ein": ("Wieder ein bei Puffer unten", 50, 20, 70, 1, "°C", "input_number.s21_puffer_ein"),
    "vorrang_unter": ("Wärmevorrang unter (Puffer oben)", 45, 20, 70, 1, "°C", "input_number.s21_vorrang_unter"),
    "vorrang_watt": ("Leistung bei Wärmevorrang", 2000, 500, 3500, 100, "W", "input_number.s21_vorrang_watt"),
    "wasser_max": ("Notaus Wassertemperatur", 68, 40, 80, 1, "°C", "input_number.s21_wasser_max"),
    "prognose_schwelle": ("Wärmevorrang aussetzen ab PV-Prognose", 10, 0, 40, 1, "kWh", "input_number.s21_prognose_schwelle"),
    "ww_soll": ("Warmwasser Soll", 50, 30, 70, 1, "°C", None),
}
NUMBER_ENTITY = "number.s21_heizung_{}"
STATUS_ENTITY_ID = "sensor.s21_heizung_status"
HEIZBEDARF_ENTITY_ID = "binary_sensor.s21_heizung_heizbedarf"
STEUERUNG_ENTITY_ID = "select.s21_heizung_steuerung"
MODUS_ENTITY_ID = "select.s21_heizung_modus"
SIGNAL_UPDATE = "s21_heizung_update"
OLD_AUTOMATIONS = ["automation.s21_regelung", "automation.s21_sicherheit", "automation.s21_kuhlerpumpe", "automation.s21_kuehlerpumpe"]
