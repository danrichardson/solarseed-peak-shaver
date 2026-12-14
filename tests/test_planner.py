"""Tests for the tariff-window planner (pure logic, no HA)."""
from __future__ import annotations

from datetime import datetime

import pytest

from custom_components.solarseed_peak_shaver.learning import Learner, LoadProfile
from custom_components.solarseed_peak_shaver.planner import (
    MODE_CHARGE,
    MODE_DISCHARGE,
    MODE_HOLD,
    PlanInputs,
    decide,
    model_ready,
    predict_gauge,
    window_need,
)

# 2026-11-16 is a Monday, 2026-11-20 a Friday, 2026-11-21 a Saturday, 2026-11-22 a Sunday.
# 2026-03-16 is a Monday in a month that is not a full-charge month.


def trained(kwh_per_pt: float = 0.15, load_kw: float = 0.6, days: int = 8):
    """A learner and profile with enough data to be trusted."""
    ln = Learner(prior_per_pt=0.235)
    for _ in range(6):
        ln.discharge.observe(100, 0, kwh_per_pt * 100)
        ln.grid_charge.observe(0, 100, kwh_per_pt * 100, hours=10.0)     # 0.1 h per point
    lp = LoadProfile(default_kw=load_kw)
    for i in range(days):
        lp.observe_day(True, {h: load_kw + 0.02 * i for h in range(24)})
    assert model_ready(ln, lp)
    return ln, lp


def inputs(when: str, gauge, tou_today=True, tou_tomorrow=True, **kw) -> PlanInputs:
    return PlanInputs(now=datetime.fromisoformat(when), gauge=gauge, is_tou_today=tou_today,
                      is_tou_tomorrow=tou_tomorrow, **kw)


class TestWindowNeed:
    def test_flat_load_no_solar(self):
        lp = LoadProfile(default_kw=0.5)
        assert window_need(lp, {}, 7, 21, 0.8, 0.7, (7, 21)) == pytest.approx(7.0)

    def test_partial_first_hour(self):
        lp = LoadProfile(default_kw=1.0)
        assert window_need(lp, {}, 16.5, 21, 0.8, 0.7, (7, 21)) == pytest.approx(4.5)

    def test_solar_is_discounted_and_never_a_credit(self):
        lp = LoadProfile(default_kw=1.0)
        solar = {12: 1.0, 13: 5.0}
        # hour 12: 1.0 - 0.5 = 0.5; hour 13: surplus counts as zero
        assert window_need(lp, solar, 12, 14, 0.8, 0.5, (7, 21)) == pytest.approx(0.5)

    def test_quantile_scales_the_load_up(self):
        _, lp = trained()
        mean = window_need(lp, {}, 7, 21, 0.5, 0.7, (7, 21))
        high = window_need(lp, {}, 7, 21, 0.9, 0.7, (7, 21))
        assert high > mean


class TestPeakAndMidPeak:
    def test_never_charges_in_peak(self):
        ln, lp = trained()
        d = decide(inputs("2026-11-16T18:00", 3.0), ln, lp)
        assert d.mode == MODE_DISCHARGE and d.phase == "peak"

    def test_midpeak_with_plenty_stays_on_battery(self):
        ln, lp = trained()
        d = decide(inputs("2026-11-16T10:00", 95.0), ln, lp)
        assert d.mode == MODE_DISCHARGE and d.phase == "mid-peak"

    def test_midpeak_short_but_early_waits(self):
        ln, lp = trained()
        d = decide(inputs("2026-11-16T08:00", 30.0), ln, lp)
        assert d.mode == MODE_DISCHARGE
        assert "short" in d.reason

    def test_midpeak_short_and_late_charges_to_finish_by_peak(self):
        ln, lp = trained()
        d = decide(inputs("2026-11-16T16:00", 5.0), ln, lp)
        assert d.mode == MODE_CHARGE and d.phase == "mid-peak"
        assert d.target_gauge > 5.0

    def test_midpeak_charge_keeps_going_until_covered(self):
        ln, lp = trained()
        short_now = decide(inputs("2026-11-16T12:00", 20.0), ln, lp)
        assert short_now.mode == MODE_DISCHARGE          # too early to start
        going = decide(inputs("2026-11-16T12:00", 20.0, current_mode=MODE_CHARGE, current_phase="mid-peak"),
                       ln, lp)
        assert going.mode == MODE_CHARGE                 # but a mid-peak charge in progress continues

    def test_night_charge_stops_on_the_midpeak_edge(self):
        ln, lp = trained()
        # 07:00 with a night charge still running and plenty on board for peak: stop, do not carry on
        d = decide(inputs("2026-03-17T07:00", 70.0, current_mode=MODE_CHARGE, current_phase="night"), ln, lp)
        assert d.mode == MODE_DISCHARGE

    def test_below_the_floor_there_is_no_energy(self):
        ln, lp = trained()
        d = decide(inputs("2026-11-16T10:00", 0.0, floor=3.0), ln, lp)
        assert d.energy_remaining_kwh == 0.0

    def test_a_forecast_alone_never_starts_a_charge(self):
        ln, lp = trained()
        sunny = {h: 3.0 for h in range(8, 17)}
        cloudy = {h: 0.0 for h in range(24)}
        for solar in (sunny, cloudy):
            d = decide(inputs("2026-11-16T09:36", 90.0, solar_today=solar), ln, lp)
            assert d.mode == MODE_DISCHARGE

    def test_missing_gauge_in_midpeak_does_not_charge(self):
        ln, lp = trained()
        assert decide(inputs("2026-11-16T10:00", None), ln, lp).mode == MODE_DISCHARGE

    def test_weekend_daytime_stays_on_grid_with_a_full_battery_in_full_months(self):
        # Winter weekend: little solar, and the battery spent at the off-peak rate is bought
        # back at the same rate that night, plus the round-trip loss and any recovery charge.
        # Charge mode (UPS pass-through) keeps it full; a hold runs the house from a full
        # battery on the tested inverter.
        ln, lp = trained()
        for gauge, full in ((20.0, False), (85.0, False), (100.0, True)):
            d = decide(inputs("2026-11-21T12:00", gauge, tou_today=False, tou_tomorrow=False,
                              bank_full=full), ln, lp)
            assert d.mode == MODE_CHARGE and d.phase == "off-peak" and d.target_gauge == 100.0
        d = decide(inputs("2026-11-22T15:00", 60.0, tou_today=False, tou_tomorrow=True), ln, lp)
        assert d.mode == MODE_CHARGE                    # Sunday afternoon, before the night

    def test_weekend_daytime_is_plain_discharge_outside_full_months(self):
        ln, lp = trained()
        d = decide(inputs("2026-03-21T12:00", 20.0, tou_today=False, tou_tomorrow=False), ln, lp)
        assert d.mode == MODE_DISCHARGE and d.phase == "off-peak"


class TestNightFullMonths:
    def test_charges_from_peak_end(self):
        ln, lp = trained()
        d = decide(inputs("2026-11-16T21:00", 20.0), ln, lp)
        assert d.mode == MODE_CHARGE and d.target_gauge == 100.0

    def test_stays_in_charge_mode_once_full(self):
        # A hold at full runs the house from the battery until the gauge falls off full,
        # and the night charge then re-arms: charge mode keeps it full on grid instead.
        ln, lp = trained()
        d = decide(inputs("2026-11-17T04:00", 100.0, bank_full=True), ln, lp)
        assert d.mode == MODE_CHARGE and d.target_gauge == 100.0
        assert "keeps it full" in d.reason

    def test_never_holds_in_a_full_charge_month(self):
        ln, lp = trained()
        for day, tou_today, tou_tomorrow in ((16, True, True), (20, True, False),
                                             (21, False, False), (22, False, True)):
            for hour in (0, 3, 6, 12, 18, 21, 23):
                for gauge, full in ((40.0, False), (97.0, False), (100.0, True)):
                    for pending in (False, True):
                        d = decide(inputs("2026-11-%02dT%02d:00" % (day, hour), gauge,
                                          tou_today=tou_today, tou_tomorrow=tou_tomorrow,
                                          bank_full=full, topup_pending=pending), ln, lp)
                        assert d.mode != MODE_HOLD, (day, hour, gauge, pending, d.reason)

    def test_at_99_it_keeps_charging(self):
        ln, lp = trained()
        d = decide(inputs("2026-11-17T04:00", 99.0, bank_full=False), ln, lp)
        assert d.mode == MODE_CHARGE

    def test_sunday_night_counts_as_the_night_before_a_tou_day(self):
        ln, lp = trained()
        d = decide(inputs("2026-11-22T21:30", 40.0, tou_today=False, tou_tomorrow=True), ln, lp)
        assert d.mode == MODE_CHARGE and d.phase == "night"

    def test_december_night_before_january_uses_january(self):
        ln, lp = trained()
        d = decide(inputs("2026-12-31T22:00", 50.0, full_months=(1,)), ln, lp)
        assert d.mode == MODE_CHARGE and d.target_gauge == 100.0


class TestNightSizedMonths:
    def test_holds_then_charges_to_end_at_midpeak_start(self):
        ln, lp = trained(kwh_per_pt=0.15, load_kw=0.6)
        early = decide(inputs("2026-03-16T21:30", 10.0), ln, lp)
        assert early.mode == MODE_HOLD and early.target_gauge < 100
        late = decide(inputs("2026-03-17T06:30", 10.0), ln, lp)
        assert late.mode == MODE_CHARGE
        assert late.target_gauge == pytest.approx(early.target_gauge, abs=0.01)

    def test_target_covers_the_need(self):
        ln, lp = trained(kwh_per_pt=0.15, load_kw=0.6)
        d = decide(inputs("2026-03-16T22:00", 10.0), ln, lp)
        assert ln.discharge.energy_between(3.0, d.target_gauge) >= d.need_kwh - 0.2

    def test_more_than_enough_keeps_discharging(self):
        ln, lp = trained()
        d = decide(inputs("2026-03-16T22:00", 99.0), ln, lp)
        assert d.mode == MODE_DISCHARGE and d.phase == "night"

    def test_holding_does_not_flip_back_to_discharge(self):
        ln, lp = trained()
        d = decide(inputs("2026-03-16T22:00", 99.0, current_mode=MODE_HOLD), ln, lp)
        assert d.mode == MODE_HOLD

    def test_holds_at_target(self):
        ln, lp = trained()
        t = decide(inputs("2026-03-16T22:00", 10.0), ln, lp).target_gauge
        d = decide(inputs("2026-03-17T05:00", round(t), current_mode=MODE_CHARGE), ln, lp)
        assert d.mode == MODE_HOLD

    def test_sunny_forecast_lowers_the_target(self):
        ln, lp = trained()
        cloudy = decide(inputs("2026-03-16T22:00", 10.0), ln, lp).target_gauge
        sunny = decide(inputs("2026-03-16T22:00", 10.0, solar_tomorrow={h: 2.0 for h in range(9, 16)}),
                       ln, lp).target_gauge
        assert sunny < cloudy

    def test_untrained_model_falls_back_to_full(self):
        d = decide(inputs("2026-03-16T22:00", 10.0), Learner(), LoadProfile())
        assert d.mode == MODE_CHARGE and d.target_gauge == 100.0 and not d.model_ready

    def test_missing_gauge_at_night_falls_back_to_full(self):
        ln, lp = trained()
        d = decide(inputs("2026-03-16T22:00", None), ln, lp)
        assert d.mode == MODE_CHARGE and d.target_gauge == 100.0


class TestWeeklyTopUp:
    def test_friday_night_tops_up_in_full_months(self):
        ln, lp = trained()
        d = decide(inputs("2026-11-20T21:30", 30.0, tou_tomorrow=False, topup_pending=True), ln, lp)
        assert d.mode == MODE_CHARGE and d.phase == "top-up"

    def test_top_up_continues_on_saturday_until_full(self):
        ln, lp = trained()
        going = decide(inputs("2026-11-21T10:00", 99.0, tou_today=False, tou_tomorrow=False,
                              topup_pending=True), ln, lp)
        assert going.mode == MODE_CHARGE
        done = decide(inputs("2026-11-21T10:00", 100.0, tou_today=False, tou_tomorrow=False,
                             topup_pending=True, bank_full=True), ln, lp)
        assert done.mode == MODE_CHARGE                 # full stays full for the weekend

    def test_no_top_up_outside_full_months(self):
        ln, lp = trained()
        d = decide(inputs("2026-03-20T21:30", 30.0, tou_tomorrow=False, topup_pending=True), ln, lp)
        assert d.mode == MODE_DISCHARGE

    def test_no_top_up_unless_pending(self):
        ln, lp = trained()
        d = decide(inputs("2026-11-20T21:30", 30.0, tou_tomorrow=False), ln, lp)
        assert d.mode == MODE_CHARGE and d.phase == "off-peak"  # grid carries it, no drain


class TestPredictGauge:
    def test_falls_with_load_and_stops_at_floor(self):
        ln, lp = trained(kwh_per_pt=0.15, load_kw=0.6)
        g = predict_gauge(ln, lp, {}, 99.0, 7, 17, 3.0)
        used = sum(lp.mean(True, h) for h in range(7, 17))
        assert g == pytest.approx(ln.discharge.move(99.0, used, -1), abs=0.01)
        assert 50 < g < 60
        assert predict_gauge(ln, lp, {}, 10.0, 7, 21, 3.0) == 3.0

    def test_decision_serialises(self):
        ln, lp = trained()
        d = decide(inputs("2026-11-16T21:00", 20.0), ln, lp).as_dict()
        assert d["mode"] == MODE_CHARGE and isinstance(d["reason"], str)


def gauge_with_short(ln, lp, when: str, short: float, floor: float = 3.0, margin: float = 0.5):
    """The gauge at which the mid-peak rule sees exactly `short` kWh of shortfall."""
    from custom_components.solarseed_peak_shaver.planner import window_need as wn

    t = datetime.fromisoformat(when)
    h = t.hour + t.minute / 60.0
    to_peak = wn(lp, {}, h, 17, 0.8, 0.7, (7, 21))
    peak = wn(lp, {}, 17, 21, 0.8, 0.7, (7, 21))
    return ln.discharge.move(floor, peak + margin + to_peak - short, +1)


class TestHandoverCost:
    """ROADMAP item 3: running out in peak costs the shortfall plus the recovery charge."""

    def test_handover_kwh_is_the_grid_charge_from_floor_to_recovery(self):
        from custom_components.solarseed_peak_shaver.planner import handover_kwh

        ln, _ = trained(kwh_per_pt=0.15)
        assert handover_kwh(ln, 3.0, 10.0) == pytest.approx(ln.grid_charge.energy_between(3.0, 10.0))
        assert 0.9 < handover_kwh(ln, 3.0, 10.0) < 1.3        # about 7 points at 0.15 kWh
        assert handover_kwh(ln, 3.0, 3.0) == 0.0
        assert handover_kwh(ln, 5.0, 2.0) == 0.0

    def test_a_small_shortfall_late_in_midpeak_now_starts_a_topup(self):
        ln, lp = trained()
        g = gauge_with_short(ln, lp, "2026-11-16T16:50", 0.15)
        d = decide(inputs("2026-11-16T16:50", g), ln, lp)
        assert d.mode == MODE_CHARGE                    # 0.7.x tolerated up to 0.3 kWh here
        assert d.shortfall_kwh == pytest.approx(0.15, abs=0.02)

    def test_no_shortfall_no_topup(self):
        ln, lp = trained()
        g = gauge_with_short(ln, lp, "2026-11-16T16:50", -0.1)
        assert decide(inputs("2026-11-16T16:50", g), ln, lp).mode == MODE_DISCHARGE

    def test_running_topup_goes_a_little_past_the_need(self):
        from custom_components.solarseed_peak_shaver.planner import TOPUP_OVERSHOOT_KWH

        ln, lp = trained()
        running = dict(current_mode=MODE_CHARGE, current_phase="mid-peak")
        g = gauge_with_short(ln, lp, "2026-11-16T16:40", -TOPUP_OVERSHOOT_KWH / 2)
        assert decide(inputs("2026-11-16T16:40", g, **running), ln, lp).mode == MODE_CHARGE
        g = gauge_with_short(ln, lp, "2026-11-16T16:40", -TOPUP_OVERSHOOT_KWH - 0.05)
        assert decide(inputs("2026-11-16T16:40", g, **running), ln, lp).mode == MODE_DISCHARGE

    def test_topup_target_includes_the_overshoot(self):
        from custom_components.solarseed_peak_shaver.planner import TOPUP_OVERSHOOT_KWH

        ln, lp = trained()
        g = gauge_with_short(ln, lp, "2026-11-16T16:30", 1.0)
        d = decide(inputs("2026-11-16T16:30", g), ln, lp)
        assert d.mode == MODE_CHARGE
        assert d.target_gauge == pytest.approx(ln.discharge.move(g, 1.0 + TOPUP_OVERSHOOT_KWH, +1), abs=0.1)

    def test_reason_and_fields_carry_the_cost(self):
        ln, lp = trained(kwh_per_pt=0.15)
        g = gauge_with_short(ln, lp, "2026-11-16T16:30", 1.0)
        d = decide(inputs("2026-11-16T16:30", g), ln, lp)
        assert "peak price" in d.reason and "10%" in d.reason
        assert d.handover_kwh == pytest.approx(ln.grid_charge.energy_between(3.0, 10.0))
        out = d.as_dict()
        assert out["handover_kwh"] is not None and out["shortfall_kwh"] is not None

    def test_recovery_level_is_an_input(self):
        ln, lp = trained(kwh_per_pt=0.15)
        d = decide(inputs("2026-11-16T10:00", 90.0, recovery_pct=20.0), ln, lp)
        assert d.handover_kwh == pytest.approx(ln.grid_charge.energy_between(3.0, 20.0))

    def test_a_bigger_peak_margin_starts_a_topup_sooner(self):
        ln, lp = trained()
        g = gauge_with_short(ln, lp, "2026-11-16T16:50", -0.3)          # covered with 0.5 kWh margin
        assert decide(inputs("2026-11-16T16:50", g), ln, lp).mode == MODE_DISCHARGE
        assert decide(inputs("2026-11-16T16:50", g, margin_kwh=1.0), ln, lp).mode == MODE_CHARGE

    def test_peak_still_never_charges(self):
        ln, lp = trained()
        d = decide(inputs("2026-11-16T17:05", 4.0, current_mode=MODE_CHARGE, current_phase="mid-peak"), ln, lp)
        assert d.mode == MODE_DISCHARGE and d.phase == "peak"


class TestMissingGauge:
    def test_a_running_topup_is_finished_without_a_gauge(self):
        ln, lp = trained()
        running = dict(current_mode=MODE_CHARGE, current_phase="mid-peak")
        d = decide(inputs("2026-11-16T16:20", None, **running), ln, lp)
        assert d.mode == MODE_CHARGE and "unavailable" in d.reason

    def test_but_never_into_peak(self):
        ln, lp = trained()
        running = dict(current_mode=MODE_CHARGE, current_phase="mid-peak")
        assert decide(inputs("2026-11-16T17:00", None, **running), ln, lp).mode == MODE_DISCHARGE

    def test_a_night_charge_is_not_carried_into_midpeak(self):
        ln, lp = trained()
        d = decide(inputs("2026-11-17T07:00", None, current_mode=MODE_CHARGE, current_phase="night"), ln, lp)
        assert d.mode == MODE_DISCHARGE

    def test_frozen_data_is_named_in_the_reason(self):
        ln, lp = trained()
        d = decide(inputs("2026-03-16T23:00", None, data_stale=True), ln, lp)
        assert d.mode == MODE_CHARGE and "frozen" in d.reason
