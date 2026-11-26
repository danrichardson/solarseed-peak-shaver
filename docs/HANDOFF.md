# Solarseed Peak Shaver handoff

## RESUME HERE

**Last live verification: 2026-11-24.** HACS installed and latest were both
`v0.9.3` (release commit `f35d36e`). Home Assistant 2026.11.2 reports integration
version 0.9.3 and a loaded entry. The learned planner was in control, Health read
`good`, the battery feed was current, and the reported inverter mode agreed with the
plan. Plan Summary and Peak End Forecast were available. Each of the three control
events had one listener. After the setup-check interval there were no Solarseed repair
issues or error-level logs. Release validation passed 756 tests, Python 3.12/3.13 CI,
hassfest and HACS checks. This is a deployment check. Weekday performance still needs
the first data review.

### Thanksgiving, 2026-11-26

The live calendar recognized Thanksgiving on November 24. PGE prices the entire holiday
off-peak. P1 approved treating Thanksgiving as a non-TOU day. The learned planner skips
the Wednesday night charge for Thursday and uses the usual off-peak daytime mode,
solar first and then battery (`PV_PRIORITY` on the AC500). The house can draw the battery down
under its usual load with the inverter's low-battery protection still in place. There is
no holiday scorecard or daily grade.

From 21:00 Thursday, the planner prepares for Friday, a regular TOU day. November is
configured as a full-charge month, so the planner charges if needed and holds until
Friday's mid-peak start. The weekly top-up remains Friday evening. See the
[Thanksgiving tests](../tests/test_holidays.py#L114) and
[PGE Time of Day](https://portlandgeneral.com/takecontrol).

The Wednesday-night and Thursday decisions are covered by tests. The saved live
verification predates both. To confirm a specific rundown, compare the Learned Plan
reason and the inverter's mode history with the gauge and AC input. The completed
November 21 low-end experiment is a separate event.

### What is next

- **From 2026-11-30:** follow the [tuning review](tuning-log.md#how-a-review-session-works).
  Exclude Nov 22 and 23 because the inverter carried atypically little load. Exclude
  Thanksgiving from the TOU comparison. Compare mid-peak and peak grid kWh and cost
  at the inverter, along with predictions, top-ups, handovers and data staleness.
  Check whether Health grades agree with the underlying readings.
- **UI checks still open:** inspect options, tariff, tuning entities and dashboard in
  Home Assistant. The included image is a preview with sample data. The scratch
  first-install flow, repair display and blueprint import need explicit authorization.
  See [P6's checklist](../ROADMAP.md#p6-ready-to-be-seen-100---dans-word-first).
- **1.0/P6:** wait for the data review and Dan's approval. The
  [root roadmap](../ROADMAP.md) is the build plan. [REVIEW.md](../REVIEW.md) governs reviews.

## Decisions behind 0.9.3

- **Nov 13-21, measure before planning.** The inverter gauge is nonlinear for the
  mixed bank. The learned planner uses measured charge/discharge curves and hourly load.
  The November 21 test delivered about 18.7 kWh AC from full to grid handover near 3%
  even with SOC Low at 1%. The AC500 recharged to its recovery level. November through
  January use full pre-TOU night charges. Other months size the charge from learned
  demand and solar. See the [findings](winter-2026-findings.md) and
  [methodology](battery-bank-methodology.md).
- **Nov 16-22, shadow first, then switch.** 0.7.x ran the learned planner in shadow
  while classic controlled the inverter. The learned planner took control November 22.
  0.8.0 added optional pack estimates and capacity trends, priced low-battery handover
  and handled stale readings and restarts.
- **Nov 22-23, check readings and grade from meters.** 0.8.1 fixed false starts at
  startup and distinguished an idle system from a frozen feed. Health grades use actual
  grid input and planner behavior. The live battery-kWh helper's availability fix is
  recorded in the [tuning log](tuning-log.md).
- **Nov 23-24, P1-P5.** P1 added tariff holidays and stopped false hold alarms at full.
  P2 added sectioned settings and carried late events from graded days into the next
  grade. P3 made periods, prices, seasons and holidays configurable. P4 added the
  dashboard and two outlook sensors. P5 improved first install, blueprint guidance and
  setup repairs. New entries with load and grid sensors start on learned. Existing
  entries keep their planner. Classic is legacy. The minimum HA version is 2024.12.0.

## Operating references

- [Docs index](README.md) for runtime reference, research, and historical material.
- [Agent instructions](../AGENTS.md) for live access and deployment. The box is
  production. Ask for a fresh temporary HA administrator before another live check,
  remove the local token cache afterward, and keep raw data under ignored `analysis/`.
  Dan approves writes and accepts HACS updates in the UI.
- [Previous handoff in Git](https://github.com/danrichardson/solarseed-peak-shaver/blob/70f2479/docs/HANDOFF.md),
  also available as `git show 70f2479:docs/HANDOFF.md`.
