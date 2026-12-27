# Solarseed Peak Shaver roadmap

**1.0.0 is an unreleased candidate.** The current release is
[0.9.5](https://github.com/danrichardson/solarseed-peak-shaver/releases/tag/v0.9.5).
See the [handoff](docs/HANDOFF.md) for the candidate scope and the
[changelog](CHANGELOG.md) for version history.

**Next step:** independently review the privacy work and identify any remaining
exposure before the release decision. Keep the supporting evidence private.

## 1. How to work on a chunk

Work on one chunk at a time. Read AGENTS.md, the handoff, this file and
[REVIEW.md](REVIEW.md). Check the branch, uncommitted work and outgoing commits.
Keep unrelated changes intact. Run the complete test suite before edits and
before committing. Use a dedicated branch and stage files by name.

Record the plan, validation, open questions and next step in the log. For
runtime changes, compare saved decisions and events when authorized evidence
is available. Record any gaps. Ask an independent reviewer to check the result.

A merge, push, tag, release, HACS installation and each production change need
separate owner authorization. An update to main alone does not ship a release.
Verify the installed version after the owner installs it and restarts HA.

## 2. Progress

| # | Chunk | Release | Review | Status |
|---|---|---|---|---|
| P1 | Holidays and full-bank hold verification | 0.8.2 | yes | Included in 0.9.3 |
| P2 | Settings and late-event accounting | 0.9.0 | yes | Included in 0.9.3 |
| P3 | Tariff as data | 0.9.1 | yes | Included in 0.9.3 |
| P4 | Stock-card dashboard and outlook | 0.9.2 | yes | Included in 0.9.3. Native UI checks remain in P6. |
| P5 | First install and setup repairs | 0.9.3 | yes | Released. Native UI checks remain in P6. |
| P6 | Ready to be seen | 1.0.0 | In progress | Accounting reviewed. Release checks remain open. |
| P7 | Refill | | | Waiting for P6 |

## 3. Owner direction

Make the integration installable and understandable in the native Home Assistant
interface. Keep the [feature notes](docs/ROADMAP.md) stable so code references
continue to work. Use the [tuning log](docs/tuning-log.md) for design decisions.

## 4. Product direction

- Learn battery behavior and inverter load instead of treating a gauge as a
  linear energy measurement. Classic remains selectable as legacy.
- The integration requests modes through three events; blueprints translate
  them for the inverter. It never talks directly to the inverter.
- Judge measured TOU import and honest cost reporting, not an unverified savings
  estimate. Keep improvements proportional to demonstrated problems.
- Unknown readings, stillness at idle, full-bank behavior and gauge jumps need
  explicit handling. Do not make a claim the sensors cannot support.

## 5. Development rules

- Obtain approval before publishing, deploying, rewriting history or changing production.
- Do not rename or remove persisted CONF_* keys, event names, services or entity unique IDs
  without migration or compatibility.
- Do not change existing scorecard meanings without storage migration/versioning.
- Never commit household traces, credentials, network details, private equipment
  inventories or the times of personal actions. Keep them under ignored analysis.
- Use ASCII and omit agent branding and co-author lines.
- Treat missing, unknown or frozen observations as gaps.

Anything acting automatically must be fenced by its applicable option, safe when
blind, quiet on restart, visible in state/logs, bounded in retries/notifications
and tested at missing/absent-key boundaries. Never request peak charging.
A first acting tick may start a charge and do nothing else.

| Automatic behavior | Bound |
|---|---|
| Daily Health message | Once per graded day, ten minutes after peak end |
| Review-needed message | Once per change to review |
| Frozen/back message | Once per transition; stale_minutes = 0 disables |
| Command resend | Three per commanded mode, then one alert |
| Setup repair check | Every ten minutes after HA is running; logs only on change |

## 6. Chunks

### P1-P5: completed scope

P1 added one holiday calendar and inconclusive full-bank hold verification.
P2 added section-preserving settings and late-event carry.
P3 added configurable prices, seasons, holidays and tomorrow's tariff scheduling.
P4 added stock-card dashboard, plan summary and peak-end forecast.
P5 added four-screen install, field guidance, setup repairs and blueprint URLs.
Native UI checks remain open because the test suite uses mocks.

### P6. Ready to be seen (1.0.0)

The candidate includes the interval accounting correction, tests and updated
documentation. The version pair identifies the code on main. It does not
indicate that a release has shipped.

| Release check | Status and evidence needed |
|---|---|
| Accounting | Reviewed. Regression tests cover delayed samples, midnight, holidays and missing readings. Existing records retain their meanings. |
| Privacy | Review remaining exposure in hosted history and cached content. Resolve it or obtain an explicit owner decision before release. |
| Home Assistant interface | Complete the native checks below in an isolated test installation. |
| Runtime follow-up | Observe a complete overnight and time-of-use cycle, including the daily report. |
| CI | Require passing validation, hassfest and HACS checks for the exact release commit. |
| Final review | Independently verify the release evidence and outstanding limitations. |

#### Native UI acceptance

Use an explicitly designated isolated scratch HA, synthetic sensors, no production
mode entities and no automations listening to the production control events.
Creating another entry on production is not isolation.

| Check | Evidence required |
|---|---|
| Four install screens | Labels/descriptions, optional off-peak blank, tomorrow forecast suggestion |
| Invalid inputs | Load without grid refused; peak end 24 refused; tariff error detail rendered |
| Options | Section menu and merge; unrelated options preserved |
| Tuning entities | Labels/ranges; permitted scratch changes apply without unintended reload |
| Repair | Wrong scratch sensor produces readable list; restoration clears it after check interval |
| Blueprint | README URL imports; leave automation disabled/uncreated |
| Dashboard | Raw paste/save; config.ids/templates work; IDs survive; no missing-entity errors |
| Conditional cards | Packs hidden when absent outside edit mode; unknown forecast handled |
| Cleanup | Delete only test resources; verify isolated scratch returns to its starting state |

Production read-only UI may inspect existing forms without submitting, existing
tuning entities, repairs and dashboard. It cannot substitute for scratch write
tests. API checks cannot establish rendered labels, templates or save behavior.

#### Fresh observation

Check an overnight charge and the following complete tariff window. Compare
actual mode, load, solar, grid import and gauge readings with the plan, event
history and subsequent Health grade. Record the observed software version,
meter coverage, gaps and restarts. Keep household measurements private.
Observations of an earlier version cannot verify a later candidate.

### P7. Refill

When P6 is Done, use the feature notes and private evidence to propose three
bounded next chunks. Do not start new features while release gates remain open.

## 7. Idea shelf

Outage mode (feature note 10), optional pack top-off (9), handover behavior (11),
better measurement of losses, configurable Health thresholds if evidence supports
it, another forecast adapter and another inverter family. None are part of P6.
Research publications are retained privately and require a separate publication task.

## 8. Log

- P1-P5 delivered calendar, settings, tariff, dashboard and setup improvements.
- P6 corrected interval accounting and documented the limits of sampled energy.
  Independent review accepted the accounting change. Earlier replay checks
  preserved the observed control decisions and events.
- The 1.0.0 candidate builds on 0.9.5. The full local suite passed with 793
  tests. Native UI, complete-cycle evidence, privacy and final release review
  remain open. See the checklist above before shipping.
