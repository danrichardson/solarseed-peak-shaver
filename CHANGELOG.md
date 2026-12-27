# Changelog

## 1.0.0 - candidate, unreleased

- Correct sampled energy attribution across tariff, hour and midnight boundaries.
  The preceding interval is split before booking it; historical totals are retained.
- Update the setup guide and runtime reference for learned control, missing data,
  battery gauge limits and cost reporting.
- Keep the 0.9.5 charging policy, config keys, events, services, entity IDs and
  storage schema. Health reports mid-peak and peak grid-import cost only.

See the [roadmap](ROADMAP.md) for the remaining release checks.

## 0.9.5

- In full-charge months, stay in charge mode once the battery is full (night, after
  the weekly top-up, off-peak weekends and holidays) instead of hold. Verification
  treats pass-through as a full bank once full under the current charge command, still
  catches a fall onto battery, and ignores solar above the load. A restart keeps the
  running command when the saved state is recent.
- Log the classic planner's conservative advice only while classic is in control.

## 0.9.4

- Hold during off-peak weekends and holidays in configured full-charge months,
  including after weekly top-up completion. Other months retain solar-first operation.
- Explain the winter hold in the dashboard summary. Savings and hold-mode PV routing
  are not established by this policy change.

## 0.9.3

- Four-screen first install with learned sensor selection. New entries with both
  load and grid power start on learned; existing entries keep their planner.
- Validate tariffs during setup, describe every field, and report missing setup
  requirements through HA repairs. Correct blueprint import URLs and descriptions.
- Require HA 2024.12.0 for the options flow. Bundle the 0.9.1 and 0.9.2 work.

## 0.9.2 (included in 0.9.3)

- Add Plan Summary, Peak End Forecast and a stock-card dashboard with an invented-data
  preview. Hide absent pack charts and missing figures correctly.
- Treat non-finite learned sensor readings as missing.

## 0.9.1 (included in 0.9.3)

- Model tariff periods, prices, seasons, weekend overrides and holiday rules as data.
- Plan tomorrow with tomorrow's hours across season/weekend transitions.
- Price Health imports using the configured tariff and retain the prices used.

## 0.9.0

- Sectioned options preserve other settings; device-page selects/numbers update
  individual options. Reload only when required by changed timers/listeners.
- Carry events after a scored day's report into the next graded day.

## 0.8.2 (included in later 0.9.x releases)

- Apply PGE observed holidays consistently to planning, scoring and load history.
- Treat full-bank hold verification as inconclusive rather than an ignored command.
- Limit weekly top-ups to the last TOU day of the week.

## 0.8.1

- Add meter-based Health grades and review notifications alongside legacy scores.
- Guard classic startup against missing readings and require a second look before
  charging. Honor the calendar on every refresh and tolerate missing setup inputs.
- Distinguish idle readings from a frozen flowing-power feed.

## 0.8.0

- Price low-battery recovery in mid-peak planning; add staleness and command checks.
- Restore learned state safely after restart and add optional pack charge estimates
  and voltage-window capacity trends.

## 0.7.2

- Keep daily scoring from failing after a restart inside a rate window.

## 0.7.1

- Preserve inverter state on startup and reject parked-gauge discharge segments.

## 0.7.0

- Introduce learned charge/discharge curves, hourly load profiles, recorder backfill
  and a tariff-window planner that can run in shadow beside classic control.
