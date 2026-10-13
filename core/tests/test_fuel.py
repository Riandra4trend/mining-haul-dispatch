from __future__ import annotations

import pytest
from haul_core.fuel.policy import (
    FuelMode,
    FuelPolicy,
    burn_litres,
    decide_refuel,
    idle_litres,
    predict_bay_wait,
)

SCHEDULED = FuelPolicy(FuelMode.SCHEDULED)
SHIFT_CHANGE = FuelPolicy(FuelMode.SHIFT_CHANGE)


def test_an_empty_bay_has_no_wait():
    assert predict_bay_wait(10.0, [], [], nozzles=2) == 0.0


def test_one_free_nozzle_means_no_wait():
    assert predict_bay_wait(10.0, [15.0], [], nozzles=2) == 0.0


def test_both_nozzles_busy_waits_for_the_first_to_free():
    assert predict_bay_wait(10.0, [15.0, 18.0], [], nozzles=2) == pytest.approx(5.0)


def test_trucks_already_heading_to_the_bay_are_served_first():
    wait = predict_bay_wait(10.0, [12.0, 12.0], [(9.0, 5.0), (9.5, 5.0)], nozzles=2)
    assert wait == pytest.approx(7.0)


def test_a_late_arrival_ahead_does_not_block_an_earlier_one():
    assert predict_bay_wait(10.0, [], [(30.0, 5.0)], nozzles=1) == 0.0
    assert predict_bay_wait(10.0, [], [(8.0, 5.0)], nozzles=1) == pytest.approx(3.0)


def test_floor_forces_a_refuel_even_with_a_long_queue():
    decision = decide_refuel(SCHEDULED, fuel_pct=12, predicted_wait_min=30, at_shift_start=False)
    assert decision.refuel
    assert "floor" in decision.reason


def test_window_refuels_only_when_the_bay_is_quiet():
    assert decide_refuel(SCHEDULED, 35, predicted_wait_min=2, at_shift_start=False).refuel
    deferred = decide_refuel(SCHEDULED, 35, predicted_wait_min=9, at_shift_start=False)
    assert not deferred.refuel
    assert "9.0 min" in deferred.reason


def test_above_the_window_never_refuels():
    assert not decide_refuel(SCHEDULED, 60, predicted_wait_min=0, at_shift_start=True).refuel


def test_shift_change_practice_rushes_at_start_only():
    assert decide_refuel(SHIFT_CHANGE, 50, predicted_wait_min=40, at_shift_start=True).refuel
    assert not decide_refuel(SHIFT_CHANGE, 50, predicted_wait_min=0, at_shift_start=False).refuel
    assert decide_refuel(SHIFT_CHANGE, 10, predicted_wait_min=0, at_shift_start=False).refuel


def test_loaded_uphill_burns_more_than_empty_on_the_flat():
    assert burn_litres(60, 8.0, loaded=True) > burn_litres(60, 0.0, loaded=True) > burn_litres(60, 0.0, loaded=False)
    assert burn_litres(60, -8.0, loaded=True) == burn_litres(60, 0.0, loaded=True)
    assert idle_litres(60) < burn_litres(60, 0.0, loaded=False)
