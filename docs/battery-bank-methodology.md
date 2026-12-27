# Learning from battery measurements

The inverter's reported percent is a gauge, not an independent measurement of
usable energy. In a mixed battery bank it may describe only part of the bank.
Solarseed learns delivered energy and charging time by gauge band instead of
assuming every percentage point has the same value.

## What to measure

Compare inverter AC input, AC output and solar input over the same intervals.
Check units, sampling gaps and meter boundaries before interpreting differences.
Independent metering is needed to establish absolute efficiency when device
sensors do not close an energy balance. Keep raw household traces private.

Separate clean charge, discharge and idle intervals. A gauge jump alone does not
establish energy transfer. Missing readings must remain missing. Compare periods
with similar operating conditions and record changes to firmware, hardware or
inverter settings before treating an apparent change as battery degradation.

## What the model cannot establish

The learned curves estimate behavior under observed conditions. They do not
measure absolute capacity, guarantee that every pack is full, or establish net
financial savings. The reported gauge also participates in full-bank detection
and optional pack anchors, so those outputs are not independent corroboration.

Pack current integration can show trends between repeatable anchors. Voltage and
counter readings need operating context; a shared voltage does not make every
pack's percent equal. A hold command likewise does not prove zero battery draw
or useful solar routing. These limitations are reasons to measure, not reasons
to change inverter protection settings.

## Evaluating a change

Use recorder measurements to check the integration's scorecards. Compare complete
tariff windows with explicit data coverage. Whole-cycle comparisons also need
charging energy, applicable prices and comparable ending usable energy; equal
gauge readings alone are insufficient. Health reports TOU import cost, not net
savings.

See [How it works](how-it-works.md) for the shipped algorithm, configuration and
accounting limitations. This summary contains no household measurements or test
timeline. Detailed source evidence is retained privately by the maintainer.
