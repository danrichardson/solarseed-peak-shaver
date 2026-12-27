# Reviewing work on Solarseed Peak Shaver

**To run it, say:** `review the last chunk per REVIEW.md` (or name the chunk).
Use a fresh independent session. The builder does not review its own work.
The [roadmap](ROADMAP.md) holds status and the build plan.

## 1. Purpose

Check behavior against real sensor limitations and the user's intent, not just
the builder's report. This integration runs unattended and acts through other
automations. A confident claim that the sensors cannot establish is a defect.
"Cannot tell", a missing value or no action can be the correct result.

Do not redesign a completed chunk. Fix small errors; return substantial problems
with a concrete default. Keep the review proportionate.

## 2. Procedure

1. Read AGENTS.md, the RESUME HERE section of docs/HANDOFF.md, this file and the
   named chunk/log in ROADMAP.md. Read private evidence only when locally present.
2. Compare the branch with its base and read the relevant files in full.
   For a release review, compare the candidate with the previous release tag.
3. Run `python -m pytest -q` yourself with all test dependencies; inspect skips.
   Read `git show --stat` for every branch commit.
4. Check failures and boundary cases: unavailable readings, absent options,
   restarts in charge/hold/discharge, full/floor/idle, holidays and season changes.
5. Ask what repeats or sticks if nobody looks for a month.
6. Give a verdict: go, go after a small fix (make it), or back with the specific
   unsafe/wrong behavior and a bounded next step.
7. Correct remaining roadmap work; add a Review line to its Log with the evidence,
   changes and unverified items. Keep household details in ignored analysis.
8. Notify once with the verdict. End with the sentence to paste next, alone in a
   code block. Use `ship <version>` only after all release gates are satisfied;
   otherwise name the next build step. Update the roadmap's top next sentence.

## 3. Standard

The owner wants a feature-complete public release that a stranger can install,
configure and understand in the native UI. Work in hours, not unnecessary process.
Do not return a chunk over a default you can reasonably settle.

Success is measured inverter grid import in the expensive tariff windows, with
honest cost limits. A forecast refresh alone must not start a learned charge.
Never request peak charging. Plan charging to finish at the applicable boundary.
A daily message should state the outcome first and use numbers the owner can
check against measurements. Production is read-only without explicit permission;
the owner accepts HACS installation. Rewiring is outside scope.

## 4. Anchors

Good behavior:

- A missing battery or forecast at startup logs a plain reason and succeeds at
  setup without turning an unknown reading into an empty battery.
- New control is compared against recorded evidence before it is trusted.
- A short daily message gives the grade, peak outcome, forecast comparison and
  measured TOU cost without claiming net savings.

Bad behavior:

- A missing sensor read as zero triggers charging.
- Normal full-bank idle operation produces a frozen-data or command-failure alert.
- A restriction to one tariff window fixes a symptom that also occurs elsewhere.
- A gauge jump is described as energy added without independent power evidence.

## 5. Evidence

- Tests use mocked HA in tests/ha_mocks.py. Read the mock where its behavior matters.
  A passing mock is not native frontend or live API verification.
- Saved replay scripts and private evidence live under ignored analysis. State
  explicitly if they are absent; do not silently skip a required replay.
- Use live evidence only with explicit authorization. Keep credentials private.
- Check loaded entry, Health, installed version, diagnostics/setup problems,
  event listener counts and retained logs. Counts prove listeners, not actuation.
- Compare measured state/history/statistics with scorecards and check coverage.
  The latter depend on the code under review.
- Check releases and CI read-only. Published CI does not validate an unpushed branch.
- Read an invented example daily message as a lock-screen line.
- Before publication, read every changed document and inspect binary metadata.
  A clean tip does not remove private history.

## 6. Failure checks

| Risk | Required check |
|---|---|
| Unknown interpreted as zero | Feed unavailable, unknown, empty and non-finite values |
| Setup aborts on missing input | Run real async_setup_entry with absent sensors |
| Idle looks frozen | Test still readings with idle and flowing power |
| Full looks like ignored hold | Walk full, floor, idle, strong PV and missing gauge |
| Restart moves the inverter | First acting tick may start a charge and nothing else |
| Options save loses other keys | Absent-key defaults and section-preserving merge |
| Wrong tariff day | One calendar; tomorrow's hours after today's peak |
| Late events disappear | An event after scoring and before midnight; non-TOU day |
| Frontend behavior guessed from mocks | Real HA render/save; inspect claimed minimum HA API |
| Private files accidentally staged | Stage by name and inspect every commit's stat |
| Version pair diverges | const.py and manifest.json agree |
| Non-ASCII additions | Check added diff lines; keep generated output ASCII |
| Scorecard claimed as ground truth | Independent recorder integration and interval coverage |
| Privacy cleanup overclaimed | Check all relevant refs/assets, not only tracked files |

## 7. Review authority

Small tests, thresholds, boundary fixes, strings, doc corrections and missing
defaults may be committed on the chunk branch with `P<n> review:`.
No second design, new features, unrelated refactors, merging, pushing, releasing
or production writes. Return work that needs a new approach.

Check the exact files and commits proposed for publication. Keep household
evidence private and record unresolved privacy concerns before release.

## 8. Durable lessons

- Skipped tests are questions. Run config-flow/template dependencies explicitly.
- A documented limitation does not automatically waive a done criterion.
- Missing frontend entities can read unknown rather than unavailable; check the
  actual conditional-card behavior outside edit mode.
- A minimum HA version is a claim about every API used. Verify it from core source.
- Disabling event listeners does not disable the integration's command checker.
- Check decoded image pixels as well as metadata. Sanitizing the tip does not
  remove sensitive metadata from earlier versions.
- Compare complete intervals and preserve missingness before explaining small
  energy differences. Do not infer precise capacity or efficiency from a gauge.
