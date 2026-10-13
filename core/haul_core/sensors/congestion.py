"""Congestion detection: slow or stopped GPS fixes on haul roads, confirmed by CCTV queue counts.

Fixes inside a service zone (a loading face, a dump, the stockpile, the fuel bay or the go-line) are
left out: a truck standing there is being served or queueing for service, which the queue cameras
count on their own. A fix within ``NODE_SNAP_M`` of a junction or a passing bay is equally close to
every road meeting there, so it counts against every single-lane segment meeting there, because a
truck stopped beside a single-lane ramp is holding for it, and otherwise against the nearest of those
roads. Every other fix is matched to the nearest road within ``MATCH_RADIUS_M``.

A road whose mean speed falls below 60 percent of its free speed is on watch; it is congested when a
camera watching the road counts ``QUEUE_CONFIRM`` trucks or more, or when speed falls below 35
percent on GPS alone.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum

from ..network.graph import RoadNetwork
from ..network.model import NodeKind
from .models import GpsFix, QueueCount

MATCH_RADIUS_M = 25.0
SERVICE_RADIUS_M = 60.0
NODE_SNAP_M = 15.0
WATCH_RATIO = 0.6
JAM_RATIO = 0.35
QUEUE_CONFIRM = 3
MIN_FIXES = 5
STOPPED_KMH = 3.0
METRES_PER_MIN_TO_KMH = 0.06
SERVICE_KINDS = frozenset({NodeKind.EXCAVATOR, NodeKind.DUMP, NodeKind.STOCKPILE, NodeKind.FUEL_BAY, NodeKind.GO_LINE})
HOLD_KINDS = frozenset({NodeKind.JUNCTION, NodeKind.PASSING_BAY})

Point = tuple[float, float]


class CongestionLevel(StrEnum):
    WATCH = "watch"
    CONGESTED = "congested"


@dataclass(frozen=True)
class CongestionAlert:
    road_id: str
    mean_speed_kmh: float
    free_speed_kmh: float
    speed_ratio: float
    trucks: int
    stopped_trucks: int
    queue_trucks: int
    camera_id: str | None
    level: CongestionLevel


@dataclass(frozen=True)
class RoadSegment:
    road_id: str
    single_lane: bool
    start: Point
    end: Point


def _distance_to_segment(p: Point, a: Point, b: Point) -> float:
    ax, ay = a
    dx, dy = b[0] - ax, b[1] - ay
    length_sq = dx * dx + dy * dy
    share = 0.0 if length_sq == 0 else max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / length_sq))
    return math.dist(p, (ax + share * dx, ay + share * dy))


def road_segments(network: RoadNetwork) -> list[RoadSegment]:
    found: list[RoadSegment] = []
    for road in network.roads:
        points = network.arc(road.a, road.b).points
        found.extend(RoadSegment(road.id, road.single_lane, points[i], points[i + 1]) for i in range(len(points) - 1))
    return found


def in_service_zone(fix: GpsFix, network: RoadNetwork) -> bool:
    return any(
        math.dist((fix.x, fix.y), (node.x, node.y)) <= SERVICE_RADIUS_M
        for node in network.nodes
        if node.kind in SERVICE_KINDS
    )


def _nearest(fix: GpsFix, segments: Iterable[RoadSegment], radius: float) -> str | None:
    best, best_distance = None, radius
    for segment in segments:
        distance = _distance_to_segment((fix.x, fix.y), segment.start, segment.end)
        if distance <= best_distance:
            best, best_distance = segment.road_id, distance
    return best


def match_roads(fix: GpsFix, network: RoadNetwork, segments: Sequence[RoadSegment] | None = None) -> tuple[str, ...]:
    """The roads a fix counts against: none, the nearest road, or the ramps a truck at a junction holds for."""

    every = segments if segments is not None else road_segments(network)
    for node in network.nodes:
        if node.kind in HOLD_KINDS and math.dist((fix.x, fix.y), (node.x, node.y)) <= NODE_SNAP_M:
            meeting = {road.id: road.single_lane for road in network.roads if node.id in (road.a, road.b)}
            lanes = tuple(road for road, single in meeting.items() if single)
            nearest = _nearest(fix, (s for s in every if s.road_id in meeting), math.inf)
            return lanes or ((nearest,) if nearest is not None else ())
    nearest = _nearest(fix, every, MATCH_RADIUS_M)
    return (nearest,) if nearest is not None else ()


def free_speed_kmh(network: RoadNetwork, road_id: str) -> float:
    """Length over the mean of the four free travel times: both directions, loaded and empty."""

    road = network.road(road_id)
    arcs = (network.arc(road.a, road.b), network.arc(road.b, road.a))
    minutes = [arc.minutes(loaded) for arc in arcs for loaded in (True, False)]
    return arcs[0].length_m / (sum(minutes) / len(minutes)) * METRES_PER_MIN_TO_KMH


def camera_roads(network: RoadNetwork, counts: Iterable[QueueCount]) -> dict[str, tuple[str, ...]]:
    """Each camera watches every road that meets at the place it looks at."""

    return {
        count.camera_id: tuple(road.id for road in network.roads if count.location_id in (road.a, road.b))
        for count in counts
    }


def _queues(counts: Sequence[QueueCount], watched: Mapping[str, Sequence[str]]) -> dict[str, tuple[int, str]]:
    queues: dict[str, tuple[int, str]] = {}
    for count in counts:
        for road in watched.get(count.camera_id, ()):
            if road not in queues or count.trucks > queues[road][0]:
                queues[road] = (count.trucks, count.camera_id)
    return queues


def detect_congestion(
    fixes: Sequence[GpsFix],
    counts: Sequence[QueueCount],
    network: RoadNetwork,
    watched: Mapping[str, Sequence[str]],
) -> list[CongestionAlert]:
    segments = road_segments(network)
    by_road: dict[str, list[GpsFix]] = {}
    for fix in fixes:
        if in_service_zone(fix, network):
            continue
        for road in match_roads(fix, network, segments):
            by_road.setdefault(road, []).append(fix)
    queues = _queues(counts, watched)
    alerts: list[CongestionAlert] = []
    for road, matched in sorted(by_road.items()):
        if len(matched) < MIN_FIXES:
            continue
        mean = sum(fix.speed_kmh for fix in matched) / len(matched)
        free = free_speed_kmh(network, road)
        ratio = mean / free
        if ratio >= WATCH_RATIO:
            continue
        queue, camera = queues.get(road, (0, None))
        jammed = ratio < JAM_RATIO or queue >= QUEUE_CONFIRM
        alerts.append(
            CongestionAlert(
                road_id=road,
                mean_speed_kmh=round(mean, 1),
                free_speed_kmh=round(free, 1),
                speed_ratio=round(ratio, 2),
                trucks=len({fix.truck_id for fix in matched}),
                stopped_trucks=len({fix.truck_id for fix in matched if fix.speed_kmh < STOPPED_KMH}),
                queue_trucks=queue,
                camera_id=camera,
                level=CongestionLevel.CONGESTED if jammed else CongestionLevel.WATCH,
            )
        )
    return alerts
