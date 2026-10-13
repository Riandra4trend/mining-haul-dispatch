from __future__ import annotations

import pytest
from haul_core.errors import NetworkDefinitionError, UnknownNodeError
from haul_core.network.graph import RoadNetwork
from haul_core.network.model import Direction, Node, NodeKind, Road
from haul_core.network.speed import performance_speed_kmh, travel_speed_kmh, traversal_minutes
from haul_core.scenario.demo_pit import demo_scenario


def node(nid: str, x: float, y: float, z: float = 0.0) -> Node:
    return Node(id=nid, kind=NodeKind.JUNCTION, name=nid, x=x, y=y, z=z)


def road(rid: str, a: str, b: str, single: bool = False, waypoints=()) -> Road:
    return Road(
        id=rid, a=a, b=b, speed_limit_loaded_kmh=30, speed_limit_empty_kmh=40, single_lane=single, waypoints=waypoints
    )


def test_loaded_trucks_slow_on_climbs_and_the_limit_caps_speed():
    assert performance_speed_kmh(8.0, loaded=True) < performance_speed_kmh(0.0, loaded=True)
    assert performance_speed_kmh(8.0, loaded=False) > performance_speed_kmh(8.0, loaded=True)
    assert travel_speed_kmh(0.0, loaded=False, limit_kmh=20.0) == 20.0
    assert traversal_minutes(1000.0, 0.0, loaded=False, limit_kmh=30.0) == pytest.approx(2.0)


def test_grade_comes_from_elevation_over_the_drawn_length():
    network = RoadNetwork([node("A", 0, 0, 0), node("B", 300, 400, 40)], [road("R", "A", "B", single=True)])
    up, down = network.arc("A", "B"), network.arc("B", "A")
    assert up.grade_pct == pytest.approx(8.0)
    assert down.grade_pct == pytest.approx(-8.0)
    assert (up.direction, down.direction) == (Direction.UP, Direction.DOWN)
    assert up.minutes_loaded > down.minutes_loaded


def test_routing_prefers_the_faster_road_for_loaded_trucks():
    nodes = [node("A", 0, 0), node("B", 1000, 0), node("C", 500, 300, 60)]
    roads = [road("FLAT", "A", "B", waypoints=((500, -600),)), road("UP", "A", "C"), road("DOWN", "C", "B")]
    network = RoadNetwork(nodes, roads)
    assert [a.road_id for a in network.route("A", "B", loaded=True).arcs] == ["FLAT"]
    assert network.minutes("A", "A", loaded=True) == 0.0


def test_invalid_networks_are_refused():
    with pytest.raises(NetworkDefinitionError):
        RoadNetwork([node("A", 0, 0)], [road("R", "A", "MISSING")])
    with pytest.raises(NetworkDefinitionError):
        RoadNetwork([node("A", 0, 0), node("B", 1, 1), node("C", 2, 2)], [road("R", "A", "B")])
    with pytest.raises(UnknownNodeError):
        RoadNetwork([node("A", 0, 0), node("B", 1, 1)], [road("R", "A", "B")]).route("A", "Z", loaded=True)


def test_demo_pit_ramps_are_single_lane_with_passing_bays():
    scenario = demo_scenario()
    network = RoadNetwork(scenario.nodes, scenario.roads)
    assert {r.id for r in network.single_lane_roads} == {"CU-1", "CU-2", "CS-1", "CS-2"}
    assert {n.id for n in network.nodes_of(NodeKind.PASSING_BAY)} == {"PB-U", "PB-S"}
    for road_id in ("CU-1", "CU-2", "CS-1", "CS-2"):
        grade = abs(network.arc(network.road(road_id).a, network.road(road_id).b).grade_pct)
        assert 7.0 < grade < 10.0
