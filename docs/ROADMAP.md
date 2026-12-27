# Feature notes

The active plan is [ROADMAP.md](../ROADMAP.md). These item numbers are stable
because code comments refer to them. Detailed household examples and historical
experiments are retained privately; the [runtime reference](how-it-works.md)
describes the current candidate.

1. **Pack capacity trends.** Integrate pack current between repeatable loaded
   voltage crossings after a full anchor. Compare like operating conditions and
   reject interrupted runs. Optional pack sensors shipped in 0.8.0; a trend is
   not an independent measurement of absolute capacity.
2. **Pack charge estimates.** Integrate amp-hours from an anchor and show the BMS
   gauge alongside. Shipped in 0.8.0. Anchor quality limits the estimate.
3. **Handover cost.** Include the modeled inverter recovery charge when sizing
   reserve and a mid-peak top-up. Shipped in 0.8.0; recovery is configurable.
4. **Staleness.** Distinguish missing/frozen readings from idle operation. Do not
   learn from missing observations. Shipped in 0.8.0 and refined in 0.8.1.
5. **Restart safety.** The first acting calculation may start a charge but must
   not stop one or release a hold. Shipped in 0.8.0 with later startup guards.
6. **Dashboard.** Current plan, next peak, Health, prediction and optional pack
   trends shipped in 0.9.2. Voltage curves and energy-per-band charts remain ideas.
7. **Utility holidays.** One calendar governs planning, grading and load history.
   Presets, custom rules and observed-day shifts are implemented. Boundary tests
   include observed holidays crossing a year.
8. **Tariff as data.** Prices, seasons, weekend schedules and holidays shipped in
   0.9.1. The supported shape remains off-peak, one mid-peak window, then one peak
   window. Unsupported shapes are refused in forms.
9. **Optional pack top-off.** Future idea only. Establish a demonstrated need and
   hardware constraints first. No rewiring, extra charger or live test is approved.
10. **Outage mode.** Future idea only. Requires verified inverter behavior, a
    usable reserve and restoration rules. Current software does not manage it.
11. **Handover behavior.** Future measurement question. Do not infer a firmware
    rule from one configuration, or run a low-end experiment without approval.

Keep new work proportional to the measured problem. P7 starts only after the
remaining P6 gates close.
