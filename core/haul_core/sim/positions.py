"""Where a truck is at any moment of a recorded shift, interpolated along the road polyline."""

from __future__ import annotations

import bisect
import math
from collections.abc import Sequence
from dataclasses import dataclass

from ..network.graph import RoadNetwork
from .trace import Activity, Leg

Point = tuple[float, float]


@dataclass(frozen=True)
class TruckPosition:
    truck_id: str
    x: float
    y: float
    heading_deg: float
    activity: Activity
    loaded: bool
    fuel_l: float
    node: str
    road_id: str | None


def point_along(points: Sequence[Point], fraction: float) -> tuple[Point, float]:
    """The point at ``fraction`` of the polyline length, with the heading of that piece in degrees."""

    lengths = [math.dist(points[i], points[i + 1]) for i in range(len(points) - 1)]
    target = max(0.0, min(1.0, fraction)) * sum(lengths)
    for i, length in enumerate(lengths):
        (x1, y1), (x2, y2) = points[i], points[i + 1]
        heading = math.degrees(math.atan2(y2 - y1, x2 - x1))
        if target <= length or i == len(lengths) - 1:
            share = 0.0 if length == 0 else min(1.0, target / length)
            return (x1 + (x2 - x1) * share, y1 + (y2 - y1) * share), heading
        target -= length
    return points[-1], 0.0


class TruckTimeline:
    """The legs of one truck in time order, with a binary search for the leg active at a moment."""

    def __init__(self, truck_id: str, legs: Sequence[Leg], network: RoadNetwork) -> None:
        self.truck_id = truck_id
        self.legs = sorted(legs, key=lambda leg: leg.start)
        self.starts = [leg.start for leg in self.legs]
        self.network = network

    def leg_at(self, time_min: float) -> Leg | None:
        index = bisect.bisect_right(self.starts, time_min) - 1
        return self.legs[index] if index >= 0 else None

    def position(self, time_min: float, start_node: str) -> TruckPosition:
        leg = self.leg_at(time_min)
        if leg is None:
            node = self.network.node(start_node)
            return TruckPosition(self.truck_id, node.x, node.y, 0.0, Activity.WAITING, False, 0.0, start_node, None)
        end = leg.end if leg.end is not None else time_min
        span = max(end - leg.start, 1e-9)
        fraction = min(1.0, (time_min - leg.start) / span)
        fuel_end = leg.fuel_end_l if leg.fuel_end_l is not None else leg.fuel_start_l
        fuel = leg.fuel_start_l + (fuel_end - leg.fuel_start_l) * fraction
        if leg.road_id is None:
            node = self.network.node(leg.src)
            return TruckPosition(self.truck_id, node.x, node.y, 0.0, leg.activity, leg.loaded, fuel, leg.src, None)
        arc = self.network.arc(leg.src, leg.dst)
        (x, y), heading = point_along(arc.points, fraction)
        here = leg.dst if fraction >= 1.0 else leg.src
        return TruckPosition(self.truck_id, x, y, heading, leg.activity, leg.loaded, fuel, here, leg.road_id)


def timelines(legs: Sequence[Leg], network: RoadNetwork) -> dict[str, TruckTimeline]:
    by_truck: dict[str, list[Leg]] = {}
    for leg in legs:
        by_truck.setdefault(leg.truck_id, []).append(leg)
    return {truck: TruckTimeline(truck, truck_legs, network) for truck, truck_legs in sorted(by_truck.items())}
