# Solarseed Peak Shaver - Agent Instructions

Read the [roadmap](ROADMAP.md) for the next chunk, the
[handoff](docs/HANDOFF.md) for release status and [REVIEW.md](REVIEW.md)
for independent review. Keep generated files ASCII and commits free of agent
branding. Follow any applicable local workspace instructions.

## What this is

A Home Assistant custom integration (HACS, domain `solarseed_peak_shaver`) that decides
how much to grid-charge a home battery overnight so the house rides through the
weekday TOU mid-peak/peak window on solar + battery. It does NOT talk to the inverter
directly - it fires HA events, and three automation blueprints translate those events
into inverter mode changes.

The tested inverter family is Bluetti AC500; forecast input is Solcast-shaped.
See `docs/how-it-works.md` for runtime behavior and `docs/README.md` for the
documentation index. Household configuration and measurement records stay private.

## Repo layout

| Path | What |
|---|---|
| `custom_components/solarseed_peak_shaver/coordinator.py` | Classic scheduling, simulation, events, scoring and feedback |
| `.../learned_runtime.py`, `planner.py`, `learning.py` | Learned control, interval accounting, planning and load profiles |
| `.../store.py` | Persistent scorecard history (`.storage/solarseed_peak_shaver_history` on HA, 90 days max) + rolling averages + CSV export |
| `.../__init__.py` | Setup + services `recalculate`, `performance_report`, `export_history` |
| `.../sensor.py`, `button.py`, `select.py`, `number.py`, `diagnostics.py` | Entities (select and number are settings that write one option) and HA diagnostics download |
| `.../config_flow.py`, `options.py`, `strings.json`, `translations/en.json` | 4-screen first-time flow + options menu; `options.py` says which key is in which section and when a save reloads |
| `.../setup_check.py` | Missing sensors, a forecast without hourly detail, events no automation hears: repair issues, checked every 10 min |
| `blueprints/automation/solarseed_peak_shaver/` | charge_start / charge_stop / preserve_start blueprints |
| `tools/analyze_performance.py` | Stdlib-only SPC analysis of `export_history` CSVs |
| `tools/claude_analysis_prompt.md` | Prompt templates for LLM analysis of exports |
| `docs/` | Release handoff, runtime reference, decision log, export guide, measurement method |
| `tests/` | pytest suite with HA mocked (`tests/ha_mocks.py`) - no HA install needed |

## Working rules

- **Tests:** `python -m pytest -q` from repo root (install `pytest pytest-asyncio pyyaml voluptuous jinja2`). Run before every commit. CI (`.github/workflows/ci.yml`) also validates JSON files and runs on py3.12/3.13.
- **Version bumps** must touch both `const.py` `VERSION` and `manifest.json` `version`.
- **Config keys are persisted** in users' config entries. Renaming/removing a `CONF_*` key or changing an event name is a breaking change - add migration or keep the old key.
- **Store schema:** `store.py` `STORAGE_VERSION = 1`. Adding fields to scorecards is fine (readers use `.get`). Changing meaning of an existing field needs a version bump and a migration, or historical analysis silently mixes semantics.
- **Strings:** any new config field needs a label and a description (what to pick; for an optional field, what empty does) in both `strings.json` and `translations/en.json`; `tests/test_first_install.py` checks every form.
- **Publishing:** Inspect `git log origin/main..main` before pushing. Obtain explicit owner approval for each merge, push, tag and release. HACS uses GitHub releases. The owner accepts installs and updates in Home Assistant and restarts it before verification.
- **Production:** Read-only by default. Access requires explicit permission and the private local access instructions. Obtain separate approval for each change to settings, automations or inverter modes. Never store credentials in the repository.

## Analysis workflow

1. Keep household evidence and deployment details in ignored local storage.
2. Compare scorecards with independent recorder history and check coverage.
   See the [measurement method](docs/battery-bank-methodology.md).
3. Record general decisions in [the tuning log](docs/tuning-log.md). Keep
   private observations separate from the public release handoff.
