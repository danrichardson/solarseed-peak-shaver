# [Solarseed](https://johnnysolarseed.org) Peak Shaver

**A Home Assistant integration for solar + battery peak shaving.**

If you have solar panels, a battery, and time-of-use electricity rates, this integration figures out how much to charge your battery overnight so you can ride through the expensive hours on solar and stored energy - instead of paying peak rates to the grid.

## The problem it solves

You're on TOU rates. You have solar and a battery. Every night you face the same question: *how much should I charge from the grid while rates are cheap, so I don't get caught buying power at peak prices tomorrow?*

Charge too much and you wasted money on grid power you didn't need - the sun would have covered it. Charge too little and you're buying power at 3-5x the off-peak rate during the evening peak.

The Peak Shaver answers that question automatically, every night, using your solar forecast. It handles the calculations, monitors your battery, sends you notifications, and tells your inverter what to do - through automation blueprints you configure once.

## How it works

1. Runs at your scheduled hours (default: 3, 4, 5, 6 AM) and whenever the solar forecast updates
2. Reads your current battery level and the hourly solar production forecast
3. Projects your battery level at mid-peak start, accounting for overnight drain
4. Simulates hour-by-hour through mid-peak and peak: solar production minus your base load
5. Finds the lowest point - if the battery would drop below your safety floor, calculates exactly how much more charge you need
6. Fires an event to start grid charging (or confirms no charging is needed)
7. Monitors the battery and fires a stop event when the target is reached
8. Sends you notifications at each step (if enabled)

### Three-tier rate awareness

The shaver understands three rate periods: off-peak, mid-peak, and peak. This matters because if there's going to be a deficit during peak, it's better to charge during mid-peak at a moderate rate than to buy power at full peak pricing. The forecast recalculation window runs from your overnight schedule hours through peak start - so a forecast update during mid-peak can still trigger a charge decision before the most expensive hours hit.

For PGE's Time of Day plan as an example: off-peak is $0.09/kWh (overnight/weekends), mid-peak is $0.18/kWh (7 AM - 5 PM weekdays), and peak is $0.44/kWh (5 PM - 9 PM weekdays).

### Off-peak battery hold

During low-solar months (configurable, default Nov-March), the integration fires a hold event at the end of peak hours. The idea: in winter, your solar won't refill the battery tomorrow. Instead of letting it drain overnight on household loads, the integration tells your inverter to hold the current battery level and draw from the grid for everything else. Your stored energy stays put until the next peak window when you actually need it. The next morning's scheduled calculation run takes over from there, deciding whether any additional off-peak charging is needed.

## What you need

- **A battery system** with a Home Assistant sensor reporting available energy in kWh (any brand - Bluetti, Tesla, Enphase, EG4, Victron, SolarEdge, DIY server rack, whatever)
- **A solar forecast integration** - [Solcast](https://github.com/BJReplay/ha-solcast-solar) or [Forecast.Solar](https://www.home-assistant.io/integrations/forecast_solar/) with hourly data
- **Time-of-use electricity rates** where peak hours cost more than off-peak

## Installation

### HACS (recommended)

1. Open HACS in Home Assistant
2. Three-dot menu > **Custom repositories**
3. Add `https://github.com/danrichardson/solarseed-peak-shaver` as an **Integration**
4. Search for "Solarseed Peak Shaver" and install
5. Restart Home Assistant
6. **Settings > Devices & Services > Add Integration** > search "Solarseed"

### Manual

Copy `custom_components/solarseed_peak_shaver` into your Home Assistant `config/custom_components/` directory. Copy the `blueprints` folder into your Home Assistant `config/blueprints/` directory. Restart.

## Setup

### Step 1: Integration config (3 screens)

The config wizard walks you through three screens:

**Screen 1 - Battery & Solar**

| Setting | What it means | Example |
|---------|--------------|---------|
| Battery SOC sensor | Sensor reporting your available battery energy in kWh | `sensor.available_battery_kwh` |
| Solar forecast sensor | Your Solcast or Forecast.Solar entity | `sensor.solcast_pv_forecast_forecast_today` |
| Battery capacity | Total usable storage in your system | Your configured kWh scale |
| Base load | Your average hourly draw during a normal day | 0.6 kW |
| Minimum safe SOC | The battery floor you never want to hit | 1.5 kWh |

**Screen 2 - Rate Schedule**

| Setting | What it means | Default |
|---------|--------------|---------|
| Mid-peak start | When mid-peak rates begin | 7 (7 AM) |
| Peak start | When the most expensive rates begin | 17 (5 PM) |
| Peak end | When peak rates end | 21 (9 PM) |
| Weekdays only | Most TOU plans are weekday-only | Yes |
| Calculation hours | When to run the overnight math | 3,4,5,6 |

**Screen 3 - Notifications & Off-Peak Hold**

| Setting | What it means | Default |
|---------|--------------|---------|
| Enable notifications | Send notifications when charging decisions are made | Yes |
| Notification service | Your notify target, e.g. `notify.mobile_app_yourphone` | (empty) |
| Minimum charge to act on | Ignore charge amounts below this | 0.5 kWh |
| Off-peak battery hold | After peak ends in low-solar months, hold battery level and draw from grid | Yes |
| Hold months | Which months solar won't refill the battery | 11,12,1,2,3 |

All settings can be changed later through the integration's **Configure** button, which
opens a menu of sections (Battery and sensors, Tariff, Learned planner, Third-party packs,
Notifications, Classic planner). Saving a section changes only that section. The Tariff
section holds the rate hours, the prices per kWh, optional seasons and the utility holidays
(presets for PGE and US federal, or your own rules such as `11-thu-4` and one-off dates);
the defaults are PGE Time of Day. The planner, the utility holidays and four
learned-planner tuning values are also settings on the device page, and take effect within
a minute without a restart.

### Step 2: Import the blueprints

The integration tells your battery *what* to do. The blueprints tell your inverter *how* to do it.

Go to **Settings > Automations & Scenes > Blueprints**, click **Import Blueprint**, and paste each URL below. After importing, click **Create Automation** from each blueprint to configure it. Each one asks for just two things: your inverter's mode entity and the value to set.

**Solarseed - Start Grid Charging** ([import](https://github.com/danrichardson/solarseed-peak-shaver/blob/main/blueprints/automation/solarseed_peak_shaver/charge_start.yaml))

```
https://github.com/danrichardson/solarseed-peak-shaver/blob/main/blueprints/automation/solarseed_peak_shaver/charge_start.yaml
```

Fires when charging is needed. Configure with:
- Your inverter mode entity (e.g. `select.ac500_ups_mode`)
- The grid charging value (e.g. `STANDARD`)

**Solarseed - Stop Charging / Solar Priority** ([import](https://github.com/danrichardson/solarseed-peak-shaver/blob/main/blueprints/automation/solarseed_peak_shaver/charge_stop.yaml))

```
https://github.com/danrichardson/solarseed-peak-shaver/blob/main/blueprints/automation/solarseed_peak_shaver/charge_stop.yaml
```

Fires when the battery reaches target or no charging is needed. Configure with:
- Your inverter mode entity
- The solar priority value (e.g. `PV_PRIORITY`)

**Solarseed - Off-Peak Battery Hold** ([import](https://github.com/danrichardson/solarseed-peak-shaver/blob/main/blueprints/automation/solarseed_peak_shaver/preserve_start.yaml))

```
https://github.com/danrichardson/solarseed-peak-shaver/blob/main/blueprints/automation/solarseed_peak_shaver/preserve_start.yaml
```

Fires at end of peak during configured low-solar months. Configure with:
- Your inverter mode entity
- The hold value (e.g. `TIME_CONTROL` or `PASSTHROUGH`)

The blueprints handle both `select` and `switch` entity types automatically.

## Sensors

The integration creates five sensors under a "Solarseed Peak Shaver" device:

| Sensor | What it tells you |
|--------|-------------------|
| **Target SOC** | How much energy your battery should have (kWh) |
| **Charge Needed** | How much to add from the grid overnight (kWh) |
| **Projected Minimum Battery** | The lowest your battery will get during the rate window |
| **Battery at Peak Start** | Where your battery will be when mid-peak rates begin |
| **Charge Below** | The SOC threshold where charging would kick in (kWh) |

**Charge Below** answers the question: "how low would my battery have to be *right now* before the algorithm starts charging?" It's calculated as your current SOC minus the headroom between the projected minimum and the safety floor. If your battery is above this value, you're safe. If it drops below, the next calculation will trigger grid charging. It's a quick way to gauge how much margin you have on any given day.

### Learned planner (0.7.0, optional)

The original planner assumes one percent of battery is worth `capacity / 100` kWh and
that the house draws one fixed base load. On a real system both can be well off, and
both drift. From 0.7.0 the integration can measure them instead.

Open the integration's **Configure** dialog, **Battery and sensors** (the planner itself is
under **Learned planner**, and on the device page), and set:

| Setting | What to pick |
|---------|--------------|
| **Battery gauge sensor (percent)** | The percent your inverter reports. Optional; derived from SOC and capacity if empty |
| **House load power sensor** | Power the inverter delivers to the house |
| **Grid power sensor** | Power the inverter takes from the grid |
| **Solar power sensor** | Optional |
| **Planner in control** | Leave on `classic` at first |

With the planner on `classic` nothing about control changes. Two new sensors show what
the learned planner would do and why:

| Sensor | What it tells you |
|--------|-------------------|
| **Learned Plan** | `charge`, `hold` or `discharge`, with the reason and target as attributes |
| **Learned Energy Remaining** | kWh the battery will deliver before the inverter hands over to the grid, from the learned curve |
| **Plan Summary** | The plan in one plain sentence (0.9.2) |
| **Peak End Forecast** | The gauge expected at the end of the next planned peak window, in percent (0.9.2) |

Call `solarseed_peak_shaver.backfill_learning` once to train it from your recorder
history. When its plans look right for a few days, switch **Planner in control** to
`learned`. It then drives the same three events, with these rules: never charge in the
peak window; charge in mid-peak only to cover the peak window and finish before it;
time the overnight charge to end when mid-peak starts and hold the battery until then;
in the months you list as "full", charge every night before a TOU day until the inverter
stops. Switching back to `classic` is the same one setting.

Details: [docs/how-it-works.md](docs/how-it-works.md).

### Dashboard (0.9.2)

[`dashboards/solarseed.yaml`](dashboards/solarseed.yaml) is a ready dashboard made of stock
cards only (Home Assistant 2024.10 or later). It answers, in order: what it is doing now and
why; whether the next peak will be covered; how the last seven graded days went, in grades
and dollars; what it predicted against what happened; and the third-party packs' capacity
trend, if you track packs. Create a new dashboard, open its raw configuration editor, and
paste the file; set your battery gauge (and pack sensors) in the id list at the top first.

![The dashboard, drawn with invented data](docs/dashboard.png)

The picture uses invented numbers and is drawn by a script from the file's own cards and
templates, not photographed in Home Assistant.

## On-demand recalculation

You don't have to wait for the next scheduled run. There are two ways to trigger the calculation immediately:

**Button entity** - A "Recalculate" button is created under the Solarseed Peak Shaver device. Press it from the dashboard, an automation, or the entity page. You'll find it at `button.solarseed_peak_shaver_recalculate`.

**Service call** - Call `solarseed_peak_shaver.recalculate` from Developer Tools > Services, scripts, or automations. No parameters needed.

Both methods run the full calculation, update all sensors, and fire events exactly as a scheduled run would.

## Events

The integration fires these events on the Home Assistant event bus. The blueprints listen for them, but you can also use them in your own automations.

| Event | When | Data |
|-------|------|------|
| `solarseed_peak_shaver_charge_start` | Charging is needed | current_soc, target_soc, charge_needed, solar_forecast |
| `solarseed_peak_shaver_charge_stop` | Target reached or no charging needed | current_soc, target_soc |
| `solarseed_peak_shaver_preserve_start` | Off-peak battery hold triggered | current_soc, month |

## Background

Discussion and development history on the [DIY Solar Power Forum](https://diysolarforum.com/threads/using-homeassistant-for-peak-shaving.105312/).

Part of the [Johnny Solarseed](https://johnnysolarseed.org) project - teaching Oregon homeowners to build and manage their own solar systems.

## License

MIT

## Contributing

Issues and PRs welcome. If you're running this on a different inverter/battery combo, I'd love to hear how it works for you.
