from __future__ import annotations

import pytest
from haul_core.network.graph import RoadNetwork
from haul_core.scenario.demo_pit import demo_scenario
from haul_core.sensors.congestion import (
    CongestionLevel,
    camera_roads,
    detect_congestion,
    free_speed_kmh,
    match_roads,
)
from haul_core.sensors.models import CameraKind, GpsFix, QueueCount

SCENARIO = demo_scenario()
NETWORK = RoadNetwork(SCENARIO.nodes, SCENARIO.roads)


def fixes_at(x: float, y: float, speed: float, trucks: tuple[str, ...] = ("DT-101",), count: int = 8) -> list[GpsFix]:
    return [
        GpsFix(truck_id=truck, time_min=i / 60, x=x + 2.0, y=y - 2.0, speed_kmh=speed, heading_deg=0)
        for truck in trucks
        for i in range(count)
    ]


def fixes_on_road(road_id: str, speed: float) -> list[GpsFix]:
    road = NETWORK.road(road_id)
    (x1, y1), (x2, y2) = NETWORK.arc(road.a, road.b).points[:2]
    return fixes_at((x1 + x2) / 2, (y1 + y2) / 2, speed)


def node_fixes(node_id: str, speed: float, trucks: tuple[str, ...]) -> list[GpsFix]:
    node = NETWORK.node(node_id)
    return fixes_at(node.x, node.y, speed, trucks)


def count(location: str, trucks: int, kind: CameraKind = CameraKind.INTERSECTION) -> QueueCount:
    return QueueCount(
        camera_id=f"CAM-{location}", location_id=location, kind=kind, time_min=1, trucks=trucks, confidence=0.9
    )


def test_slow_gps_plus_a_cctv_queue_flags_congestion():
    queue = [count("J-HUB", 4)]
    watched = camera_roads(NETWORK, queue)
    assert set(watched["CAM-J-HUB"]) == {"R-GO", "R-FUEL", "R-NORTH", "R-SOUTH", "R-EAST"}
    alerts = detect_congestion(fixes_on_road("R-EAST", 9.0), queue, NETWORK, watched)
    assert [(a.road_id, a.level, a.camera_id, a.queue_trucks) for a in alerts] == [
        ("R-EAST", CongestionLevel.CONGESTED, "CAM-J-HUB", 4)
    ]
    assert detect_congestion(fixes_on_road("R-EAST", 30.0), queue, NETWORK, watched) == []
    watch = detect_congestion(fixes_on_road("R-EAST", 18.0), [], NETWORK, {})
    assert [a.level for a in watch] == [CongestionLevel.WATCH]


def test_trucks_being_served_are_not_congestion():
    for node in ("EX-03", "WD-B", "ROM", "FUEL", "GO"):
        assert detect_congestion(node_fixes(node, 0.0, ("DT-101", "DT-102")), [], NETWORK, {}) == []


def test_a_truck_holding_at_a_junction_counts_against_the_single_lane_ramp():
    held = node_fixes("J-PU", 0.0, ("DT-101", "DT-102"))
    assert match_roads(held[0], NETWORK) == ("CU-1",)
    assert set(match_roads(node_fixes("PB-U", 0.0, ("DT-103",))[0], NETWORK)) == {"CU-1", "CU-2"}
    queue = [count("J-PU", 3)]
    (alert,) = detect_congestion(held, queue, NETWORK, camera_roads(NETWORK, queue))
    assert (alert.road_id, alert.level, alert.trucks, alert.stopped_trucks) == (
        "CU-1",
        CongestionLevel.CONGESTED,
        2,
        2,
    )


def test_a_junction_without_a_ramp_counts_against_its_nearest_road():
    hub = NETWORK.node("J-HUB")
    (road,) = match_roads(fixes_at(hub.x, hub.y, 0.0)[0], NETWORK)
    assert road in {"R-GO", "R-FUEL", "R-NORTH", "R-SOUTH", "R-EAST"}


def test_free_speed_averages_both_directions_loaded_and_empty():
    road = NETWORK.road("CU-1")
    arcs = (NETWORK.arc(road.a, road.b), NETWORK.arc(road.b, road.a))
    minutes = [arc.minutes(loaded) for arc in arcs for loaded in (True, False)]
    expected = arcs[0].length_m / (sum(minutes) / 4) * 0.06
    assert free_speed_kmh(NETWORK, "CU-1") == pytest.approx(expected)
    assert min(arc.length_m / arc.minutes_loaded * 0.06 for arc in arcs) < expected
