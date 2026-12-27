# HACS readiness

Install [0.9.5](https://github.com/danrichardson/solarseed-peak-shaver/releases/tag/v0.9.5)
using the [custom repository instructions](README.md#hacs-recommended).
The 1.0.0 version on main is an unreleased candidate. Default-list inclusion
requires a separate submission.

## Candidate description

Solarseed Peak Shaver uses learned battery curves, inverter load and a Solcast
forecast to plan charging around time-of-use windows. Three automation blueprints
translate charge, hold and discharge requests into inverter modes. It includes a
stock-card dashboard, Health reports, configurable tariffs and setup repairs.
Only the Bluetti AC500 family is tested. Forecast.Solar is not a supported adapter.

## Before submission

1. Complete the [P6 release checks](ROADMAP.md). Verify the manifest, matching
   version constants, minimum Home Assistant version, icons and installation
   steps against the release commit.
2. Confirm the [general](https://www.hacs.xyz/docs/publish/start/) and
   [integration](https://www.hacs.xyz/docs/publish/integration/) requirements.
   Require green CI, HACS Action and hassfest results for the same commit.
3. Obtain owner approval for a tag and full GitHub release. Verify that HACS
   offers the intended release and the installation works.
4. With separate approval, follow the
   [default-list procedure](https://www.hacs.xyz/docs/publish/include/).

## Privacy

Diagnostics and exports can include entity IDs, settings, timestamps, energy
records and pack details. Review and redact them before posting an issue.
Keep household records out of the repository. The release review must also
account for historical material that may still be available on hosting services.
