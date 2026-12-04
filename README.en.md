# 🏠 Hauszentrale for Home Assistant

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://hacs.xyz)
![License](https://img.shields.io/badge/License-MIT-green.svg)

**One page for your whole home:** PV and power, heating and heat pump, rooms, lights and devices, presence, cameras – and, if you like, heating with the waste heat of bitcoin miners. Hauszentrale ("home hub") is a Home Assistant integration with its own full-screen page in the sidebar. It **controls things itself**, **learns your house** and shows where you can save money. Everything is set up **on the page** – no YAML, no cloud, no subscription.

![Overview with energy flow](docs/uebersicht.png)

> Screenshots show the built-in demo mode. The page is available in German, English, French, Dutch and Spanish (follows your Home Assistant language). 🇩🇪 [Deutsche Anleitung](README.md) · 📝 [Changelog (German)](CHANGELOG.md)

## Who is it for?

| You have … | Hauszentrale … |
|---|---|
| ☀️ **a PV system** (with or without battery) | spreads the surplus over battery, EV, heat pump, heating rod, appliances and miners, plans with PV forecast and spot prices, shows self-consumption and autarky |
| ⛏️ **bitcoin miners** (Antminer Hydro, air-cooled, Bitaxe/NerdQAxe …) | turns them into a heater or a surplus load – pump sequence, emergency stop, schedule, revenue and profit after power cost |
| 🔥 **a heating system or heat pump** | runs rooms with schedules, lowers the flow temperature, finds hydraulic balancing issues, detects short cycling and tells you what really saves |
| 🏠 **a smart home** | brings rooms, lights, blinds, scenes, presence, cameras, doorbell and emergency sensors together on one page |

No miner? No problem – switch off what you don't need under **Features** (or in the setup wizard); those pages disappear.

## Highlights
- **PV & power:** live and historic energy flow, energy manager with priorities, 48-hour plan, dynamic tariffs (Tibber, Nord Pool, EPEX, aWATTar …), up to 3 home batteries (charge sign per battery), appliances at the cheapest time, energy cost forecast against your monthly instalments.
- **Mining:** water-cooled Antminers as heating (up to four in one loop), air-cooled and small miners (AxeOS) for surplus mining, profiles and auto-tune, schedule strategies, profit per hour, direct miner connection (pyasic / Braiins API), safety stop.
- **Heating & heat pump:** rooms and thermostats with schedules, separate room sensors, lowest possible flow temperature, hydraulic balancing per room, heat-pump cycling/COP/SCOP analysis, house as heat storage, presence-based heating, open-window detection without contacts, night setback test, building profile.
- **Learns & saves:** thermal model per room (cool-down, heating power, solar gain), weather feed-forward, schedule suggestions from motion sensors, hot water by habit, learned house load, "Why?" explains every decision.
- **Home & security:** rooms, scenes, presence, camera surveillance with snapshots and push, doorbell, motion lights, emergency sensors, weather warnings and waste calendar.
- **Views & displays:** ESP display builder (12 common displays, many pages, 13 building blocks, live preview, ready-made ESPHome code), reorder/hide menu tabs, wall view, dashboard cards.

## Installation
1. HACS → ⋮ → Custom repositories → `https://github.com/chrissi9290/Antminer-Heizung` (type Integration).
2. Install **Hauszentrale**, restart Home Assistant.
3. Settings → Devices & services → Add integration → **Hauszentrale**.
4. Open **Hauszentrale** in the sidebar – the setup wizard starts automatically (with a demo mode).

Requirements: Home Assistant 2024.12 or newer and HACS. Everything else is optional – Hauszentrale uses what is already in Home Assistant.

## Free & private
All features are free and open source – no license key, no account, no cloud. Data only leaves your home for public lookups you use (bitcoin price from mempool.space, weather from Open-Meteo, DWD warnings via Bright Sky, NiceHash price).

## Disclaimer
Use at your own risk. The integration supports but does not replace hardware safety devices (pressure relief, overheat protection). Work on heating and electrics only by professionals.

## License
[MIT](LICENSE)
