# MalDruck — Home Assistant Integration

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://github.com/hacs/integration)
[![GitHub Release](https://img.shields.io/github/release/IVRYSimon/homeassistant-maldruck.svg)](https://github.com/IVRYSimon/homeassistant-maldruck/releases)

Custom component for [MalDruck](https://github.com/IVRYSimon/coloring-printer) — the self-hosted coloring page printer for kids.

## Features

- **Sensors** — Prints today, total pages, total prints, last printed page, printer status
- **Buttons** — Print random + one button per category (Tiere, Pferde, Prinzessin, ...)
- **Number** — Adjustable daily print limit directly from HA
- **Services** — `maldruck.print_random`, `maldruck.print_category`, `maldruck.print_page` for use in automations

## Installation

### HACS (recommended)

1. Open HACS → Integrations → ⋮ → Custom repositories
2. Add `https://github.com/IVRYSimon/homeassistant-maldruck` as **Integration**
3. Find "MalDruck" in HACS and install
4. Restart Home Assistant

### Manual

1. Copy `custom_components/maldruck/` into your HA `config/custom_components/` folder
2. Restart Home Assistant

## Setup

1. Settings → Integrations → Add Integration → search **MalDruck**
2. Enter your server URL (e.g. `http://10.0.9.94`) and API token
3. Done — entities appear immediately

## Entities

| Entity | Type | Description |
|---|---|---|
| `sensor.maldruck_prints_today` | Sensor | Prints used today |
| `sensor.maldruck_total_pages` | Sensor | Total pages available |
| `sensor.maldruck_total_prints` | Sensor | All-time print count |
| `sensor.maldruck_last_printed` | Sensor | Name of last printed page |
| `sensor.maldruck_printer_status` | Sensor | `ok` / `degraded` |
| `button.maldruck_print_random` | Button | Print a random page |
| `button.maldruck_print_random_tiere` | Button | Print random from category |
| `number.maldruck_daily_limit` | Number | Daily limit (0 = unlimited) |

## Services

### `maldruck.print_random`
Print a random coloring page.

### `maldruck.print_category`
```yaml
service: maldruck.print_category
data:
  category: "Tiere"
```

### `maldruck.print_page`
```yaml
service: maldruck.print_page
data:
  page_id: "tiere--katze-01"
```

## Automation Example

```yaml
automation:
  - alias: "Ausmalbild-Button"
    trigger:
      - platform: state
        entity_id: binary_sensor.my_button
        to: "on"
    action:
      - service: maldruck.print_random

  - alias: "Tiere-Button Doppelklick"
    trigger:
      - platform: event
        event_type: zha_event
        event_data:
          command: double_press
    action:
      - service: maldruck.print_category
        data:
          category: "Tiere"
```

## Note on categories

Category buttons are created once when the integration loads. If you add new folders to your coloring pages directory, reload the integration (Settings → Integrations → MalDruck → ⋮ → Reload) to pick up new categories.
