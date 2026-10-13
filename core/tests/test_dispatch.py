from __future__ import annotations

import pytest
from haul_core.dispatch.fixed import Loop, allocate_loops, fixed_assignment
from haul_core.dispatch.lower import MAX_BEHIND_MIN, assign_jointly, assign_one, score
from haul_core.dispatch.model import (
    DecisionKind,
    DecisionMethod,
    DispatchContext,
    ExcavatorView,
    RouteView,
    TruckRequest,
)
from haul_core.dispatch.route import choose_destination
from haul_core.plan.lp import solve_plan
from plan_cases import two_faces_one_dump

PAYLOAD = 100.0
NOW = 30.0


def view(
    eid: str, rate: float = 1000.0, committed: float = 0.0, free_at: float = 0.0, up: bool = True
) -> ExcavatorView:
    expected = rate * NOW / 60.0
    return ExcavatorView(eid, rate, expected, committed, free_at, load_minutes=6.0, operational=up)


def context(*views: ExcavatorView) -> DispatchContext:
    return DispatchContext(now_min=NOW, payload_t=PAYLOAD, excavators=views)


def request(truck: str, **travel: float) -> TruckRequest:
    return TruckRequest(truck, "DUMP", travel)


def test_behind_is_minutes_of_planned_digging_counting_committed_loads():
    ctx = context(view("A", rate=600, committed=200))
    candidate = score(ctx.excavators[0], request("T1", A=4.0), ctx)
    assert candidate.behind_min == pytest.approx(10.0)
    assert candidate.score == pytest.approx(10.0 - 4.0)


def test_truck_goes_to_the_face_furthest_behind_plan():
    ctx = context(view("A", committed=400), view("B", committed=200))
    decision = assign_one(request("T1", A=3.0, B=3.0), ctx)
    assert decision.target == "B"
    assert decision.runner_up == "A"
    assert decision.method == DecisionMethod.GREEDY
    assert "B is 18.0 min behind" in decision.reason
    assert "Runner-up A: 6.0 min behind plan" in decision.reason


def test_a_large_face_does_not_win_on_size_alone():
    ctx = context(view("BIG", rate=3000, committed=1400), view("SMALL", rate=600, committed=200))
    decision = assign_one(request("T1", BIG=2.0, SMALL=2.0), ctx)
    assert decision.target == "SMALL"


def test_travel_time_is_netted_from_the_gap():
    ctx = context(view("FAR", committed=0), view("NEAR", committed=100))
    decision = assign_one(request("T1", FAR=20.0, NEAR=2.0), ctx)
    assert decision.target == "NEAR"


def test_predicted_queue_counts_against_a_face_at_half_weight():
    ctx = context(view("BUSY", committed=200, free_at=50.0), view("FREE", committed=300))
    busy = score(ctx.excavators[0], request("T1", BUSY=2.0, FREE=2.0), ctx)
    assert busy.queue_min == pytest.approx(18.0)
    assert busy.score == pytest.approx(18.0 - 2.0 - 9.0)
    assert assign_one(request("T1", BUSY=2.0, FREE=2.0), ctx).target == "FREE"


def test_a_long_outage_cannot_claim_more_than_the_cap():
    ctx = context(view("BACK", committed=-100_000))
    assert score(ctx.excavators[0], request("T1", BACK=1.0), ctx).behind_min == MAX_BEHIND_MIN


def test_when_every_face_is_on_plan_the_truck_starts_loading_soonest():
    ctx = context(view("A", committed=600), view("B", committed=700))
    decision = assign_one(request("T1", A=5.0, B=1.0), ctx)
    assert decision.target == "B"
    assert "starts loading soonest" in decision.reason
    assert "Runner-up A: 6.0 min ahead of plan" in decision.reason


def test_faces_down_or_without_plan_are_skipped_and_a_truck_can_wait():
    ctx = context(view("DOWN", up=False), view("ZERO", rate=0.0))
    decision = assign_one(request("T1", DOWN=1.0, ZERO=1.0), ctx)
    assert decision.kind == DecisionKind.WAIT
    assert decision.target is None


def test_joint_assignment_beats_sequential_greedy():
    ctx = context(view("A", committed=250), view("B", committed=250))
    first, second = request("T1", A=1.0, B=2.0), request("T2", A=1.0, B=10.0)
    joint = {d.truck_id: d for d in assign_jointly([first, second], ctx)}
    assert joint["T1"].target == "B"
    assert joint["T2"].target == "A"
    assert all(d.method == DecisionMethod.HUNGARIAN and d.batch_size == 2 for d in joint.values())
    assert "Hungarian" in joint["T1"].reason
    assert assign_one(first, ctx).target == "A"


def test_a_burst_of_decisions_spreads_over_faces():
    ctx = context(view("A"), view("B"), view("C"))
    trucks = [request(f"T{i}", A=2.0, B=2.0, C=2.0) for i in range(3)]
    targets = sorted(d.target or "" for d in assign_jointly(trucks, ctx))
    assert targets == ["A", "B", "C"]


def test_destination_follows_the_route_furthest_behind_its_planned_share():
    routes = [RouteView("WD-1", 1500, delivered_t=900, travel_min=2.0), RouteView("WD-2", 1100, 300, 9.0)]
    decision = choose_destination("T1", "EX", 30.0, routes, routes[0], "overburden")
    assert decision.target == "WD-2"
    assert decision.runner_up == "WD-1"


def test_destination_reason_says_when_every_route_is_ahead():
    routes = [RouteView("WD-1", 1500, delivered_t=1000, travel_min=2.0), RouteView("WD-2", 1100, 700, 9.0)]
    decision = choose_destination("T1", "EX", 30.0, routes, routes[0], "overburden")
    assert decision.target == "WD-2"
    assert "every planned route is on or ahead of plan" in decision.reason
    assert "8.2 min ahead of its planned 1,100 t/h" in decision.reason


def test_destination_falls_back_to_nearest_when_nothing_is_planned():
    fallback = RouteView("WD-1", 0, 0, 2.0)
    decision = choose_destination("T1", "EX", 30.0, [fallback], fallback, "overburden")
    assert decision.target == "WD-1"
    assert "no planned route" in decision.reason


def test_fixed_loops_follow_the_plan_and_use_every_truck():
    plan = solve_plan(two_faces_one_dump(capacity=2000))
    loops = allocate_loops(plan, [f"T{i}" for i in range(7)], lambda dest, exc: 4.0)
    assert len(loops) == 7
    assert {loop.excavator_id for loop in loops.values()} == {"E1", "E2"}


def test_fixed_truck_falls_back_to_the_nearest_working_face():
    loop = Loop("E1", "D1")
    home = fixed_assignment("T1", loop, {"E1": True, "E2": True}, ["E2"], "overburden")
    assert home.target == "E1"
    moved = fixed_assignment("T1", loop, {"E1": False, "E2": True}, ["E1", "E2"], "overburden")
    assert moved.target == "E2"
    assert "down" in moved.reason
    stuck = fixed_assignment("T1", loop, {"E1": False}, ["E1"], "overburden")
    assert stuck.kind == DecisionKind.WAIT
