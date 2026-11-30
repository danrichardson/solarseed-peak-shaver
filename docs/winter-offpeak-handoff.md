# Winter off-peak hold test and implementation handoff

**Assignment:** test whether forecast-aware grid passthrough beats winter weekend
and holiday battery cycling. If it does, implement the smallest supported change
locally and leave it ready for review. Establish the result; do not assume it.

**Dan's priorities:** preserve backup power, avoid unnecessary discharge/refill
losses, and use the solar forecast. The inverter stays on for backup in both
policies. Its common always-on cost is accepted; only a measured difference between
modes belongs in the comparison. Report the decision in plain language, briefly.

## Start here

Repo: `solarseed-peak-shaver`. Read `AGENTS.md`, `docs/HANDOFF.md`, and
[Learned planner at a glance](how-it-works.md#learned-planner-at-a-glance).
Inspect `git status` and preserve existing edits.

Use **released v0.9.3** as the baseline, including holiday handling, the Friday
full top-up and precharge for the next TOU day. Inspect `planner.py`,
`learned_runtime.py`, the hold blueprint, and planner/holiday/runtime tests.
The early backtest's assumed weekend hold is not the baseline.

Prior scratch work is under ignored `analysis/winter_offpeak/`; raw exports are
under ignored `analysis/data/`. Start with `run.json`, `observed_validation.json`
and `replay.py`; the long report is optional. That experiment did **not** validate
actual savings: daylight hold-mode PV routing was unknown, the plant model missed
an observed cycle, and issued forecasts were replaced by a trailing-average proxy.
Fix those specific gaps instead of repeating the large parameter sweep. If the
ignored files are absent on this machine, say so; they are not in Git.

## 1. Define the candidate without changing the house

On winter off-peak weekends and holidays, pass grid power to the load and preserve
the battery. Leave enough space for expected PV. Use solar-first only when the
expected value of extra solar capture exceeds the extra cycling loss.

Test two changes separately:

| Candidate | What changes | What stays fixed |
| --- | --- | --- |
| A: hold | Replace ordinary off-peak discharge with passthrough | Weekly full calibration charge and next-TOU charging rules |
| B: forecast headroom | Add forecast-sized headroom; compare a 90% ceiling as a simple benchmark | Backup reserve, weekly calibration exception and next-TOU readiness |

Do not turn 90% into an assumed amount of bank energy. Use measured usable energy
and pack anchors. Do not deliberately discharge a full bank down to 90% merely
to satisfy a ceiling. A weekly calibration charge may legitimately finish full;
it must not immediately trigger discharge just to recreate headroom.
A 90% ceiling cannot override that full charge or the next-TOU charge. After a
weekly full charge, create headroom only through limited, forecast-justified
discharge above the backup reserve; otherwise hold at full.

Record the winter months, decision times, reserve and fallback rules before testing.
Start with November-February. Headroom must reflect PV that the actual hold mode
can accept before the next planned battery use, including direct load supply if
supported. Never spend the backup reserve to make forecast headroom.

## 2. Establish what passthrough actually does

First inspect saved readings and read-only configuration. Obtain current data only
through the access process in `AGENTS.md`. Save timestamped **issued** forecasts,
including hourly detail and issue time, as well as AC input/output, PV, mode,
battery gauge, pack readings and relevant inverter schedule settings.

If existing observations do not answer the question, prepare a short supervised
test at moderate and near-full battery energy. Use stable daylight intervals with
PV above meter noise. Establish whether TIME_CONTROL supplies PV to the load,
charges available battery space, or curtails it. Check any internal scheduled
charging and whether the commanded mode actually takes effect. Repeat enough
stable intervals to distinguish routing from changing clouds or load.

Before asking Dan to approve a live test, prepare the exact mode/settings changes,
start condition, duration, minimum backup reserve, monitoring, abort conditions
and restoration steps. Snapshot current settings. Restore the prior control state
at test end, on unexpected battery depletion, or before a TOU boundary. Leave
low-battery protection intact. Do not run an unattended test without a reliable
restoration mechanism. If no usable-energy backup minimum is recorded, include
that concrete choice in the test approval.

## 3. Validate and run the paired comparison

Use independent AC metering where available to resolve the known input/output
imbalance. Check charge taper, hold drift, floor handover and recovery against
observed behavior. Do not deliberately run the house to the floor for this test.
Bound the remaining meter and endpoint error; keep common inverter overhead equal
in both policies unless measurements establish a mode-dependent difference.

Replay baseline, A and B on identical load/PV traces, from the same usable battery
state through **21:00 after the next TOU day** (or its configured peak end). Keep
weekly calibration and next-TOU rules identical. Compare equal ending usable energy
using a validated refill model or a measured refill to a repeatable bank anchor.
Show any terminal adjustment separately. Gauge equality alone is insufficient.

Use several independent periods: aim for at least three low-PV periods and two
sunny or forecast-error cases. Include a holiday and a season boundary when data
permit. Thanksgiving 2026 was absent from the earlier exports; check availability
again, including the following Friday peak. Exclude detached-load days and report
gaps rather than filling missing PV with zero.

Decisions may see only forecasts issued before that decision. If issued forecasts
are unavailable, test A and the fixed ceiling separately, then capture forecasts
prospectively. Do not substitute actual future PV and call B validated. Freeze the
candidate rule before evaluating held-out periods; do not tune and score on the
same days. Observed A/B days have different weather/load: use them to validate
the model, not as an uncontrolled savings comparison.

## 4. Decide whether it passes

For each pair retain grid kWh and cost by tariff period, PV used/curtailed, battery
throughput, ending usable energy, and readiness at the next mid-peak and peak start.
Define differences as candidate minus released; negative grid/cost is better.

**Pass only if:**

- Reduced grid use remains positive after allowing for measured model, meter and
  endpoint uncertainty, both across held-out periods and in the intended low-PV
  conditions. Cost does not increase overall.
- Backup reserve is maintained and next-peak readiness is no worse; no additional
  peak grid purchase or low-battery handover is caused by the candidate.
- Sunny-day and bad-forecast tests demonstrate useful headroom or a safe return to
  solar-first, rather than assuming all winter days are dark.
- The conclusion survives plausible measured efficiency and **differential**
  overhead, without crediting the candidate for turning the backup inverter off.

Choose A if it passes and B adds no demonstrated benefit. Choose B if its forecast
behavior earns its extra complexity. If neither passes, keep the released rule
and identify the single most useful missing measurement. A failed model is not
evidence that the released policy is better.

## 5. Implement the supported result

Once the evidence passes, implement on a local branch. Keep the change in the
off-peak decision path and the inputs it requires. Reuse the tariff calendar,
forecast parser and learned energy model. Preserve weekly calibration, next-TOU
precharge, the no-peak-charge rule and existing event names/config keys.

Add hysteresis so small forecast updates do not chatter between modes. An update
may revise headroom but must not independently start a grid charge. Define a
reserve-preserving fallback for absent/stale forecasts or battery data; uncertain
readings must not trigger discretionary discharge. Add only settings the result
requires, with upgrade defaults and labels/descriptions in both string files.

Test dark and sunny weekends, Thanksgiving into Friday, weekly top-up completion,
Sunday precharge, January/February transition, forecast errors and staleness,
missing battery readings, full-bank hold, low-end recovery, and restarts in each
mode. Verify absent new options preserve documented upgrade behavior. Run
`python -m pytest -q`, applicable JSON checks, and the paired replay against the
final implementation, not just the prototype. Follow `REVIEW.md` for review.

## Authority and completion

This handoff defines offline testing and conditional local implementation. Live
mode, automation or configuration writes require Dan's explicit approval for each
action under `AGENTS.md`. Publishing, releasing and deployment are separate; Dan
accepts HACS installation. Prepare concrete tests and rollback before requesting
approval, and continue independent offline work while waiting.

Keep household data, forecasts, traces and detailed results under ignored
`analysis/`. Put only a short non-private decision in `docs/tuning-log.md` and
update runtime documentation if code changes. Update the live-state handoff only
after a verified live change. Do not advance unrelated roadmap work.

Deliver one concise decision: **change it / keep it / need this measurement**, a
small paired-results table, a reproducible command, and any code/test diff. State
what was actually measured and what still depends on an assumption. The goal is a
decision Dan can use, not another long report.
