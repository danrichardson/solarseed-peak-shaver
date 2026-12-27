# How the Peak Shaver works

This reference covers the unreleased 1.0.0 candidate. See the
[handoff](HANDOFF.md) for release status and the
[0.9.5 guide](https://github.com/danrichardson/solarseed-peak-shaver/blob/v0.9.5/docs/how-it-works.md)
for the previous version.
Release history is in [CHANGELOG.md](../CHANGELOG.md); older runtime descriptions
remain available in Git. New entries with load and grid sensors use learned control.
Entries without a planner key retain classic control; upgrades do not switch planners.

## Learned planner at a glance

The runtime reads the battery gauge, inverter AC input/output power and DC solar
power once a minute. The pure [planner](../custom_components/solarseed_peak_shaver/planner.py)
returns one mode and a reason. Only the selected planner fires control events.

| Priority | Situation | Requested behavior |
|---|---|---|
| 1 | Peak on a TOU day | Discharge: solar, then battery, with hardware grid fallback |
| 2 | Mid-peak | Discharge; top up if predicted peak need plus margin exceeds remaining energy |
| 3 | Night before a TOU day | Prepare for that day's window; full-charge months stay in charge mode once full; other months hold before/after a timed charge |
| 4 | Weekly top-up pending in a full-charge month | Charge to full, with a 24-hour expiry |
| 5 | Other off-peak time | Charge mode (battery kept full) in full-charge months; discharge in other months |

The mid-peak top-up starts as late as the estimated charge rate permits and stops
by peak start. A running top-up aims 0.2 kWh beyond the calculated need to avoid
oscillation. The handover estimate includes recharge from the gauge floor to the
configured recovery level. It is a model estimate, not an observed bill.

Before a TOU day, the default full-charge months are November, December and January.
Those months use full precharge and then stay in charge mode until mid-peak start,
which a UPS-style inverter runs as grid pass-through with the battery kept full. An untrained model or missing gauge also uses
full precharge unless the runtime already regards the bank as full. In other months,
the planner combines a load quantile, discounted solar and reserve margin, converts
the need through the discharge curve, and estimates charging time through the charge
curve. It holds while waiting and after reaching the target. A surplus can continue
discharging toward the target if the inverter was not already holding.

After peak end, the night rule uses tomorrow's season and hours. The weekly top-up
is owed after the last TOU day of the Monday-Sunday week, not before every holiday.
It persists across midnight and restarts, and expires after 24 hours or at the next
TOU transition. Only full-charge months act on it.

### Thanksgiving and winter weekends

Holidays are off-peak all day. In a full-charge month, the evening before a holiday,
the holiday itself and weekends request charge mode after any weekly top-up, so the
grid carries the house and keeps the battery full until the next mid-peak start.
Outside those months the ordinary off-peak rule is solar first, then battery.
Version 0.9.5 changed the full-charge policy because the tested AC500 could draw
from a full battery in hold mode and repeatedly restart the night charge. If Home Assistant stops in a full-charge month, the
inverter is likely left in charge mode, so the grid carries the house through mid-peak
and peak until control returns.

Hold means the integration asks the inverter to preserve the bank while the grid
serves the load. It does not guarantee a flat gauge or zero battery draw. PV acceptance
and internal scheduled charges depend on the inverter. Some PV input in hold does
not establish whether it offsets load, charges packs or would otherwise be curtailed.
A policy comparison needs independent input/output measurements and comparable
starting/ending usable energy; gauge movement alone cannot establish efficiency.

## Measurements and learning

[learning.py](../custom_components/solarseed_peak_shaver/learning.py) maintains three
curves in five-point gauge bands: discharge AC energy per gauge point, net grid-charge
energy and full-rate hours per point, and solar-charge energy per point. Observations
decay with a 30-day half-life. Load profiles retain 14 completed TOU days and 14 other
days, with each clock hour observed for at least 45 minutes and at least 20 hours
needed to admit a day. Sizing becomes trained after 150 discharge gauge points and
five TOU load days. Earlier estimates use priors and full precharge.

The learner accumulates energy between gauge steps. It drops a segment when the
power regime changes or readings are missing, and skips the first partial point.
A sample gap over 15 minutes is discarded. A discharge segment parked for over two
hours or over 1 kWh without a gauge step is discarded. These checks are not a general
SOC discontinuity detector: a jump in the same direction as an aligned charging
segment can still enter a charge curve. A hold-to-discharge regime transition starts
a new segment, so a regression for that transition does not validate all gauge jumps.

### Full-bank detection and pack anchors

The runtime treats a gauge of 100% as full immediately. At 97-99%, a commanded charge
with net grid input below 150 W for ten ticks also establishes full. The flag clears
when the gauge falls below the smaller of 98% and two points below its full anchor.
The flag survives restart. It is an operational gauge claim, not independently
measured usable energy. A discontinuous jump to 100% can set it without recharge.

Optional pack tracking integrates current from a gauge-full anchor. It exposes
charge estimates and Ah delivered between configured loaded-voltage thresholds.
A new full anchor can reset these estimates; BMS percentages and the inverter gauge
may disagree. Neither percent is guaranteed linear in usable AC energy. Clean
capacity runs require stable voltage crossings and are rejected after excessive
charging, current gaps or a long restart. Compare runs at similar load. Pack tracking
does not replace the planner's gauge or decide its charge target.

## Missing data, restart and command checks

Unknown, unavailable, empty and non-finite readings are missing, not zero. A configured
PV sensor that cannot be read prevents learning; an unconfigured PV sensor means no PV.
Planning bridges a missing gauge for at most 15 minutes. Frozen readings are not bridged.

The optional stale-data timer defaults to 20 minutes (zero disables it). If all watched
values remain unchanged while power flows, learning and verification pause and the
planner uses its no-gauge behavior. If all configured power sensors read 10 W or less,
the timer resets as idle; a freeze during idle is therefore undetectable by this rule.
One alert marks a freeze and one marks recovery.

At night, missing gauge data falls back to full precharge. In mid-peak it leaves the
inverter on battery unless a top-up is already running; peak always requests discharge.
The inverter's own limits remain the backstop. Ten consecutive runtime failures cause
one discharge request and an error notification while learned control is selected.

On restart, the runtime restores a valid command if the state was saved less
than 90 minutes ago. Older records without a save time use the command time
instead. Otherwise power flows may identify the current mode. The first acting tick can start a charge but
cannot stop a charge or release a hold. Near full, low load, strong PV, missing gauge
or hardware low-battery recovery can make mode inference inconclusive.

Verification begins after three minutes, requires two consecutive mismatches, and
allows three resends per commanded mode before one failure alert. Full-bank hold and
near-full charge are deliberately inconclusive rather than failures. A listener count
only proves something hears the event; it does not prove an inverter obeys it.

## Tariff and settings

The tariff has one mid-peak window immediately followed by one peak window. Off-peak
fills the rest. Hours are integers, peak ends by 23:00, and prices cannot fall toward
peak. Equal mid-peak and peak start gives a two-price plan; it holds before peak and
has not been verified on hardware. Multiple peak windows and midnight-spanning peak
windows are refused. Prices are USD/kWh.

Defaults are PGE-style 07-17 mid-peak and 17-21 peak on weekdays, with mid-peak 0.1670
and peak 0.4313 USD/kWh; off-peak price is unset. Confirm prices with your utility.
Optional seasons replace hours/prices by month. A weekend override needs weekdays-only
off. Holidays are always off-peak: None, PGE, US federal, or custom rules and one-off
dates. Observed-date rules can cross a year boundary. One calendar governs planning,
scoring and load-history day type.

Configure opens Battery and sensors, Tariff, Learned planner, Third-party packs,
Notifications and Classic planner (legacy). Saving a section preserves other sections
and unknown keys. The device page exposes Planner, Utility holidays, Peak margin,
Load quantile, Solar confidence and Gauge floor; they take effect without reload.
Timer/listener/pack configuration changes reload the entry under the same restart
guards. [options.py](../custom_components/solarseed_peak_shaver/options.py) is the
source of truth for reload keys. Switching to classic while learned requested charge
or hold releases it to battery, so changing the planner is a control action.

## Energy, cost and Health

The runtime estimates energy using the current power reading over the preceding
valid sample interval. The 1.0 candidate splits that interval at clock hours before
assigning load or grid energy, including tariff and date boundaries. Earlier versions
assigned the whole interval to its ending hour/period. Historical records are not
rewritten. Missing/frozen intervals and gaps over 15 minutes are not filled.

This remains sampled telemetry, not a billing meter: fast power changes can be missed,
and a current reading can differ from the average over the preceding minute.
Daily summary energy is rounded to 0.01 kWh; saved in-progress grid counters to 0.001 kWh.
A rounded zero is not proof of zero physical import. Missing intervals are not proof
of zero either. For precise review, integrate recorder power states/statistics, check
coverage and compare with an independent meter.

| Figure | Meaning | What it does not include |
|---|---|---|
| Health cost_usd | Mid-peak and peak inverter grid kWh at that day's stored prices | Overnight/off-peak purchases; net savings |
| Off-peak inverter import cost | Complete off-peak grid integral times confirmed applicable rates | A clean separation of battery charging from household passthrough |
| Overnight battery charging cost | Requires a stated allocation of net input, PV and losses | Cannot be inferred from a gauge increase |
| Net savings | Comparable baseline cost minus measured policy cost, with endpoint energy and uncertainty | Cannot be claimed from avoided TOU imports alone |

Entering an off-peak price does not change the meaning of Health cost_usd or add a
whole-cycle savings report. Schema version remains 1, and persisted config keys,
events, services and existing field meanings are preserved.

Ten minutes after peak end, a TOU day receives the worst applicable Health grade:

| Measure | Good | Fair | Poor |
|---|---|---|---|
| Peak grid energy | Under 0.2 kWh | Exactly 0.2 kWh | Over 0.2 kWh |
| Mid-peak grid energy | Under 0.5 kWh | At least 0.5 kWh | - |
| Gauge reaches floor in TOU window | No | Yes | - |
| Longest frozen stretch | At most 30 min | Over 30 min | Over 60 min |
| Command verification | No exhausted retries | - | Exhausted retries |
| Peak-end prediction error | At most 10 points | Over 10 points | - |

Health is review if any of the last seven graded days is Poor, the last three are
not Good, or signed peak-end error averages more than eight points in magnitude over
at least five predictions. Otherwise a Fair day means watch; all Good means good.
A day without grid samples and without a long freeze may have no grade. Partial data
can still produce a grade, so inspect coverage independently. Weekends and holidays
are ungraded. Events after scoring on a scored day carry to the next graded day;
events on an unscored weekend do not. Daily messages are one per graded day, with
one review notification when Health changes to review.

## Entities, dashboard and setup repairs

Plan Summary explains the learned decision in one sentence. Learned Plan exposes its
reason, target, model readiness, tariff and data status. Learned Energy Remaining is
a curve estimate. Peak End Forecast uses mean load, whereas sizing uses the load
quantile and reserve, so a forecast above the floor can coexist with a planned top-up.
It is unavailable when untrained, missing a gauge or without a planned peak; its
why_none attribute explains why. Under classic these remain a shadow, not control.

The [dashboard](../dashboards/solarseed.yaml) uses stock cards. It shows Now, next peak,
Health and dollars, forecast errors and optional pack trends. Edit the entity-ID block
before saving; check conditional cards outside edit mode. The preview is drawn with
invented data. Live rendering and a real paste/save remain separate verification gates.

Every ten minutes after HA is running, setup checks look for absent configured sensors,
missing learned load/grid configuration, forecasts without hourly detail and unheard
control events. Problems create a repair and one log entry per change. They clear on a
later successful check. No phone notification or inverter action comes from this check.
A present but unavailable sensor is handled as missing data by the planners, rather
than as a setup repair.

## Events, blueprints and services

The integration does not directly call the inverter. The three blueprints map
charge_start to grid charge, charge_stop to solar/battery operation, and preserve_start
to hold. On the tested AC500 these are STANDARD, PV_PRIORITY and TIME_CONTROL.
TIME_CONTROL depends on the inverter's internal periods and clock. Keep hardware
protection enabled. Other inverter mappings require supervised verification.

The domain prefix for events and services is solarseed_peak_shaver. Recalculate
requests the coordinator calculation; it can act under classic's normal guards.
Performance Report and Export History return stored results. Backfill Learning
rebuilds the curves and load history from recorder statistics and replaces the model
only when usable discharge or grid-charge curve points exist. Backfill is a write to
planner state, not a read-only diagnostic action.

Diagnostics redact the notify target but are **not anonymous**: they contain sensor
IDs, settings, timestamps, forecasts, energy history and optional pack details.
Inspect diagnostics and exports before sharing them publicly.

## Classic planner (legacy)

Classic continues to calculate beside learned control. It uses a kWh battery sensor,
a flat effective load, hourly Solcast detail and historical solar corrections to
simulate the TOU window. Scheduled and forecast-triggered coordinator refreshes can start a classic charge
inside their allowed paths. The learned planner uses forecasts only inside its
minute decision rules. Battery updates
stop a classic charge at target. Seasonal preservation has its own months and switch;
these do not configure the learned planner's full-charge months.

Classic guards missing sensors and startup transients. Its first calculation schedules
a second look after 60 seconds before starting a charge; startup does not release a
hold. TOU calendar checks apply to refreshes as well as timers. The old A-F score and
classic prediction sensors remain available, but Health is the primary daily report
when the learned power sensors are configured.

## Persistence and restart limits

The history store retains up to 90 scorecards and the learned model, load profile,
full/top-up state, recent commanded mode, current day's sampled counters, late events
and optional pack tracker. It is saved periodically and at relevant transitions;
an abrupt outage can lose unsaved observations. An open learning segment and sample
clock restart empty, so downtime is not integrated as if it were observed.

Classic prediction snapshots, SOC checkpoints, solar actuals, charge events, minimum
SOC and active-charge flag are in memory. Its post-restart scorecard may be partial.
Learned control has its own persisted state and restart rules described above; the
classic active-charge flag does not describe whether learned control is charging.
