"""Meter intervals belong to their elapsed tariff windows, not their end tick."""
from datetime import datetime, timedelta
from unittest.mock import Mock

import pytest

from tests.test_learned_runtime import make_runtime
from custom_components.solarseed_peak_shaver.const import CONF_HOLIDAY_PRESET
from custom_components.solarseed_peak_shaver.learning import Learner
from custom_components.solarseed_peak_shaver.health import grade_day


@pytest.mark.parametrize('hour,before,after', [(7, 'off-peak', 'mid-peak'),
                                              (17, 'mid-peak', 'peak'),
                                              (21, 'peak', 'off-peak')])
def test_boundary_minute_stays_in_preceding_period(hour, before, after):
    rt, _, world = make_runtime()
    world.frozen = True
    world.values['sensor.grid'] = (1200, 'W')
    boundary = datetime(2026, 12, 1, hour)
    rt.tick(boundary - timedelta(minutes=1))
    rt.tick(boundary)
    assert rt._grid_kwh == {before: pytest.approx(0.02)}
    assert rt._day_cover == {hour - 1: pytest.approx(1/60)}
    rt.tick(boundary + timedelta(minutes=1))
    assert rt._grid_kwh[after] == pytest.approx(0.02)


def test_delayed_tick_splits_energy_without_creating_or_losing_it():
    rt, _, world = make_runtime()
    world.frozen = True
    world.values['sensor.grid'] = (1200, 'W')
    rt.tick(datetime(2026, 12, 1, 6, 58, 30))
    rt.tick(datetime(2026, 12, 1, 7, 2, 30))
    assert rt._grid_kwh == {'off-peak': pytest.approx(0.03), 'mid-peak': pytest.approx(0.05)}
    assert sum(rt._day_kwh.values()) == pytest.approx(0.04)
    assert sum(rt._day_cover.values()) == pytest.approx(4/60)


def test_midnight_books_old_hour_before_profile_rollover():
    rt, _, world = make_runtime()
    rt.hass.async_create_task = lambda coro: coro.close()
    world.frozen = True
    world.values['sensor.grid'] = (1200, 'W')
    rt.tick(datetime(2026, 12, 4, 23, 59))
    rt._day_kwh = {h: 0.6 for h in range(23)} | {23: 0.59}
    rt._day_cover = {h: 1.0 for h in range(23)} | {23: 59/60}
    rt.profile.observe_day = Mock()
    rt.tick(datetime(2026, 12, 5))
    is_tou, by_hour = rt.profile.observe_day.call_args.args
    assert is_tou
    assert by_hour[23] == pytest.approx(0.6)
    assert rt._grid_kwh == {}
    assert rt._day_cover == {}
    rt.tick(datetime(2026, 12, 5, 0, 1))
    assert rt._grid_kwh == {'off-peak': pytest.approx(0.02)}


@pytest.mark.parametrize('bad', ['unavailable', 'unknown', '', 'nan', 'inf', '-inf'])
def test_missing_reading_does_not_book_boundary_energy(bad):
    rt, _, world = make_runtime()
    rt.tick(datetime(2026, 12, 1, 6, 59))
    world.values['sensor.grid'] = (bad, 'W')
    rt.tick(datetime(2026, 12, 1, 7))
    assert rt._grid_kwh == {}


def test_long_gap_is_not_filled():
    rt, _, _ = make_runtime()
    rt.tick(datetime(2026, 12, 1, 6, 40))
    rt.tick(datetime(2026, 12, 1, 7))
    assert rt._grid_kwh == {}


def test_cost_still_excludes_offpeak_and_does_not_mean_savings():
    record = grade_day({'grid_kwh': {'off-peak': 20, 'mid-peak': 1, 'peak': 2}},
                       '2026-12-01', {'off-peak': .09, 'mid-peak': .2, 'peak': .4})
    assert record['cost_usd'] == 1.0


def test_hold_to_discharge_gauge_reset_does_not_train_a_charge_curve():
    # Synthetic analogue of the saved hold jump: grid carries load before the
    # reset; after it grid and PV fall away while load continues. No private trace.
    learner = Learner()
    learner.sample(78, .6, .6, .15, 1/60)
    learner.sample(79, .6, .6, .15, 1/60)
    learner.sample(100, 0, .6, 0, 1/60)
    learner.sample(100, 0, .6, 0, 1/60)
    assert all(sum(c.p) == 0 for c in (learner.discharge, learner.grid_charge, learner.solar_charge))


def test_full_flag_is_a_gauge_claim_not_an_energy_measurement():
    rt, _, _ = make_runtime()
    rt._update_bank_full(79, .6, .6)
    assert not rt.bank_full
    rt._update_bank_full(100, 0, .6)
    assert rt.bank_full
    rt._update_bank_full(97, .6, .6)
    assert not rt.bank_full


@pytest.mark.parametrize('old_day,is_tou', [(25, True), (26, False), (27, True)])
def test_delayed_midnight_preserves_both_days_and_carries_late_events_once(old_day, is_tou):
    rt, _, world = make_runtime(**{CONF_HOLIDAY_PRESET: 'pge'})
    rt.hass.async_create_task = lambda coro: coro.close()
    world.frozen = True
    world.values['sensor.grid'] = (1200, 'W')
    before = datetime(2026, 11, old_day, 23, 58, 30)
    rt.tick(before)
    rt._day_kwh = {h: 0.6 for h in range(23)} | {23: 0.585}
    rt._day_cover = {h: 1.0 for h in range(23)} | {23: 58.5/60}
    rt.profile.observe_day = Mock()
    if is_tou:
        rt._scored = {'date': before.date().isoformat(), 'at': '21:10'}
        rt._shadow['command_retries'] = 1
    rt.tick(before + timedelta(minutes=4))
    rt.profile.observe_day.assert_called_once()
    day_type, by_hour = rt.profile.observe_day.call_args.args
    assert day_type == is_tou
    assert by_hour[23] == pytest.approx(0.6)
    assert rt._day_cover == {0: pytest.approx(2.5/60)}
    assert rt._day_kwh == {0: pytest.approx(0.025)}
    assert rt._grid_kwh == {'off-peak': pytest.approx(0.05)}
    assert len(rt._late) == int(is_tou)
    if is_tou:
        assert rt._late[0]['command_retries'] == 1
    rt.tick(before + timedelta(minutes=5))
    rt.profile.observe_day.assert_called_once()
    assert len(rt._late) == int(is_tou)


@pytest.mark.parametrize('day,is_holiday', [(25, False), (26, True), (27, False)])
def test_tariff_boundary_on_and_around_a_holiday(day, is_holiday):
    rt, _, world = make_runtime(**{CONF_HOLIDAY_PRESET: 'pge'})
    rt.hass.async_create_task = lambda coro: coro.close()
    world.frozen = True
    world.values['sensor.grid'] = (1200, 'W')
    rt.tick(datetime(2026, 11, day, 6, 59))
    rt.tick(datetime(2026, 11, day, 7, 1))
    expected = {'off-peak': pytest.approx(0.04)} if is_holiday else {
        'off-peak': pytest.approx(0.02), 'mid-peak': pytest.approx(0.02)}
    assert rt._grid_kwh == expected
