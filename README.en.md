# 🔥 Antminer Heating – heat your home with bitcoin miners in Home Assistant

A Home Assistant integration that turns **water-cooled Antminers** (e.g. S21 Hydro, S19 Hydro – Braiins OS, VNish or Bitmain firmware) into a **heating system** – one miner or up to four in the same cooling loop. It works with a buffer tank, PV surplus, wood stove, oil boiler and hot water, and comes with its own full-screen page in the sidebar. Everything is configured **on the page**, no YAML.

> The page and the dashboard card are available in **German and English**. The language follows your Home Assistant language and can be changed under Settings → Help & diagnostics.

## Two use cases
- **Heating:** the miner heats a buffer tank (PV, heat priority, stove, oil, hot water).
- **Surplus mining (new in 2.1):** air-cooled or hydro miners only use PV power that would otherwise be exported – battery first, staged miners, smoothing against clouds, and it only mines when bitcoin per kWh pays more than your feed-in tariff. Switch any time (Settings → Use case, the wizard, or `select.s21_heizung_anwendung`).

## Highlights
- **Automatic or manual control** with a safe start/stop sequence (pumps first, run-on afterwards), emergency stop on hot water or failed pumps, push notifications with action buttons.
- **Modes:** PV surplus only · PV + heat priority · heat only; buffer/cooler operating mode with automatic pump switching.
- **Schedule (today & tomorrow):** hour-by-hour forecast of miner power, PV, grid share, buffer temperature, “buffer full” and “stove/oil needed”. Strategies: control · PV · **spot price** (cheapest hours, buffer never below target) · heat demand (day/night target) · manual time windows.
- **Dynamic tariffs:** Tibber, Nord Pool, EPEX Spot, aWATTar and others.
- **Is it worth it?** Live break-even price: bitcoin revenue per kWh + value of the heat (replaces oil/wood) vs. your power price – optionally used for control.
- **Learns your house:** buffer cooling per outdoor temperature and daily heat demand (kWh/day, heating limit).
- **Direct miner connection** (pyasic or Braiins OS+ API) – no hass-miner needed; autotuning status, errors in plain language, locate LED, **solo lottery** with one click.
- **Miner lab:** Eco/Normal/Turbo/Auto profiles, watchdog with auto restart, efficiency test (sweet spot), hashboard heat map, achievements and records, shareable stats image.
- **Analysis:** profit per hour, payback, heating seasons, monthly PDF report.
- **Setup wizard, demo mode, diagnostics download, dashboard card, energy dashboard counters.**

## Online demo
Try the page with sample data, no installation: `https://chrissi9290.github.io/Antminer-Heizung/demo/?lang=en` (after enabling GitHub Pages for the `/docs` folder).

## Installation
1. HACS → Integrations → ⋮ → Custom repositories → `https://github.com/chrissi9290/Antminer-Heizung` (category Integration).
2. Install “Antminer Heizung”, restart Home Assistant.
3. Settings → Devices & services → Add integration → “Antminer Heizung”.
4. Open “Antminer Heizung” in the sidebar – the setup wizard starts automatically.

## Dashboard card
```yaml
type: custom:antminer-heizung-card
fahrplan: true
```

## Free & open source
All features are free – no license key, no account, no data sent to third parties (except bitcoin price data from mempool.space).

## Disclaimer
You operate the system at your own risk. The integration supports but does not replace hardware safety devices (pressure relief, overheat protection).
