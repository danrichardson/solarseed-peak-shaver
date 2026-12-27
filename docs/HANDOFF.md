# Solarseed Peak Shaver handoff

## RESUME HERE

The latest release is [0.9.5](https://github.com/danrichardson/solarseed-peak-shaver/releases/tag/v0.9.5).
The `main` branch contains the **unreleased 1.0.0 candidate**. Use the release
for normal installations. A version in `manifest.json` identifies the source
tree and does not establish what is installed on a particular system.

Next, follow [P6 in the roadmap](../ROADMAP.md) and the
[independent review procedure](../REVIEW.md). Keep deployment records and
household observations private.

## Changes since 0.9.5

The learned runtime now divides each valid sampling interval at clock hours
before assigning energy to a tariff period or day. For example, if a reading
covers 06:59 to 07:01 and mid-peak starts at 07:00, the first minute counts
toward off-peak and the second toward mid-peak. At midnight the previous day
receives its final portion before the load profile rolls over.

Historical scorecards are unchanged. The current power reading still estimates
the preceding interval. Gaps and fast power changes limit precision. See the
[runtime reference](how-it-works.md) for the accounting rules.

There are no changes to charging policy, config keys, event names, blueprints,
entity identifiers or storage schema relative to 0.9.5.

## Release decision

The accounting change passed independent review. The release still needs
privacy sign-off, native Home Assistant checks, a complete operating cycle,
passing CI on the release commit and final independent review. Publishing
source on main does not authorize a release or production change.
