# Tuning decisions and review method

This log describes the reasoning behind control changes. Keep raw observations,
equipment inventories and configuration details private.

## How a review session works

1. Obtain authorized read-only diagnostics, scorecards and recorder evidence.
   Store them privately, including the version, tariff and data-coverage metadata.
2. Cross-check grid import during tariff windows against recorder power integrals.
   Inspect gaps, handovers, prediction errors, top-ups and command verification.
   The integration's own scorecards are not independent evidence.
3. Exclude non-comparable load days and honor tariff holidays. Do not fill a
   missing interval with zero or infer a complete day from a partial grade.
4. Propose tuning only when observations support it. Obtain separate approval
   for production changes and preserve exact restoration values privately.
5. Record the algorithm decision here; review the next complete comparable period.

The success measure is grid import through the inverter during expensive hours.
Health dollars are TOU import cost. Whole-cycle savings additionally require
charging cost, comparable endpoint energy and bounded measurement uncertainty.
See the [measurement method](battery-bank-methodology.md).

## Release decisions

- **0.8.1:** grade learned control from measured outcomes. Guard startup readings
  and treat idle power separately from a feed frozen while power is flowing.
  Thresholds and exact boundary behavior are in [How it works](how-it-works.md).
- **0.9.0-0.9.3:** configurable settings, tariffs and holidays; dashboard outlook;
  first-install guidance and setup repairs. Keep late events from graded days
  attributable without grading non-TOU days.
- **0.9.4:** use hold during off-peak weekends and holidays in full-charge months,
  retaining weekly top-up and pre-TOU charge priorities. This control policy does
  not establish PV routing, a flat battery gauge or net savings.
- **0.9.5:** stay in charge mode once full during full-charge months. Hold can
  draw from a full bank and repeatedly trigger another charge on the tested
  inverter. A gauge change alone cannot quantify that energy. Limit the classic
  planner's conservative advice to periods when classic is in control.
- **1.0.0 candidate:** correct sampled-energy attribution across hour, tariff and
  date boundaries. Preserve stored field meanings and historical scorecards.
  Saved replay decisions remain unchanged. This does not establish absolute
  meter accuracy or fully reconcile all historical differences.
