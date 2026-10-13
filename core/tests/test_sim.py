from __future__ import annotations

import pytest
import simpy
from haul_core.dispatch.model import DecisionKind, DecisionMethod
from haul_core.network.graph import RoadNetwork
from haul_core.network.model import Direction
from haul_core.scenario.demo_pit import demo_scenario
from haul_core.scenario.model import Material
from haul_core.sim.config import Policy, SimConfig
from haul_core.sim.engine import run_shift
from haul_core.sim.world import World
from haul_core.traffic.reservations import opposing_overlaps

SCENARIO = demo_scenario()
NETWORK = RoadNetwork(SCENARIO.nodes, SCENARIO.roads)


def shift(policy: Policy, hours: float = 6.0, seed: int = 7, replication: int = 0):
    config = SimConfig(policy=policy, seed=seed, replication=replication, shift_hours=hours)
    return run_shift(SCENARIO, config, NETWORK)


@pytest.fixture(scope="module")
def runs():
    return {policy: shift(policy) for policy in Policy}


def test_the_same_seed_gives_the_same_shift():
    first, second = shift(Policy.DYNAMIC_FUEL_RAMP, hours=3), shift(Policy.DYNAMIC_FUEL_RAMP, hours=3)
    assert first.kpis == second.kpis
    assert [(d.time_min, d.decision.target) for d in first.trace.decisions] == [
        (d.time_min, d.decision.target) for d in second.trace.decisions
    ]


def test_a_different_seed_gives_a_different_shift():
    assert shift(Policy.DYNAMIC, hours=3, seed=7).kpis != shift(Policy.DYNAMIC, hours=3, seed=8).kpis


def test_random_streams_are_common_across_policies():
    worlds = [World(simpy.Environment(), SCENARIO, SimConfig(policy=p, seed=11), NETWORK) for p in Policy]
    failures = [{t.id: t.failures for t in w.trucks.values()} for w in worlds]
    fuel = [{t.id: t.fuel_l for t in w.trucks.values()} for w in worlds]
    assert all(other == failures[0] for other in failures)
    assert all(other == fuel[0] for other in fuel)
    assert all(w.excavator_failures("EX-03") == worlds[0].excavator_failures("EX-03") for w in worlds)


@pytest.mark.parametrize("policy", list(Policy))
def test_opposing_trucks_never_share_a_single_lane_segment(runs, policy):
    occupancy = runs[policy].trace.occupancy
    assert len(occupancy) > 50
    assert {o.segment_id for o in occupancy} == {"CU-1", "CU-2", "CS-1", "CS-2"}
    assert opposing_overlaps(occupancy) == []


def test_safety_holds_across_many_seeds():
    for seed in range(5):
        result = shift(Policy.DYNAMIC_FUEL_RAMP, hours=4, seed=100 + seed)
        assert opposing_overlaps(result.trace.occupancy) == []


def test_ramp_control_spares_loaded_trucks_from_stopping_on_a_climb(runs):
    assert runs[Policy.DYNAMIC].kpis.loaded_ramp_stops >= 5
    assert runs[Policy.DYNAMIC_FUEL_RAMP].kpis.loaded_ramp_stops <= 2


def test_loaded_trucks_hold_at_the_face_not_part_way_up_the_grade(runs):
    faces = {spec.node for spec in SCENARIO.excavators}
    bays = {"PB-U", "PB-S"}
    for policy in (Policy.DYNAMIC, Policy.DYNAMIC_FUEL_RAMP):
        climbs = [s for s in runs[policy].trace.ramp_stops if s.loaded and s.direction == Direction.UP]
        assert any(not s.on_grade for s in climbs)
        for stop in climbs:
            road = NETWORK.road(stop.segment_id)
            lower_end = road.b if NETWORK.node(road.b).z < NETWORK.node(road.a).z else road.a
            assert (lower_end in bays) == stop.on_grade
            assert stop.on_grade or lower_end in faces


def test_fuel_scheduling_spreads_refuelling_and_cuts_the_bay_wait(runs):
    rush, spread = runs[Policy.DYNAMIC].kpis, runs[Policy.DYNAMIC_FUEL_RAMP].kpis
    assert spread.fuel_bay_wait_min < rush.fuel_bay_wait_min
    assert spread.fuel_bay_max_queue < rush.fuel_bay_max_queue


def test_the_ablation_policies_switch_on_one_mechanism_each(runs):
    dynamic, fuel_only, ramp_only = (runs[p].kpis for p in (Policy.DYNAMIC, Policy.DYNAMIC_FUEL, Policy.DYNAMIC_RAMP))
    assert fuel_only.fuel_bay_wait_min < dynamic.fuel_bay_wait_min
    assert fuel_only.loaded_ramp_stops >= 5
    assert ramp_only.loaded_ramp_stops <= 2
    assert ramp_only.fuel_bay_max_queue > fuel_only.fuel_bay_max_queue


def test_fuel_never_runs_dry(runs):
    for result in runs.values():
        assert all(leg.fuel_start_l >= 0 and (leg.fuel_end_l or 0) >= 0 for leg in result.trace.legs)


def test_tonnes_and_tickets_reconcile(runs):
    result = runs[Policy.DYNAMIC_FUEL_RAMP]
    loads = result.trace.loads
    assert result.kpis.tonnes == pytest.approx(sum(load.net_t for load in loads), abs=0.5)
    assert len({load.ticket_id for load in loads}) == len(loads)
    material = {e.id: e.material for e in SCENARIO.excavators}
    accepts = {d.id: d.accepts for d in SCENARIO.destinations}
    assert all(material[load.excavator_id] == accepts[load.destination_id] for load in loads)
    assert {load.destination_id for load in loads if material[load.excavator_id] == Material.COAL} == {"ROM"}


def test_every_decision_carries_a_reason(runs):
    for result in runs.values():
        decisions = [record.decision for record in result.trace.decisions]
        acting = [d for d in decisions if d.kind in (DecisionKind.ASSIGN, DecisionKind.ROUTE, DecisionKind.REFUEL)]
        assert acting
        assert all(d.reason for d in acting)


def test_dynamic_dispatch_matches_trucks_jointly_at_shift_start(runs):
    methods = {record.decision.method for record in runs[Policy.DYNAMIC].trace.decisions}
    assert DecisionMethod.HUNGARIAN in methods
    assert DecisionMethod.FIXED in {r.decision.method for r in runs[Policy.FIXED].trace.decisions}


def test_breakdowns_trigger_a_new_plan(runs):
    result = runs[Policy.DYNAMIC]
    triggers = {record.trigger for record in result.trace.plans}
    assert "shift_start" in triggers
    assert len(result.trace.plans) == 1 + len(result.trace.equipment)
    assert len(result.trace.samples) == int(result.shift_minutes)
