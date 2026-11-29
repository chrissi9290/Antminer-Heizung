"""Konstanten für die S21-Heizung-Integration."""

DOMAIN = "s21_heizung"
VERSION = "0.1.0"

PANEL_URL = "s21-heizung"
PANEL_COMPONENT = "s21-heizung-panel"
PANEL_TITLE = "S21 Heizung"
PANEL_ICON = "mdi:fire-circle"
STATIC_URL = "/s21_heizung_static"

# Rollen je Einrichtungsschritt: (Schlüssel, Vorgabe-Entity, erlaubte Domains, Label DE, Label EN)
GROUPS: dict[str, list[tuple[str, str, list[str], str, str]]] = {
    "anlage": [
        ("puffer_oben", "sensor.shelly1pmg4_e4b063786bc0_temperatur_2", ["sensor"], "Puffer oben", "Buffer top"),
        ("puffer_unten", "sensor.shelly1pmg4_e4b063786bc0_temperatur_3", ["sensor"], "Puffer unten", "Buffer bottom"),
        ("wasser1", "sensor.shelly1pmg4_e4b063786bc0_temperatur_4", ["sensor"], "Wasser Miner 1", "Miner water 1"),
        ("wasser2", "sensor.shelly1pmg4_e4b063786bc0_temperatur_5", ["sensor"], "Wasser Miner 2", "Miner water 2"),
        ("leistung", "sensor.miner_zyber_leistung", ["sensor"], "Miner-Leistung (gemessen)", "Miner power (measured)"),
        ("pv", "sensor.pv_ueberschuss", ["sensor"], "PV-Überschuss (W, positiv = Überschuss)", "PV surplus (W, positive = surplus)"),
        ("kuehlpumpe", "switch.shelly1pm_e89f6d866c0e", ["switch"], "Kühlerpumpe", "Cooler pump"),
        ("zirkpumpe", "switch.shellyplugmg3_70af09e48ebc", ["switch"], "Zirkulationspumpe", "Circulation pump"),
        ("ventil", "cover.ventil_heizung", ["cover"], "Dreiwegeventil (zu = Puffer im System)", "3-way valve (closed = buffer in system)"),
    ],
    "miner": [
        ("miner_switch", "switch.s21_active", ["switch"], "Miner an/aus", "Miner on/off"),
        ("power_limit", "number.s21_power_limit", ["number"], "Leistungsziel (Power Limit)", "Power limit"),
        ("hashrate", "sensor.s21_hashrate", ["sensor"], "Hashrate", "Hashrate"),
        ("expected_hashrate", "sensor.s21_expected_hashrate", ["sensor"], "Soll-Hashrate", "Expected hashrate"),
        ("efficiency", "sensor.s21_efficiency", ["sensor"], "Effizienz", "Efficiency"),
        ("avg_temp", "sensor.s21_average_temperature", ["sensor"], "Ø Temperatur", "Average temperature"),
        ("fluid_temp", "sensor.s21_fluid_temperature", ["sensor"], "Kühlmittel laut Miner", "Fluid temperature"),
        ("board1_temp", "sensor.s21_board_0_temperature", ["sensor"], "Board 1 Temperatur", "Board 1 temperature"),
        ("board2_temp", "sensor.s21_board_1_temperature", ["sensor"], "Board 2 Temperatur", "Board 2 temperature"),
        ("board3_temp", "sensor.s21_board_2_temperature", ["sensor"], "Board 3 Temperatur", "Board 3 temperature"),
        ("board1_hash", "sensor.s21_board_0_hashrate", ["sensor"], "Board 1 Hashrate", "Board 1 hashrate"),
        ("board2_hash", "sensor.s21_board_1_hashrate", ["sensor"], "Board 2 Hashrate", "Board 2 hashrate"),
        ("board3_hash", "sensor.s21_board_2_hashrate", ["sensor"], "Board 3 Hashrate", "Board 3 hashrate"),
        ("chips", "sensor.s21_total_active_chips", ["sensor"], "Aktive Chips", "Active chips"),
        ("pool", "sensor.s21_active_pool", ["sensor"], "Pool", "Pool"),
        ("accepted", "sensor.s21_pool_accepted_shares", ["sensor"], "Shares angenommen", "Accepted shares"),
        ("rejected", "sensor.s21_pool_rejected_shares", ["sensor"], "Shares abgelehnt", "Rejected shares"),
        ("uptime", "sensor.s21_uptime", ["sensor"], "Laufzeit", "Uptime"),
    ],
    "steuerung": [
        ("regler", "input_boolean.s21_regler_aktiv", ["input_boolean"], "Regler aktiv", "Controller active"),
        ("modus", "input_select.s21_modus", ["input_select"], "Modus", "Mode"),
        ("status", "input_text.s21_status", ["input_text"], "Status", "Status"),
        ("heizbedarf", "binary_sensor.s21_heizbedarf", ["binary_sensor"], "Heizbedarf", "Heat demand"),
        ("min_watt", "input_number.s21_min_watt", ["input_number"], "Mindestleistung", "Minimum power"),
        ("max_watt", "input_number.s21_max_watt", ["input_number"], "Maximalleistung", "Maximum power"),
        ("puffer_aus", "input_number.s21_puffer_aus", ["input_number"], "Aus bei Puffer unten", "Off at buffer bottom"),
        ("puffer_ein", "input_number.s21_puffer_ein", ["input_number"], "Ein bei Puffer unten", "On at buffer bottom"),
        ("vorrang_unter", "input_number.s21_vorrang_unter", ["input_number"], "Wärmevorrang unter (Puffer oben)", "Heat priority below (buffer top)"),
        ("vorrang_watt", "input_number.s21_vorrang_watt", ["input_number"], "Leistung bei Wärmevorrang", "Power at heat priority"),
        ("wasser_max", "input_number.s21_wasser_max", ["input_number"], "Notaus Wassertemperatur", "Emergency stop water temperature"),
        ("standardwerte", "script.s21_standardwerte", ["script"], "Skript Standardwerte", "Defaults script"),
    ],
}

STEP_TITLES = {
    "anlage": ("Anlage", "System"),
    "miner": ("Miner (hass-miner)", "Miner (hass-miner)"),
    "steuerung": ("Steuerung (Paket s21_heizung.yaml)", "Control (package s21_heizung.yaml)"),
}
