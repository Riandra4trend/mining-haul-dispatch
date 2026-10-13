from __future__ import annotations

from dataclasses import replace

import pytest
from haul_core.network.graph import RoadNetwork
from haul_core.plan.inputs import plan_input
from haul_core.plan.lp import solve_plan
from haul_core.plan.model import ConstraintKind, PlanExcavator
from haul_core.scenario.demo_pit import demo_scenario
from plan_cases import blend_case, crossing_case, single_route, two_faces_one_dump


def kinds(plan) -> set[tuple[ConstraintKind, str]]:
    return {(item.kind, item.subject) for item in plan.binding}


def test_dig_rate_binds_when_trucks_and_dump_are_plentiful():
    plan = solve_plan(single_route(dig=1000, capacity=5000, trucks=100))
    assert plan.total_tph == pytest.approx(1000)
    assert (ConstraintKind.DIG, "E1") in kinds(plan)


def test_dump_capacity_binds():
    plan = solve_plan(single_route(dig=1000, capacity=600, trucks=100))
    assert plan.total_tph == pytest.approx(600)
    assert (ConstraintKind.DUMP, "D1") in kinds(plan)


def test_truck_hours_bind_with_hand_computed_optimum():
    plan = solve_plan(single_route(dig=1000, capacity=5000, trucks=3))
    assert plan.total_tph == pytest.approx(720)
    assert plan.truck_bound()
    assert plan.marginal_truck_tph == pytest.approx(240)


def test_efficiency_scales_the_fleet():
    plan = solve_plan(single_route(dig=1000, capacity=5000, trucks=6, efficiency=0.5))
    assert plan.total_tph == pytest.approx(720)
    assert plan.trucks_effective == pytest.approx(3)


def test_shared_dump_capacity_caps_two_faces():
    plan = solve_plan(two_faces_one_dump(capacity=1500))
    assert plan.total_tph == pytest.approx(1500)


def test_calorific_value_floor_limits_the_low_quality_face():
    plan = solve_plan(blend_case(cv_min=5600, cv_max=5800))
    assert plan.total_tph == pytest.approx(1000 + 2000 / 3, rel=1e-6)
    assert plan.blend is not None
    assert plan.blend.cv_kcal_kg == pytest.approx(5600, abs=0.5)
    assert (ConstraintKind.CV_MIN, "ROM") in kinds(plan)


def test_wide_band_lets_both_faces_dig_fully():
    plan = solve_plan(blend_case(cv_min=5400, cv_max=5800))
    assert plan.total_tph == pytest.approx(2000)
    assert plan.blend is not None
    assert plan.blend.within_band


def test_ash_ceiling_limits_the_high_ash_face():
    plan = solve_plan(blend_case(cv_min=5000, cv_max=6000, ash_max=7.0))
    assert plan.total_tph == pytest.approx(1400)
    assert plan.route_rate("LO", "ROM") == pytest.approx(400)
    assert plan.blend is not None
    assert plan.blend.ash_pct == pytest.approx(7.0, abs=0.01)


def test_impossible_band_sends_no_coal_and_reports_the_shortfall():
    plan = solve_plan(blend_case(cv_min=6500, cv_max=7000, min_feed=500))
    assert plan.total_tph == pytest.approx(0)
    assert plan.shortfalls == {"ROM": pytest.approx(500)}
    assert any("below its minimum feed" in note for note in plan.notes)
    assert not any("fed exactly its minimum" in note for note in plan.notes)


def test_empty_trucks_cross_to_the_nearer_face():
    plan = solve_plan(crossing_case(trucks=3.0))
    assert plan.total_tph == pytest.approx(1200)
    empties = {(e.destination_id, e.excavator_id): e.tph for e in plan.empty_routes}
    assert empties == {("S", "O"): pytest.approx(600), ("W", "C"): pytest.approx(600)}
    assert plan.trucks_required == pytest.approx(3.0)


def test_stage_two_reports_the_trucks_actually_needed():
    plan = solve_plan(single_route(dig=1000, capacity=5000, trucks=100))
    assert plan.trucks_required == pytest.approx(1000 * 25 / 6000, rel=1e-4)
    assert not plan.truck_bound()
    assert any("spare" in note for note in plan.notes)


def test_all_excavators_down_gives_an_empty_plan():
    data = single_route(dig=1000, capacity=5000, trucks=10)
    down = replace(data, excavators=(PlanExcavator("E1", data.excavators[0].material, 0.0, 6.0),))
    plan = solve_plan(down)
    assert plan.total_tph == 0
    assert plan.routes == ()


def test_demo_pit_has_a_match_point_near_its_fleet():
    scenario = demo_scenario()
    network = RoadNetwork(scenario.nodes, scenario.roads)
    short = solve_plan(plan_input(scenario, network, trucks_available=22))
    full = solve_plan(plan_input(scenario, network, trucks_available=24))
    assert short.truck_bound()
    assert short.marginal_truck_tph is not None
    assert short.marginal_truck_tph > 0
    assert not full.truck_bound()
    assert 0 < full.trucks_effective - full.trucks_required < 2
    assert full.total_tph > short.total_tph
    for plan in (short, full):
        assert plan.blend is not None
        assert plan.blend.within_band
        assert plan.destination_tph["ROM"] >= 1500 - 1e-6


def test_demo_pit_without_seam_a_cannot_blend_coal():
    scenario = demo_scenario()
    network = RoadNetwork(scenario.nodes, scenario.roads)
    plan = solve_plan(plan_input(scenario, network, trucks_available=24, excavators_down={"EX-01"}))
    assert plan.rate("EX-02") == pytest.approx(0)
    assert plan.shortfalls["ROM"] == pytest.approx(1500)
