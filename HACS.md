## 1. HACS Default Repository Submission

To get into the HACS default list, you submit a PR to the [hacs/default](https://github.com/hacs/default) repo. You'd add your repo URL to the `integration` file alphabetically. But before you submit, there are two prerequisites:

- **HACS Action** must pass on your repo (a GitHub Action that validates HACS compatibility)
- **Your integration should be added to [home-assistant/brands](https://github.com/home-assistant/brands)** - this is required for the icon/logo in the HA UI

The PR template will ask you to fill in details. Here's what you'd write:

**Repository:** `https://github.com/danrichardson/solarseed-peak-shaver`

**Description (for the PR):**

> Solarseed Peak Shaver calculates optimal overnight battery charging for solar + battery systems on time-of-use electricity rates. It reads the solar forecast, simulates battery levels through peak hours, and determines exactly how much grid charging is needed - so users don't overpay at peak rates or waste money charging more than necessary.
>
> Features: forecast-driven charging at scheduled hours, three-tier rate awareness (off-peak/mid-peak/peak), battery SOC monitoring with automatic stop, off-peak battery hold for low-solar months, on-demand recalculation, notifications, diagnostics, and three automation blueprints for inverter control.
>
> The tested inverter family is Bluetti AC500. Forecast input requires Solcast-shaped hourly detail; other hardware needs compatible automations and supervised verification.
>
> Part of the [Johnny Solarseed](https://johnnysolarseed.org) project.